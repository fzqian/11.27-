# -*- coding: utf-8 -*-
"""把《配置_正反对照.json》里的对照组，按「对照的是哪个成交案例」注入到
价值传递页对应案例卡的底部，方便在案例里就地溯源。

幂等：同一个页面重复运行，先删掉上次注入的块再插，不会叠加。
安全：写入前自动备份到同目录 _备份/。
守护：如果页面在上次脚本写入之后被手动改过（删卡 / 改字 / 调样式），
      默认**停手不写**，只打印提示；确实要覆盖时加 --force。

用法：
    python 注入对照块.py                 # 默认页面 + 默认配置
    python 注入对照块.py --page x.html --cfg 配置_正反对照.json
    python 注入对照块.py --force         # 明知会覆盖手改，仍然写
"""
import argparse
import io
import json
import os
import re
import shutil
import time

import 写入守护 as guard

HERE = os.path.dirname(os.path.abspath(__file__))
PAGE = "价值传递(可用于案例分享).html"
XCFG = "配置_正反对照.json"
VCFG = "配置_价值传递.json"
MARK = "xref-auto"
# 注意：不能用 HTML 注释做标记 —— 卡片正文是被 <!-- --> 注释掉的，
# 标记里的 "-->" 会提前结束那层注释，把内容放出来。这里只用 CSS 注释 + class 定位。
CSS_B = "/*XREF-CSS-BEGIN*/"; CSS_E = "/*XREF-CSS-END*/"

