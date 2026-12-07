# -*- coding: utf-8 -*-
"""把《价值传递》页底部两组未成交案例（客户A / 客户B）折成一条，默认收起。

为什么单独做一个脚本，而不是直接改页面：
  页面每次重跑 案例页生成器.py build 都会重写正文，手改会被冲掉；
  这个脚本幂等——重复运行先删旧块再插，rebuild 之后重跑一次即可。

为什么用 checkbox + label，不写 JS：
  和页面里已有的「展开全部」是同一套做法（.swchk + label），不引脚本、
  不依赖事件绑定，打印和 file:// 打开都正常。

标记：
  <!--NCFOLD-S--> … <!--NCFOLD-E-->   折叠条本体（input + label）
  /*NCFOLD-CSS-B*/ … /*NCFOLD-CSS-E*/ 样式

用法：
    python 折叠未成交.py            # 默认页
    python 折叠未成交.py --page x.html
    python 折叠未成交.py --open     # 反过来：默认展开（折叠条仍在，可收起）
"""

CSS_B = "/*NCFOLD-CSS-B*/"
CSS_E = "/*NCFOLD-CSS-E*/"
BLK_B = "<!--NCFOLD-S-->"
BLK_E = "<!--NCFOLD-E-->"

CSS = """
/* ---------- 未成交两组：折叠条 ----------
   页面底部这两组是反例，默认收起；要对照时点开。
   用 checkbox + label，和页面里已有的「展开全部」同一套机制，不额外引脚本。 */
.ncfchk{position:absolute;width:1px;height:1px;opacity:0;pointer-events:none}
.ncfsum{display:grid;grid-template-columns:auto minmax(0,1fr) auto;align-items:center;
  gap:6px 13px;cursor:pointer;
  background:var(--paper);border:1px solid var(--line);border-radius:14px;
  padding:16px 20px 17px;margin:0 0 20px;box-shadow:var(--shadow);
  transition:border-color .15s,background .15s}
.ncfsum:hover{border-color:#CFC8B8;background:#FDFCF8}
.ncfchk:focus-visible ~ .ncfsum{outline:2px solid #2563EB;outline-offset:2px}
.ncfsum .ncf-tag{flex:none;font-size:11.5px;font-weight:700;letter-spacing:.06em;
  color:#8A6A1F;background:#FAF3E2;border:1px solid #EBDCBB;border-radius:999px;
  padding:3px 10px 4px;line-height:1.35}
.ncfsum .ncf-t{font-size:15px;line-height:1.6;color:#2B3A4A;min-width:0}
.ncfsum .ncf-t b{font-weight:700;color:var(--ink)}
.ncfsum .ncf-t em{font-style:normal;color:var(--ink2);font-size:13.5px}
.ncfsum .ncf-x{justify-self:end;font-size:13px;color:var(--ink2);white-space:nowrap;
  border-bottom:1px dashed #C9C2B2;padding-bottom:1px}
.ncfsum .ncf-x i{font-style:normal}
.ncfsum .ncf-x .c{display:none}
.ncfchk:checked ~ .ncfsum .ncf-x .o{display:none}
.ncfchk:checked ~ .ncfsum .ncf-x .c{display:inline}
.ncfchk:not(:checked) ~ article#m6,
.ncfchk:not(:checked) ~ article#m7{display:none}

@media (max-width:880px){
  .ncfsum{grid-template-columns:auto minmax(0,1fr);padding:14px 15px 15px;gap:6px 9px}
  .ncfsum .ncf-t{font-size:14px}
  .ncfsum .ncf-x{grid-column:1/-1;justify-self:start;margin-top:2px}
}
@media print{
  .ncfsum{display:none}
  .ncfchk:not(:checked) ~ article#m6,
  .ncfchk:not(:checked) ~ article#m7{display:block}
}
"""

BLOCK = """<input type="checkbox" id="foldnc" class="ncfchk"%s>
<label class="ncfsum" for="foldnc">
<span class="ncf-tag">未成交</span>
<span class="ncf-t"><b>两组没成的：客户A、客户B</b>　<em>客户A 问「三个月多少钱」、报价后没交定金；客户B 问「几号上课」后断联 —— 看的是哪一步断的</em></span>
<span class="ncf-x"><i class="o">展开看原话 ↓</i><i class="c">收起 ↑</i></span>
</label>"""

import argparse
import io
import os
import re
import shutil
import time

import 写入守护 as guard

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(HERE, "价值传递(可用于案例分享).html")


def strip_old(page):
    while True:
        i = page.find(BLK_B)
        if i < 0:
            break
        j = page.find(BLK_E, i)
        if j < 0:
            break
        page = page[:i] + page[j + len(BLK_E):]
    while True:
        i = page.find(CSS_B)
        if i < 0:
            break
        j = page.find(CSS_E, i)
        if j < 0:
            break
        page = page[:i] + page[j + len(CSS_E):]
    return page


def backup(path):
    d = os.path.join(os.path.dirname(path), "_备份")
    os.makedirs(d, exist_ok=True)
    base, ext = os.path.splitext(os.path.basename(path))
    dst = os.path.join(d, "%s-折叠前-%s%s" % (base, time.strftime("%m%d-%H%M"), ext))
    if os.path.exists(path):
        shutil.copy2(path, dst)
        return dst
    return ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--page", default=PAGE)
    ap.add_argument("--open", action="store_true", help="默认展开（折叠条仍在，可收起）")
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()

    if not a.dry and not guard.guard(a.page, force=a.force, note="折叠未成交"):
        return 2

    page = io.open(a.page, encoding="utf-8").read()
    page = strip_old(page)

    for aid in ("m6", "m7"):
        assert '<article id="%s"' % aid in page, "页面里找不到 %s" % aid

    k = page.rfind("</style>")
    assert k > 0, "页面里找不到 </style>"
    page = page[:k] + CSS_B + CSS + CSS_E + page[k:]

    i = page.find('<article id="m6"')
    page = page[:i] + BLK_B + (BLOCK % (" checked" if a.open else "")) + BLK_E + page[i:]

    if a.dry:
        print("dry run：折叠条 + CSS 已生成，未写文件")
        return
    b = backup(a.page)
    io.open(a.page, "w", encoding="utf-8", newline="\n").write(page)
    guard.record(a.page, note="折叠未成交")
    print("已写入", os.path.basename(a.page), len(page.encode("utf-8")), "字节")
    if b:
        print("备份", b)


if __name__ == "__main__":
    import sys
    sys.exit(main() or 0)
