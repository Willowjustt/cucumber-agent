import os
import json
from pathlib import Path
from dataclasses import dataclass

ROOT = Path(__file__).resolve().parent.parent
EXP_DIR = Path(__file__).resolve().parent

DATASET_BASE = Path(r"D:\Cucumber Disease Recognition Dataset\Original Image\cucumber_cls_20260927_185715_249712")
MANIFEST_CSV = ROOT / "legacy_model" / "data" / "split_manifest.csv"
CLASSES_JSON = ROOT / "legacy_model" / "data" / "classes.json"
DISEASES_JSON = ROOT / "data" / "diseases.json"

OUTPUT_DIR = EXP_DIR / "output"
CACHE_DIR = EXP_DIR / "cache"
FREEZE_MANIFEST = OUTPUT_DIR / "sample_freeze.json"
GROUP_A_RESULTS = OUTPUT_DIR / "group_a_results.json"
GROUP_B_RESULTS = OUTPUT_DIR / "group_b_results.json"
GROUP_C_RESULTS = OUTPUT_DIR / "group_c_results.json"
METRICS_JSON = OUTPUT_DIR / "metrics.json"
SAMPLE_CSV = OUTPUT_DIR / "per_sample_results.csv"
CONFUSION_CSV = OUTPUT_DIR / "confusion_matrices.csv"
REPORT_MD = OUTPUT_DIR / "report.md"

SEED = 42
SAMPLES_PER_CLASS = 2
TOTAL_SAMPLES = 16


@dataclass(frozen=True)
class ExperimentConfig:
    base_url: str = "https://api.deepseek.com"
    model: str = "deepseek-flash"
    max_tokens: int = 2048
    temperature: float = 0.0
    timeout: float = 60.0
    max_retries: int = 2


EXP = ExperimentConfig()


def load_api_key() -> str:
    key = os.environ.get("DEEPSEEK_API_KEY", "")
    if key:
        return key
    env_file = ROOT / ".env"
    if env_file.exists():
        for line in env_file.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line.startswith("DEEPSEEK_API_KEY="):
                val = line[len("DEEPSEEK_API_KEY="):].strip()
                if val and not val.startswith("#"):
                    return val.strip('"').strip("'")
    raise RuntimeError("未找到 DEEPSEEK_API_KEY：请在环境变量或 .env 文件中设置")


def load_classes():
    return json.loads(CLASSES_JSON.read_text(encoding="utf-8"))


def load_diseases():
    return json.loads(DISEASES_JSON.read_text(encoding="utf-8"))


def ensure_dirs():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    CACHE_DIR.mkdir(parents=True, exist_ok=True)