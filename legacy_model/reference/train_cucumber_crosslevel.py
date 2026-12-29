"""YOLO11n-cls: P3/P5 pooled feature fusion, seed42; no CBAM/MS block.
Run --check-only for synthetic graph/gradient/reload verification.
Fresh training only; resume and rebuilding this graph from base YAML are unsupported.
"""
from pathlib import Path
from datetime import datetime
import csv
import hashlib
import json
import multiprocessing
import platform
import sys
import tempfile
import shutil
import torch
import ultralytics
from ultralytics import YOLO
from ultralytics.models.yolo.classify.train import ClassificationTrainer
from cucumber_crosslevel_modules import CrossLevelClassify

DATA = Path(r'D:\Cucumber Disease Recognition Dataset\Original Image\cucumber_cls_20260927_185715_249712')
PROJECT = Path(__file__).resolve().parent / 'runs_classification'
IMGSZ = 480
SEED = 44
EPOCHS = 60
BATCH = 16
EXPECTED_VERSION = '8.4.150'


def attach_crosslevel(model):
    layers = model.model
    if (len(layers) != 11 or type(layers[4]).__name__ != 'C3k2'
            or type(layers[9]).__name__ != 'C2PSA'
            or type(layers[10]).__name__ != 'Classify'):
        raise RuntimeError('网络不是预期的原始YOLO11n-cls，请勿使用旧实验best.pt。')
    channels = layers[4].cv2.conv.out_channels
    old = layers[10]
    if channels != 128 or old.linear.in_features != 1280 or old.linear.out_features != 8:
        raise RuntimeError('预期128通道P3、1280维深层向量、8类输出。')
    before = sum(p.numel() for p in model.parameters())
    head = CrossLevelClassify(old, channels)
    head.i = old.i
    head.f = [4, 9]
    head.type = 'CrossLevelClassify'
    head.np = sum(p.numel() for p in head.parameters())
    layers[10] = head
    model.save = sorted(set(model.save) | {4, 9})
    model.crosslevel_experiment = dict(
        source_layers=[4, 9], source_strides=[8, 32],
        fusion='GAP(P3) concatenated with original-head pooled deep features',
        vector_dimensions=[128, 1280], classifier_input=1408,
        added_parameters=sum(p.numel() for p in model.parameters()) - before,
        cbam=False, parallel_multiscale=False,
        initialization='retain original head deep columns and bias; random shallow columns',
        note='Pooled cross-level baseline; no explicit spatial alignment or lesion localization. Load saved .pt with companion module.')
    return model


class CucumberCrossLevelTrainer(ClassificationTrainer):
    def get_model(self, cfg=None, weights=None, verbose=True):
        model = super().get_model(cfg=cfg, weights=weights, verbose=verbose)
        attach_crosslevel(model)
        print('已接入第4、9层特征；新增参数：', model.crosslevel_experiment['added_parameters'], flush=True)
        return model


def check_structure():
    from ultralytics.nn.tasks import ClassificationModel
    model = YOLO('yolo11n-cls.yaml').model
    ClassificationModel.reshape_outputs(model, 8)
    old_conv = model.model[10].conv
    old_weight = model.model[10].linear.weight.detach().clone()
    attach_crosslevel(model)
    head = model.model[10]
    assert head.conv is old_conv
    assert torch.equal(head.linear.weight[:, :1280], old_weight)
    assert model.crosslevel_experiment['added_parameters'] == 1024
    model.train()
    logits = model(torch.randn(2, 3, 320, 320))
    assert logits.shape == (2, 8)
    torch.nn.functional.cross_entropy(logits, torch.tensor([0, 1])).backward()
    for layer in (4, 9, 10):
        grads = [p.grad for p in model.model[layer].parameters() if p.requires_grad]
        assert all(g is not None and torch.isfinite(g).all() for g in grads)
        assert any(g.abs().sum() > 0 for g in grads)
    assert head.linear.weight.grad[:, 1280:].abs().sum() > 0
    # Independently prove head sensitivity/gradient to each input path.
    head.eval()
    shallow = torch.randn(2, 128, 40, 40, requires_grad=True)
    deep = torch.randn(2, head.conv.conv.in_channels, 10, 10, requires_grad=True)
    z = head([shallow, deep])[1]
    gs, gd = torch.autograd.grad(z.square().sum(), (shallow, deep))
    assert gs.abs().sum() > 0 and gd.abs().sum() > 0
    model.eval()
    x = torch.randn(1, 3, 320, 320)
    with torch.no_grad(): expected = model(x)[0]
    with tempfile.TemporaryDirectory() as td:
        path = Path(td) / 'check.pt'
        torch.save(model, path)
        restored = torch.load(path, map_location='cpu', weights_only=False).eval()
        with torch.no_grad(): actual = restored(x)[0]
        assert torch.allclose(expected, actual, atol=1e-6)
    print('检查通过：8类输出、双路梯度、原权重保留、新增1024参数、保存重载一致。')


