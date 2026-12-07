# -*- coding: utf-8 -*-
"""给定级探需 ①4问 再加五组成交正例（组号 10–14）。

上一轮 04/05 用的是成交 xlsx 里两个很短的会话（32 / 30 条），看得不过瘾。
这批统一从鲁班库取，条件是「老师发过入学后才发的东西」（入学必看 / 班级群 /
人脸识别 / 提前到校 / 分宿舍）——只有「宿舍介绍」的不算，咨询阶段就会发。

五组（都从客户原话取证，批注只写气泡里能指着的句子）：
  10 赵先生·郑州   健身房从业转正，11-16 当天成单
  11 于先生·江门   货车司机，11-06 入学必看
  12 昱先生·浏阳   老教练回炉，11-18 到校
  13 小薯条        女生·健身房前台兼会籍
  14 体育生        家里开健身房，韧带断后转考教练证

用法：python _状态/补四问五组.py [--dry]
"""
import argparse
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "_状态"))
sys.path.insert(0, os.path.join(HERE, "工具"))
sys.stdout.reconfigure(encoding="utf-8")

import 姓名脱敏_完整版 as MASK  # noqa: E402
import 鲁班取数 as LB          # noqa: E402

CFG = os.path.join(HERE, "配置与数据", "配置_定级探需对照.json")
DATA = os.path.join(HERE, "配置与数据", "数据_定级探需完整记录.json")

SKIP = re.compile(
    r"^\s*(\[图片\]|\[表情\]|\[视频\]|\[语音\]|\[动画表情\]|\[文件\]"
    r"|\[暂不支持的消息\]|\[链接\]|\[位置\]|\[小程序\]|撤回的消息)\s*$"
    r"|^\s*\d+(''|″|s)?\s*转文字\s*$"          # 「11'' 转文字」
    r"|^\s*\[视频号\]")


# 块头小字与「记这一句」：每句都要能在上面气泡里指出来
META = {
    "10": {"head_note": "<b>对照案例：赵先生·郑州</b>（11-16 当天成交）"
                        "<br>开场两句问完目的和基础，第三句才认出他是行业里的人",
           "judge": "「做教练」是方向，「做健身房的」是现状——两个都要问，问法不一样。"},
    "11": {"head_note": "<b>对照案例：于先生·江门</b>（11-06 成交）"
                        "<br>基础、城市、职业状态三句话问完，客户是货车司机",
           "judge": "「还在工作」后面要接一句「是有打算转行是吗」，不然不知道他为什么来。"},
    "12": {"head_note": "<b>对照案例：昱先生·浏阳</b>（11-18 到校）"
                        "<br>老教练回炉，问法不是问小白那一套",
           "judge": "做过教练的人，问的是「断了多久」，不是「练了多久」。"},
    "13": {"head_note": "<b>对照案例：小薯条</b>（11-25 入群）"
                        "<br>女生·健身房前台兼会籍，时间这一关没有绕过去",
           "judge": "把「线下全日制三个月」在第三句就摊开，比等到报价再说省一轮拉扯。"},
    "14": {"head_note": "<b>对照案例：体育生</b>（12-01 入班）"
                        "<br>「练体育」不等于「练健身」，这一问必须追下去",
           "judge": "「你健身多久啦」问下去，才知道他练的是篮球、健身只有一个月。"},
}

