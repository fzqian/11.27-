# -*- coding: utf-8 -*-
import importlib.util
spec = importlib.util.spec_from_file_location('lb', '鲁班取数.py')
lb = importlib.util.module_from_spec(spec); spec.loader.exec_module(lb)
T = {'169453': ['合作的健身房提供工作', '拿完证可以就业'], '168210': ['未来就业', '就业方向']}
rows = lb.evidence('Q_S3', level='A')
for cid, kws in T.items():
    r = next(x for x in rows if str((x.get('detail') or {}).get('crm_clue_id')) == cid)
    ms = lb.q('tide_message_detail', {'conversation_key': 'eq.' + r['conversation_key'], 'order': 'message_at.asc'})
    print('#' * 78)
    print('线索%s | %s x %s | 共%d条' % (cid, r.get('staff_name'), r.get('customer_name'), len(ms)))
    shown = set()
    for i, m in enumerate(ms):
        t = m.get('message_text') or ''
        if m.get('sender_role') == '客户' and any(k in t for k in kws):
            lo = max(0, i - 3)
            if lo in shown: continue
            shown.add(lo)
            print('-' * 60)
            for m2 in ms[lo:i + 14]:
                who = '客户' if m2.get('sender_role') == '客户' else '员工'
                print('[%s] %s %s' % (who, (m2.get('message_at') or '')[5:16],
                                      (m2.get('message_text') or m2.get('message_type') or '').replace('\n', ' ⏎ ')[:260]))
