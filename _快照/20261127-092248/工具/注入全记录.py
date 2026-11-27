# -*- coding: utf-8 -*-
"""【已退役 2026-11-26】全记录不再单独占一块，已经并进对照卡「完整版」右栏。

用户原话：「完整聊天记录要加到这里，不用另外起一个板块来放」。
现在 242 条由 `注入接通对照.py` 的 `merge_full()` 直接写进完整版右栏（按天分段，
日头带标题和说明），所以这个脚本**默认只做清理**：把页面上原来那块 `div.rec`
连同样式一起摘掉。

用法：
    python 注入全记录.py            # 清理旧的全记录块（默认，幂等）
    python 注入全记录.py --add      # 旧行为：仍然单独铺一块（不推荐）
    python 注入全记录.py --dry      # 只看会删多少字节

原始说明（保留备查）：
  对照卡只截了 10 月 7 日第一晚的 21 条，学员看完会问「这么几条就成交了？」
  实际这条线索 242 条、跨 32 天：10/13 回访改校区、10/22 客户自己回来交定金、
  11/08 入学前还在问训练。全记录就是给「为什么说它接通了」做证据。

做法：
  - 按天折叠（纯 checkbox，无 JS，file:// 与打印都正常）
  - 时间条按微信习惯自动出现（间隔 ≥ 5 分钟才打一次）
  - 「只看客户说的话」= 一个 checkbox 过滤老师那 145 条
  - 关键节点用琥珀框圈出来，和上方时间轴对应

幂等：`<!--REC-S-->` / `<!--REC-E-->` 包住整块，重跑先删再插，字节一致。
安全：`写入守护.py` 拦手改；写入前自动备份到 `_备份/`。

用法：
    python 注入全记录.py            # 注入
    python 注入全记录.py --dry      # 只看会写多少字节
    python 注入全记录.py --force    # 页面被手改过，确认覆盖
"""
import argparse
import datetime
import io
import json
import os
import re
import sys

import 写入守护 as guard
import 注入对照块 as inj

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(HERE, "接通建联(可用于案例分享).html")
DATA = os.path.join(HERE, "配置与数据", "数据_接通全记录.json")

S_BEGIN = "<!--REC-S-->"
S_END = "<!--REC-E-->"
C_BEGIN = "/*REC-CSS-B*/"
C_END = "/*REC-CSS-E*/"

MEDIA = re.compile(r"^(\[[^\]]+\])+$")

# 点时间轴上的小卡 → 跳到那天，并且把它展开（纯 CSS 折叠读不到「跳到哪」，这里只补这一下）。
# 没有 JS 也能用：锚点照跳，只是需要再点一下标题。
JS = ("<script>(function(){var t=document.getElementById('recTL');if(!t)return;"
      "t.addEventListener('click',function(e){var a=e.target.closest('a[href^=\"#rcd\"]');"
      "if(!a)return;var b=document.getElementById('rck'+a.getAttribute('href').slice(4));"
      "if(b)b.checked=true;});})();</script>")

