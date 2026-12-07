# -*- coding: utf-8 -*-
import os, sys
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
out = os.path.join(HERE, "_状态", "截图")
f = sys.argv[1]
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=r"C:/Program Files/Google/Chrome/Application/chrome.exe")
    for w in (1360, 430):
        pg = b.new_page(viewport={"width": w, "height": 1000})
        pg.goto("file:///" + os.path.join(HERE, f).replace("\\", "/"))
        pg.wait_for_timeout(900)
        hd = pg.query_selector_all("section.xref .xref-hd")
        if hd:
            hd[0].screenshot(path=os.path.join(out, "hd_%d.png" % w))
        info = pg.evaluate("""() => {
          const s=document.querySelector('section.xref');
          const n=s && s.querySelector('.xn');
          return n ? {sw:n.scrollWidth, cw:n.clientWidth, h:n.offsetHeight, over: document.documentElement.scrollWidth > window.innerWidth} : null;
        }""")
        print(w, info)
        pg.close()
    b.close()
