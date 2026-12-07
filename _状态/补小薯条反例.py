# -*- coding: utf-8 -*-
"""给「①4 问」组 13（正例：小薯条）配一条反例：同样是健身房里的女生，时间没问就报价。

线索 163727（鲁班 · 陈永林1 · B 级 · 未成交 · 未问清学习动机／未问清顾虑或门槛）：
客户 10-26 08:02 进来，08:05 就把底交了——「要考那个新国职」「做教练」「想问一下课程安排」；
08:07 说「纯小白」；08:10 说「我在健身房上班」。老师接着问的是「淡旺季这个咱知道不」，
没问岗位、没问能不能走开三个月；08:12 与 08:17 先后报 19300 / 20600，08:18 发「入学必看」，
09:09 最后一句才问「时间上好安排啵」，客户没再回。整段 46 句。

要点版取哪几句写死在这里（下标对 46 条原文），文字一律从库里取，不手抄。
写完跑 `_状态/准备定级探需完整记录.py` 出完整版数据。

用法：python _状态/补小薯条反例.py [--dry]
"""
import argparse
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "工具"))
sys.stdout.reconfigure(encoding="utf-8")

import 鲁班取数 as LB  # noqa: E402

CFG = os.path.join(HERE, "配置与数据", "配置_定级探需对照.json")
KEY = "48e16376edbbd0849d2944dda1318ae9"

# 组 13 的要点版（左：当时这么说）——(原文下标, 是否标红)
PICK = [(3, False), (5, False),          # 请问咱是单纯自我提升 / 还是有打算做教练呀
        (6, False), (7, False), (8, False),   # 要考新国职 / 做教练 / 想问课程安排
        (10, False),                      # 咱们系统学习要三个月哦
        (11, False), (12, False),          # 之前练了多久 / 纯小白
        (13, False), (14, True),           # 刚毕业还是上学 / 我在健身房上班 ← 身份没接
        (15, True), (16, True),            # 强度还是在的 / 淡旺季 ← 问的是行业，不是她
        (18, False), (20, False),          # 三个月多少钱 / 价格跟证书挂钩
        (38, True),                       # 20600 ← 先报价
        (45, True)]                       # 时间上好安排啵 ← 最后一句才问

NOTE = ("客户四句话把底交了：「要考那个新国职」「做教练」「想问一下课程安排」「纯小白」。"
        "老师说「咱们系统学习要三个月哦」，紧接着问的是「妹妹是刚毕业噻还是还在上学哇」，"
        "客户答「我在健身房上班」——老师回的是「咱整体下来强度还是在的哦」，接着问「淡旺季这个咱知道不」，"
        "既没问她做什么岗位，也没问她能不能走开三个月。价格先报了（20600），"
        "整段 46 句，直到最后一句才问「时间上好安排啵」，客户没再回。")

SCENE = ("客户开口就把目的、基础、身份都交了：「要考那个新国职」「做教练」「纯小白」「我在健身房上班」。"
         "老师讲了三个月、讲了证书、报了两个价，唯独没问她现在做什么岗、"
         "能不能脱产三个月。时间这一问留在最后一句，客户没再回。")

JUDGE = "「三个月全日制」和「你什么时候能来」要一起说。价格报在前面，时间就只能追在后面。"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()

    rows = LB.q("tide_message_detail", {"conversation_key": "eq." + KEY,
                                        "select": "sender_role,message_at,message_text",
                                        "order": "message_at.asc"})
    if len(rows) < max(i for i, _ in PICK) + 1:
        raise SystemExit("会话只有 %d 条，下标越界" % len(rows))

    msgs = []
    for i, bad in PICK:
        m = rows[i]
        item = {"who": "c" if m.get("sender_role") != "员工" else "s", "t": "",
                "x": (m.get("message_text") or "").strip()}
        if bad:
            item["bad"] = True
        msgs.append(item)
        print("  %2d %s %s" % (i, "师" if item["who"] == "s" else "客", item["x"][:56]))

    cfg = json.load(io.open(CFG, encoding="utf-8"))
    c = next(x for x in cfg["cases"] if x.get("no") == "13")
    c.pop("only_good", None)
    c.update({"id": "163727", "teacher": "陈永林", "customer": "小宁·宁波",
              "stage": 1, "type": "4 问", "level": "B", "scene": SCENE,
              "bad": {"msgs": msgs, "point": NOTE,
                      "verdict": "系统判定：未问清学习动机 · 未问清顾虑或门槛"},
              "judge": JUDGE})

    if a.dry:
        print("dry：不写文件")
        return
    io.open(CFG, "w", encoding="utf-8", newline="\n").write(
        json.dumps(cfg, ensure_ascii=False, indent=2) + "\n")
    print("写入 配置_定级探需对照.json（组 13 已配反例，%d 句）" % len(msgs))


if __name__ == "__main__":
    main()
