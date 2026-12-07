# -*- coding: utf-8 -*-
"""从「成交 优秀案例聊天记录」里挑出要点符合、适合当交叉对比正例的会话。

为什么要这一步：对照卡的正例不能随便抓一个成交客户就贴上去——得是
「这一项他确实做对了」的那一段，否则老师看完只会觉得「这也叫做对？」。

扫描口径（全部只看**老师说的话**，客户说的话只用于判断处境）：
  定级探需  ① 4 问：想做教练 / 接受线下 / 职业状态 / 训练经历，四类各算一问
            ② 动机：有没有问「为什么想学 / 什么原因 / 怎么想到」
            ③ 门槛：有没有问「时间 / 家里 / 钱 / 请假 / 什么时候能来」
  价值传递  ④ 形态：三个月线下 + 九个月线上 + 两年复训，三件齐才算讲全
            ⑤ 出口：就业 / 推荐 / 薪资 / 收入 这类「学完能得到什么」
            ⑥ 落点：把客户的具体处境（城市、家庭、时间）翻译成方案
  方案报价  ⑦ 选择→筛选：给出两个以上选项，再帮客户筛掉一个
            ⑧ 方案挂场景：报价时带上客户的具体情况
            ⑨ 报价对应：价格 + 班型 + 证书 三样同框

用法：
  python _状态/成交案例挑正例.py            # 全量扫描，出报告
  python _状态/成交案例挑正例.py --top 8    # 只打印前 8 条的原文片段
"""
import glob
import io
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
import openpyxl  # noqa: E402

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIRS = [r"C:\Users\admin\Desktop\成交 优秀案例聊天记录",
        r"C:\Users\admin\Desktop\邓老师成交聊天记录"]
OUT = os.path.join(HERE, "_状态", "成交案例_要点匹配.md")

# ---------------- 解析 ----------------

def load(path):
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    ws = wb[wb.sheetnames[0]]
    rows = list(ws.iter_rows(values_only=True))
    if not rows:
        return None
    head = rows[0]
    try:
        ci = {name: head.index(name) for name in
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
            "t": str(r[ci["发送时间"]] or "")[:16],
            "x": str(r[ci["会话内容"]] or "").strip(),
        })
    msgs.sort(key=lambda m: m["t"])          # 表里是新→旧，翻成旧→新
    staff = sorted({m["name"] for m in msgs if m["who"] == "s"})
    cust = sorted({m["name"] for m in msgs if m["who"] == "c"})
    return {
        "file": os.path.basename(path),
        "dir": os.path.basename(os.path.dirname(path)),
        "staff": "、".join(staff) or "?",
        "cust": "、".join(cust) or "?",
        "msgs": msgs,
        "span": (msgs[0]["t"], msgs[-1]["t"]) if msgs else ("", ""),
    }


# ---------------- 口径 ----------------

Q = re.compile(r"[？?]|吗|呢|多久|多少|几[年月个天]|什么时候|有没有|是不是|还是|要不要|咋|怎么|什么")

FOUR = {
    "想做教练": re.compile(r"为什么想|怎么想到|想从事|做教练|当教练|转行|学了出来|以后想|目标"),
    "接受线下": re.compile(r"线下|来我们|来校区|过来学|能来|到校|脱产|几个月时间"),
    "职业状态": re.compile(r"现在.*(做|干|上)|做什么工作|上班|在读|大几|毕业|辞职|退伍|什么职业|干啥"),
    "训练经历": re.compile(r"练了多久|练多久|健身多久|平时.*练|有.*基础|训练经历|练过|打过比赛"),
}
MOTIVE = re.compile(r"为什么想|什么原因|怎么想到|怎么想|出于什么|为啥想|是什么让")
GATE = re.compile(r"什么时候能|几月能|时间上|家里|父母|爸妈|学费|预算|钱这块|请假|辞职|脱产|能拿出|经济")

