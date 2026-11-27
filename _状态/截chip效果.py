# -*- coding: utf-8 -*-
"""接通建联页：截第 2 块聊天记录（杜先生），看圈号带名称后的效果。"""
import os

from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(HERE, "接通建联(可用于案例分享).html")


def main():
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome")
        pg = b.new_page(viewport={"width": 1440, "height": 1100},
                        device_scale_factor=2)
        pg.goto("file:///" + PAGE.replace("\\", "/"))
        pg.wait_for_timeout(600)

        # 杜先生那条（第 2 块）整块聊天窗口
        el = pg.query_selector("#c2")
        el.scroll_into_view_if_needed()
        pg.wait_for_timeout(300)
        el.screenshot(path=os.path.join(HERE, "_状态", "cn_chip_name.png"))

        # 窄屏
        pg2 = b.new_page(viewport={"width": 430, "height": 900}, device_scale_factor=2)
        pg2.goto("file:///" + PAGE.replace("\\", "/"))
        pg2.wait_for_timeout(500)
        e2 = pg2.query_selector("#c2")
        e2.scroll_into_view_if_needed()
        pg2.wait_for_timeout(300)
        e2.screenshot(path=os.path.join(HERE, "_状态", "cn_chip_name_430.png"))

        # 溢出检查
        for name, p_ in (("1440", pg), ("430", pg2)):
            ov = p_.evaluate("""() => {
              const bad=[]; const w=document.documentElement.clientWidth;
              document.querySelectorAll('body *').forEach(e=>{
                const r=e.getBoundingClientRect();
                if(r.width>0 && (r.right>w+1||r.left<-1)) bad.push(e.className||e.tagName);
              });
              return [...new Set(bad)].slice(0,8);
            }""")
            print(name, "溢出：", ov if ov else "无")
        b.close()


if __name__ == "__main__":
    main()
