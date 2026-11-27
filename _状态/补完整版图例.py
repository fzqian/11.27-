# -*- coding: utf-8 -*-
"""给主页 02 卡「完整版」右栏头补要点图例（①先问再讲 ②一次讲全 ③讲完就停）。

为什么单独做：图例在 full_html 里，重渲染整卡会动到用户可能手改过的文案，
所以只往 good 栏的 .xfchd 后面插一段 .xf-tags，别的一律不碰。
幂等：已有同内容就跳过；内容变了就整段替换。
"""
import importlib.util
import io
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, os.path.join(str(HERE), "工具"))

spec = importlib.util.spec_from_file_location("xref", str(HERE / "注入对照块.py"))
xref = importlib.util.module_from_spec(spec)
spec.loader.exec_module(xref)

PAGE = HERE / "价值传递(可用于案例分享).html"
CFG = HERE / "配置与数据" / "配置_正反对照.json"


def main():
    cfg = json.loads(CFG.read_text(encoding="utf-8"))
    c = next(x for x in cfg["cases"] if str(x["id"]) == "166938")
    legend = xref.tags_legend(c).strip()
    assert legend, "配置里没有 notes，图例生成不出来"

    page = io.open(PAGE, encoding="utf-8").read()
    a = page.find('<article class="xr" data-xno="02">')
    b = page.find("</article>", a)
    blk = page[a:b]
    gi = blk.find('<div class="xfcol good">')
    assert gi > 0
    hd = blk.find('<div class="xfchd">', gi)
    hd_end = blk.find("</div>", hd) + len("</div>")

    # 紧跟栏头的那段图例，有就整段替换
    rest = blk[hd_end:]
    m_end = 0
    if rest.lstrip().startswith('<div class="xf-tags">'):
        pad = len(rest) - len(rest.lstrip())
        seg_end = rest.find("</div>", rest.find('<div class="xf-tags">')) + len("</div>")
        m_end = pad + seg_end
        old = rest[:m_end].strip()
        if old == legend:
            print("图例已是最新，跳过")
            return
        blk = blk[:hd_end] + "\n" + legend + rest[m_end:]
    else:
        blk = blk[:hd_end] + "\n" + legend + rest

    page = page[:a] + blk + page[b:]
    io.open(PAGE, "w", encoding="utf-8", newline="\n").write(page)
    print("图例已写入，页面 %d 字节" % len(page.encode()))


if __name__ == "__main__":
    main()
