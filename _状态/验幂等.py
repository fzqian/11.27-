# -*- coding: utf-8 -*-
"""检查 strip_old 是否幂等（重跑不涨字节），以及页面上有没有残留标记。"""
import importlib.util
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "工具"))
sys.stdout.reconfigure(encoding="utf-8")

spec = importlib.util.spec_from_file_location("inj", os.path.join(ROOT, "工具", "注入对照块.py"))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

for f in ["定级探需(可用于案例分享).html", "方案报价(可用于案例分享).html",
          "价值传递(可用于案例分享).html"]:
    p = io.open(os.path.join(ROOT, f), encoding="utf-8").read()
    q = m.strip_old(p)
    r = m.strip_old(q)
    print("%-28s %8d → %8d  幂等=%s  残留标记=%s"
          % (f, len(p.encode()), len(q.encode()), q == r, "xref-auto" in q))
