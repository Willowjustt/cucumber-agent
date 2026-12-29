import sys
import json
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(PROJECT_ROOT / "legacy_model"))

from config import (
    DATASET_BASE, FREEZE_MANIFEST, GROUP_A_RESULTS, ensure_dirs,
)
from PIL import Image
import torch
from predictor import Predictor


def run():
    ensure_dirs()
    manifest = json.loads(FREEZE_MANIFEST.read_text(encoding="utf-8"))
    samples = manifest["samples"]
    predictor = Predictor(threads=2)
    classes = predictor.classes
    results = []
    print(f"A组本地推理：{len(samples)} 个样本")
    for s in samples:
        img_path = DATASET_BASE / s["relative_path"]
        with Image.open(img_path) as img:
            t0 = time.perf_counter()
            tensor = predictor.transform(img.convert("RGB")).unsqueeze(0)
            t1 = time.perf_counter()
            with torch.inference_mode():
                probs = predictor.model(tensor)[0][0]
            t2 = time.perf_counter()
        values, indices = probs.topk(len(classes))
        topk = [
            {"label": classes[int(i)], "probability": float(p)}
            for p, i in zip(values, indices)
        ]
        result = {
            "anonymous_id": s["anonymous_id"],
            "true_label": s["true_label"],
            "predicted_class": classes[int(indices[0])],
            "confidence": float(values[0]),
            "probabilities": {classes[j]: float(probs[j]) for j in range(len(classes))},
            "topk": topk,
            "preprocess_ms": round((t1 - t0) * 1000, 2),
            "inference_ms": round((t2 - t1) * 1000, 2),
            "total_ms": round((t2 - t0) * 1000, 2),
        }
        results.append(result)
        correct = "✓" if result["predicted_class"] == s["true_label"] else "✗"
        print(
            f"  {s['anonymous_id']}  真值={s['true_label']:<20s}  "
            f"预测={result['predicted_class']:<20s}  "
            f"置信={result['confidence']:.4f}  {correct}  "
            f"耗时={result['total_ms']:.1f}ms"
        )
    output = {
        "group": "A",
        "model": "CrossLevel480_seed44",
        "model_info": predictor.metadata,
        "results": results,
    }
    GROUP_A_RESULTS.write_text(
        json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    correct_count = sum(1 for r in results if r["predicted_class"] == r["true_label"])
    print(f"\nA组完成：{correct_count}/{len(results)} 正确，准确率={correct_count/len(results):.4f}")
    print(f"结果已保存 -> {GROUP_A_RESULTS}")


if __name__ == "__main__":
    run()