SPEC = {
    "10": {
        "label": "赵先生·郑州",
        "key": "7e5b2ee0f41578c392fa0607227b6cdf",
        "deal": "11-16 当天成交：老师发「入学必看」，从咨询到入班 2 小时",
        "span": ("请问咱是单纯自我提升还是有打算做教练呀", "我跟刚哥都在这边有个照应"),
        "picks": [
            ("请问咱是单纯自我提升还是有打算做教练呀", "s", True),
            ("做教练", "c", False),
            ("咱之前是练了多久啦", "s", True),
            ("基本上没有", "c", False),
            ("就偶尔有锻炼", "c", False),
            ("因为毕竟是做健身房的", "c", True),
            ("咱是干的哪一部分呀", "s", True),
            ("毕竟涉及到转行", "s", False),
            ("我想把利弊讲清楚咱再做决策", "s", True),
            ("就是我是在郑州", "c", False),
        ],
        "note": "开场一句「自我提升还是有打算做教练」把目的定了，紧跟「之前练了多久」把基础定了："
                "客户答「基本上没有，就偶尔有锻炼」——0 基础。"
                "但客户下一句「因为毕竟是做健身房的」，老师没有继续按小白往下讲，"
                "改问「咱是干的哪一部分呀」「毕竟涉及到转行，我想把利弊讲清楚咱再做决策」。"
                "行业里的人要讲的和纯小白不一样，这一问分出来了。"
                "城市也是客户自己报的「就是我是在郑州」，老师才给「建议来长沙」",
    },
    "11": {
        "label": "于先生·江门",
        "key": "c5a78a4f9580dc367a36690acd7670c9",
        "deal": "11-06 老师发「入学必看」，客户报身高体重与到校时间——已入班",
        "span": ("我想做那个健身教练", "货车司机"),
        "picks": [
            ("我想做那个健身教练", "c", True),
            ("咱们多大了呀有健身的基础么", "s", True),
            ("28", "c", False),
            ("有半年的基础", "c", False),
            ("咱们是在哪个城市呀", "s", True),
            ("广东江门", "c", False),
            ("咱目前是待业还是还是工作呀", "s", True),
            ("还在工作", "c", False),
            ("是有打算转行是吗", "s", False),
            ("咱们目前是做什么行业呀", "s", True),
            ("货车司机", "c", True),
        ],
        "note": "客户第一句「我想做那个健身教练」，老师没接课程，接的是「多大了、有基础么」"
                "「在哪个城市」「待业还是工作」——基础、城市、职业状态三问，三句话问完。"
                "城市落到「广东江门」，老师才说「离广州挺近」，线下这一项才有着落；"
                "客户说「还在工作」，老师才问「是有打算转行是吗」；"
                "再往下「咱们目前是做什么行业呀」，客户三个字「货车司机」——"
                "职业反差这么大，老师也没停，接着问平时练不练、多高多重",
    },
    "12": {
        "label": "昱先生·浏阳",
        "key": "07811600f6bf54a06948f712e1e5f967",
        "deal": "11-18 到校：老师在班级群发「提前到校的朋友」「人脸识别录入」",
        "span": ("请问咱是单纯自我提升还是有打算做教练呀", "我不太习惯跟别人一起住"),
        "picks": [
            ("请问咱是单纯自我提升还是有打算做教练呀", "s", True),
            ("我之前做过教练，隔了几年没做，想趁此机会复习和进一步提升一下。准备回归做教练", "c", True),
            ("咱们之前是系统学过啵", "s", True),
            ("咱近几年有保持训练或者带人啵", "s", True),
            # 这两句库里的时间是我先咨询(13:10)在前、我这几年没训练(13:11)在后，
            # 原来写反了，页面上会看到 13:11 排在 13:10 前面
            ("我先咨询一下费用，我要处理好家里的事情，才能来学习", "c", False),
            ("我这几年没训练，也没有带课", "c", True),
            ("因为我是浏阳这边的开车过来会需要一个小时", "c", True),
            ("我可能会每天开车回浏阳，我不太习惯跟别人一起住", "c", False),
        ],
        "note": "这位客户是回来进修的老教练，老师没按小白讲，直接问「之前是系统学过啵」"
                "「近几年有保持训练或者带人啵」——做过多久、断了多久，两句问清："
                "客户答「我这几年没训练，也没有带课」。"
                "四问里的「时间」客户自己先说在前面：「我要处理好家里的事情，才能来学习」",
    },
    "13": {
        "label": "小薯条",
        "key": "fabe9e2682edde15738382554f28b53f",
        "deal": "11-25 老师拉进班级群，本人已在群里",
        "span": ("我是女生，暂时叫小薯条吧想了解一下", "环境驱使还是想要找机会提升自己的"),
        "picks": [
            ("我是女生，暂时叫小薯条吧想了解一下", "c", False),
            ("是想提升健身训练水平还是以后想当教练的呀", "s", True),
            ("当教练", "c", False),
            ("小姐姐时间方面OK嘛", "s", True),
            ("体德教练职业班是需要线下集中培训学习三个月时间的哦", "s", False),
            ("近期暂时没有时间，过年回广东", "c", False),
            ("咱们目前是在上班吗", "s", True),
            ("目前是健身房前台+会籍销售", "c", True),
            ("一直断断续续的，前年第一次开始健身", "c", False),
            ("现在来健身房工作了环境驱使还是想要找机会提升自己的", "c", False),
        ],
        "note": "老师开口先问「提升还是当教练」定目的，紧接着「时间方面 OK 嘛」，把「线下集中三个月」摆出来，"
                "客户当场说「近期暂时没有时间，过年回广东」——时间这一关没有绕过去。"
                "再问「目前是在上班吗」，客户把身份说全了：健身房前台兼会籍销售，"
                "自己平时也练，断断续续两年多。她不是纯小白，是行业边上的自己人",
    },
    "14": {
        "label": "体育生",
        "key": "873a35677619999f0820bd260a412cf7",
        "deal": "12-01 老师发「入学必看」并安排班级——已入班",
        "span": ("就是我想咨询一下做健身教练", "家里人是让我考新国职的"),
        "picks": [
            ("就是我想咨询一下做健身教练", "c", True),
            ("你健身多久啦", "s", True),
            ("我之前是练体育的", "c", False),
            ("但是健身自己只练了一个月", "c", True),
            ("你体育练什么项目的呀", "s", True),
            ("之前练篮球", "c", False),
            ("后面韧带断了", "c", False),
            ("我家里面人开的一健身房 我有证了 就能找到工作", "c", True),
        ],
        "note": "客户开口就说要做教练，老师第一句是「你健身多久啦」——"
                "「练体育」和「练健身」不是一回事，问下去才知道：练篮球，健身只有一个月。"
                "再追问「你体育练什么项目的」，客户才说韧带断了、体考没法考。"
                "真正的动机是他自己交出来的：「我家里面人开的一健身房，我有证了就能找到工作」",
    },
}


