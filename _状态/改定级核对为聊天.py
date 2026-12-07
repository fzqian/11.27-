# -*- coding: utf-8 -*-
"""把 #gradezone 的两条定级核对案例从「四问核对表」改成聊天记录版（与上面 xr 组同一套类），
并给它们接上「要点版 / 完整版」——完整版就是这条线索的整段会话。

数据：_状态/定级核对_原始会话.json（拉定级核对会话.py 产出，已转北京时间）
      句号与分段定义在 _状态/定级核对完整版.py，两处共用一份，别再各写一遍。
产物：_状态/定级核对聊天块.html + 写回页面 + 合并 #xfData（写前备份、更新写入基线）。
"""
import io
import json
import os
import re
import sys
import html as H
import shutil
import datetime
import hashlib

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "_状态"))
import 定级核对完整版 as XF  # noqa: E402

PAGE = os.path.join(HERE, "定级探需(可用于案例分享).html")
DATA = os.path.join(HERE, "_状态", "定级核对_原始会话.json")
OUTB = os.path.join(HERE, "_状态", "定级核对聊天块.html")
B, E = "<!--GRADEZONE-B-->", "<!--GRADEZONE-E-->"

D = json.load(io.open(DATA, encoding="utf-8"))
CUR = "169769"


def txt(s):
    """清洗：去引用前缀、脱敏、折叠长文（要点版用，90 字封顶）。"""
    s = (s or "").strip()
    if s.startswith("撤回的消息"):
        s = s.replace("撤回的消息", "", 1).strip()
    m = re.match(r'^["“]([^"”]{0,40})[：:]\s*([\s\S]*?)["”]\s*-{3,}\s*([\s\S]*)$', s)
    if m:
        quoted, reply = m.group(2).strip(), m.group(3).strip()
        if len(quoted) > 40:
            quoted = quoted[:40] + "…"
        s = "↪ " + quoted + "\n" + reply
    for a, b in (("Handsome mess", "客户"), ("得鹿梦鱼", "客户"), ("体德智训-小威", "招生老师"),
                 ("小威老师", "招生老师"), ("子渝老师", "招生老师")):
        s = s.replace(a, b)
    if len(s) > 90:
        s = s[:90] + "…"
    return s


def row(i, cls=""):
    """cls: '' | 'good'（四问落点）| 'bad'（缺的那一问）。"""
    m = D[CUR]["msgs"][i]
    who = "客户" if m["who"] == "c" else "老师"
    side = "c" if m["who"] == "c" else "s"
    cls2 = (" " + cls) if cls else ""
    return ('<div class="xr-row %s"><div class="xr-w2">%s　%s</div>'
            '<div class="xr-bub%s">%s</div></div>') % (side, who, m["t"][6:], cls2, H.escape(txt(m["x"])))


def band(k, t, color="#334155", bg="#F1F5F9"):
    return ('<div class="xr-band" style="color:%s;background:%s;border-left-color:%s">'
            '<b>%s</b>%s</div>') % (color, bg, color, k, H.escape(t))


def ms_html(no):
    """按 XF.CASES 的句号生成要点版气泡：band 插在指定那句之前，四问落点挂 good 类。"""
    c = XF.CASES[no]
    bands = {}
    for at, t, col, bg in c["bands"]:
        k, _, rest = t.partition("　")
        bands.setdefault(at, []).append((k, rest, col, bg))
    out = []
    for i in c["rows"]:
        for b in bands.get(i, []):
            out.append(band(*b))
        cls = "good" if i in c["good"] else ("bad" if i in c["bad"] else "")
        out.append(row(i, cls))
    return "".join(out)


def modes(no):
    """要点版 / 完整版的切换条 —— 与页面里 xr 组同一套（.xrmodes / .xrmode）。"""
    c = XF.CASES[no]
    n = len(c["rows"])
    total = D[c["src"]]["n"]
    return ('    <div class="xrmodes"><button type="button" class="xrmode on" data-xmode="slim">'
            '要点版<b>%d</b>条</button><button type="button" class="xrmode" data-xmode="full">'
            '完整版<b>%d</b>条</button><span class="xrmtip">完整版是这条线索的整段会话，可以往前后翻</span></div>'
            % (n, total))


