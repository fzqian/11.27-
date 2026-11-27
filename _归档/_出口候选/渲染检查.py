# -*- coding: utf-8 -*-
import urllib.parse
from playwright.sync_api import sync_playwright

URL = "http://127.0.0.1:8899/" + urllib.parse.quote("价值传递(可用于案例分享).html")
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    for w, tag in ((1440, "pc"), (430, "m")):
        pg = b.new_page(viewport={"width": w, "height": 1000})
        pg.goto(URL, wait_until="load")
        pg.wait_for_timeout(600)
        info = pg.evaluate("""() => {
          const out = {};
          out.scrollW = document.documentElement.scrollWidth;
          out.clientW = document.documentElement.clientWidth;
          const secs = [...document.querySelectorAll('section.xref')];
          out.secs = secs.map(s => ({for: s.dataset.for,
            n: s.querySelectorAll('article.xr').length,
            w: Math.round(s.getBoundingClientRect().width),
            overflow: Math.round(s.scrollWidth - s.clientWidth)}));
          const art = [...document.querySelectorAll('article.xr')];
          out.cards = art.length;
          out.tallest = Math.max(...art.map(a => Math.round(a.getBoundingClientRect().height)));
          return out;
        }""")
        print(tag, info)
        if tag == "pc":
            el = pg.query_selector('section.xref[data-for="曾先生"]')
            el.scroll_into_view_if_needed()
            pg.wait_for_timeout(300)
            # 截取 04 组
            a = pg.query_selector('section.xref[data-for="曾先生"] article.xr:nth-of-type(4)')
            if a:
                a.screenshot(path="_出口候选/预览_04.png")
            pg.screenshot(path="_出口候选/预览_全页.png", full_page=False)
        pg.close()
    b.close()
