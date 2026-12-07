# -*- coding: utf-8 -*-
"""把 Q_S4（方案报价）某个未达标项的候选会话，锚点附近的原文打出来，供挑对照组。

用法：
  python _状态/方案报价挑反例.py 场景        # 方案未挂客户场景
  python _状态/方案报价挑反例.py 报价        # 报价与班型证书未对应
  python _状态/方案报价挑反例.py 三步        # 未按选择→筛选→痛点顺序沟通
  python _状态/方案报价挑反例.py 场景 --only 164179
"""
import io
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "工具"))
sys.path.insert(0, os.path.join(HERE, "_状态"))
sys.stdout.reconfigure(encoding="utf-8")

import 鲁班取数 as LB          # noqa: E402
import 鲁班对照取数 as R       # noqa: E402

PROB = {
    "三步": "未按选择→筛选→痛点顺序沟通",
    "场景": "方案未挂客户场景",
    "报价": "报价与班型证书未对应",
}
# 前面几页已经用掉的线索，不再重复
USED = {"168889", "167139", "162476", "163327", "168975", "165234", "166669", "166889",
        "166325", "169213", "168584", "166938", "168200", "169118", "166976", "169316",
        "163896", "168210", "167157", "164590", "169289", "164913", "165503", "167830",
        "165630", "167735", "166579", "168610", "167774", "166691"}


def main():
    key = sys.argv[1] if len(sys.argv) > 1 else "场景"
    prob = PROB.get(key, key)
    only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else ""
    kws = sys.argv[sys.argv.index("--kw") + 1:] if "--kw" in sys.argv else []
    rows = LB.evidence("Q_S4", level="A")
    cand = []
    for r in rows:
        d = r.get("detail") or {}
        clue = str(d.get("crm_clue_id"))
        if prob not in (d.get("problem_types") or []):
            continue
        if clue in USED and not only:
            continue
        if only and clue != only:
            continue
        cand.append((r, d))

    # 单只命中这一项的先看（叙事干净），命中多项的排后面
    cand.sort(key=lambda x: (len(x[1].get("problem_types") or []), str(x[1].get("crm_clue_id"))))
    print("「%s」候选 %d 条（已排除前几页用过的 %d 个线索）\n" % (prob, len(cand), len(USED)))
    for r, d in cand[:8]:
        clue = d.get("crm_clue_id")
        anchors = d.get("anchor_msgids") or []
        print("=" * 78)
        print("线索%s ｜ %s × %s ｜ 命中：%s ｜ 锚点 %d 条"
              % (clue, r.get("staff_name"), r.get("customer_name"),
                 "、".join(d.get("problem_types") or []), len(anchors)))
        try:
            msgs = R.conv(r["conversation_key"])
        except Exception as e:
            print("  取会话失败：%s" % e)
            continue
        print("  整条会话 %d 条" % len(msgs))
        if kws:
            # 按关键词看：报价段往往和系统给的锚点不在一处，得自己找那几句
            import re as _re
            pat = _re.compile("|".join(kws))
            shown = set()
            for i, mm in enumerate(msgs):
                if not pat.search(mm.get("message_text") or ""):
                    continue
                a, b = max(0, i - 5), min(len(msgs), i + 6)
                if (a, b) in shown:
                    continue
                shown.add((a, b))
                print("  " + "-" * 60)
                for line in R.fmt(msgs[a:b], {msgs[i].get("msgid")}):
                    print("   " + line)
            continue
        win = R.window(msgs, anchors, before=5, after=8)
        for line in R.fmt(win, anchors):
            print("   " + line)


if __name__ == "__main__":
    main()
