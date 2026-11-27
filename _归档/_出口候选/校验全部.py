# -*- coding: utf-8 -*-
import io, json, re, importlib.util
spec = importlib.util.spec_from_file_location('lb', '鲁班取数.py')
lb = importlib.util.module_from_spec(spec); spec.loader.exec_module(lb)

cfg = json.load(io.open('配置_正反对照.json', encoding='utf-8'))
v = json.load(io.open('配置_价值传递.json', encoding='utf-8'))
rows = lb.evidence('Q_S3', level='A')
idx = {str((r.get('detail') or {}).get('crm_clue_id')): r for r in rows}

pool = {}
for cs in v['cases']:
    key = {'c3': '曾先生', 'c7': '刘先生·南京'}.get(cs['id'], cs['customer']['label'])
    pool[key] = [(it.get('x') or '') for it in cs['items'] if it['t'] == 'msg']

badL = badR = 0
totL = totR = 0
for c in cfg['cases']:
    r = idx.get(c['id'])
    ms = lb.q('tide_message_detail', {'conversation_key': 'eq.' + r['conversation_key'], 'order': 'message_at.asc'})
    lib = set()
    for m in ms:
        tx = m.get('message_text') or ''
        tx = re.sub(r"(\d+)''\s*转文字", r'〔语音 \1 秒〕', tx)
        lib.add((m.get('sender_role'), tx))
    for m0 in c['bad']['msgs']:
        totL += 1
        role = '客户' if m0['who'] == 'c' else '员工'
        if (role, m0['x']) not in lib:
            badL += 1
            print('左FAIL %s %s | %s' % (c['no'], c['id'], m0['x'][:70]))
    texts = pool.get(c['good']['case'], [])
    for m0 in c['good']['msgs']:
        totR += 1
        if m0['x'] not in texts:
            badR += 1
            print('右FAIL %s %s | %s' % (c['no'], c['id'], m0['x'][:70]))

print('\n左栏 %d 条，不一致 %d' % (totL, badL))
print('右栏 %d 条，不一致 %d' % (totR, badR))
