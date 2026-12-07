# -*- coding: utf-8 -*-
"""把杜先生（系统会话名 ZMBT）的 242 条原始会话整理成 `数据_接通全记录.json`。

为什么要这一步：
  接通建联那张对照卡只截了 10 月 7 日第一晚的 21 条，学员会以为「这么短就成交了」。
  全量 242 条、跨 32 天要原样铺在页面下方，让「客户自己回来交定金」这件事看得见。

数据来源：`02_过程文件/dialogs_W.json`（由导出表解析而来，逐字未改）
  - 只做三件事：按天分组、打码（姓名/手机号）、把三条长链接换成占位说明。
  - 其余一个字都不动；`源` 字段记着原始 xlsx 文件名，便于回查。

用法：
    python 准备接通全记录.py
"""
import collections
import datetime
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(HERE, "_归档", "02_过程文件", "dialogs_W.json")
OUT = os.path.join(HERE, "配置与数据", "数据_接通全记录.json")
CUST = "ZMBT"

# 每天一句「这一段在干什么」。文案按原文写，不评价。
DAY_META = {
    "2026-10-07": ("建联 → 讲证书",
                   "老师第一句把「我是谁 + 怎么叫你 + 从哪开始」一起给；客户在健身房，说「可以等晚点吗？8 点多」。"
                   "20:25 客户自己回来「现在可以了」，从「先了解证书」开始讲，讲了新国职、ACE、NASM。"),
    "2026-10-13": ("回访 → 校区与优惠",
                   "老师主动回访，问出客户在广西科技师范学院（来宾校区）、离成都 800 公里；"
                   "成都首期名额不能预留，改广州——可以预留，还能多申请 500 大学生优惠。客户：「这个定金我尽量在这个月发给你」。"),
    "2026-10-22": ("交定金 → 开课",
                   "客户 12:43 自己发「哥，在吗」；13:22 老师发对公收款码，13:24 到账。"
                   "当天开专属订单、开线上预习课（可以一直学到入学）、讲转介绍奖励。"),
    "2026-11-08": ("入学前 · 还在问训练",
                   "离交定金 17 天，客户回来问增肌要吃几倍碳水蛋白质；老师不套公式，只说「算盈余、吃干净、量看自己吸收」。"),
}

# 时间轴上要指出来的是哪几句（全局序号，0 起）
KEY = {
    4: "客户：可以等晚点吗？8 点多",
    9: "客户两小时后自己回来：现在可以了",
    115: "客户：我在广西科技师范学院，来宾校区",
    152: "客户：这个定金我尽量在这个月发给你",
    158: "客户：哥，在吗",
    162: "客户：定金直接发给你嘛",
    173: "老师：好的兄弟，收到了",
    189: "老师：这个线上课可以一直学到你入学为止",
}

WD = "一二三四五六日"
PHONE = re.compile(r"(?<!\d)(1[3-9]\d)\d{4}(\d{4})(?!\d)")


def mask(text):
    """只打两处：真名、手机号。其余不动。"""
    t = text.replace("杜林波", "杜先生")
    t = PHONE.sub(lambda m: m.group(1) + "****" + m.group(2), t)
    return t


def is_link(t):
    return t.strip().startswith("http")


def stamp(t):
    """「2026年10月7日 18:04」→「2026-10-07 18:04」，月日补零，和正文里的日期写法一致。"""
    m = re.match(r"(\d+)年(\d+)月(\d+)日\s*(\d+:\d+)", t)
    if not m:
        return t
    return "%s-%02d-%02d %s" % (m.group(1), int(m.group(2)), int(m.group(3)), m.group(4))


def main():
    if not os.path.exists(SRC):
        print("找不到 %s" % SRC)
        return 2
    dialogs = json.load(io.open(SRC, encoding="utf-8"))
    hit = [x for x in dialogs if x.get("cust") == CUST]
    if not hit:
        print("dialogs_W.json 里没有会话名 %s" % CUST)
        return 2
    d = hit[0]
    ms = d["msgs"]

    days = collections.OrderedDict()
    for i, m in enumerate(ms):
        dt = re.match(r"(\d+)年(\d+)月(\d+)日\s+(\d+:\d+)", m["t"])
        if not dt:
            raise SystemExit("时间格式看不懂：%r" % m["t"])
        date = "%s-%02d-%02d" % (dt.group(1), int(dt.group(2)), int(dt.group(3)))
        days.setdefault(date, []).append((i, dt.group(4), m))

    out_days = []
    for date, rows in days.items():
        title, note = DAY_META.get(date, ("", ""))
        dt = datetime.date.fromisoformat(date)
        cn = sum(1 for _, _, m in rows if m["who"] == "C")
        msgs = []
        for gi, hm, m in rows:
            txt = mask(m["x"] or "")
            item = {"w": "c" if m["who"] == "C" else "s", "t": hm, "x": txt}
            if is_link(txt):
                item["x"] = "〔链接〕%s" % re.sub(r"^https?://", "", txt).split("/")[0]
                item["lnk"] = 1
            if gi in KEY:
                item["k"] = 1
            msgs.append(item)
        out_days.append({
            "date": date,
            "md": "%d 月 %d 日" % (dt.month, dt.day),
            "wd": "周" + WD[dt.weekday()],
            "title": title,
            "note": note,
            "n": len(rows),
            "cn": cn,
            "open": date == "2026-10-07",
            "msgs": msgs,
        })

    cn_all = sum(1 for m in ms if m["who"] == "C")
    payload = {
        "meta": {
            "cust": "杜先生",
            "staff": "子渝老师",
            "n": len(ms),
            "cn": cn_all,
            "sn": len(ms) - cn_all,
            "start": stamp(d["start"]),
            "end": stamp(d["end"]),
            "src": d["src"],
        },
        "days": out_days,
    }
    io.open(OUT, "w", encoding="utf-8", newline="\n").write(
        json.dumps(payload, ensure_ascii=False, indent=1))
    print("%d 条 / %d 天 / 客户 %d 句 / 老师 %d 句 → %s"
          % (len(ms), len(out_days), cn_all, len(ms) - cn_all, os.path.basename(OUT)))
    for x in out_days:
        print("  %s %s %-14s %3d 条（客户 %2d）%s"
              % (x["md"], x["wd"], x["title"], x["n"], x["cn"], " · 默认展开" if x["open"] else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main() or 0)
