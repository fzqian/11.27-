# -*- coding: utf-8 -*-
import os
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
f = "定级探需(可用于案例分享).html"
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=r"C:/Program Files/Google/Chrome/Application/chrome.exe")
    for w in (1440, 430):
        pg = b.new_page(viewport={"width": w, "height": 950})
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.on("console", lambda m: errs.append("console:" + m.text) if m.type == "error" else None)
        pg.goto("file:///" + os.path.join(HERE, f).replace("\\", "/"))
        pg.wait_for_timeout(1200)
        info = pg.evaluate("""() => {
          const secs=[...document.querySelectorAll('section.xref')];
          const arts=[...document.querySelectorAll('article.xr')];
          const h3=[...document.querySelectorAll('.qcard h3')].map(e=>e.textContent.trim()).slice(0,6);
          return {
            secs: secs.length, arts: arts.length,
            modes: document.querySelectorAll('.xrmode').length,
            hasFull: document.querySelectorAll('.xrmode[data-xmode=full]').length,
            over: document.documentElement.scrollWidth > window.innerWidth + 1,
            cards: document.querySelectorAll('article.qcard, article.mcase, article[class*=card]').length,
            h3: h3
          };
        }""")
        print(w, info, "报错", len(errs), errs[:2])
        pg.close()
    b.close()
