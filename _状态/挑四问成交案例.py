# -*- coding: utf-8 -*-
"""从「全款成交」会话里挑四问（①4 问）全中的优秀案例。

判据刻意从严，宁可少不可错：
  · 四问只看**客户原话**（老师话术十条会话八条一样，不能当证据）
  · 第 4 问「接受线下」允许「老师问 → 客户答」，但客户答的必须是肯定词
  · 成交看 is_full_paid，不看「宿舍」这类咨询阶段就会发的词

用法：python _状态/挑四问成交案例.py [--top 10] [--talk <key前8>]
输出：_状态/_四问成交候选.json + 控制台排名
"""
import io
import json
import os
import re
import sys
import urllib.parse

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "工具"))
sys.stdout.reconfigure(encoding="utf-8")

import 鲁班取数 as LB  # noqa: E402

CFG = LB.discover()
HDR = {"apikey": CFG["anon_key"], "Authorization": "Bearer " + CFG["anon_key"]}
OUT = os.path.join(HERE, "_状态", "_四问成交候选.json")
NAMES = os.path.join(HERE, "_状态", "_成交名单.json")

SKIP = re.compile(r"^\s*(\[图片\]|\[表情\]|\[视频\]|\[语音\]|\[动画表情\]|\[文件\]"
                  r"|\[暂不支持的消息\]|\[链接\]|\[位置\]|\[小程序\]|\[聊天记录\])\s*$")

# ── 四问判据：客户原话 ──────────────────────────────────────────────
Q = {
    "训练经历": re.compile(
        r"(练|健身|撸铁|训练)[^。，,.！!？?]{0,12}?(\d+\s*(?:年|个月)|半年|几年|一年多?|两年|三年|四年|五年|多年)"
        r"|(\d+\s*(?:年|个月)|半年|几年)[^。，,.！!？?]{0,8}?(健身|练|训练)"
        r"|零基础|没(有)?基础|有(点|些)?基础|练过|自然健身|一直在练|断断续续"),
    "职业状态": re.compile(
        r"刚毕业|毕业了|毕业生|在读|大[一二三四]|专升本|研究生|待业|离职|辞职|无业|失业"
        r"|我在.{0,10}(上班|工作|做)|上班|工作|职业是|我是做"
        r"|(做|干)(销售|运营|设计|工程|老师|医生|护士|电商|餐饮|美发|健身教练|司机|会计|程序员|客服|店长|老板)"),
    "想做教练": re.compile(
        r"(想|要|打算|准备|考虑|计划|希望)[^。，,.！!？?]{0,8}?(做|当|成为|考|干)[^。，,.！!？?]{0,4}?(健身)?教练"
        r"|做教练|当教练|考教练|教练证|转行|入行|从业|职业规划|往教练"),
    "接受线下": re.compile(
        r"能(来|到|过去)|可以(来|到|过去)|会(来|过去)|准备(来|过去)|打算(来|过去)"
        r"|去(成都|长沙|广州|南京|杭州|郑州|重庆|武汉|西安)|来(成都|长沙|广州|南京|杭州|郑州)"
        r"|线下(学|上课|培训)|全日制|脱产|住校|到校|过来学|辞(职|了职).{0,6}(来|学)"
        r"|(下个?月|月底|年后|明年).{0,8}(来|过去|到)"),
}
# 老师问「线下」的问句，用来配客户的肯定回答
ASK_OFFLINE = re.compile(r"(能|可以|方便).{0,6}(来|到|过来)|线下|脱产|全日制|住校|什么时候(能)?来|时间上")
YES = re.compile(r"^(能|可以|行|是的|对|嗯|好|没问题|OK|ok|可以的|能来|能过去|没问题啊)[。.!！~]*$")

DEAL_STRONG = ["入学必看", "拉班级群", "拉个班级群", "报名成功", "系统收到", "人脸识别",
               "提前到校", "付款截图", "扫这个码", "分班", "已入学"]


def page_all(table, params, size=1000, cap=200000):
    out, off = [], 0
    while True:
        q = dict(params)
        q["limit"] = str(size)
        q["offset"] = str(off)
        url = "%s/rest/v1/%s?%s" % (CFG["url"], table, urllib.parse.urlencode(q))
        d = json.loads(LB._get(url, HDR).decode("utf-8"))
        out += d
        if len(d) < size:
            break
        off += size
        if off > cap:
            break
    return out


