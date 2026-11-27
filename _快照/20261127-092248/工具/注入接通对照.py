# -*- coding: utf-8 -*-
"""把《配置_接通建联对照.json》里的 11 组对照，注入到接通建联页的案例区末尾。

和价值传递页同一套样式（白卡 + 微信式气泡 + 要点版／完整版卡内切换），
区别只有两处：
  1) 四要件（①自我介绍 ②称呼客户 ③说明来意 ④客户回应）而不是形态/出口/落点；
  2) 插入位置是整个案例区（section#c-good）末尾，因为两张正面卡的四件事
     是同一套口径，反例对应的是「要件」不是「某张卡」。

幂等：重复运行先删上次注入的块再插，字节级一致。
安全：写入前自动备份；页面被手改过默认停手，--force 才覆盖。
用户注释掉的组会保持注释（commented_nos）。

用法：
    python 注入接通对照.py
    python 注入接通对照.py --force
"""
import argparse
import io
import json
import os
import re
import sys

import 注入对照块 as inj
import 写入守护 as guard

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(HERE, "接通建联(可用于案例分享).html")
XCFG = os.path.join(HERE, "配置与数据", "配置_接通建联对照.json")
VCFG = os.path.join(HERE, "配置与数据", "配置_接通建联.json")
DATA = os.path.join(HERE, "配置与数据", "数据_接通记录.json")
# 杜先生这条线索的全量原文（242 条 / 32 天）。2026-11-26 起不再单起一块「全记录」，
# 直接并进完整版右栏 —— 读者点「完整版」看到的就是这条线索的全部。
FULL = os.path.join(HERE, "配置与数据", "数据_接通全记录.json")
MARK = "xref-auto"

MEDIA_RE = re.compile(r"^(\[[^\]]+\])+$")

# 完整版右栏里要带黄框的关键节点（金标的那 8 句，下标按 242 条的顺序）。
KEY_NODES = [4, 9, 115, 152, 158, 162, 173, 189]
# 这条卡讲的那一句：「客户说可以等晚点吗」→ 老师只回一句「可以的，兄弟，你到时候联系我」。
PIVOT = 5

STAGE4 = {
    1: ("①自我介绍", "#2563EB"),
    2: ("②称呼客户", "#0E9F6E"),
    3: ("③说明来意", "#D97706"),
    4: ("④客户回应", "#7C3AED"),
}

# 只在这一页生效的补丁：正面整段 17 条比反例长得多，两栏若拉齐左栏会空一大块。
# start 让左栏按自己高度收住；sticky 让反例在滚右栏长对话时一直停在视野里当参照。
CONNECT_CSS = """
/* ---------- 接通页专用：长短不齐时左栏不拉满 ---------- */
.xref .xr-cols{align-items:start}
.xref .xr-col.bad{position:sticky;top:64px}
@media (max-width:880px){
  .xref .xr-col.bad{position:static}
}
/* ---------- 完整版右栏：按天分段的日头（全量 242 条才有） ---------- */
/* 右栏一整条线索 242 条，默认 560px 太憋，这页单独放高一点 */
.xref .xfchat{height:clamp(420px,66vh,720px)}
.xf-dayhd{margin:16px 0 11px;padding:8px 12px 9px;border-radius:8px;
  background:rgba(255,255,255,.88);border-left:4px solid #9AA6B2}
.xf-dayhd b{display:block;font-size:12.5px;color:#3F5675;letter-spacing:.02em;line-height:1.5}
.xf-dayhd span{display:block;margin-top:3px;font-size:11.5px;line-height:1.65;color:#8A8A8A}
/* ---------- 「后来」：这条线索后面怎么了 ---------- */
.xr-later{margin:16px 0 0;padding:12px 15px;border-radius:10px;background:#FBF7EC;
  border:1px solid #EADFC4;font-size:13.5px;line-height:1.8;color:#5C4B29}
.xr-later b{color:#8A6A1F;letter-spacing:.06em;margin-right:7px;font-weight:700}
.xr-later em{font-style:normal;font-weight:700;color:#3C4553}
"""


