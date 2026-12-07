# -*- coding: utf-8 -*-
"""把四问卡 P26/P27/P28 的左栏「待优化反例」换成「四问只落到 0~1 项」的会话。

**只在原位换左栏**：卡的位置、右栏正例、图片、你手改的内容一律不动。
（SIWEN 块已被你清空、卡搬到了块外，所以不能再跑 重做四问卡.py 整段重建。）

- P26 ← 167946 快退伍（164 条，四问只落「想做教练」）
- P27 ← 162870 到过校区、时间安排不过来（56 条，四问 0 项）
- P28 ← 164205 大学生寒假拆开学（37 条，四问 0 项）

幂等：每张卡的 scene / 条数 / 左栏两块 / xfData 都是按锚点定位后整体替换。
"""
import argparse
import datetime as dt
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "_状态"))
sys.path.insert(0, os.path.join(HERE, "工具"))
sys.stdout.reconfigure(encoding="utf-8")

import 重做四问卡 as Q          # noqa: E402  复用 cn_time / mask / article_end
import 鲁班对照取数 as RC        # noqa: E402

PAGE = os.path.join(HERE, "定级探需(可用于案例分享).html")
BACK = os.path.join(HERE, "_备份")

# 原文「我是体德招生老师 成伟」：必须排在「成伟 → 招生老师」之前，否则变成「招生老师 招生老师」
Q.REPL.insert(0, ("招生老师 成伟", "招生老师"))

# 这三条会话里出现的老师自称，补进脱敏表
Q.REPL.extend([
    ("子渝老师", "招生老师"),
    ("子渝", "招生老师"),
    ("小威", "招生老师"),
    ("晓权", "客户"),
    # P27 反例里老师引用客户的 4 句，原文前缀是「秋：」
    ("秋：", "客户："),
    # P27 反例（162870）：客户本名、老师本名、「胡兄/培伟兄弟」这类称呼、客户发过的手机号
    ("邓成伟", "招生老师"),
    ("培伟兄弟", "兄弟"),
    ("胡培伟", "客户"),
    ("培伟，", "兄弟，"),
    ("胡兄", "兄弟"),
    ("伟兄", "兄弟"),
    ("17347481950", "手机号不予展示"),
    # P28 反例（164205）：老师本名 + 客户自报姓氏
    ("杨旭", "招生老师"),
    ("我姓白，叫我小白就行", "叫我小白就行"),
])

CARDS = {
    "P26": {
        "key": "ccdb3eacabefc8058275f79d67a00fea",
        "scene": ("同样的处境：<b>都在说「我想当教练」——一个 13 条问全、6 天后交 500 定金；"
                  "一个 164 条只问了一句「什么时候退伍」</b>"),
        "picks": [
            ("我先把我们的课程内容给咱们介绍一下哈", False),
            ("体德课程三个月分为四个阶段", False),
            ("我们上课时间正常是早上", False),
            ("费用呢", False),
            ("我是快退伍了", False),
            ("我把价格表发给咱们看一下", False),
            ("咱们大概什么时候退伍哈", True),
            ("明年三月退", False),
            ("那我想当个健身教练就学第二种比较好是吧", True),
            ("我把证书的情况大概跟你说一下哈", False),
            ("什么时候可以上课", True),
            ("那你到时候就上3月的班级", False),
            ("到时候过完年", False),
            ("交500块钱订金", False),
            ("我只要没事我就来", False),
        ],
        "point": ("164 条里四问只落了一项：问了「什么时候退伍」，训练经历、退伍后想做什么、"
                  "能不能来，一句没问。客户自己说出「想当个健身教练」，接着问「什么时候可以上课」，"
                  "老师两次都接成证书和班期。后面全是优惠、定金，最后靠发表情维持。"),
        "verdict": ("结局：客户「我只要没事我就来」「你每个月联系我一下」——"
                    "没交定金，也没定到哪一期"),
        "marks": ["咱们大概什么时候退伍哈",
                  "那我想当个健身教练就学第二种比较好是吧",
                  "什么时候可以上课"],
    },
    "P27": {
        "key": "df465ead7abcba500fd032ebf6a54fb8",
        "scene": ("同样的处境：<b>都在说「时间还没到」——一个被问出为什么是明年 6 月、卡的是离职还是钱；"
                  "一个到过校区，全程只有资料，客户说「我跟家里商量了」才问一句「有什么顾虑」</b>"),
        "picks": [
            ("今天到校参观应该了解得差不多了吧", False),
            ("我们是3＋9的课程体系", False),
            ("我把课程、费用、就业这块把资料发给你哈", False),
            ("最后就是就业了", False),
            ("考虑的怎么样呢，可以定下来了不？", False),
            ("我决定好了告诉你", False),
            ("后面我再联系你吧", False),
            ("我跟家里人商量了", True),
            ("这期不过去了", False),
            ("是有什么顾虑吗？", True),
            ("没有什么顾虑呢 我自己时间安排没过来", True),
        ],
        "point": ("客户已经到校区参观过，四问还是 0 项。56 条里老师发了 14 条资料："
                  "课程体系、证书价目、宿舍、食堂、就业推荐、学院视频；问出口的只有「在忙么」和「考虑的怎么样」。"
                  "等客户说「我跟家里人商量了、这期不过去了」，老师才第一次问「是有什么顾虑吗」——"
                  "这时候问，客户只会回「没有什么顾虑，我自己时间安排没过来」。"
                  "练没练过、现在做什么、为什么想学、三个月脱不脱得开，一句都没落地。"),
        "verdict": ("结局：客户「后面我再联系你吧」「现在还不清楚」→ 老师继续发名额和优惠，没回"),
        "marks": ["我跟家里人商量了",
                  "是有什么顾虑吗？",
                  "没有什么顾虑呢 我自己时间安排没过来"],
    },
    "P28": {
        "key": "a447c25d491b365f1a32cb3ff034fc5d",
        "scene": ("同样的处境：<b>都是「现在来不了」——一个被问出「那你什么时候能走」，"
                  "当天就去跟老板提了辞职；一个说「寒假只有三个月」，老师先推了 499 的线上课</b>"),
        "picks": [
            ("同学，你没有去过健身房的话，建议看看我们的线上课", True),
            ("499元永久观看权限", False),
            ("有没有时间上稍微短一点的课程", False),
            ("同学，你现在人是在哪个城市哇", False),
            ("寒假一共就三个月", False),
            ("在辽宁省", False),
            ("就是把三个月拆分开是吗", False),
            ("而且你现在来不了", True),
            ("这个费用里包括食宿吗", False),
            ("我再考虑一下报不报，费用也不少", False),
            ("我得和家里商量一下", True),
            ("好滴", False),
        ],
        "point": ("客户上来发了两张图，老师第一句就是「你没有去过健身房的话，建议看看我们的线上课」——"
                  "还没问，先替客户把身份定了。37 条里四问 0 项：问过的只有「在哪个城市」和「怎么称呼」。"
                  "客户自己把手里的牌全摊开了：寒假一共三个月、在辽宁、想拆成两个假期学、"
                  "还追着问费用含不含食宿，最后「费用也不少，我得和家里商量一下」。老师回「好滴」，没有下一句。"),
        "verdict": ("结局：客户「我再考虑一下报不报」「我得和家里商量一下」→ 老师回「好滴」，之后再没问过一句"),
        "marks": ["没有去过健身房的话",
                  "而且你现在来不了",
                  "我得和家里商量一下"],
    },

}


