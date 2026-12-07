# -*- coding: utf-8 -*-
"""在《定级探需》页最底部（定级核对之后）加「CRM 定级差异 · 四问都问全」5 条实案。

数据来源：鲁班接口 tide_metric_evidence（Q_S2、未达标准、grade_check.mismatch=true）
        + tide_message_detail（整段原文，逐字不改）。
筛选口径：看板「全部结果 × CRM 定级差异」24 条 → 四问全部问到的 10 条 → 人工读原文挑 5 条，
        每条四项都能在气泡里指到老师那句问句。

幂等：<!--CRMDIFF-B/E--> 包块，重跑先摘；xfData 里 P29–P33 与对应 good 键先删后写。
"""
import datetime as dt
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "工具"))
sys.path.insert(0, os.path.join(HERE, "_状态"))
sys.stdout.reconfigure(encoding="utf-8")

import 鲁班对照取数 as RC  # noqa: E402

PAGE = os.path.join(HERE, "定级探需(可用于案例分享).html")
MARK_B = "<!--CRMDIFF-B-->"
MARK_E = "<!--CRMDIFF-E-->"
BLUE, BLUE_L = "#2563EB", "#E8EFFF"

# ---------------------------------------------------------------- 五条卡
# groups：[(要点条标题, 要点条说明, [消息下标...]), ...]  下标按整段会话升序
CARDS = [
    {
        "no": "P29", "clue": 161856, "who": "客户·成都电子厂", "key": "d2fac2b1141e4cdb0b4b04def4bb3af4",
        "crm": "B", "dlg": "D", "gap": "差两档", "color": "#B42318",
        "scene": ('10-15 – 10-20 · 98 条（要点版 9 条）· 四问都在 10-15 那半小时里问完，'
                  '10-20 只是回访 · <b>CRM 判 B，对话判 D</b>'),
        "groups": [
            ("训练经历", "客户自己先说「我是 0 基础的」，老师顺着问「你是想提升训练水平是嘛」", [5, 6, 8]),
            ("接受线下 + 职业状态",
             "老师问「有时间来学习吗」，紧接着问「在工作还是上学」——客户答「在工作」，又补一句「没有时间和金钱」", [46, 47, 48, 49]),
            ("想做教练", "四天后回访才问「不考虑转行做教练嘛」，客户两个字：「不考虑」", [89, 93]),
        ],
        "mark2": [49, 93],
        "note": ('四项全问到，但没有一项是有利答案：0 基础、在成都电子厂上班、不考虑转行、没时间也没钱。'
                 'CRM 停在 B——客户从头到尾没说过一句「我想来」。'),
        "judge": '客户把「不考虑」说出口，CRM 就该往下走。留在 B，下一次跟进就花在一个已经说不的人身上。',
        "rep": [("何佳鸿", "（报姓名）"), ("还旧痕", "客户"),
                ("体德招生老师 梓毅", "体德招生老师"), ("梓毅", "招生老师")],
    },
    {
        "no": "P30", "clue": 166285, "who": "客户·高三学生", "key": "57d80ea0b55abd01be634c1fc12ce6d6",
        "crm": "A", "dlg": "C", "gap": "差两档", "color": "#B42318",
        "scene": ('11-06 – 11-13 · 63 条（要点版 8 条）· 客户 18 岁，读高三 · '
                  '<b>CRM 判 A，对话判 C</b>'),
        "groups": [
            ("训练经历", "老师问「现在有没有健身基础」，客户答「没有」", [3, 6]),
            ("想做教练", "老师问「想做健身教练还是提升健身水平」，客户答「单纯减脂增肌」", [8, 10]),
            ("职业状态 + 接受线下",
             "老师问「现在是在上学嘛」，客户答「高三」；老师介绍三个月线下，客户接「毕业去」", [25, 27, 34, 37]),
        ],
        "mark2": [10],
        "note": ('四问都问到了：有没有基础（没有）、做教练还是练身材（单纯减脂增肌）、在上学吗（高三）、'
                 '线下（毕业去）。客户三次都在说「我不是来当教练的」，CRM 填的是 A。'),
        "judge": 'CRM 的 A 要客户自己说出「要做教练、能来」，不是老师问得多、聊得久。',
        "rep": [("李维刚的", ""), ("烨烨老师", ""), ("张谭烨", "招生老师"), ("强：", "客户：")],
    },
    {
        "no": "P31", "clue": 166710, "who": "客户·杭州游泳教练", "key": "fa403e001be894224aca5c9afc80a52e",
        "crm": "A", "dlg": "C", "gap": "差两档", "color": "#B42318",
        "scene": ('11-09 – 11-11 · 182 条（要点版 11 条）· 从证书问到就业城市，聊了两天 · '
                  '<b>CRM 判 A，对话判 C</b>'),
        "groups": [
            ("想做教练 + 接受线下",
             "开场一句问两件：「想了解线下教练班课程吗」，客户答「想从事健身教练这个行业」", [1, 3]),
            ("训练经历", "老师问「之前从来没接触过健身吗」，客户答「是的」——零基础", [6, 7]),
            ("职业状态", "老师问「现在自己在上班不」，客户用一条语音答了，老师复述「做游泳教练」", [114, 118, 120]),
            ("结局", "客户两次说「不急」，11-11 说「暂时不去了 谢谢」", [157, 162, 163, 180]),
        ],
        "mark2": [157, 180],
        "note": ('四问全问到，客户也全答了：想从事这行、零基础、在做游泳教练、问三个月多久。'
                 '但两次都是「计划着 不急」，11-11 说「暂时不去了 谢谢」。CRM 是 A。'),
        "judge": '四问齐不等于 A。他什么时候能来，没落到一个日子，就还是 C。',
        "rep": [("🐬 HAPPY.张奎武：", "客户："), ("彭自扬", "招生老师"), ("彭老师", "招生老师")],
    },
    {
        "no": "P32", "clue": 167683, "who": "客户·北京应届生", "key": "75deebf1a1e6f1566fd9c78332153894",
        "crm": "B", "dlg": "A", "gap": "差一档", "color": "#B54708",
        "scene": ('11-14 – 11-16 · 144 条（要点版 10 条）· 客户在北京奶茶店实习，明年 7 月毕业 · '
                  '<b>CRM 判 B，对话判 A</b>'),
        "groups": [
            ("训练经历", "老师问「自己训练基础吗」，客户答「学过一年拳击，健身房没怎么去过」", [5, 11]),
            ("职业状态", "老师问「怎么突然想转行」，客户答「大学实习期，年前在奶茶店上班」", [16, 19]),
            ("接受线下", "老师问「还是要你毕业才能过来」，客户答「打算年后过去培训」", [25, 26]),
            ("想做教练", "老师问「想做教练这个想法有没有跟家里聊过」，客户答「昨天聊过」", [72, 77]),
            ("客户自己补的两句", "学费自己攒，来之前还想先看环境", [90, 91]),
        ],
        "mark2": [26, 91],
        "note": ('四问全问到：学过一年拳击、在奶茶店上班、年后过去培训、想做教练的想法跟家里聊过。'
                 '客户要自己攒学费，还想先来看环境。CRM 只给了 B。'),
        "judge": '客户说「年后过去培训」「攒够学费」的时候，CRM 就该往上调。填低了，下一次跟进排在别人后面。',
        "rep": [("豆包：", "客户："), ("豆包", "同学"), ("张梓龙", "招生老师"), ("梓龙", "招生老师")],
    },
    {
        "no": "P33", "clue": 164581, "who": "客户·衡阳大学生", "key": "37c9a6bf290ea20bec412b9dcabcf218",
        "crm": "C", "dlg": "B", "gap": "差一档", "color": "#B54708",
        "scene": ('10-29 15:48 – 17:26 · 30 条（要点版 12 条）· 一条半小时的会话，四问全在里面 · '
                  '<b>CRM 判 C，对话判 B</b>'),
        "groups": [
            ("想做教练", "开场问「想了解健身教练课程哈」，客户答「我最近想考个新国职的证」——考证，不是入行", [0, 1]),
            ("接受线下", "老师问「单考还是参加三个月线下」，客户答「太久了吧三个月」", [2, 4]),
            ("训练经历", "老师问「训练多久啦」，客户答「1 个月吧」", [7, 9]),
            ("职业状态", "老师问「还在职工作嘛」，客户答「嗯」，前一句自己说了「读大学」", [13, 14, 15, 16]),
            ("结局", "客户「只有周末有空」，老师自己收口「那确实时间对不上了」", [27, 29]),
        ],
        "mark2": [1, 4, 27],
        "note": ('四问全问到：训练 1 个月、在读大学、想考个新国职的证、三个月太久。客户只考证、不当教练、'
                 '只有周末有空。<b>这一条 CRM 的 C 是对的</b>，是对话判高了——「考证」被当成了「想入行」。'),
        "judge": '差异不都是 CRM 的错。「想考个证」和「想当教练」是两件事，填 CRM 时别混。',
        "rep": [("C.嘉：", "客户："), ("莫炼芳", "招生老师"), ("莫莫老师", "招生老师"), ("C.嘉", "客户")],
    },
]


