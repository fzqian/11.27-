# -*- coding: utf-8 -*-
"""检查对照配置里有没有漏出去的真名 / 手机号 / 微信昵称。

要点版的原文是我们挑过的，但仍要过一遍：只要页面上出现真名或手机号，
老师一眼就会拿去搜人，整个案例的可信度就没了。

用法：python _状态/查泄露.py                 # 查方案报价
      python _状态/查泄露.py 定级探需
"""
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "_状态"))
sys.stdout.reconfigure(encoding="utf-8")

import 姓名脱敏_完整版 as MASK  # noqa: E402

CFGS = {
    "方案报价": "配置_方案报价对照.json",
    "定级探需": "配置_定级探需对照.json",
}
# 这些是化名，出现是正常的
OK = re.compile(r"李女士|刘先生|王先生|周先生|陈女士|赵先生|何先生|梁先生|曲先生|艾先生|凌先生|曾先生")
PHONE = re.compile(r"1[3-9]\d{9}")
WX = re.compile(r"[老]\w{1,3}盖了|神梦|波波|李雅雯|劉錫元|刘锡元|佳鑫|靖益|小高|金晖|pocky|Nuts|七顿")


def main():
    which = sys.argv[1] if len(sys.argv) > 1 else "方案报价"
    p = os.path.join(HERE, "配置与数据", CFGS[which])
    d = json.load(io.open(p, encoding="utf-8"))
    hits = 0
    for c in d["cases"]:
        for side, key in (("bad", "bad"), ("good", "good")):
            for m in c[key]["msgs"]:
                t = m["x"]
                if PHONE.search(t) or (WX.search(t) and not OK.search(t)):
                    print("! %s 组%s %s：%s" % (side, c["no"], m.get("who"), t[:70]))
                    hits += 1
                masked = MASK.mask(t)
                if masked != t:
                    print("~ 组%s %s 会被脱敏改掉：%s" % (c["no"], side, t[:60]))
                    print("        → %s" % masked[:60])
                    hits += 1
    print("\n%s：%d 处需要处理" % (which, hits))


if __name__ == "__main__":
    main()
