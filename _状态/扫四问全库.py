# -*- coding: utf-8 -*-
"""全库扫「已成交会话」的探需段，给定级探需 ①4问 扩案例用。

只做定位与打分，不做判定：
  - 四问命中看**客户原话**（老师话术十条会话八条一样，不能当证据）
  - 另外记客户话量、答复长度、会话总长，太短的会在页面上显得「不优秀」
输出：_状态/_四问候选.json（全量缓存）+ 控制台排名
用法：python _状态/扫四问全库.py [--scan]
      python _状态/扫四问全库.py --show 12   # 看前 12 名探需段原文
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

CACHE = os.path.join(HERE, "_状态", "_四问候选.json")

DEAL_SIG = ["入学必看", "拉班级群", "拉个班级群", "分宿舍", "付完截图", "宿舍"]

Q = {
    "训练经历": re.compile(
        r"(健身|练|撸铁|训练).{0,12}(\d+\s*年|\d+\s*个月|几年|半年|一两年|两年|三年)"
        r"|(\d+\s*年|\d+\s*个月|几年).{0,8}(健身|练|训练)"
        r"|自然健身|有.{0,4}基础|零基础|没基础|练过"),
    "做教练": re.compile(
        r"(想|要|打算|准备|考虑).{0,6}(做|当|成为|考).{0,4}(健身)?教练"
        r"|做教练|当教练|考教练|转行|入行|职业规划|从业"),
    "现状": re.compile(
        r"刚.{0,3}毕业|毕业(了|生|之)|在读|大[一二三四]|专升本|待业|离职|辞职|无业|上班|工作"),
    "线下": re.compile(
        r"线下|来(成都|长沙|广州|南京|杭州|郑州)|到校|校区|全日制|脱产|住宿|宿舍"),
}
SKIP = re.compile(
    r"^\s*(\[图片\]|\[表情\]|\[视频\]|\[语音\]|\[动画表情\]|\[文件\]"
    r"|\[暂不支持的消息\]|\[链接\]|\[位置\]|\[小程序\]|\[聊天记录\])\s*$")
# 老师的「问」——用来量老师主动提问的密度（判断是问出来的还是客户自己倒的）
ASK = re.compile(r"[？?]|吗|呢|呀|不|多少|多久|什么|哪个|怎么|为什么|还是")


def hdr():
    cfg = LB.discover()
    return cfg, {"apikey": cfg["anon_key"], "Authorization": "Bearer " + cfg["anon_key"]}


def get(table, params, page=1000):
    cfg, h = hdr()
    p = dict(params)
    p["limit"] = str(page)
    p["offset"] = "0"
    url = "%s/rest/v1/%s?%s" % (cfg["url"], table, urllib.parse.urlencode(p))
    return json.loads(LB._get(url, h).decode("utf-8"))


def deal_keys():
    keys = []
    for sig in DEAL_SIG:
        for x in get("tide_message_detail",
                     {"message_text": "ilike.*%s*" % sig, "select": "conversation_key"},
                     page=1000):
            k = x.get("conversation_key")
            if k and k not in keys:
                keys.append(k)
    return keys


def scan(key):
    msgs = get("tide_message_detail",
               {"conversation_key": "eq." + key,
                "select": "sender_role,message_at,message_text",
                "order": "message_at.asc"})
    if not msgs or len(msgs) < 30:
        return None
    # 成交信号必须在老师侧
    deal = ""
    for m in msgs:
        if m.get("sender_role") != "员工":
            continue
        t = m.get("message_text") or ""
        for sig in DEAL_SIG:
            if sig in t:
                deal = sig
                break
        if deal:
            break
    if not deal:
        return None

    head = msgs[:45]                    # 探需基本在前 45 条
    hit, first_i = {}, {}
    cust_n = cust_chars = 0
    staff_ask = 0
    for i, m in enumerate(head):
        t = (m.get("message_text") or "").replace("\n", " ").strip()
        if not t or SKIP.match(t) or len(t) < 2:
            continue
        if m.get("sender_role") == "员工":
            if ASK.search(t):
                staff_ask += 1
            continue
        cust_n += 1
        cust_chars += len(t)
        if len(t) < 3:
            continue
        for k, rx in Q.items():
            if k not in hit and rx.search(t):
                hit[k] = t[:120]
                first_i[k] = i
    return {
        "key": key, "n": len(msgs), "deal": deal,
        "start": (msgs[0].get("message_at") or "")[:16],
        "end": (msgs[-1].get("message_at") or "")[:16],
        "q": len(hit), "hit": hit, "at": first_i,
        "cust_n": cust_n, "cust_avg": round(cust_chars / max(cust_n, 1), 1),
        "staff_ask": staff_ask,
        "span": (max(first_i.values()) - min(first_i.values())) if first_i else 0,
    }


def score(r):
    """四问为主，客户话量与答复长度为辅——页面上一句话的客户看着就不像范本。"""
    s = r["q"] * 100
    s += min(r["cust_n"], 14) * 4
    s += min(r["cust_avg"], 30)
    s += 12 if r["n"] >= 80 else (6 if r["n"] >= 50 else 0)
    if r["span"] > 30:      # 四问拖太久不算一问一答里问出来的
        s -= 15
    return s


def dump(r, n_full=45):
    print("\n" + "=" * 78)
    print("%d/4 ｜%d 条｜客户 %d 句·均 %.1f 字｜老师提问 %d｜%s → %s｜%s｜key=%s"
          % (r["q"], r["n"], r["cust_n"], r["cust_avg"], r["staff_ask"],
             r["start"], r["end"], r["deal"], r["key"]))
    for k, t in r["hit"].items():
        print("   [%s @%s] %s" % (k, r["at"].get(k), t[:100]))


def main():
    a = sys.argv[1:]
    if "--show" in a:
        n = int(a[a.index("--show") + 1])
        data = json.load(open(CACHE, encoding="utf-8"))
        for r in data[:n]:
            dump(r)
        return

    keys = deal_keys()
    print("已成交候选会话 %d 个，开始扫…\n" % len(keys), flush=True)
    out = []
    for i, k in enumerate(keys, 1):
        try:
            r = scan(k)
        except Exception as e:
            print("  %d/%d 失败 %s: %s" % (i, len(keys), k[:10], e), flush=True)
            continue
        if r:
            out.append(r)
        if i % 20 == 0:
            print("  进度 %d/%d，已收 %d" % (i, len(keys), len(out)), flush=True)
    out.sort(key=lambda x: (-score(x), -x["n"]))
    json.dump(out, open(CACHE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("\n收 %d 个，缓存 %s\n" % (len(out), CACHE))
    print("%-4s %-4s %-6s %-6s %-6s %-6s %s" % ("名", "四问", "条数", "客户句", "均字数", "提问", "成交信号"))
    for i, r in enumerate(out[:30], 1):
        print("%-4d %-4s %-6d %-6d %-6.1f %-6d %s"
              % (i, "%d/4" % r["q"], r["n"], r["cust_n"], r["cust_avg"], r["staff_ask"], r["deal"]))


if __name__ == "__main__":
    main()