def check_data():
    if not DATA.is_dir():
        raise FileNotFoundError('没有找到数据目录，请核对 DATA：' + str(DATA))
    expected = {'Anthracnose','Bacterial Wilt','Belly Rot','Downy Mildew',
                'Fresh Cucumber','Fresh Leaf','Gummy Stem Blight','Pythium Fruit Rot'}
    for split in ('train','val','test'):
        folder = DATA / split
        found = {p.name for p in folder.iterdir() if p.is_dir()} if folder.is_dir() else set()
        if found != expected:
            raise ValueError(split + ' 中的八个类别不完整或有额外类别。')
    manifest = DATA / 'split_manifest.csv'
    with manifest.open(encoding='utf-8-sig',newline='') as f:
        rows = list(csv.DictReader(f))
    groups, hashes = {}, {}
    counts = {s:0 for s in ('train','val','test')}
    for r in rows:
        s = r['split']
        for table,key in ((groups,r['group']), (hashes,r['sha256'])):
            if key in table and table[key] != s:
                raise ValueError('清单中存在跨集合的同组或重复图片。')
            table[key] = s
        counts[s] += 1
        if not (DATA / r['file']).is_file():
            raise FileNotFoundError('清单中的图片缺失：' + r['file'])
    print('清单统计：', counts, '；人工分组：',len(groups),flush=True)
    return hashlib.sha256(manifest.read_bytes()).hexdigest()


def main():
    if ultralytics.__version__ != EXPECTED_VERSION:
        raise RuntimeError(f'当前 Ultralytics 为 {ultralytics.__version__}，此脚本针对 {EXPECTED_VERSION}。请发回版本信息，不要直接升级。')
    torch.set_num_threads(min(8, torch.get_num_threads()))
    if '--check-only' in sys.argv:
        check_structure()
        return
    manifest_hash = check_data()
    if manifest_hash != "e2cb24dfa5d989a57baf8cb87258a9c560dd65ed547eba48ea11da1a02f38c15":
        raise RuntimeError("数据划分清单与已完成CBAM组不一致，请核对后再训练。")
    device = 0 if torch.cuda.is_available() else 'cpu'
    variant = 'crosslevel_p3_p5'
    run_name = f'{variant}_320_seed{SEED}_' + datetime.now().strftime('%Y%m%d_%H%M%S_%f')
    weights = Path(__file__).resolve().parent / 'yolo11n-cls.pt'
    model = YOLO(str(weights) if weights.is_file() else 'yolo11n-cls.pt')
    if model.task != 'classify':
        raise RuntimeError('需要官方 yolo11n-cls.pt 分类权重。')
    metadata = dict(python=sys.version, platform=platform.platform(),
        ultralytics=ultralytics.__version__, torch=torch.__version__,
        data=str(DATA), manifest_sha256=manifest_hash, variant=variant,
        starting_weights='official yolo11n-cls.pt, not a previous experiment best.pt',
        seed=SEED, imgsz=IMGSZ, erasing=0.4,
        note='Validation only. Pooled P3/P5 feature concatenation experiment; no claim of novelty or proven mechanism.')
    def save_metadata(trainer):
        out = Path(trainer.save_dir)
        out.mkdir(parents=True, exist_ok=True)
        metadata['parameters'] = sum(p.numel() for p in trainer.model.parameters())
        metadata['modification'] = getattr(trainer.model, 'crosslevel_experiment', None)
        (out / 'environment.json').write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding='utf-8')
        (out / 'model_structure.txt').write_text(str(trainer.model), encoding='utf-8')
        for filename in ('train_cucumber_crosslevel.py', 'cucumber_crosslevel_modules.py'):
            shutil.copy2(Path(__file__).resolve().parent / filename, out / filename)
        if not isinstance(trainer.model.model[10], CrossLevelClassify):
            raise RuntimeError('跨层分类头没有进入实际训练模型。')
        if trainer.model.model[10].f != [4, 9]:
            raise RuntimeError('跨层路由错误。')
    model.add_callback('on_train_start', save_metadata)
    print('本轮：', variant, '；设备：', device, '；只评估验证集。', flush=True)
    model.train(trainer=CucumberCrossLevelTrainer,
        data=str(DATA), epochs=EPOCHS, patience=15, imgsz=IMGSZ,
        batch=BATCH, device=device, workers=0, cache=False,
        seed=SEED, deterministic=True, project=str(PROJECT), name=run_name,
        exist_ok=False, pretrained=True, optimizer='AdamW', lr0=0.001,
        weight_decay=0.0005, amp=(device != 'cpu'), erasing=0.4,
        auto_augment='randaugment', val=True, split='val', plots=True, save=True)
    out = Path(model.trainer.save_dir)
    print('训练完成：', out)
    print('请发 results.csv、confusion_matrix.png 和 environment.json。')
    print('使用 weights/best.pt 时，必须让 cucumber_crosslevel_modules.py 位于Python可导入路径。')
    print('本轮只判断结构方案是否值得继续；不保证提升，先不要评估测试集。')


if __name__ == '__main__':
    multiprocessing.freeze_support()
    main()
