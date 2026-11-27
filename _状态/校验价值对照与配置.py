# -*- coding: utf-8 -*-
"""校验：价值传递页每张对照卡「做对的样子」那栏的气泡，跟配置里 good.msgs 是否逐句一致。

为什么要这一步：
  这页被手改过很多次（卡片头、老师名、注释掉的组），重跑生成器会冲掉。
  所以只在「现页面 == 配置」的组上做元素级插入，不一致的组跳过并报出来。
"""
import html
import io
import json
import os
import re

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(HERE, "价值传递(可用于案例分享).html")
CFG = os.path.join(HERE, "配置与数据", "配置_正反对照.json")


def strip_comments(s):
    return re.sub(r"<!--.*?-->", "", s, flags=re.S)


def balanced(seg, start):
    """从 seg[start] 处的 <div …> 开始，返回包含配对 </div> 的片段。"""
    depth = 0
    i = start
    tag = re.compile(r"<(/?)div\b[^>]*>")
    while True:
        m = tag.search(seg, i)
        if not m:
            return seg[start:]
        if m.group(1):
            depth -= 1
            if depth == 0:
                return seg[start:m.end()]
        else:
            depth += 1
        i = m.end()


def cards(page):
    """按 <article class="xr" 切卡片，返回 [(线索ID, 卡片html)]。"""
    marks = [m.start() for m in re.finditer(r'<article class="xr" data-xno=', page)]
    out = []
    for i, s in enumerate(marks):
        e = marks[i + 1] if i + 1 < len(marks) else len(page)
        seg = page[s:e]
        m = re.search(r'线索\s*(\d+)', seg)
        out.append((m.group(1) if m else "?", seg))
    return out


def good_ms(seg):
    k = seg.find('<div class="xr-col good">')
    if k < 0:
        return ""
    t = seg.find('<div class="xr-ms">', k)
    if t < 0:
        return ""
    return balanced(seg, t)


def bubbles(seg):
    out = []
    for m in re.finditer(r'<div class="xr-bub[^"]*">(.*?)</div>', seg, re.S):
        s = re.sub(r'<i class="[^"]*"[^>]*></i>', "", m.group(1))
        s = re.sub(r"<[^>]+>", "", s)
        out.append(html.unescape(s).strip())
    return out


def main():
    page = strip_comments(io.open(PAGE, encoding="utf-8").read())
    cfg = json.load(io.open(CFG, encoding="utf-8"))
    byid = {str(c.get("id")): c for c in cfg["cases"]}

    bad = 0
    for cid, seg in cards(page):
        c = byid.get(cid)
        if not c:
            print("线索 %s —— 配置里没有" % cid)
            continue
        got = bubbles(good_ms(seg))
        want = [(x.get("x") or "").strip() for x in c["good"]["msgs"]]
        ok = got == want
        print("线索 %s  页面 %d 句 / 配置 %d 句  %s"
              % (cid, len(got), len(want), "一致" if ok else "★不一致"))
        if not ok:
            bad += 1
            for i in range(max(len(got), len(want))):
                g = got[i] if i < len(got) else "（缺）"
                w = want[i] if i < len(want) else "（缺）"
                if g != w:
                    print("   第 %d 句\n     页面：%s\n     配置：%s"
                          % (i + 1, g[:80].replace("\n", " "), w[:80].replace("\n", " ")))
    print("\n共 %d 张卡，%d 张与配置不一致" % (len(cards(page)), bad))


if __name__ == "__main__":
    main()
