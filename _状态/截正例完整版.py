# -*- coding: utf-8 -*-
"""定级探需：把某组切到完整版，截图看条数与渲染是否正常。

用法：python _状态/截正例完整版.py 赵先生 122
"""
import os
import sys

from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(HERE, "定级探需(可用于案例分享).html")
OUT = os.path.join(HERE, "_状态")


def main():
    kw = sys.argv[1] if len(sys.argv) > 1 else "赵先生"
    cnt = sys.argv[2] if len(sys.argv) > 2 else ""
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome")
        pg = b.new_page(viewport={"width": 1440, "height": 1200}, device_scale_factor=2)
        pg.goto("file:///" + PAGE.replace("\\", "/"))
        pg.wait_for_timeout(700)

        info = pg.evaluate("""(kw) => {
          const out=[];
          document.querySelectorAll('.xref').forEach((e,i)=>{
            const hd=e.querySelector('.xref-hd');
            const txt=hd?hd.innerText.replace(/\\s+/g,' ').slice(0,60):'';
            if(txt.includes(kw)||e.innerText.includes(kw)) out.push({i, txt, id:e.id||'', mode:!!e.querySelector('.xrmode')});
          });
          return out;
        }""", kw)
        print(info)
        if not info:
            raise SystemExit("没找到 %s" % kw)
        g = info[0]

        # 点这组的「完整版」
        pg.evaluate("""(i) => {
          const e=document.querySelectorAll('.xref')[i];
          const b=e.querySelector('.xrmode[data-xmode="full"]');
          if(b) b.click();
        }""", g["i"])
        pg.wait_for_timeout(800)
        pg.evaluate("""(i) => {
          const e=document.querySelectorAll('.xref')[i];
          e.scrollIntoView({block:'start'});
          window.scrollBy(0,-90);
        }""", g["i"])
        pg.wait_for_timeout(500)

        el = pg.query_selector_all(".xref")[g["i"]]
        el.screenshot(path=os.path.join(OUT, "full_%s%s.png" % (kw, ("_" + cnt) if cnt else "")))

        stat = pg.evaluate("""(i) => {
          const e=document.querySelectorAll('.xref')[i];
          const cols=e.querySelectorAll('.xfcol');
          return {cols:[...cols].map(c=>({n:c.querySelectorAll('.xfchat > *').length,
                  txt:(c.querySelector('.xfchd')||{}).innerText||''}))};
        }""", g["i"])
        print(stat)
        b.close()


if __name__ == "__main__":
    main()
