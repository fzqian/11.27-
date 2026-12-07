# -*- coding: utf-8 -*-
"""九组对照的右栏，重新挂到换过的新案例上。

左栏（鲁班待优化线索）一条不动，只改：
  good.case  → 新案例名
  good.msgs  → 在新案例原文里按关键词取那几句（顺序与原文一致，build_good 靠这个定位）
  good.deal  → 「✓ 已成交」徽章的依据

用法：python _状态/重挂定级探需对照.py [--dry]

**注意**：04、05 两组不在这里 —— 它们的正例（王先生·河南、西藏客户）不在本页卡片上，
由 `_状态/补右栏案例.py` 单独写。重跑本脚本不会动那两组，但也别把 04/05 加回来。
"""
import argparse
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding="utf-8")

CFG = os.path.join(HERE, "配置与数据", "配置_定级探需对照.json")
VCFG = os.path.join(HERE, "配置与数据", "配置_定级探需.json")

DEAL = {
    "刘先生·成都": "11-24 客户「现在就交定金 500，明年六月份交全款」——已定班",
    "曾先生": "11-24 客户「下课没」「menkou」——人已在校区上课",
    "唐先生·浏阳": "11-24 老师发宿舍床铺、客户问「开水要自己烧嘛」——已入学报到",
}

# 组号 → (案例, [(关键词, 是否标为「对照句」)])
# 关键词只要在原文里唯一出现即可；文本本身从原文取，不手抄，避免一个字之差就定位不到。
MAP = {
    "01": ("刘先生·成都", [
        ("之前有训练基础不", False),
        ("我自然健身有大概四年的时间了", False, "c"),
        ("我的净身高是178", False),
        ("我是学中文的", False),
        ("怎么没想着 考教资", True),
        ("但是我不喜欢高中语文教学", False),
        ("对健身情有独钟", False),
        ("就是线下的健身教练咯", False),
        ("我还是线下为主", False),
        ("我两周后就离开东北了", False),
    ]),
    "02": ("曾先生", [
        ("以前一直健身，进银行了反而没健身了", True),
        ("那你复训这一个月是自己在练还是请的私教呀", False),
        ("自己，以前跟过半年私教了", False),
        ("主要是担心小城市健身环境不好", False),
        ("很多学生回到自己家里边三 四线城市工作的", False),
    ]),
    "03": ("唐先生·浏阳", [
        ("时间的话是好安排的因为现在是待业的状态", False),
        ("后面咱时间好安排啵", True),
        ("我需要自己准备什么东西", False),
        ("我打算住宿", False),
        ("宿舍是四人间还是双人的", False),
        ("住宿加吃饭就每个月550加1500", False),
        ("6150加25200", False),
    ]),
    "06": ("唐先生·浏阳", [
        ("咱们做教练大体的薪资结构", True),
        ("教练薪资一般就是低底薪", False),
        ("健萌我了解过", False),
        ("健萌很稳定，我觉得对于教练来说是一个很好的选择", False),
    ]),
    "07": ("曾先生", [
        ("主要是担心小城市健身环境不好", True),
        ("很多学生回到自己家里边三 四线城市工作的", False),
        ("我如果要做是想自己开工作室的", False),
    ]),
    "08": ("唐先生·浏阳", [
        ("我想问一下长沙这边近期有开新班吗", False),
        ("但是需要提前12天预订", False),
        ("培训的话过年可以回家吗", True),
        ("这个班有跨年优惠1200", False),
    ]),
    "09": ("曾先生", [
        ("嫂子跟孩子会支持啵", True),
        ("肯定要回柳州的，房子家庭都在这边", False),
        ("那你就适合先在广州学习", False),
        ("但是我现在很胖，身高168体重181斤", False),
        ("嫂子会支持你转行做健身教练啵", False),
    ]),
}


