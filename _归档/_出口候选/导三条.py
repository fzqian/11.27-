# -*- coding: utf-8 -*-
import importlib.util, json
spec = importlib.util.spec_from_file_location('lb', '鲁班取数.py')
lb = importlib.util.module_from_spec(spec); spec.loader.exec_module(lb)
rows = lb.evidence('Q_S3', level='A')
for cid in ['168210', '169320', '167157']:
    r = next(x for x in rows if str((x.get('detail') or {}).get('crm_clue_id')) == cid)
    d = r.get('detail') or {}
    ms = lb.q('tide_message_detail', {'conversation_key': 'eq.' + r['conversation_key'], 'order': 'message_at.asc'})
    out = []
    out.append('线索 %s | %s x %s | 共 %d 条 | checks=%s | 阶段=%s | 意向=%s' % (
        cid, r.get('staff_name'), r.get('customer_name'), len(ms),
        d.get('checks'), d.get('stage_id') or d.get('stage'), d.get('intention_level')))
    for i, m in enumerate(ms):
        who = '客户' if m.get('sender_role') == '客户' else '员工'
        out.append('%03d [%s] %s | %s' % (i, who, (m.get('message_at') or '')[5:16],
                                          (m.get('message_text') or m.get('message_type') or '').replace('\n', ' ⏎ ')))
    open('_出口候选/%s.txt' % cid, 'w', encoding='utf-8').write('\n'.join(out))
    print(cid, len(ms))
