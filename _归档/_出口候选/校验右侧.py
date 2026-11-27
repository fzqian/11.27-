# -*- coding: utf-8 -*-
import io, json
x = json.load(io.open('配置_正反对照.json', encoding='utf-8'))
v = json.load(io.open('配置_价值传递.json', encoding='utf-8'))
pool = {}
for cs in v['cases']:
    lab = cs['customer']['label']
    pool[lab] = [it.get('x') for it in cs['items'] if it['t'] == 'msg']
bad = 0
for c in x['cases']:
    g = c['good']
    texts = pool.get(g['case']) or pool.get(g['case'].replace('·', '（') + '）') or []
    for m0 in g['msgs']:
        want = m0['x']
        if want in texts:
            print('OK   %s  %s' % (c['no'], want[:40]))
        else:
            bad += 1
            print('FAIL %s  %s' % (c['no'], want[:60]))
            for t in texts:
                if t and want[:10] in t:
                    print('     原文：%s' % repr(t[:120]))
print('右侧不一致 %d 条' % bad)
