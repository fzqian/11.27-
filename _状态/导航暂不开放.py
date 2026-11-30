# -*- coding: utf-8 -*-
"""把导航里的「定级探需」「方案报价」改成「暂不开放」占位（灰字 + 小标，点不动）。

用法：
    python _状态/导航暂不开放.py            # 执行
    python _状态/导航暂不开放.py --dry      # 只报告，不写文件

恢复：从 _备份/*-定级探需方案报价改暂不开放前_*.html.bak 拷回即可。
"""
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PAGES = [
    "index.html",
    "价值传递(可用于案例分享).html",
    "定级探需(可用于案例分享).html",
    "方案报价(可用于案例分享).html",
    "价值传递-正反对照(可用于案例分享).html",
]

# 要关掉的导航项
ITEMS = ["定级探需", "方案报价"]

# <a ...>名称</a>，允许任意属性、任意空白
A_RE = r'<a\b[^>]*href="%s\(可用于案例分享\)\.html"[^>]*>\s*%s\s*</a>'
OFF = '<span class="nav-off" aria-disabled="true">%s<em>暂不开放</em></span>'

# 正反对照页自带一份内联样式，没有 .nav-off，补一小段（只在缺的时候加）
NAV_OFF_CSS = """
/* 还没做的阶段：灰字 + 「暂不开放」小标，点不动 */
.nav-off{color:#A8A396;cursor:default;user-select:none}
.nav-off em{font-style:normal;font-size:10.5px;line-height:1;padding:3px 5px;
  border:1px solid #DED9CC;border-radius:999px;color:#B3AEA1;letter-spacing:0;margin-left:6px;
  vertical-align:1px;display:inline-block}
"""


def main():
    dry = "--dry" in sys.argv
    for page in PAGES:
        path = os.path.join(HERE, page)
        if not os.path.exists(path):
            print("跳过（不存在）:", page)
            continue
        with io.open(path, "r", encoding="utf-8", newline="") as f:
            s = f.read()
        before = s
        hits = []
        for name in ITEMS:
            pat = re.compile(A_RE % (re.escape(name), re.escape(name)))
            s, n = pat.subn(OFF % name, s)
            hits.append((name, n))
        if s != before and ".nav-off" not in before and ".nav-off{" not in s:
            # 只有本来没有这段样式的页面才补
            if "<style>" in s:
                s = s.replace("<style>", "<style>" + NAV_OFF_CSS, 1)
        print("%-46s %s  %s" % (page, ", ".join("%s→%d 处" % h for h in hits),
                                "已改" if s != before else "无变化"))
        if not dry and s != before:
            with io.open(path, "w", encoding="utf-8", newline="") as f:
                f.write(s)


if __name__ == "__main__":
    main()
