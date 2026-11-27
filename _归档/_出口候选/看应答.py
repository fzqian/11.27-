# -*- coding: utf-8 -*-
import json, importlib.util, sys
spec = importlib.util.spec_from_file_location('lb', '鲁班取数.py')
lb = importlib.util.module_from_spec(spec); spec.loader.exec_module(lb)

TARGETS = {
    '146201': ['万把块', '推荐就业', '找到教练工作'],
    '167157': ['推荐到哪里', '没业绩'],
    '169320': ['就业怎样', '竞争有点大', '证书有什么区别'],
    '164590': ['包分配', '工资水平'],
}

rows = lb.evidence('Q_S3', level='A')
for cid, kws in TARGETS.items():
    r = next(x for x in rows if str((x.get('detail') or {}).get('crm_clue_id')) == cid)
    ms = lb.q('tide_message_detail', {'conversation_key': 'eq.' + r['conversation_key'], 'order': 'message_at.asc'})
    print('#' * 78)
    print('线索%s | %s x %s | 共%d条' % (cid, r.get('staff_name'), r.get('customer_name'), len(ms)))
    seen = set()
    for i, m in enumerate(ms):
        t = m.get('message_text') or ''
        if m.get('sender_role') == '客户' and any(k in t for k in kws):
            lo, hi = max(0, i - 4), min(len(ms), i + 12)
            if lo in seen: continue
            seen.add(lo)
            print('-' * 60)
            for m2 in ms[lo:hi]:
                who = '客户' if m2.get('sender_role') == '客户' else '员工'
                print('[%s] %s %s' % (who, (m2.get('message_at') or '')[5:16],
                                      (m2.get('message_text') or m2.get('message_type') or '').replace('\n', ' ⏎ ')[:300]))
