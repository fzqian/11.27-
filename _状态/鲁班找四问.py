# -*- coding: utf-8 -*-
"""在鲁班库里找「四问齐全」且已成交的会话，给定级探需 ①4问 挑正例。

思路：成交库只有 8 条，覆盖太窄。鲁班里凡老师发过「入学必看 / 拉班级群 / 分宿舍」
的就是已成交线索，从这些会话里反向找探需段。

判定只看**客户原话**（老师话术十条会话八条一样，不能当证据）。
用法：python _状态/鲁班找四问.py [数量]
"""
import re
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "工具"))
sys.stdout.reconfigure(encoding="utf-8")

import 鲁班取数 as LB  # noqa: E402

DEAL_SIG = ["入学必看", "拉班级群", "拉个班级群", "分宿舍", "体检", "付完截图"]
Q = {
    "训练经历": re.compile(r"(健身|练|撸铁).{0,10}(\d+\s*年|\d+\s*个月|几年|半年)|(\d+\s*年|\d+\s*个月|几年).{0,8}(健身|练)"),
    "做教练": re.compile(r"(做|当|成为|考).{0,3}(健身)?教练|转行|入行|职业"),
    "现状": re.compile(r"刚.{0,3}毕业|毕业(了|生)?|在读|大[一二三四]|专升本|待业|离职|辞职|无业|上班|工作"),
    "线下": re.compile(r"线下|来(成都|长沙|广州|南京)|到校|校区|住宿|宿舍"),
}
SKIP = re.compile(r"^\s*(\[图片\]|\[表情\]|\[视频\]|\[语音\]|\[动画表情\]|\[文件\]|\[暂不支持的消息\]|\[链接\]|\[位置\]|\[小程序\])\s*$")


def rows(params):
    return LB.q("tide_message_detail", params)


def deal_keys(n=40):
    keys = []
    for sig in DEAL_SIG:
        r = rows({"message_text": "ilike.*%s*" % sig,
                  "select": "conversation_key",
                  "limit": "600"})
        for x in r:
            k = x["conversation_key"]
            if k and k not in keys:
                keys.append(k)
        if len(keys) >= n:
            break
    return keys


def scan(key):
    msgs = rows({"conversation_key": "eq." + key,
                 "select": "sender_role,message_at,message_text",
                 "order": "message_at.asc"})
    if not msgs or len(msgs) < 40:
        return None
    hit = {}
    for i, m in enumerate(msgs):
        if m.get("sender_role") == "员工":
            continue          # 只看客户原话
        t = (m.get("message_text") or "").replace("\n", " ").strip()
        if not t or SKIP.match(t) or len(t) < 4:
            continue
        for k, rx in Q.items():
            if k not in hit and rx.search(t):
                hit[k] = (i, t)
    deal = ""
    for m in msgs:
        if m.get("sender_role") == "员工":
            t = (m.get("message_text") or "")
            for sig in DEAL_SIG:
                if sig in t:
                    deal = sig
                    break
        if deal:
            break
    return {"key": key, "n": len(msgs), "hit": hit, "deal": deal,
            "start": (msgs[0].get("message_at") or "")[:16],
            "end": (msgs[-1].get("message_at") or "")[:16]}


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 25
    keys = deal_keys(n)
    print("候选会话 %d 个\n" % len(keys))
    out = []
    for i, k in enumerate(keys, 1):
        try:
            r = scan(k)
        except Exception as e:
            print("  %d/%d 失败 %s" % (i, len(keys), e))
            continue
        if not r or not r["deal"]:
            continue
        score = len(r["hit"])
        out.append((score, r))
        print("  %d/%d %s 四问 %d/4 %s" % (i, len(keys), k[:12], score, r["deal"]), flush=True)
    out.sort(key=lambda x: -x[0])
    print("\n" + "=" * 60)
    for score, r in out[:8]:
        print("\n--- %d/4 ｜ %d 条 ｜ %s → %s ｜ %s ｜ key=%s"
              % (score, r["n"], r["start"], r["end"], r["deal"], r["key"]))
        for k, (i, t) in r["hit"].items():
            print("   %s [%3d] %s" % (k, i, t[:80]))


if __name__ == "__main__":
    main()
