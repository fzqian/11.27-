# -*- coding: utf-8 -*-
"""按「线索号」而不是「组号」改主页卡。

教训：主页（16 组时代生成）和对照页（20 组）编号是两套，同一个线索号在两页编号不同：
    线索 167830 → 主页 10 号 / 配置 14 号
    线索 166691 → 主页 16 号 / 配置 20 号
    线索 168610 → 主页 14 号 / 配置 18 号
按 data-xno 找卡会改错人。这里改成解析卡头「线索 NNNNNN」来定位。

本轮：
  - 167830（主页 10）补到 5 条
  - 166691（主页 16）补到 12 条
  - 168610（主页 14）上一轮被误写，按配置 18 重渲染恢复原状
幂等：每次都从配置重新渲染，跑几次结果一样。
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

CFG = HERE / "配置与数据" / "配置_正反对照.json"
PAGE = HERE / "价值传递(可用于案例分享).html"

# 目标线索 → 修复类型。补过的写 patch（内容已在配置里），被误改的写 restore。
PATCH = ["166938", "167830", "166691"]
RESTORE = ["168610"]


def patch_card(page, art_start, art_end, c):
    blk = page[art_start:art_end]
    gi = blk.find('<div class="xr-col good">')
    assert gi > 0, "线索 %s 卡找不到 good 栏" % c["id"]
    si = blk.find('<div class="xr-ms">', gi)
    ei = blk.find('<p class="xr-note"><b>好在', si)
    assert si > 0 and ei > si, "线索 %s 卡 msgs 边界不对" % c["id"]

    blk2 = blk[:si] + xref.msgs_html(c["good"]["msgs"], "good", c["good"].get("notes")) + "\n" + blk[ei:]
    slim = len(c["bad"]["msgs"]) + len(c["good"]["msgs"])
    blk2, n = re.subn(r'(class="xrmode on" data-xmode="slim">要点版<b>)\d+(</b>条)',
                      r"\g<1>%d\g<2>" % slim, blk2, count=1)
    assert n == 1, "线索 %s 卡计数没替换上" % c["id"]
    return page[:art_start] + blk2 + page[art_end:]


def main():
    cfg = json.loads(CFG.read_text(encoding="utf-8"))
    by_id = {str(c["id"]): c for c in cfg["cases"]}
    page = PAGE.read_text(encoding="utf-8")

    # 先收集位置（从后往前改，避免位移）
    targets = []
    for m in re.finditer(r'<article class="xr" data-xno="\d+">', page):
        e = page.find("</article>", m.start())
        idm = re.search(r'xr-id">线索\s*(\d+)', page[m.start():e])
        if not idm:
            continue
        cid = idm.group(1)
        if cid in PATCH or cid in RESTORE:
            targets.append((m.start(), e + len("</article>"), cid))

    done = []
    for a, b, cid in sorted(targets, reverse=True):
        c = by_id.get(cid)
        assert c, "配置里没有线索 %s" % cid
        page = patch_card(page, a, b, c)
        done.append((cid, len(c["good"]["msgs"]), "恢复" if cid in RESTORE else "补"))

    PAGE.write_text(page, encoding="utf-8", newline="\n")
    for cid, n, act in reversed(done):
        print("线索 %s：%s为 %d 条" % (cid, act, n))
    print("主页 %d 字节" % len(page.encode()))


if __name__ == "__main__":
    main()
