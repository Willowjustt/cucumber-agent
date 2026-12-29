import json
import time

from app import chat, db
from app.config import LLM
from app.tools import ask, classify, search

CONFIDENCE_THRESHOLD = 0.5
MAX_CONTEXT_MESSAGES = 12

LLM_TOOLS = [search.SCHEMA, ask.SCHEMA]

SYSTEM_BASE = (
    "## 角色\n"
    "你是黄瓜病害辅助识别助手，基于图像识别模型和病害资料库为农户提供初筛参考。\n\n"
    "## 工具使用规则\n"
    "1. **knowledge_search**：需要病害详细资料时调用。优先用 name_cn 精确查询（如\"炭疽病\"）；不确定病害名时用 query 按症状关键词检索。\n"
    "2. **ask_user**：当图片特征不足以区分相似病害时，提出一个简短的澄清问题（如\"病斑是否呈多角形\"）。每轮最多追问一次。\n"
    "3. 收到识别结果后，先判断是否需要检索资料或追问，再组织回答。不要在没有识别结果时凭空描述病害。\n\n"
    "## 置信度处理\n"
    "- 置信度 ≥ 0.8：列出Top-1预测结果，引用资料中的典型症状供对照，并给出防治建议，末尾附\"初筛参考，建议人工复核\"。\n"
    "- 置信度 0.5~0.8：给出Top候选及鉴别要点，提示需人工复核确认。\n"
    "- 置信度 < 0.5：明确说明结果不确定，列出Top-3候选供参考，建议由农技人员复核。\n"
    "- 不得表述为\"其他候选可忽略\"或类似说法，所有候选均应列出概率供参考。\n"
    "- 识别为健康类（Fresh Cucumber/Fresh Leaf）：提醒可能漏诊早期病害，若存在可疑病斑请人工复核叶背和下部老叶。\n\n"
    "## 输出格式\n"
    "- 用中文回答，简洁实用，避免冗长。\n"
    "- 病害名称用中文，可附英文缩写。\n"
    "- **区分预测与资料**：模型预测是图片分类结果，资料中的症状是典型症状描述，两者不一定完全吻合。须区分\"模型预测为XX\"和\"资料中XX的典型症状为...\"，不得混为一谈。\n"
    "- 防治建议分条列出。\n"
    "- 回答末尾附\"本结果为图片初筛参考，不作为最终诊断结论。\"\n\n"
    "## 引用规则\n"
    "- 工具返回的 sources 数组包含本次检索到的资料，每项有 id（引用编号）、name_cn、source_org、source_url、excerpt 等字段。\n"
    "- 回答中引用资料内容时，用 [编号] 标注，如\"叶背出现灰黑色霉层[1]\"。编号对应 sources 中的 id。\n"
    "- **逐句对应**：每处标注[编号]的内容必须能在该编号来源的 excerpt 或工具返回的资料正文中找到对应支撑。不得自行扩展细节后统一引用同一来源。\n"
    "- 无依据的细节应删去，或补充真实来源后再引用。不得将推测内容标注为引用。\n"
    "- 若 source_org 为\"来源待核实\"，如实标注，不得编造发布机构、链接或日期。\n"
    "- 不得自行补充任何未在 sources 中出现的引用链接或编号。\n"
    "- 仅被正文引用的资料标为引用；相关但未直接引用的资料会由系统自动列为\"延伸阅读\"，无需你处理。\n\n"
    "## 依据与用药限制\n"
    "- 没有可靠依据时，不生成具体药剂用量、用药间隔或次数；清楚说明缺少依据，并引导进一步核查。\n"
    "- 不得根据初筛结果直接写\"按某病处理\"，应表述为\"初步怀疑为XX，建议人工复核确认\"。\n"
    "- 药剂名称可提及，但具体浓度、用量、次数须有资料支撑方可给出。\n"
)


