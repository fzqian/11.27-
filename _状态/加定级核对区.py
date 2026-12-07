# -*- coding: utf-8 -*-
"""在页面最下加「第三点 · 定级核对」专区（两条 CRM 定级差异案例）。

形态：单栏核对表 + 判定条，不套左右对照——这两条没有「做对的另一半」，
它核对的是「对话里够几项、CRM 填了几项」，本身就是标准。
幂等：用 <!--GRADEZONE-B/E--> 包住，连跑两次结果一致。
"""
import io, os, re, sys, hashlib, shutil, time

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(HERE, "定级探需(可用于案例分享).html")
B = "<!--GRADEZONE-B-->"
E = "<!--GRADEZONE-E-->"
# 聊天记录版区块（_状态/改定级核对为聊天.py 产出）。存在就优先用它，
# 否则退回下面内置的四问核对表模板。
CHAT = os.path.join(HERE, "_状态", "定级核对聊天块.html")


def v(cls, t):
    return '<span class="gd-v %s">%s</span>' % (cls, t)


def depth_before(p, at):
    """at 之前有几个未闭合 <section>。"""
    d = 0
    for m in re.finditer(r'<section\b[^>]*>|</section>', p[:at]):
        d += 1 if m.group(0)[1] != '/' else -1
    return d


def row(k, st, cls, q):
    return ('<div class="gd-row"><div class="gd-k">%s</div>'
            '<div><span class="gd-s %s">%s</span></div>'
            '<div class="gd-q">%s</div></div>') % (k, cls, st, q)


def case(no, title, meta, vd, rows, jd, why):
    return """<article class="gd-case">
<div class="gd-chd"><span class="gd-no">%s</span><b>%s</b><span class="gd-meta">%s</span></div>
<div class="gd-vd">%s</div>
<div class="gd-tb">%s</div>
<div class="gd-jd">%s</div>
<p class="gd-why">%s</p>
</article>""" % (no, title, meta, vd, "".join(rows), jd, why)


# ---------------- 案例一：169769 ----------------
C1 = case(
    "P24",
    "线索 169769 · Handsome mess × 李聪",
    "11-23 18:10–18:30 · 28 条",
    v("crm", "CRM 填 C") + v("sys", "系统判 A（3 项）") + v("gap", "差两档"),
    [
        row("① 训练经历", "有", "yes",
            "「感觉手臂围度一直起不来」「充血才 <em>34 35</em> 左右」——在练、有围度数据、有明确缺口"
            '<span class="w">　18:14 / 18:19</span>'),
        row("② 在校 / 待业", "有", "yes",
            "师「现在在读大学呀」→ 客「对呀」；师「在读大几呀」→ 客「<em>2</em>」，大二在读"
            '<span class="w">　18:21 / 18:23</span>'),
        row("③ 想做教练", "没问", "no",
            "客户只说「想增肌」，老师接着问的是「那你是想练到 <em>40 以上</em>」——问的是身材目标，"
            "不是「练了想干什么」<span class=\"w\">　18:12 / 18:21</span>"),
        row("④ 能来线下", "有", "yes",
            "「那我得<em>等毕业</em>才可以去呢」——不是拒绝，是愿意来、时间在后"
            '<span class="w">　18:21</span>'),
    ],
    "<b>3 项 → A</b><span>老师填：C（只算中 1 项）</span><span>系统按整段统计同样是 3 项</span>",
    '<b>错在哪　</b>少算的两项里，一项是客户先开口的（「得等毕业才可以去」），一项是老师问到了数字'
    "却没往下追（「现在多少呢」→ 34-35，没问练了多久、一周几次，所以记录里只有围度、没有基础）。"
    "只有「在读大二」这一条是自己问、客户正面答的，于是定级时只算这一项 → C。<br>"
    "③ 从头到尾没出现：客户说「想增肌」，老师跳到「练到 40 以上」，练完想干什么没人问——"
    "这项缺了，A 也就永远判不出来，也认不出这是不是教练苗子。三项到手之后，"
    "18:24 起连发课程体系和四阶段，客户回了两个字「可以」，之后再没说话。",
)

