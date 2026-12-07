# -*- coding: utf-8 -*-
"""看某条会话里「钱 / 报名 / 退」前后的原文，人工判断到底成没成交。

用法：
  python _状态/看成交上下文.py 波波
  python _状态/看成交上下文.py 七顿 --kw 退 定金 学费
"""
import glob
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "_状态"))
import 成交案例挑正例 as P  # noqa: E402

KW = ["定金", "订金", "学费", "报名", "付", "转", "到账", "收到", "退", "截图",
      "开课", "开学", "排班", "体检", "录取", "入学", "审核", "全款", "缴费"]


def main():
    name = sys.argv[1]
    kws = KW
    if "--kw" in sys.argv:
        kws = sys.argv[sys.argv.index("--kw") + 1:]
    pat = re.compile("|".join(kws))
    hit = None
    for d in P.DIRS:
        for p in sorted(glob.glob(os.path.join(d, "*.xlsx"))):
            c = P.load(p)
            if c and name in c["cust"]:
                hit = c
                break
        if hit:
            break
    if not hit:
        print("没找到", name)
        return
    M = hit["msgs"]
    print("%s × %s ｜ %d 条 ｜ %s → %s" % (hit["staff"], hit["cust"], len(M), hit["span"][0], hit["span"][1]))
    seen = set()
    for i, m in enumerate(M):
        if not pat.search(m["x"]):
            continue
        a, b = max(0, i - 6), min(len(M), i + 7)
        key = (a, b)
        if key in seen:
            continue
        seen.add(key)
        print("\n" + "=" * 70)
        for j in range(a, b):
            mm = M[j]
            tag = "师" if mm["who"] == "s" else "客"
            mark = ">>" if j == i else "  "
            print("%s %s %s %s" % (mark, mm["t"][5:], tag, mm["x"].replace("\n", " ⏎ ")[:150]))


if __name__ == "__main__":
    main()
