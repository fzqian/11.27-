# -*- coding: utf-8 -*-
"""临时：合并要点后全页自检 —— 14 组切完整版、查 ③ 残留、查横向溢出。"""
import os
import re

from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(HERE, "定级探需(可用于案例分享).html").replace("\\", "/")


def main():
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome")
        pg = b.new_page(viewport={"width": 1440, "height": 900})
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto("file:///" + PAGE)
        pg.wait_for_timeout(800)

        n = pg.evaluate("()=>document.querySelectorAll('article.xr').length")
        print("组数", n)
        for i in range(n):
            pg.evaluate("""(i)=>{const e=document.querySelectorAll('article.xr')[i];
              const b=e.querySelector('.xrmode[data-xmode="full"]'); if(b)b.click();}""", i)
            pg.wait_for_timeout(120)
        pg.wait_for_timeout(500)

        over = pg.evaluate("""()=>[...document.querySelectorAll('.xfchat,.xfcol,.xfwrap')]
            .filter(e=>e.scrollWidth - e.clientWidth > 2)
            .map(e=>e.className+':'+e.scrollWidth+'/'+e.clientWidth)""")
        print("横向溢出", over)

        bad = pg.evaluate("""()=>{
          const out=[];
          document.querySelectorAll('.xf-chip,.cl-chip,.xr-chip,.xr-st,.cl-legend,.xf-tags').forEach(e=>{
            const t=e.innerText.replace(/\\s+/g,' ');
            if(t.includes('③')||t.includes('时间与资金门槛')) out.push(t.slice(0,40));
          });
          return out;}""")
        print("仍带③或旧名的标签", len(bad), bad[:8])

        # 组头 chip
        print(pg.evaluate("""()=>[...document.querySelectorAll('.xr-h')]
            .map(h=>h.innerText.replace(/\\s+/g,' ').slice(0,46))"""))
        print("errors", errs)
        b.close()


if __name__ == "__main__":
    main()
