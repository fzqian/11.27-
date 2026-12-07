# -*- coding: utf-8 -*-
"""临时：截某组在要点版（默认）下的样子，看顺序与圈号。"""
import os
import sys

from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(HERE, "定级探需(可用于案例分享).html")


def main():
    kw = sys.argv[1] if len(sys.argv) > 1 else "王先生·河南"
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome")
        pg = b.new_page(viewport={"width": 1440, "height": 1200}, device_scale_factor=2)
        pg.goto("file:///" + PAGE.replace("\\", "/"))
        pg.wait_for_timeout(700)
        i = pg.evaluate("""(kw)=>{
          const es=[...document.querySelectorAll('.xref')];
          return es.findIndex(x=>x.innerText.includes(kw));
        }""", kw)
        print("group idx", i)
        pg.evaluate("""(i)=>{const e=document.querySelectorAll('.xref')[i];
          e.scrollIntoView({block:'start'}); window.scrollBy(0,-80);}""", i)
        pg.wait_for_timeout(400)
        pg.query_selector_all(".xref")[i].screenshot(
            path=os.path.join(HERE, "_状态", "slim_%s.png" % kw))
        b.close()


if __name__ == "__main__":
    main()
