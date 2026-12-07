# -*- coding: utf-8 -*-
"""给页面加「板块编号」P01..Pnn，输出审阅副本（不改原页）。

用法：
  python _状态/加板块编号.py            # 生成 _状态/审阅版_板块编号.html
  python _状态/加板块编号.py --inplace  # 直接改原页（会先备份）
"""
import io, os, re, sys, shutil, datetime

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(HERE, "定级探需(可用于案例分享).html")
OUT = os.path.join(HERE, "_状态", "审阅版_板块编号.html")

NUM = ("display:inline-block;background:#111827;color:#fff;border-radius:999px;"
       "padding:3px 11px;font-weight:700;font-size:12.5px;letter-spacing:.5px;"
       "box-shadow:0 2px 6px rgba(17,24,39,.20);white-space:nowrap;font-style:normal;")
NUM_L = ("display:inline-block;background:#fff;color:#111827;border-radius:999px;"
         "padding:3px 11px;font-weight:700;font-size:12.5px;letter-spacing:.5px;"
         "box-shadow:0 2px 8px rgba(0,0,0,.28);white-space:nowrap;font-style:normal;")
TTL = ("color:#4B5563;font-weight:600;font-size:12.5px;letter-spacing:.01em;"
       "font-style:normal;")
TTL_L = ("color:rgba(255,255,255,.72);font-weight:600;font-size:12.5px;"
         "letter-spacing:.01em;font-style:normal;")


def tag(no, title="", kind="inline", light=False, wide=False):
    """kind: inline(行内，塞进标题行) / block(独立一行)；wide=脱离容器时自己居中。"""
    nb, tb = (NUM_L, TTL_L) if light is True else (NUM, TTL)
    if kind == "block":
        wrap = ("display:flex;align-items:center;gap:9px;margin:16px 0 12px;"
                "font:600 12px/1.5 -apple-system,'PingFang SC','Microsoft YaHei',sans-serif;")
        if wide:
            wrap += "max-width:1180px;margin:16px auto 12px;padding:0 28px;box-sizing:border-box;"
        inner = '<b style="%s">%s</b>' % (nb, no)
        if title:
            inner += '<i style="%s">%s</i>' % (tb, title)
        return '<div data-ptag="1" style="%s">%s</div>' % (wrap, inner)
    wrap = ("display:inline-flex;align-items:center;gap:8px;margin:0 6px 0 0;"
            "font:600 12px/1.5 -apple-system,'PingFang SC','Microsoft YaHei',sans-serif;")
    inner = '<b style="%s">%s</b>' % (nb, no)
    if title:
        inner += '<i style="%s">%s</i>' % (tb, title)
    return '<span data-ptag="1" style="%s">%s</span>' % (wrap, inner)


def span_of(p, start):
    """从 start 处的标签起做 depth 配对，返回 (open_tag_end, close_tag_start)。"""
    m = re.match(r'<(\w+)', p[start:])
    name = m.group(1)
    o, c = re.compile(r'<%s\b' % name), re.compile(r'</%s>' % name)
    depth, i = 0, start
    oe = p.index(">", start) + 1
    while i < len(p):
        mo, mc = o.search(p, i), c.search(p, i)
        if mc and (not mo or mc.start() < mo.start()):
            depth -= 1
            if depth == 0:
                return oe, mc.start()
            i = mc.end()
        elif mo:
            depth += 1
            i = mo.end()
        else:
            break
    return oe, len(p)


def card_title(p, s, e):
    seg = p[s:e]
    m = re.search(r'客户「([^」]{1,14})」', seg)
    if m:
        return m.group(1)
    m = re.search(r'data-for="([^"]+)"', seg)
    return m.group(1) if m else "案例卡"


