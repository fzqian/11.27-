# -*- coding: utf-8 -*-
"""按三个对比点定向挑素材（只在成交库里找，正例必须能核到成交证据）。

点① 付款人 ≠ 决策人：客户提到「家里/姐/妈/对象 + 钱/商量」，老师有没有把那个人拉进来
点② 顾虑落到数字和日期：客户提钱/时间，老师有没有问「多少 / 几号 / 哪个月」
点③ 客户说「算了/再考虑」之后被拉回：终止信号后仍成交

用法：python _状态/挑对比三点.py 1|2|3 [条数]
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
        "曾先生", "刘先生", "ZMBT", "七顿", "A-Pan", "波波", "李雅雯"}

DEAL = re.compile(r"(定金|订金|全款|付款|付了|交好|收到|入学必看|班级群|报名成功|人脸识别|"
                  r"开学|入班|到校|系统收到|截图发我|扫码支付)")

P1 = re.compile(r"(我姐|我妈|我爸|父母|家里|家人|老婆|老公|对象|女朋友|男朋友|商量|同意|支持|不让)")
P1S = re.compile(r"(谁出|谁交|谁给|谁掏|跟谁|他.*担心|她.*担心|他们.*担心|拉个群|拉群|"
                 r"加.*(姐|妈|爸|家里)|带你.*(家人|父母|姐)|主要.*顾虑|卡在)")
P2 = re.compile(r"(贵|学费|多少钱|价格|分期|花呗|存款|钱不够|预算|工资|月供|首付)")
P2S = re.compile(r"(多少|几千|几万|差多少|能拿出|手上|每月|每个月|首付|定金.*多少|"
                 r"分几期|几期|利息)")
P2T = re.compile(r"(几月|几号|什么时候|哪天|下个月|年后|过完年|辞职|离职|请假)")
P2TS = re.compile(r"(几月|几号|哪天|什么时候.*(走|来|辞)|提前.*(提|说)|批.*(下来|不批))")
P3 = re.compile(r"(再考虑|考虑一下|再想想|再等等|算了|下次|暂时不|先不|不学了|不合适|再说吧)")
P3S = re.compile(r"(考虑哪|顾虑|担心|卡在|什么原因|为什么|是哪.*(块|方面)|差.*(哪|什么)|"
                 r"是不是.*(钱|时间|家里)|要不要.*(聊|说)|你.*(说|讲)给我听)")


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


def cust(path):
    b = os.path.basename(path)
    m = re.search(r"与客户(.+?)的会话消息", b)
    return m.group(1) if m else b.replace(".xlsx", "")


def ctx(msgs, i, back=3, fwd=4):
    out = []
    for m in msgs[max(0, i - back):i + fwd + 1]:
        mark = ">>" if m is msgs[i] else "  "
        out.append(f"{mark}{m['who'].upper()} {m['t'][5:16]} {m['x'][:110]}")
    return out


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "3"
    limit = int(sys.argv[2]) if len(sys.argv) > 2 else 8
    files = []
    for d in DIRS:
        files += glob.glob(os.path.join(d, "*.xlsx"))
    hits = []
    for f in files:
        name = cust(f)
        if name in USED:
            continue
        msgs = load(f)
        if not msgs:
            continue
        tail = "\n".join(m["x"] for m in msgs[-25:])
        deal = bool(DEAL.search(tail))
        for i, m in enumerate(msgs):
            if m["who"] != "c":
                continue
            hit = None
            if mode == "1" and P1.search(m["x"]):
                nxt = [x for x in msgs[i + 1:i + 8] if x["who"] == "s"][:4]
                if any(P1S.search(x["x"]) for x in nxt):
                    hit = "①"
            elif mode == "2" and (P2.search(m["x"]) or P2T.search(m["x"])):
                nxt = [x for x in msgs[i + 1:i + 8] if x["who"] == "s"][:4]
                pat = P2S if P2.search(m["x"]) else P2TS
                if any(pat.search(x["x"]) for x in nxt):
                    hit = "②"
            elif mode == "3" and P3.search(m["x"]):
                nxt = [x for x in msgs[i + 1:i + 10] if x["who"] == "s"][:4]
                if any(P3S.search(x["x"]) for x in nxt):
                    hit = "③"
            if hit:
                hits.append((name, len(msgs), deal, i, msgs))
    print(f"命中 {len(hits)} 处（deal=结尾 25 条内有成交信号）\n")
    for name, n, deal, i, msgs in hits[:limit]:
        print(f"===== [{name}] {n}条  deal={deal} =====")
        print("\n".join(ctx(msgs, i, 4, 6)))
        print()


if __name__ == "__main__":
    main()
