# -*- coding: utf-8 -*-
import os, sys
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
out = os.path.join(HERE, "_状态", "截图")
f = sys.argv[1] if len(sys.argv) > 1 else "_状态/临时/djtx_pilot.html"
tag = sys.argv[2] if len(sys.argv) > 2 else "pilot"
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=r"C:/Program Files/Google/Chrome/Application/chrome.exe")
    pg = b.new_page(viewport={"width": 1280, "height": 1000})
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto("file:///" + os.path.join(HERE, f).replace("\\", "/"))
    pg.wait_for_timeout(900)
    el = pg.query_selector("section.xref")
    print("xref 块数", len(pg.query_selector_all("section.xref")), "报错", len(errs), errs[:2])
    if el:
        el.scroll_into_view_if_needed()
        pg.wait_for_timeout(400)
        box = el.bounding_box()
        pg.screenshot(path=os.path.join(out, tag + ".png"),
                      clip={"x": box["x"], "y": max(0, box["y"] - pg.evaluate("() => window.scrollY")),
                            "width": box["width"], "height": min(1400, box["height"])})
    b.close()
