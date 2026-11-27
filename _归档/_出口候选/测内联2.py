# -*- coding: utf-8 -*-
import urllib.parse, json, io
from playwright.sync_api import sync_playwright

URL = "http://127.0.0.1:8899/" + urllib.parse.quote("价值传递(可用于案例分享).html")
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    pg = b.new_page(viewport={"width": 1440, "height": 1000})
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(URL, wait_until="load"); pg.wait_for_timeout(500)

    card = pg.query_selector('article.xr[data-xno="01"]')
    card.scroll_into_view_if_needed(); pg.wait_for_timeout(200)
    t0 = pg.evaluate("performance.now()")
    card.query_selector('.xrmode[data-xmode="full"]').click(); pg.wait_for_timeout(50)
    t1 = pg.evaluate("performance.now()")
    print("01 渲染耗时 %.0fms" % (t1 - t0))

    # 切回要点版
    card.query_selector('.xrmode[data-xmode="slim"]').click(); pg.wait_for_timeout(300)
    st = pg.evaluate("""() => {
      const c = document.querySelector('article.xr[data-xno="01"]');
      return {slim: !c.querySelector('[data-xmode-pane="slim"]').hidden,
              full: c.querySelector('.xfwrap').hidden,
              on: c.querySelector('.xrmode.on').dataset.xmode,
              bx: c.querySelector('.xr-ms').offsetHeight};
    }""")
    print("切回要点版:", st)

    # 05 组的右侧标记是不是 05 自己的
    c5 = pg.query_selector('article.xr[data-xno="05"]')
    c5.scroll_into_view_if_needed(); pg.wait_for_timeout(200)
    c5.query_selector('.xrmode[data-xmode="full"]').click(); pg.wait_for_timeout(400)
    r5 = pg.evaluate("""() => {
      const c = document.querySelector('article.xr[data-xno="05"]');
      const g = c.querySelector('.xfcol.good .xfchat');
      const hits = [...g.querySelectorAll('.hit2')].map(x => x.textContent.slice(0, 26));
      return {marks: g.querySelectorAll('.hit2').length, hits: hits,
              badHits: c.querySelectorAll('.xfcol.bad .hit2').length};
    }""")
    print("05 右栏标记:", r5)

    cfg = json.load(io.open('配置_正反对照.json', encoding='utf-8'))
    c05 = [c for c in cfg['cases'] if c['no'] == '05'][0]
    print("05 配置里标绿的原话:", [m['x'][:26] for m in c05['good']['msgs'] if m.get('good')])
    print("错误", errs or "无")
    b.close()
