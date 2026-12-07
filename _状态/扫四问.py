# -*- coding: utf-8 -*-
"""扫成交会话的四问覆盖：训练经历 / 做教练 / 现状（毕业待业在职）/ 能接受线下。

只做定位与摘句，不做判定。输出每条信号的原文，人工看能不能当范本。
用法：python _状态/扫四问.py [客户名...]
"""
import glob
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding="utf-8")

import 成交案例挑正例 as P  # noqa: E402

# 四问 = 页面口径：做教练 / 训练经历 / 待业离职或在读 / 能接受线下学习
Q = {
    "训练经历": re.compile(r"(健身|训练|练了|练过|私教|增肌|减脂|撸铁).{0,12}(\d+\s*(年|个月|月))|(\d+\s*(年|个月)).{0,8}(健身|训练|练)|自然健身|有.{0,4}基础"),
    "做教练": re.compile(r"(想|要|打算|准备|考虑).{0,6}(做|当|成为).{0,3}(健身)?教练|做教练|当教练|转行|职业规划|从业|入行"),
    "现状": re.compile(r"(刚|今年|去年|明年).{0,4}毕业|毕业(生|了|之后)|在读|大[一二三四]|专升本|待业|离职|辞职|在职|上班|工作(了|呢|中)|做什么工作|什么工作"),
    "线下": re.compile(r"线下|来(成都|长沙|广州|南京|校区)|到校|校区|全日制|脱产|三个月.{0,6}(时间|能来|可以)"),
}
SKIP = re.compile(r"^\s*(\[图片\]|\[表情\]|\[视频\]|\[语音\]|\[动画表情\]|\[文件\]|\[暂不支持的消息\]|\[链接\]|\[位置\])\s*$")


def load(name):
    for d in P.DIRS:
        for p in sorted(glob.glob(os.path.join(d, "*.xlsx"))):
            x = P.load(p)
            if x and x["cust"] == name:
                return x, os.path.basename(p)
    return None, ""


def main():
    names = sys.argv[1:] or ["老井盖了", "李雅雯", "波波", "Nuts", "ZMBT", "神梦", "劉錫元"]
    for name in names:
        c, fn = load(name)
        if not c:
            print("=" * 30, name, "目录里没找到")
            continue
        print("=" * 30, name, "%d 条" % len(c["msgs"]), c["msgs"][0]["t"][:16], "→", c["msgs"][-1]["t"][:16])
        hit = {k: [] for k in Q}
        for i, m in enumerate(c["msgs"]):
            t = (m["x"] or "").replace("\n", " ")
            if SKIP.match(t) or len(t) < 4:
                continue
            for k, rx in Q.items():
                if rx.search(t):
                    hit[k].append((i, m["who"], t))
                    break
        for k in Q:
            rows = hit[k]
            cust = [r for r in rows if r[1] == "c"]
            print("  【%s】命中 %d（客户 %d）" % (k, len(rows), len(cust)))
            for i, who, t in (cust[:3] if cust else rows[:2]):
                print("     %s [%3d] %s" % ("客" if who == "c" else "师", i, t[:88]))
        print()


if __name__ == "__main__":
    main()
