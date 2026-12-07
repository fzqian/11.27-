# -*- coding: utf-8 -*-
import os
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
out = os.path.join(HERE, "_状态", "截图")
targets = [("价值传递(可用于案例分享).html", "cmp_value"),
           ("定级探需(可用于案例分享).html", "cmp_djtx"),
           ("方案报价(可用于案例分享).html", "cmp_fbbj")]
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=r"C:/Program Files/Google/Chrome/Application/chrome.exe")
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    for f, tag in targets:
        pg.goto("file:///" + os.path.join(HERE, f).replace("\\", "/"))
        pg.wait_for_timeout(800)
        # 滚到第一张案例卡
        el = pg.query_selector(".case")
        if el:
            el.scroll_into_view_if_needed()
            pg.wait_for_timeout(400)
            el.screenshot(path=os.path.join(out, tag + ".png"))
            print(tag, "card ok")
        else:
            pg.screenshot(path=os.path.join(out, tag + ".png"))
            print(tag, "no .case, full shot")
    b.close()
