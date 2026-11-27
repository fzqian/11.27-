# -*- coding: utf-8 -*-
import urllib.parse
from playwright.sync_api import sync_playwright

PAGES = ["价值传递(可用于案例分享).html", "价值传递-正反对照(可用于案例分享).html"]
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    for name in PAGES:
        url = "http://127.0.0.1:8899/" + urllib.parse.quote(name)
        for w in (1440, 980, 430):
            pg = b.new_page(viewport={"width": w, "height": 900})
            errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.goto(url, wait_until="load"); pg.wait_for_timeout(400)
            ov = pg.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
            pg.eval_on_selector(".xrmode[data-xmode='full']", "e => e.scrollIntoView({block:'center'})")
            pg.wait_for_timeout(150)
            pg.eval_on_selector(".xrmode[data-xmode='full']", "e => e.click()")
            pg.wait_for_timeout(500)
            info = pg.evaluate("""() => {
              const c = document.querySelector('[data-xno]');
              const cols = [...c.querySelectorAll('.xfcol')].map(x => {
                const r = x.getBoundingClientRect(), ch = x.querySelector('.xfchat');
                return {w: Math.round(r.width), h: Math.round(ch.getBoundingClientRect().height),
                        top: Math.round(r.top), n: ch.querySelectorAll('.xf-r').length,
                        scroll: Math.round(ch.scrollTop)};
              });
              return {cols, ov: document.documentElement.scrollWidth - document.documentElement.clientWidth};
            }""")
            print("%-22s w%-4s 溢出%d 两栏 %s 错误%s" % (name[:10], w, info["ov"], info["cols"], errs or "无"))
            pg.close()
    # 截图
    for name, tag in ((PAGES[0], "主"), (PAGES[1], "独立")):
        url = "http://127.0.0.1:8899/" + urllib.parse.quote(name)
        pg = b.new_page(viewport={"width": 1440, "height": 1000})
        pg.goto(url, wait_until="load"); pg.wait_for_timeout(400)
        pg.eval_on_selector(".xrmode[data-xmode='full']", "e => e.scrollIntoView({block:'center'})")
        pg.wait_for_timeout(150)
        pg.eval_on_selector(".xrmode[data-xmode='full']", "e => e.click()")
        pg.wait_for_timeout(600)
        pg.screenshot(path="_出口候选/内联_%s页.png" % tag)
        pg.close()
    # 移动端
    pg = b.new_page(viewport={"width": 430, "height": 900}, is_mobile=True, has_touch=True)
    pg.goto("http://127.0.0.1:8899/" + urllib.parse.quote(PAGES[0]), wait_until="load")
    pg.wait_for_timeout(500)
    pg.eval_on_selector(".xrmode[data-xmode='full']", "e => e.click()")
    pg.wait_for_timeout(600)
    pg.screenshot(path="_出口候选/内联_移动.png")
    b.close()
