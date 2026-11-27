# -*- coding: utf-8 -*-
"""接通建联：聊天记录里的要点圈号（①…④）后面补上名称，
滚到哪一句都能直接看到这句在完成哪一项，不用回头找顶部图例。

只改第 2 块「参考话术」里 #chat1 / #chat2 的 .cl-chip，不碰对比卡（.xr-chip / .xf-chip），
不碰公共 livechat.css（价值传递页也引它）。
"""
import io
import os
import re

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(HERE, "接通建联(可用于案例分享).html")

NAME = {
    "#2563EB": "自我介绍",
    "#0E9F6E": "称呼客户",
    "#D97706": "说明来意",
    "#7C3AED": "客户回应",
}

CHIP = re.compile(r'<span class="cl-chip" style="background:(#[0-9A-Fa-f]{6})">([①②③④])</span>')

CSS = """<style>
/* 接通建联：要点圈号后面带上名称（只作用于本页两条聊天记录，价值传递页不受影响）。
   滚到哪一句都能直接看到这句在完成哪一项，不用回头找顶部图例。 */
#chat1 .cl-chip,#chat2 .cl-chip{font-size:11px;font-weight:600;letter-spacing:.01em;padding:2px 6px 3px}
</style>
"""


def main():
    page = io.open(PAGE, encoding="utf-8").read()
    head_end = page.index("</head>")

    # 只处理 <head> 之后的两段聊天，且限定在 chat1 / chat2 容器内
    n = 0
    unknown = []

    def fix(m):
        nonlocal n
        color, no = m.group(1).upper(), m.group(2)
        nm = NAME.get(color)
        if not nm:
            unknown.append(m.group(0))
            return m.group(0)
        n += 1
        return '<span class="cl-chip" style="background:%s">%s %s</span>' % (m.group(1), no, nm)

    # 分段：从 id="chat1" 到 </div></div></div></figure> 不好切，直接对两段区间做
    spans = []
    for cid in ("chat1", "chat2"):
        a = page.index('id="%s"' % cid)
        b = page.index('<div class="cl-note"', a)
        spans.append((a, b))

    out = []
    last = 0
    for a, b in spans:
        out.append(page[last:a])
        seg = CHIP.sub(fix, page[a:b])
        out.append(seg)
        last = b
    out.append(page[last:])
    page = "".join(out)

    # 插入样式（XREF 块之外，注入脚本重写时不会覆盖）
    if "#chat1 .cl-chip" not in page:
        page = page[:head_end] + CSS + page[head_end:]

    io.open(PAGE, "w", encoding="utf-8", newline="\n").write(page)
    print("圈号加名称：%d 处" % n)
    if unknown:
        print("未匹配到名称的颜色：%r" % unknown)


if __name__ == "__main__":
    main()
