# -*- coding: utf-8 -*-
"""定级核对两条（P24 / P25）的「要点版 / 完整版」数据与结构，单一来源。

为什么单独成文件：
  1. `改定级核对为聊天.py` 要按同一份句号生成要点版的气泡行 —— 两处各写一遍必然走偏；
  2. `加定级核对区.py` 重新装专区时也要把 #xfData 里的数据补回来 —— 否则切换按钮点了没反应。

数据：_状态/定级核对_原始会话.json（拉定级核对会话.py 产出，已转北京时间）。
产物：无（由调用方写入页面）。
"""
import io
import json
import os
import re

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(HERE, "_状态", "定级核对_原始会话.json")

# 一条卡：rows = 要点版放哪几句（原会话下标）；good = 四问落点那句；bad = 缺口那句；
# bands = [(插在第几句之前, 文案, 字色, 底色)]
CASES = {
    "23": {
        "src": "169769",
        "key": "@gzA",
        "cust": "客户",
        "head": "整段会话",
        "sub": "完整 28 条",
        "rows": [1, 2, 3, 4, 5, 6, 7, 8, 9, 12, 13, 14, 16, 18, 19, 21, 22, 23, 26],
        "good": [7, 9, 13, 16, 19],
        "bad": [12],
        "bands": [
            (6, "问 1 · 训练经历 ✓　客户自己报了缺口和数字，这一项已经成立", "#334155", "#F1F5F9"),
            (12, "问 3 · 想做教练 ✗　没问：客户说「想增肌」，老师问的是「练到 40 以上」，那是身材目标",
             "#B42318", "#FEF3F2"),
            (13, "问 4 · 能来线下 ✓　客户先说了一句「等毕业才可以去」——愿意来，时间在后", "#334155", "#F1F5F9"),
            (14, "问 2 · 在校 ✓　老师顺着反问了「现在在读大学呀」，两问两答", "#334155", "#F1F5F9"),
        ],
        "lab": {"11-30": ["11 月 30 日 · 线索交接", "系统通知：后续由另一位招生老师接手"]},
    },
    "24": {
        "src": "164120",
        "key": "@gzB",
        "cust": "客户",
        "head": "整段会话",
        "sub": "完整 531 条",
        "rows": [51, 52, 56, 57, 58, 59, 79, 83, 84, 86, 87, 88, 91, 93],
        "good": [52, 58, 79, 83, 84, 91, 93],
        "bad": [57],
        "bands": [
            (51, "问 1 · 训练经历 ✓　「确实是一年多吧」——客户自己认了年限，还发过训练照、聊过臂围",
             "#334155", "#F1F5F9"),
            (57, "问 4 · 能来线下 · 时间在后　「基本上最近是不可能」——大一在读，要在寒暑假；"
                 "11-11 那句「那我肯定要来学啊」是看照片时的玩笑", "#475569", "#F1F5F9"),
            (58, "问 2 · 在校 ✓　「我是大一新生」「幼教」，两项都是客户主动说的", "#334155", "#F1F5F9"),
            (83, "问 3 · 想做教练 ✓　客户先说「教练应该是个副业吧」，后面又补「我现在也在招人」"
                 "「想减肥增肌的可以找我」——老师全顺着聊过去了", "#0E9F6E", "#E6F9F1"),
        ],
        # 完整版按天翻，关键那天给个日头标题（xf-dayhd）
        "lab": {"10-28": ["10 月 28 日 · 定级当天", "四问落点全在这一天，前后的技术辩论略去不看"]},
    },
}

NAMES = (
    ("Handsome mess", "客户"),
    ("得鹿梦鱼", "客户"),
    ("体德智训-小威", "招生老师"),
    ("小威老师", "招生老师"),
    ("子渝老师", "招生老师"),
    ("李聪", "招生老师"),
    ("何小威", "招生老师"),
)

MEDIA = ("表情", "图片", "视频", "语音", "文件", "链接")

QUOTE = re.compile(r'^["“]([^"”]{0,40})[：:]\s*([\s\S]*?)["”]\s*-{3,}\s*([\s\S]*)$')


def _clean(s):
    """完整版不做截断（要撑得住「逐字原文」），只去撤回标记、还原引用回复、脱敏。"""
    s = (s or "").strip()
    if s.startswith("撤回的消息"):
        s = s.replace("撤回的消息", "", 1).strip()
    m = QUOTE.match(s)
    if m:
        q, r = m.group(2).strip(), m.group(3).strip()
        if len(q) > 40:
            q = q[:40] + "…"
        s = "↪ " + q + "\n" + r
    for a, b in NAMES:
        s = s.replace(a, b)
    return s


def _type(x):
    t = (x or "").strip()
    for k in MEDIA:
        if t == "[%s]" % k:
            return k
    return "文本"


def payload():
    """→ {"groups": {"23": {...}}, "good": {"@gz169769": {...}}}，喂 #xfData 用。"""
    d = json.load(io.open(DATA, encoding="utf-8"))
    groups, good = {}, {}
    for no, c in CASES.items():
        msgs = d[c["src"]]["msgs"]
        bands = {}
        for at, t, col, bg in c["bands"]:
            bands.setdefault(at, []).append(["band", "", t, col, bg])
        m, remap = [], {}
        for i, x in enumerate(msgs):
            for b in bands.get(i, []):
                m.append(b)
            remap[i] = len(m)
            m.append([x["who"], x["t"], _clean(x["x"]), _type(x["x"])])
        marks = [[remap[i], 2 if i in c["good"] else 1] for i in c["rows"]]
        marks.sort(key=lambda p: p[0])
        item = {"n": len(msgs), "m": m, "marks": {no: marks}}
        if c.get("lab"):
            item["lab"] = c["lab"]
        good[c["key"]] = item
        groups[no] = {"good": c["key"], "type": "定级核对"}
    return {"groups": groups, "good": good}


XF_OPEN = '<script type="application/json" id="xfData">'


def merge(html):
    """把两条塞进页面已有的 #xfData（先删旧键再加，保证连跑两次字节一致）。"""
    i = html.find(XF_OPEN)
    if i < 0:
        raise SystemExit("页面里没有 #xfData")
    i += len(XF_OPEN)
    j = html.index("</script>", i)
    d = json.loads(html[i:j])
    d.setdefault("groups", {})
    d.setdefault("good", {})

    fresh = payload()
    for no in CASES:
        d["groups"].pop(no, None)
    for k in [k for k in d["good"] if k.startswith("@gz")]:
        d["good"].pop(k)
    d["groups"].update(fresh["groups"])
    d["good"].update(fresh["good"])

    js = json.dumps(d, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return html[:i] + js + html[j:]


def apply(path):
    """写回页面（调用方负责备份与幂等校验）。"""
    p = io.open(path, encoding="utf-8").read()
    p2 = merge(p)
    if p2 != p:
        io.open(path, "w", encoding="utf-8", newline="\n").write(p2)
    return len(p), len(p2)


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    a, b = apply(os.path.join(HERE, "定级探需(可用于案例分享).html"))
    print("字节 %d → %d" % (a, b))
