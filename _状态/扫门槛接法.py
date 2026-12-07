# -*- coding: utf-8 -*-
"""二扫：① 客户递顾虑后，老师「接住并往下钉」的正例有多少；
        ② 客户说出终止信号（算了/再等等/不学了）之前，老师5句内在干嘛。
"""
import glob
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
import openpyxl  # noqa: E402

DIRS = [r"C:\Users\admin\Desktop\成交 优秀案例聊天记录",
        r"C:\Users\admin\Desktop\邓老师成交聊天记录"]

# 「往下钉」的标志：问来源/问拍板人/问时间点/问金额/给可验证动作
NAIL = re.compile(
    r"(跟谁|谁给|谁交|谁出|家里.*(同意|支持|意见)|父母.*(同意|支持)|担心什么|顾虑什么|"
    r"卡在|什么原因|为什么.*(想|不|犹豫)|是多少|差多少|几千|几万|"
    r"存款|分期|首付|一个月.*(能|拿)|"
    r"带你.*(爸妈|父母|家人|姐|哥|对象)|拉个群|视频.*看|来.*(校区|看看|参观)|"
    r"几月.*(能来|有空|走|辞职)|什么时候.*(能来|决定|定))")
STOP = re.compile(r"(算了|不考虑了|不学了|暂时不|再等等|先不报|下次吧|不去了|放弃|没兴趣了)")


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
        msgs.append({"who": role, "t": str(r[ci["发送时间"]] or "")[:19],
                     "x": str(r[ci["会话内容"]] or "").strip()})
    msgs.reverse()
    msgs.sort(key=lambda m: m["t"])
    return msgs


files = []
for d in DIRS:
    files += glob.glob(os.path.join(d, "*.xlsx"))

nail_examples, stop_examples = [], []
for f in files:
    msgs = load(f)
    if not msgs:
        continue
    for i, m in enumerate(msgs):
        if m["who"] != "s":
            continue
        if NAIL.search(m["x"]):
            prev = [x for x in msgs[max(0, i - 4):i] if x["who"] == "c"]
            nxt = [x for x in msgs[i + 1:i + 4] if x["who"] == "c"]
            if prev and nxt:
                nail_examples.append({
                    "f": os.path.basename(f)[-26:],
                    "c1": prev[-1]["x"][:100],
                    "s": m["x"][:120],
                    "c2": nxt[0]["x"][:100],
                })
    # 终止信号
    for i, m in enumerate(msgs):
        if m["who"] == "c" and STOP.search(m["x"]):
            back = [x for x in msgs[max(0, i - 6):i] if x["who"] == "s"][-3:]
            stop_examples.append({
                "f": os.path.basename(f)[-26:],
                "c": m["x"][:80],
                "s": [x["x"][:90] for x in back],
            })

print(f"「往下钉」候选 {len(nail_examples)} 处；终止信号 {len(stop_examples)} 处\n")
print("========== 往下钉（客户递 → 老师钉 → 客户回） ==========")
for e in nail_examples[:14]:
    print(f"[{e['f']}]")
    print(f"  C: {e['c1']}")
    print(f"  S: {e['s']}")
    print(f"  C: {e['c2']}\n")

print("========== 终止信号前，老师在说什么 ==========")
for e in stop_examples[:12]:
    print(f"[{e['f']}]  客户：{e['c']}")
    for s in e["s"]:
        print(f"    S: {s}")
    print()
