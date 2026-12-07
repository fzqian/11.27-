# -*- coding: utf-8 -*-
import os, sys
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
out = os.path.join(HERE, "_状态", "截图")
f, tag = sys.argv[1], sys.argv[2]
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=r"C:/Program Files/Google/Chrome/Application/chrome.exe")
    pg = b.new_page(viewport={"width": 1360, "height": 1000})
    pg.goto("file:///" + os.path.join(HERE, f).replace("\\", "/"))
    pg.wait_for_timeout(1000)
    for i, sec in enumerate(pg.query_selector_all("section.xref")):
        sec.screenshot(path=os.path.join(out, "%s_%d.png" % (tag, i)))
        print("sec", i, sec.get_attribute("data-for"))
    b.close()
