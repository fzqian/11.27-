# -*- coding: utf-8 -*-
"""临时：整页点一遍「完整版」，看有没有 JS 报错、横向溢出、条数是否对得上。"""
import os

from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(HERE, "定级探需(可用于案例分享).html")

JS = r"""
() => {
  const out = [];
  document.querySelectorAll('.xref').forEach((e, i) => {
    const b = e.querySelector('.xrmode[data-xmode="full"]');
    if (b) b.click();
    const hd = e.querySelector('.xfchd');
    out.push([i, (hd ? hd.innerText : '').replace(/\s+/g, ' ').slice(0, 46)]);
  });
  return out;
}
"""

JS_OVER = r"""
() => {
  const w = document.documentElement.clientWidth, bad = [];
  document.querySelectorAll('body *').forEach(e => {
    const r = e.getBoundingClientRect();
    if (r.width > 0 && (r.right > w + 1 || r.left < -1)) bad.push((e.className || e.tagName) + '');
  });
  return bad.slice(0, 8);
}
"""


def main():
    errs = []
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome")
        pg = b.new_page(viewport={"width": 1440, "height": 1000})
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto("file:///" + PAGE.replace("\\", "/"))
        pg.wait_for_timeout(800)
        rows = pg.evaluate(JS)
        pg.wait_for_timeout(600)
        for r in rows:
            print(r)
        print("overflow:", pg.evaluate(JS_OVER))
        print("errors:", errs[:5])
        b.close()


if __name__ == "__main__":
    main()
