# -*- coding: utf-8 -*-
import urllib.parse
from playwright.sync_api import sync_playwright
URL = "http://127.0.0.1:8899/" + urllib.parse.quote("价值传递-正反对照(可用于案例分享).html")
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    errs = []
    pg = b.new_page(viewport={"width": 1440, "height": 1000})
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(URL, wait_until="load"); pg.wait_for_timeout(600)
    print("卡片", pg.eval_on_selector_all("article.card", "e => e.length"),
          "按钮", pg.eval_on_selector_all(".xr-mb", "e => e.length"))
    print("横向溢出", pg.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth"))
    pg.click('.xr-mb[data-xf="05"]'); pg.wait_for_timeout(500)
    print("抬头", pg.evaluate("""() => ({
        no: document.querySelector('#xfNo').textContent,
        ty: document.querySelector('#xfTy').textContent,
        nb: document.querySelector('#xfNb').textContent,
        ng: document.querySelector('#xfNg').textContent,
        hit1: document.querySelectorAll('#xfBad .hit1').length,
        hit2: document.querySelectorAll('#xfBad .hit2').length,
        scroll: Math.round(document.querySelector('.xf-body').scrollTop),
    })"""))
    pg.screenshot(path="_出口候选/独立页_抽屉.png")
    pg.click('.xf-tab[data-xfp="good"]'); pg.wait_for_timeout(500)
    print("右侧 hit", pg.eval_on_selector_all("#xfGood .hit1", "e=>e.length"),
          pg.eval_on_selector_all("#xfGood .hit2", "e=>e.length"),
          "滚动", pg.eval_on_selector(".xf-body", "e => Math.round(e.scrollTop)"))
    pg.screenshot(path="_出口候选/独立页_抽屉右.png")
    # 点右栏标题也能开
    pg.keyboard.press("Escape"); pg.wait_for_timeout(200)
    h = pg.query_selector("article.card .col.good h3")
    h.scroll_into_view_if_needed(); h.click(); pg.wait_for_timeout(400)
    print("点标题打开:", not pg.eval_on_selector("#xrefDrawer", "e => e.hidden"),
          "侧:", pg.evaluate("document.querySelector('.xf-tab.on').getAttribute('data-xfp')"))
    print("错误", errs or "无")
    b.close()
