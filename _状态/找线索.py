# -*- coding: utf-8 -*-
"""按线索 id / 客户名 在全部批次里找证据行与整段会话。"""
import sys, json
sys.path.insert(0, r"C:/Users/admin/Desktop/体德报告接通建联和价值传递案例展示/工具")
sys.stdout.reconfigure(encoding="utf-8")
import 鲁班取数 as LB

CLUE = sys.argv[1] if len(sys.argv) > 1 else ""
NAME = sys.argv[2] if len(sys.argv) > 2 else ""


def find():
    cfg = LB.discover()
    runs = [cfg["report_run_id"], "20261202_195015", "20261130_091940", "20261129_071648"]
    for run in runs:
        rows = LB.q("tide_metric_evidence", {"run_id": "eq." + run}, page=1000)
        print("批次 %s 证据 %d 行" % (run, len(rows)), flush=True)
        for r in rows:
            d = r.get("detail") or {}
            if CLUE and str(d.get("crm_clue_id")) == str(CLUE):
                return run, r
            if NAME and NAME in (r.get("customer_name") or ""):
                return run, r
    return None, None


run, r = find()
if not r:
    print("没找到")
    raise SystemExit(0)
d = r.get("detail") or {}
print("批次", run)
print("客户", r.get("customer_name"), "| 老师", r.get("staff_name"),
      "| 会话", r.get("conversation_key"))
print("线索", d.get("crm_clue_id"), "| 等级", d.get("intention_level"),
      "| 结果", r.get("outcome"), "| 指标", r.get("metric_id"))
print("问题类型", d.get("problem_types"))
print("checks", json.dumps(d.get("checks"), ensure_ascii=False)[:600])
print("anchor", d.get("anchor_msgids"))
