# -*- coding: utf-8 -*-
"""把《配置_正反对照.json》里的 02-05（形态四组）插到主页 01（线索 168584）之后。

为什么不用 build：主页被用户手改过（注释下线 10 组、改文案），rebuild 会把手改冲掉。
这里只做三件事，其他字节一律不碰：
  1. 在 01 的 </article> 后插入 4 张卡（用 注入对照块.py 的 item_html 渲染，样式与全站一致）
  2. XR-DATA 里补这 4 条的 bad 原文 + good 的 marks（键 02-05）
  3. groups 补 02-05 映射
幂等：插入段用 <!--XFORM-S--> / <!--XFORM-E--> 包住，重跑先删再插。
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, os.path.join(str(HERE), "工具"))

import importlib.util

spec = importlib.util.spec_from_file_location("xref", HERE / "注入对照块.py")
xref = importlib.util.module_from_spec(spec)
spec.loader.exec_module(xref)

PAGE = HERE / "价值传递(可用于案例分享).html"
CFG = HERE / "配置与数据" / "配置_正反对照.json"
DATA = HERE / "配置与数据" / "数据_完整记录.json"

NEW_NOS = ["02", "03", "04", "05"]
S_ = "<!--XFORM-S-->"
E_ = "<!--XFORM-E-->"


def load():
    page = PAGE.read_text(encoding="utf-8")
    cfg = json.loads(CFG.read_text(encoding="utf-8"))
    data = json.loads(DATA.read_text(encoding="utf-8"))
    return page, cfg, data


def render_cards(cfg, data):
    nmap = {}
    for c in cfg["cases"]:
        if c["no"] not in NEW_NOS:
            continue
        b = (data.get("bad") or {}).get(c["id"]) or {}
        g = (data.get("good") or {}).get(c["good"]["case"]) or {}
        nmap[c["no"]] = (b.get("n", 0), g.get("n", 0))
    out = []
    for c in cfg["cases"]:
        if c["no"] in NEW_NOS:
            out.append(xref.item_html(c, nmap))
    return "\n".join(out)


def patch_data(page, cfg, data):
    """XR-DATA：补 bad 原文、补/覆盖 good marks 02-05、补 groups。"""
    i = page.find('<script type="application/json" id="xfData">')
    j = page.find("</script>", i)
    head_end = page.find(">", i) + 1
    D = json.loads(page[head_end:j])

    added_bad, added_mark = [], []
    for c in cfg["cases"]:
        if c["no"] not in NEW_NOS:
            continue
        b = (data.get("bad") or {}).get(c["id"])
        if b:
            D["bad"][c["id"]] = {"n": b["n"], "m": b["m"], "marks": b.get("marks", [])}
            added_bad.append(c["id"])
        g = (data.get("good") or {}).get(c["good"]["case"])
        if g:
            mk = (g.get("marks") or {}).get(c["no"])
            if mk:
                D["good"][c["good"]["case"]]["marks"][c["no"]] = mk
                added_mark.append(c["no"])
        D.setdefault("groups", {})[c["no"]] = {
            "bad": c["id"], "good": c["good"]["case"], "type": c.get("type", ""),
            "teacher": c.get("teacher", ""), "customer": c.get("customer", ""),
        }

    js = json.dumps(D, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    assert "-->" not in js
    page = page[:head_end] + js + page[j:]
    return page, added_bad, added_mark


def main():
    page, cfg, data = load()

    # 幂等：先清掉上次插的（连同标记段前后的换行一并吃掉，保证每次结果逐字节相同）
    if S_ in page:
        page, n = re.subn(r"\n?<!--XFORM-S-->\n.*?\n<!--XFORM-E-->", "", page,
                          count=1, flags=re.S)
        assert n == 1, "XFORM 标记清理失败"

    cards = render_cards(cfg, data)

    a = page.find('<article class="xr" data-xno="01">')
    assert a > 0, "找不到 01 组"
    b = page.find("</article>", a) + len("</article>")
    block = "\n%s\n%s\n%s" % (S_, cards, E_)
    page = page[:b] + block + page[b:]

    page, bads, marks = patch_data(page, cfg, data)

    xref.backup(PAGE)
    PAGE.write_text(page, encoding="utf-8")
    print("插了 4 张卡：", NEW_NOS)
    print("补 bad 原文：", bads)
    print("补 marks：", marks)
    print("页面", len(page.encode("utf-8")), "字节")


if __name__ == "__main__":
    main()
