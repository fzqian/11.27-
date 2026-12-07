# -*- coding: utf-8 -*-
"""按 conversation_key 打印整段会话（UTC+8，带下标，供取句）。"""
import sys, json
sys.path.insert(0, r"C:/Users/admin/Desktop/体德报告接通建联和价值传递案例展示/工具")
sys.stdout.reconfigure(encoding="utf-8")
import 鲁班取数 as LB
import datetime

KEY = sys.argv[1]
cfg = LB.discover()
rows = LB.q("tide_message_detail", {"conversation_key": "eq." + KEY, "order": "message_at.asc"}, page=1000)
print("条数", len(rows))


def lt(s):
    if not s:
        return ""
    s = s.replace("Z", "+00:00")
    try:
        t = datetime.datetime.fromisoformat(s)
        t = t.astimezone(datetime.timezone(datetime.timedelta(hours=8)))
        return t.strftime("%m-%d %H:%M:%S")
    except Exception:
        return s[5:19]


for i, m in enumerate(rows):
    who = "师" if m.get("sender_role") in ("员工", "staff", "S") else "客"
    txt = (m.get("message_text") or "").replace("\n", " ⏎ ")
    print("[%02d][%s] %s | %s" % (i, who, lt(m.get("message_at")), txt))