def div_end(s, start):
    """从 <div 起点做 depth 配对，返回闭合 </div> 之后的位置。"""
    i = start + 4
    depth = 1
    while True:
        a = s.find("<div", i)
        b = s.find("</div>", i)
        if b < 0:
            return -1
        if 0 <= a < b:
            depth += 1
            i = a + 4
        else:
            depth -= 1
            i = b + 6
            if depth == 0:
                return i


def find_row(rows, frag, after=0):
    for i in range(after, len(rows)):
        if frag in (rows[i].get("message_text") or ""):
            return i
    return -1


def clean(t):
    """脱敏 + 引用回复的 ------ 换成 ↪（跟页面其它卡一致）。撤回的消息保留原文。"""
    t = Q.mask(t)
    t = t.replace(" ------ ", " ↪ ")
    return t


def esc(s):
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def build_side(rows, spec):
    """返回 (要点版 HTML, 完整版数据, 标框在整段里的下标)"""
    hits, p = [], 0
    for frag, mark in spec["picks"]:
        i = find_row(rows, frag, p)
        if i < 0:
            raise SystemExit("%s 定位不到：%s" % (spec_key(spec), frag))
        p = i + 1
        hits.append((i, mark))

    out = ['<div class="xr-ms">']
    for i, mark in hits:
        r = rows[i]
        who = "s" if (r.get("sender_role") == "员工") else "c"
        t = Q.cn_time(r.get("message_at")).replace(" ", " ", 1)
        txt = esc(clean(r.get("message_text")))
        out.append('<div class="xr-row %s"><div class="xr-w2">%s　%s</div>'
                   '<div class="xr-bub%s">%s</div></div>'
                   % (who, "老师" if who == "s" else "客户", t, " bad" if mark else "", txt))
    out.append("</div>")

    full_m = [["s" if r.get("sender_role") == "员工" else "c",
               Q.cn_time(r.get("message_at")),
               clean(r.get("message_text")), "文本"] for r in rows]

    marks = []
    for frag in spec["marks"]:
        idx = None
        for i, r in enumerate(rows):
            if frag in (r.get("message_text") or ""):
                idx = i
                break
        if idx is None:
            raise SystemExit("%s 完整版标框定位不到：%s" % (spec_key(spec), frag))
        marks.append([idx, 2])

    data = {"n": len(full_m), "m": full_m, "marks": marks}
    return "".join(out), data, len(hits)


