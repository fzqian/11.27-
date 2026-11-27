# -*- coding: utf-8 -*-
"""02 组（166938 · 彭自扬 × 慢慢）「做对的样子」要点版只有 2 条老师消息，没有客户回应。
按完整版原文（曾先生 763 条 m[1]→m[7]）把来回补齐：

    s  看您之前有个初步了解嘞，现在最想具体了解的是哪一块呀…咱们从课程设置开始咋样？   (m[1])
    c  好的                                                                    (m[2])
    s  那我就先从我们3个月的线下课程体系开始给你讲…                              (m[3])  ← 原有
    s  咱们课程是独创的 3+9+两年复训 模式…                                        (m[5])  ← 原有
    c  好的                                                                    (m[6])
    s  这就是我们的课程体系了，兄弟，你可以先看一下我们的课程体系                    (m[7])

做两件事，其他字节不碰：
  1. 配置_正反对照.json：02 组 good.msgs 换成上面 6 条（源头，以后 rebuild 不会回退）
  2. 主页 02 卡的 good 栏 .xr-ms 重渲染 + 「要点版 N 条」计数同步

幂等：每次都从配置重新渲染这一段，跑几次结果一样。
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
NO = "02"

# 按完整版原文顺序排；t 留空（要点版右栏本来就不显示时间）
NEW = [
    {"who": "s", "t": "",
     "x": "看您之前有个初步了解嘞，现在最想具体了解的是哪一块呀，我详细给你解答下[得意][得意]咱们从课程设置开始咋样？",
     "good": True},
    {"who": "c", "t": "", "x": "好的"},
    {"who": "s", "t": "",
     "x": "那我就先从我们3个月的线下课程体系开始给你讲，然后我给你讲完之后，"
          "你看自己比较关心的哪一个点，你跟我说，我给你细化的讲",
     "good": True},
    {"who": "s", "t": "",
     "x": "咱们课程是独创的 3+9+两年复训 模式。 \n"
          "✅3：3 个月线下全日制集中学习，半天理论、半天实操，分四个阶段循序渐进上课，"
          "周一到周五上课，每天七节课。周末可以休息，也可以自主加练； \n"
          "✅9：毕业赠送 9 个月线上配套视频，结业之后也可以持续线上巩固进阶学习； \n"
          "✅两年复训：如果 3 个月学完，觉得身材、专业知识掌握没有达到预期，"
          "入学两年之内，可以免费回来复训 1次，薄弱的板块针对性补学，不用完整重读三个月。",
     "good": True},
    {"who": "c", "t": "", "x": "好的"},
    {"who": "s", "t": "", "x": "这就是我们的课程体系了，兄弟，你可以先看一下我们的课程体系",
     "good": True},
]


def patch_cfg():
    raw = CFG.read_text(encoding="utf-8")
    cfg = json.loads(raw)
    c = next(x for x in cfg["cases"] if x.get("no") == NO)
    c["good"]["msgs"] = NEW
    CFG.write_text(json.dumps(cfg, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
    return cfg, c


def patch_page(cfg, c):
    page = PAGE.read_text(encoding="utf-8")
    a = page.find('<article class="xr" data-xno="%s">' % NO)
    assert a > 0, "主页找不到 02 卡"
    b = page.find("</article>", a)
    blk = page[a:b]

    # good 栏：<div class="xr-col good"> 之后的第一段 .xr-ms，到紧跟的 note 之前
    gi = blk.find('<div class="xr-col good">')
    assert gi > 0, "02 卡找不到 good 栏"
    si = blk.find('<div class="xr-ms">', gi)
    assert si > 0, "good 栏找不到要点版消息块"
    ei = blk.find('<p class="xr-note"><b>好在', si)
    assert ei > si, "good 栏找不到 note 边界"

    new_ms = xref.msgs_html(c["good"]["msgs"], "good")
    blk2 = blk[:si] + new_ms + "\n" + blk[ei:]

    slim = len(c["bad"]["msgs"]) + len(c["good"]["msgs"])
    blk2, n = re.subn(r'(<button type="button" class="xrmode on" data-xmode="slim">要点版<b>)\d+(</b>条)',
                      r"\g<1>%d\g<2>" % slim, blk2, count=1)
    assert n == 1, "要点版计数没替换上"

    page = page[:a] + blk2 + page[b:]
    PAGE.write_text(page, encoding="utf-8", newline="\n")
    return len(page.encode()), slim


if __name__ == "__main__":
    cfg, c = patch_cfg()
    size, slim = patch_page(cfg, c)
    print("配置已更新：02 组 good.msgs %d 条" % len(c["good"]["msgs"]))
    print("主页已更新：%d 字节，要点版计 %d 条" % (size, slim))
