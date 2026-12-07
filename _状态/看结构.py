# -*- coding: utf-8 -*-
"""只读分析：把页面指定行区间的标签树打出来，用于定位删除边界。
不修改任何文件。用法：python _状态/看结构.py 280 830
"""
import io, re, sys, os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(HERE, "定级探需(可用于案例分享).html")

VOID = {"area","base","br","col","embed","hr","img","input","link","meta",
        "param","source","track","wbr"}

raw = io.open(PAGE, encoding="utf-8").read()
lo = int(sys.argv[1]) if len(sys.argv) > 1 else 1
hi = int(sys.argv[2]) if len(sys.argv) > 2 else 10**9

# 找每个字符的偏移 -> 行号
line_of = [0] * (len(raw) + 1)
ln = 1
for i, ch in enumerate(raw):
    line_of[i] = ln
    if ch == "\n":
        ln += 1
line_of[len(raw)] = ln

tag_re = re.compile(r"<(/?)([a-zA-Z][\w:-]*)((?:[^>\"']|\"[^\"]*\"|'[^']*')*)>")
# 跳过 script/style 内部
skip_re = re.compile(r"<(script|style)\b[^>]*>.*?</\1>", re.S | re.I)

stack = []   # (tag, line, ident)
out = []

pos = 0
while True:
    m = tag_re.search(raw, pos)
    if not m:
        break
    # 若落在 raw 内容区，跳到其末尾
    sk = skip_re.match(raw, m.start())
    if sk:
        tag = sk.group(1).lower()
        line = line_of[m.start()]
        if lo <= line <= hi:
            out.append((len(stack), "RAW", line, "<%s> (内容 %d 字)" % (tag, sk.end() - sk.start())))
        pos = sk.end()
        continue
    closing, tag, attrs = m.group(1), m.group(2).lower(), m.group(3)
    line = line_of[m.start()]
    if closing:
        if stack and stack[-1][0] == tag:
            stack.pop()
        else:
            if lo <= line <= hi:
                out.append((len(stack), "!!", line, "孤立 </%s> 栈顶=%s" % (tag, stack[-1][0] if stack else "-")))
        pos = m.end()
        continue
    # ident
    ident = ""
    for key in ("id", "class", "data-xno", "data-ptag", "data-gradezone", "data-for"):
        mm = re.search(r'\b%s="([^"]*)"' % key, attrs)
        if mm:
            v = mm.group(1)
            if key == "class":
                v = " ".join(v.split()[:3])
            ident += " %s=%s" % (key.replace("data-", ""), v)
    if lo <= line <= hi:
        out.append((len(stack), "  ", line, "<%s>%s" % (tag, ident)))
    if tag in VOID or attrs.rstrip().endswith("/"):
        pos = m.end()
        continue
    stack.append((tag, line, ident))
    pos = m.end()

for depth, kind, line, text in out:
    print("%5d %s%s" % (line, "  " * depth, text))
