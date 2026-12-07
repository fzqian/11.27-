# -*- coding: utf-8 -*-
"""按线索号打印整段会话（含结局），用于人工核反例。
用法：python _状态/看线索.py 164652 [关键字]
"""
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "工具"))
sys.path.insert(0, os.path.join(HERE, "_状态"))
sys.stdout.reconfigure(encoding="utf-8")

import 鲁班取数 as LB      # noqa: E402
import 鲁班对照取数 as R   # noqa: E402


def key_of(clue):
    cfg = LB.discover()
    rows = LB.q("tide_metric_evidence", {
        "run_id": "eq." + cfg["report_run_id"],
        "detail->>period_key": "eq.current",
    }, page=1000)
    for r in rows:
        if str((r.get("detail") or {}).get("crm_clue_id")) == str(clue):
            return r
    return None


def main():
    clue = sys.argv[1]
    r = key_of(clue)
    if not r:
        raise SystemExit("找不到线索 " + clue)
    print("老师:%s  客户:%s  会话:%s" % (r.get("staff_name"), r.get("customer_name"),
                                     r.get("conversation_key")))
    print("问题:", (r.get("detail") or {}).get("problem_types"),
          "| 等级:", (r.get("detail") or {}).get("intention_level"))
    ms = R.conv(r["conversation_key"])
    print("条数", len(ms))
    for i, m in enumerate(ms):
        who = "师" if m.get("sender_role") == "员工" else "客"
        print("[%d][%s] %s %s" % (i, who, (m.get("message_at") or "")[5:16],
                                  (m.get("message_text") or "").replace("\n", " ⏎ ")[:180]))


if __name__ == "__main__":
    main()
