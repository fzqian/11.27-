# -*- coding: utf-8 -*-
import urllib.parse
from playwright.sync_api import sync_playwright
URL = "http://127.0.0.1:8899/" + urllib.parse.quote("价值传递(可用于案例分享).html")
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    pg = b.new_page(viewport={"width": 1440, "height": 1000})
    pg.goto(URL, wait_until="load"); pg.wait_for_timeout(600)
    pg.click('.xr-mb[data-xf="01"]'); pg.wait_for_timeout(400)
    pg.click('.xf-tab[data-xfp="good"]'); pg.wait_for_timeout(400)
    print(pg.evaluate("""() => {
      const pane = document.querySelector('#xfGood');
      const hits = [...pane.querySelectorAll('.hit1,.hit2')];
      const body = document.querySelector('.xf-body');
      return {
        marks: (window.__dbg || 'n/a'),
        hits: hits.map(h => ({cls: h.className, txt: h.textContent.slice(0, 30), top: Math.round(h.getBoundingClientRect().top)})),
        bodyScrollTop: body.scrollTop, bodyScrollH: body.scrollHeight, bodyClientH: body.clientHeight,
        bubShadow: hits.length ? getComputedStyle(hits[0].querySelector('.xf-bub')).boxShadow : 'none',
      };
    }"""))
    pg.click("#xfJump"); pg.wait_for_timeout(900)
    print("跳转后 scrollTop:", pg.eval_on_selector(".xf-body", "e => Math.round(e.scrollTop)"))
    print("首个 hit 顶部:", pg.evaluate("""() => {
      const h = document.querySelector('#xfGood .hit1, #xfGood .hit2');
      return h ? Math.round(h.getBoundingClientRect().top) : null;
    }"""))
    b.close()