# 组号 → (右栏那几句小字，a/b 是 MAP 里 pairs 的序号，1 起)
NOTES = {
    "01": "客户每说一句，老师都往下追一层：说「学中文的」，就问他怎么没想着考教资；"
          "说「对健身情有独钟」，就问是线上还是线下。四项现状——训练经历、职业状态、"
          "想做教练、能不能来线下——全部落到客户嘴里，没有一项是老师替他说完的",
    "04": "知道「学中文」不算问完，接着问「怎么没想着考教资」——「为什么不做本行」问出来，转行的理由才有下文",
    "05": "客户主动交代「东北太冷会情绪失控、暴饮暴食」，老师没评判也没绕开，接一句「难怪呢」继续问训练；"
          "四问最后一项时间，是客户说「两周后离开东北」时拿到的",
    "02": "客户说「不想做银行了、胖了、身体不好」，这是动机。老师没接课程，接的是"
          "「这一个月自己练还是请私教」——顺着动机往下问训练史",
    "07": "「担心小城市健身环境不好」说了两遍，老师没讲行业前景，先给同类学生的真实去向："
          "三四线、自由教练、自己开工作室",
    "09": "顾虑接住了才问家里——「过来三个月，嫂子跟孩子会支持啵」。这一句不问，"
          "后面所有努力都可能在「回家商量」上停住",
    "03": "客户说「待业、时间好安排」，老师当场确认一遍，再把「全日制」摊开；"
          "四人间、双人间、食堂多少钱一条条问，最后是客户自己把总账算成「6150 加 25200」",
    "06": "不问「你为什么想学」，把薪资结构、淡旺季、本地门店摆出来，客户自己接"
          "「健萌我了解过，很稳定」——动机是他自己说出来的",
    "08": "客户问「近期有开新班吗」，老师把「要提前 12 天预订」和「跨年优惠 1200」一起交底，"
          "客户马上追问「过年可以回家吗」——时间这一项落到具体安排上",
}


def find(items, kw):
    for it in items:
        if it.get("t") != "msg":
            continue
        if kw in (it.get("x") or ""):
            return it
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()

    cfg = json.load(io.open(CFG, encoding="utf-8"))
    vcfg = json.load(io.open(VCFG, encoding="utf-8"))
    by = {c["customer"]["label"]: c for c in vcfg["cases"]}

    for c in cfg["cases"]:
        no = c["no"]
        if no not in MAP:
            print("  组%s 没写映射，跳过" % no)
            continue
        lab, pairs = MAP[no]
        case = by.get(lab)
        if not case:
            raise SystemExit("新案例配置里没有 %s" % lab)
        msgs, used = [], set()
        for tup in pairs:
            kw, star = tup[0], tup[1]
            who = tup[2] if len(tup) > 2 else None     # "c"/"s"：按谁说的过滤
            hit = None
            for j, it in enumerate(case["items"]):
                if j in used or it.get("t") != "msg":
                    continue
                if who and it.get("who") != who:
                    continue
                if kw in (it.get("x") or ""):
                    hit = (j, it)
                    break
            if not hit:
                raise SystemExit("组%s「%s」在新案例 %s 里找不到" % (no, kw, lab))
            idx, it = hit
            used.add(idx)
            m = {"who": it["who"], "t": "", "x": it["x"]}
            if star:
                m["good"] = True
            msgs.append(m)
        # 右栏 chip 与那几句小字：chip 只打在老师说的话上（客户句再打一遍太密）
        st = int(c.get("stage") or 1)
        st_name = (cfg.get("tags_def") or {}).get(str(st), ["4 问"])[0]
        tags = [{"k": str(st), "a": i + 1, "b": i + 1}
                for i, m in enumerate(msgs) if m["who"] == "s"]
        notes = ([{"k": str(st), "n": st_name, "t": NOTES[no], "a": 1, "b": len(msgs)}]
                 if no in NOTES else [])
        c["good"] = {"case": lab, "by": "招生老师", "deal": DEAL[lab],
                     "msgs": msgs, "tags": tags, "notes": notes}
        print("  组%s → %-12s %2d 句%s" % (no, lab, len(msgs),
                                          "（标绿：%s）" % [p[0][:12] for p in pairs if p[1]]))
        if a.dry:
            for m in msgs:
                print("      %s%s %s" % ("●" if m.get("good") else " ",
                                        "师" if m["who"] == "s" else "客", m["x"][:62]))

    if a.dry:
        print("（--dry，没写文件）")
        return
    io.open(CFG, "w", encoding="utf-8", newline="\n").write(
        json.dumps(cfg, ensure_ascii=False, indent=1) + "\n")
    print("写出 %s" % os.path.relpath(CFG, HERE))


if __name__ == "__main__":
    main()
