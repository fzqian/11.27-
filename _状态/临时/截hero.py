# -*- coding: utf-8 -*-
import os
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
out = os.path.join(HERE, "_状态", "截图")
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=r"C:/Program Files/Google/Chrome/Application/chrome.exe")
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    for f, tag in [("价值传递(可用于案例分享).html","hero_value"),
                   ("定级探需(可用于案例分享).html","hero_djtx"),
                   ("方案报价(可用于案例分享).html","hero_fbbj")]:
        pg.goto("file:///" + os.path.join(HERE, f).replace("\\", "/"))
        pg.wait_for_timeout(800)
        pg.locator("header.hero").screenshot(path=os.path.join(out, tag + ".png"))
        print(tag)
    b.close()
