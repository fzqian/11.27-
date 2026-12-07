# -*- coding: utf-8 -*-
"""严判成交后重扫：只要老师发过「入学后才会发」的东西才算成交。

「宿舍介绍」咨询阶段就发，不能当成交证据 —— 上一轮就是被它骗了：
巩先生（程序员）、刘先生（郑州计算机）、一士多德、Neo 全都没成交。

严格信号：入学必看 / 班级群 / 人脸识别 / 提前到校 / 分宿舍 / 报名成功 / 系统收到
输出 _状态/_四问候选2.json（含前 60 条正文，省得反复请求）
"""
import json
import os
import re
import sys
import urllib.parse

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "工具"))
sys.stdout.reconfigure(encoding="utf-8")

import 鲁班取数 as LB  # noqa: E402

OUT = os.path.join(HERE, "_状态", "_四问候选2.json")

STRICT = ["入学必看", "班级群", "人脸识别", "提前到校", "分宿舍", "报名成功", "系统收到", "已缴费"]
STRICT_Q = ["入学必看", "班级群", "人脸识别", "提前到校", "分宿舍", "报名成功"]

Q = {
    "训练经历": re.compile(
        r"(健身|练|撸铁|训练).{0,12}(\d+\s*年|\d+\s*个月|几年|半年|一两年|两年|三年)"
        r"|(\d+\s*年|\d+\s*个月|几年).{0,8}(健身|练|训练)"
        r"|自然健身|有.{0,4}基础|零基础|没基础|练过|自己练"),
    "做教练": re.compile(
        r"(想|要|打算|准备|考虑).{0,6}(做|当|成为|考).{0,4}(健身)?教练"
        r"|做教练|当教练|考教练|转行|入行|从业|职业"),
    "现状": re.compile(
        r"刚.{0,3}毕业|毕业(了|生|之)|在读|大[一二三四]|专升本|待业|离职|辞职|无业|上班|工作"),
    "线下": re.compile(
        r"线下|来(成都|长沙|广州|南京|杭州|郑州)|到校|校区|全日制|脱产|住宿|宿舍"),
}
SKIP = re.compile(
    r"^\s*(\[图片\]|\[表情\]|\[视频\]|\[语音\]|\[动画表情\]|\[文件\]"
    r"|\[暂不支持的消息\]|\[链接\]|\[位置\]|\[小程序\]|\[聊天记录\])\s*$")
FORM = re.compile(r"(身高|体重|年纪|年龄|学历|上学/工作|训练基础|运动基础|就业城市|预期薪资)\s*[:：]")
NO_COACH = re.compile(r"(不|没)(做|当|想当|从业|打算做).{0,6}教练|不做教练|不从业|只是.{0,4}(减肥|塑形|减脂)")


def get(params):
    cfg = LB.discover()
    h = {"apikey": cfg["anon_key"], "Authorization": "Bearer " + cfg["anon_key"]}
    p = dict(params)
    p.setdefault("limit", "1000")
    p.setdefault("offset", "0")
    url = "%s/rest/v1/tide_message_detail?%s" % (cfg["url"], urllib.parse.urlencode(p))
    return json.loads(LB._get(url, h).decode("utf-8"))


def keys():
    ks = []
    for sig in STRICT_Q:
        for x in get({"message_text": "ilike.*%s*" % sig, "select": "conversation_key"}):
            k = x.get("conversation_key")
            if k and k not in ks:
                ks.append(k)
    return ks


def main():
    ks = keys()
    print("严格候选 %d 个" % len(ks), flush=True)
    out = []
    for i, k in enumerate(ks, 1):
        try:
            msgs = get({"conversation_key": "eq." + k,
                        "select": "sender_role,message_at,message_text",
                        "order": "message_at.asc"})
        except Exception as e:
            print("  失败", k[:8], e, flush=True)
            continue
        if not msgs or len(msgs) < 40:
            continue
        deal = ""
        for m in msgs:
            if m.get("sender_role") != "员工":
                continue
            t = m.get("message_text") or ""
            for sig in STRICT:
                if sig in t:
                    deal = sig
                    break
            if deal:
                break
        if not deal:      # 只有「宿舍」这种的不算成交
            continue

        head = msgs[:45]
        hit, at = {}, {}
        cust_n = cust_c = ask = 0
        for j, m in enumerate(head):
            t = (m.get("message_text") or "").replace("\n", " ").strip()
            if not t or SKIP.match(t) or len(t) < 2:
                continue
            if m.get("sender_role") == "员工":
                if re.search(r"[？?]", t):
                    ask += 1
                continue
            cust_n += 1
            cust_c += len(t)
            if len(t) < 3:
                continue
            for kk, rx in Q.items():
                if kk not in hit and rx.search(t):
                    hit[kk] = t[:120]
                    at[kk] = j
        out.append({
            "key": k, "n": len(msgs), "deal": deal,
            "start": (msgs[0].get("message_at") or "")[:16],
            "end": (msgs[-1].get("message_at") or "")[:16],
            "q": len(hit), "hit": hit, "at": at,
            "cust_n": cust_n, "cust_avg": round(cust_c / max(cust_n, 1), 1),
            "ask": ask,
            "span": (max(at.values()) - min(at.values())) if at else 0,
            "msgs": [[m.get("sender_role") == "员工", (m.get("message_at") or "")[:16],
                      (m.get("message_text") or "").replace("\n", " ")] for m in head],
        })
        if i % 20 == 0:
            print("  %d/%d 收 %d" % (i, len(ks), len(out)), flush=True)

    def sc(r):
        s = r["q"] * 100 + min(r["cust_n"], 14) * 4 + min(r["cust_avg"], 30)
        s += 12 if r["n"] >= 80 else (6 if r["n"] >= 50 else 0)
        if r["span"] > 30:
            s -= 15
        blob = " ".join(r["hit"].values())
        if FORM.search(blob):
            s -= 260
        if NO_COACH.search(blob):
            s -= 200
        if r["cust_avg"] > 55:
            s -= 150
        if r["ask"] < 6:
            s -= 80
        return s

    out.sort(key=lambda x: (-sc(x), -x["n"]))
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False)
    print("\n成交且四问>=3 的 %d 个，缓存 %s\n" % (len(out), OUT))
    print("%-4s %-5s %-6s %-6s %-6s %-6s %-5s %s" % ("名", "分", "四问", "条数", "客户句", "均字数", "提问", "信号"))
    for i, r in enumerate(out[:40], 1):
        print("%-4d %-5d %-6s %-6d %-6d %-6.1f %-5d %-8s %s"
              % (i, sc(r), "%d/4" % r["q"], r["n"], r["cust_n"], r["cust_avg"], r["ask"],
                 r["deal"], r["key"][:10]))


if __name__ == "__main__":
    main()
