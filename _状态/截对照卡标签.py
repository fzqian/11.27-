# -*- coding: utf-8 -*-
"""接通页对照卡：标签带名称后的效果（要点版 / 完整版 / 窄屏）。"""
import os

from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(HERE, "接通建联(可用于案例分享).html")
OUT = os.path.join(HERE, "_状态")


def shot(pg, sel, name):
    el = pg.query_selector(sel)
    el.scroll_into_view_if_needed()
    pg.wait_for_timeout(250)
    el.screenshot(path=os.path.join(OUT, name))


def main():
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome")
        pg = b.new_page(viewport={"width": 1440, "height": 1200}, device_scale_factor=2)
        pg.goto("file:///" + PAGE.replace("\\", "/"))
        pg.wait_for_timeout(600)

        shot(pg, ".xr-col.good", "xr_chip_name.png")

        # 切完整版
        pg.click('.xrmode[data-xmode="full"]')
        pg.wait_for_timeout(700)
        shot(pg, ".xfwrap .xfcol.good", "xf_chip_name.png")

        ov = pg.evaluate("""() => {
          const bad=[]; const w=document.documentElement.clientWidth;
          document.querySelectorAll('body *').forEach(e=>{
            const r=e.getBoundingClientRect();
            if(r.width>0 && (r.right>w+1||r.left<-1)) bad.push(e.className||e.tagName);
          });
          return [...new Set(bad)].slice(0,8);
        }""")
        print("1440 溢出：", ov if ov else "无")

        pg2 = b.new_page(viewport={"width": 430, "height": 900}, device_scale_factor=2)
        pg2.goto("file:///" + PAGE.replace("\\", "/"))
        pg2.wait_for_timeout(600)
        shot(pg2, ".xr-col.good", "xr_chip_name_430.png")
        ov2 = pg2.evaluate("""() => {
          const bad=[]; const w=document.documentElement.clientWidth;
          document.querySelectorAll('body *').forEach(e=>{
            const r=e.getBoundingClientRect();
            if(r.width>0 && (r.right>w+1||r.left<-1)) bad.push(e.className||e.tagName);
          });
          return [...new Set(bad)].slice(0,8);
        }""")
        print("430 溢出：", ov2 if ov2 else "无")
        b.close()


if __name__ == "__main__":
    main()