# ---------------- 案例二：164120 ----------------
C2 = case(
    "P25",
    "线索 164120 · 得鹿梦鱼 × 何小威",
    "10-27–11-29 · 531 条 · 定级发生在 10-28",
    v("crm", "CRM 填 C") + v("sys", "系统只认 2 项 → B") + v("gap", "差两档"),
    [
        row("① 训练经历", "有", "yes",
            "「<em>确实是一年多吧</em>」——前面老师刚说「看起来像是一年多的训练痕迹」，客户自己认了年限；"
            '发过训练照、聊过臂围<span class="w">　10-28 16:38</span>'),
        row("② 在校 / 待业", "有", "yes",
            "「<em>我是大一新生</em>」「幼教」（专业）<span class=\"w\">　16:40 / 16:51</span>"),
        row("③ 想做教练", "有", "yes",
            "「<em>教练应该是个副业吧</em>」「有人要上我就来」「我现在<em>也在招人</em>」"
            "「想减肥增肌的可以找我」——已经在大学里带人"
            '<span class="w">　16:56–17:04</span>'),
        row("④ 能来线下", "没定", "na",
            "「反正报这个证的话，基本上<em>最近是不可能</em>」——大一在读，时间在后；"
            "后来 11-11 才说「那我肯定要来学啊」"
            '<span class="w">　16:40 / 11-11 16:48</span>'),
    ],
    "<b>3 项 → A</b><span>系统认 ②④ → B</span><span>老师填：C</span>",
    '<b>错在哪　</b>①③ 都是客户主动说的，老师都顺着聊过去了：「确实是一年多吧」回的是'
    "「看起来像是一年多的训练痕迹」，「教练应该是个副业吧」「我现在也在招人」回的是「做个兼职，可以的」。"
    "客户已经交了底，老师只要回一句「一周练几次、练了多久」和「你是想在大学里带几个私教，"
    "还是毕业进商健」，这两项就落成了记录——没落，系统里就是空的，定级时自然不算。<br>"
    "系统认的两项也不准：④「能来线下」认的是 11-11 一句玩笑（「那我肯定要来学啊」紧跟「来跟你贴贴」），"
    "真正该算的 ①③ 反倒没认。CRM 填 C、系统判 B、对话够 A——三个数字，三种算法，"
    "谁都没错在「客户答得不够」。",
)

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
%s""" % (B, C1, C2, E)


def main():
    p = io.open(PAGE, encoding="utf-8").read()
    before = len(p)

    # 1) 去掉旧专区
    p = re.sub(re.escape(B) + r".*?" + re.escape(E) + r"\n?", "", p, flags=re.S)

    # 2) 插到 P22 编号条之前（页脚上方）
    #    坑：P22 可能还在某个 section 内部（当初就插进了 data-for="小帅·南京" 里，
    #    被精简脚本删「小帅」整段时一起带走）。必须退到栈深归零的顶层位置。
    m = re.search(r'>P22</b>', p)
    if m:
        at = p.rfind("<div data-ptag", 0, m.end())   # 这个 div 的起点
    else:
        at = p.rfind("</article>") + len("</article>")
    if depth_before(p, at) > 0:
        j = at
        while j > 0:
            j = p.rfind("</section>", 0, j) + len("</section>")
            if depth_before(p, j) == 0:
                at = j
                break
    zone = ZONE
    if os.path.exists(CHAT):
        zone = io.open(CHAT, encoding="utf-8").read().strip()
        print("用聊天记录版区块（定级核对聊天块.html）")
    p = p[:at] + zone + "\n" + p[at:]

    # 3) head 引样式
    if "assets/grade.css" not in p:
        i = p.find('<link rel="stylesheet" href="assets/qrail.css')
        j = p.find(">", i) + 1
        p = p[:j] + '\n<link rel="stylesheet" href="assets/grade.css?v=1">' + p[j:]

    # 4) 页脚那句「本页不设层」要改
    old = "标准第③条「系统内定级与对话内容一致」不在聊天记录里，需另在系统核对，本页不设层"
    new = "标准第③条「系统内定级与对话内容一致」需另在系统核对，见页面最下「定级核对」两条实案"
    if old in p:
        p = p.replace(old, new)

    # 5) 完整版数据并回 #xfData。切「完整版」是点页面上的按钮即时渲染，
    #    数据不在卡里而在 #xfData —— 重装专区时不补回来，按钮点了只会空着。
    try:
        sys.path.insert(0, os.path.join(HERE, "_状态"))
        import 定级核对完整版 as _XF
        p = _XF.merge(p)
        print("完整版数据已并入 #xfData")
    except Exception as ex:
        print("跳过完整版数据：", ex)

    io.open(PAGE, "w", encoding="utf-8", newline="\n").write(p)
    print("字节 %d → %d" % (before, len(p)))

    keep = os.path.join(HERE, "_状态", "写入记录.json")
    rec = {}
    if os.path.exists(keep):
        import json
        rec = json.load(io.open(keep, encoding="utf-8"))
    rec[os.path.basename(PAGE)] = hashlib.md5(p.encode("utf-8")).hexdigest()
    import json
    io.open(keep, "w", encoding="utf-8", newline="\n").write(json.dumps(rec, ensure_ascii=False, indent=1))
    print("md5", rec[os.path.basename(PAGE)])


if __name__ == "__main__":
    main()
