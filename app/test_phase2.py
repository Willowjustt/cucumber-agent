import json
from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app

with TestClient(app) as client:
    sid = client.post("/api/session").json()["session_id"]
    print("会话:", sid)

    sample = Path("legacy_model/program/assets/sample_1.jpg")
    with open(sample, "rb") as f:
        r1 = client.post(
            "/api/chat",
            data={"session_id": sid, "text": "请识别图片中的黄瓜病害并给出说明。"},
            files={"file": ("sample_1.jpg", f, "image/jpeg")},
        )
    print("\n=== 第1轮(上传图片) ===")
    print("status:", r1.status_code)
    d1 = r1.json()
    print(json.dumps(d1, ensure_ascii=False, indent=2)[:1500])
    if d1.get("classify_render"):
        c = d1["classify_render"]
        print(f"\n识别: {c['label_cn']} ({c['label']}) conf={c['confidence']:.5f}")

    r2 = client.post(
        "/api/chat",
        data={"session_id": sid, "text": "这种病怎么防治？和哪些病容易混淆？"},
    )
    print("\n=== 第2轮(追问) ===")
    print("status:", r2.status_code)
    d2 = r2.json()
    print("reply:", d2.get("reply", ""))

    r3 = client.get("/api/export", params={"session_id": sid})
    print("\n=== 导出CSV ===")
    print("status:", r3.status_code, "content-type:", r3.headers.get("content-type"))
    print(r3.text[:600])

    from app import db
    rec = db.get_session_records(sid)
    print("\n=== 会话记录统计 ===")
    print("消息数:", len(rec["messages"]))
    print("工具调用数:", len(rec["tool_calls"]))
    for t in rec["tool_calls"]:
        print(f"  轮{t['round']} {t['tool']} 成功={t['success']} 耗时{t['duration_ms']}ms")
    print("用量记录数:", len(rec["usage"]))
    for u in rec["usage"]:
        print(f"  轮{u['round']} prompt={u['prompt_tokens']} completion={u['completion_tokens']} total={u['total_tokens']}")