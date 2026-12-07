# -*- coding: utf-8 -*-
"""截 #gradezone 与页脚之间，确认定级核对区回来了、没有空白断档。"""
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
from playwright.sync_api import sync_playwright  # noqa: E402

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = "file:///" + os.path.join(HERE, "定级探需(可用于案例分享).html").replace("\\", "/")
OUT = os.path.join(HERE, "_状态")

with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    pg = b.new_page(viewport={"width": 1280, "height": 1100}, device_scale_factor=1.5)
    pg.goto(PAGE, wait_until="load")
    pg.wait_for_timeout(900)
    pg.evaluate("""() => { ['#qrail','.nav'].forEach(function(q){var r=document.querySelector(q); if(r) r.remove();}); }""")

    gz = pg.query_selector("#gradezone")
    print("gradezone 存在:", bool(gz))
    if gz:
        box = gz.bounding_box()
        print("box:", box)
        gz.screenshot(path=os.path.join(OUT, "gz_check.png"))
        print("shot gz")

    # 整段：最后一组 → 页脚
    el = pg.query_selector('article.xr[data-xno="18"]')
    if el:
        el.scroll_into_view_if_needed()
        pg.wait_for_timeout(300)
        pg.evaluate("window.scrollBy(0, 900)")
        pg.wait_for_timeout(400)
        pg.screenshot(path=os.path.join(OUT, "gz_join.png"))
        print("shot join")

    b.close()
