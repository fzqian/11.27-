# -*- coding: utf-8 -*-
"""把对照卡新增的两组样式补进主页的 CSS 块（不重建整个对照块，不碰用户手改的 HTML）。

补的是：
  A. 要点条 .xr-band / 圈号 .xr-chips .xr-chip / 竖色条 .xr-bar（要点版用）
  B. 完整版彩标 .xf-tgbar / .xf-chips / .xf-tags（从 XF_CSS 原样搬）
幂等：页面 CSS 块里已有 .xr-band 就跳过 A，已有 .xf-tgbar 就跳过 B。
"""
import importlib.util
import io
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, os.path.join(str(HERE), "工具"))
spec = importlib.util.spec_from_file_location("xref", str(HERE / "注入对照块.py"))
xref = importlib.util.module_from_spec(spec)
spec.loader.exec_module(xref)

PAGE = HERE / "价值传递(可用于案例分享).html"
CSS_B, CSS_E = "/*XREF-CSS-BEGIN*/", "/*XREF-CSS-END*/"

A = """/* ---------- 要点条：照《接通建联》页 ①说明＋圈号＋竖色条 ---------- */
.xr-band{border-left:3px solid var(--line);border-radius:3px 6px 6px 3px;
  padding:5px 10px 6px;font-size:12.5px;line-height:1.62;font-weight:600;margin:2px 0 0}
.xr-band b{font-weight:800;margin-right:5px}
.xr-chips{display:flex;gap:3px;margin:0 4px 3px}
.xr-row.s .xr-chips{justify-content:flex-end}
.xr-row.c .xr-chips{justify-content:flex-start}
.xr-chip{color:#fff;font-size:10px;line-height:1.35;padding:1px 4px 2px;border-radius:3px;
  font-weight:700;letter-spacing:.02em}
.xr-row .xr-bub{position:relative}
.xr-bar{position:absolute;top:6px;bottom:6px;left:0;width:3px;border-radius:2px}
.xr-row.s .xr-bar{left:auto;right:0}
.xr-row.c .xr-bub.tg{padding-left:17px}
.xr-row.s .xr-bub.tg{padding-right:17px}
"""


def grab_xf_tags():
    """从 XF_CSS 里原样搬「要点彩标」那一段。"""
    css = xref.XF_CSS
    i = css.find("/* ---------- 要点彩标")
    if i < 0:
        return ""
    j = css.find(".xf-tags i{", i)
    if j < 0:
        return ""
    k = css.find("}", j) + 1
    return css[i:k].strip() + "\n"


def main():
    page = io.open(PAGE, encoding="utf-8").read()
    i, j = page.find(CSS_B), page.find(CSS_E)
    assert i > 0 and j > i, "找不到 CSS 标记"
    blk = page[i:j]

    add = []
    if ".xr-band{" not in blk:
        add.append(A)
    if ".xf-tgbar{" not in blk:
        add.append(grab_xf_tags())
    if not add:
        print("样式已齐，无需改动")
        return
    page = page[:j] + "\n" + "".join(add) + page[j:]
    io.open(PAGE, "w", encoding="utf-8", newline="\n").write(page)
    print("已补 %d 段样式，页面 %d 字节" % (len(add), len(page.encode())))


if __name__ == "__main__":
    main()
