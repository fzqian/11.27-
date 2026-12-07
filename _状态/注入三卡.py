# -*- coding: utf-8 -*-
"""把《定级探需》页里的三张正例卡整块换成配置里的新案例。

只动 `<article id="mN">…</article>` 这三段，hero / 导航 / 样式 / 页脚一个字不碰。
卡里原有的对照区（xref）会跟着旧卡一起删掉——这正是「原来的案例全部删除」，
之后由 工具/注入对照块.py 按新案例重新挂。

用法：
    python _状态/注入三卡.py --dry
    python _状态/注入三卡.py
"""
import argparse
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "工具"))
sys.stdout.reconfigure(encoding="utf-8")

import 案例页生成器 as GEN      # noqa: E402
import 写入守护 as GUARD        # noqa: E402

CFG = os.path.join(HERE, "配置与数据", "配置_定级探需.json")
PAGE = os.path.join(HERE, "定级探需(可用于案例分享).html")


def article_span(page, start):
    """从 `<article id="mN"` 起做标签配对，找到**它自己的** </article>。

    不能直接 page.find("</article>")：卡里可能嵌着对照区的 <article class="xr">，
    那样取到的是第一组对照卡的闭合，替换完旧卡会剩半截（旧的 data-for、旧组数都留在页面上）。
    """
    depth = 0
    for m in re.finditer(r"<article\b[^>]*>|</article>", page[start:]):
        if m.group(0).startswith("</"):
            depth -= 1
            if depth == 0:
                return start + m.end()
        else:
            depth += 1
    return -1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()

    cfg = json.load(io.open(CFG, encoding="utf-8"))
    page = io.open(PAGE, encoding="utf-8").read()
    before = len(page.encode("utf-8"))

    for i, case in enumerate(cfg["cases"], start=1):
        new = GEN.case_html(case, cfg, i)
        tag = '<article id="m%d"' % i
        s = page.find(tag)
        if s < 0:
            raise SystemExit("页面里找不到 %s" % tag)
        e = article_span(page, s)
        if e < 0:
            raise SystemExit("%s 没有闭合" % tag)
        old = page[s:e]
        print("  m%d %-12s 旧 %6d 字 → 新 %6d 字%s"
              % (i, case["customer"]["label"], len(old), len(new),
                 "（旧卡里带 %d 组对照）" % old.count('<article class="xr"')
                 if '<article class="xr"' in old else ""))
        page = page[:s] + new + page[e:]

    after = len(page.encode("utf-8"))
    print("\n页面 %d → %d 字节" % (before, after))
    if "xref-auto" in page:
        print("  注意：页面里还有 xref-auto 残留")
    if a.dry:
        print("（--dry，没写文件）")
        return

    if not GUARD.guard(PAGE, force=a.force, note="定级探需换三卡"):
        return 2
    io.open(PAGE, "w", encoding="utf-8", newline="\n").write(page)
    GUARD.record(PAGE, "定级探需换三卡")
    print("写出 %s" % os.path.relpath(PAGE, HERE))


if __name__ == "__main__":
    main()