CSS = """
/* ---------- 全记录：242 条原样铺开 ---------- */
.rec{margin:34px 0 0;padding:26px 0 0;border-top:1px solid var(--line)}
.rec-hd{display:flex;align-items:baseline;gap:9px;flex-wrap:wrap;margin:0 0 14px}
.rec-hd .xt{font-size:11px;font-weight:700;letter-spacing:.1em;color:#A33F31;background:#FBF0ED;
  border:1px solid #EFD8D1;border-radius:999px;padding:3px 10px 4px}
.rec-hd .xtt{font-size:15px;font-weight:700;color:var(--ink);letter-spacing:.01em}
.rec-hd .xtt em{font-style:normal;color:#A33F31;font-family:var(--mono);font-size:16px;margin:0 2px}
.rec-hd .xn{margin-left:auto;font-size:11.5px;line-height:1.6;color:var(--ink3);text-align:right}

/* 四段时间轴：点一下就跳到那天的记录 */
.rec-tl{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin:0 0 16px}
.rec-tl a{position:relative;display:block;padding:10px 12px 11px;border:1px solid var(--line);
  border-radius:10px;background:#FCFBF8;text-decoration:none;color:inherit;
  transition:border-color .15s,background .15s,box-shadow .15s}
.rec-tl a:hover{border-color:#CFC7B6;background:#fff;box-shadow:0 1px 3px rgba(31,58,95,.07)}
.rec-tl a:focus-visible{outline:2px solid #2563EB;outline-offset:2px}
.rec-tl i{position:absolute;top:9px;right:10px;font:700 11px/1 var(--mono);color:#C3B79A;font-style:normal}
.rec-tl .d{display:block;font:600 11.5px/1.4 var(--mono);color:#8A6A1F;letter-spacing:.02em}
.rec-tl .t{display:block;margin:4px 0 3px;font-size:13px;font-weight:700;color:var(--ink);line-height:1.35}
.rec-tl .c{display:block;font-size:11px;color:var(--ink3);font-variant-numeric:tabular-nums}

/* 只看客户说的话 */
.rc-chk.rc-tog{position:absolute;width:1px;height:1px;opacity:0;pointer-events:none}
.rc-only{display:inline-flex;align-items:center;gap:7px;margin:0 0 14px;padding:6px 12px 7px;
  border:1px solid var(--line);border-radius:999px;background:#fff;font-size:12.5px;
  color:var(--ink2);cursor:pointer;user-select:none;line-height:1}
.rc-only i{position:relative;display:inline-block;flex:none;width:12px;height:12px;border-radius:3px;
  border:1px solid #C3CBD6;background:#fff}
.rc-only em{font-style:normal;color:var(--ink3);font-size:11.5px}
.rc-only:hover{border-color:#CFC7B6}
.rc-chk.rc-tog:checked ~ .rc-only{border-color:#1F3A5F;color:#1F3A5F;background:#F7F9FC}
.rc-chk.rc-tog:checked ~ .rc-only i{background:#1F3A5F;border-color:#1F3A5F}
.rc-chk.rc-tog:checked ~ .rc-only i::after{content:"";position:absolute;left:3.5px;top:1px;width:4px;height:7px;
  border:0 solid #fff;border-width:0 1.5px 1.5px 0;transform:rotate(42deg)}
.rc-chk.rc-tog:checked ~ .rec-body .rc-r.s{display:none}
.rc-chk.rc-tog:focus-visible ~ .rc-only{outline:2px solid #2563EB;outline-offset:2px}

/* 每天一张卡 */
.rcd{position:relative;border:1px solid var(--line);border-radius:12px;background:#fff;
  margin:0 0 10px;overflow:hidden;scroll-margin-top:72px}
.rcchk{position:absolute;width:1px;height:1px;opacity:0;pointer-events:none}
.rchd{display:grid;grid-template-columns:auto minmax(0,1fr) auto auto;gap:10px;align-items:baseline;
  padding:12px 15px;background:#FCFBF8;cursor:pointer;user-select:none;transition:background .15s}
.rchd:hover{background:#F9F7F0}
.rcchk:checked ~ .rchd{border-bottom:1px solid var(--line)}
.rchd .ri{font:700 11px/1 var(--mono);color:#C3B79A;letter-spacing:.06em}
.rchd .rt{min-width:0}
.rchd .rt b{display:block;font-size:13.5px;font-weight:700;color:var(--ink);letter-spacing:.01em}
.rchd .rt em{display:block;margin-top:3px;font-style:normal;font-size:12px;color:var(--ink3);line-height:1.65}
.rchd .rc{font:600 11.5px/1 var(--mono);color:var(--ink3);white-space:nowrap;
  font-variant-numeric:tabular-nums;align-self:start;margin-top:2px}
.rchd .car{position:relative;flex:none;width:16px;height:16px;align-self:start;margin-top:1px}
.rchd .car::before,.rchd .car::after{content:"";position:absolute;left:50%;top:50%;
  background:#8C949F;border-radius:1px}
.rchd .car::before{width:9px;height:1.5px;transform:translate(-50%,-50%)}
.rchd .car::after{width:1.5px;height:9px;transform:translate(-50%,-50%)}
.rcchk:checked ~ .rchd .car::after{display:none}
.rcchk:not(:checked) ~ .rcbd{display:none}

/* 聊天底 + 气泡 */
.rcbd{padding:14px 14px 18px;background:#EDEDED}
.rc-t{text-align:center;margin:13px 0 10px}
.rc-t:first-child{margin-top:0}
.rc-t span{font-size:10.5px;color:#8A8A8A;background:rgba(0,0,0,.055);border-radius:3px;
  padding:2px 7px 3px;letter-spacing:.02em}
.rc-r{display:flex;flex-direction:column;margin:0 0 8px}
.rc-r.m{margin-bottom:4px}
.rc-r.c{align-items:flex-start}
.rc-r.s{align-items:flex-end}
.rc-nm{font-size:10.5px;color:#8A8A8A;margin:0 6px 3px;letter-spacing:.02em}
.rc-b{max-width:84%;padding:7px 11px 8px;border-radius:8px;font-size:13.5px;line-height:1.66;
  color:#111;white-space:pre-wrap;word-break:break-word;overflow-wrap:anywhere;user-select:text}
.rc-r.c .rc-b{background:#fff;border:1px solid #DCDCDC}
.rc-r.s .rc-b{background:#95EC69;border:1px solid #7FD254}
.rc-b.md{background:#EAF2FB !important;border-color:#CFE0F5 !important;color:#4A6B8F;
  font-size:12px;line-height:1.5}
.rc-r.k .rc-b{box-shadow:0 0 0 2px rgba(206,158,44,.72)}
.rc-r.k .rc-nm{color:#9A6B14;font-weight:700}
.rec-foot{margin:12px 0 0;font-size:11.5px;color:var(--ink3);line-height:1.7}
.rec-foot code{font-family:var(--mono);font-size:11px;background:#F5F2EA;border-radius:3px;padding:1px 5px 2px}

@media (max-width:880px){
  .rec-tl{grid-template-columns:repeat(2,minmax(0,1fr))}
  .rec-hd .xn{margin-left:0;flex:1 1 100%;text-align:left}
  .rchd{grid-template-columns:auto minmax(0,1fr) auto;gap:8px}
  .rchd .rc{display:none}
  .rc-b{max-width:88%}
}
@media print{
  .rec-tl,.rc-only,.rcchk,.rchd .car{display:none !important}
  .rcchk:not(:checked) ~ .rcbd{display:block !important}
  .rchd{background:#fff}
  .rcbd{background:#F4F4F4}
  .rcd{border-color:#DDD}
}
"""


