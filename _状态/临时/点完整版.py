# -*- coding: utf-8 -*-
import os
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=r"C:/Program Files/Google/Chrome/Application/chrome.exe")
    pg = b.new_page(viewport={"width": 1360, "height": 950})
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto("file:///" + os.path.join(HERE, "定级探需(可用于案例分享).html").replace("\\", "/"))
    pg.wait_for_timeout(1200)
    for i, art in enumerate(pg.query_selector_all("article.xr")):
        btn = art.query_selector('.xrmode[data-xmode="full"]')
        btn.click()
        pg.wait_for_timeout(350)
        n = pg.evaluate("""(el) => {
          const b=el.querySelector('.xfchat[data-xside=bad]'), g=el.querySelector('.xfchat[data-xside=good]');
          return [b?b.children.length:0, g?g.children.length:0];
        }""", art)
        print("组%d 完整版渲染条数 %s" % (i+1, n))
    print("报错", len(errs), errs[:3])
    b.close()
