# -*- coding: utf-8 -*-
import os
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
out = os.path.join(HERE, "_状态", "截图")
pairs = [("定级探需(可用于案例分享).html", "old_djtx.png"), ("_状态/临时/new_djtx.html", "new_djtx.png")]
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=r"C:/Program Files/Google/Chrome/Application/chrome.exe")
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    for f, tag in pairs:
        pg.goto("file:///" + os.path.join(HERE, f).replace("\\", "/"))
        pg.wait_for_timeout(900)
        # 滚到第一张案例卡（cl-title 所在容器）
        el = pg.query_selector(".cl-title")
        if el:
            el.scroll_into_view_if_needed()
            pg.wait_for_timeout(500)
        pg.screenshot(path=os.path.join(out, tag))
        h = pg.evaluate("() => document.body.scrollHeight")
        print(tag, "bodyHeight", h)
    b.close()
