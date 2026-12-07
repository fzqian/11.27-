# -*- coding: utf-8 -*-
"""从 _四问候选.json 里挑「问得漂亮」的四问正例。

扫出来的 4/4 里混着三类不能用的：
  ① 客户照老师发的模板填表（「身高：178 体重：69 上学/工作：工作 训练基础：3个月」）
     —— 四问是客户自己填的，不是老师问的
  ② 客户明确说不做教练（「我不从业」「我只是想减肥塑形」）—— 目的这一问没成立
  ③ 客户整段黏贴课程文案（均字数 70+）—— 多半是转发的资料，不是对话

用法：
  python _状态/挑四问候选.py                 # 重新排名
  python _状态/挑四问候选.py --talk <key前8>  # 打印该会话前 50 条
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "工具"))
sys.stdout.reconfigure(encoding="utf-8")

import 鲁班取数 as LB  # noqa: E402

CACHE = os.path.join(HERE, "_状态", "_四问候选.json")

# 模板填报特征：字段名 + 冒号
FORM = re.compile(r"(身高|体重|年纪|年龄|学历|上学/工作|训练基础|运动基础|就业城市|预期薪资)\s*[:：]")
NO_COACH = re.compile(r"(不|没)(做|当|想当|从业|打算做).{0,6}教练|不做教练|不从业|只是.{0,4}(减肥|塑形|减脂)")


def get(table, params, page=1000):
    import urllib.parse
    cfg = LB.discover()
    h = {"apikey": cfg["anon_key"], "Authorization": "Bearer " + cfg["anon_key"]}
    p = dict(params)
    p["limit"] = str(page)
    p["offset"] = "0"
    url = "%s/rest/v1/%s?%s" % (cfg["url"], table, urllib.parse.urlencode(p))
    return json.loads(LB._get(url, h).decode("utf-8"))


def rescore(r):
    """在扫描分基础上，扣掉模板填报与「不做教练」。"""
    cust_text = " ".join((r.get("hit") or {}).values())
    s = r["q"] * 100 + min(r["cust_n"], 14) * 4 + min(r["cust_avg"], 30)
    s += 12 if r["n"] >= 80 else (6 if r["n"] >= 50 else 0)
    if r["span"] > 30:
        s -= 15
    if FORM.search(cust_text):
        s -= 260               # 填表型，四问不是问出来的
    if NO_COACH.search(cust_text):
        s -= 200               # 目的这一问不成立
    if r["cust_avg"] > 55:
        s -= 150               # 黏贴文案
    if r["staff_ask"] < 6:
        s -= 80                # 老师几乎没开口
    return s


def rank():
    data = json.load(open(CACHE, encoding="utf-8"))
    for r in data:
        r["score"] = rescore(r)
    data.sort(key=lambda x: -x["score"])
    print("%-4s %-5s %-6s %-6s %-6s %-6s %-9s %s"
          % ("名", "分", "四问", "条数", "客户句", "均字数", "提问", "成交信号"))
    for i, r in enumerate(data[:40], 1):
        print("%-4d %-5d %-6s %-6d %-6d %-6.1f %-9d %s  %s"
              % (i, r["score"], "%d/4" % r["q"], r["n"], r["cust_n"],
                 r["cust_avg"], r["staff_ask"], r["deal"], r["key"][:10]))
    return data


def talk(k):
    import urllib.parse
    cfg = LB.discover()
    h = {"apikey": cfg["anon_key"], "Authorization": "Bearer " + cfg["anon_key"]}
    p = {"conversation_key": "eq." + k,
         "select": "sender_role,message_at,message_text", "order": "message_at.asc",
         "limit": "60", "offset": "0"}
    url = "%s/rest/v1/tide_message_detail?%s" % (cfg["url"], urllib.parse.urlencode(p))
    msgs = json.loads(LB._get(url, h).decode("utf-8"))
    print("共取 %d 条  %s" % (len(msgs), k))
    for i, m in enumerate(msgs):
        t = (m.get("message_text") or "").replace("\n", " ")
        who = "客户" if m.get("sender_role") != "员工" else "老师"
        print("%3d %s %s" % (i, who, t[:150]))


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--talk" in a:
        key = a[a.index("--talk") + 1]
        data = json.load(open(CACHE, encoding="utf-8"))
        full = next((r["key"] for r in data if r["key"].startswith(key)), key)
        talk(full)
    else:
        rank()
