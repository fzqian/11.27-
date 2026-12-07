# -*- coding: utf-8 -*-
"""从 _四问少项候选.json 的 0 项候选里，筛「老师一直在自己讲、没问出四问」的会话。

只读接口 + 只写 _状态/ 下的分析结果，不动页面。
输出 _状态/_四问输出型候选.json，含每条的开场原文与统计。
"""
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "_状态"))
sys.path.insert(0, os.path.join(HERE, "工具"))
sys.stdout.reconfigure(encoding="utf-8")

import 鲁班对照取数 as RC  # noqa: E402

CAND = os.path.join(HERE, "_状态", "_四问少项候选.json")
OUT = os.path.join(HERE, "_状态", "_四问输出型候选.json")
USED = {167946, 164205, 162870}

# 四问关键词（客户嘴里出现才算）
KW = {
    "训练经历": ["练过", "健身", "撸铁", "训练", "打球", "体育", "运动员", "教练证"],
    "职业状态": ["上班", "工作", "在职", "辞职", "上学", "大学", "在读", "退伍", "待业", "打工", "高三", "毕业"],
    "想做教练": ["当教练", "做教练", "教练", "转行", "干这行"],
    "接受线下": ["线下", "到校", "过来", "实地", "校区", "外地", "过来学", "去学"],
}


def clean(t):
    return (t or "").replace("\n", " ").strip()


def main():
    cand = [x for x in json.load(io.open(CAND, encoding="utf-8"))
            if x["cnt"] == 0 and x["clue"] not in USED]
    out = []
    for c in cand:
        try:
            rows = RC.conv(c["key"])
        except Exception as e:
            print("ERR", c["clue"], e)
            continue
        if not rows:
            print("EMPTY", c["clue"])
            continue
        staff = [r for r in rows if r.get("sender_role") == "员工"]
        cust = [r for r in rows if r.get("sender_role") != "员工"]
        # 老师最长连续输出
        run = best = 0
        for r in rows:
            if r.get("sender_role") == "员工":
                run += 1
                best = max(best, run)
            else:
                run = 0
        # 老师输出总字数 / 客户总字数
        s_len = sum(len(clean(r.get("message_text"))) for r in staff)
        c_len = sum(len(clean(r.get("message_text"))) for r in cust)
        # 客户原话里的四问命中
        ctext = " ".join(clean(r.get("message_text")) for r in cust)
        hits = [k for k, ws in KW.items() if any(w in ctext for w in ws)]
        # 老师的第一条是不是直接开讲
        first_cust = next((i for i, r in enumerate(rows) if r.get("sender_role") != "员工"), None)
        out.append({
            "clue": c["clue"], "key": c["key"], "cust": c["cust"], "staff": c["staff"],
            "date": c["date"], "level": c["level"],
            "n": len(rows), "n_staff": len(staff), "n_cust": len(cust),
            "staff_run": best,
            "s_len": s_len, "c_len": c_len,
            "c_ratio": round(len(cust) / max(1, len(rows)), 2),
            "kw_hit": hits,
            "first_cust_idx": first_cust,
            "opening": [
                {"who": "师" if r.get("sender_role") == "员工" else "客",
                 "t": (r.get("message_at") or "")[5:16].replace("T", " "),
                 "txt": clean(r.get("message_text"))[:160]}
                for r in rows[:30]
            ],
        })
        print("OK", c["clue"], c["cust"], len(rows), "cust=%d" % len(cust),
              "run=%d" % best, "kw=%s" % ",".join(hits) or "-")
    json.dump(out, io.open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("saved", OUT, len(out))


if __name__ == "__main__":
    main()