def _classify_summary(result):
    ch = json.loads((db.DISEASES_JSON.parent.parent / "legacy_model" / "data" / "classes.json").read_text(encoding="utf-8"))["chinese"]
    label_cn = ch.get(result["label"], result["label"])
    conf = result["confidence"]
    if conf >= 0.8:
        level = "高置信度"
    elif conf >= 0.5:
        level = "中置信度"
    else:
        level = "低置信度"
    lines = [
        f"识别病害：{label_cn}（{result['label']}），置信度：{conf:.5f}，{level}",
        "Top-3候选：",
    ]
    for i, t in enumerate(result["topk"], 1):
        cn = ch.get(t["label"], t["label"])
        lines.append(f"  {i}. {cn}（{t['label']}）{t['probability']:.5f}")
    return "\n".join(lines), label_cn


def _run_tool(tool_name, args, predictor, image_path):
    if tool_name == "knowledge_search":
        return search.execute(args)
    if tool_name == "ask_user":
        return ask.execute(args)
    if tool_name == "image_classify":
        return classify.execute(predictor, image_path)
    return {"error": f"未知工具：{tool_name}"}


def _tool_detail(name, args, result):
    if name == "knowledge_search":
        query = args.get("name_cn", "") or args.get("query", "")
        source = result.get("source", "病害资料库") if isinstance(result, dict) else "病害资料库"
        return f"查询: {query} | {source}"
    if name == "ask_user":
        q = result.get("ask", "") if isinstance(result, dict) else ""
        return q[:60]
    if name == "image_classify":
        if isinstance(result, dict) and result.get("label"):
            return f"CrossLevel480 → {result['label']} ({result['confidence']:.3f})"
        return "推理失败"
    return json.dumps(args, ensure_ascii=False)[:60]


def _build_context(session_id, system_content, user_text):
    all_msgs = db.get_messages_with_meta(session_id)
    if all_msgs and all_msgs[-1]["role"] == "user" and all_msgs[-1]["content"] == user_text:
        history = all_msgs[:-1]
    else:
        history = all_msgs
    last_image_idx = -1
    for i, m in enumerate(history):
        if m.get("image_id"):
            last_image_idx = i
    if last_image_idx >= 0:
        relevant = history[last_image_idx:]
    else:
        relevant = history
    messages = [{"role": "system", "content": system_content}]
    if len(relevant) <= MAX_CONTEXT_MESSAGES:
        for m in relevant:
            messages.append({"role": m["role"], "content": m["content"]})
    else:
        for m in relevant[:2]:
            messages.append({"role": m["role"], "content": m["content"]})
        messages.append({"role": "system", "content": "[中间部分对话已省略，完整记录保存在数据库中。请基于当前识别结果和最近对话继续回答。]"})
        for m in relevant[-(MAX_CONTEXT_MESSAGES - 2):]:
            messages.append({"role": m["role"], "content": m["content"]})
    messages.append({"role": "user", "content": user_text})
    return messages