CSS = """
/* 案例内对照块（由 注入对照块.py 生成，改配置重跑即可，勿手改）
   视觉与《价值传递-正反对照》页保持一致：白卡 + 微信式气泡。 */
.xref{margin:30px 0 10px}
.xref-hd{display:flex;align-items:center;gap:10px;flex-wrap:wrap;
  padding:0 2px 12px;border-bottom:1px solid var(--line2)}
.xref-hd .xt{font-size:11px;font-weight:700;letter-spacing:.1em;color:#A33F31;
  background:#FAF0ED;border:1px solid #F0DAD3;border-radius:999px;padding:2px 9px;line-height:17px}
.xref-hd .xtt{font-size:13.5px;font-weight:700;color:var(--ink);letter-spacing:.01em}
.xref-hd .xtt em{font-style:normal;color:#A33F31;font-family:var(--mono);font-size:14px}
.xref-hd .xn{margin-left:auto;font-size:11.5px;color:var(--ink3);line-height:1.5;text-align:right}
.xref-body{margin-top:16px}

/* ---------- 单组：一张白卡 ---------- */
.xr{background:#fff;border:1px solid var(--line);border-radius:16px;
  padding:20px 22px 22px;margin:0 0 16px;box-shadow:0 1px 2px rgba(22,32,44,.04)}
.xr:last-child{margin-bottom:4px}
.xr-h{display:flex;align-items:center;gap:9px;flex-wrap:wrap}
.xr-no{font:700 13px/1 var(--mono);color:var(--ink3);letter-spacing:.08em}
.xr-type{background:#FAF0ED;color:#A33F31;border:1px solid #F0DAD3;border-radius:999px;
  padding:2px 10px 3px;font-size:12.5px;font-weight:700}
.xr-who{color:var(--ink2);font-size:13.5px}
.xr-st{font-size:12px;font-weight:700;color:#fff;padding:2px 9px 3px;border-radius:999px;letter-spacing:.02em}
.xr-meta{margin-left:auto;display:flex;align-items:center;gap:8px}
.xr-lv{font:700 12px/1 var(--mono);color:var(--ink2);background:#EFF4F3;
  border:1px solid var(--line);border-radius:999px;padding:3px 9px 4px;letter-spacing:.04em}
.xr-lv i{font-style:normal;color:var(--ink3);font-weight:600;margin-right:3px}
.xr-id{font:600 12.5px/1 var(--mono);color:var(--ink3);border:1px dashed var(--line);
  border-radius:6px;padding:4px 8px;background:#FCFBF7}
.xr-scene{margin:14px 0 16px;font-size:15px;line-height:1.72;color:#3C4553}
.xr-scene b{color:var(--ink);font-weight:700}

/* ---------- 两栏 ---------- */
.xr-cols{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.xr-col{border:1px solid var(--line);border-radius:12px;padding:15px 16px 16px;
  background:#FCFBF8;display:flex;flex-direction:column;min-width:0}
.xr-col.bad{background:#FDF8F6;border-color:#F0DAD3}
.xr-col.good{background:#F7FBFA;border-color:#D6E8E2}
.xr-col h3{margin:0 0 2px;font-size:13px;letter-spacing:.09em;
  display:flex;align-items:center;gap:8px;flex-wrap:wrap;font-weight:700}
.xr-col.bad h3{color:#A33F31}
.xr-col.good h3{color:#0E9F6E}
.xr-col h3 span{font-weight:400;letter-spacing:0;color:var(--ink3);font-size:12.5px}

/* ---------- 气泡（微信观感） ---------- */
.xr-ms{margin-top:12px;display:flex;flex-direction:column;gap:10px}
.xr-row{display:flex;flex-direction:column;max-width:100%}
.xr-row.c{align-items:flex-start}
.xr-row.s{align-items:flex-end}
.xr-w2{font-size:11.5px;color:var(--ink3);margin:0 4px 3px;letter-spacing:.02em}
.xr-bub{max-width:94%;padding:8px 12px 9px;border-radius:10px;font-size:14.5px;line-height:1.68;
  color:#111;white-space:pre-wrap;word-break:break-word;overflow-wrap:anywhere}
.xr-row.c .xr-bub{background:#fff;border:1px solid #DCDCDC}
.xr-row.s .xr-bub{background:#95EC69;border:1px solid #7FD254}
.xr-row.s .xr-bub.img{background:#EAF2FB;border-color:#CFE0F5;color:#4A6B8F;font-size:13.5px}
.xr-bub.bad{box-shadow:0 0 0 2px #E8A79B}
.xr-bub.good{box-shadow:0 0 0 2px #7FC4AE}

/* ---------- 结论 ---------- */
.xr-note{margin:15px 0 0;padding:10px 0 0 12px;margin-top:auto;
  border-left:3px solid var(--line);font-size:14px;color:#3C4553;line-height:1.78}
.xr-col.bad .xr-note{border-left-color:#E8A79B}
.xr-col.good .xr-note{border-left-color:#7FC4AE}
.xr-col.bad .xr-note b{color:#A33F31}
.xr-col.good .xr-note b{color:#0E9F6E}
.xr-vd{margin:11px 0 0;font:12.5px/1.6 var(--mono);color:var(--ink3)}
.xr-vd em{font-style:normal;color:#A33F31;font-weight:700}
.xr-jg{margin:18px 0 0;padding-top:15px;border-top:1px dashed var(--line);
  font-size:14.5px;line-height:1.78;color:#26303C}
.xr-jg b{color:#8A6A1F;letter-spacing:.04em;margin-right:4px}

@media (max-width:880px){
  .xref-hd .xn{margin-left:0;width:100%;text-align:left}
  .xr-cols{grid-template-columns:1fr}
  .xr{padding:16px 15px 18px;border-radius:13px}
  .xr-meta{margin-left:0;flex-wrap:wrap}
  .xr-bub{font-size:14px}
}
"""

STAGE = {1: ("①形态", "#2563EB"), 2: ("②出口", "#0E9F6E"), 3: ("③落点", "#D97706")}
STAGE_TXT = {1: "形态", 2: "出口", 3: "落点"}