def main():
    inplace = "--inplace" in sys.argv
    renumber = "--renumber" in sys.argv
    fill = "--fill" in sys.argv          # 只补缺：已有编号原样保留，新号从最大号往后接
    p = io.open(PAGE, encoding="utf-8").read()
    if inplace and not renumber and not fill and 'data-ptag="1"' in p:
        print("页面已有板块编号，重排会改掉用户已选定的号。")
        print("重注入后想补回丢掉的号：加 --fill（只补缺、不动已有）。")
        print("确需整页重排：加 --renumber。")
        return

    # 清掉旧编号（b/i 无嵌套，正则安全）—— fill 模式不清
    if not fill:
        p = re.sub(r'<(?:span|div) data-ptag="1"[^>]*>.*?</(?:span|div)>', '', p, flags=re.S)

    anchors = []   # (doc_pos, insert_at, title, kind, light)

    # 1 hero（深底，用浅色变体）
    i = p.find('<header')
    if i >= 0:
        oe, _ = span_of(p, i)
        j = p.find('<div class="hero-in">', oe)
        if j >= 0:
            anchors.append((i, j + len('<div class="hero-in">'),
                            "页面头部 · 标题与标准", "inline", True))

    # 2 参考话术区
    i = p.find('<section class="sec" id="m-good">')
    if i >= 0:
        oe, _ = span_of(p, i)
        j = p.find('<div class="sec-head rv">', oe)
        if j >= 0:
            anchors.append((i, j + len('<div class="sec-head rv">'),
                            "参考话术区 · 第 2 块（做对的样子）", "inline", False))

    # 3 案例卡（插在卡外面一行，卡本身 overflow:hidden 不能塞内部）
    for m in re.finditer(r'<article id="(m\d+)"', p):
        s = m.start()
        oe, ce = span_of(p, s)
        anchors.append((s, s, "案例卡 · " + card_title(p, s, ce), "block", False))

    # 4 对照区 / 专题条（塞进 .xref-hd 行首）
    for m in re.finditer(r'<section class="xref xref-auto" data-for="([^"]+)"', p):
        s = m.start()
        oe, ce = span_of(p, s)
        name = m.group(1)
        j = p.find('<div class="xref-hd">', oe)
        if j < 0:
            continue
        if name.startswith("专题"):
            anchors.append((s, j + len('<div class="xref-hd">'),
                            "专题区 · 下面 3 组都按这个切口排", "inline", False))
        else:
            anchors.append((s, j + len('<div class="xref-hd">'), name, "inline", False))

    # 5 页脚
    i = p.find('<footer')
    if i >= 0:
        anchors.append((i, i, "页脚 · 口径与说明", "block", "wide"))

    anchors.sort(key=lambda a: a[0])

    # 正序先定号：fill 模式下已有编号的锚点直接跳过，新号从最大号往后接
    used = [int(x) for x in re.findall(r'>P(\d{2})</', p)]
    nxt = (max(used) + 1) if used else 1
    plan = []
    for idx, (pos, at, ttl, kind, light) in enumerate(anchors):
        if fill:
            if 'data-ptag="1"' in p[max(0, at - 900):at + 420]:
                continue                      # 这个板块已经有号，不动
            no = "P%02d" % nxt
            nxt += 1
        else:
            no = "P%02d" % (idx + 1)
        plan.append((at, ttl, kind, light, no))

    out = p
    rows = [x for x in plan]
    for at, ttl, kind, light, no in reversed(plan):
        html = tag(no, ttl, kind, light is True, wide=(light == "wide"))
        out = out[:at] + html + out[at:]
    if fill:
        print("补号 %d 个（已有编号未动）" % len(plan))
        if not plan:
            print("没有缺失，页面未改动")
            return

    print("识别到板块 %d 个：" % len(anchors))
    for at, ttl, kind, light, no in rows:
        print("  %s  %s" % (no, ttl))

    if not inplace:
        base = '<base href="file:///%s/">\n' % HERE.replace("\\", "/")
        out = out.replace("<head>", "<head>\n" + base, 1)
        io.open(OUT, "w", encoding="utf-8", newline="").write(out)
        print("已生成：", OUT, len(out), "字符")
    else:
        ts = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
        bak = os.path.join(HERE, "_备份", "定级探需-加板块编号前_%s.html.bak" % ts)
        os.makedirs(os.path.dirname(bak), exist_ok=True)
        shutil.copy2(PAGE, bak)
        io.open(PAGE, "w", encoding="utf-8", newline="").write(out)
        print("已改原页，备份：", bak)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
