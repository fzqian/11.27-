# -*- coding: utf-8 -*-
"""【已废弃 —— 按组号找卡会改错人，别再用】

主页（16 组时代生成）和对照页（20 组）的编号是两套：
    线索 167830 在主页是 10 号、在配置/对照页是 14 号
    线索 166691 在主页是 16 号、在配置/对照页是 20 号
本脚本按 data-xno 找卡，第一次跑就把主页 14 号（线索 168610）改成了 167830 的内容。
已由 `按线索改卡.py` 修正 —— 那个脚本解析卡头的「线索 NNNNNN」来定位，不会再错。

下面保留原始说明仅作记录。

给要点版右栏补客户回应：老师讲解前要有客户触发，讲完要有客户落点。

本次两组（原文逐字取自 数据_完整记录.json 的「刘先生·南京」160 条）：
  14 组 167830 邓杰均 × B.CYX       m2/m3/m5/m6/m9
  20 组 166691 颜璜瑞 × 未删减       m79-82/m84/m86-92

做两件事，其他字节不碰：
  1. 配置_正反对照.json 对应组 good.msgs 换新（源头，以后 rebuild 不回退）
  2. 主页对应卡 good 栏 .xr-ms 重渲染 + 「要点版 N 条」计数同步
     （14 组在主页已被用户注释下线，照样更新，复活时内容是新的；20 组主页没有，跳过）
独立页由 `python 正反对照生成.py` 重建同步。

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

PATCH = {
    "14": [
        {"who": "c", "t": "", "x": "还要麻烦老师给我讲解一下"},
        {"who": "s", "t": "", "x": "好的，天龙，我把课程费用发给你看看先", "good": True},
        {"who": "s", "t": "",
         "x": "以上价格包含\n➕三个月438节课系统培训\n（超同类学校一百节课左右）\n➕考证报名费\n"
              "➕考证专项培训费\n➕国际认证免费补考\n（体德学生特殊权益）\n➕所有学杂费\n"
              "➕三个月饮食打卡指导\n➕九个月线上课程\n➕保姆式就业推荐\n➕两年内免费复训",
         "good": True},
        {"who": "s", "t": "", "x": "三个月培训➕练体型➕学专业➕考证书➕推荐就业，从入学到上岗，一站式服务",
         "good": True},
        {"who": "c", "t": "",
         "x": "好的老师，我想问一下，我明年年后三月份能报名嘛，我现在还在上班。可以的我一开始就准备第二个"},
    ],
    "20": [
        {"who": "s", "t": "", "x": "就业方面跟你说一下吧，家里肯定是比较关心就业的", "good": True},
        {"who": "c", "t": "", "x": "好的"},
        {"who": "c", "t": "", "x": "您是老师"},
        {"who": "c", "t": "", "x": "您说"},
        {"who": "s", "t": "",
         "x": "就业方面是保姆式就业推荐服务，\n课程的第四阶段，就业老师就会开始收集学员就业意向和需求，"
              "先筛选一遍匹配的单位，\n再让学生从中选择，就业老师帮助约面试，学生就业基本不用自己操心。\n"
              "（学校提供指导修改简历，有专业摄影拍摄照片这些。）",
         "good": True},
        {"who": "s", "t": "",
         "x": "全国有上千家就业合作单位，提前两个星期了解学生的就业意向城市，"
              "在综合从薪资待遇，品牌理念，发展前景，员工福利及职业规划各方面去评估，"
              "挑选出3-5家符合我们要求的就业单位安排给你自己，定时定月回访你的就业情况",
         "good": True},
        {"who": "c", "t": "", "x": "可以的"},
        {"who": "s", "t": "", "x": "这是部分学生的薪资情况", "good": True},
        {"who": "s", "t": "", "x": "（引“您是老师”）哈哈，在你入学之前，还是把所有东西给你讲清楚[呲牙]",
         "good": True},
        {"who": "c", "t": "", "x": "可以的老师"},
        {"who": "s", "t": "", "x": "如果你想在南京工作的话，可以了解一下和体德同一集团的健萌[呲牙]",
         "good": True},
        {"who": "c", "t": "", "x": "老师我问一下11月25号，三个月是怎么上的，上到过年还是"},
    ],
}


def patch_cfg():
    cfg = json.loads(CFG.read_text(encoding="utf-8"))
    out = []
    for c in cfg["cases"]:
        no = c.get("no")
        if no in PATCH:
            c["good"]["msgs"] = PATCH[no]
            out.append(c)
    CFG.write_text(json.dumps(cfg, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
    return cfg, out


def patch_card(page, c):
    no = c["no"]
    a = page.find('<article class="xr" data-xno="%s">' % no)
    if a < 0:
        return page, "主页无此卡，跳过"
    b = page.find("</article>", a)
    blk = page[a:b]
    gi = blk.find('<div class="xr-col good">')
    assert gi > 0, "%s 卡找不到 good 栏" % no
    si = blk.find('<div class="xr-ms">', gi)
    ei = blk.find('<p class="xr-note"><b>好在', si)
    assert si > 0 and ei > si, "%s 卡 msgs 边界不对" % no

    blk2 = blk[:si] + xref.msgs_html(c["good"]["msgs"], "good") + "\n" + blk[ei:]
    slim = len(c["bad"]["msgs"]) + len(c["good"]["msgs"])
    blk2, n = re.subn(r'(class="xrmode on" data-xmode="slim">要点版<b>)\d+(</b>条)',
                      r"\g<1>%d\g<2>" % slim, blk2, count=1)
    assert n == 1, "%s 卡要点版计数没替换上" % no
    return page[:a] + blk2 + page[b:], "已更新（%d 条）" % slim


if __name__ == "__main__":
    cfg, touched = patch_cfg()
    page = PAGE.read_text(encoding="utf-8")
    for c in touched:
        page, msg = patch_card(page, c)
        print("%s 组 %s：配置 %d 条 | %s" % (c["no"], c["id"], len(c["good"]["msgs"]), msg))
    PAGE.write_text(page, encoding="utf-8", newline="\n")
    print("主页 %d 字节" % len(page.encode()))
