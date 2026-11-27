# -*- coding: utf-8 -*-
import json, importlib.util, os, re
spec = importlib.util.spec_from_file_location('lb', '鲁班取数.py')
lb = importlib.util.module_from_spec(spec); spec.loader.exec_module(lb)

rows = lb.evidence('Q_S3', level='A')
keys = []
for r in rows:
    k = r.get('conversation_key')
    if k and k not in keys:
        keys.append(k)
print('A级会话数', len(keys))

KW = ['就业','工作','工资','薪','收入','挣','前景','发展','证书','考证','面试','上班','从业','转行',
      '教练能','一个月','几千','多少一','赚钱','养活','包分','安排']

msgs = []
for i in range(0, len(keys), 25):
    part = keys[i:i+25]
    got = lb.q('tide_message_detail', {
        'conversation_key': 'in.(%s)' % ','.join(part),
        'order': 'message_at.asc',
    })
    msgs += got
print('消息', len(msgs))

by = {}
for m in msgs:
    by.setdefault(m.get('conversation_key'), []).append(m)

meta = {}
for r in rows:
    meta.setdefault(r.get('conversation_key'), r)

hits = []
for k, ms in by.items():
    cs = [m for m in ms if m.get('sender_role') == '客户' and m.get('message_text')]
    hit = [m for m in cs if any(w in m['message_text'] for w in KW)]
    # 只看真正在问就业/收入的：排除「工作忙」「辞职」类干扰先全留，人工过
    if len(hit) >= 1:
        r = meta[k]; d = r.get('detail') or {}
        hits.append((len(hit), str(d.get('crm_clue_id')), r.get('staff_name'), r.get('customer_name'),
                     len(ms), '/'.join(d.get('problem_types') or []), hit))
hits.sort(reverse=True)
print('有客户提及就业/收入的会话 %d 条\n' % len(hits))
for n, cid, st, cu, tot, pt, hit in hits:
    print('线索%-7s %-6s x %-12s 共%3d条 %s' % (cid, st, cu, tot, pt))
    for m in hit[:4]:
        print('      [客户] %s' % (m['message_text'] or '').replace('\n', ' / ')[:100])
