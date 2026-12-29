"""Inference-only adapter for the retained CrossLevel480 seed44 model."""
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'source'))

import torch
from PIL import Image
from ultralytics.data.augment import classify_transforms
import cucumber_crosslevel_modules  # Required to deserialize the original checkpoint.


class Predictor:
    def __init__(self, threads=2):
        torch.set_num_threads(threads)
        self.metadata = json.loads((ROOT / 'model/model_info.json').read_text(encoding='utf-8'))
        self.classes = self.metadata['classes']
        checkpoint = torch.load(ROOT / 'model/best.pt', map_location='cpu', weights_only=False)
        self.model = checkpoint['model'].float().eval().requires_grad_(False)
        names = self.model.names
        actual = [names[i] for i in range(len(names))] if isinstance(names, dict) else list(names)
        if actual != self.classes:
            raise ValueError('Checkpoint class order differs from model_info.json')
        self.transform = classify_transforms(size=480)

    def predict(self, image_path, topk=3):
        if not 1 <= topk <= len(self.classes):
            raise ValueError('topk must be between 1 and 8')
        with Image.open(image_path) as image:
            tensor = self.transform(image.convert('RGB')).unsqueeze(0)
        with torch.inference_mode():
            probabilities = self.model(tensor)[0][0]
        values, indices = probabilities.topk(topk)
        return {
            'label': self.classes[int(indices[0])],
            'confidence': float(values[0]),
            'topk': [{'label': self.classes[int(i)], 'probability': float(p)}
                     for p, i in zip(values, indices)],
            'classes': self.classes,
            'probabilities': probabilities.tolist(),
        }


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description='Single-image inference only; no training.')
    parser.add_argument('--image', type=Path, required=True)
    parser.add_argument('--threads', type=int, default=2)
    args = parser.parse_args()
    if args.threads < 1:
        parser.error('--threads must be positive')
    torch.set_num_interop_threads(1)
    print(json.dumps(Predictor(args.threads).predict(args.image), ensure_ascii=False, indent=2))
