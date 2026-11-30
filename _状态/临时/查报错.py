# -*- coding: utf-8 -*-
import os
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
pages = ["index.html", "价值传递(可用于案例分享).html", "定级探需(可用于案例分享).html",
         "方案报价(可用于案例分享).html", "价值传递-正反对照(可用于案例分享).html", "招生谈单题库.html"]
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=r"C:/Program Files/Google/Chrome/Application/chrome.exe")
    pg = b.new_page(viewport={"width": 1440, "height": 900})
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.on("console", lambda m: errs.append("console:" + m.text) if m.type == "error" else None)
    for f in pages:
        errs.clear()
        pg.goto("file:///" + os.path.join(HERE, f).replace("\\", "/"))
        pg.wait_for_timeout(600)
        print("%-46s 报错 %d %s" % (f, len(errs), errs[:2]))
    b.close()
