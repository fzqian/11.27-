# -*- coding: utf-8 -*-
"""把被精简脚本误删的 #gradezone 从 16:41 备份取回，插到顶层（#m-good 外、P22 编号条前）。

背景：加定级核对区.py 当初把整块插进了 <section data-for="小帅·南京"> 内部，
精简对照组.py 删「小帅」整段时连它一起删了。这里改成插在真正的顶层位置。
"""
import io, os, re, sys, shutil, datetime, hashlib, json

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(HERE, "定级探需(可用于案例分享).html")
SRC = os.path.join(HERE, "_备份", "定级探需-精简对照组前_20261203-164111.html.bak")

B = "<!--GRADEZONE-B-->"
E = "<!--GRADEZONE-E-->"


def section_depth(p, at):
    """at 之前有几个未闭合 <section>。"""
    d = 0
    for m in re.finditer(r'<section\b[^>]*>|</section>', p[:at]):
        d += 1 if m.group(0)[1] != '/' else -1
    return d


def main():
    assert os.path.exists(SRC), SRC
    src = io.open(SRC, encoding="utf-8").read()
    a = src.index(B)
    b = src.index(E) + len(E)
    zone = src[a:b].rstrip()

    p = io.open(PAGE, encoding="utf-8").read()
    before = len(p)

    # 已存在就先剥掉，保证幂等
    if B in p:
        x = p.index(B)
        y = p.index(E) + len(E)
        while y < len(p) and p[y] in "\r\n":
            y += 1
        p = p[:x] + p[y:]
        print("剥掉旧的（若有）")

    # 锚点：P22 编号条那个 div 的起点
    m = re.search(r'>P22</b>', p)
    assert m, "找不到 P22 编号条"
    at = p.rfind("<div data-ptag", 0, m.end())
    assert at > 0, "找不到 P22 的 div"
    # 若落在 section 内部，退到最近一个「让栈深归零」的 </section> 之后
    if section_depth(p, at) > 0:
        j = at
        while j > 0:
            j = p.rfind("</section>", 0, j)
            assert j > 0, "找不到顶层闭合点"
            j += len("</section>")
            if section_depth(p, j) == 0:
                at = j
                break
        print("锚点在 section 内 → 退到顶层", at)

    p = p[:at] + zone + "\n\n" + p[at:]

    # 样式
    if "assets/grade.css" not in p:
        i = p.find('<link rel="stylesheet" href="assets/qrail.css')
        j = p.find(">", i) + 1
        p = p[:j] + '\n<link rel="stylesheet" href="assets/grade.css?v=1">' + p[j:]
        print("补回 grade.css 引用")

    # 写前备份
    ts = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    bak = os.path.join(HERE, "_备份", "定级探需-恢复定级核对前_%s.html.bak" % ts)
    shutil.copy2(PAGE, bak)
    print("备份", os.path.basename(bak))

    io.open(PAGE, "w", encoding="utf-8", newline="\n").write(p)
    print("字节 %d → %d" % (before, len(p)))

    # 体检
    bad = []
    for t in ("div", "article", "section", "p", "figure", "aside", "span", "b", "i", "em"):
        o = len(re.findall(r'<%s\b' % t, p))
        c = len(re.findall(r'</%s>' % t, p))
        if o != c:
            bad.append((t, o, c))
    print("标签配对", "OK" if not bad else bad)
    print("gradezone 栈深", section_depth(p, p.index(B)))
    print("md5", hashlib.md5(p.encode("utf-8")).hexdigest())

    rec_p = os.path.join(HERE, "_状态", "写入记录.json")
    rec = json.load(io.open(rec_p, encoding="utf-8")) if os.path.exists(rec_p) else {}
    rec[os.path.basename(PAGE)] = hashlib.md5(p.encode("utf-8")).hexdigest()
    io.open(rec_p, "w", encoding="utf-8", newline="\n").write(
        json.dumps(rec, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
