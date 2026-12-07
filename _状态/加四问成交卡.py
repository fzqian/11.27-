# -*- coding: utf-8 -*-
"""往《定级探需》页补 4 张「四问成交」正例卡（P26–P29）。

为什么单独写这个脚本，而不是重跑「注入对照块.py」：
配置与 xfData 里仍然是全量 19 组，整页重注入会把 2026-12-03 手删的
两张案例卡、四条编号条全部复原。这里只做追加，不碰任何已有卡片。

卡型：`only_good` 单栏（左栏不画空的），与 P10–P19 那批补进来的正例一致。
每张卡同时产出完整版数据（整段会话），并进页面里的 #xfData。

用法：
    python _状态/加四问成交卡.py --dry    # 只打印，不落盘
    python _状态/加四问成交卡.py          # 写入（已写过就跳过，幂等）
"""
import argparse
import datetime as dt
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "工具"))
sys.stdout.reconfigure(encoding="utf-8")

import 注入对照块 as M          # noqa: E402

PAGE = os.path.join(HERE, "定级探需(可用于案例分享).html")
POOL = os.path.join(HERE, "_状态", "_成交池.json")
BACK = os.path.join(HERE, "_备份")

# 页面上不能出现的名字。完整版是整段原文，老师的自我介绍、客户昵称、
# 信息表里的真名都在里面，逐条过一遍。
REPL = [
    ("17790809450", "手机号不予展示"),
    ("15044650701", "手机号不予展示"),
    ("18874082529", "手机号不予展示"),
    ("15616183794", "手机号不予展示"),
    ("张枝高", "张先生"),
    ("邹振涵", "招生老师"),
    ("咨询老师成伟", "咨询老师"),
    ("成伟", "招生老师"),
    ("陈舒", "招生老师"),
    ("燕青", "客户"),
    ("譽", "客户"),
]
PHONE = re.compile(r"1[3-9]\d{9}")

# ── 四张卡 ───────────────────────────────────────────────────────────
# picks：要点版取哪几句（pool 里的下标），第三项是写在这一句**前面**的要点条。
CASES = [
    {
        "no": "P26",
        "key": "5d9023b800",
        "who": "张先生·南宁",
        "scene": "10-24 咨询 · 退伍待业 · 四问在前 18 条内问完 · 10-26 交定金",
        "deal": "10-26 老师「支付定金是微信还是支付宝呀」「支付成功之后把截图发我哈」→「收到」",
        "picks": [
            (2, "① 4 问 · 客户开口第一句就给了第一问：「我有意想学健身教练来着」——不用从头问起，接住就行"),
            (6, "① 4 问 · 一句话里问两项：待业还是在职、之前有没有训练基础。客户下一句两条一起答"),
            (4, None),
            (7, None),
            (15, "① 4 问 · 第三问接着往动机走：不问「你想不想学」，问「怎么会突然想学」"),
            (16, None),
            (17, "① 4 问 · 第四问落在「能不能来」：不说「你能来线下吗」，说「打算到时候时间过来学习嘛」"),
            (18, None),
            (164, "① 4 问 · 四问问完，两天后收口：先问付款方式，再要截图"),
            (165, None),
            (169, None),
        ],
        "tags": [0, 1, 2, 3, 4, 5, 6, 7],
        "point": "四问全在前 18 条：第一句接住客户自己说的「想做教练」，第二句一次问两项，第三句问动机，"
                 "第四句问时间。问完才讲课程、才报价。",
        "judge": "四问不是四段话，是四句话——客户答得越具体，你后面越省话。",
    },
    {
        "no": "P27",
        "key": "b91be98a10",
        "who": "王先生·无锡",
        "scene": "11-24 咨询 · 23 岁刚毕业 · 四问分三段递上来 · 11-27 收款确认",
        "deal": "11-27 老师「已确认收到款项。欢迎加入体德」",
        "picks": [
            (5, "① 4 问 · 客户只说「想健身」，没说目的。老师没有直接讲课程，先把现状问清"),
            (6, None),
            (8, None),
            (9, None),
            (26, "① 4 问 · 第二问直接问职业。客户一句话把「刚毕业、上过班、现在没工作」都交代了"),
            (27, None),
            (28, None),
            (29, None),
            (39, "① 4 问 · 能来线下这一问，客户自己答了：哪个城市都能去"),
            (40, None),
            (53, "① 4 问 · 想做教练这一问，客户是过一会儿才补上的：「学完可以考虑当教练」"),
            (335, "① 4 问 · 三天后收款确认"),
        ],
        "tags": [1, 4, 8, 10],
        "point": "客户的四问不是一次答完的，是分三段递的：先给现状，再给职业，最后给「学完想当教练」。"
                 "老师没有打断，也没有按顺序追问，接到哪句就讲哪句对应的内容。",
        "judge": "客户递一句，你接一句；比你照着四问挨个问要快。",
    },
    {
        "no": "P28",
        "key": "04224db3c2",
        "who": "唐先生·浏阳",
        "scene": "11-19 咨询 · 96 年想转业 · 13 条内四问落地 · 6 天后交 500 定金",
        "deal": "11-19 老师「有预定金500占名额」→ 客户「体检完了再交500定金嘛还是」→ 老师「收到」",
        "picks": [
            (2, "① 4 问 · 开场第一句就问目的，不问需求：「单纯自我提升还是有打算做教练」"),
            (3, None),
            (5, "① 4 问 · 第二问问「练了多久」，不问「有没有练过」——客户给出 3 年、中间停了一年半"),
            (7, None),
            (8, None),
            (10, "① 4 问 · 动机这一问客户自己说了：想转业"),
            (11, "① 4 问 · 第三、四问合成一句：先说线下是全日制，再问时间好不好安排"),
            (12, None),
            (13, None),
            (48, "① 4 问 · 四问落地之后，客户自己问开班时间——这是「能来」的信号"),
            (161, "① 4 问 · 顺着开班往下走，定金占名额"),
            (432, None),
            (468, None),
        ],
        "tags": [0, 2, 6, 9],
        "point": "13 条之内四问全部落地。顺序是：目的 → 经历 →（动机客户自己给）→ 时间。"
                 "第三、四问并成一句问，客户答完直接问开班。",
        "judge": "问得快不是问得少，是把两问并成一句问。",
    },
    {
        "no": "P29",
        "key": "804b020f9d",
        "who": "客户·张家口",
        "scene": "10-18 咨询 · 04 年大专毕业 · 四问夹在他的问题里问完 · 当天交 500 定金",
        "deal": "10-18 客户「需要先交定金预约名额吗」→ 老师「是滴」→ 客户「老师发码吧」→ 老师「付款了截图发我哈我发给财务老师噢」",
        "picks": [
            (6, "① 4 问 · 客户从考证进来，只说「想咨询一下nasm的考证」。老师没有直接报价，先问城市"),
            (24, None),
            (29, None),
            (30, None),
            (38, "① 4 问 · 想做教练这一问，客户自己说了：先考 NASM，健身房比较认这个"),
            (66, "① 4 问 · 班期也是客户主动问的——能不能来不用你确认，他自己会问"),
            (69, "① 4 问 · 训练经历和职业状态，是老师问「多大了、最高学历」时一起拿到的"),
            (72, None),
            (73, None),
            (78, None),
            (93, "① 4 问 · 四问落地之后，客户主动问定金"),
            (112, None),
            (120, None),
        ],
        "tags": [0, 4, 5, 6, 11],
        "point": "这一组四问没有一条是老师「按顺序问」的：城市、学历、年龄、训练、班期，都是老师顺着客户的问题"
                 "往里带，客户一句句自己交代的。老师做的事是——每拿到一条就接住，并且把它变成下一步："
                 "问班期 → 问定金 → 发码。",
        "judge": "客户是带着问题来的，你把四问夹在他的问题里问，他就不觉得在被盘问。",
    },
]


