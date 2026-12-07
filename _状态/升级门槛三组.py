# -*- coding: utf-8 -*-
"""把 16/18/19 三组「只有正例」升级成带反例的对照，重编成 17/18/19，
并加一个专题分隔块，整体排到页面最下面。

对应三个切口：
  ① 谁在替你付钱      阿裴·南京（成交） vs 线索164652 迷雾（未成交）
  ② 「贵」是数字       阿鑫·长沙（成交） vs 线索164032 楊超（未成交）
  ③ 踩刹车之后        小帅·南京（成交） vs 线索163346 大有作为（未成交）

用法：python _状态/升级门槛三组.py [--write]
"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "工具"))
sys.path.insert(0, os.path.join(HERE, "_状态"))
sys.stdout.reconfigure(encoding="utf-8")

import 鲁班取数 as LB      # noqa: E402
import 鲁班对照取数 as R   # noqa: E402

CFG = os.path.join(HERE, "配置与数据", "配置_定级探需对照.json")


def conv_of(clue):
    cfg = LB.discover()
    rows = LB.q("tide_metric_evidence", {
        "run_id": "eq." + cfg["report_run_id"],
        "detail->>period_key": "eq.current",
    }, page=1000)
    for r in rows:
        if str((r.get("detail") or {}).get("crm_clue_id")) == str(clue):
            return r
    raise SystemExit("找不到线索 " + str(clue))


def pick(rows, idxs, marks=()):
    """按下标取原文，保证逐字一致；marks 里的下标标成要点句。"""
    out = []
    for i in idxs:
        m = rows[i]
        out.append({
            "who": "c" if m.get("sender_role") != "员工" else "s",
            "t": "",
            "x": (m.get("message_text") or "").replace("\n", " ").strip(),
            **({"bad": True} if i in marks else {}),
        })
    return out


BAD1 = (164652, [52, 54, 70, 71, 95, 110, 112, 121], (52,))
BAD2 = (164032, [0, 2, 12, 22, 32, 33, 34, 35], (34,))
BAD3 = (163346, [45, 46, 76, 78, 79, 80, 81, 83, 86, 92], (45, 79))

META = {
    "17": {  # 原 18 阿裴
        "type": "动机与顾虑",
        "point": "① 谁在替你付钱",
        "head": "客户说「家里支持」，不等于这笔钱家里知道",
        "head_note": "<b>对照案例：阿裴·南京</b>（10-27 进班级群）<br>"
                     "「我妈是支持的，但是费用他们不知道」——这句才是门槛",
        "judge": "「支持」是态度，「谁出这笔钱」才是门槛。"
                 "这句不问，客户不会自己说「费用他们不知道」。",
        "scene": "客户说「我明天商量一下」，老师没停在「好，那你商量」，"
                 "而是把「跟谁商量、爸妈会卡在哪」接下去，最后问出「我妈支持，但费用他们不知道」。",
    },
    "18": {  # 原 16 阿鑫
        "type": "动机与顾虑",
        "point": "② 「贵」是数字",
        "head": "「有点贵」不是结论，是「差多少」的入口",
        "head_note": "<b>对照案例：阿鑫·长沙</b>（11-10 交定金，次日开学）<br>"
                     "砍了四轮价之后，老师直接把「是不是存款不够」问出口",
        "judge": "客户说「贵」，多半不是嫌贵——是手上没这笔钱，又不好意思说。这句要敢问。",
        "scene": "客户问「学费还能再减免一些吗」，老师没拿「一分钱一分货」挡回去，"
                 "而是直接问「是不是存款不够」，客户才说出投资失败、存款只够交学费。",
    },
    "19": {  # 原 19 小帅
        "type": "动机与顾虑",
        "point": "③ 踩刹车之后",
        "head": "客户说「等父母看完再定」，老师给的是「先占位，不合适可退」",
        "head_note": "<b>对照案例：小帅·南京</b>（11-05 进班级群）<br>"
                     "「父母想一起看看」→「父亲这边有事，明后天答复」→ 进群",
        "judge": "客户推迟，不是拒绝，是「现在还定不了」。"
                 "给一个可退、可延期的下一步，比再讲一遍课程有用。",
        "scene": "客户说父母要一起来看，老师没回「欢迎」，而是先把预定变成零风险的动作："
                 "可退、可延期、先排宿舍，客户才从「明后天答复」走到进群。",
    },
}


def build_bad(clue, idxs, marks):
    r = conv_of(clue)
    rows = R.conv(r["conversation_key"])
    return {
        "id": str(clue),
        "teacher": r.get("staff_name"),
        "customer": r.get("customer_name"),
        "level": (r.get("detail") or {}).get("intention_level") or "",
        "n": len(rows),
        "msgs": pick(rows, idxs, marks),
    }


def main():
    x = json.load(io.open(CFG, encoding="utf-8"))
    cases = x["cases"]
    by_no = {c.get("no"): c for c in cases}

    plan = [("19", BAD3, 19), ("18", BAD2, 18), ("17", BAD1, 17)]
    src = {"17": by_no["18"], "18": by_no["16"], "19": by_no["19"]}

    for new_no, bad_spec, _ in plan:
        c = src[new_no]
        c["no"] = new_no
        c.pop("only_good", None)
        c.pop("kind", None)
        m = META[new_no]
        c.update(m)
        b = build_bad(*bad_spec)
        c["bad"] = {"msgs": b["msgs"]}
        c["id"] = b["id"]
        c["teacher"] = b["teacher"]
        c["customer"] = b["customer"]
        c["level"] = b["level"]
        print("组%s  %s / %s  %d条  要点%d句  正例:%s(%d条)"
              % (new_no, b["teacher"], b["customer"], b["n"],
                 len(b["msgs"]), c["good"]["case"],
                 0))

    # 阿清 15 保留；小刘 17→16
    by_no["17"]["no"] = "16"

    keep = [by_no["15"], by_no["17"]]
    topic = [src["17"], src["18"], src["19"]]
    # 去掉旧位置，按「15、16、17、18、19」重排
    rest = [c for c in cases if c.get("no") not in ("15", "16", "17", "18", "19")]
    x["cases"] = rest + keep + topic
    for i, c in enumerate(x["cases"]):
        c["_order"] = i

    x["sep_before"] = "17"
    x["sep_html"] = (
        '<section class="xref xref-auto" data-for="专题：三句话看门槛" '
        'style="margin:64px 0 8px;padding-top:30px;border-top:2px solid #0E9F6E">\n'
        '<div class="xref-hd">'
        '<span class="xt" style="color:#0E9F6E">专题</span>'
        '<span class="xtt">三句话看门槛：客户把难处递到手上了，你接的是哪一句</span>'
        '<span class="xn">下面 3 组都按「客户原话 → 老师那一句 → 结果」排，'
        '左边是没成的，右边是同阶段成交的<br>这三句都不需要「多问」，只需要「别放过」</span>'
        '</div>\n</section>'
    )

    print("\n最终顺序：", [c.get("no") for c in x["cases"]])
    print("专题分隔插在组", x["sep_before"], "之前")
    if "--write" in sys.argv:
        # 去掉临时字段再写
        for c in x["cases"]:
            c.pop("_order", None)
        json.dump(x, io.open(CFG, "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)
        print("已写入", CFG)
    else:
        print("（dry run，加 --write 才写）")


if __name__ == "__main__":
    main()