def item_html(c, nmap=None):
    no, color = STAGE4.get(c.get("stage", 1), ("", "#8C949F"))
    g = c["good"]
    lv = c.get("level") or ""
    lv_html = ('<span class="xr-lv"><i>意向</i>%s</span>' % inj.esc(lv)) if lv else ""
    return (
        '<article class="xr" data-xno="%s">\n'
        '<div class="xr-h"><span class="xr-no">%s</span><span class="xr-type">%s</span>'
        '<span class="xr-who">%s × %s</span><span class="xr-st" style="background:%s">%s</span>'
        '<span class="xr-meta">%s<span class="xr-id">线索 %s</span></span></div>\n'
        '<p class="xr-scene">同样的开场：<b>%s</b></p>\n'
        '%s\n'
        '<div class="xr-cols" data-xmode-pane="slim">\n'
        '<div class="xr-col bad"><h3>当时这么说 <span>未达标 · 系统判定关联原话</span></h3>\n'
        '%s\n'
        '<p class="xr-note"><b>问题在哪　</b>%s</p>\n'
        '<p class="xr-vd">%s</p></div>\n'
        '<div class="xr-col good"><h3>做对的样子 <span>%s · %s</span></h3>\n'
        '%s\n'
        '<p class="xr-note"><b>好在　</b>%s</p></div>\n'
        '</div>\n'
        '%s\n'
        '<p class="xr-jg"><b>记这一句</b>%s</p>\n'
        '%s</article>'
        % (inj.esc(c.get("no", "")), inj.esc(c.get("no", "")), inj.esc(c.get("type", "")),
           inj.esc(c.get("teacher", "")), inj.esc(c.get("customer", "")),
           color, inj.esc(no), lv_html, inj.esc(c.get("id", "")),
           inj.esc(inj.scene_txt(c.get("scene", ""))),
           inj.modes_html(c, nmap),
           inj.msgs_html(c["bad"]["msgs"], "bad"), inj.esc(c["bad"].get("point", "")),
           inj.verdict_html(c["bad"].get("verdict", "")),
           inj.esc(g.get("case", "")), inj.esc(g.get("by", "")),
           inj.msgs_html(g["msgs"], "good", g.get("notes"), g.get("tags")), inj.esc(g.get("point", "")),
           full_html(c, nmap),
           inj.esc(c.get("judge", "")), later_html(c))
    )


def later_html(c):
    """这条线索后面怎么了 —— 只截了建联那一段，读者会问「这是成交案例吗」。"""
    t = c.get("later")
    if not t:
        return ""
    return '<p class="xr-later"><b>后来</b>%s</p>' % inj.esc(t)


def merge_full(payload, nmap, cfg, path=FULL):
    """把全量原文并进「完整版」右栏。

    卡上只截了 10 月 7 日第一晚，学员会以为「这么几条就成交了」。所以完整版右栏
    直接给整条线索 242 条，按天分段，省掉下面原来那块单独的「全记录」。
    """
    if not os.path.exists(path):
        return
    d = json.load(io.open(path, encoding="utf-8"))
    m, lab = [], {}
    for day in d["days"]:
        key = day["date"][5:]            # 10-07，render() 用它判断换天
        lab[key] = ["%s %s · %s" % (day["md"], day["wd"], day["title"]),
                    day.get("note", "")]
        for msg in day["msgs"]:
            kind = "图片" if MEDIA_RE.match(msg["x"] or "") else "文本"
            m.append(["c" if msg["w"] == "c" else "s",
                      "%s %s" % (key, msg["t"]), msg["x"], kind])
    if not m:
        return
    marks = [[i, 2] if i == PIVOT else [i, 1] for i in sorted(set(KEY_NODES + [PIVOT]))]
    for c in cfg["cases"]:
        if not c.get("full_record"):
            continue
        label = c["good"]["case"]
        payload["good"][label] = {"n": len(m), "m": m, "lab": lab,
                                  "marks": {c.get("no", ""): marks}}
        nb = len((payload["bad"].get(c["id"]) or {}).get("m") or [])
        nmap[c.get("no")] = (nb, len(m))
        print("  完整版右栏：%s 全量 %d 条（%d 天）" % (label, len(m), len(lab)))


def full_html(c, nmap):
    nb, ng = (nmap or {}).get(c.get("no", ""), (0, 0))
    if not nb and not ng:
        return ""
    g = c["good"]
    return (
        '<div class="xfwrap" data-xmode-pane="full" hidden>\n'
        '<div class="xfcols">\n'
        '<div class="xfcol bad">\n'
        '<div class="xfchd"><b>当时这么说</b><span>完整 %d 条</span>'
        '<button type="button" class="xfjump" data-xjump="bad">跳到对照处</button></div>\n'
        '<div class="xfchat" data-xside="bad"></div>\n'
        '<p class="xffoot">来源：鲁班质检会话原文（线索 %s）· 时间按库内记录</p>\n'
        '<p class="xfnote"><b>问题在哪　</b>%s</p>\n'
        '<p class="xfvd">%s</p>\n'
        '</div>\n'
        '<div class="xfcol good">\n'
        '<div class="xfchd"><b>做对的样子</b><span>%s · 完整 %d 条</span>'
        '<button type="button" class="xfjump" data-xjump="good">跳到对照处</button></div>\n'
        '%s'
        '<div class="xfchat" data-xside="good"></div>\n'
        '<p class="xffoot">%s</p>\n'
        '<p class="xfnote"><b>好在　</b>%s</p>\n'
        '</div>\n'
        '</div>\n'
        '<p class="xflegend"><i class="l1"></i>黄框＝这条线上的关键节点'
        '<i class="l2"></i>绿粗框＝这张卡讲的那一句<span>两栏各自滚动</span></p>\n'
        '</div>'
        % (nb, inj.esc(c.get("id", "")), inj.esc(c["bad"].get("point", "")),
           inj.verdict_html(c["bad"].get("verdict", "")),
           inj.esc(g.get("case", "")), ng, inj.tags_legend(c),
           inj.esc(c.get("full_src") or "来源：《接通建联》案例原文 · 与本页范本同源"),
           inj.esc(g.get("point", "")))
    )


