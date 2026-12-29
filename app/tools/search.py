SCHEMA = {
    "type": "function",
    "function": {
        "name": "knowledge_search",
        "description": "检索黄瓜病害资料库，获取病害的症状、病因、防治、预防和鉴别要点。优先按中文名精确查询；不确定病害名时按症状关键词检索。",
        "parameters": {
            "type": "object",
            "properties": {
                "name_cn": {"type": "string", "description": "病害中文名（如：炭疽病、霜霉病、细菌性枯萎病）。提供时精确查询该病害完整资料。"},
                "query": {"type": "string", "description": "症状或关键词检索文本（如：叶片出现多角形黄斑）。当不确定具体病害名时使用。"},
            },
            "required": [],
        },
    },
}


def execute(args):
    from app import retrieval

    name_cn = args.get("name_cn")
    if name_cn:
        d = retrieval.search_by_name(name_cn)
        if d:
            return {"found": True, "text": retrieval.format_disease(d), "disease": d["name_cn"], "source": "病害资料库（精确匹配）", "match_type": "exact", "sources": [retrieval.get_source_info(d, 1, "cite")]}
    query = args.get("query") or name_cn or ""
    if query:
        results = retrieval.search(query, top_n=3)
        if results:
            srcs = []
            for j, r in enumerate(results, 1):
                srcs.append(retrieval.get_source_info(r, j, "cite" if j == 1 else "related"))
            return {
                "found": True,
                "text": "\n\n".join(retrieval.format_disease(r) for r in results),
                "diseases": [r["name_cn"] for r in results],
                "source": f"病害资料库（FTS5检索，命中{len(results)}条）",
                "match_type": "fts",
                "sources": srcs,
            }
    return {"found": False, "text": "未检索到相关病害资料。", "source": "病害资料库", "match_type": "none", "sources": []}