def esc(s):
    return (str(s).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;").replace('"', "&quot;"))


def is_media(x):
    s = str(x)
    return s.startswith("[图片]") or s.startswith("[视频号]")


def scene_txt(s):
    """「同样的处境：」+ 配置里的句子，若句子自带冒号会读成双层，换成破折号。"""
    s = str(s)
    return s.replace("：", "——", 1) if "：" in s else s


def msgs_html(msgs, flag):
    """flag=bad/good → 命中句加红/绿光晕；客户左侧白气泡、老师右侧绿气泡。"""
    out = []
    for m in msgs:
        who = "c" if m.get("who") == "c" else "s"
        name = "客户" if who == "c" else "老师"
        tm = m.get("t") or ""
        cls = ["xr-row", who]
        bcls = ["xr-bub"]
        if m.get(flag):
            bcls.append(flag)
        if is_media(m.get("x", "")):
            bcls.append("img")
        head = ('<div class="xr-w2">%s%s</div>'
                % (name, ("　" + esc(tm)) if tm else ""))
        out.append('<div class="%s">%s<div class="%s">%s</div></div>'
                   % (" ".join(cls), head, " ".join(bcls), esc(m.get("x", ""))))
    return '<div class="xr-ms">%s</div>' % "".join(out)


def verdict_html(v):
    return esc(v).replace("未达到", "<em>未达到</em>")


def item_html(c):
    no, color = STAGE.get(c.get("stage", 1), ("", "#8C949F"))
    g = c["good"]
    lv = c.get("level") or ""
    lv_html = ('<span class="xr-lv"><i>意向</i>%s</span>' % esc(lv)) if lv else ""
    return """<article class="xr">
<div class="xr-h"><span class="xr-no">%s</span><span class="xr-type">%s</span><span class="xr-who">%s × %s</span><span class="xr-st" style="background:%s">%s</span><span class="xr-meta">%s<span class="xr-id">线索 %s</span></span></div>
<p class="xr-scene">同样的处境：<b>%s</b></p>
<div class="xr-cols">
<div class="xr-col bad"><h3>当时这么说 <span>未达标 · 系统判定关联原话</span></h3>
%s
<p class="xr-note"><b>问题在哪　</b>%s</p>
<p class="xr-vd">%s</p></div>
<div class="xr-col good"><h3>做对的样子 <span>%s · %s</span></h3>
%s
<p class="xr-note"><b>好在　</b>%s</p></div>
</div>
<p class="xr-jg"><b>记这一句</b>%s</p>
</article>""" % (esc(c.get("no", "")), esc(c.get("type", "")),
                esc(c.get("teacher", "")), esc(c.get("customer", "")),
                color, esc(no), lv_html, esc(c.get("id", "")),
                esc(scene_txt(c.get("scene", ""))), msgs_html(c["bad"]["msgs"], "bad"), esc(c["bad"].get("point", "")), verdict_html(c["bad"].get("verdict", "")),
                esc(g.get("case", "")), esc(g.get("by", "")),
                msgs_html(g["msgs"], "good"), esc(g.get("point", "")),
                esc(c.get("judge", "")))


def block_html(label, sales, groups):
    head = ('本期有 <em>%d</em> 条没讲对，正好是这个案例讲对的地方' % len(groups))
    items = "\n".join(item_html(c) for c in groups)
    return """<section class="xref %s" data-for="%s">
<div class="xref-hd"><span class="xt">对照</span><span class="xtt">%s</span><span class="xn">本页案例：%s（%s）<br>编号沿用《正反对照》页 · 左侧可凭线索 ID 回系统核对，右侧取自本案例原文</span></div>
<div class="xref-body">
%s
</div>
</section>""" % (MARK, esc(label), head, esc(label), esc(sales or ""), items)


def strip_old(page):
    """删掉上一次注入的块，保证重复运行字节级一致。"""
    while True:
        i = page.find('<section class="xref %s"' % MARK)
        if i < 0:
            break
        j = page.find("</section>", i)
        if j < 0:
            break
        page = page[:i] + page[j + len("</section>"):]
    while True:
        i = page.find(CSS_B)
        if i < 0:
            break
        j = page.find(CSS_E, i)
        if j < 0:
            break
        page = page[:i] + page[j + len(CSS_E):]
    return page


def sync_banner(page, by_case):
    """把页面顶部入口条里的组数同步成当前配置的数字。
    这段文案是手写在 HTML 里的（不是注入块），历史上多次忘记改（曾是 10 条／各 5 组）。
    只替换那一句里的三个数字，别的字一个不碰。"""
    total = sum(len(g) for g in by_case.values())
    ns = [len(g) for g in by_case.values()]
    per = str(ns[0]) if len(set(ns)) == 1 else "／".join(str(n) for n in ns)
    pat = r"(里挑 )\d+( 条：.*?各 )\d+( 组，全 )\d+( 组在对照页)"
    page, n = re.subn(pat,
                      lambda m: m.group(1) + str(total) + m.group(2) + per + m.group(3) + str(total) + m.group(4),
                      page, count=1, flags=re.S)
    return page, n


def backup(path):
    d = os.path.join(os.path.dirname(path), "_备份")
    os.makedirs(d, exist_ok=True)
    base, ext = os.path.splitext(os.path.basename(path))
    dst = os.path.join(d, "%s-加对照块前-%s%s" % (base, time.strftime("%m%d-%H%M"), ext))
    if os.path.exists(path):
        shutil.copy2(path, dst)
        return dst
    return ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--page", default=os.path.join(HERE, PAGE))
    ap.add_argument("--cfg", default=os.path.join(HERE, XCFG))
    ap.add_argument("--vcfg", default=os.path.join(HERE, VCFG))
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--force", action="store_true", help="页面被手改过也照样覆盖（慎用）")
    a = ap.parse_args()

    if not a.dry and not guard.guard(a.page, force=a.force, note="注入对照块"):
        return 2

    x = json.load(io.open(a.cfg, encoding="utf-8"))
    v = json.load(io.open(a.vcfg, encoding="utf-8"))
    # 案例顺序 → article id（m1 起），标签允许全角/半角括号差异
    idx = {}
    for i, cs in enumerate(v["cases"], 1):
        lb = cs["customer"]["label"]
        idx[lb] = i
        idx[lb.replace("（", "·").replace("）", "")] = i
        idx[lb.replace("（", "(").replace("）", ")")] = i
        idx[lb.replace(")", "·").replace("）", "·")] = i
    sales = {cs["customer"]["label"]: cs.get("sales", "") for cs in v["cases"]}

    pages = io.open(a.page, encoding="utf-8").read()
    pages = strip_old(pages)

    # CSS 注入到最后一个 </style> 前
    k = pages.rfind("</style>")
    assert k > 0
    pages = pages[:k] + CSS_B + CSS + CSS_E + pages[k:]

    by_case = {}
    for c in x["cases"]:
        by_case.setdefault(c["good"]["case"], []).append(c)

    pages, banner_n = sync_banner(pages, by_case)
    if banner_n:
        print("  入口条组数已同步（%d 组）" % sum(len(g) for g in by_case.values()))
    else:
        print("  入口条未找到组数文案，跳过同步")

    def _norm(s):
        return re.sub(r"[（）()·\s]", "", s)

    def find_aid(page, label):
        """按卡片里的「客户「XXX」」定位所属 article id。
        不能用配置顺序推 mN —— 卡片被删过之后编号不连续（m1/m5/m6/m7）。
        比对时去掉括号与间隔号差异（配置写「刘先生·南京」，页面写「刘先生（南京）」）。"""
        want = _norm(label)
        arts = [(m.start(), m.group(1)) for m in re.finditer(r'<article id="(m\d+)"', page)]
        for i, (s0, aid) in enumerate(arts):
            e0 = arts[i+1][0] if i+1 < len(arts) else len(page)
            seg = page[s0:e0]
            for m in re.finditer(r'客户「([^」]{1,20})」', seg):
                if _norm(m.group(1)) == want:
                    return aid
        return None

    report = []
    for case, groups in by_case.items():
        aid = find_aid(pages, case)
        if not aid:
            report.append((case, "未匹配到案例", 0))
            continue
        s = pages.find('<article id="%s"' % aid)
        if s < 0:
            report.append((case, "页面找不到 %s" % aid, 0))
            continue
        # 插在卡片 <figure> 内的末尾：卡片被整块注释时，对照块跟着一起藏，
        # 以后取消注释会一起回来；卡片正常时它就长在卡片底部。
        e = pages.find("</figure>", s)
        if e < 0 or e > pages.find("</article>", s):
            e = pages.find("</article>", s)
            where = "article"
        else:
            where = "figure"
        blk = block_html(case, sales.get(case, "") or sales.get(case.replace("·", "（") + "）", ""), groups)
        pages = pages[:e] + blk + pages[e:]
        hidden = pages.rfind("<!--", 0, e) > pages.rfind("-->", 0, e)
        report.append((case, aid, len(groups), where, hidden))

    for row in report:
        case, aid, n = row[0], row[1], row[2]
        where = row[3] if len(row) > 3 else ""
        hidden = row[4] if len(row) > 4 else False
        print("  %-14s → %-4s %s 组  插入 %s%s"
              % (case, aid, n if n else "×", where, "（随卡片注释一起隐藏）" if hidden else ""))
    if a.dry:
        print("（dry run，未写文件）")
        return
    b = backup(a.page)
    io.open(a.page, "w", encoding="utf-8", newline="\n").write(pages)
    guard.record(a.page, note="注入对照块")
    print("已写入", os.path.basename(a.page), len(pages.encode("utf-8")), "字节")
    if b:
        print("备份", b)


if __name__ == "__main__":
    import sys
    sys.exit(main() or 0)
