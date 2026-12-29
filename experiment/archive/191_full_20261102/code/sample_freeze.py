import sys
import csv
import json
import random
import hashlib
import argparse
from pathlib import Path
from datetime import datetime, timezone

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import (
    DATASET_BASE, MANIFEST_CSV, FREEZE_MANIFEST,
    SEED, SAMPLES_PER_CLASS, ensure_dirs,
)


def select_samples(full=False):
    rows = list(csv.DictReader(open(MANIFEST_CSV, encoding="utf-8-sig")))
    test_rows = [r for r in rows if r["split"] == "test"]
    by_class = {}
    for r in test_rows:
        by_class.setdefault(r["class"], []).append(r)
    rng = random.Random(SEED)
    samples = []
    for cls in sorted(by_class.keys()):
        if full:
            picked = by_class[cls]
        else:
            picked = rng.sample(by_class[cls], SAMPLES_PER_CLASS)
        for r in picked:
            img_path = DATASET_BASE / r["file"]
            data = img_path.read_bytes()
            sha = hashlib.sha256(data).hexdigest()
            samples.append({
                "true_label": cls,
                "relative_path": r["file"],
                "sha256": sha,
                "file_size": len(data),
            })
    for i, s in enumerate(samples):
        s["anonymous_id"] = f"S{i + 1:03d}"
    return samples, full


def main():
    parser = argparse.ArgumentParser(description="抽样冻结样本")
    parser.add_argument("--full", action="store_true", help="使用全部测试集（191张）")
    args = parser.parse_args()
    ensure_dirs()
    samples, is_full = select_samples(full=args.full)
    manifest = {
        "seed": SEED,
        "samples_per_class": "all" if is_full else SAMPLES_PER_CLASS,
        "total": len(samples),
        "dataset_base": str(DATASET_BASE),
        "created_at": datetime.now(timezone.utc).isoformat(),
        "samples": samples,
    }
    FREEZE_MANIFEST.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"已冻结 {len(samples)} 个样本 -> {FREEZE_MANIFEST}")
    for s in samples[:5]:
        print(f"  {s['anonymous_id']}  {s['true_label']:<20s}  sha256={s['sha256'][:16]}...")
    if len(samples) > 5:
        print(f"  ...（共{len(samples)}个）")


if __name__ == "__main__":
    main()