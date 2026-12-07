# -*- coding: utf-8 -*-
"""按 9 个要点，从成交案例里挑出「这一段确实做对了」的片段。

和 成交案例挑正例.py 的区别：那个是给整条会话打分（决定哪条值得看），
这个是**定位到具体那几句**——对照卡要贴的是几句话，不是整条会话。

输出：_状态/成交案例_要点片段.md（每个要点 top 6，带前后各一条上下文）

用法：
  python _状态/成交案例要点片段.py
  python _状态/成交案例要点片段.py 报价对应      # 只看一个要点
"""
import glob
import io
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "_状态"))
import 成交案例挑正例 as P  # noqa: E402

OUT = os.path.join(ROOT, "_状态", "成交案例_要点片段.md")

PRICE = re.compile(r"\d{4,6}|一万|两万|三万")
CERT = re.compile(r"证书|新国职|国职|ACE|CBBA|认证|考证")
CLASS = re.compile(r"班|期|个月|课程体系")
CITY = re.compile(r"广州|南京|长沙|成都|西安|重庆|深圳|杭州|武汉|郑州|柳州|昆明|贵阳|南昌|合肥|福州|青岛|济南|苏州|上海|北京|天津|石家庄|太原|沈阳|哈尔滨|长春|大连|南宁|海口|白云|天河|番禺")


def q(t):
    return bool(re.search(r"[？?]|吗|呢|多久|多少|几[年月个天]|什么时候|有没有|是不是|还是|要不要|咋|怎么", t))


def locators(c):
    """返回 {要点: [(score, idx, 说明)]}"""
    M = c["msgs"]
    out = {}

    def add(k, i, sc, why):
        out.setdefault(k, []).append((sc, i, why))

    for i, m in enumerate(M):
        if m["who"] != "s":
            continue
        t = m["x"]
        prev_c = [x["x"] for x in M[max(0, i - 3):i] if x["who"] == "c"]
        prev_txt = " ".join(prev_c)

        # ④ 形态：一条里三件齐最好，两件次之
        f = [bool(re.search(r"三\s*个\s*月|3\s*个\s*月", t)),
             bool(re.search(r"九\s*个\s*月|9\s*个\s*月|线上课", t)),
             bool(re.search(r"复训|两年|2\s*年", t))]
        if sum(f) == 3:
            add("形态", i, 10, "一条里三件齐")
        elif sum(f) == 2:
            add("形态", i, 4, "缺" + ["线下", "线上", "复训"][f.index(False)])

        # ⑤ 出口：客户没问，老师主动说——而且要有具体内容（薪资区间/岗位去向），
        # 不是价目表里那半句「保姆式就业推荐」（那句到处都有，挑出来没意义）
        if re.search(r"就业|推荐.{0,4}工作|薪资|工资|收入|月薪|保底", t) and len(t) > 25:
            asked = bool(re.search(r"就业|工作|工资|收入|薪资", prev_txt))
            concrete = bool(re.search(r"\d|K|k|万|岗位|教练|门店|工作室|俱乐部", t))
            if concrete:
                add("出口", i, 9 if not asked else 4, "客户没问就说了" if not asked else "客户问了才说")

        # ⑥ 落点：客户的具体处境（城市/家庭/时间）→ 老师给的方案
        if CITY.search(t) and re.search(r"那就|给你|按你|你可以|建议你|可以先|你这边|这样|安排", t):
            add("落点", i, 8, "把城市落到方案")
        elif re.search(r"你家|你爸|你妈|家里", t) and re.search(r"那就|你可以|建议", t):
            add("落点", i, 5, "把家庭落到方案")

        # ⑨ 报价对应：价格 + 班型 + 证书 同条
        if PRICE.search(t) and CLASS.search(t) and CERT.search(t):
            add("报价对应", i, 10, "价格＋班型＋证书同条")
        elif PRICE.search(t) and CERT.search(t) and len(t) < 140:
            add("报价对应", i, 5, "价格＋证书")

        # ⑦ 选择→筛选：一条里给两个带价的选项（按需求分岔）
        if re.search(r"\d{4,6}", t) and len(re.findall(r"\d{4,6}", t)) >= 2 and re.search(r"如果|的话|需要|想要|推荐", t):
            add("选择", i, 9, "按需求给两个带价选项")
        elif re.search(r"要么|还是|两个|三个", t) and q(t):
            add("选择", i, 4, "给选项后问倾向")

        # ⑧ 方案挂场景：价格/方案 + 客户自己的处境（城市、上班、住、基础）
        if (PRICE.search(t) or re.search(r"班|方案|安排", t)) and re.search(
                r"你(在|这边|那边|现在|之前|从)|你家|你住|你上班|你上班|你在读|你朋友|你带", t) and len(t) > 15:
            add("挂场景", i, 8 if PRICE.search(t) else 5, "方案里带上了客户的处境")

        # ② 动机
        if re.search(r"为什么想|什么原因|怎么想到|出于什么|为啥想", t):
            add("动机", i, 8, "问到动机")

        # ③ 门槛
        if re.search(r"什么时候能来|几月能|时间上|家里|爸妈|父母|预算|请假|辞职|脱产", t) and q(t):
            add("门槛", i, 6, "问到门槛")

    # ① 四问：找「连续追问」的密集区（3 条窗口里覆盖 ≥2 类）
    FOUR = {
        "想做教练": re.compile(r"为什么想|怎么想到|想从事|做教练|当教练|转行|以后想"),
        "接受线下": re.compile(r"线下|来我们|来校区|能来|到校|脱产"),
        "职业状态": re.compile(r"做什么工作|上班|在读|大几|毕业|辞职|退伍|干啥|什么职业"),
        "训练经历": re.compile(r"练了多久|健身多久|平时.{0,3}练|有.{0,3}基础|练过|训练经历"),
    }
    for i, m in enumerate(M):
        if m["who"] != "s" or not q(m["x"]):
            continue
        hit = {k for k, p in FOUR.items() if p.search(m["x"])}
        if not hit:
            continue
        # 往前看 6 条老师问句，累计覆盖
        near = set()
        for j in range(max(0, i - 8), i + 1):
            if M[j]["who"] == "s":
                for k, p in FOUR.items():
                    if p.search(M[j]["x"]):
                        near.add(k)
        if len(near) >= 3:
            add("四问", i, 9, "四问覆盖 %d 类" % len(near))
        elif len(near) == 2:
            add("四问", i, 4, "四问覆盖 2 类")

    return out


