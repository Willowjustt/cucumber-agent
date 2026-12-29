import os
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _load_api_key() -> str:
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
    raise RuntimeError("未找到 DEEPSEEK_API_KEY：请在环境变量或项目根 .env 文件中设置")


@dataclass(frozen=True)
class LLMConfig:
    base_url: str = "https://api.deepseek.com"
    model: str = "deepseek-flash"
    thinking: bool = False
    max_tokens: int = 1024
    max_tool_rounds: int = 3
    max_retries: int = 2
    timeout: float = 30.0
    temperature: float = 0.3

    @property
    def api_key(self) -> str:
        return _load_api_key()


LLM = LLMConfig()