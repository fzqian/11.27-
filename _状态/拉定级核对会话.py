# -*- coding: utf-8 -*-
"""取 169769 / 164120 两条线索的完整会话，转北京时间、脱敏，存成 JSON 供生成 HTML 用。"""
import io
import json
import os
import sys
import datetime

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "工具"))
sys.path.insert(0, os.path.join(HERE, "_状态"))
sys.stdout.reconfigure(encoding="utf-8")

import 鲁班对照取数 as R  # noqa: E402

CASE = {
    "169769": {"key": "091ba75414eb43a46b9e2741af245b79", "staff": "李聪", "cust": "Handsome mess"},
    "164120": {"key": "f8a6ebd51ff5c230e4204e96f0db8f83", "staff": "何小威", "cust": "得鹿梦鱼"},
}


def lt(s):
    if not s:
        return ""
    s = s.replace("Z", "+00:00")
    t = datetime.datetime.fromisoformat(s).astimezone(datetime.timezone(datetime.timedelta(hours=8)))
    return t.strftime("%m-%d %H:%M")


out = {}
for cid, c in CASE.items():
    ms = R.conv(c["key"])
    rows = []
    for m in ms:
        rows.append({
            "who": "s" if m.get("sender_role") == "员工" else "c",
            "t": lt(m.get("message_at")),
            "x": m.get("message_text") or "",
        })
    out[cid] = {"meta": c, "n": len(rows), "msgs": rows}
    print(cid, len(rows), rows[0]["t"], "→", rows[-1]["t"])

p = os.path.join(HERE, "_状态", "定级核对_原始会话.json")
io.open(p, "w", encoding="utf-8", newline="\n").write(json.dumps(out, ensure_ascii=False, indent=1))
print("写入", p)
