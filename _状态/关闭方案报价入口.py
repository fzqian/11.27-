# -*- coding: utf-8 -*-
"""把各页面里「方案报价」的跳转改成不可点的「暂不开放」小标。幂等，可重复跑。

- 四个带 nav 的页面：<a href="方案报价(...)">方案报价</a> -> span.nav-off
- 价值传递-正反对照：该页样式自包含、没引 kit.css，补一条 .nav-off 规则
- lan.html：卡片改为不可点的 div.card.off，带「暂不开放」小标

不删文件、不动方案报价页本身，只关入口。
"""
import io, os, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(HERE)

LINK = '<a href="方案报价(可用于案例分享).html">方案报价</a>'
OFF = '<span class="nav-off" aria-disabled="true">方案报价<em>暂不开放</em></span>'

NAV_PAGES = [
    "index.html",
    "定级探需(可用于案例分享).html",
    "价值传递(可用于案例分享).html",
    "价值传递-正反对照(可用于案例分享).html",
]

CSS_PATCH = """.nav-links .nav-off{display:inline-flex;align-items:center;gap:6px;color:#A8A396;
  white-space:nowrap;cursor:default;user-select:none}
.nav-links .nav-off em{font-style:normal;font-size:10.5px;line-height:1;padding:3px 5px;
  border:1px solid #DED9CC;border-radius:999px;color:#B3AEA1;letter-spacing:0}
"""

CARD_OLD = """    <a class="card" href="方案报价(可用于案例分享).html">
      <b>方案报价</b>
      <span>报价不是抛数字，是把方案对上需求 · 4 张卡 + 9 组</span>
    </a>"""

CARD_NEW = """    <div class="card off" aria-disabled="true">
      <b>方案报价</b>
      <span>报价不是抛数字，是把方案对上需求 · 4 张卡 + 9 组</span>
      <span class="tag soon">暂不开放</span>
    </div>"""

CARD_CSS = """.card.off{display:block;color:inherit;background:#FBFAF6;
  border:1px dashed #E6E1D6;border-radius:14px;padding:16px 18px;margin-bottom:10px;
  box-shadow:none;user-select:none}
.card.off b{color:#6B7280}
.card .tag.soon{margin-top:9px;font-size:11.5px;color:#8A8272;background:#F1EEE4;
  border-radius:999px;padding:2px 10px 3px;letter-spacing:.02em}
"""


def patch_nav(name):
    s = io.open(name, encoding="utf-8").read()
    hit = s.count(LINK)
    if hit == 0 and OFF in s:
        return name, "already", 0
    if hit != 1:
        raise SystemExit("%s 命中 %d 次，预期 1 次，停手" % (name, hit))
    s = s.replace(LINK, OFF)
    # 样式自包含、又没写过 .nav-off 的页面（正反对照页）才补
    if ".nav-links .nav-off" not in s and "assets/kit.css" not in s:
        s = s.replace("</style>", CSS_PATCH + "</style>", 1)
    io.open(name, "w", encoding="utf-8").write(s)
    return name, "patched", hit


def patch_card():
    name = "lan.html"
    s = io.open(name, encoding="utf-8").read()
    if CARD_OLD in s:
        s = s.replace(CARD_OLD, CARD_NEW)
        if ".card.off" not in s:
            s = s.replace("</style>", CARD_CSS + "</style>", 1)
        io.open(name, "w", encoding="utf-8").write(s)
        return name, "patched"
    if 'class="card off"' in s:
        return name, "already"
    raise SystemExit("lan.html 卡片结构对不上，停手")


if __name__ == "__main__":
    for p in NAV_PAGES:
        print(*patch_nav(p))
    print(*patch_card())
