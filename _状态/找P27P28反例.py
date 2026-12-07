# -*- coding: utf-8 -*-
"""给 P27 / P28 找同画像的「待优化」反例。

P27 正例：银行在职，把时间定在明年 6 月（客户·深圳）
P28 正例：健身一年、在职、想考证转行（客户·在职转行）

反例要求：画像相近（在职 / 要等很久 / 想考证转行），但四问缺项多，且没有成交。
只读接口，不写页面。

用法：
    python _状态/找P27P28反例.py a 25      # A 组：在职 + 拖延到明年/年后
    python _状态/找P27P28反例.py b 25      # B 组：在职 + 想考证转行
"""
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "工具"))
sys.path.insert(0, os.path.join(HERE, "_状态"))
sys.stdout.reconfigure(encoding="utf-8")

import 鲁班取数 as LB        # noqa: E402
import 鲁班对照取数 as R     # noqa: E402
import 扫四问严判 as S4      # noqa: E402

# 画像 A：在职，但把时间推到很远（明年 / 年后 / 走不开）
A_C = re.compile(r"(在职|上班|工作|银行|单位|医院|学校|公务员|事业编|国企|考编|老师)"
                 r".{0,40}(明年|年后|过完年|下一年|走不开|没时间|没空|再等)"
                 r"|(明年|年后|过完年|下一年).{0,40}(再说|再来|再考虑|去|过来)")
A_C2 = re.compile(r"(明年|年后|过完年).{0,10}(\d+\s*月|\d+月份)|(\d+\s*月).{0,6}(才|再)(能|来|有空)")

# 画像 B：在职 + 想考证转行
B_C = re.compile(r"(考证|考个证|考教练|教练证|转行|入行|从业|换行)")
B_C2 = re.compile(r"(在职|上班|工作|现在在做|我是做)")

# 成交（严格信号，与页面口径一致）
DEAL = re.compile(r"入学必看|班级群|人脸识别|提前到校|分宿舍|报名成功|收款确认|付款截图|已缴费")


def cust(rows):
    return [r for r in rows if r.get("sender_role") != "员工"]


def q_hit(rows):
    """四问命中：只看客户嘴里出现过没有。"""
    out = {}
    for r in rows:
        if r.get("sender_role") == "员工":
            continue
        t = r.get("message_text") or ""
        if S4.SKIP.match(t) or S4.FORM.search(t):
            continue
        for k, rgx in S4.Q.items():
            if k in out:
                continue
            if rgx.search(t):
                out[k] = t[:50]
    return out


def main():
    grp = sys.argv[1] if len(sys.argv) > 1 else "a"
    limit = int(sys.argv[2]) if len(sys.argv) > 2 else 25

    cfg = LB.discover()
    ev = LB.q("tide_metric_evidence", {
        "run_id": "eq." + cfg["report_run_id"],
        "detail->>period_key": "eq.current",
        "outcome": "eq.未达标准",
        "order": "evidence_id.asc",
    }, page=1000)
    print("未达标 evidence", len(ev))

    seen, cands = set(), []
    for r in ev:
        k = r.get("conversation_key")
        if not k or k in seen:
            continue
        seen.add(k)
        pt = (r.get("problem_types") or "")
        lv = (r.get("intention_level") or "")
        cands.append((k, pt, lv))
    print("去重会话", len(cands))

    hits = []
    for n, (k, pt, lv) in enumerate(cands, 1):
        if n % 100 == 0:
            print("  ...已扫", n)
        try:
            rows = R.conv(k)
        except Exception as e:
            continue
        if not rows or len(rows) < 25:
            continue
        cs = cust(rows)
        if len(cs) < 8:
            continue
        q = q_hit(rows)
        if len(q) >= 3:
            continue                      # 四问够全的不要
        joined = "\n".join((m.get("message_text") or "") for m in cs)
        if DEAL.search(joined):
            continue                      # 成交了就不是「待优化」
        if grp == "a":
            if not (A_C.search(joined) or A_C2.search(joined)):
                continue
        else:
            if not (B_C.search(joined) and B_C2.search(joined)):
                continue
        hits.append((len(q), len(rows), len(cs), k, pt, lv, q))
        if len(hits) >= limit:
            break

    hits.sort(key=lambda x: (x[0], -x[2]))
    print("\n命中", len(hits), "个")
    for qn, n, cn, k, pt, lv, q in hits:
        print("\n%s  条数 %d / 客户 %d / 四问 %d %s / 级别 %s / %s"
              % (k[:10], n, cn, qn, ",".join(q.keys()), lv, pt))
        for name, t in q.items():
            print("    %s: %s" % (name, t.replace("\n", " ")))
    if hits:
        json.dump([h[3] for h in hits], io.open(
            os.path.join(HERE, "_状态", "_反例候选_%s.json" % grp), "w", encoding="utf-8"),
            ensure_ascii=False, indent=1)
        print("\n写入 _状态/_反例候选_%s.json" % grp)


if __name__ == "__main__":
    main()
