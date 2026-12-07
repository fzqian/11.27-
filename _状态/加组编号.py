# -*- coding: utf-8 -*-
"""给每个对照组卡头补一个审阅号：单组区块用 P 号，多组区块用 P13-1 / P13-2 / P13-3。
已有板块编号（data-ptag）一律不动。
用法：python _状态/加组编号.py
"""
import io, os, re, sys, shutil, datetime

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(HERE, "定级探需(可用于案例分享).html")

STYLE = ("display:inline-block;background:#F1F5F9;color:#334155;border:1px solid #CBD5E1;"
         "border-radius:6px;padding:1px 7px 2px;font:700 11px/1.45 -apple-system,"
         "'PingFang SC','Microsoft YaHei',sans-serif;letter-spacing:.03em;"
         "font-style:normal;vertical-align:1px;margin-right:2px;")


def sections(p):
    """返回 [(start, end, pno)]，跳过专题条。"""
    out = []
    for m in re.finditer(r'<section class="xref xref-auto" data-for="([^"]+)"', p):
        if m.group(1).startswith("专题"):
            continue
        s = m.start()
        # depth 配对 </section>
        depth, i, end = 0, s, len(p)
        for t in re.finditer(r'<section\b|</section>', p[s:]):
            if t.group(0).startswith("</"):
                depth -= 1
                if depth == 0:
                    end = s + t.end()
                    break
            else:
                depth += 1
        head = p[s:end][:1600]
        mm = re.search(r'<b [^>]*>(P\d{2})</b>', head)
        out.append((s, end, mm.group(1) if mm else ""))
    return out


def main():
    p = io.open(PAGE, encoding="utf-8").read()
    p = re.sub(r'<span data-gtag="1"[^>]*>.*?</span>', '', p, flags=re.S)
    p = re.sub(r'<span data-group="1"[^>]*>.*?</span>', '', p, flags=re.S)

    ins = []   # (pos, html)
    for s, e, pno in sections(p):
        seg = p[s:e]
        nos = [m for m in re.finditer(r'<span class="xr-no">([^<]*)</span>', seg)]
        if not nos or not pno:
            continue
        multi = len(nos) > 1
        for k, m in enumerate(nos, 1):
            label = "%s-%d" % (pno, k) if multi else pno
            html = '<span data-group="1" style="%s">%s</span>' % (STYLE, label)
            ins.append((s + m.end(), html))
            print("  %s → 组 %s（%s）" % (label, m.group(1), pno))

    for pos, html in sorted(ins, reverse=True):
        p = p[:pos] + html + p[pos:]

    ts = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    bak = os.path.join(HERE, "_备份", "定级探需-加组编号前_%s.html.bak" % ts)
    os.makedirs(os.path.dirname(bak), exist_ok=True)
    shutil.copy2(PAGE, bak)
    io.open(PAGE, "w", encoding="utf-8", newline="").write(p)
    print("共 %d 组；备份 %s" % (len(ins), bak))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
