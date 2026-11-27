# -*- coding: utf-8 -*-
import importlib.util, json
spec = importlib.util.spec_from_file_location('lb', '鲁班取数.py')
lb = importlib.util.module_from_spec(spec); spec.loader.exec_module(lb)

rows = lb.evidence('Q_S3', level='A')
keys = []
for r in rows:
    k = r.get('conversation_key')
    if k and k not in keys:
        keys.append(k)

msgs = []
for i in range(0, len(keys), 25):
    msgs += lb.q('tide_message_detail', {'conversation_key': 'in.(%s)' % ','.join(keys[i:i+25]),
                                         'order': 'message_at.asc'})
by = {}
for m in msgs:
    by.setdefault(m.get('conversation_key'), []).append(m)

meta = {}
for r in rows:
    meta.setdefault(r.get('conversation_key'), r)

# 已用线索
import io
cfg = json.load(io.open('配置_正反对照.json', encoding='utf-8'))
used = {c['id'] for c in cfg['cases']}

STRONG = ['就业', '薪资', '工资', '待遇', '收入', '包分配', '包就业', '没业绩', '挣多少', '月入', '推荐工作', '安排工作', '找工作', '上岗', 'offer']

cands = []
for k, ms in by.items():
    r = meta[k]; d = r.get('detail') or {}
    cid = str(d.get('crm_clue_id'))
    cs = [(i, m) for i, m in enumerate(ms) if m.get('sender_role') == '客户' and (m.get('message_text') or '')]
    hit = [(i, m) for i, m in cs if any(w in m['message_text'] for w in STRONG)]
    if not hit:
        continue
    cands.append((cid in used, len(hit), cid, r, d, hit, ms))

cands.sort(key=lambda t: (t[0], -t[1]))
out = []
n = 0
for is_used, nh, cid, r, d, hit, ms in cands:
    if is_used:
        continue
    n += 1
    out.append('=' * 78)
    out.append('线索%s | %s x %s | %d条 | %s | 意向%s | 命中%d' % (
        cid, r.get('staff_name'), r.get('customer_name'), len(ms), '/'.join(d.get('problem_types') or []),
        d.get('intention_level'), nh))
    for i, m in hit[:3]:
        out.append('  -- 客户 %s: %s' % ((m.get('message_at') or '')[5:16], (m['message_text'] or '').replace('\n', ' / ')[:110]))
        for m2 in ms[i + 1:i + 6]:
            if (m2.get('message_text') or '').strip():
                who = '客户' if m2.get('sender_role') == '客户' else '员工'
                out.append('       [%s] %s' % (who, (m2['message_text'] or '').replace('\n', ' / ')[:110]))
out.insert(0, '未用候选 %d 条' % n)
io.open('_出口候选/未用候选.txt', 'w', encoding='utf-8').write('\n'.join(out))
print('未用', n)