def cn_time(v):
    """库内 UTC → 页面本地时间（+8）。"""
    try:
        d = dt.datetime.fromisoformat((v or "").replace("Z", "+00:00"))
        return (d + dt.timedelta(hours=8)).strftime("%m-%d %H:%M")
    except Exception:
        return (v or "")[5:16].replace("T", " ")


def mask(s):
    t = str(s or "")
    for a, b in REPL:
        t = t.replace(a, b)
    return PHONE.sub("手机号不予展示", t)


def norm(s):
    return re.sub(r"[（）()·\s]", "", str(s or ""))


def variants(text):
    out, t = [], str(text or "")
    cands = [t]
    if "------" in t:
        cands.append(t.split("------", 1)[1])
    for c in list(cands):
        cands.append(c.replace("撤回的消息", ""))
    for c in cands:
        n = norm(c)
        if n and n not in out:
            out.append(n)
    return out


def hit(role, text, want):
    w = norm(want)
    return any(w and w in v for v in variants(text))


def article_span(page, start):
    """从 <article ...> 的起点找到配对的 </article>（不能直接 find，卡里有嵌套）。"""
    depth = 0
    pos = start
    tag = re.compile(r"</?article\b[^>]*>", re.I)
    while True:
        m = tag.search(page, pos)
        if not m:
            return -1
        if m.group(0).startswith("</"):
            depth -= 1
            if depth == 0:
                return m.start(), m.end()
        else:
            depth += 1
        pos = m.end()


