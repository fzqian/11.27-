# -*- coding: utf-8 -*-
import urllib.parse
from playwright.sync_api import sync_playwright

URL = "http://127.0.0.1:8899/" + urllib.parse.quote("价值传递(可用于案例分享).html")
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    pg = b.new_page(viewport={"width": 1440, "height": 1000})
    errs = []
    pg.on("console", lambda m: errs.append(m.type + ": " + m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errs.append("pageerror: " + str(e)))
    pg.goto(URL, wait_until="load"); pg.wait_for_timeout(700)

    print("按钮数", pg.eval_on_selector_all(".xr-mb", "els => els.length"))
    print("抽屉初始 hidden", pg.eval_on_selector("#xrefDrawer", "e => e.hidden"))
    print("数据块存在", pg.eval_on_selector_all("#xfData", "e => e.length"))

    btn = pg.query_selector('.xr-mb[data-xf="01"]')
    btn.scroll_into_view_if_needed(); pg.wait_for_timeout(200)
    btn.click(); pg.wait_for_timeout(500)

    print("打开后 hidden", pg.eval_on_selector("#xrefDrawer", "e => e.hidden"))
    print("抬头", pg.evaluate("""() => ({
        no: document.querySelector('#xfNo').textContent,
        ty: document.querySelector('#xfTy').textContent,
        wh: document.querySelector('#xfWh').textContent,
        nb: document.querySelector('#xfNb').textContent,
        ng: document.querySelector('#xfNg').textContent,
    })"""))
    print("左侧气泡", pg.eval_on_selector_all("#xfBad .xf-r", "e => e.length"),
          "｜高亮", pg.eval_on_selector_all("#xfBad .hit2", "e => e.length"))
    pg.screenshot(path="_出口候选/抽屉_01左.png")

    pg.click('.xf-tab[data-xfp="good"]'); pg.wait_for_timeout(400)
    print("右侧气泡", pg.eval_on_selector_all("#xfGood .xf-r", "e => e.length"),
          "｜高亮", pg.eval_on_selector_all("#xfGood .hit2", "e => e.length"))
    pg.screenshot(path="_出口候选/抽屉_01右.png")

    # 跳到对照处
    pg.click("#xfJump"); pg.wait_for_timeout(700)
    pg.screenshot(path="_出口候选/抽屉_01跳转.png")

    # Esc 关闭
    pg.keyboard.press("Escape"); pg.wait_for_timeout(300)
    print("Esc 后 hidden", pg.eval_on_selector("#xrefDrawer", "e => e.hidden"))
    print("页面滚动锁", pg.eval_on_selector("html", "e => e.style.overflow"))

    # 长会话：04
    pg.click('.xr-mb[data-xf="05"]'); pg.wait_for_timeout(600)
    print("05 抬头", pg.eval_on_selector("#xfNo", "e => e.textContent"),
          "条数", pg.eval_on_selector("#xfNb", "e => e.textContent"))
    pg.screenshot(path="_出口候选/抽屉_05.png")
    pg.keyboard.press("Escape")

    print("控制台错误", errs[:6] if errs else "无")
    b.close()