def load(key):
    rows = LB.q("tide_message_detail", {"conversation_key": "eq." + key,
                                        "select": "sender_role,message_at,message_text",
                                        "order": "message_at.asc"})
    out = []
    for m in rows:
        out.append({"who": "s" if m.get("sender_role") == "员工" else "c",
                    "t": (m.get("message_at") or "").replace("T", " ")[5:16],
                    "x": (m.get("message_text") or "").strip()})
    return out


def find(msgs, frag, start=0):
    for i in range(start, len(msgs)):
        if frag in (msgs[i].get("x") or ""):
            return i
    return -1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()

    cfg = json.load(io.open(CFG, encoding="utf-8"))
    data = json.load(io.open(DATA, encoding="utf-8"))
    by_no = {c["no"]: c for c in cfg["cases"]}

    for no, sp in SPEC.items():
        msgs = load(sp["key"])
        s = find(msgs, sp["span"][0])
        e = find(msgs, sp["span"][1], s)
        if s < 0 or e < 0:
            raise SystemExit("组%s 定位失败：%s / %s" % (no, sp["span"][0][:12], sp["span"][1][:12]))
        seg = []
        for m in msgs[s:e + 1]:
            t = (m.get("x") or "").strip()
            if not t or SKIP.match(t) or t.startswith("http"):
                continue
            seg.append({"who": m["who"], "t": m["t"], "x": MASK.mask(t)})
        print("组%s %s：%d → %d，取 %d 条" % (no, sp["label"], s, e, len(seg)))

        msgs_out, marks, used = [], [], set()
        for frag, who, star in sp["picks"]:
            hit = -1
            for j, m in enumerate(seg):
                if j in used or (who and m["who"] != who):
                    continue
                if frag in m["x"]:
                    hit = j
                    break
            if hit < 0:
                raise SystemExit("组%s「%s」在段里找不到（who=%s）" % (no, frag, who))
            used.add(hit)
            msgs_out.append({"who": seg[hit]["who"], "t": seg[hit]["t"], "x": seg[hit]["x"],
                             **({"good": True} if star else {})})
            marks.append([hit, 2 if star else 1])
        print("   要点版 %d 句，标绿 %d 句" % (len(msgs_out), sum(1 for m in msgs_out if m.get("good"))))
        for m in msgs_out:
            print("     %s %s" % ("师" if m["who"] == "s" else "客", m["x"][:52]))

        c = by_no.get(no)
        if c is None:
            c = {"no": no, "stage": 1, "kind": "stage"}
            cfg["cases"].append(c)
            by_no[no] = c
        c["stage"] = 1
        c["default_article"] = "m1"          # 本页卡是别人的，借挂到刘先生卡末尾
        c["only_good"] = True                # 这批只有正例，不画空的左栏
        c["head_note"] = META[no]["head_note"]
        c["judge"] = META[no]["judge"]
        c["good"] = {"case": sp["label"], "by": "招生老师", "deal": sp["deal"],
                     "msgs": msgs_out, "tags": [], "notes": [],
                     "point": sp["note"]}      # 「好在」：和 notes 分开写，不重复
        data["good"][sp["label"]] = {
            "n": len(seg),
            "m": [[m["who"], m["t"], m["x"], "文本"] for m in seg],
            "marks": {no: marks},
        }

        # 组卡 chip 与批注：chip 挂在老师说的每句上，批注挂整段
        st = str(c.get("stage") or 1)
        st_name = (cfg.get("tags_def") or {}).get(st, ["4 问"])[0]
        # chip 只挂在标绿那几句上 —— 每句老师话都挂，一屏十几个，全是噪音
        c["good"]["tags"] = [{"k": st, "a": i + 1, "b": i + 1}
                             for i, m in enumerate(msgs_out) if m["who"] == "s" and m.get("good")]
        c["good"]["notes"] = []
        # stage 是字符串 "1"，参考已有组的结构
        print()

    if a.dry:
        print("dry：不写文件")
        return
    io.open(CFG, "w", encoding="utf-8", newline="\n").write(
        json.dumps(cfg, ensure_ascii=False, indent=2) + "\n")
    io.open(DATA, "w", encoding="utf-8", newline="\n").write(
        json.dumps(data, ensure_ascii=False, separators=(",", ":")))
    print("写入 %s / %s" % (os.path.basename(CFG), os.path.basename(DATA)))


if __name__ == "__main__":
    main()
