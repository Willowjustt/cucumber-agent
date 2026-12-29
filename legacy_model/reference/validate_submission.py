"""在验证集上评估提交权重，不启动训练。"""

import argparse
from pathlib import Path

import torch
from ultralytics import YOLO

import cucumber_crosslevel_modules  # 加载权重所需的自定义分类头。

ROOT = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data', type=Path, required=True)
    parser.add_argument('--weights', type=Path, default=ROOT.parent / 'model/best.pt')
    args = parser.parse_args()
    torch.set_num_threads(4)
    torch.set_num_interop_threads(1)
    model = YOLO(str(args.weights))
    model.add_callback('on_val_start', lambda _: torch.set_num_threads(4))
    result = model.val(data=str(args.data), split='val', imgsz=480, batch=32,
                       device='cpu', workers=0, half=False,
                       project=str(ROOT / 'runs'), name='validation')
    print(f'验证准确率：{result.top1:.2%}')


if __name__ == '__main__':
    main()
