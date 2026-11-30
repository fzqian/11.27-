# -*- coding: utf-8 -*-
import os, sys
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
pages = ["index.html", "价值传递(可用于案例分享).html", "定级探需(可用于案例分享).html",
         "方案报价(可用于案例分享).html", "价值传递-正反对照(可用于案例分享).html"]
out = os.path.join(HERE, "_状态", "截图")
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=r"C://Program Files//Google//Chrome//Application//chrome.exe")
    for w, tag in [(1440, "d"), (430, "m")]:
        pg = b.new_page(viewport={"width": w, "height": 900})
        for f in pages:
            pg.goto("file:///" + os.path.join(HERE, f).replace("\\", "/"))
            pg.wait_for_timeout(400)
            info = pg.evaluate("""() => {
              const n=document.querySelector('.nav-links');
              const nav=document.querySelector('.nav');
              const items=[...document.querySelectorAll('.nav-links > *')].map(e=>e.textContent.trim());
              return {scroll:n?n.scrollWidth:0, client:n?n.clientWidth:0, navH:nav?nav.offsetHeight:0, items};
            }""")
            name = os.path.splitext(f)[0].replace("(可用于案例分享)", "")[:10]
            ok = "OK" if (info["scroll"] <= info["client"] + 1 or w <= 430) else "OVERFLOW"
            print("%s %-12s scroll=%d client=%d navH=%d %s" % (tag, name, info["scroll"], info["client"], info["navH"], ok))
            print("   ", " | ".join(info["items"]))
            if tag == "d":
                pg.locator(".nav").screenshot(path=os.path.join(out, "nav_%s.png" % name))
        pg.close()
    b.close()
