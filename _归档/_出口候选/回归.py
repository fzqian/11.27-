# -*- coding: utf-8 -*-
import urllib.parse, io, re
from playwright.sync_api import sync_playwright

PAGES = [("价值传递(可用于案例分享).html", 13), ("价值传递-正反对照(可用于案例分享).html", 16)]
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    for name, nbtn in PAGES:
        url = "http://127.0.0.1:8899/" + urllib.parse.quote(name)
        for w in (1440, 430, 980):
            pg = b.new_page(viewport={"width": w, "height": 900})
            errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.goto(url, wait_until="load"); pg.wait_for_timeout(500)
            ov = pg.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
            nb = pg.eval_on_selector_all(".xr-mb", "e => e.length")
            # 打开第一张可见卡的抽屉
            pg.eval_on_selector(".xr-mb", "e => e.scrollIntoView({block:'center'})")
            pg.wait_for_timeout(200)
            pg.eval_on_selector(".xr-mb", "e => e.click()")
            pg.wait_for_timeout(400)
            opened = not pg.eval_on_selector("#xrefDrawer", "e => e.hidden")
            side1 = pg.eval_on_selector_all("#xfBad .xf-r", "e=>e.length")
            pg.eval_on_selector('.xf-tab[data-xfp="good"]', "e => e.click()")
            pg.wait_for_timeout(300)
            side2 = pg.eval_on_selector_all("#xfGood .xf-r", "e=>e.length")
            pg.keyboard.press("Escape"); pg.wait_for_timeout(200)
            closed = pg.eval_on_selector("#xrefDrawer", "e => e.hidden")
            print("%-34s w%-4s 溢出%d 按钮%d 开%s 左%d 右%d 关%s 错误%s"
                  % (name[:16], w, ov, nb, opened, side1, side2, closed, errs or "无"))
            pg.close()
    b.close()

# 结构校验
for name in [p[0] for p in PAGES]:
    s = io.open(name, encoding='utf-8').read()
    ok = all(len(re.findall(r'<%s[\s>]' % t, s)) == len(re.findall(r'</%s>' % t, s))
             for t in ('article', 'figure', 'section', 'div'))
    print("%-34s 标签配对 %s｜抽屉 %d｜数据 %d｜按钮 %d"
          % (name[:16], "OK" if ok else "!!", s.count('id="xrefDrawer"'), s.count('id="xfData"'), s.count('class="xr-mb"')))
