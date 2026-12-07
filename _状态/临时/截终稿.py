# -*- coding: utf-8 -*-
import os
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
out = os.path.join(HERE, "_状态", "截图")
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=r"C:/Program Files/Google/Chrome/Application/chrome.exe")
    pg = b.new_page(viewport={"width": 1360, "height": 900})
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.on("console", lambda m: errs.append("console:" + m.text) if m.type == "error" else None)
    pg.goto("file:///" + os.path.join(HERE, "定级探需(可用于案例分享).html").replace("\\", "/"))
    pg.wait_for_timeout(1200)
    arts = pg.query_selector_all("article.xr")
    for n in (0, 1, 2):
        el = arts[n]
        el.scroll_into_view_if_needed(); pg.wait_for_timeout(300)
        el.screenshot(path=os.path.join(out, "final_g%d.png" % (n + 1)))
    print("组", len(arts), "报错", len(errs), errs[:2])
    b.close()
