import sys
import json
import os
import csv
from pathlib import Path
from unittest.mock import patch, MagicMock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "legacy_model"))

from app import db, export, retrieval
from app.tools import search, classify, ask
from app.agent import Agent, _build_context, MAX_CONTEXT_MESSAGES

PY = r"D:\yolo\envs\cucumber-yolo\python.exe"
SAMPLE_DIR = ROOT / "legacy_model" / "program" / "assets"
CLASSES_JSON = json.loads((ROOT / "legacy_model" / "data" / "classes.json").read_text(encoding="utf-8"))
CHINESE = CLASSES_JSON["chinese"]

passed = 0
failed = 0


def check(name, condition, detail=""):
    global passed, failed
    if condition:
        passed += 1
        print(f"  ✓ {name}")
    else:
        failed += 1
        print(f"  ✗ {name} {detail}")


def test_model_inference():
    print("\n[1] 模型推理（本地）")
    from predictor import Predictor
    pred = Predictor(threads=2)
    for img_name in ["sample_0.jpg", "sample_1.jpg", "sample_2.jpg"]:
        path = SAMPLE_DIR / img_name
        if not path.exists():
            continue
        r = pred.predict(path, topk=3)
        check(f"{img_name} → {r['label']} ({r['confidence']:.4f})",
              r["label"] in CHINESE and 0 <= r["confidence"] <= 1)
    check("Top-3返回3个结果", len(pred.predict(SAMPLE_DIR / "sample_0.jpg", topk=3)["topk"]) == 3)


def test_knowledge_search():
    print("\n[2] 知识检索")
    r = search.execute({"name_cn": "炭疽病"})
    check("精确查询炭疽病", r.get("found") is True and "炭疽病" in r.get("text", ""))
    check("精确查询有source", "source" in r and "精确匹配" in r["source"])

    r = search.execute({"query": "叶片黄斑多角形"})
    check("关键词检索", r.get("found") is True)

    r = search.execute({"query": "zzzzz_no_match_xxxxx"})
    check("无资料返回not found", r.get("found") is False)

    r = search.execute({"name_cn": "霜霉病"})
    check("查询霜霉病", r.get("found") is True)
    check("资料含来源标注", "资料来源" in r.get("text", ""))


def test_context_management():
    print("\n[3] 上下文窗口管理")
    db.init_db()
    sid = db.create_session()

    db.add_message(sid, "user", "请识别图片中的黄瓜病害并给出说明。", "img001.jpg")
    db.add_message(sid, "assistant", "识别结果：炭疽病，置信度0.99。")
    for i in range(10):
        db.add_message(sid, "user", f"第{i+1}个问题")
        db.add_message(sid, "assistant", f"第{i+1}个回答")

    msgs = _build_context(sid, "system", "最新问题")
    roles = [m["role"] for m in msgs]
    check("上下文含system", roles[0] == "system")
    check("上下文以user结尾", roles[-1] == "user")
    check("上下文末尾是最新问题", msgs[-1]["content"] == "最新问题")
    check("上下文有截断提示", any("已省略" in m.get("content", "") for m in msgs))
    check(f"上下文消息数≤{MAX_CONTEXT_MESSAGES + 3}", len(msgs) <= MAX_CONTEXT_MESSAGES + 3)

    db.add_message(sid, "user", "请识别这张新图片。", "img002.jpg")
    db.add_message(sid, "assistant", "识别结果：霜霉病。")
    db.add_message(sid, "user", "怎么防治？")

    msgs2 = _build_context(sid, "system", "防治建议呢？")
    contents = [m["content"] for m in msgs2]
    check("换图后不含旧图信息", "炭疽病" not in " ".join(contents))
    check("换图后含新图信息", "霜霉病" in " ".join(contents))


def test_fallback():
    print("\n[4] API不可用降级")
    db.init_db()
    sid = db.create_session()
    from predictor import Predictor
    pred = Predictor(threads=2)
    agent = Agent(pred)

    img_path = SAMPLE_DIR / "sample_0.jpg"
    with patch("app.chat.chat") as mock_chat:
        mock_chat.side_effect = Exception("API连接失败")
        result = agent.run(sid, "请识别图片中的黄瓜病害并给出说明。", img_path, "test.jpg")

    check("降级返回fallback标记", result.get("fallback") is True)
    check("降级仍含分类结果", result.get("classify") is not None)
    check("降级提示人工复核", "人工复核" in result.get("reply", ""))
    check("降级含tool_log", "tool_log" in result and len(result["tool_log"]) > 0)


def test_export():
    print("\n[5] CSV导出")
    db.init_db()
    sid = db.create_session()
    db.add_message(sid, "user", "请识别图片中的黄瓜病害。", "test.jpg")
    db.add_message(sid, "assistant", "识别结果：炭疽病。建议人工复核。")
    db.add_tool_call(sid, 0, "image_classify", "{}", json.dumps({"label": "Anthracnose", "confidence": 0.99}), True, 56)
    db.add_tool_call(sid, 1, "knowledge_search", json.dumps({"name_cn": "炭疽病"}), json.dumps({"found": True, "disease": "炭疽病"}), True, 3)
    db.add_usage(sid, 1, 500, 100, 600)

    path = export.export_csv(sid)
    check("导出文件存在", path.exists())

    with open(path, encoding="utf-8-sig") as f:
        rows = list(csv.reader(f))
    check("导出含表头", rows[0][0] == "类别")
    categories = [r[0] for r in rows]
    check("导出含工具链", "工具链" in categories)
    check("导出含工具调用", "工具调用" in categories)
    check("导出含用量汇总", "用量汇总" in categories)

    tool_rows = [r for r in rows if r[0] == "工具调用"]
    check("工具调用有2条", len(tool_rows) == 2)
    check("工具调用含命中信息", any("炭疽病" in r[4] for r in tool_rows))


def test_agent_tool_detail():
    print("\n[6] 工具详情格式")
    from app.agent import _tool_detail
    d = _tool_detail("knowledge_search", {"name_cn": "炭疽病"}, {"source": "病害资料库（精确匹配）", "found": True})
    check("检索详情含查询和来源", "炭疽病" in d and "精确匹配" in d)

    d = _tool_detail("image_classify", {}, {"label": "Anthracnose", "confidence": 0.991})
    check("推理详情含模型和结果", "CrossLevel480" in d and "Anthracnose" in d)

    d = _tool_detail("ask_user", {"question": "病斑颜色？"}, {"ask": "病斑颜色？"})
    check("追问详情含问题", "病斑颜色" in d)


def main():
    print("=" * 50)
    print("  端到端测试（本地可验证部分）")
    print("=" * 50)
    db.init_db()
    test_model_inference()
    test_knowledge_search()
    test_context_management()
    test_fallback()
    test_export()
    test_agent_tool_detail()
    print()
    print("=" * 50)
    print(f"  结果：{passed} 通过，{failed} 失败")
    print("=" * 50)
    print()
    print("需用户在终端验证（需API调用）：")
    print("  - 正常识别+LLM问答")
    print("  - 健康类追问（ask_user工具）")
    print("  - 连续多轮问答（上下文管理）")
    print("  - 换图后新识别")
    return failed == 0


if __name__ == "__main__":
    ok = main()
    sys.exit(0 if ok else 1)