FORM = {
    "三个月线下": re.compile(r"三\s*个\s*月|3\s*个\s*月|三个月线下"),
    "九个月线上": re.compile(r"九\s*个\s*月|9\s*个\s*月|九个月线上"),
    "两年复训": re.compile(r"复训|两年|2\s*年|免费.*回来|回炉"),
}
OUTLET = re.compile(r"就业|推荐.*工作|安排.*工作|薪资|工资|收入|月薪|保底|包就业|分配")
LAND = re.compile(r"广州|南京|长沙|成都|西安|重庆|深圳|杭州|武汉|郑州|柳州|昆明|贵阳|南昌|合肥|福州|青岛|济南|苏州|上海|北京|天津|石家庄|太原|沈阳|哈尔滨|长春|大连|南宁|海口")
VOC_CHOICE = re.compile(r"两个|三个|要么|还是|选|班型|校区|这几[个种]")
VOC_PRICE = re.compile(r"\d{4,5}|一万|两万|万[四五]|费用|学费|价格")
VOC_CLASS = re.compile(r"班|期|开班|班型")
VOC_CERT = re.compile(r"证|国职|CBBA|认证")


def is_q(t):
    return bool(Q.search(t))


def scan(c):
    s = [m["x"] for m in c["msgs"] if m["who"] == "s"]
    s_txt = " ".join(s)
    out = {}

    # ① 四问：老师问句里命中几类
    qs = [t for t in s if is_q(t)]
    hit4 = {k: sum(1 for t in qs if p.search(t)) for k, p in FOUR.items()}
    out["四问"] = (sum(1 for v in hit4.values() if v), hit4)

    # ② 动机
    out["动机"] = sum(1 for t in qs if MOTIVE.search(t))

    # ③ 门槛
    out["门槛"] = sum(1 for t in qs if GATE.search(t))

    # ④ 形态：三件齐
    f = {k: bool(p.search(s_txt)) for k, p in FORM.items()}
    out["形态"] = (sum(f.values()), f)

    # ⑤ 出口
    out["出口"] = sum(1 for t in s if OUTLET.search(t))

    # ⑥ 落点：老师句子里同时有城市/家庭/时间 + 给方案
    out["落点"] = sum(1 for t in s if LAND.search(t) and re.search(r"那就|给你|按你|可以先|你这边|这样", t))

    # ⑦ 选择→筛选
    out["选择"] = sum(1 for t in s if VOC_CHOICE.search(t) and (is_q(t) or "可以" in t))

    # ⑧ 方案挂场景
    out["挂场景"] = sum(1 for t in s if VOC_PRICE.search(t) and (LAND.search(t) or re.search(r"你(现在|这边|那边|之前)", t)))

    # ⑨ 报价对应
    out["报价对应"] = sum(1 for t in s if VOC_PRICE.search(t) and VOC_CLASS.search(t) and VOC_CERT.search(t))

    c["scan"] = out
    c["n_s"] = len(s)
    c["n_c"] = len(c["msgs"]) - len(s)
    c["n_txt"] = sum(1 for m in c["msgs"] if m["who"] == "s" and len(m["x"]) > 6)
    c["n_voice"] = sum(1 for m in c["msgs"] if "转文字" in m["x"] or "[语音]" in m["x"])
    c["n_img"] = sum(1 for m in c["msgs"] if "[图片]" in m["x"])
    return c


DEAL_C = re.compile(
    r"(?:我)?(?:先|就)?(?:转|付|交|打)(?:了|过去|完|好啦?)?\s*(?:定金|订金|学费|钱)"
    r"|已付款|付了|转了|打过去了|报名成功|我要报名|我报名|确定报名|就报这个"
    r"|交好了|交啦|交上了|已经交了")
DEAL_S = re.compile(
    r"(?:定金|学费|钱)[^。！!]{0,8}(?:收到|到账)"
    r"|收到[^。！!]{0,8}(?:定金|学费)"
    r"|已到账|到账了|欢迎加入|开课通知|录取通知|审批通过|恭喜你")
# 结尾反转：定金退了、又说不来了——即使中途提过钱也不能算成交
DEAL_BACK = re.compile(r"退一下定金|退定金|退一下订金|退款|不来了|不去了|有其他计划|再考虑|算了|下次再说|名额退")


