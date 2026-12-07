# -*- coding: utf-8 -*-
import os
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
out = os.path.join(HERE, "_状态", "截图")
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=r"C:/Program Files/Google/Chrome/Application/chrome.exe")
    pg = b.new_page(viewport={"width": 1360, "height": 950})
    pg.goto("file:///" + os.path.join(HERE, "定级探需(可用于案例分享).html").replace("\\", "/"))
    pg.wait_for_timeout(1200)
    pg.screenshot(path=os.path.join(out, "djtx_final_top.png"))
    secs = pg.query_selector_all("section.xref")
    print("sections", len(secs))
    secs[0].screenshot(path=os.path.join(out, "djtx_final_sec0.png"))
    b.close()
