# -*- coding: utf-8 -*-
import os
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
out = os.path.join(HERE, "_状态", "截图")
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=r"C:/Program Files/Google/Chrome/Application/chrome.exe")
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto("file:///" + os.path.join(HERE, "价值传递(可用于案例分享).html").replace("\\", "/"))
    pg.wait_for_timeout(1000)
    el = pg.query_selector(".cl-title")
    el.scroll_into_view_if_needed(); pg.wait_for_timeout(500)
    pg.screenshot(path=os.path.join(out, "old_value_card.png"))
    print("ok")
    b.close()
