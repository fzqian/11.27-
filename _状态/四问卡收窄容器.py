# -*- coding: utf-8 -*-
"""把 P26–P30 那段四问卡套进与上方卡片相同的容器（section.sec > .xref-body）。

原因：这几张卡是追加插入的，直接挂在 body 下，宽度吃满 1280；
上方 P04/P05/P13/P20 在 section.sec（max-width:1180，左右 padding 28）里，内容宽 1124。
只加容器，不动卡片内容和 xfData。幂等：已套过就跳过。

用法：python _状态/四问卡收窄容器.py [--dry]
"""
import argparse
import datetime as dt
import io
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(HERE, "定级探需(可用于案例分享).html")
BACK = os.path.join(HERE, "_备份")
MARK_B, MARK_E = "<!--SIWEN-B-->", "<!--SIWEN-E-->"

OPEN = '<section class="sec" style="padding-top:0;padding-bottom:0"><div class="xref-body">'
CLOSE = "</div></section>"

ap = argparse.ArgumentParser()
ap.add_argument("--dry", action="store_true")
a = ap.parse_args()

page = io.open(PAGE, encoding="utf-8").read()
orig = page

s = page.find(MARK_B)
e = page.find(MARK_E, s)
if s < 0 or e < 0:
    raise SystemExit("找不到 SIWEN 标记，先跑 _状态/重做四问卡.py")

inner = page[s + len(MARK_B):e]
if 'class="xref-body"' in inner:
    print("已经套过容器，跳过")
else:
    # MARK_B 后面紧跟一个换行，容器插在换行之后，保持缩进观感
    lead = "\n"
    body = inner
    if body.startswith("\r\n"):
        lead, body = "\r\n", body[2:]
    elif body.startswith("\n"):
        lead, body = "\n", body[1:]
    new_inner = lead + OPEN + "\n" + body.rstrip("\n") + "\n" + CLOSE + "\n"
    page = page[:s + len(MARK_B)] + new_inner + page[e:]
    print("已插入容器：%d → %d 字符" % (len(orig), len(page)))

if a.dry:
    io.open(PAGE + ".dry", "w", encoding="utf-8").write(page)
    print("dry 写入 %s.dry" % PAGE)
    raise SystemExit

if page != orig:
    d = os.path.join(BACK, dt.datetime.now().strftime("%Y%m%d-%H%M%S") + "_四问卡收窄容器")
    os.makedirs(d, exist_ok=True)
    io.open(os.path.join(d, "定级探需.改前.html.bak"), "w", encoding="utf-8").write(orig)
    io.open(PAGE, "w", encoding="utf-8").write(page)
    print("备份目录：", d)
    print("写入完成：%d 字符" % len(page))
