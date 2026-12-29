import base64
import csv
import io
import json
import re
from datetime import datetime
from pathlib import Path

from app import db

EXPORT_DIR = db.ROOT / "data" / "exports"
UPLOAD_DIR = db.ROOT / "uploads"


def _strip_md(text: str) -> str:
    if not text:
        return text
    text = re.sub(r"^#{1,6}\s*", "", text, flags=re.MULTILINE)
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    text = re.sub(r"^\|[-:\s|]+\|$", "", text, flags=re.MULTILINE)
    text = re.sub(r"^\|(.+)\|$", lambda m: m.group(1).replace("|", " | "), text, flags=re.MULTILINE)
    return text


def _esc(s: str) -> str:
    if not s:
        return ""
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _tool_hit_info(result_str: str) -> str:
    try:
        r = json.loads(result_str)
        if "diseases" in r:
            return f"命中{len(r['diseases'])}条: {', '.join(r['diseases'])}"
        if "disease" in r:
            return f"命中: {r['disease']}"
        if "ask" in r:
            return f"追问: {r['ask'][:30]}"
        if "label" in r:
            return f"分类: {r['label']} ({r.get('confidence', 0):.3f})"
    except Exception:
        pass
    return ""


def _fmt_time(ts: str) -> str:
    if not ts:
        return ""
    try:
        dt = datetime.fromisoformat(ts.replace("Z", ""))
        return dt.strftime("%H:%M:%S")
    except Exception:
        return ts


def _thumbnail_base64(image_id: str, width: int = 180) -> str:
    src = UPLOAD_DIR / image_id
    if not src.exists():
        return ""
    try:
        from PIL import Image
        img = Image.open(src)
        img.thumbnail((width, width * 3))
        buf = io.BytesIO()
        fmt = "JPEG" if img.mode == "RGB" else "PNG"
        if fmt == "JPEG":
            img = img.convert("RGB")
        img.save(buf, format=fmt, quality=85)
        b64 = base64.b64encode(buf.getvalue()).decode()
        mime = "image/jpeg" if fmt == "JPEG" else "image/png"
        return f'<img src="data:{mime};base64,{b64}" width="{width}"/>'
    except Exception:
        return ""


def _copy_images(image_ids: set, session_id: str) -> Path:
    dest = EXPORT_DIR / f"{session_id}_images"
    dest.mkdir(parents=True, exist_ok=True)
    for iid in image_ids:
        if not iid:
            continue
        src = UPLOAD_DIR / iid
        if src.exists():
            dst = dest / iid
            if not dst.exists():
                dst.write_bytes(src.read_bytes())
    return dest


def export_csv(session_id: str):
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    records = db.get_session_records(session_id)
    path = EXPORT_DIR / f"{session_id}.xls"
    s = records["session"]
    tcs = records["tool_calls"]
    msgs = records["messages"]
    usage = records["usage"]
    fbs = records.get("feedbacks", [])

    all_images = set()
    for m in msgs:
        if m.get("image_id"):
            all_images.add(m["image_id"])
    for fb in fbs:
        if fb.get("image_id"):
            all_images.add(fb["image_id"])
    _copy_images(all_images, session_id)

    rows: list[list] = []
    if s:
        rows.append(["会话信息", s["created_at"], s["id"], "", "", "", "", ""])
    if tcs:
        for t in tcs:
            rows.append([
                "工具调用", _fmt_time(t["created_at"]), f"轮{t['round']}", t["tool"],
                "成功" if t["success"] else "失败", f"{t['duration_ms']}ms",
                _tool_hit_info(t["result"]), "",
            ])
    for m in msgs:
        iid = m.get("image_id") or ""
        rows.append([
            "消息", _fmt_time(m["created_at"]), m["role"],
            _strip_md(m["content"]), iid, "", "", iid,
        ])
    for u in usage:
        rows.append([
            "用量", _fmt_time(u["created_at"]), f"轮{u['round']}",
            f"prompt={u['prompt_tokens']}", f"completion={u['completion_tokens']}",
            f"total={u['total_tokens']}", "", "",
        ])
    if usage:
        total = sum(u["total_tokens"] for u in usage)
        rows.append(["用量汇总", "", f"总token={total}", "", "", "", "", ""])
    for fb in fbs:
        iid = fb.get("image_id") or ""
        rows.append([
            "反馈", _fmt_time(fb["created_at"]), fb["status"],
            f"{fb['predicted_label_cn']}({fb['predicted_label']}) {fb['confidence']:.3f}",
            iid, fb.get("reason") or "", "", iid,
        ])

    html = _build_html(rows, tcs)
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        f.write(html)

    csv_path = EXPORT_DIR / f"{session_id}.csv"
    with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["类别", "时间", "字段1", "字段2", "字段3", "字段4", "字段5", "图片"])
        for row in rows:
            w.writerow(row)

    return path


def _build_html(rows, tcs):
    tool_chain = ""
    if tcs:
        parts = []
        for t in tcs:
            status = "✓" if t["success"] else "✗"
            parts.append(f"{status} {t['tool']} ({t['duration_ms']}ms)")
        tool_chain = "  →  ".join(parts)

    body_rows = ""
    for row in rows:
        cells = ""
        for i, c in enumerate(row):
            if i == 7 and c:
                thumb = _thumbnail_base64(c)
                if thumb:
                    cells += f'<td>{thumb}</td>'
                else:
                    cells += f'<td>{_esc(c)}</td>'
            else:
                cells += f'<td>{_esc(str(c))}</td>'
        body_rows += f"<tr>{cells}</tr>\n"

    return f"""<!DOCTYPE html>
<html xmlns:o="urn:schemas-microsoft-com:office:office"
      xmlns:x="urn:schemas-microsoft-com:office:excel"
      xmlns="http://www.w3.org/TR/REC-html40">
<head>
<meta charset="UTF-8">
<!--[if gte mso 9]><xml>
<x:ExcelWorkbook><x:ExcelWorksheets><x:ExcelWorksheet>
<x:Name>会话记录</x:Name><x:WorksheetOptions><x:DisplayGridlines/></x:WorksheetOptions>
</x:ExcelWorksheet></x:ExcelWorksheets></x:ExcelWorkbook>
</xml><![endif]-->
<style>
td {{ font-family: "Microsoft YaHei", sans-serif; font-size: 11pt; vertical-align: top; }}
tr {{ height: auto; }}
</style>
</head>
<body>
<table border="1" cellspacing="0" cellpadding="4">
<tr style="background:#D6E4FF;font-weight:bold;">
<th>类别</th><th width="80">时间</th><th width="60">轮次/角色</th>
<th width="120">工具/内容</th><th width="60">状态</th><th width="70">耗时/Token</th><th>命中信息</th><th width="200">图片</th>
</tr>
<tr><td colspan="8" style="background:#F0F7FF;font-weight:bold;">工具链：{_esc(tool_chain)}</td></tr>
{body_rows}
</table>
</body>
</html>"""