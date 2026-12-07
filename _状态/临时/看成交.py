# -*- coding: utf-8 -*-
"""查看某条成交会话里的指定片段（挑正例时用）。

用法：
  python _状态/临时/看成交.py 等下次 "复训|两年|九个月"
  python _状态/临时/看成交.py 神梦 "报价|学费|多少钱"
"""
import glob
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "_状态"))
import 成交案例挑正例 as P  # noqa: E402

DIRS = [r"C:\Users\admin\Desktop\成交 优秀案例聊天记录",
        r"C:\Users\admin\Desktop\邓老师成交聊天记录"]


def main():
    kw = sys.argv[1]
    pat = re.compile(sys.argv[2]) if len(sys.argv) > 2 else None
    before = int(sys.argv[3]) if len(sys.argv) > 3 else 2
    after = int(sys.argv[4]) if len(sys.argv) > 4 else 3
    for d in DIRS:
        for p in sorted(glob.glob(os.path.join(d, "*.xlsx"))):
            c = P.load(p)
            if not c:
                continue
            if kw not in (c["staff"] + "|" + c["cust"] + "|" + c["file"]):
                continue
            print("\n" + "=" * 80)
            print("%s ｜ %s × %s ｜ %d 条 ｜ %s → %s" % (
                c["file"][:50], c["staff"], c["cust"], len(c["msgs"]), c["span"][0], c["span"][1]))
            if not pat:
                for m in c["msgs"]:
                    print("   %s %s %s" % (m["t"][5:], "师" if m["who"] == "s" else "客",
                                           m["x"].replace("\n", " ⏎ ")[:120]))
                return
            hits = [i for i, m in enumerate(c["msgs"]) if pat.search(m["x"])]
            for i in hits[:6]:
                print("  --- idx %d  %s" % (i, c["msgs"][i]["t"]))
                for j in range(max(0, i - before), min(len(c["msgs"]), i + after + 1)):
                    x = c["msgs"][j]
                    print("   %s %s %s" % (x["t"][5:], "师" if x["who"] == "s" else "客",
                                           x["x"].replace("\n", " ⏎ ")[:120]))
            return


if __name__ == "__main__":
    main()
