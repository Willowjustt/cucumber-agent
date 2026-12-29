"""CrossLevel 本机图片识别演示。"""

import base64
import io
import json
import os
import sys
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent
os.environ['YOLO_CONFIG_DIR'] = str(ROOT / 'runtime')
sys.path.insert(0, str(ROOT.parent / 'source'))

import torch
from PIL import Image
from ultralytics.data.augment import classify_transforms

import cucumber_crosslevel_modules

torch.set_num_threads(2)
torch.set_num_interop_threads(1)
META = json.loads((ROOT / 'demo_metadata.json').read_text(encoding='utf-8'))
MODEL = torch.load(ROOT / META['checkpoint'], map_location='cpu', weights_only=False)['model']
MODEL = MODEL.float().eval().requires_grad_(False)
TRANSFORM = classify_transforms(size=480)


class Handler(BaseHTTPRequestHandler):
    def send_bytes(self, data, mime, status=200):
        self.send_response(status)
        self.send_header('Content-Type', mime)
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def json(self, data, status=200):
        self.send_bytes(json.dumps(data, ensure_ascii=False).encode('utf-8'),
                        'application/json; charset=utf-8', status)

    def do_GET(self):
        path = urlparse(self.path).path
        if path == '/':
            self.send_bytes((ROOT / 'demo.html').read_bytes(), 'text/html; charset=utf-8')
        elif path == '/api/meta':
            self.json(META)
        elif path.startswith('/assets/') and Path(path).name in {s['asset'] for s in META['samples']}:
            self.send_bytes((ROOT / 'assets' / Path(path).name).read_bytes(), 'image/jpeg')
        else:
            self.json({'error': 'Not found'}, 404)

    def do_POST(self):
        if self.path != '/api/predict':
            return self.json({'error': 'Not found'}, 404)
        try:
            size = int(self.headers.get('Content-Length', 0))
            if not 0 < size < 15_000_000:
                raise ValueError('请选择小于15MB的图片请求。')
            request = json.loads(self.rfile.read(size))
            sample = None
            if 'sample' in request:
                sample = next(s for s in META['samples'] if s['id'] == request['sample'])
                raw = (ROOT / 'assets' / sample['asset']).read_bytes()
            else:
                raw = base64.b64decode(request['image'].split(',')[-1], validate=True)
            start = time.perf_counter()
            with Image.open(io.BytesIO(raw)) as image:
                tensor = TRANSFORM(image.convert('RGB')).unsqueeze(0)
            with torch.inference_mode():
                probabilities = MODEL(tensor)[0][0]
            index = int(probabilities.argmax())
            label = META['classes'][index]
            self.json({'prediction': label, 'prediction_cn': META['chinese'][label],
                       'probabilities': probabilities.tolist(),
                       'top_probability': float(probabilities[index]),
                       'processing_ms': (time.perf_counter() - start) * 1000,
                       'truth_cn': sample['truth_cn'] if sample else None})
        except Exception as error:
            self.json({'error': str(error)}, 400)


def main():
    port = int(os.environ.get('CUCUMBER_PORT', '8766'))
    server = HTTPServer(('127.0.0.1', port), Handler)
    print(f'打开 http://127.0.0.1:{port}，按 Ctrl+C 停止服务。', flush=True)
    server.serve_forever()


if __name__ == '__main__':
    main()
