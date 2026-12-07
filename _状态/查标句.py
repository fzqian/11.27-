# -*- coding: utf-8 -*-
"""临时检查：某组完整版里带圈号/标句的行，看 chip 有没有挂错句子。"""
import os
import sys

from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(HERE, "定级探需(可用于案例分享).html")

JS = r"""
(kw) => {
  const e = [...document.querySelectorAll('.xref')].find(x => x.innerText.includes(kw));
  if (!e) return {err: 'no group'};
  const btn = e.querySelector('.xrmode[data-xmode="full"]');
  if (btn) btn.click();
  return {ok: true};
}
"""

JS2 = r"""
(kw) => {
  const e = [...document.querySelectorAll('.xref')].find(x => x.innerText.includes(kw));
  const cols = [...e.querySelectorAll('.xfcol')];
  const c = cols[cols.length - 1];
  return [...c.querySelectorAll('.xf-r')].filter(r => r.className.includes('tg') || r.className.includes('hit2'))
    .map(r => {
      const chip = r.querySelector('.tg-l b, .tg-l');
      const body = r.querySelector('.xf-b, .b, span');
      return [r.className, (r.innerText || '').replace(/\s+/g, ' ').slice(0, 34)];
    });
}
"""


def main():
    kw = sys.argv[1] if len(sys.argv) > 1 else "王先生·河南"
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome")
        pg = b.new_page(viewport={"width": 1440, "height": 1000})
        pg.goto("file:///" + PAGE.replace("\\", "/"))
        pg.wait_for_timeout(700)
        print(pg.evaluate(JS, kw))
        pg.wait_for_timeout(600)
        for row in pg.evaluate(JS2, kw):
            print(row)
        b.close()


if __name__ == "__main__":
    main()
