# -*- coding: utf-8 -*-
"""把导航里的「定级探需」「方案报价」从「暂不开放」还原成可点链接。

用法：
    python _状态/导航恢复开放.py            # 执行
    python _状态/导航恢复开放.py --dry      # 只报告

反向操作用 _状态/导航暂不开放.py；两边的正则互为逆运算。
每页按「自己是哪一阶段」决定要不要给该项加 class="on"。
"""
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# 页面 -> 该页自己的导航项（None 表示不需要高亮）
PAGES = {
    "index.html": None,                              # 接通建联，另有 <a class="on">
    "价值传递(可用于案例分享).html": None,
    "定级探需(可用于案例分享).html": "定级探需",
    "方案报价(可用于案例分享).html": "方案报价",
    "价值传递-正反对照(可用于案例分享).html": None,   # 它用 · 正反对照 文字占位
}

ITEMS = ["定级探需", "方案报价"]

OFF_RE = r'<span class="nav-off" aria-disabled="true">\s*%s\s*<em>暂不开放</em>\s*</span>'
A_ON = '<a href="%s(可用于案例分享).html" class="on">%s</a>'
A_OFF = '<a href="%s(可用于案例分享).html">%s</a>'

# 只给「本页就是这一项」的页面加 on
def link(name, current):
    if current == name:
        return A_ON % (name, name)
    return A_OFF % (name, name)


def main():
    dry = "--dry" in sys.argv
    for page, current in PAGES.items():
        path = os.path.join(HERE, page)
        if not os.path.exists(path):
            print("跳过（不存在）:", page)
            continue
        with io.open(path, "r", encoding="utf-8", newline="") as f:
            s = f.read()
        before = s
        hits = []
        for name in ITEMS:
            s, n = re.subn(OFF_RE % re.escape(name), link(name, current), s)
            hits.append((name, n))
        # 本页自己的那一项要确保带 on（还原后样式对）
        print("%-46s %s  %s" % (page, ", ".join("%s→%d" % h for h in hits),
                                "已改" if s != before else "无变化"))
        if not dry and s != before:
            with io.open(path, "w", encoding="utf-8", newline="") as f:
                f.write(s)


if __name__ == "__main__":
    main()
