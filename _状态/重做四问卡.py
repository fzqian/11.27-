# -*- coding: utf-8 -*-
"""重做四问卡：三张双栏对照，正例都是「四问全」，左侧各配一段同画像的待优化原文。

P26 唐先生（已成交）· P27 银行在职 · P28 在职转行。
P29/P30 已于 2026-12-04 按用户要求删掉，编号自然收在 P28。

为什么另写一个脚本：配置与 xfData 仍是全量 19 组，重跑「注入对照块.py」会把
2026-12-03 手删的卡复原。这里只动 P26–P30 这一段，用完 `<!--SIWEN-B/E-->` 包住，
重跑会先摘掉旧块再插，幂等。

用法：
    python _状态/重做四问卡.py --dry
    python _状态/重做四问卡.py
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
MARK_B, MARK_E = "<!--SIWEN-B-->", "<!--SIWEN-E-->"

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
    ("席睿", "招生老师"),
    ("阿明", "客户"),
    ("哥，不好意思在家有事比较忙，没及时回", "不好意思在家有事比较忙，没及时回"),
    ("阿睿", "招生老师"),
    ("刘振文", "招生老师"),
    # 原话「…就业推荐老师烨烨老师」：删掉名字，别替换成「招生老师」变成重复
    ("烨烨老师", ""),
    # 称呼直接去掉：换成「客户」会读成「客户，我先给你介绍一下课程～」
    ("谭女士，", ""),
    ("谭女士", "客户"),
    ("问题不大：", "客户："),
    ("牟：", "客户："),
]
PHONE = re.compile(r"1[3-9]\d{9}")

# ── 五张卡 ───────────────────────────────────────────────────────────
# picks：(在 pool 里定位用的原话片段, 这一句前面插的要点条)
CASES = [
    {
        "no": "P26",
        "key": "04224db3c2",
        "who": "唐先生·浏阳",
        "scene": "11-19 咨询 · 96 年想转业 · 13 条内四问落地 · 6 天后交 500 定金",
        "deal": "11-19 老师「有预定金500占名额」→ 客户「体检完了再交500定金嘛还是」→ 老师「收到」",
        "picks": [
            ("请问咱是单纯自我提升还是有打算做教练呀",
             "① 4 问 · 开场第一句就问目的，不问需求：「单纯自我提升还是有打算做教练」"),
            ("打算做教练", None),
            ("咱们之前是练了多久啦",
             "① 4 问 · 第二问问「练了多久」，不问「有没有练过」——客户给出 3 年、中间停了一年半"),
            ("之前是有请私教加自己后面找同伴一起练断断续续加起来应该是3年", None),
            ("因为现在想转业，所以在了解健身教练这个行业",
             "① 4 问 · 动机这一问客户自己说了：想转业"),
            ("不过咱这边线下是全日制的系统学习",
             "① 4 问 · 第三、四问合成一句：先说线下是全日制，再问时间好不好安排"),
            ("后面咱时间好安排啵", None),
            ("时间的话是好安排的因为现在是待业的状态", None),
            ("我想问一下长沙这边近期有开新班吗",
             "① 4 问 · 四问落地之后，客户自己问开班时间——这是「能来」的信号"),
            ("有预定金500占名额",
             "① 4 问 · 顺着开班往下走，定金占名额"),
            ("体检完了再交500定金嘛还是", None),
            ("收到", None),
        ],
        "tags": [0, 3, 5, 8],
        "point": "13 条之内四问全部落地。顺序是：目的 → 经历 →（动机客户自己给）→ 时间。第三、四问并成一句问，客户答完直接问开班。",
        "judge": "问得快不是问得少，是把两问并成一句问。",
    },
    {
        "no": "P27",
        "key": "161278c408",
        "who": "客户·深圳",
        "anchors": True,
        "scene": "11-09 咨询 · 银行在职 · 同样说「现在来不了」：一个被问出哪天能走，一个被换成四天单考证",
        "deal": "",
        "picks": [
            ("以前也练过在健身房",
             "① 4 问 · 训练经历是客户自己带出来的：老师只问了「是不是想做教练」，他先答的是「以前也练过」"),
            ("集中培训那种好点，顺便也打算考个教练证",
             "① 4 问 · 想做教练：「顺便也打算考」——不是没想过，是还没当真"),
            ("线下培训3个月，周末是休息还是，大概的费用是怎样的",
             "① 4 问 · 他问的是线下三个月怎么排，等于已经把自己放进那个班里了"),
            ("我今年没空线下过来，明年6月份吧来三个月线下",
             "① 4 问 · 第四项落地：不是「能不能来」，是「哪天来」——他直接给了月份"),
            ("不过我有点好奇哈哈哈哈为啥是明年6月",
             "接下来这一问最关键：不放过「明年 6 月」，问出为什么是这个时候"),
            ("我在银行上班啊",
             "① 4 问 · 职业状态：一句话给了。到这里四项全齐"),
            ("打算明年上半年跳槽或者辞职", None),
            ("到时就过来搞3个月", None),
            ("不过你这到时候如果来，从银行离职，银行不都是别人挤破头皮想进都进不去的",
             "四问齐了之后，老师做的是把代价摆到桌面上，不是催他报名"),
            ("想着报名如果选上我就辞职", None),
        ],
        "tags": [0, 3, 9],
        "point": "四问不是老师一条条问出来的，是客户在说自己的打算时一句句给的。老师只做了两件事：把「明年 6 月」接住并追问为什么，再把「从银行离职」这个代价摆到桌面上。",
        "judge": "四问全了别急着推，先问他为什么要等半年——那半年就是这单真正的对手。",
    },
    {
        "no": "P28",
        "key": "fec53515b3",
        "who": "客户·在职转行",
        "anchors": True,
        "scene": "11-11 咨询 · 健身一年在职 · 都卡在「三个月脱产」：一个当天去跟老板提了辞职，一个说再看看",
        "deal": "",
        "picks": [
            ("年后的",
             "开场先问的是「想参加啥时候的培训」，客户答「年后的」——第四项的时间锚先拿到了"),
            ("咱们是想要考证当教练还是说系统培训提升自己呀",
             "① 4 问 · 这一问把两种人分开：考证当教练，还是花钱提升自己"),
            ("想考证", None),
            ("因为我只是健身一年了 然后我想考个证 转行 现在还是在职的呢",
             "① 4 问 · 一句话三项：训练一年、想转行、现在在职"),
            ("因为我确实打算明年去体德 看了很久 只是现在还没离职 不确定时间",
             "① 4 问 · 第四项不是「能不能来」，是「什么时候能走」——他把卡点自己说出来了"),
            ("我刚刚才跟我们老板说过完年我要辞职",
             "一小时后他自己把卡点解决了一半：跟老板提了", "c"),
            ("正好到时候来学习了 可以交朋友 都是同龄人滴", None),
        ],
        "tags": [0, 3, 6],
        "point": "客户一句「健身一年、想考个证转行、现在在职」就把三项交代完了。老师没把三项重问一遍，只往前推了一步：那你什么时候能走。",
        "judge": "客户一句话给三项时，别再逐项确认——直接问第四项。",
    },
]

# ── P26 的待优化反例（手工取句，105 条会话里挑 12 句）──────────────
BAD_P26 = {
    "point": "第 16 条才问第一项（练多久），第 53 条才问在职还是待业。105 条里「学完想做什么」一次没问，"
             "「能不能来」只在一句括号里带过，客户没答。前面 15 条全在讲证书。",
    "verdict": "系统判定：探需不足两问 · 未问清学习动机",
    "msgs": [
        ("s", "09-28 08:58", "看到你有咨询意向，咱们主要是想了解这边的环境、课程内容、证书区别、价格、吃住安排、还是就业方面呢？"),
        ("c", "09-28 09:02", "证书"),
        ("s", "09-28 09:04", "咱们学院授权的证书有这 4 个，分别是国内的体育职业能力测评，还有国际四大认证中的 3 个"),
        ("s", "09-28 09:06", "新国职是国家体育总局颁发的证书，通过率在 87% 左右，考试内容有理论、实操、体能三个方面"),
        ("s", "09-28 09:06", "这个证书是国内证书中含金量最高的，也是认可度最广泛的证书，并且永久有效"),
        ("s", "09-28 09:12", "好兄弟，咱们现在健身多久了呢", True),
        ("c", "09-28 09:14", "一年吧，没有一直坚持"),
        ("c", "09-28 09:14", "也没系统训练过"),
        ("s", "09-28 10:22", "咱们学院有自己的健身房，健萌健身"),
        ("s", "09-28 17:35", "你目前是在职还是待业呀？时间上面是否安排的出来呢？", True),
        ("c", "09-28 17:36", "待业"),
        ("c", "09-28 17:36", "不知道，所有流程内容，都跟我详细讲解一下哥"),
        ("s", "09-28 17:36", "没问题，那我先介绍课程吧", True),
    ],
}


# ── P27 的待优化反例（0a330c5ad7，40 条：在职、房产销售、暂时来不了）──
BAD_P27 = {
    "point": "客户第三句就把三项一起给了：在职、自己练了两三年、三个月暂时没时间。"
             "老师一句没问「那你什么时候能有时间」，顺着「没时间」把三个月的主课换成四天单考证——"
             "两万多的单子做成三千五。客户最后说「我和朋友商量一下」，老师回的是「朋友也想报嘛」："
             "问的是她买不买，不是她要商量什么。",
    "verdict": "结局：客户「我和朋友商量一下」→ 近一个月后再触达，没有回音",
    "msgs": [
        ("s", "10-12 10:52", "您好 是想了解健身培训吗？"),
        ("c", "10-12 10:53", "想了解健身考证"),
        ("s", "10-12 10:55", "咱们之前有健身基础不～"),
        ("c", "10-12 10:56", "咱这边什么培训方式"),
        ("s", "10-12 10:57", "我们有一种是单考证，就是线下制培训四天左右"),
        ("s", "10-12 10:58", "单考证是适合在职健身教练想提升的"),
        ("c", "10-12 11:01", "在职，自己健身也两三年了，三个月培训，暂时是没时间", True),
        ("s", "10-12 11:02", "是做什么行业的呀"),
        ("c", "10-12 11:05", "房地产，不知道还能干多久，先试试考证"),
        ("s", "10-12 11:09", "国内的是四天的培训时间"),
        ("s", "10-12 11:11", "3500的价格"),
        ("c", "10-12 11:36", "好的，我和朋友商量一下", True),
        ("s", "10-12 12:03", "朋友也想报嘛"),
    ],
}

# ── P28 的待优化反例（2cbfa22eee，64 条：在职、健身一年、想考证）────
BAD_P28 = {
    "point": "客户自己把第四问否掉了——「那这个可能不适合在职人士学习」。老师回「最好是还是脱产来学习了」，"
             "等于把她的判断又确认一遍。她说「我考虑一下」，老师接着约参观、报班期；"
             "等老师终于问「你健身水平怎么样」，她已经说了「近期还不打算买课」。"
             "第一问（训练经历）到这一步才拿到。",
    "verdict": "结局：客户「我考虑一下」→「近期还不打算买课」",
    "msgs": [
        ("s", "11-02 10:13", "我们是3＋9的课程体系， 3个月线下培训，总共4个阶段。毕业后还有会赠送9个月的线上职业进阶课"),
        ("c", "11-02 10:22", "这些证书包含在课程内吗"),
        ("c", "11-02 10:22", "费用多少呀"),
        ("s", "11-02 10:24", "学费是除了食宿不包，其他是全包在里面的"),
        ("c", "11-02 10:36", "上课的话是周中还是周末"),
        ("s", "11-02 10:37", "每天7节课，每周5天，周末休息。 课程内容是理论结合实操，一半一半。"),
        ("c", "11-02 10:38", "那这个可能不适合在职人士学习", True),
        ("s", "11-02 10:39", "是的，有本职工作的话，除非是有固定的假期也可以选择分阶段学习， 最好是还是脱产来学习了。", True),
        ("c", "11-02 10:43", "学完后是包就业分配吗"),
        ("c", "11-02 10:54", "谢谢介绍 我考虑一下 后面有问题或需要再和你说", True),
        ("s", "11-02 11:04", "嗯嗯，这周可以安排时间么，可以这周就来看看，我们11月有两个班分别是11号和25号"),
        ("c", "11-02 11:09", "我目前先了解一下，还没决定马上换工作[破涕为笑]"),
        ("s", "11-02 15:26", "小姐姐，你目前健身水平怎么样呢， 我评估一下，给你整理一些资料先看看~"),
        ("c", "11-02 16:41", "我是怕耽误你时间诶，我近期还不打算买课", True),
    ],
}


def cn_time(v):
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


def hit(text, want):
    w = norm(want)
    return any(w and w in v for v in variants(text))


def article_end(page, start):
    """从 <article> 起点找到配对 </article> 的结束位置（返回的是区间终点的绝对下标）。"""
    depth, pos = 0, start
    tag = re.compile(r"</?article\b[^>]*>", re.I)
    while True:
        m = tag.search(page, pos)
        if not m:
            return -1
        if m.group(0).startswith("</"):
            depth -= 1
            if depth == 0:
                return m.end()
        else:
            depth += 1
        pos = m.end()


def locate(rows, kw, after, role=None):
    """从 after 往后找第一条包含 kw 的消息，返回下标；role="c"/"s" 可限定说话人。

    引用回复会让同一句话同时出现在老师气泡里（"客户名：原话" ------ 老师的话），
    不限定角色就会取到老师那条。
    """
    def ok(i):
        if role == "s":
            return rows[i][0] == "员工"
        if role == "c":
            return rows[i][0] != "员工"
        return True
    for i in range(after, len(rows)):
        if ok(i) and hit(rows[i][2], kw):
            return i
    for i in range(0, len(rows)):
        if ok(i) and hit(rows[i][2], kw):
            return i
    return -1


def is_noise(t):
    """系统占位与引用回复不进要点版：转文字、表情图片、撤回、------ 引用。"""
    t = (t or "").strip()
    if not t:
        return True
    if t.startswith("[") and t.endswith("]"):
        return True
    if re.match(r"^\d+\s*['\u2032\u2033\"]?\s*转文字$", t):
        return True
    if "转文字" in t and len(t) < 14:
        return True
    if "------" in t:
        return True
    if t.startswith("撤回的消息"):
        return True
    if t.startswith("企业商品图册") or t.startswith("消息获取失败"):
        return True
    return False


def build(rows, spec):
    msgs, notes, used = [], [], set()

    def push(idx):
        """按行号追加一句，同一行只上一次。"""
        if idx in used:
            return
        r, a, t = rows[idx]
        msgs.append({"who": "c" if r != "员工" else "s",
                     "t": cn_time(a), "x": mask(t), "good": True})
        used.add(idx)

    p = 0
    for item in spec["picks"]:
        kw, band = item[0], item[1]
        who = item[2] if len(item) > 2 else None
        i = locate(rows, kw, p, who)
        if i < 0:
            print("  ! %s 没定位到：%s" % (spec["no"], kw[:26]))
            continue
        p = i + 1
        role, at, txt = rows[i]
        # 要点条放在这一组最前面：先说要看的点，再是老师问、客户答
        note_at = len(msgs) + 1
        # 客户那句前面若有老师的话，连着带上（最多两条）——否则要点版只剩客户回复，
        # 看不出「他为什么这么说」。加了 anchors 的卡才走这一段。
        # 中间隔着客户几句也算：客户常常是先自己说了一段，老师上一句才在四五行前。
        if spec.get("anchors") and role != "员工":
            last = max(used) if used else -1
            lo = max(last + 1, i - 6)
            cand = [j for j in range(lo, i)
                    if rows[j][0] == "员工" and not is_noise(rows[j][2])]
            for j in cand[-2:]:
                push(j)
        if band:
            band_txt = band.split("· ", 1)[1] if "· " in band else band
            notes.append({"k": "1", "a": note_at, "t": band_txt})
        push(i)

    case = {
        "no": spec["no"], "stage": 1, "kind": "stage",
        "type": "4 问", "level": "",
        "scene": spec["scene"],
        "good": {"case": spec["who"], "by": "招生老师", "deal": spec["deal"],
                 "msgs": msgs, "point": spec["point"], "notes": notes, "tags": []},
        "judge": spec["judge"],
    }
    if spec["no"] not in BAD_CASES:
        case["only_good"] = True
    else:
        case["bad"] = BAD_CASES[spec["no"]]

    full = [["c" if r != "员工" else "s", cn_time(a), mask(t), "文本"] for r, a, t in rows]
    marks, p2 = [], 0
    for idx in [locate(rows, it[0], 0, it[2] if len(it) > 2 else None) for it in spec["picks"]]:
        if idx < 0:
            continue
        role = "c" if rows[idx][0] != "员工" else "s"
        want = mask(rows[idx][2])
        pos = -1
        for i in range(p2, len(full)):
            if full[i][0] == role and hit(full[i][2], want):
                pos = i
                break
        if pos >= 0:
            marks.append([pos, 2])
            p2 = pos + 1
    good = {"n": len(full), "m": full, "marks": {spec["no"]: marks}, "tags": {}, "notes": {}}
    return case, good, len(marks)


def _bad_msgs(raw):
    out = []
    for e in raw:
        d = {"who": e[0], "t": e[1], "x": mask(e[2])}
        if len(e) > 3 and e[3]:
            d["bad"] = True
        out.append(d)
    return out


# 反例整段：完整版左栏要能读，不能只有要点版那十几条。
# P26 取自成交池（105 条），P27/P28 取自鲁班缓存导出的 _状态/_反例_*.json。
BAD_FULL = {
    "P26": {"pool": "ccedb8c844",
            "marks": ("好兄弟，咱们现在健身多久了呢",
                      "你目前是在职还是待业呀",
                      "没问题，那我先介绍课程吧")},
    "P27": {"file": os.path.join("_状态", "_反例_P27.json"),
            "marks": ("三个月培训，暂时是没时间",
                      "我和朋友商量一下")},
    "P28": {"file": os.path.join("_状态", "_反例_P28.json"),
            "marks": ("那这个可能不适合在职人士学习",
                      "我考虑一下",
                      "近期还不打算买课")},
}

_BAD_SRC = {"P26": BAD_P26, "P27": BAD_P27, "P28": BAD_P28}
BAD_CASES = {no: {"msgs": _bad_msgs(src["msgs"]),
                  "point": src["point"],
                  "verdict": src["verdict"]}
             for no, src in _BAD_SRC.items()}


def bad_full_rows(no, pool, idx):
    """某一组反例的整段原文：[(说话人, 时间, 文本), ...]"""
    spec = BAD_FULL[no]
    if "pool" in spec:
        return pool["msgs"][idx[spec["pool"]]]
    rows = json.load(io.open(os.path.join(HERE, spec["file"]), encoding="utf-8"))
    return [(r["role"], r["at"], r["text"]) for r in rows]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()

    page = io.open(PAGE, encoding="utf-8").read()
    orig = page

    # 1) 摘掉上一次插的块
    if MARK_B in page:
        s = page.find(MARK_B)
        e = page.find(MARK_E, s) + len(MARK_E)
        if page[e:e + 1] == "\n":      # 连插入时补的那个换行一起吃掉，保证复跑字节不变
            e += 1
        page = page[:s] + page[e:]
        print("摘掉旧的四问卡块")

    # 2) 删旧 P26–P29（四张单栏卡）
    for no in ("P26", "P27", "P28", "P29"):
        st = page.find('<article class="xr" data-xno="%s">' % no)
        if st >= 0:
            en = article_end(page, st)
            page = page[:st] + page[en:]
            print("删掉旧卡 %s（%d 字符）" % (no, en - st))

    # 原页面里的 good 数据（唐先生那份带着 03/06/08 三个组的 marks，不能被覆盖）
    m0 = re.search(r'id="xfData">(.*?)</script>', orig, re.S)
    old_good = json.loads(m0.group(1))["good"] if m0 else {}

    pool = json.load(io.open(POOL, encoding="utf-8"))
    idx = {k[:10]: k for k in pool["keys"]}

    x = json.load(io.open(os.path.join(HERE, "配置与数据", "配置_定级探需对照.json"), encoding="utf-8"))
    M.TAG_DEF = {k: tuple(v) for k, v in x["tags_def"].items()}
    M.CIRC = dict(x.get("tags_circ") or {})
    M.STAGE = M.stage_from_tags(M.TAG_DEF, M.CIRC)

    blocks, payload, nmap = [], {"bad": {}, "good": {}, "groups": {}}, {}
    for spec in CASES:
        rows = pool["msgs"][idx[spec["key"]]]
        case, good, nm = build(rows, spec)
        nb = len((case.get("bad") or {}).get("msgs") or [])
        # 卡头「完整版 N 条」要写整段的真实条数（要点版那十几条只是挑出来的）。
        # 直接放进 nmap，省得插完再回头做字符串替换——替换只对第一处生效，加卡就漏。
        nfull = len(bad_full_rows(spec["no"], pool, idx)) if nb else 0
        nmap[spec["no"]] = (nfull or nb, good["n"])
        blocks.append(M.item_html(case, nmap))
        if spec["who"] in old_good and spec["no"] in ((old_good[spec["who"]].get("marks") or {})):
            # 复用已有那份（可能带别的组的标注）。两个前提：
            # ① marks 里真有本卡组号——2026-12-04 之前有段「P28→P26」的改名对所有卡都执行，
            #    把「客户·在职转行」的标注改成了 P26，复用它 P28 就没有标红；
            # ② 才谈得上保留标注，否则直接用新算的。
            g0 = old_good[spec["who"]]
            payload["good"][spec["who"]] = g0
            print("  复用已有数据，marks 组：%s" % list(g0["marks"]))
        else:
            payload["good"][spec["who"]] = good
        payload["groups"][spec["no"]] = {"bad": spec["no"] if nb else "",
                                         "good": spec["who"], "type": "4 问"}
        print("%s %s：要点 %d 条 / 完整 %d 条 / 反例 要点 %d · 整段 %d 条"
              % (spec["no"], spec["who"], len(case["good"]["msgs"]), good["n"], nb, nfull))

    # 反例的完整版：groups 里 bad 指到卡号，xfData 里就必须真有这段，否则完整版左栏是空的。
    for no in BAD_FULL:
        bad_rows = bad_full_rows(no, pool, idx)
        payload["bad"][no] = {
            "n": len(bad_rows),
            "m": [["s" if r == "员工" else "c", cn_time(a), mask(t), "文本"]
                  for r, a, t in bad_rows],
            "marks": [[i, 2] for i, (r, a, t) in enumerate(bad_rows)
                      if any(k in t for k in BAD_FULL[no]["marks"])],
        }

    # 3) 插到定级核对区之前；整段套上跟上方卡片一样的容器（section.sec > .xref-body），
    #    否则卡片直接挂在 body 下，宽度吃满 1280，比上面几张宽一圈。
    pos = page.find("<!--GRADEZONE-B-->")
    if pos < 0:
        raise SystemExit("找不到 GRADEZONE-B，位置变了")
    page = (page[:pos] + MARK_B + "\n"
            + '<section class="sec" style="padding-top:0;padding-bottom:0"><div class="xref-body">' + "\n"
            + "\n".join(blocks) + "\n"
            + "</div></section>" + "\n"
            + MARK_E + "\n" + page[pos:])

    # 4) xfData：删旧键，加新键
    m = re.search(r'(<script type="application/json" id="xfData">)(.*?)(</script>)', page, re.S)
    if not m:
        raise SystemExit("页面上找不到 #xfData")
    data = json.loads(m.group(2))
    for k in ("P26", "P27", "P28", "P29", "P30"):
        data["groups"].pop(k, None)
    # P29/P30 删卡后，这两份正例数据也不再挂任何卡
    for k in ("张先生·南宁", "王先生·无锡", "客户·张家口", "客户·山东", "客户·西藏"):
        data["good"].pop(k, None)
        data["bad"].pop(k, None)
    # 唐先生那份数据原来挂在 P28 上，改到 P26，03/06/08 三个组的 marks 保留
    tg = data["good"].get("唐先生·浏阳")
    if tg and "P28" in (tg.get("marks") or {}):
        tg["marks"]["P26"] = tg["marks"].pop("P28")
    data["good"].update(payload["good"])
    data["groups"].update(payload["groups"])
    data["bad"].update(payload["bad"])
    js = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    for old, rep in (("咨询老师成伟", "咨询老师"), ("成伟", "招生老师"),
                     ("席睿", "招生老师"),
    ("阿明", "客户"),
    ("哥，不好意思在家有事比较忙，没及时回", "不好意思在家有事比较忙，没及时回"), ("阿睿", "招生老师"),
    # 客户在完整版里自报的名字（老师问「怎么称呼」后回的那句）
    ("张明", "张先生"), ("刘天龙", "刘先生"),
    # 旧数据里「我叫席睿，你可以叫我阿睿」已被替换成「我叫招生老师…」，读起来像复读
    ("我叫招生老师，你可以叫我招生老师", "我是这边的招生老师")):
        if old in js:
            print("清掉数据里的真名：%s" % old)
            js = js.replace(old, rep)
    assert "-->" not in js, "数据里出现 -->，会把注释提前闭合"
    page = page[:m.start(2)] + js + page[m.end(2):]

    print("\n页面 %d → %d 字符（%+d）" % (len(orig), len(page), len(page) - len(orig)))
    if a.dry:
        io.open(PAGE + ".dry", "w", encoding="utf-8").write(page)
        print("dry-run 写到 %s.dry" % os.path.basename(PAGE))
        return 0

    d = os.path.join(BACK, "重做四问卡_" + dt.datetime.now().strftime("%Y%m%d-%H%M%S"))
    os.makedirs(d, exist_ok=True)
    io.open(os.path.join(d, "定级探需.改前.html.bak"), "w", encoding="utf-8").write(orig)
    io.open(PAGE, "w", encoding="utf-8").write(page)
    print("已写入，备份在", d)
    return 0


if __name__ == "__main__":
    sys.exit(main())
