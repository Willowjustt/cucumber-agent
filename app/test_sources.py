"""来源卡片机制测试 - 验证引用编号、来源字段、cite/role区分、无来源降级"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app import db, retrieval
from app.tools import search

PASS = 0
FAIL = 0

def check(name, cond, detail=""):
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"  ✓ {name}")
    else:
        FAIL += 1
        print(f"  ✗ {name} {detail}")

print("=== 来源卡片机制测试 ===\n")

print("[1] diseases.json 字段完整性")
data = json.loads((ROOT / "data" / "diseases.json").read_text(encoding="utf-8"))
check("共8条病害", len(data["diseases"]) == 8, f"实际{len(data['diseases'])}条")
for d in data["diseases"]:
    has_excerpt = "excerpt" in d and len(d["excerpt"]) > 0
    has_verified = "verified_at" in d
    check(f"{d['name_cn']}有excerpt", has_excerpt, f"excerpt={d.get('excerpt','')[:20]}")
    check(f"{d['name_cn']}有verified_at", has_verified)

print("\n[2] 数据库表字段")
db.init_db()
conn = db.get_conn()
cols = [r[1] for r in conn.execute("PRAGMA table_info(diseases)").fetchall()]
check("diseases表有excerpt列", "excerpt" in cols, f"cols={cols}")
check("diseases表有verified_at列", "verified_at" in cols, f"cols={cols}")

print("\n[3] get_source_info 返回完整字段")
d = db.get_disease_by_name_cn("炭疽病")
info = retrieval.get_source_info(d, idx=5, role="cite")
check("有id字段", info.get("id") == 5, f"id={info.get('id')}")
check("有name_cn", info.get("name_cn") == "炭疽病")
check("有excerpt", len(info.get("excerpt", "")) > 0, f"excerpt={info.get('excerpt','')[:30]}")
check("有verified_at", "verified_at" in info)
check("有role", info.get("role") == "cite")
check("来源机构与当前资料一致且已填写", bool(d.get("source_org")) and d["source_org"] != "来源待核实" and info.get("source_org") == d["source_org"])

print("\n[4] search.execute 精确查询（name_cn）")
result = search.execute({"name_cn": "霜霉病"})
check("found=True", result.get("found") is True)
check("match_type=exact", result.get("match_type") == "exact")
srcs = result.get("sources", [])
check("sources非空", len(srcs) == 1, f"len={len(srcs)}")
if srcs:
    check("id=1", srcs[0].get("id") == 1, f"id={srcs[0].get('id')}")
    check("role=cite", srcs[0].get("role") == "cite", f"role={srcs[0].get('role')}")
    check("有excerpt", len(srcs[0].get("excerpt", "")) > 0)
    check("name_cn=霜霉病", srcs[0].get("name_cn") == "霜霉病")

print("\n[5] search.execute 关键词检索（query）- 区分cite/related")
result = search.execute({"query": "叶片病斑霉层Gummy"})
check("found=True", result.get("found") is True)
check("match_type=fts", result.get("match_type") == "fts")
srcs = result.get("sources", [])
check("sources多条", len(srcs) >= 1, f"len={len(srcs)}")
if len(srcs) >= 1:
    check("第一条role=cite", srcs[0].get("role") == "cite", f"role={srcs[0].get('role')}")
if len(srcs) >= 2:
    check("第二条role=related", srcs[1].get("role") == "related", f"role={srcs[1].get('role')}")
    check("第二条id=2", srcs[1].get("id") == 2, f"id={srcs[1].get('id')}")

print("\n[6] search.execute 无结果 - 降级")
result = search.execute({"query": "xyzrandomnonexistent"})
check("found=False", result.get("found") is False)
check("sources为空数组", result.get("sources") == [], f"sources={result.get('sources')}")

print("\n[7] agent.py 系统提示词含引用规则和依据限制")
from app.agent import SYSTEM_BASE
check("含sources数组说明", "sources 数组" in SYSTEM_BASE)
check("含[编号]引用", "[编号]" in SYSTEM_BASE)
check("含延伸阅读", "延伸阅读" in SYSTEM_BASE)
check("含依据与用药限制", "依据与用药限制" in SYSTEM_BASE)
check("含不生成具体药剂用量", "不生成具体药剂用量" in SYSTEM_BASE)
check("含不得按某病处理", "按某病处理" in SYSTEM_BASE)
check("含不得编造发布机构", "不得编造发布机构" in SYSTEM_BASE)

print("\n[8] format_disease 输出来源标注行")
d = db.get_disease_by_name_cn("炭疽病")
text = retrieval.format_disease(d)
check("含资料来源行", "资料来源" in text)
check("含当前资料机构及原文链接", bool(d.get("source_url")) and d["source_url"].startswith("https://") and d["source_org"] in text and d["source_url"] in text)

print(f"\n=== 结果：{PASS} 通过，{FAIL} 失败 ===")
sys.exit(0 if FAIL == 0 else 1)