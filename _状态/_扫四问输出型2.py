# -*- coding: utf-8 -*-
"""在 cnt==1 的 170 条候选里，扫「老师输出型」：客户消息占比低 + 老师连发长。

只读接口，结果写 _状态/_四问输出型候选2.json。
"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "_状态"))
sys.path.insert(0, os.path.join(HERE, "工具"))
sys.stdout.reconfigure(encoding="utf-8")

import 鲁班对照取数 as RC  # noqa: E402

CAND = os.path.join(HERE, "_状态", "_四问少项候选.json")
OUT = os.path.join(HERE, "_状态", "_四问输出型候选2.json")


def clean(t):
    return (t or "").replace("\n", " ").strip()


def main():
    cand = [x for x in json.load(io.open(CAND, encoding="utf-8")) if x["cnt"] == 1]
    out = []
    for i, c in enumerate(cand):
        try:
            rows = RC.conv(c["key"])
        except Exception as e:
            print("ERR", c["clue"], e)
            continue
        if not rows:
            continue
        staff = [r for r in rows if r.get("sender_role") == "员工"]
        cust = [r for r in rows if r.get("sender_role") != "员工"]
        run = best = 0
        for r in rows:
            if r.get("sender_role") == "员工":
                run += 1
                best = max(best, run)
            else:
                run = 0
        s_len = sum(len(clean(r.get("message_text"))) for r in staff)
        c_len = sum(len(clean(r.get("message_text"))) for r in cust)
        d = {
            "clue": c["clue"], "key": c["key"], "cust": c["cust"], "staff": c["staff"],
            "date": c["date"], "level": c["level"], "hit": c["hit"],
            "n": len(rows), "n_staff": len(staff), "n_cust": len(cust),
            "staff_run": best, "s_len": s_len, "c_len": c_len,
            "c_ratio": round(len(cust) / max(1, len(rows)), 3),
        }
        out.append(d)
        if i % 20 == 0:
            print("...", i, flush=True)
    json.dump(out, io.open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("saved", len(out))


if __name__ == "__main__":
    main()
