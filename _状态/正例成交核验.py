# -*- coding: utf-8 -*-
"""正例成交核验表：每一条都给出「成没成」+ 那句能指认的原话。

为什么不能靠正则判：脚本最初按「定金/报名/收到」判，结果
  · 波波被误判成未成交（她全程没有「我付了」这种话，成交证据在老师侧：「系统收到了」）；
  · 七顿被误判成成交（他说的是「帮我申请下退费」，不在退单词表里）；
  · Nuts 被误判（他说的是「我给你拉班级群」）。
所以结论以**人工逐条看原文**为准，脚本只负责把证据句抓出来；
以后目录里加了新文件，重跑会把没结论的列在最后提醒补判。

输出：_状态/正例成交核验.md
用法：python _状态/正例成交核验.py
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

OUT = os.path.join(ROOT, "_状态", "正例成交核验.md")

# 客户昵称 → (结论, 成交依据原话, 日期)。结论只有三种：成交 / 退单 / 未成交。
VERDICT = {
    "老井盖了": ("成交", "11-12 客户报姓名电话，老师「扫码支付截图给我噢」，次日发入学须知", "11-12"),
    "神梦": ("成交", "11-24 老师「下课没」「menkou」——人已在校区上课", "11-24"),
    "李雅雯": ("成交", "11-25 客户「交好了，我直接付的」，老师排进 11-25 的班", "11-25"),
    "劉錫元": ("成交", "11-24 客户「现在交定金 500，明年六月份交全款 24800」", "11-24"),
    "波波": ("成交", "11-12 老师「我这边系统收到了」，11-13 发入学须知，11-25 在收体检报告", "11-12"),
    "Nuts": ("成交", "11-10 老师「好，我给你拉班级群」，同班次日开学", "11-10"),
    "ZMBT": ("成交", "10-22 老师「扫这个码付款」→「付款截图发我」→「好的兄弟，收到了」", "10-22"),
    "七顿": ("退单", "11-11 客户「那边定金帮我申请下退费吧」，11-16 老师「订金今天会原路退回」", "11-11"),
    "A-Pan": ("退单", "11-13 客户「先退一下定金吧」", "11-13"),
    "夏": ("未成交", "文件只有后半段（开场就没有），全程无付款证据", ""),
    "等下次": ("未成交", "10-24 客户「现在有其他计划了」「后期有需要再考虑」", "10-24"),
    "BELOVED-zxy": ("未成交", "结尾老师「你可以入行一两年以后再考虑考」", ""),
    "十二": ("未成交", "已报名（「我报了那个第一赛」），但导出文件从报名后才开始，没有探需段", ""),
}
ALIAS = {"鸣夏": "夏", "ZMBT": "ZMBT"}


def find(cases, name):
    for k, v in ALIAS.items():
        if name == k:
            name = v
    for c in cases:
        if name and name in c["cust"]:
            return c
    return None


def load_all():
    seen = {}
    for d in P.DIRS:
        for p in sorted(glob.glob(os.path.join(d, "*.xlsx"))):
            c = P.load(p)
            if not c or not c["msgs"]:
                continue
            key = (c["staff"], c["cust"])
            if key in seen:
                continue
            seen[key] = P.is_deal(P.scan(c))
    return list(seen.values())


def main():
    cases = load_all()
    L = ["# 正例成交核验（按聊天原文逐条核）", "",
         "目录叫「成交」，但里面混着退单的、没成的、只有半截的。",
         "这份表是**上页面的依据**：右侧正例标「✓ 已成交」的，都是下面核过的。", "",
         "| 客户 | 结论 | 依据原话 / 事实 | 日期 | 会话条数 |", "|---|---|---|---|---|"]
    for name, (v, why, day) in VERDICT.items():
        c = find(cases, name)
        n = len(c["msgs"]) if c else 0
        flag = {"成交": "✅ 已成交", "退单": "❌ 退单", "未成交": "❌ 未成交"}[v]
        L.append("| %s | %s | %s | %s | %d |" % (name, flag, why, day or "—", n))

    known = set()
    for name in VERDICT:
        c = find(cases, name)
        if c:
            known.add(c["cust"])
    rest = [c for c in cases if c["cust"] not in known]
    if rest:
        L += ["", "## 目录里还没判的（新增文件？）", ""]
        for c in rest:
            L.append("- %s × %s ｜ %d 条 ｜ 自动判：%s"
                     % (c["staff"].replace("体德智训-", ""), c["cust"], len(c["msgs"]),
                        "像成交" if c["deal"] else "不像成交"))

    ok = sum(1 for v, _, _ in VERDICT.values() if v == "成交")
    L.insert(4, "**核过 %d 条，确认已成交 %d 条**" % (len(VERDICT), ok))
    L.insert(5, "")
    io.open(OUT, "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n")
    print("\n".join(L))
    print("\n写出 →", OUT)


if __name__ == "__main__":
    main()
