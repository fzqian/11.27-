# -*- coding: utf-8 -*-
import io, json, importlib.util, os
spec = importlib.util.spec_from_file_location('lb', '鲁班取数.py')
lb = importlib.util.module_from_spec(spec); spec.loader.exec_module(lb)

cfg = json.load(io.open('配置_正反对照.json', encoding='utf-8'))
rows = lb.evidence('Q_S3', level='A')
idx = {str((r.get('detail') or {}).get('crm_clue_id')): r for r in rows}

bad = 0
for c in cfg['cases']:
    if c['id'] not in ('168210', '167157', '164590'):
        continue
    r = idx[c['id']]
    ms = lb.q('tide_message_detail', {'conversation_key': 'eq.' + r['conversation_key'],
                                      'order': 'message_at.asc'})
    pool = [(m.get('sender_role'), (m.get('message_text') or '')) for m in ms]
    print('=' * 70)
    print('线索 %s  %s × %s  库内 %d 条' % (c['id'], c['teacher'], c['customer'], len(ms)))
    for m0 in c['bad']['msgs']:
        want = m0['x']
        role = '客户' if m0['who'] == 'c' else '员工'
        exact = any(r0 == role and t == want for r0, t in pool)
        # 引用格式：原文可能带「xxx： 」前缀
        quoted = any(r0 == role and t.endswith(want) and '：' in t[:len(t) - len(want) + 2] for r0, t in pool)
        if exact:
            print('  OK   %s' % want[:44])
        elif quoted:
            print('  OK*  %s  （库内带引用前缀，已去前缀）' % want[:40])
        else:
            bad += 1
            print('  FAIL %s' % want[:60])
            cand = [t for r0, t in pool if r0 == role and want[:8] in t]
            for t in cand[:3]:
                print('       库内候选：%s' % t[:90])
print('\n不一致 %d 条' % bad)