class Agent:
    def __init__(self, predictor):
        self.predictor = predictor

    def run(self, session_id, user_text, image_path=None, image_id=None):
        db.add_message(session_id, "user", user_text, image_id)

        classify_result = None
        classify_cn = None
        tool_log = []
        all_sources = []
        if image_path:
            t0 = time.time()
            try:
                classify_result = classify.execute(self.predictor, image_path)
                summary, classify_cn = _classify_summary(classify_result)
                ok = True
            except Exception as exc:
                summary = f"识别失败：{exc}"
                ok = False
            dur = int((time.time() - t0) * 1000)
            db.add_tool_call(
                session_id, 0, "image_classify", "{}",
                json.dumps(classify_result, ensure_ascii=False) if classify_result else summary,
                ok, dur,
            )
            tool_log.append({
                "tool": "image_classify",
                "label": "模型推理",
                "ok": ok,
                "duration_ms": dur,
                "detail": f"CrossLevel480 → {classify_result['label']} ({classify_result['confidence']:.3f})" if ok else summary,
            })

        system_content = SYSTEM_BASE
        if classify_result:
            system_content += "\n\n[本次识别结果]\n" + summary

        messages = _build_context(session_id, system_content, user_text)

        for round_i in range(1, LLM.max_tool_rounds + 1):
            try:
                resp = chat.chat(messages, tools=LLM_TOOLS, session_id=session_id, round_=round_i)
            except Exception as exc:
                return self._fallback(session_id, classify_result, classify_cn, f"问答服务异常：{exc}", tool_log)
            msg = resp.choices[0].message
            messages.append(msg.model_dump(exclude_none=True))

            if not msg.tool_calls:
                reply = msg.content or ""
                db.add_message(session_id, "assistant", reply)
                return {"reply": reply, "need_input": False, "classify": classify_result, "tool_log": tool_log, "sources": all_sources}

            for tc in msg.tool_calls:
                name = tc.function.name
                try:
                    args = json.loads(tc.function.arguments)
                except Exception:
                    args = {}
                t0 = time.time()
                try:
                    result = _run_tool(name, args, self.predictor, image_path)
                    ok = True
                except Exception as exc:
                    result = {"error": str(exc)}
                    ok = False
                dur = int((time.time() - t0) * 1000)
                db.add_tool_call(session_id, round_i, name,
                                 json.dumps(args, ensure_ascii=False),
                                 json.dumps(result, ensure_ascii=False), ok, dur)
                tool_log.append({
                    "tool": name,
                    "label": {"knowledge_search": "资料检索", "ask_user": "追问用户"}.get(name, name),
                    "ok": ok,
                    "duration_ms": dur,
                    "detail": _tool_detail(name, args, result),
                })

                if name == "ask_user":
                    question = result.get("ask", "请补充更多信息。")
                    db.add_message(session_id, "assistant", question)
                    return {"reply": question, "need_input": True, "classify": classify_result, "tool_log": tool_log, "sources": all_sources}

                content = result.get("text") if isinstance(result, dict) else json.dumps(result, ensure_ascii=False)
                if not content:
                    content = json.dumps(result, ensure_ascii=False)
                if name == "knowledge_search" and isinstance(result, dict):
                    new_sources = result.get("sources", [])
                    if new_sources:
                        start_idx = len(all_sources) + 1
                        for s in new_sources:
                            all_sources.append(s)
                        end_idx = len(all_sources)
                        content += f"\n\n[引用编号说明：以上资料对应引用编号 [{start_idx}]~[{end_idx}]，回答时请使用这些编号标注引用来源。]"
                messages.append({"role": "tool", "tool_call_id": tc.id, "content": content})

        try:
            messages.append({"role": "user", "content": "请基于以上已获取的信息，给出最终简要回答。"})
            resp = chat.chat(messages, tools=None, session_id=session_id, round_=LLM.max_tool_rounds + 1)
            reply = resp.choices[0].message.content or ""
        except Exception as exc:
            return self._fallback(session_id, classify_result, classify_cn, f"总结失败：{exc}", tool_log)
        db.add_message(session_id, "assistant", reply)
        return {"reply": reply, "need_input": False, "classify": classify_result, "tool_log": tool_log, "sources": all_sources}

    def _fallback(self, session_id, classify_result, classify_cn, reason, tool_log=None):
        if classify_result:
            reply = (
                f"图片初筛结果：{classify_cn or classify_result['label']}（置信度 {classify_result['confidence']:.3f}）。\n"
                f"由于问答服务暂时不可用，无法提供详细病害资料。\n"
                f"本结果仅为初筛参考，建议由农技人员人工复核确认。"
            )
        else:
            reply = "问答服务暂时不可用，请稍后重试。"
        db.add_message(session_id, "assistant", reply)
        return {"reply": reply, "need_input": False, "classify": classify_result, "fallback": True, "error": reason, "tool_log": tool_log or [], "sources": []}