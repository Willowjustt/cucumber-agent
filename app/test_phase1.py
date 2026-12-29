import json
from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app

EXPECTED = {
    "label": "Anthracnose",
    "confidence": 0.9940013289451599,
}

with TestClient(app) as client:
    sample = Path("legacy_model/program/assets/sample_1.jpg")
    with open(sample, "rb") as f:
        resp = client.post(
            "/api/predict",
            files={"file": ("sample_1.jpg", f, "image/jpeg")},
        )
    print("HTTP status:", resp.status_code)
    data = resp.json()
    print(json.dumps(data, ensure_ascii=False, indent=2))

    ok = (
        resp.status_code == 200
        and data["label"] == EXPECTED["label"]
        and abs(data["confidence"] - EXPECTED["confidence"]) < 1e-12
        and data["topk"][0]["label"] == EXPECTED["label"]
        and data["label_cn"] == "炭疽病"
        and len(data["topk"]) == 3
    )
    print("\n核对结果:", "通过" if ok else "不一致")
    print("  label   :", data["label"], "==", EXPECTED["label"])
    print("  conf    :", data["confidence"], "==", EXPECTED["confidence"])
    print("  label_cn:", data["label_cn"])
    print("  topk数  :", len(data["topk"]))