# -*- coding: utf-8 -*-
"""打印某线索在各指标下的证据行（checks 明细）。"""
import sys, json
sys.path.insert(0, r"C:/Users/admin/Desktop/体德报告接通建联和价值传递案例展示/工具")
sys.stdout.reconfigure(encoding="utf-8")
import 鲁班取数 as LB

CLUE = sys.argv[1]
RUN = sys.argv[2] if len(sys.argv) > 2 else "20261130_091940"

rows = LB.q("tide_metric_evidence", {"run_id": "eq." + RUN}, page=1000)
hit = [r for r in rows if str((r.get("detail") or {}).get("crm_clue_id")) == str(CLUE)]
print("批次", RUN, "总", len(rows), "命中", len(hit))
for r in hit:
    d = r.get("detail") or {}
    print("=" * 60)
    print("指标", r.get("metric_id"), "| 结果", r.get("outcome"), "| 等级", d.get("intention_level"))
    print("客户", r.get("customer_name"), "| 老师", r.get("staff_name"), "| 会话", r.get("conversation_key"))
    print("问题类型", d.get("problem_types"))
    print("detail 全键:", list(d.keys()))
    print(json.dumps(d, ensure_ascii=False, indent=1)[:2500])
