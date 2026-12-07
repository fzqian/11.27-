# -*- coding: utf-8 -*-
"""临时：合并「动机与顾虑」后，截几张图核对标注。"""
import os

from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(HERE, "定级探需(可用于案例分享).html").replace("\\", "/")


def main():
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome")
        pg = b.new_page(viewport={"width": 1440, "height": 1100}, device_scale_factor=1.6)
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto("file:///" + PAGE)
        pg.wait_for_timeout(900)

        pg.locator("header.hero").screenshot(path=os.path.join(HERE, "_状态", "chk_hero.png"))
        pg.locator("aside.qrail").screenshot(path=os.path.join(HERE, "_状态", "chk_qrail.png"))

        for art in ("m2", "m3"):
            pg.evaluate("""(id)=>{const a=document.getElementById(id);
              a.scrollIntoView({block:'start'}); window.scrollBy(0,-70);}""", art)
            pg.wait_for_timeout(400)
            pg.locator("#%s .shotwin" % art).screenshot(
                path=os.path.join(HERE, "_状态", "chk_%s.png" % art))

        i = pg.evaluate("""()=>[...document.querySelectorAll('article.xr')]
            .findIndex(x=>x.getAttribute('data-xno')==='09')""")
        print("09 idx", i)
        el = pg.query_selector_all("article.xr")[i]
        el.scroll_into_view_if_needed()
        pg.wait_for_timeout(300)
        el.screenshot(path=os.path.join(HERE, "_状态", "chk_xr09.png"))

        # 09 组切完整版，看头部图例与标签
        pg.evaluate("""(i)=>{const e=document.querySelectorAll('article.xr')[i];
          const b=e.querySelector('.xrmode[data-xmode="full"]'); if(b)b.click();}""", i)
        pg.wait_for_timeout(600)
        el = pg.query_selector_all("article.xr")[i]
        el.scroll_into_view_if_needed()
        el.screenshot(path=os.path.join(HERE, "_状态", "chk_xr09_full.png"))

        print("pageerrors", errs)
        b.close()


if __name__ == "__main__":
    main()