def esc(t):
    return inj.esc(t)


def hm2min(hm):
    h, m = hm.split(":")
    return int(h) * 60 + int(m)


def day_html(d, no):
    # 先攒结构化条目（时间条 / 消息），再一次性渲染：
    # 「同一人连着说话」要让上一条收窄下边距，所以得回头改已经攒下的那条。
    items = []
    prev_who, last_shown = None, None
    for m in d["msgs"]:
        w = "c" if m["w"] == "c" else "s"
        mm = hm2min(m["t"])
        # 微信习惯：跟上一个时间条差 10 分钟以上才再打一次，不是每条都打
        newtime = last_shown is None or (mm - last_shown) >= 10 or (mm - last_shown) < 0
        if newtime:
            items.append({"kind": "t", "m": m})
            prev_who, last_shown = None, mm
        if prev_who == w and not newtime:
            for it in reversed(items):          # 把上一条气泡的下边距收窄
                if it["kind"] == "b":
                    it["cls"].append("m")
                    break
        cls = ["rc-r", w]
        if m.get("k"):
            cls.append("k")
        items.append({"kind": "b", "cls": cls, "w": w, "name": prev_who != w,
                      "x": m["x"], "lnk": m.get("lnk")})
        prev_who = w
    rows = []
    for it in items:
        if it["kind"] == "t":
            rows.append('<div class="rc-t"><span>%s</span></div>' % esc(it["m"]["t"]))
            continue
        name = ('<div class="rc-nm">%s</div>' % ("客户" if it["w"] == "c" else "老师")) if it["name"] else ""
        md = bool(MEDIA.match(it["x"] or "")) or it.get("lnk")
        bcls = "rc-b md" if md else "rc-b"
        rows.append('<div class="%s">%s<div class="%s">%s</div></div>'
                    % (" ".join(it["cls"]), name, bcls, esc(it["x"])))
    return (
        '<div class="rcd" id="rcd%s">\n'
        '<input type="checkbox" class="rcchk" id="rck%s"%s>\n'
        '<label class="rchd" for="rck%s">'
        '<span class="ri">%02d</span>'
        '<span class="rt"><b>%s %s · %s</b><em>%s</em></span>'
        '<span class="rc">%d 条 · 客户 %d</span>'
        '<span class="car" aria-hidden="true"></span></label>\n'
        '<div class="rcbd">\n%s\n</div>\n</div>'
        % (no, no, " checked" if d.get("open") else "", no, int(no),
           esc(d["md"]), esc(d["wd"]), esc(d["title"]), esc(d["note"]),
           d["n"], d["cn"], "\n".join(rows)))


