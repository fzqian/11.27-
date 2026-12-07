# -*- coding: utf-8 -*-
"""在成交库里找「老师主动做对三个动作」的片段（只找未用过的会话）。

动作：
① 把出资人/决策人拉进来：拉群 / 加父母 / 问家里谁做主 / 问爸妈意见 / 谁出钱
② 把顾虑落到数字日期：预算多少 / 差多少 / 每月能拿多少 / 几号能走 / 辞职提前多久
③ 客户说考虑后先问「考虑哪一块」
"""
import glob
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
import openpyxl  # noqa: E402

DIRS = [r"C:\Users\admin\Desktop\成交 优秀案例聊天记录",
        r"C:\Users\admin\Desktop\邓老师成交聊天记录"]
USED = {"劉錫元", "神梦", "唐先生", "王先生", "西藏", "赵先生", "于先生", "昱衡",
        "小薯条", "体育生", "阿清", "阿鑫", "pearrrr", "Karch", "清新", "Nuts",
        "曾先生", "刘先生", "ZMBT", "七顿", "A-Pan", "波波", "李雅雯", "等下次"}

A1 = re.compile(r"(拉个群|拉群|加到群里|加你(爸|妈|父母|姐|家人)|把你(爸|妈|父母|姐)拉|"
                r"家里(谁|哪个)做主|(爸|妈|父母|姐|家里).{0,6}(意见|想法|担心|顾虑|同意|支持)|"
                r"谁(给|帮)你(交|出|付)|是你自己出钱|费用.{0,4}(谁|家里))")
A2 = re.compile(r"(预算(是|大概)?多少|差多少|手上(有|能|大概)|能拿出多少|每个月(能|要)还|"
                r"分几期|几号能(走|来|到)|哪天能(走|来)|辞职.{0,6}(提前|几号|什么时候)|"
                r"提前多久(提|申请)|(工资|收入).{0,6}(多少|几千))")
A3 = re.compile(r"(考虑哪(一)?块|主要(考虑|顾虑|担心)|(顾虑|担心).{0,6}(什么|哪)|"
                r"卡在(哪|什么)|是哪(方面|块).{0,4}(不放心|犹豫))")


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


def cust(p):
    b = os.path.basename(p)
    m = re.search(r"与客户(.+?)的会话消息", b)
    return m.group(1) if m else b.replace(".xlsx", "")


files = []
for d in DIRS:
    files += glob.glob(os.path.join(d, "*.xlsx"))

for pat, name in ((A1, "①决策人"), (A2, "②数字日期"), (A3, "③考虑哪块")):
    print("\n" + "#" * 30, name, "#" * 30)
    n = 0
    for f in files:
        c = cust(f)
        if c in USED:
            continue
        msgs = load(f)
        if not msgs:
            continue
        for i, m in enumerate(msgs):
            if m["who"] != "s" or not pat.search(m["x"]):
                continue
            back = [x for x in msgs[max(0, i - 4):i] if x["who"] == "c"][-2:]
            fwd = [x for x in msgs[i + 1:i + 5] if x["who"] == "c"][:2]
            print(f"--- [{c}] {len(msgs)}条 ---")
            for b in back:
                print("   C:", b["x"][:100].replace("\n", " ⏎ "))
            print(" >>S:", m["x"][:140].replace("\n", " ⏎ "))
            for b in fwd:
                print("   C:", b["x"][:100].replace("\n", " ⏎ "))
            n += 1
            if n >= 10:
                break
        if n >= 10:
            break
    print("（命中", n, "处）")