def spec_key(spec):
    return spec.get("_no", "?")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()

    page = io.open(PAGE, encoding="utf-8").read()
    orig = page

    m0 = re.search(r'id="xfData">(.*?)</script>', page, re.S)
    if not m0:
        raise SystemExit("找不到 #xfData")
    data = json.loads(m0.group(1))

    for no, spec in CARDS.items():
        spec["_no"] = no
        rows = RC.conv(spec["key"])
        side_html, bad_data, nb = build_side(rows, spec)
        print("%s：会话 %d 条 / 要点版 %d 条 / 标框 %d 处"
              % (no, len(rows), nb, len(spec["marks"])))

        # ── 定位这张卡 ──
        st = page.find('<article class="xr" data-xno="%s">' % no)
        if st < 0:
            raise SystemExit("页面上找不到卡 %s" % no)
        en = Q.article_end(page, st)
        card = page[st:en]

        # ① scene
        scene_new = '<p class="xr-scene">%s</p>' % spec["scene"]
        card2, n_scene = re.subn(r'<p class="xr-scene">.*?</p>', scene_new, card, count=1)
        if n_scene != 1:
            raise SystemExit("%s 的 scene 替换失败" % no)

        # ② 左栏要点版：<div class="xr-col bad">…</div>
        bs = card2.find('<div class="xr-col bad">')
        if bs < 0:
            raise SystemExit("%s 找不到左栏" % no)
        be = div_end(card2, bs)
        bad_new = ('<div class="xr-col bad"><h3>当时这么说 <span>未达标 · 系统判定关联原话</span></h3>'
                   + side_html
                   + '<p class="xr-note"><b>问题在哪　</b>%s</p>' % spec["point"]
                   + '<p class="xr-vd">%s</p></div>' % spec["verdict"])
        card2 = card2[:bs] + bad_new + card2[be:]

        # ③ 左栏完整版框
        fs = card2.find('<div class="xfcol bad">')
        if fs < 0:
            raise SystemExit("%s 找不到完整版左栏" % no)
        fe = div_end(card2, fs)
        full_new = ('<div class="xfcol bad">\n'
                    '<div class="xfchd"><b>当时这么说</b><span>完整 %d 条</span>'
                    '<button type="button" class="xfjump" data-xjump="bad">跳到对照处</button></div>\n'
                    '<div class="xfchat" data-xside="bad"></div>\n'
                    '<p class="xffoot">来源：鲁班质检会话原文 · 时间按库内记录</p>\n'
                    '<p class="xfnote"><b>问题在哪　</b>%s</p>\n'
                    '<p class="xfvd">%s</p>\n'
                    '</div>' % (len(rows), spec["point"], spec["verdict"]))
        card2 = card2[:fs] + full_new + card2[fe:]

        # ④ 卡头条数 = 左 + 右
        grp = data["groups"].get(no) or {}
        good = data["good"].get(grp.get("good") or "") or {}
        # 要点版右栏的条数只能从 HTML 数：xfData 里 good 只存完整版（m/n），没有 msgs
        gs = card2.find('<div class="xr-col good">')
        n_good_slim = card2[gs:div_end(card2, gs)].count('class="xr-row ') if gs >= 0 else 0
        n_good_full = good.get("n") or 0
        slim_total = nb + n_good_slim
        full_total = len(rows) + n_good_full
        card2, n1 = re.subn(r'(data-xmode="slim">要点版<b>)\d+(</b>条)',
                            r"\g<1>%d\g<2>" % slim_total, card2, count=1)
        card2, n2 = re.subn(r'(data-xmode="full">完整版<b>)\d+(</b>条)',
                            r"\g<1>%d\g<2>" % full_total, card2, count=1)
        if n1 != 1 or n2 != 1:
            print("  ! %s 卡头条数没改到（slim %d / full %d）" % (no, n1, n2))

        page = page[:st] + card2 + page[en:]
        data["bad"][no] = bad_data

    # ── 写回 xfData ──
    js = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    assert "-->" not in js, "数据里出现 -->，会把注释提前闭合"
    m = re.search(r'(<script type="application/json" id="xfData">)(.*?)(</script>)', page, re.S)
    page = page[:m.start(2)] + js + page[m.end(2):]

    print("\n页面 %d → %d 字符（%+d）" % (len(orig), len(page), len(page) - len(orig)))
    if a.dry:
        io.open(PAGE + ".dry", "w", encoding="utf-8").write(page)
        print("dry-run 写到 %s.dry" % os.path.basename(PAGE))
        return 0

    d = os.path.join(BACK, "换四问左栏_" + dt.datetime.now().strftime("%Y%m%d-%H%M%S"))
    os.makedirs(d, exist_ok=True)
    io.open(os.path.join(d, "定级探需.改前.html.bak"), "w", encoding="utf-8").write(orig)
    io.open(PAGE, "w", encoding="utf-8").write(page)
    print("已写入，备份在", d)
    return 0


if __name__ == "__main__":
    sys.exit(main())
