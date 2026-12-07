# -*- coding: utf-8 -*-
"""在成交池里严判四问（①4 问），只留客户亲口说出来的。

对上一版的修正：
  · 排除「问了健身几年的朋友」这类转述（主语不是客户自己）
  · 排除「如果/要是」假设句
  · 排除老教练复课（「我之前做过教练」）—— 他们不需要四问
  · 第 4 问接受「老师问线下 → 客户肯定答」，但要求答句短而肯定

用法：python _状态/挑四问成交案例2.py [--show N]
输出：_状态/_四问成交候选2.json
"""
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding="utf-8")
POOL = os.path.join(HERE, "_状态", "_成交池.json")
OUT = os.path.join(HERE, "_状态", "_四问成交候选2.json")

SKIP = re.compile(r"^(\[图片\]|\[表情\]|\[视频\]|\[语音\]|\[动画表情\]|\[文件\]"
                  r"|\[暂不支持的消息\]|\[链接\]|\[位置\]|\[小程序\]|\[聊天记录\])$")

# 转述 / 假设 / 否定 —— 命中这些就不算客户自己的情况
NOT_SELF = re.compile(r"(问|听|朋友|别人|同事|他们|有人说).{0,12}(健身|练|教练)")
HYPOTH = re.compile(r"(如果|要是|假如|万一).{0,10}(我|咱)")
NO_COACH = re.compile(r"(不|没)(想|打算|准备|要)?(做|当|干|从业).{0,6}教练|只是.{0,4}(减肥|塑形|减脂|锻炼)")
RE_LEARN = re.compile(r"(之前|以前|原来).{0,6}(做过|当过|干过|是).{0,4}教练|本身就是教练|教练.{0,3}\d+\s*年")

Q = {
    "训练经历": re.compile(
        r"(我|自己)[^。！？]{0,10}(练|健身|撸铁|训练)[^。！？]{0,10}(\d+\s*(?:年|个月)|半年|几年|一年多|两年|三年|四年|五年|多年)"
        r"|(\d+\s*(?:年|个月)|半年|几年|一两年)[^。！？]{0,6}(健身|练|训练)"
        r"|零基础|没什么基础|没有基础|有点基础|有基础|练过|自然健身|断断续续"
        r"|一直(在)?练|平时(有)?练|健身爱好者|打篮球|体育生"),
    "职业状态": re.compile(
        r"刚毕业|毕业了|今年毕业|毕业生|在读|大[一二三四]|专升本|研究生|待业|无业|失业"
        r"|辞(职|了职)|离职|裸辞|我在[^。！？]{0,10}(上班|工作|做)"
        r"|(我|本人)(是|做|干)(销售|运营|设计|工程|老师|医生|护士|电商|餐饮|美发|司机|会计|程序员|客服|店长|老板|保安|教练)"
        r"|上班族|打工人|自由职业|个体|开店|跑外卖|送快递|工地|厂里|部队|退伍|当兵"),
    "想做教练": re.compile(
        r"(想|要|打算|准备|考虑|计划|希望|决定)[^。！？]{0,10}(做|当|成为|考|干|入)[^。！？]{0,6}(健身)?教练"
        r"|做教练|当教练|考教练|教练证|转行|入行|从业|往教练|教练方向|职业规划"),
    "接受线下": re.compile(
        r"能(来|到|过去)|可以(来|到|过去)|会(来|过去)|准备(来|过去)|打算(来|过去)|想(来|过去)"
        r"|去(成都|长沙|广州|南京|杭州|郑州|重庆|武汉|西安)|来(成都|长沙|广州|南京|杭州|郑州)"
        r"|线下(学|上课|培训)|全日制|脱产|住校|到校|过来学|辞(职|了职)[^。！？]{0,8}(来|学|过去)"
        r"|(下个?月|月底|年后|明年|过完年)[^。！？]{0,8}(来|过去|到|学)"),
}
ASK_OFFLINE = re.compile(r"(能|可以|方便).{0,8}(来|到|过来)|线下|脱产|全日制|住校|什么时候(能)?来|时间上|几月(能)?来")
YES = re.compile(r"^(能|可以|行|是的|对|嗯|好|嗯嗯|没问题|OK|ok|可以的|能来|能过去|没问题啊|对的|当然|肯定)[。.!！~啊呀的]*$")


def judge(rows):
    hit, notes = {}, []
    n = len(rows)
    head = min(n, 140)
    for i in range(head):
        role, at, t = rows[i]
        if not t or SKIP.match(t) or len(t) < 3:
            continue
        if i < 12 and role == "员工" and RE_LEARN.search(t):
            notes.append("老教练复课?")
        if role == "员工":
            if "接受线下" not in hit and ASK_OFFLINE.search(t):
                for j in range(i + 1, min(i + 6, n)):
                    r2, a2, t2 = rows[j]
                    if r2 == "员工" or not t2:
                        continue
                    if YES.match(t2):
                        hit["接受线下"] = {"i": j, "who": "客户(答老师)", "ask": t[:40], "text": t2[:30]}
                        break
            continue
        for k, rx in Q.items():
            if k in hit:
                continue
            if k != "接受线下" and NOT_SELF.search(t):
                continue
            if HYPOTH.search(t) and k != "训练经历":
                continue
            if k == "想做教练" and NO_COACH.search(t):
                continue
            if rx.search(t):
                hit[k] = {"i": i, "who": "客户", "text": t[:100]}
    return hit, notes


def main():
    pool = json.load(io.open(POOL, encoding="utf-8"))
    msgs = pool["msgs"]
    res = []
    for k in pool["keys"]:
        rows = msgs.get(k) or []
        if len(rows) < 25:
            continue
        hit, notes = judge(rows)
        cust = [r for r in rows if r[0] != "员工" and r[2] and not SKIP.match(r[2])]
        avg = sum(len(r[2]) for r in cust) / max(len(cust), 1)
        res.append({
            "key": k, "n": len(rows), "q": len(hit), "hit": hit, "notes": notes,
            "cust_n": len(cust), "cust_avg": round(avg, 1),
            "start": rows[0][1][:16], "end": rows[-1][1][:16],
        })
    res.sort(key=lambda r: (-r["q"], -min(r["cust_n"], 25), -min(r["cust_avg"], 20)))
    json.dump(res, io.open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    full = [r for r in res if r["q"] == 4]
    print("池 %d 个会话，4/4 的 %d 个，3/4 的 %d 个\n" % (
        len(res), len(full), sum(1 for r in res if r["q"] == 3)))
    print("%-12s %-4s %-5s %-4s %-5s %-18s %s" % ("key", "四问", "条数", "客户", "均字", "起始", "备注"))
    for r in full[:40]:
        print("%-12s 4/4  %-5d %-4d %-5s %-18s %s" % (
            r["key"][:10], r["n"], r["cust_n"], r["cust_avg"], r["start"], ",".join(r["notes"])))


if __name__ == "__main__":
    main()
