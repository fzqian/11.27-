# -*- coding: utf-8 -*-
"""临时：列出每个对照块的头文字与有没有「完整版」按钮。"""
import os

from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(HERE, "定级探需(可用于案例分享).html")

JS = r"""
() => [...document.querySelectorAll('.xref')].map((e, i) => {
  const hd = e.querySelector('.xref-hd');
  const btns = [...e.querySelectorAll('.xrmode')].map(b => b.innerText.replace(/\s+/g, '') + '=' + b.dataset.xmode);
  return [i, (hd ? hd.innerText : e.innerText).replace(/\s+/g, ' ').slice(0, 40), btns.join(' | ')];
})
"""


def main():
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome")
        pg = b.new_page(viewport={"width": 1440, "height": 1000})
        pg.goto("file:///" + PAGE.replace("\\", "/"))
        pg.wait_for_timeout(700)
        for r in pg.evaluate(JS):
            print(r)
        b.close()


if __name__ == "__main__":
    main()
