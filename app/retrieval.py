import jieba

from app import db


def search(query: str, top_n: int = 3) -> list[dict]:
    words = [w for w in jieba.lcut(query) if w.strip()]
    if not words:
        return []
    match = " OR ".join(words)
    try:
        return db.search_diseases_fts(match, top_n)
    except Exception:
        return []


def search_by_name(name_cn: str) -> dict | None:
    return db.get_disease_by_name_cn(name_cn)


def format_disease(d: dict) -> str:
    source_org = d.get("source_org") or "来源待核实"
    source_title = d.get("source_title") or ""
    source_url = d.get("source_url") or ""
    source_date = d.get("source_date") or ""
    source_line = f"> 资料来源：{source_org}"
    if source_title:
        source_line += f"｜{source_title}"
    if source_date:
        source_line += f"｜{source_date}"
    if source_url:
        source_line += f"｜{source_url}"
    return (
        f"【{d['name_cn']}（{d['name_en']}）】\n"
        f"{source_line}\n\n"
        f"**症状**：{d['symptoms']}\n"
        f"**病因**：{d['cause']}\n"
        f"**防治**：{d['treatment']}\n"
        f"**预防**：{d['prevention']}\n"
        f"**鉴别要点**：{d['diagnostic_points']}"
    )


def get_source_info(d: dict, idx: int = 0, role: str = "cite") -> dict:
    return {
        "id": idx,
        "name_cn": d.get("name_cn", ""),
        "source_title": d.get("source_title") or "",
        "source_org": d.get("source_org") or "来源待核实",
        "source_url": d.get("source_url") or "",
        "source_date": d.get("source_date") or "",
        "excerpt": d.get("excerpt") or "",
        "verified_at": d.get("verified_at") or "",
        "role": role,
    }