def cn_time(s):
    try:
        t = dt.datetime.fromisoformat((s or "").replace("Z", "+00:00")) + dt.timedelta(hours=8)
        return t.strftime("%m-%d %H:%M")
    except Exception:
        return (s or "")[5:16].replace("T", " ")


def kind(t):
    t = t or ""
    if t.startswith("[图片]"):
        return "图片"
    if t.startswith("[表情]"):
        return "表情"
    if t.startswith("[语音]") or re.match(r"^\d+''\s*转文字", t):
        return "语音"
    if t.startswith("http"):
        return "链接"
    if "企业商品图册" in t[:12] or t.endswith("笔记") or "目标链接未解析" in t:
        return "文件"
    return "文本"


def mask(t, reps):
    t = t or ""
    for a, b in reps:
        if a:
            t = t.replace(a, b)
    return t.strip()


def esc(s):
    return (s or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def slim_html(card, rows):
    out = []
    for head, desc, idxs in card["groups"]:
        out.append('<div class="xr-band" style="color:%s;background:%s;border-left-color:%s">'
                   '<b>%s</b> %s</div>' % (BLUE, BLUE_L, BLUE, esc(head), esc(desc)))
        for i in idxs:
            r = rows[i]
            c = r.get("sender_role") != "员工"
            txt = mask(r.get("message_text"), card["rep"])
            media = kind(txt) in ("图片", "表情", "文件", "链接", "语音")
            out.append('<div class="xr-row %s"><div class="xr-w2">%s　%s</div>'
                       '<div class="xr-bub%s">%s</div></div>'
                       % ("c" if c else "s", "客户" if c else "老师", esc(cn_time(r.get("message_at"))),
                          " img" if media else "", esc(txt)))
    return '<div class="xr-ms">%s</div>' % "".join(out)


def full_data(card, rows):
    m = [[("c" if r.get("sender_role") != "员工" else "s"),
          cn_time(r.get("message_at")),
          mask(r.get("message_text"), card["rep"]),
          kind(mask(r.get("message_text"), card["rep"]))] for r in rows]
    used = set()
    for _, _, idxs in card["groups"]:
        used.update(idxs)
    marks = [[i, 1] for i in sorted(used) if i not in card["mark2"]]
    marks += [[i, 2] for i in card["mark2"]]
    marks.sort()
    notes = [{"i": idxs[0], "k": "1", "t": ("%s　%s" % (head, desc))}
             for head, desc, idxs in card["groups"]]
    # 按组号分键：JS 里是 (t.marks||{})[no]，给成列表就一句都标不上
    return {"n": len(rows), "m": m, "marks": {card["no"]: marks},
            "tags": {card["no"]: {}}, "notes": {card["no"]: notes}}


def build(page):
    # 1) 摘旧块 + 清旧数据
    st, en = page.find(MARK_B), page.find(MARK_E)
    if st >= 0 and en > st:
        # 连前面补进来的换行一起吃掉，否则每跑一次多一个空行（第一次差 1 字符就是这么来的）
        st2 = st
        while st2 > 0 and page[st2 - 1] == "\n":
            st2 -= 1
        page = page[:st2] + page[en + len(MARK_E):]

    m = re.search(r'(<script type="application/json" id="xfData">)(.*?)(</script>)', page, re.S)
    data = json.loads(m.group(2))
    for c in CARDS:
        data["groups"].pop(c["no"], None)
        data["good"].pop(c["who"], None)

    blocks, nmap = [], {}
    for card in CARDS:
        rows = RC.conv(card["key"])
        blocks.append(
            '<article class="xr" data-xno="%(no)s">\n'
            '<div class="xr-h"><span class="xr-no">%(no)s</span>'
            '<span class="xr-who">%(who)s × 招生老师</span>'
            '<span class="xr-st" style="background:%(color)s">CRM 判 %(crm)s</span>'
            '<span class="xr-type">%(gap)s</span>'
            '<span class="xr-meta"><span class="xr-lv"><i>对话判</i>%(dlg)s</span></span></div>\n'
            '<p class="xr-scene">%(scene)s</p>\n'
            '<div class="xrmodes"><button type="button" class="xrmode on" data-xmode="slim">要点版<b>%(ns)d</b>条</button>'
            '<button type="button" class="xrmode" data-xmode="full">完整版<b>%(nf)d</b>条</button>'
            '<span class="xrmtip">完整版是这条线索的整段会话，可以往前后翻</span></div>\n'
            '<div class="xr-cols only" data-xmode-pane="slim"><div class="xr-col good">'
            '<h3>对话原文 <span>四问落点 · 按真实时间</span></h3>\n'
            '%(slim)s\n'
            '<p class="xr-note"><b>差在哪　</b>%(note)s</p></div></div>\n'
            '<div class="xfwrap" data-xmode-pane="full" hidden>\n<div class="xfcols one">\n'
            '<div class="xfcol good">\n'
            '<div class="xfchd"><b>完整会话</b><span>%(who)s · 完整 %(nf)d 条</span>'
            '<button type="button" class="xfjump" data-xjump="good">跳到对照处</button></div>\n'
            '<div class="xfchat" data-xside="good"></div>\n'
            '<p class="xffoot">来源：鲁班质检会话原文 · 时间已转北京时间</p>\n'
            '<p class="xfnote"><b>差在哪　</b>%(note)s</p>\n'
            '</div></div>\n'
            '<p class="xflegend"><i class="l1"></i>黄框＝卡里用到的原话'
            '<i class="l2"></i>粗框＝标出的那句<span>单栏滚动，切换不跳页</span></p>\n</div>\n'
            '<p class="xr-jg"><b>记这一句</b>%(judge)s</p>\n'
            '</article>' % {
                "no": card["no"], "who": card["who"], "color": card["color"],
                "crm": card["crm"], "dlg": card["dlg"], "gap": card["gap"],
                "scene": card["scene"], "ns": sum(len(g[2]) for g in card["groups"]),
                "nf": len(rows), "slim": slim_html(card, rows), "note": card["note"],
                "judge": card["judge"],
            })
        data["good"][card["who"]] = full_data(card, rows)
        data["groups"][card["no"]] = {"bad": "", "good": card["who"], "type": "CRM 差异"}
        print("%s %s：要点 %d 条 / 完整 %d 条" % (card["no"], card["who"],
              sum(len(g[2]) for g in card["groups"]), len(rows)))

    head = (
        MARK_B + "\n"
        '<div class="gd-hd"><span class="gd-src">第三点 · 标准第③条「系统内定级与对话内容一致」· 反向核对</span></div>\n'
        '<h2>CRM 定级差异：四问都问全了，CRM 还是判不一样</h2>\n'
        '<p class="gd-lead">本批 1311 条定级探需会话里，按看板「全部结果 × CRM 定级差异」筛出 <b>24 条</b>，'
        '其中四问全部问到的 <b>10 条</b>。下面五条是最能说明问题的——'
        '<b>每一项都是老师开口问的，不是客户自报的</b>。左边是 CRM 里的等级，右边是这段对话能支撑的等级。</p>\n'
    )
    tail = ('<p class="gd-key"><b>合起来看　</b>五条里三条是 CRM 填高、一条填低，还有一条是对话判高、CRM 没错。'
            '填高丢的是跟进力气，填低丢的是本来能成的人；数的是客户答到的项，不是老师问了几个问题。</p>\n'
            + MARK_E)

    # 先写 xfData（位置用原 page 算），再插 HTML —— 反过来会把 JSON 写到错位
    js = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    page = page[:m.start(2)] + js + page[m.end(2):]

    pos = page.find("<!--GRADEZONE-E-->")
    if pos < 0:
        raise SystemExit("找不到 GRADEZONE-E")
    sec = page.rfind("</section>", 0, pos)
    if sec < 0 or pos - sec > 40:
        raise SystemExit("GRADEZONE-E 前的 </section> 位置异常：%d / %d" % (sec, pos))
    page = page[:sec] + head + "\n" + "\n".join(blocks) + "\n" + tail + "\n" + page[sec:]

    # 页脚那句只说「定级核对两条实案」，补上这一节
    f_old = '见页面最下「定级核对」两条实案'
    f_new = '见页面最下「定级核对」两条实案与「CRM 定级差异」五条'
    if f_new not in page and f_old in page:
        page = page.replace(f_old, f_new, 1)

    return page, data


def main():
    page = io.open(PAGE, encoding="utf-8").read()
    out, _ = build(page)
    if "--dry" in sys.argv:
        io.open(PAGE + ".dry", "w", encoding="utf-8").write(out)
        print("dry ->", len(out))
        return
    io.open(PAGE, "w", encoding="utf-8").write(out)
    print("written", len(out))


if __name__ == "__main__":
    main()