def full(no):
    """完整版占位：单栏（一条线索没有左右对照），数据由 #xfData 在切换时才渲染。"""
    c = XF.CASES[no]
    return ('    <div class="xfwrap" data-xmode-pane="full" hidden>\n'
            '      <div class="xfcols one">\n'
            '        <div class="xfcol good">\n'
            '          <div class="xfchd"><b>%s</b><span>%s</span>'
            '<button type="button" class="xfjump" data-xjump="good">跳到四问落点</button></div>\n'
            '          <div class="xfchat" data-xside="good"></div>\n'
            '          <p class="xffoot">来源：鲁班质检会话原文 · 时间已转北京时间</p>\n'
            '        </div>\n'
            '      </div>\n'
            '      <p class="xflegend"><i class="l1"></i>黄框＝要点版引到的原话'
            '<i class="l2"></i>绿框＝四问落点那句<span>单栏滚动，切换不跳页</span></p>\n'
            '    </div>') % (c["head"], c["sub"])


CUR = "169769"

ART1 = """  <article class="xr" data-xno="23">
    <div class="xr-h"><span class="xr-no">P24</span><span class="xr-who">客户 × 招生老师</span><span class="xr-st" style="background:#B42318">CRM 填 C</span><span class="xr-type">差两档</span><span class="xr-meta"><span class="xr-lv"><i>系统判</i>A</span></span></div>
    <p class="xr-scene">11-23 – 11-30 · 28 条（要点版留 19 条，都在 11-23 当晚；末尾一条是 11-30 的交接通知）· 客户答到 <b>3 项</b>，系统整段统计也是 3 项，<b>CRM 只算 1 项</b>——只有「在读大二」是老师自己问、客户正面答的。气泡按<b>真实时间</b>排，客户不会按问卷顺序说话，所以问号是 1 → 3 → 4 → 2。</p>
__MODES__
    <div class="xr-cols only" data-xmode-pane="slim">
      <div class="xr-col good">
        <h3>对话原文 <span>四问落点 · 按真实时间</span></h3>
        <div class="xr-ms">__MS__</div>
        <p class="xr-note"><b>错在哪　</b>少算的两项里，一项是客户先开口的（「那我得等毕业才可以去呢」），一项是老师问到了数字却没往下追（「现在多少呢」→ 34-35，没问练了多久、一周几次，记录里只有围度、没有基础）。只有「在读大二」这条是自己问、客户正面答的，于是定级时只算这一项 → C。<br><br>问 3 从头到尾没出现：客户说「想增肌」，老师跳到「练到 40 以上」，练完想干什么没人问——这项缺了，A 也就永远判不出来，也认不出这是不是教练苗子。三项到手之后，18:24 起连发课程体系和四阶段，客户回了两个字「可以」，之后再没说话。</p>
        <p class="xr-vd">CRM 填 C（只算中 1 项）· 系统按整段统计 3 项 → A · 差两档</p>
      </div>
    </div>
__FULL__
    <p class="xr-jg"><b>记这一句</b>同一个客户说了三句，只算了一句。差别不在客户说了多少，在老师有没有把它问成一句完整的话——练了多久、一周几次、练完想干什么。</p>
  </article>""".replace("__MODES__", modes("23")).replace("__MS__", ms_html("23")).replace("__FULL__", full("23"))

CUR = "164120"

