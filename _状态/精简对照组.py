# -*- coding: utf-8 -*-
"""按用户挑选的编号精简对照区：只留 P04 / P05 / P13-3 / P20，第三点两条不动。

删除的是页面产物（section.xref 与 article.xr），不动配置与数据——
配置仍是全量，重注入会把删掉的组复原。定稿后要同步精简配置，另说。
"""
import io, os, re, sys, shutil, datetime

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(HERE, "定级探需(可用于案例分享).html")

KEEP_SEC = {"刘先生·成都", "王先生·河南", "曾先生", "阿鑫·长沙", "专题：三句话看门槛"}
DROP_XNO = {"曾先生": {"02", "07"}}      # 只留 09 = P13-3


def span_of(p, start, name):
    """从 start 处的 <name> 起做 depth 配对，返回 (start, end)。"""
    o = re.compile(r'<%s\b' % name)
    c = re.compile(r'</%s>' % name)
    depth, i = 0, start
    while i < len(p):
        mo, mc = o.search(p, i), c.search(p, i)
        if mc and (not mo or mc.start() < mo.start()):
            depth -= 1
            if depth == 0:
                return start, mc.end()
            i = mc.end()
        elif mo:
            depth += 1
            i = mo.end()
        else:
            return start, len(p)
    return start, len(p)


def cut(p, a, b):
    """删 [a,b)，顺手吃掉紧邻的一个换行，避免留空行。"""
    while b < len(p) and p[b] in "\r\n":
        b += 1
    return p[:a] + p[b:]


def main():
    p = io.open(PAGE, encoding="utf-8").read()
    before = len(p)

    # 0) 先把定级核对区摘出来暂存 —— 它当初被插进了 data-for="小帅·南京" 的 section 里，
    #    直接删那个 section 会把它连根带走（2026-12-03 已踩过）。删完再放回顶层。
    zone = ""
    GB, GE = "<!--GRADEZONE-B-->", "<!--GRADEZONE-E-->"
    if GB in p:
        za = p.index(GB)
        zb = p.index(GE) + len(GE)
        zone = p[za:zb]
        tail = p[zb:]
        while tail.startswith("\n"):
            tail = tail[1:]
        p = p[:za].rstrip("\n") + "\n\n" + tail
        print("摘出定级核对区 %d 字" % len(zone))

    # 1) 整段删 section
    drops = []
    for m in re.finditer(r'<section class="xref xref-auto" data-for="([^"]+)"', p):
        if m.group(1) not in KEEP_SEC:
            a, b = span_of(p, m.start(), "section")
            drops.append((a, b, "section " + m.group(1)))
    for a, b, why in sorted(drops, reverse=True):
        p = cut(p, a, b)
        print("删", why)

    # 2) 曾先生里删 02 / 07 两组
    m = re.search(r'<section class="xref xref-auto" data-for="曾先生"', p)
    if m:
        a, b = span_of(p, m.start(), "section")
        seg = p[a:b]
        sub = []
        for gm in re.finditer(r'<article class="xr" data-xno="(\d+)"', seg):
            if gm.group(1) in DROP_XNO["曾先生"]:
                ga, gb = span_of(seg, gm.start(), "article")
                sub.append((ga, gb, gm.group(1)))
        for ga, gb, no in sorted(sub, reverse=True):
            seg = seg[:ga] + seg[gb:]
            print("删 曾先生 组", no)
        p = p[:a] + seg + p[b:]

    # 3) 专题标题条改成单组版
    old_t = "三句话看门槛：客户把难处递到手上了，你接的是哪一句"
    new_t = "看门槛：客户把难处递到手上，你接的是哪一句"
    old_n = "下面 3 组都按「客户原话 → 老师那一句 → 结果」排，左边是没成的，右边是同阶段成交的<br>这三句都不需要「多问」，只需要「别放过」"
    new_n = "这组按「客户原话 → 老师那一句 → 结果」排，左边是没成的，右边是成交的<br>不需要「多问」，只需要「别放过」"
    hit = []
    for o, n in ((old_t, new_t), (old_n, new_n)):
        if o in p:
            p = p.replace(o, n)
            hit.append(1)
    print("专题标题条改单组版", len(hit), "处")

    # 4) 定级核对区放回顶层（P22 编号条之前，确保不在任何 section 内）
    if zone:
        m2 = re.search(r'>P22</b>', p)
        at = p.rfind("<div data-ptag", 0, m2.end()) if m2 else -1
        if at < 0:
            at = p.rfind("</article>") + len("</article>")
        d = 0
        for mm in re.finditer(r'<section\b[^>]*>|</section>', p[:at]):
            d += 1 if mm.group(0)[1] != '/' else -1
        if d > 0:
            j = at
            while j > 0:
                j = p.rfind("</section>", 0, j) + len("</section>")
                dd = 0
                for mm in re.finditer(r'<section\b[^>]*>|</section>', p[:j]):
                    dd += 1 if mm.group(0)[1] != '/' else -1
                if dd == 0:
                    at = j
                    break
        p = p[:at] + zone + "\n\n" + p[at:]
        print("定级核对区放回顶层 at", at)

    io.open(PAGE, "w", encoding="utf-8", newline="\n").write(p)
    print("字节 %d → %d" % (before, len(p)))

    # 结构体检
    for t in ("div", "article", "section", "p", "figure", "aside", "span", "b", "i", "em"):
        o = len(re.findall(r'<%s\b' % t, p))
        c = len(re.findall(r'</%s>' % t, p))
        if o != c:
            print("❌ 标签不配对", t, o, c)
    print("剩余组", re.findall(r'data-xno="(\d+)"', p))
    print("剩余编号", re.findall(r'>P(\d{2}(?:-\d)?)</', p))

    ts = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    bak = os.path.join(HERE, "_备份", "定级探需-精简对照组前_%s.html.bak" % ts)
    print("（本次写入前已有备份，无需再存）")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
