# -*- coding: utf-8 -*-
import urllib.parse
from playwright.sync_api import sync_playwright

URL = "http://127.0.0.1:8899/" + urllib.parse.quote("价值传递(可用于案例分享).html")
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    pg = b.new_page(viewport={"width": 1440, "height": 1000})
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.on("console", lambda m: errs.append("console:" + m.text) if m.type == "error" else None)
    pg.goto(URL, wait_until="load"); pg.wait_for_timeout(600)
    print("横向溢出", pg.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth"))
    print("切换条数", pg.eval_on_selector_all(".xrmodes", "e=>e.length"),
          "｜完整版面板默认隐藏", pg.eval_on_selector_all(".xfwrap", "e=>e.every(x=>x.hidden)"))
    card = pg.query_selector('article.xr[data-xno="01"]')
    card.scroll_into_view_if_needed(); pg.wait_for_timeout(300)
    card.query_selector('.xrmode[data-xmode="full"]').click(); pg.wait_for_timeout(600)
    info = pg.evaluate("""() => {
      const c = document.querySelector('article.xr[data-xno="01"]');
      const cols = c.querySelector('.xfcols');
      const cs = [...c.querySelectorAll('.xfcol')].map(x => {
        const chat = x.querySelector('.xfchat');
        const r = chat.getBoundingClientRect();
        return {side: chat.dataset.xside, w: Math.round(r.width), h: Math.round(r.height),
                top: Math.round(r.top), bubbles: chat.querySelectorAll('.xf-r').length,
                hit1: chat.querySelectorAll('.hit1').length, hit2: chat.querySelectorAll('.hit2').length,
                scrollTop: Math.round(chat.scrollTop), tall: chat.scrollHeight};
      });
      return {colsW: Math.round(cols.getBoundingClientRect().width), cols: cs,
              slimHidden: c.querySelector('[data-xmode-pane="slim"]').hidden,
              fullHidden: c.querySelector('.xfwrap').hidden,
              on: c.querySelector('.xrmode.on').dataset.xmode,
              noteVisible: !!c.querySelector('.xfcol.bad .xfnote').offsetParent};
    }""")
    print(info)
    pg.screenshot(path="_出口候选/内联_01.png", full_page=False)
    # 截整卡
    card.screenshot(path="_出口候选/内联_01卡.png")
    print("错误", errs[:5] or "无")
    b.close()
