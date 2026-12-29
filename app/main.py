import json
import sys
import threading
import uuid
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "legacy_model"))
from predictor import Predictor  # noqa: E402

from app import db, export  # noqa: E402
from app.agent import Agent  # noqa: E402
from app.schemas import PredictResponse  # noqa: E402

UPLOAD_DIR = ROOT / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

CLASSES_DOC = json.loads(
    (ROOT / "legacy_model" / "data" / "classes.json").read_text(encoding="utf-8")
)
CHINESE = CLASSES_DOC["chinese"]

ALLOWED_EXT = {".jpg", ".jpeg", ".png", ".webp"}
MAX_SIZE = 15 * 1024 * 1024

predictor: Predictor | None = None
agent_instance: Agent | None = None
infer_lock = threading.Lock()


@asynccontextmanager
async def lifespan(app: FastAPI):
    global predictor, agent_instance
    db.init_db()
    predictor = Predictor(threads=2)
    agent_instance = Agent(predictor)
    yield


app = FastAPI(title="黄瓜病害辅助识别 Agent", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=str(ROOT / "static")), name="static")


@app.get("/")
def index():
    return FileResponse(str(ROOT / "static" / "index.html"))


def _save_upload(file: UploadFile) -> tuple[Path, str]:
    ext = Path(file.filename or "").suffix.lower()
    if ext not in ALLOWED_EXT:
        raise HTTPException(400, f"不支持的图片格式：{ext}，仅支持 jpg/jpeg/png/webp")
    data = file.file.read()
    if not 0 < len(data) <= MAX_SIZE:
        raise HTTPException(400, "图片大小须在 1 字节至 15MB 之间")
    image_id = f"{uuid.uuid4().hex}{ext}"
    path = UPLOAD_DIR / image_id
    path.write_bytes(data)
    return path, image_id


def _render_classify(c: dict) -> dict:
    return {
        "label": c["label"],
        "label_cn": CHINESE.get(c["label"], c["label"]),
        "confidence": c["confidence"],
        "topk": [
            {
                "label": t["label"],
                "label_cn": CHINESE.get(t["label"], t["label"]),
                "probability": t["probability"],
            }
            for t in c["topk"]
        ],
    }


@app.post("/api/predict", response_model=PredictResponse)
def predict(file: UploadFile = File(...)):
    save_path, image_id = _save_upload(file)
    try:
        with infer_lock:
            result = predictor.predict(save_path, topk=3)
    except Exception as exc:
        raise HTTPException(500, f"推理失败：{exc}")
    topk = [
        {"label": item["label"], "label_cn": CHINESE.get(item["label"], item["label"]), "probability": item["probability"]}
        for item in result["topk"]
    ]
    return PredictResponse(
        image=image_id,
        label=result["label"],
        label_cn=CHINESE.get(result["label"], result["label"]),
        confidence=result["confidence"],
        topk=topk,
        classes=result["classes"],
        probabilities=result["probabilities"],
    )


@app.post("/api/session")
def new_session():
    return {"session_id": db.create_session()}


@app.post("/api/chat")
def chat(
    session_id: str = Form(...),
    text: str = Form(...),
    file: UploadFile | None = File(None),
):
    image_path = None
    image_id = None
    if file and file.filename:
        image_path, image_id = _save_upload(file)
    try:
        with infer_lock:
            result = agent_instance.run(session_id, text, image_path, image_id)
    except Exception as exc:
        raise HTTPException(500, f"处理失败：{exc}")
    if result.get("classify"):
        result["classify_render"] = _render_classify(result["classify"])
    if image_id:
        result["image_id"] = image_id
    return result


@app.get("/api/export")
def export_csv(session_id: str):
    records = db.get_session_records(session_id)
    if not records["session"]:
        raise HTTPException(404, "会话不存在")
    path = export.export_csv(session_id)
    return FileResponse(str(path), filename=f"青叶助手_会话记录.xls", media_type="application/vnd.ms-excel; charset=utf-8")

@app.post("/api/feedback")
def submit_feedback(
    session_id: str = Form(...),
    image_id: str = Form(...),
    predicted_label: str = Form(...),
    predicted_label_cn: str = Form(...),
    confidence: float = Form(...),
    reason: str = Form(...),
):
    try:
        fid = db.add_feedback(session_id, image_id, predicted_label, predicted_label_cn, confidence, reason)
        return {"ok": True, "feedback_id": fid, "message": "已记录"}
    except Exception as exc:
        return JSONResponse(status_code=500, content={"ok": False, "message": f"保存失败：{exc}"})


@app.get("/api/feedback")
def get_feedback(session_id: str):
    return {"feedbacks": db.get_feedbacks(session_id)}