def block_html(groups, nmap=None, off=None, c1_hidden=False, cfg=None):
    items = "\n".join(
        ("<!--\n%s\n-->" % item_html(c, nmap)) if (off and c.get("no") in off) else item_html(c, nmap)
        for c in groups)
    n = len(groups)
    # 黄女士那张卡如果被收起（figure 被注释），正文里就没有她的原文；
    # 这时得说一句「右栏能看」，否则读者找不到「黄女士」是谁。
    good_src = ("本页范本：杜先生（直接线索）、黄女士（私域转接原卡已收起，"
                "可在各组「完整版」右栏看她的原话）" if c1_hidden
                else "本页范本：杜先生（直接线索）、黄女士（私域转接）")
    # 只剩一组时是「精讲一条」，抬头不能再写「本期有 N 条」——由配置给文案
    title = (cfg or {}).get("head_title") or ("本期有 <em>%d</em> 条没接通，缺的都在这四件里" % n)
    note = (cfg or {}).get("head_note") or (
        "%s<br>按 ① 自我介绍 / ② 称呼客户 / ③ 说明来意 / ④ 客户回应 排序"
        " · 每组可切「完整版」左右并排对照 · 线索 ID 可回系统核对" % good_src)
    return """<section class="xref %s" data-for="接通建联">
<div class="xref-hd"><span class="xt">对照</span><span class="xtt">%s</span><span class="xn">%s</span></div>
<div class="xref-body">
%s
</div>
</section>""" % (MARK, title, note, items)


def c1_is_hidden(page):
    """c1（黄女士）的 figure 是否被 <!-- --> 注释掉了 —— 用户 2026-11-26 收起过。"""
    i = page.find('<article id="c1"')
    if i < 0:
        return False
    j = page.find("</article>", i)
    seg = page[i:j]
    seg = re.sub(r"<!--.*?-->", "", seg, flags=re.S)   # 去掉注释内容再看还剩什么
    return "<figure" not in seg


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()

    if not a.dry and not guard.guard(PAGE, force=a.force, note="注入接通对照"):
        return 2

    cfg = json.load(io.open(XCFG, encoding="utf-8"))
    data = None
    if os.path.exists(DATA):
        data = json.load(io.open(DATA, encoding="utf-8"))

    page = io.open(PAGE, encoding="utf-8").read()
    off = inj.commented_nos(page)
    if off:
        print("  已注释的组（重建后保持隐藏）：%s" % "／".join(sorted(off)))
    page = inj.strip_old(page)

    # CSS：页面没有内联 <style>，整块插在 </head> 前
    k = page.rfind("</head>")
    assert k > 0
    page = (page[:k] + inj.CSS_B + "<style>" + inj.CSS + inj.XF_CSS + CONNECT_CSS + "</style>"
            + inj.CSS_E + page[k:])

    nmap, payload = inj.build_payload(cfg, data)
    merge_full(payload, nmap, cfg)
    inj.apply_tags(cfg, payload)
    hidden = c1_is_hidden(page)
    if hidden:
        print("  c1（黄女士）的 figure 处于注释状态，对照区会注明「右栏可看」")
    blk = block_html(cfg["cases"], nmap, off, hidden, cfg)

    # 插到案例区 section#c-good 的 </section> 之前
    i = page.find('<section class="sec" id="c-good">')
    assert i > 0, "找不到 section#c-good"
    j = page.find("</section>", i)
    assert j > 0
    # 插入时不能补换行：strip_old 只删 section 本体，补的换行会一次一次累积，破坏幂等
    page = page[:j] + blk + page[j:]

    if data:
        tail, kb = inj.tail_block(payload)
        t = page.rfind("</body>")
        page = page[:t] + tail + "\n" + page[t:]
        print("  完整记录：%d 段会话 %.0f KB 已内联" % (len(payload["bad"]), kb / 1024.0))

    print("  %d 组对照 → section#c-good 末尾" % len(cfg["cases"]))
    if a.dry:
        print("（dry run，未写文件）")
        return
    b = inj.backup(PAGE)
    io.open(PAGE, "w", encoding="utf-8", newline="\n").write(page)
    guard.record(PAGE, note="注入接通对照")
    print("已写入 %s %d 字节" % (os.path.basename(PAGE), len(page.encode("utf-8"))))
    if b:
        print("备份", b)


if __name__ == "__main__":
    sys.exit(main() or 0)