ART2 = """  <article class="xr" data-xno="24">
    <div class="xr-h"><span class="xr-no">P25</span><span class="xr-who">客户 × 招生老师</span><span class="xr-st" style="background:#B42318">CRM 填 C</span><span class="xr-type">差两档</span><span class="xr-meta"><span class="xr-lv"><i>系统只认</i>2 项 B</span></span></div>
    <p class="xr-scene">10-27–11-29 · 531 条，定级发生在 10-28 · 按客户原话 <b>3 项成立</b>、系统只认 2 项、老师填 C。要点版只放<b>定级那天的 14 条</b>（四问落点），完整版是 531 条整段；气泡按真实时间排，问号是 1 → 4 → 2 → 3。</p>
__MODES__
    <div class="xr-cols only" data-xmode-pane="slim">
      <div class="xr-col good">
        <h3>对话原文 <span>定级当天 10-28 · 节选</span></h3>
        <div class="xr-ms">__MS__</div>
        <p class="xr-note"><b>错在哪　</b>问 1、问 3 都是客户主动说的，老师都顺着聊过去了：「确实是一年多吧」回的是「看起来像是一年多的训练痕迹」，「教练应该是个副业吧」「我现在也在招人」回的是「做个兼职，可以的」。客户已经交了底，老师只要回一句「一周练几次、练了多久」和「你是想在大学里带几个私教，还是毕业进商健」，这两项就落成了记录——没落，系统里就是空的，定级时自然不算。<br><br>系统认的两项也不准：问 4 认的是 11-11 一句玩笑（「那我肯定要来学啊」紧跟「来跟你贴贴」），真正该算的问 1、问 3 反倒没认。CRM 填 C、系统判 B、对话够 A——三个数字，三种算法，谁都没错在「客户答得不够」。</p>
        <p class="xr-vd">CRM 填 C · 系统认 2 项 → B · 按客户原话 3 项 → A</p>
      </div>
    </div>
__FULL__
    <p class="xr-jg"><b>记这一句</b>客户主动说了三项，系统只认两项。老师每一次顺着聊过去，都是一次没被记录的机会。</p>
  </article>""".replace("__MODES__", modes("24")).replace("__MS__", ms_html("24")).replace("__FULL__", full("24"))

ZONE = """%s
<section id="gradezone" data-gradezone="1">
<div class="gd-hd"><span class="gd-num">P23</span><span class="gd-src">第三点 · 标准第③条「系统内定级与对话内容一致」</span></div>
<h2>定级核对：这两条 CRM 都填了 C，对话里够 A</h2>
<p class="gd-lead">前两条标准在聊天记录里能看出来，第③条要另开系统核对：<b>客户答到的项数，决定 A / B / C。</b>
一项为 C、两项为 B、三项及以上为 A。下面两条都是被判「会话与 CRM 定级不一致」的线索——不是客户答得少，
是客户主动说出来的那几句没被算成一项。</p>
%s
%s
<p class="gd-key"><b>记这一句　</b>客户主动说出来的，也算一项。老师要做的不是「等自己问出来」，
是把他随口说的那句确认成一句话：练了多久、想去哪、什么时候能来。确认过的才算数——
没确认的，在系统里是空的，在客户心里也还是没定。</p>
</section>
%s""" % (B, ART1, ART2, E)


def main():
    p = io.open(PAGE, encoding="utf-8").read()
    before = len(p)
    if B in p:
        a = p.index(B)
        b = p.index(E) + len(E)
        p = p[:a] + ZONE + p[b:]
    else:
        raise SystemExit("页面里没有 GRADEZONE 标记")

    # 完整版数据：并进 #xfData（先删旧键再加，连跑两次字节一致）
    p = XF.merge(p)

    # 写前备份
    ts = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    bak = os.path.join(HERE, "_备份", "定级探需-改聊天记录前_%s.html.bak" % ts)
    shutil.copy2(PAGE, bak)
    io.open(PAGE, "w", encoding="utf-8", newline="\n").write(p)
    io.open(OUTB, "w", encoding="utf-8", newline="\n").write(ZONE)
    print("备份", os.path.basename(bak))
    print("字节 %d → %d" % (before, len(p)))

    bad = []
    for t in ("div", "article", "section", "p", "figure", "aside", "span", "b", "i", "em"):
        o = len(re.findall(r'<%s\b' % t, p))
        c = len(re.findall(r'</%s>' % t, p))
        if o != c:
            bad.append((t, o, c))
    print("标签配对", "OK" if not bad else bad)
    md5 = hashlib.md5(p.encode("utf-8")).hexdigest()
    print("md5", md5)

    rec_p = os.path.join(HERE, "_状态", "写入记录.json")
    rec = json.load(io.open(rec_p, encoding="utf-8")) if os.path.exists(rec_p) else {}
    rec[os.path.basename(PAGE)] = md5
    io.open(rec_p, "w", encoding="utf-8", newline="\n").write(
        json.dumps(rec, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
