# -*- coding: utf-8 -*-
import urllib.parse
from playwright.sync_api import sync_playwright
U = "http://127.0.0.1:8899/" + urllib.parse.quote("价值传递(可用于案例分享).html")
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    pg = b.new_page(viewport={"width": 1440, "height": 1000})
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(U, wait_until="load"); pg.wait_for_timeout(500)

    pg.eval_on_selector('article.xr[data-xno="06"] .xrmode[data-xmode="full"]', "e => e.click()")
    pg.wait_for_timeout(1100)
    v = pg.evaluate("""() => {
      const w = document.querySelector('article.xr[data-xno="06"] .xfwrap');
      const r = w.getBoundingClientRect();
      return {top: Math.round(r.top), bottom: Math.round(r.bottom), vh: innerHeight,
              scrollY: Math.round(scrollY), fits: r.top >= 0 && r.bottom <= innerHeight};
    }""")
    print("切成完整版后：", v)
    pg.screenshot(path="_出口候选/内联_切后视口.png")

    # 跳到对照处
    before = pg.eval_on_selector('article.xr[data-xno="06"] .xfcol.good .xfchat', "e => Math.round(e.scrollTop)")
    pg.eval_on_selector('article.xr[data-xno="06"] .xfcol.good .xfjump', "e => e.click()")
    pg.wait_for_timeout(900)
    after = pg.eval_on_selector('article.xr[data-xno="06"] .xfcol.good .xfchat', "e => Math.round(e.scrollTop)")
    pos = pg.evaluate("""() => {
      const c = document.querySelector('article.xr[data-xno="06"] .xfcol.good .xfchat');
      const h = c.querySelector('.hit2') || c.querySelector('.hit1');
      return h ? Math.round(h.getBoundingClientRect().top - c.getBoundingClientRect().top) : null;
    }""")
    print("跳到对照处：scrollTop %d → %d｜对照句距容器顶 %s（容器高 %s）"
          % (before, after, pos, pg.eval_on_selector('article.xr[data-xno="06"] .xfcol.good .xfchat', "e => e.clientHeight")))
    print("错误", errs or "无")
    b.close()
