# -*- coding: utf-8 -*-
"""截专题区三组，检查视觉。"""
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
from playwright.sync_api import sync_playwright  # noqa: E402

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = "file:///" + os.path.join(HERE, "定级探需(可用于案例分享).html").replace("\\", "/")
OUT = os.path.join(HERE, "_状态")

with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    pg = b.new_page(viewport={"width": 1280, "height": 1000}, device_scale_factor=1.5)
    pg.goto(PAGE, wait_until="load")
    pg.wait_for_timeout(800)
    # 关掉常驻口径条，避免遮挡
    pg.evaluate("""() => { ['#qrail','.nav'].forEach(function(q){var r=document.querySelector(q); if(r) r.remove();}); }""")

    for no in ("17", "18", "19"):
        el = pg.query_selector('article.xr[data-xno="%s"]' % no)
        el.scroll_into_view_if_needed()
        pg.wait_for_timeout(250)
        el.screenshot(path=os.path.join(OUT, "topic_%s.png" % no))
        print("shot", no)

    # 专题标题
    hd = pg.query_selector('section[data-for="专题：三句话看门槛"]')
    hd.scroll_into_view_if_needed()
    pg.wait_for_timeout(200)
    pg.screenshot(path=os.path.join(OUT, "topic_hd.png"))
    print("shot hd")

    # 横向溢出检查
    ov = pg.evaluate("""() => {
        var w = document.documentElement.clientWidth;
        var bad = [];
        document.querySelectorAll('body *').forEach(function(e){
            var r = e.getBoundingClientRect();
            if (r.width > 0 && (r.right > w + 2 || r.left < -2)) {
                bad.push(e.tagName + '.' + (e.className||'') + ' ' + Math.round(r.left) + '~' + Math.round(r.right));
            }
        });
        return {w: w, sw: document.documentElement.scrollWidth, bad: bad.slice(0, 8)};
    }""")
    print("溢出检查", ov)
    b.close()
