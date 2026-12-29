import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import load_diseases


def _build_class_definitions():
    data = load_diseases()
    lines = []
    for d in data["diseases"]:
        lines.append(f"- {d['name_en']} ({d['name_cn']}): {d['symptoms']}")
    return "\n".join(lines)


_cache = {}


def get_class_definitions():
    if "defs" not in _cache:
        _cache["defs"] = _build_class_definitions()
    return _cache["defs"]


SYSTEM_PROMPT_TEMPLATE = """You are a cucumber disease identification assistant. You will be given an image of a cucumber plant (leaf, fruit, or stem) and must classify it into exactly one of the following 8 categories.

Categories:
{class_definitions}

Instructions:
1. Examine the image carefully for disease symptoms.
2. Choose the single most likely category.
3. Respond ONLY in JSON format with these fields:
   - "predicted_class": the English category name (must be exactly one of the 8 listed above)
   - "confidence": your confidence score from 0.0 to 1.0
   - "reasoning": a brief explanation (max 1 sentence, under 50 words)"""


def build_system_prompt():
    return SYSTEM_PROMPT_TEMPLATE.format(class_definitions=get_class_definitions())


def build_b_user_text():
    return "Please classify this cucumber image into one of the 8 categories listed above."


def build_c_user_text(a_probabilities):
    probs_str = "\n".join(
        f"  - {p['label']}: {p['probability']:.4f}" for p in a_probabilities
    )
    return (
        "A preliminary image classification model has analyzed this image and produced "
        "the following probability estimates for all 8 categories (note: this model may be inaccurate):\n\n"
        f"{probs_str}\n\n"
        "Please use this as a reference along with your own visual analysis to classify "
        "this cucumber image into one of the 8 categories listed above."
    )