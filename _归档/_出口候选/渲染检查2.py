# -*- coding: utf-8 -*-
import urllib.parse
from playwright.sync_api import sync_playwright

URL = "http://127.0.0.1:8899/" + urllib.parse.quote("价值传递(可用于案例分享).html")
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    for w, tag in ((1440, "pc"), (430, "m")):
        pg = b.new_page(viewport={"width": w, "height": 1000})
        pg.goto(URL, wait_until="load"); pg.wait_for_timeout(600)
        info = pg.evaluate("""() => {
          const s = [...document.querySelectorAll('section.xref')];
          return {
            scrollW: document.documentElement.scrollWidth,
            clientW: document.documentElement.clientWidth,
            secs: s.map(x => ({for: x.dataset.for, n: x.querySelectorAll('article.xr').length,
                               w: Math.round(x.getBoundingClientRect().width),
                               ov: Math.round(x.scrollWidth - x.clientWidth)})),
            cards: document.querySelectorAll('article.xr').length,
          };
        }""")
        print(tag, info)
        if tag == "pc":
            sec = pg.query_selector('section.xref[data-for="刘先生·南京"]')
            sec.scroll_into_view_if_needed(); pg.wait_for_timeout(300)
            for i in (5, 6, 7):
                a = pg.query_selector('section.xref[data-for="刘先生·南京"] article.xr:nth-of-type(%d)' % i)
                if a:
                    a.scroll_into_view_if_needed(); pg.wait_for_timeout(200)
                    a.screenshot(path="_出口候选/南京_%02d.png" % (i + 8))
            hd = pg.query_selector('section.xref[data-for="刘先生·南京"] .xref-hd')
            hd.scroll_into_view_if_needed(); pg.wait_for_timeout(200)
            pg.screenshot(path="_出口候选/南京_入口条.png")
        pg.close()
    b.close()
print("done")