def section_html(data):
    meta = data["meta"]
    days = data["days"]
    d0 = datetime.date.fromisoformat(days[0]["date"])
    d1 = datetime.date.fromisoformat(days[-1]["date"])
    span = (d1 - d0).days
    tl = "\n".join(
        '<a href="#rcd%d"><i>%02d</i><span class="d">%s %s</span>'
        '<span class="t">%s</span><span class="c">%d 条 · 客户 %d</span></a>'
        % (i + 1, i + 1, esc(d["date"][5:7] + "/" + d["date"][8:10]), esc(d["wd"]),
           esc(d["title"]), d["n"], d["cn"])
        for i, d in enumerate(days))
    body = "\n".join(day_html(d, i + 1) for i, d in enumerate(days))
    return (
        '<div class="rec" id="c-rec" data-for="接通建联">\n'
        '<div class="rec-hd"><span class="xt">全记录</span>'
        '<span class="xtt">这条线索 <em>%d</em> 条、跨 <em>%d</em> 天 —— 上面那张卡只截了第一晚的 21 条</span>'
        '<span class="xn">%s × %s · %s → %s · 客户 %d 句／老师 %d 句'
        '<br>按天折叠，点日期展开 · 姓名与手机号已打码，其余逐字未改</span></div>\n'
        '<div class="rec-tl" id="recTL">\n%s\n</div>\n'
        '<input type="checkbox" class="rc-chk rc-tog" id="rcOnlyC">'
        '<label class="rc-only" for="rcOnlyC"><i></i>只看客户说的话<em>%d 句</em></label>\n'
        '<div class="rec-body">\n%s\n</div>\n'
        '<p class="rec-foot">来源：<code>%s</code>，共 %d 条，%s → %s。'
        '图片与表情保留原始占位符；真名改成「杜先生」、手机号打码，其余逐字未改。</p>\n'
        '%s\n'
        '</div>'
        % (meta["n"], span, esc(meta["cust"]), esc(meta["staff"]),
           esc(meta["start"]), esc(meta["end"]), meta["cn"], meta["sn"],
           tl, meta["cn"], body, esc(meta["src"]), meta["n"],
           esc(meta["start"]), esc(meta["end"]), JS))


def strip_old(page):
    while True:
        i = page.find(S_BEGIN)
        if i < 0:
            break
        j = page.find(S_END, i)
        if j < 0:
            break
        page = page[:i] + page[j + len(S_END):]
    while True:
        i = page.find(C_BEGIN)
        if i < 0:
            break
        j = page.find(C_END, i)
        if j < 0:
            break
        page = page[:i] + page[j + len(C_END):]
    return page


def main():
    ap = argparse.ArgumentParser(description="全记录已并入对照卡完整版右栏；默认只清理旧板块")
    ap.add_argument("--add", action="store_true", help="仍按旧方式单独铺一块（不推荐）")
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()

    if not a.dry and not guard.guard(PAGE, force=a.force, note="注入全记录"):
        return 2
    page = io.open(PAGE, encoding="utf-8").read()

    if not a.add:
        new = strip_old(page)
        cut = len(page.encode("utf-8")) - len(new.encode("utf-8"))
        print("  全记录已退役：242 条并进对照卡「完整版」右栏，不再单独占一块")
        if not cut:
            print("  页面上没有残留的独立全记录块，无需清理")
            return 0
        if a.dry:
            print("（dry run，会删 %d 字节，未写文件）" % cut)
            return 0
        b = inj.backup(PAGE)
        io.open(PAGE, "w", encoding="utf-8", newline="\n").write(new)
        guard.record(PAGE, note="注入全记录")
        print("已清理 %d 字节 → %s 现在 %d 字节"
              % (cut, os.path.basename(PAGE), len(new.encode("utf-8"))))
        if b:
            print("备份", b)
        return 0

    data = json.load(io.open(DATA, encoding="utf-8"))
    blk = S_BEGIN + section_html(data) + S_END

    # 已存在就先摘掉，保证重复运行不叠加
    page = strip_old(page)

    # CSS：整块插在 </head> 前（自己的标记，跟对照区那块 CSS 互不影响）
    k = page.rfind("</head>")
    assert k > 0
    page = page[:k] + C_BEGIN + "<style>" + CSS + "</style>" + C_END + page[k:]

    # 位置：对照区 section 之后；没有对照区就放到案例区末尾
    i = page.find('<section class="xref xref-auto"')
    if i > 0:
        j = page.find("</section>", i)
        assert j > 0
        j += len("</section>")
    else:
        i = page.find('<section class="sec" id="c-good">')
        assert i > 0, "找不到 section#c-good"
        j = page.find("</section>", i)
        assert j > 0
    page = page[:j] + blk + page[j:]

    print("  全记录：%d 条 / %d 天 / %d 字节"
          % (data["meta"]["n"], len(data["days"]), len(blk.encode("utf-8"))))
    if a.dry:
        print("（dry run，未写文件）")
        return
    b = inj.backup(PAGE)
    io.open(PAGE, "w", encoding="utf-8", newline="\n").write(page)
    guard.record(PAGE, note="注入全记录")
    print("已写入 %s %d 字节" % (os.path.basename(PAGE), len(page.encode("utf-8"))))
    if b:
        print("备份", b)
    return 0


if __name__ == "__main__":
    sys.exit(main() or 0)
