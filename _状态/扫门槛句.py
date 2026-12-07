# -*- coding: utf-8 -*-
"""扫全库：客户主动递出门槛/顾虑的句子，以及老师紧接的回应。

目的：判断「动机与顾虑」这个要点到底有没有可对比的素材，
以及对比点应该切在「客户递顾虑 → 老师怎么接」而不是「老师问没问」。
"""
import glob
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
import openpyxl  # noqa: E402

DIRS = [r"C:\Users\admin\Desktop\成交 优秀案例聊天记录",
        r"C:\Users\admin\Desktop\邓老师成交聊天记录"]

# 客户侧门槛信号：四类
SIG = {
    "钱": r"(学费|贵|存款|钱不够|没那么多钱|分期|贷款|花呗|借|工资|攒| budget)",
    "时间": r"(请假|辞职|离职|在职|上班|几月|什么时候能来|排期|下个月|年后|过完年|时间上|腾不出)",
    "人": r"(家里|家人|爸妈|父母|我妈|我爸|老婆|老公|男朋友|女朋友|对象|商量|同意|支持)",
    "信心": r"(怕|担心|能不能学会|学不会|找不到工作|就业|年纪|年龄|基础差|坚持不下来|零基础)",
}
R = {k: re.compile(v) for k, v in SIG.items()}


def load(path):
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    ws = wb[wb.sheetnames[0]]
    rows = list(ws.iter_rows(values_only=True))
    if not rows:
        return None
    head = list(rows[0])
    try:
        ci = {n: head.index(n) for n in
              ("发送人", "发送人身份", "会话内容", "接收人身份", "发送时间")}
    except ValueError:
        return None
    msgs = []
    for r in rows[1:]:
        if not r[ci["会话内容"]]:
            continue
        role = "s" if str(r[ci["发送人身份"]] or "").strip() == "员工" else "c"
        msgs.append({
            "who": role,
            "name": str(r[ci["发送人"]] or ""),
            "t": str(r[ci["发送时间"]] or "")[:19],
            "x": str(r[ci["会话内容"]] or "").strip(),
        })
    msgs.reverse()          # 表内新→旧
    msgs.sort(key=lambda m: m["t"])
    return msgs


files = []
for d in DIRS:
    files += glob.glob(os.path.join(d, "*.xlsx"))

tot_c = 0
hits = []          # (file, 类别, 客户句, 老师接下来3句)
for f in files:
    msgs = load(f)
    if not msgs:
        continue
    tot_c += sum(1 for m in msgs if m["who"] == "c")
    for i, m in enumerate(msgs):
        if m["who"] != "c" or len(m["x"]) < 4:
            continue
        kinds = [k for k, r in R.items() if r.search(m["x"])]
        if not kinds:
            continue
        nxt = [x for x in msgs[i + 1:i + 6] if x["who"] == "s"][:2]
        hits.append({
            "f": os.path.basename(f),
            "k": kinds,
            "c": m["x"][:120],
            "s": [x["x"][:120] for x in nxt],
        })

print(f"会话文件 {len(files)} 个，客户消息 {tot_c} 条，命中顾废话 {len(hits)} 条")
from collections import Counter
cnt = Counter()
for h in hits:
    for k in h["k"]:
        cnt[k] += 1
print("分类命中：", dict(cnt))

# 老师第一反应是不是「追问」：含问号 / 问金额 / 问时间点 / 问是谁
ASK = re.compile(r"[?？]|多少|哪个|什么时候|谁|多久|几千|几万|怎么想|具体")
n_ask = sum(1 for h in hits if h["s"] and ASK.search(h["s"][0]))
n_none = sum(1 for h in hits if not h["s"])
print(f"老师下一句在追问：{n_ask} / 前提句：{len(hits) - n_none}（无回复 {n_none}）")
print()
for h in hits[:0]:
    pass

# 输出样例：每类 6 条
seen = set()
for k in ("钱", "时间", "人", "信心"):
    print(f"\n===== {k} =====")
    n = 0
    for h in hits:
        if k not in h["k"] or h["c"] in seen:
            continue
        seen.add(h["c"])
        print(f"[{h['f'][-28:]}] C: {h['c']}")
        for s in h["s"]:
            print(f"      S: {s}")
        n += 1
        if n >= 6:
            break
