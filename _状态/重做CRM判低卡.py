# -*- coding: utf-8 -*-
"""《定级探需》页最底部「CRM 判低了」四条实案。

口径（用户 2026-12-04 定）：只看 CRM 判得比对话低的那一类
    —— 老师自己在 CRM 里填了低意向，客户在对话里已经是高意向。
    危害不是「填错一个字段」，是这个人下一次排跟进顺序时排在后面，
    没有人按高意向的标准去对他（不锁名额、不接顾虑、不催存钱进度）。

数据：鲁班 tide_metric_evidence（Q_S2 / 未达标准 / grade_check.mismatch）
     + tide_message_detail 整段原文，逐字不改。
筛选：24 条 CRM 定级差异 → 7 条 crm_grade 低于 dialogue_grade → 读原文选 4 条
     （两条 B→A、两条 C→B，四问都能在气泡里指到）。

幂等：<!--CRMDIFF-B/E--> 包块；xfData 里 type=="CRM 差异" 的组与 good 先全清再写。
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
RED = "#B42318"

CARDS = [
    {
        "no": "P29", "clue": 166848, "who": "客户·郴州刘先生",
        "key": "e9a9bb65a2a2bb18236955b10dfca787",
        "crm": "B", "dlg": "A", "gap": "判低一档",
        "scene": ('11-09 – 11-10 · 114 条（要点版 {ns} 条）· 两天聊完，客户自己报了身高体重、算了学费、说带朋友一起来 · '
                  '<b>CRM 判 B，对话判 A</b>'),
        "groups": [
            ("想做教练", "客户第一句就答了「教练」，老师下一句才问「是想学教练还是提升健身水平」——问在答案之后", [2, 3]),
            ("训练经历 + 职业状态 + 接受线下",
             "老师发了一张信息表，客户一次答全：188 / 180 斤 / 22 岁 / 目前无业 / 练过 4 个月 / 可以外地 / 明年夏天来",
             [11, 12, 13]),
            ("高意向落点",
             "客户自己算过学费 3 万、「今年肯定不去，年后一定去」，最后一句：「百分之 90 确定走健身教练这条路」"
             "「到时我们找你办入学交学费」，还带一个退伍军人的朋友一起",
             [62, 108, 109]),
        ],
        "mark2": [109],
        "note": ('四问都问到，而且四项全是有利答案：练过 4 个月、目前无业随时能来、明年夏天来、想做教练。'
                 '客户连学费都自己算好了，说年后一定去，还要带朋友一起交。CRM 里是 B——'
                 '按 B 的跟法，这 8 个月就是等他自己想起来。'),
        "judge": '客户都说「到时找你办入学交学费」了，CRM 还停在 B。下一次排跟进，他就排在一个只问过价的人后面。',
        "rep": [("体德智训—成伟(邓成伟)", "招生老师"), ("邓成伟", "招生老师"),
                ("成伟", "招生老师"), ("邓哥", "老师")],
    },
    {
        "no": "P30", "clue": 165838, "who": "客户·黑龙江小张",
        "key": "fe62d75020643b0bcbd238ea6288ee4c",
        "crm": "C", "dlg": "B", "gap": "判低一档",
        "scene": ('11-04 单日 · 84 条（要点版 {ns} 条）· 20 岁，在自家传媒公司上班 · '
                  '<b>CRM 判 C，对话判 B</b>'),
        "groups": [
            ("接受线下",
             "老师问「咱们是只想系统学习锻炼么」，客户先答「想去线下」；老师问「在上学还是工作」，客户「工作」，又补一句「我也能去」",
             [6, 9, 18, 20, 21]),
            ("训练经历",
             "老师问「之前有接触过健身吗」，客户「健身房去过」；再问「练了多长时间」，客户「一个多月」，还说买过 10 节私教课",
             [32, 33, 58, 60, 68, 70]),
            ("想做教练（这一问答的是不做）",
             "客户自己把话说死：「要是不当教练的话」「练好了不考证，可不可以参加比赛、身材展示」；老师追问「只想来锻炼增肌是吗」，客户「是的」",
             [47, 48, 52, 53]),
            ("结局", "客户「那你先忙吧，等我确定的话再联系你可以吧」", [74]),
        ],
        "mark2": [53],
        "note": ('四问都问到：训练经历（健身房一个多月、买过 10 节私教）、职业状态（做传媒，自己家的行业）、'
                 '接受线下（「想去线下」「我也能去」）、想做教练（「不当教练」，只想来锻炼增肌）。'
                 '前两项加起来够 B，CRM 里写的是 C。这条判低的损失不是「错过成交」——客户本来就不当教练；'
                 '损失在跟法：按 C 跟，下一次找他聊的还是价格，而他真正想知道的是「练三个月身材能变成什么样」。'),
        "judge": '四问都问到，还要看答案的方向。这条 CRM 少算了一项，但客户不当教练——判低一档，错的是跟法。',
        "rep": [("邓杰均", "招生老师"), ("杰均", "招生老师")],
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
    # 按组号分键：JS 里取 (t.marks||{})[no]，给 list 一句都标不上
    return {"n": len(rows), "m": m, "marks": {card["no"]: marks},
            "tags": {card["no"]: {}}, "notes": {card["no"]: notes}}


def build(page):
    # 1) 摘旧块，连前面补进来的换行一起吃掉（否则每跑一次多一个空行）
    st, en = page.find(MARK_B), page.find(MARK_E)
    if st >= 0 and en > st:
        st2 = st
        while st2 > 0 and page[st2 - 1] == "\n":
            st2 -= 1
        page = page[:st2] + page[en + len(MARK_E):]

    m = re.search(r'(<script type="application/json" id="xfData">)(.*?)(</script>)', page, re.S)
    data = json.loads(m.group(2))

    # 2) 清上一版这一节留下的所有组（编号和客户名都可能变），只认 type
    keep = {c["who"] for c in CARDS}
    for no in [k for k, g in list(data["groups"].items()) if (g or {}).get("type") == "CRM 差异"]:
        old = data["groups"].pop(no) or {}
        who = old.get("good")
        if who and who not in keep:
            data["good"].pop(who, None)

    blocks = []
    for card in CARDS:
        rows = RC.conv(card["key"])
        ns = sum(len(g[2]) for g in card["groups"])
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
                "no": card["no"], "who": card["who"], "color": RED,
                "crm": card["crm"], "dlg": card["dlg"], "gap": card["gap"],
                "scene": card["scene"].replace("{ns}", str(ns)), "ns": ns, "nf": len(rows),
                "slim": slim_html(card, rows), "note": card["note"], "judge": card["judge"],
            })
        data["good"][card["who"]] = full_data(card, rows)
        data["groups"][card["no"]] = {"bad": "", "good": card["who"], "type": "CRM 差异"}
        print("%s %s：要点 %d 条 / 完整 %d 条" % (card["no"], card["who"], ns, len(rows)))

    head = (
        MARK_B + "\n"
        '<div class="gd-hd"><span class="gd-src">第三点 · 标准第③条「系统内定级与对话内容一致」· 只看向下判错的那一半</span></div>\n'
        '<h2>CRM 判低了：一条把高意向当成 B，一条少算了一项</h2>\n'
        '<p class="gd-lead">本批 1311 条定级探需会话里，看板标出「CRM 定级差异」<b>24 条</b>，'
        '其中 <b>7 条是 CRM 判得比对话低</b>——老师填的是低意向，对话里客户答到的项更多。'
        '下面两条都四问问全了，但损失不一样：一条是客户已经在问「怎么来」，CRM 里还是 B；'
        '一条是客户明说不当教练，CRM 少算了一项判成 C。</p>\n'
    )
    tail = ('<p class="gd-key"><b>合起来看　</b>第一条丢的是本来能成的人：客户都说「到时找你办入学交学费」了，'
            'CRM 还停在 B，下一次排跟进就排在一个只问过价的人后面。'
            '第二条丢的是力气：客户只来练身材，CRM 少算一项判成 C，下一次按 C 跟，聊的还是价格。'
            '<b>判低一档，先分清丢的是人还是力气。</b></p>\n'
            + MARK_E)

    # 先写 xfData（位置按原 page 算），再插 HTML——反过来 JSON 会写到错位
    js = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    page = page[:m.start(2)] + js + page[m.end(2):]

    pos = page.find("<!--GRADEZONE-E-->")
    if pos < 0:
        raise SystemExit("找不到 GRADEZONE-E")
    sec = page.rfind("</section>", 0, pos)
    if sec < 0 or pos - sec > 40:
        raise SystemExit("GRADEZONE-E 前的 </section> 位置异常：%d / %d" % (sec, pos))
    page = page[:sec] + head + "\n" + "\n".join(blocks) + "\n" + tail + "\n" + page[sec:]

    # 页脚那句从「五条」改成「四条」
    for f_old in ('见页面最下「定级核对」两条实案与「CRM 定级差异」五条',
                  '见页面最下「定级核对」两条实案与「CRM 判低了」两条'):
        if f_old in page:
            page = page.replace(f_old, '见页面最下「定级核对」两条实案与「CRM 判低了」两条', 1)
            break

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
