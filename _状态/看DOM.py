# -*- coding: utf-8 -*-
"""只读：用 Chromium 打开页面，打印真实渲染后的 DOM 骨架 + 各关键块的尺寸/背景。
用法：python _状态/看DOM.py
"""
import os, json, pathlib
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent.parent
PAGE = HERE / "定级探需(可用于案例分享).html"

JS = r"""
() => {
  const MAXD = 4;
  function desc(el){
    let s = el.tagName.toLowerCase();
    if (el.id) s += '#' + el.id;
    if (el.className && typeof el.className === 'string') {
      const c = el.className.trim().split(/\s+/).slice(0,3).join('.');
      if (c) s += '.' + c;
    }
    const at = [];
    for (const a of ['data-xno','data-ptag','data-group','data-for','data-gradezone']) {
      if (el.hasAttribute(a)) at.push(a.replace('data-','')+'='+el.getAttribute(a));
    }
    if (at.length) s += ' [' + at.join(' ') + ']';
    return s;
  }
  function walk(el, d, out){
    if (d > MAXD) return;
    if (['SCRIPT','STYLE','NOSCRIPT'].includes(el.tagName)) return;
    const r = el.getBoundingClientRect();
    const top = Math.round(r.top + window.scrollY);
    const h = Math.round(r.height);
    // 只保留有可见高度的块
    out.push({d, s: desc(el), top, h});
    for (const c of el.children) walk(c, d+1, out);
  }
  const roots = [document.querySelector('main') || document.body];
  const out = [];
  walk(document.body, 0, out);
  return out;
}
"""

with sync_playwright() as p:
    try:
        b = p.chromium.launch(channel="msedge")
    except Exception:
        b = p.chromium.launch(channel="chrome")
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(PAGE.as_uri())
    pg.wait_for_timeout(1200)
    rows = pg.evaluate(JS)
    for r in rows:
        if r["h"] == 0:
            continue
        print("%6d %4d %s%s" % (r["top"], r["h"], "  " * r["d"], r["s"]))
    # 关键块样式
    info = pg.evaluate(r"""
      () => {
        const q = s => document.querySelector(s);
        const o = {};
        for (const [k, sel] of Object.entries({
          m1: '#m1', live1: '#live1', xref1: 'section.xref[data-for="刘先生·成都"]',
          xr01: 'article[data-xno="01"]', xref2: 'section.xref[data-for="王先生·河南"]',
          m2: '#m2', live2: '#live2'
        })) {
          const el = q(sel);
          if (!el) { o[k] = null; continue; }
          const cs = getComputedStyle(el);
          const r = el.getBoundingClientRect();
          o[k] = {parent: el.parentElement.tagName + '.' + (el.parentElement.className||''),
                  bg: cs.backgroundColor, pad: cs.padding, mar: cs.margin,
                  radius: cs.borderRadius, top: Math.round(r.top + scrollY), h: Math.round(r.height)};
        }
        return o;
      }
    """)
    print("\n--- 关键块 ---")
    print(json.dumps(info, ensure_ascii=False, indent=1))
    b.close()
