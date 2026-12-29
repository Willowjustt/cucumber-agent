import sys; sys.path.insert(0, '.')
from app import db, retrieval
from app.tools import search
db.init_db()
print('=== 已核实来源的病害 ===')
for name in ['炭疽病', '霜霉病', '蔓枯病']:
    d = db.get_disease_by_name_cn(name)
    info = retrieval.get_source_info(d, 1, 'cite')
    print(f'\n[{name}]')
    print(f'  source_title: {info["source_title"]}')
    print(f'  source_org: {info["source_org"]}')
    print(f'  source_url: {info["source_url"]}')
    print(f'  source_date: {info["source_date"]}')
    print(f'  verified_at: {info["verified_at"]}')
    print(f'  excerpt: {info["excerpt"][:50]}...')
print('\n=== 仍为待核实的病害 ===')
for name in ['细菌性萎蔫病', '腹腐病', '健康黄瓜', '健康叶片', '腐霉果腐病']:
    d = db.get_disease_by_name_cn(name)
    print(f'  {name}: {d["source_org"]}')
print('\n=== search.execute 炭疽病 返回来源 ===')
r = search.execute({'name_cn': '炭疽病'})
s = r['sources'][0]
print(f'  url: {s["source_url"]}')
print(f'  org: {s["source_org"]}')
print(f'  date: {s["source_date"]}')
print(f'  verified: {s["verified_at"]}')
print('  有查看原文链接' if s['source_url'] else '  无链接')
print('\n=== search.execute 蔓枯病 返回来源 ===')
r = search.execute({'name_cn': '蔓枯病'})
s = r['sources'][0]
print(f'  url: {s["source_url"]}')
print(f'  org: {s["source_org"]}')
print(f'  date: {s["source_date"]}')
print('  有查看原文链接' if s['source_url'] else '  无链接')