def msgs_of(key):
    return page_all("tide_message_detail",
                    {"conversation_key": "eq." + key,
                     "select": "sender_role,message_at,message_text",
                     "order": "message_at.asc"})


def judge(msgs):
    """返回 {四项: 命中句}，第 4 问支持「老师问 + 客户肯定答」。"""
    hit = {}
    n = len(msgs)
    # 探需基本在前 60 条，但接受线下可能发生在中间
    limit_i = min(n, 120)
    for i in range(limit_i):
        m = msgs[i]
        t = (m.get("message_text") or "").replace("\n", " ").strip()
        if not t or SKIP.match(t) or len(t) < 2:
            continue
        if m.get("sender_role") != "员工":
            for k, rx in Q.items():
                if k not in hit and rx.search(t):
                    hit[k] = {"i": i, "who": "客户", "text": t[:90]}
        else:
            # 老师问线下，客户下一两句答「能/可以」
            if "接受线下" not in hit and ASK_OFFLINE.search(t):
                for j in range(i + 1, min(i + 5, n)):
                    m2 = msgs[j]
                    if m2.get("sender_role") == "员工":
                        continue
                    t2 = (m2.get("message_text") or "").strip()
                    if YES.match(t2):
                        hit["接受线下"] = {"i": j, "who": "客户(答)", "text": "%s → %s" % (t[:40], t2[:20])}
                        break
    return hit


def deal_evidence(msgs):
    for m in msgs:
        if m.get("sender_role") != "员工":
            continue
        t = m.get("message_text") or ""
        for s in DEAL_STRONG:
            if s in t:
                return s, t[:50]
    return "", ""


def main():
    paid = json.load(io.open(NAMES, encoding="utf-8"))["paid"]
    print("全款成交会话 %d 个，逐个判四问…" % len(paid))
    res = []
    for idx, key in enumerate(paid, 1):
        msgs = msgs_of(key)
        if not msgs or len(msgs) < 25:
            continue
        hit = judge(msgs)
        sig, sigtxt = deal_evidence(msgs)
        cust_msgs = [m for m in msgs if m.get("sender_role") != "员工"
                     and (m.get("message_text") or "").strip()
                     and not SKIP.match((m.get("message_text") or "").strip())]
        avg = sum(len((m.get("message_text") or "").strip()) for m in cust_msgs) / max(len(cust_msgs), 1)
        res.append({
            "key": key, "n": len(msgs), "q": len(hit), "hit": hit,
            "deal": sig, "deal_txt": sigtxt,
            "cust_n": len(cust_msgs), "cust_avg": round(avg, 1),
            "start": (msgs[0].get("message_at") or "")[:16],
            "end": (msgs[-1].get("message_at") or "")[:16],
        })
        if idx % 10 == 0:
            print("  …%d/%d" % (idx, len(paid)))

    res.sort(key=lambda r: (-r["q"], -min(r["cust_n"], 20), -min(r["cust_avg"], 25)))
    json.dump(res, io.open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    print("\n%-4s %-3s %-5s %-4s %-5s %-6s %s" % ("序", "四问", "条数", "客户", "均字", "成交", "起始"))
    for i, r in enumerate(res[:25], 1):
        print("%-4d %d/4  %-5d %-4d %-5s %-6s %s" % (
            i, r["q"], r["n"], r["cust_n"], r["cust_avg"], r["deal"] or "-", r["start"]))
    print("\n4/4 的 %d 个，已写 %s" % (sum(1 for r in res if r["q"] == 4), OUT))


def show(prefix):
    res = json.load(io.open(OUT, encoding="utf-8"))
    r = next((x for x in res if x["key"].startswith(prefix)), None)
    if not r:
        print("找不到", prefix)
        return
    print("key=%s  %d 条  %d/4  成交:%s" % (r["key"], r["n"], r["q"], r["deal"]))
    for k, v in r["hit"].items():
        print("  [%s] %s：%s" % (v["who"], k, v["text"]))
    print("-" * 70)
    for m in msgs_of(r["key"]):
        t = (m.get("message_text") or "").replace("\n", " ").strip()
        if not t:
            continue
        print("%s %s %s" % ((m.get("message_at") or "")[:16],
                            "老师" if m.get("sender_role") == "员工" else "客户", t[:110]))


if __name__ == "__main__":
    if "--talk" in sys.argv:
        show(sys.argv[sys.argv.index("--talk") + 1])
    else:
        main()
