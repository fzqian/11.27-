# -*- coding: utf-8 -*-
"""截《方案报价》对照区的图：整区 + 单组 + 完整版 + 手机宽。

用法：python _状态/临时/截方案报价.py
"""
import os
import sys

from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(HERE, "_状态", "截图")
PAGE = "方案报价(可用于案例分享).html"


def main():
    errs = []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=r"C:/Program Files/Google/Chrome/Application/chrome.exe")
        pg = b.new_page(viewport={"width": 1360, "height": 1100})
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto("file:///" + os.path.join(HERE, PAGE).replace("\\", "/"))
        pg.wait_for_timeout(900)

        secs = pg.query_selector_all("section.xref")
        print("对照区", len(secs), "｜单组", len(pg.query_selector_all("article.xr")))
        secs[0].screenshot(path=os.path.join(OUT, "bf_sec1.png"))
        pg.query_selector_all("article.xr")[0].screenshot(path=os.path.join(OUT, "bf_g1.png"))

        # 切到完整版第一组
        pg.query_selector_all("article.xr")[0].query_selector("button[data-xmode='full']").click()
        pg.wait_for_timeout(700)
        pg.query_selector_all("article.xr")[0].screenshot(path=os.path.join(OUT, "bf_g1_full.png"))
        print("完整版条数", len(pg.query_selector_all("article.xr")[0].query_selector_all(".xf-r")))

        # 手机宽
        pg2 = b.new_page(viewport={"width": 430, "height": 900})
        pg2.goto("file:///" + os.path.join(HERE, PAGE).replace("\\", "/"))
        pg2.wait_for_timeout(700)
        pg2.query_selector_all("article.xr")[0].screenshot(path=os.path.join(OUT, "bf_g1_m.png"))
        w = pg2.evaluate("document.documentElement.scrollWidth")
        print("430 宽 scrollWidth", w)

        b.close()
    print("JS 报错:", errs[:5] if errs else "无")


if __name__ == "__main__":
    main()