def is_deal(c):
    """目录叫「成交」，但里面混了没成的（比如「等下次」这条最后在说「后期有需要再考虑」）。
    所以逐条自己判：客户说过定金/转账/报名，或老师说过到账/开课，才算成交；
    结尾又反悔（退定金、不来了）的，一律降级。"""
    ev = []
    for m in c["msgs"]:
        p = DEAL_C if m["who"] == "c" else DEAL_S
        if p.search(m["x"]) and len(m["x"]) < 60:
            ev.append(("客" if m["who"] == "c" else "师") + "：" + m["x"].replace("\n", " ")[:40])
    back = [(m["t"], m["x"][:40]) for m in c["msgs"][-25:] if DEAL_BACK.search(m["x"])]
    c["deal_ev"] = ev[:4]
    c["deal_back"] = back[:2]
    c["deal"] = bool(ev) and not back
    return c


def score(c):
    """越「信息密度高、语音少、要点齐」越靠前。"""
    s = c["scan"]
    pts = 0
    pts += s["四问"][0] * 3
    pts += min(s["动机"], 2) * 2 + min(s["门槛"], 2) * 2
    pts += s["形态"][0] * 3
    pts += min(s["出口"], 3) * 2
    pts += min(s["落点"], 3) * 2
    pts += min(s["选择"], 3) + min(s["挂场景"], 3) + min(s["报价对应"], 3) * 2
    # 可读性：文本多加分、语音多扣分
    pts += min(c["n_txt"] / 40.0, 4)
    pts -= min(c["n_voice"] / 10.0, 4)
    if len(c["msgs"]) < 40:
        pts -= 3
    return round(pts, 1)


def main():
    tops = 0
    if "--top" in sys.argv:
        tops = int(sys.argv[sys.argv.index("--top") + 1])

    seen = {}
    for d in DIRS:
        for p in sorted(glob.glob(os.path.join(d, "*.xlsx"))):
            c = load(p)
            if not c or not c["msgs"]:
                continue
            key = (c["staff"], c["cust"])
            if key in seen:          # 两个目录有重叠（邓老师那 9 个）
                continue
            seen[key] = is_deal(scan(c))
    cases = sorted(seen.values(), key=score, reverse=True)
    deals = [c for c in cases if c["deal"]]

    lines = ["# 成交案例 · 要点匹配扫描", "",
             "口径：只看老师说的话；形态要三件齐（三个月线下＋九个月线上＋两年复训）。",
             "「成交」按原文判，不看目录名——这批里有没收成的（如「等下次」，结尾是「后期有需要再考虑」）。", "",
             "**判为成交 %d 条 / 共 %d 条**" % (len(deals), len(cases)), "",
             "| # | 成交 | 老师 | 客户 | 条数 | 文本 | 语音 | 四问 | 动机 | 门槛 | 形态 | 出口 | 落点 | 选择 | 挂场景 | 报价对应 | 分 |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for i, c in enumerate(cases, 1):
        s = c["scan"]
        lines.append("| %d | %s | %s | %s | %d | %d | %d | %d/4 | %d | %d | %d/3 | %d | %d | %d | %d | %d | %s |" % (
            i, "✓" if c["deal"] else "—", c["staff"].replace("体德智训-", ""), c["cust"],
            len(c["msgs"]), c["n_txt"], c["n_voice"],
            s["四问"][0], s["动机"], s["门槛"], s["形态"][0], s["出口"], s["落点"],
            s["选择"], s["挂场景"], s["报价对应"], score(c)))
    io.open(OUT, "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")
    print("会话 %d 条，判为成交 %d 条，报告 → %s" % (len(cases), len(deals), OUT))
    print("\n".join(lines[8:18]))

    if tops:
        for c in cases[:tops]:
            s = c["scan"]
            print("\n" + "=" * 78)
            print("%s × %s ｜ %s ｜ %d 条 ｜ 成交 %s ｜ 分 %s" % (
                c["staff"].replace("体德智训-", ""), c["cust"], c["file"][:34],
                len(c["msgs"]), c["deal"], score(c)))
            print("  成交证据:", c.get("deal_ev"))
            print("  四问", s["四问"][1], "｜形态", s["形态"][1])
            for m in c["msgs"]:
                tag = "师" if m["who"] == "s" else "客"
                t = m["x"].replace("\n", " ⏎ ")
                print("   %s %s %s" % (m["t"][5:], tag, t[:110]))


if __name__ == "__main__":
    main()
