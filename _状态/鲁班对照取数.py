# -*- coding: utf-8 -*-
"""从鲁班接口拉「待优化案例」的会话原文，供挑对照组用。

用法：
    python _状态/鲁班对照取数.py pick Q_S2 探需不足两问 3
    python _状态/鲁班对照取数.py show 169628            # 打印该线索完整会话

只读接口，不写任何文件（除了 _状态/临时/ 下的缓存）。
"""
import io
import json
import os
import sys
import urllib.parse

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "工具"))
sys.stdout.reconfigure(encoding="utf-8")

import 鲁班取数 as LB  # noqa: E402

CACHE = os.path.join(HERE, "_状态", "临时", "会话缓存")


def conv(key):
    """按 conversation_key 拉整条会话，按时间升序。"""
    os.makedirs(CACHE, exist_ok=True)
    p = os.path.join(CACHE, key + ".json")
    if os.path.exists(p):
        return json.load(io.open(p, encoding="utf-8"))
    rows = LB.q("tide_message_detail", {
        "conversation_key": "eq." + key,
        "order": "message_at.asc",
    }, page=1000)
    json.dump(rows, io.open(p, "w", encoding="utf-8"), ensure_ascii=False)
    return rows


def fmt(rows, marks=()):
    out = []
    for r in rows:
        who = "师" if r.get("sender_role") == "员工" else "客"
        t = r.get("message_at") or ""
        try:
            import datetime as _dt
            t = (_dt.datetime.fromisoformat(t.replace("Z", "+00:00"))
                 + _dt.timedelta(hours=8)).strftime("%m-%d %H:%M")
        except Exception:
            t = t[5:16].replace("T", " ")
        txt = (r.get("message_text") or "").replace("\n", " ⏎ ")
        if len(txt) > 220:
            txt = txt[:220] + "…"
        hit = " ★" if r.get("msgid") in marks else ""
        out.append("[%s] %s %s%s" % (t, who, txt, hit))
    return out


def window(rows, anchor_ids, before=6, after=10):
    idx = [i for i, r in enumerate(rows) if r.get("msgid") in set(anchor_ids)]
    if not idx:
        return rows[:before + after]
    s = max(0, min(idx) - before)
    e = min(len(rows), max(idx) + after + 1)
    return rows[s:e]


def main():
    a = sys.argv[1:]
    if not a:
        print(__doc__)
        return
    if a[0] == "pick":
        metric, prob, n = a[1], a[2], int(a[3]) if len(a) > 3 else 3
        rows = LB.evidence(metric, level="A")
        cand = [r for r in rows if (r.get("detail") or {}).get("problem_types") == [prob]]
        print("「%s」单一只命中此问题：%d 条（总 A 级 %d）" % (prob, len(cand), len(rows)))
        for r in cand[:n]:
            d = r["detail"]
            print("  %-8s %-6s %-12s 会话 %s 锚点 %d 条"
                  % (d.get("crm_clue_id"), r.get("staff_name"), r.get("customer_name"),
                     r.get("conversation_key")[:8], len(d.get("anchor_msgids") or [])))
        return

    if a[0] == "show":
        clue = a[1]
        metric = a[2] if len(a) > 2 else None
        rows = LB.evidence(metric, level="A,B")
        hit = next((r for r in rows if str((r.get("detail") or {}).get("crm_clue_id")) == clue), None)
        if not hit:
            print("没找到线索", clue)
            return
        d = hit["detail"]
        print("线索 %s | %s × %s | %s | 问题：%s"
              % (clue, hit.get("staff_name"), hit.get("customer_name"),
                 d.get("metric_id"), "、".join(d.get("problem_types") or [])))
        msgs = conv(hit["conversation_key"])
        print("整条会话 %d 条\n" % len(msgs))
        for line in fmt(msgs, d.get("anchor_msgids") or []):
            print(line)
        return

    if a[0] == "rank":
        score(int(a[3]) if len(a) > 3 else 10, a[1], a[2] if len(a) > 2 else None)
        return


# 入口放文件末尾（score 定义在下面）


def score(cand_limit=10, metric="Q_S2", prob=None):
    """按「文本可读度」给候选排序：文本条数多、语音条少的排前面。"""
    rows = LB.evidence(metric, level="A")
    if prob:
        rows = [r for r in rows if prob in ((r.get("detail") or {}).get("problem_types") or [])]
    out = []
    for r in rows:
        d = r.get("detail") or {}
        try:
            msgs = conv(r["conversation_key"])
        except Exception:
            continue
        text = [m for m in msgs if m.get("message_type") == "文本" and len((m.get("message_text") or "")) > 4]
        voice = [m for m in msgs if "转文字" in (m.get("message_text") or "")]
        out.append((len(text), len(voice), len(msgs), r, d))
    # 文本多、语音少
    out.sort(key=lambda x: (-(x[0] - x[1] * 1.5), x[1]))
    for text, voice, total, r, d in out[:cand_limit]:
        print("线索%-7s %-6s × %-12s | 总%3d 文本%3d 语音%2d | %s"
              % (d.get("crm_clue_id"), r.get("staff_name"), r.get("customer_name"),
                 total, text, voice, "、".join(d.get("problem_types") or [])))


if __name__ == "__main__":
    main()