def build(rows, spec):
    """→ (cfg case, 完整版 good payload)"""
    msgs, notes, tags = [], [], []
    for idx, band in spec["picks"]:
        role, at, txt = rows[idx]
        if band:
            notes.append({"k": "1", "a": len(msgs) + 1, "t": band.split("· ", 1)[1]})
        msgs.append({"who": "c" if role != "员工" else "s",
                     "t": cn_time(at), "x": mask(txt), "good": True})
    for i in spec["tags"]:
        if i < len(msgs):
            tags.append({"k": "1", "a": i + 1, "b": i + 1})

    case = {
        "no": spec["no"], "stage": 1, "kind": "stage", "only_good": True,
        "type": "4 问", "level": "",
        "scene": spec["scene"],
        "good": {"case": spec["who"], "by": "招生老师", "deal": spec["deal"],
                 "msgs": msgs, "point": spec["point"],
                 "notes": notes, "tags": tags},
        "judge": spec["judge"],
    }

    # 完整版：整段会话（不是节选），marks 指回要点版用到的那几句
    full = []
    for role, at, txt in rows:
        full.append(["c" if role != "员工" else "s", cn_time(at), mask(txt), "文本"])
    marks, p = [], 0
    for idx, _ in spec["picks"]:
        role, at, txt = rows[idx]
        role = "c" if role != "员工" else "s"
        want = mask(txt)
        pos = -1
        for i in range(p, len(full)):
            if full[i][0] == role and hit(role, full[i][2], want):
                pos = i
                break
        if pos < 0:
            for i in range(len(full)):
                if full[i][0] == role and hit(role, full[i][2], want) \
                        and not any(x[0] == i for x in marks):
                    pos = i
                    break
        if pos >= 0:
            marks.append([pos, 2])
            p = pos + 1
        else:
            print("  ! %s 这句在完整版里没定位到：%s" % (spec["no"], want[:26]))
    good = {"n": sum(1 for i in full if i[0] != "band"), "m": full,
            "marks": {spec["no"]: marks}, "tags": {}, "notes": {}}
    return case, good, len(marks)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()

    page = io.open(PAGE, encoding="utf-8").read()
    if 'data-xno="P26"' in page:
        print("已经加过了（找到 P26），不做改动。")
        return 0

    pool = json.load(io.open(POOL, encoding="utf-8"))
    idx = {k[:10]: k for k in pool["keys"]}

    # 标签口径用定级探需自己的（① 4 问），否则卡上会顶着「①自我介绍」
    x = json.load(io.open(os.path.join(HERE, "配置与数据", "配置_定级探需对照.json"), encoding="utf-8"))
    M.TAG_DEF = {k: tuple(v) for k, v in x["tags_def"].items()}
    M.CIRC = dict(x.get("tags_circ") or {})
    M.STAGE = M.stage_from_tags(M.TAG_DEF, M.CIRC)

    blocks, payload = [], {"bad": {}, "good": {}, "groups": {}}
    nmap = {}
    for spec in CASES:
        key = idx[spec["key"]]
        rows = pool["msgs"][key]
        case, good, nm = build(rows, spec)
        nmap[spec["no"]] = (0, good["n"])
        html = M.item_html(case, nmap)
        blocks.append(html)
        payload["good"][spec["who"]] = good
        payload["groups"][spec["no"]] = {"bad": "", "good": spec["who"], "type": "4 问"}
        print("%s %s：要点 %d 条 / 完整 %d 条，定位 %d 句"
              % (spec["no"], spec["who"], len(case["good"]["msgs"]), good["n"], nm))

    # 插在最后一张主体卡（xno=18）之后
    st = page.find('<article class="xr" data-xno="18">')
    if st < 0:
        raise SystemExit("找不到 xno=18 那张卡，位置变了，先看一眼页面")
    s, e = article_span(page, st)
    new = page[:e] + "\n" + "\n".join(blocks) + "\n" + page[e:]

    # #xfData 追加
    m = re.search(r'(<script type="application/json" id="xfData">)(.*?)(</script>)', new, re.S)
    if not m:
        raise SystemExit("页面上找不到 #xfData")
    data = json.loads(m.group(2))
    data["good"].update(payload["good"])
    data["groups"].update(payload["groups"])
    js = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    # 既有数据里还留着一处老师真名（别的案例，不是这次加的），顺手清掉
    for old, rep in (("咨询老师成伟", "咨询老师"), ("成伟", "招生老师")):
        if old in js:
            print("清掉既有数据里的真名：%s" % old)
            js = js.replace(old, rep)
    assert "-->" not in js, "数据里出现 -->，会把注释提前闭合"
    new = new[:m.start(2)] + js + new[m.end(2):]

    print("\n页面 %d → %d 字符（%+d）" % (len(page), len(new), len(new) - len(page)))
    if a.dry:
        io.open(PAGE + ".dry", "w", encoding="utf-8").write(new)
        print("dry-run 写到 %s.dry" % os.path.basename(PAGE))
        return 0

    # 备份后写
    d = os.path.join(BACK, "加四问成交卡_" + dt.datetime.now().strftime("%Y%m%d-%H%M%S"))
    os.makedirs(d, exist_ok=True)
    io.open(os.path.join(d, "定级探需.改前.html.bak"), "w", encoding="utf-8").write(page)
    io.open(PAGE, "w", encoding="utf-8").write(new)
    print("已写入，备份在", d)
    return 0


if __name__ == "__main__":
    sys.exit(main())