KEYS = ["四问", "动机", "门槛", "形态", "出口", "落点", "选择", "挂场景", "报价对应"]
TITLE = {"四问": "① 4 问（想做教练/接受线下/职业状态/训练经历）",
         "动机": "② 动机（为什么想学）", "门槛": "③ 时间与资金门槛",
         "形态": "④ 形态（3 个月线下＋9 个月线上＋两年复训）",
         "出口": "⑤ 出口（学完能得到什么）", "落点": "⑥ 落点（结合客户具体情况）",
         "选择": "⑦ 选择→筛选→痛点", "挂场景": "⑧ 方案挂场景", "报价对应": "⑨ 报价与班型证书对应"}


def main():
    only = sys.argv[1] if len(sys.argv) > 1 else None
    seen = {}
    for d in P.DIRS:
        for p in sorted(glob.glob(os.path.join(d, "*.xlsx"))):
            c = P.load(p)
            if not c or not c["msgs"]:
                continue
            k = (c["staff"], c["cust"])
            if k in seen:
                continue
            seen[k] = P.is_deal(P.scan(c))

    bucket = {k: [] for k in KEYS}
    for c in seen.values():
        for k, hits in locators(c).items():
            # 同一会话同一要点只留前两条：不然一条会话能霸满整张表（范老师那 416 条就占过 5 格）
            for sc, i, why in sorted(hits, key=lambda x: -x[0])[:2]:
                bucket[k].append((sc, c, i, why))

    lines = ["# 成交案例 · 要点片段候选", "",
             "每条 = 一句老师原话 + 它为什么算「做对了」。上下文各一条，方便判断。", ""]
    for k in KEYS:
        if only and only != k:
            continue
        rows = sorted(bucket[k], key=lambda x: -x[0])[:6]
        lines.append("## " + TITLE[k])
        lines.append("")
        if not rows:
            lines.append("_（本批没有命中）_")
            lines.append("")
            continue
        for sc, c, i, why in rows:
            M = c["msgs"]
            lines.append("**%s × %s**（%d 条，成交 %s）· %s · 分 %s" % (
                c["staff"].replace("体德智训-", ""), c["cust"], len(M),
                "✓" if c["deal"] else "—", why, sc))
            lines.append("")
            for j in range(max(0, i - 1), min(len(M), i + 2)):
                m = M[j]
                lines.append("> %s %s：%s" % (m["t"][5:], "老师" if m["who"] == "s" else "客户",
                                              m["x"].replace("\n", " ／ ")))
            lines.append("")
    io.open(OUT, "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")
    print("→", OUT)
    for k in KEYS:
        print("  %-6s 候选 %d" % (k, len(bucket[k])))


if __name__ == "__main__":
    main()
