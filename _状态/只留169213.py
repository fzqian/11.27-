# -*- coding: utf-8 -*-
"""接通建联对照：只留线索 169213（02 组），反面不动、正面补成整段对话（含客户回复）。
配置与完整记录两边一起裁，避免重建时复活其它 10 组。
"""
import json
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
XCFG = os.path.join(HERE, "配置与数据", "配置_接通建联对照.json")
DATA = os.path.join(HERE, "配置与数据", "数据_接通记录.json")


def J(p):
    return json.load(io.open(p, encoding="utf-8"))


def W(p, o):
    io.open(p, "w", encoding="utf-8", newline="\n").write(
        json.dumps(o, ensure_ascii=False, indent=1))


cfg = J(XCFG)
case = [c for c in cfg["cases"] if c["id"] == "169213"][0]
case["no"] = "01"

# 正面：杜先生整段 17 条，客户的话全留
S, C = "s", "c"
msgs = [
    (S, "哈喽呀兄弟很高兴认识你，我是体德智训负责课程介绍的子渝老师，你想先从课程开始了解，还是证书开始了解呢", True),
    (S, "你也可以把自己的需求跟想法告诉我，我给你解答", False),
    (C, "可以等晚点吗？8点多这样子", False),
    (S, "可以的，兄弟，你到时候联系我", True),
    (C, "我现在还在在健身房[捂脸]", False),
    (C, "OK", False),
    (S, "👌", False),
    (C, "现在可以了", False),
    (C, "先了解证书吧", False),
    (C, "想到时候去考个健身房教练证这种", False),
    (C, "然后另外的话，想去提升个人能力", False),
    (S, "（引“先了解证书吧”）好的兄弟", True),
    (S, "那兄弟，我先了解一下你的基本情况啵", True),
    (C, "可以的", False),
    (C, "大概是包括什么的？", False),
    (S, "兄弟，我刚刚看你跟我说你自己有健身，那你现在这个体型的话，应该练得不错吧", False),
    (S, "（引“大概是包括什么的？”）兄弟，结合你刚刚说的这两点：\n第一点是想提升自己健身水平。\n第2点是想要考这个认证，这两点在我们校区的课程内都是包含的。我们的优势就是这两点", True),
]
case["good"]["msgs"] = [
    dict({"who": w, "t": "", "x": x}, **({"good": True} if g else {})) for w, x, g in msgs
]
case["good"]["by"] = "① 第 1 句　④ 第 3–5 句"
case["good"]["point"] = (
    "第一句四件事一起给：我是谁（子渝老师）、管什么（课程介绍）、怎么叫你（兄弟）、从哪开始（课程还是证书）。"
    "客户人在健身房，只回一句「可以等晚点吗？8点多」——老师没有追一句「那您几点方便」，也没有甩资料，"
    "只回「可以的，兄弟，你到时候联系我」。两个小时后客户自己回来：「现在可以了」「先了解证书吧」「想去提升个人能力」，"
    "需求、方向一次给全。接着老师不倒产品，先问基本情况，再引着客户那句「大概是包括什么的？」回："
    "「这两点在我们校区的课程内都是包含的」。"
)
case["judge"] = (
    "接通的标志不是把人留住，是客户想回来的时候知道找谁。第一句把「我是谁 + 怎么叫你 + 从哪开始」给全，"
    "后面他忙就让他忙，别追问、别轰炸。"
)

cfg["cases"] = [case]
cfg["head_title"] = "这一条没接通：三句话里，没有一句说清自己是谁"
cfg["head_note"] = (
    "线索 169213 · 彭自扬 × 哈斯铁尔<br>"
    "左栏是原文；右栏是同一天另一位老师接同类线索的做法，客户的话都在 · 可切「完整版」看两边整段对话"
)
W(XCFG, cfg)

# 完整记录：bad 只留 169213，good 只留杜先生，marks 组号跟着改 02 → 01
data = J(DATA)
data["bad"] = {"169213": data["bad"]["169213"]}
g = data["good"]["杜先生"]
g["marks"] = {"01": g["marks"]["02"]}
data["good"] = {"杜先生": g}
W(DATA, data)

print("配置：%d 组，正面 %d 条（含客户 %d 条）"
      % (len(cfg["cases"]), len(case["good"]["msgs"]),
         sum(1 for m in case["good"]["msgs"] if m["who"] == "c")))
print("数据：bad %d 组 / good %d 例，xfData 体积待重算"
      % (len(data["bad"]), len(data["good"])))
