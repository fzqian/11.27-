# -*- coding: utf-8 -*-
"""把《配置_正反对照.json》里的对照组，按「对照的是哪个成交案例」注入到
价值传递页对应案例卡的底部，方便在案例里就地溯源。

每组卡头有「要点版 / 完整版」两个切换：完整版在卡片里把左右两栏换成整段会话，
两栏并排、各自滚动 —— 同一屏能对着看「同一个问题两边怎么答」，不弹层。

幂等：同一个页面重复运行，先删掉上次注入的块再插，不会叠加。
安全：写入前自动备份到同目录 _备份/。
守护：如果页面在上次脚本写入之后被手动改过（删卡 / 改字 / 调样式），
      默认**停手不写**，只打印提示；确实要覆盖时加 --force。

用法：
    python 注入对照块.py                 # 默认页面 + 默认配置
    python 注入对照块.py --page x.html --cfg 配置_正反对照.json
    python 注入对照块.py --force         # 明知会覆盖手改，仍然写
"""

XF_CSS = """
/* ---------- 卡内切换：要点版 / 完整版 ----------
   不弹层。点「完整版」就在卡片里把左右两栏换成整段会话，两栏并排、
   各自滚动 —— 同一屏里能对着看「同一个问题两边怎么答」。 */
.xrmodes{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin:0 0 13px}
.xrmode{appearance:none;font:inherit;font-size:13px;line-height:1;display:inline-flex;align-items:baseline;
  padding:8px 14px 9px;border-radius:999px;cursor:pointer;background:#fff;
  border:1px solid rgba(31,58,95,.22);color:#3F5675;
  transition:background .15s,color .15s,border-color .15s,box-shadow .15s}
.xrmode b{font-weight:700;margin:0 2px 0 5px;color:var(--ink3);font-variant-numeric:tabular-nums}
.xrmode:hover{background:#FBF9F3}
.xrmode:focus-visible{outline:2px solid #2563EB;outline-offset:2px}
.xrmode.on{background:#1F3A5F;border-color:#1F3A5F;color:#fff;box-shadow:0 1px 4px rgba(31,58,95,.28)}
.xrmode.on b{color:rgba(255,255,255,.72)}
.xrmtip{margin-left:auto;font-size:11.5px;color:var(--ink3);letter-spacing:.01em}
[data-xmode-pane][hidden]{display:none !important}

/* ---------- 完整版：两栏并排，各自滚动 ---------- */
.xfcols{display:grid;grid-template-columns:1fr 1fr;gap:14px}
.xfcols.one{grid-template-columns:1fr}
.xfcol{border:1px solid var(--line);border-radius:12px;padding:12px 13px 13px;background:#FCFBF8;
  display:flex;flex-direction:column;min-width:0}
.xfcol.bad{background:#FDF8F6;border-color:#F0DAD3}
.xfcol.good{background:#F7FBFA;border-color:#D6E8E2}
.xfchd{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin:0 0 10px}
.xfchd b{font-size:13px;letter-spacing:.08em;font-weight:700}
.xfcol.bad .xfchd b{color:#A33F31}
.xfcol.good .xfchd b{color:#0E9F6E}
.xfchd span{font-size:12px;color:var(--ink3)}
.xfjump{margin-left:auto;appearance:none;border:1px solid var(--line);background:#fff;
  border-radius:999px;padding:5px 10px 6px;font:inherit;font-size:12px;color:var(--ink2);
  cursor:pointer;line-height:1.2;white-space:nowrap}
.xfjump:hover{border-color:#D9D2C2;color:var(--ink)}
.xfchat{height:clamp(340px,54vh,560px);overflow:auto;-webkit-overflow-scrolling:touch;
  border-radius:9px;padding:12px 10px 16px;color:#111;overscroll-behavior:contain;
  /* 上下渐隐：滚到中段时提示「上面/下面还有」，不靠滚动条也知道能滚 */
  background:
    linear-gradient(#EDEDED 40%,rgba(237,237,237,0)) center top,
    linear-gradient(rgba(237,237,237,0),#EDEDED 60%) center bottom,
    radial-gradient(farthest-side at 50% 0,rgba(0,0,0,.15),rgba(0,0,0,0)) center top,
    radial-gradient(farthest-side at 50% 100%,rgba(0,0,0,.15),rgba(0,0,0,0)) center bottom,
    #EDEDED;
  background-repeat:no-repeat;
  background-size:100% 44px,100% 44px,100% 15px,100% 15px;
  background-attachment:local,local,scroll,scroll;
  scrollbar-width:thin;scrollbar-color:#C4C9D0 #EDEDED}
.xfchat::-webkit-scrollbar{width:11px}
.xfchat::-webkit-scrollbar-thumb{background:#C4C9D0;border:3px solid #EDEDED;border-radius:6px}
.xfchat::-webkit-scrollbar-thumb:hover{background:#AEB4BC}
.xfchat::-webkit-scrollbar-track{background:transparent}
.xffoot{margin:9px 0 0;font-size:11.5px;color:var(--ink3);line-height:1.55}
.xfnote{margin:11px 0 0;padding:9px 0 0 11px;border-left:3px solid var(--line);
  font-size:13.5px;color:#3C4553;line-height:1.75}
.xfcol.bad .xfnote{border-left-color:#E8A79B}
.xfcol.good .xfnote{border-left-color:#7FC4AE}
.xfcol.bad .xfnote b{color:#A33F31}
.xfcol.good .xfnote b{color:#0E9F6E}
.xfvd{margin:9px 0 0;font:12px/1.6 var(--mono);color:var(--ink3)}
.xfvd em{font-style:normal;color:#A33F31;font-weight:700}
.xflegend{display:flex;align-items:center;gap:7px;flex-wrap:wrap;margin:12px 0 0;
  font-size:11.5px;color:var(--ink3)}
.xflegend i{width:12px;height:12px;border-radius:3px;display:inline-block;flex:none}
.xflegend i.l1{background:#fff;box-shadow:0 0 0 2px rgba(206,158,44,.62) inset}
.xflegend i.l2{background:#fff;box-shadow:0 0 0 2px #D9534F inset;margin-left:6px}
.xflegend span{margin-left:auto}

/* ---------- 完整版里的气泡（微信观感） ---------- */
.xf-day{text-align:center;margin:14px 0 12px}
.xf-day span{font-size:11px;color:#8A8A8A;background:rgba(0,0,0,.06);
  border-radius:4px;padding:2px 8px 3px;letter-spacing:.02em}
.xf-r{display:flex;flex-direction:column;margin:0 0 9px}
.xf-r.m{margin-bottom:4px}
.xf-r.m .xf-nm{display:none}
.xf-r.c{align-items:flex-start}
.xf-r.s{align-items:flex-end}
.xf-nm{font-size:11px;color:#8A8A8A;margin:0 5px 3px;letter-spacing:.02em}
.xf-bub{position:relative;max-width:90%;padding:7px 11px 8px;border-radius:8px;
  font-size:14px;line-height:1.62;color:#111;white-space:pre-wrap;
  word-break:break-word;overflow-wrap:anywhere;user-select:text}
.xf-r.c .xf-bub{background:#fff;border:1px solid #DCDCDC}
.xf-r.s .xf-bub{background:#95EC69;border:1px solid #7FD254}
.xf-bub.media{background:#EAF2FB !important;border-color:#CFE0F5 !important;
  color:#4A6B8F;font-size:12.5px}
/* 卡里用到的原话：黄框；卡里标红/绿的那句：粗框 +「对照句」角标 */
.xf-r.hit1 .xf-bub{box-shadow:0 0 0 2px rgba(206,158,44,.62)}
.xf-r.hit1 .xf-nm{color:#9A6B14}
.xfcol.bad .xf-r.hit2 .xf-bub{box-shadow:0 0 0 3px #D9534F}
.xfcol.good .xf-r.hit2 .xf-bub{box-shadow:0 0 0 3px #17916A}
.xf-r.hit2 .xf-nm{font-weight:700}
.xfcol.bad .xf-r.hit2 .xf-nm{color:#A33F31}
.xfcol.good .xf-r.hit2 .xf-nm{color:#0B7A55}
.xf-r.hit2 .xf-bub{margin-top:11px}
.xf-r.hit2 .xf-bub::after{content:"对照句";position:absolute;top:-11px;
  font-size:10px;line-height:1;padding:2px 5px 3px;border-radius:4px;color:#fff;
  letter-spacing:.04em;font-weight:700}
.xf-r.c.hit2 .xf-bub::after{right:-2px;background:#D9534F}
.xf-r.s.hit2 .xf-bub::after{left:-2px;background:#17916A}
.xf-band{border-left:4px solid #9AA6B2;background:rgba(255,255,255,.72);color:#3F5675;
  border-radius:2px;padding:4px 10px 6px;margin:14px 0 10px;font-size:13px;
  font-weight:600;line-height:1.55}
/* ---------- 要点彩标（与《接通建联》页同一套 ①②③④） ----------
   色条贴气泡内侧、圈号挂在气泡上方，栏头一行图例说明每个号是什么。
   只标「这句在完成哪一项」，不改判定、不改文字。 */
.xf-tgbar{position:absolute;top:5px;bottom:5px;width:4px;border-radius:2px;pointer-events:none}
.xf-r.s .xf-tgbar{right:3px}
.xf-r.c .xf-tgbar{left:3px}
.xf-r.tg.c .xf-bub{padding-left:18px}
.xf-r.tg.s .xf-bub{padding-right:18px}
.xf-chips{display:flex;gap:4px;margin:0 5px 3px}
.xf-r.s .xf-chips{justify-content:flex-end}
.xf-chip{color:#fff;font-size:10.5px;line-height:1.3;padding:1px 5px 2px;border-radius:4px;
  font-weight:700;letter-spacing:.02em}
.xf-tags{display:flex;flex-wrap:wrap;gap:9px 12px;margin:0 0 9px;padding:5px 9px 6px;
  border-radius:7px;background:rgba(255,255,255,.7);border:1px solid #E3E8EA;
  font-size:11.5px;color:var(--ink2)}
.xf-tags span{display:inline-flex;align-items:center;gap:4px;white-space:nowrap}
.xf-tags i{width:9px;height:9px;border-radius:2px;flex:none}
.xf-band.xf-note{border-left:3px solid;border-radius:3px 6px 6px 3px;font-weight:600;
  font-size:12.5px;line-height:1.62;padding:5px 10px 6px;margin:10px 0 2px}
.xf-empty{padding:40px 10px;text-align:center;color:#8A8A8A;font-size:13px}

@media print{
  .xrmodes,.xfwrap{display:none !important}
}

@media (max-width:880px){
  .xfcols{grid-template-columns:1fr}
  .xfchat{height:min(52vh,420px)}
  .xrmtip{display:none}
  .xf-bub{font-size:14px;max-width:92%}
}
"""
import argparse
import io
import json
import os
import re
import shutil
import time

import 写入守护 as guard

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = "价值传递(可用于案例分享).html"
XCFG = "配置与数据/配置_正反对照.json"
VCFG = "配置与数据/配置_价值传递.json"
DATA = "配置与数据/数据_完整记录.json"
MARK = "xref-auto"
# 注意：不能用 HTML 注释做标记 —— 卡片正文是被 <!-- --> 注释掉的，
# 标记里的 "-->" 会提前结束那层注释，把内容放出来。这里只用 CSS 注释 + class 定位。
CSS_B = "/*XREF-CSS-BEGIN*/"; CSS_E = "/*XREF-CSS-END*/"
DATA_B = "<!--XR-DATA-S-->"; DATA_E = "<!--XR-DATA-E-->"
LEGACY_B = "<!--XR-DRAWER-S-->"; LEGACY_E = "<!--XR-DRAWER-E-->"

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
.xref-hd .xn{margin-left:auto;font-size:11.5px;color:var(--ink3);line-height:1.5;text-align:right;
  max-width:58%;flex:0 1 auto}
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
/* 单栏时别铺满：气泡是左右分开排的，一栏拉到 1100px 中间全是空 */
.xr-cols.only{grid-template-columns:1fr;max-width:720px;margin:0 auto}
.xr-col{border:1px solid var(--line);border-radius:12px;padding:15px 16px 16px;
  background:#FCFBF8;display:flex;flex-direction:column;min-width:0}
.xr-col.bad{background:#FDF8F6;border-color:#F0DAD3}
.xr-col.good{background:#F7FBFA;border-color:#D6E8E2}
.xr-col h3{margin:0 0 2px;font-size:13px;letter-spacing:.09em;
  display:flex;align-items:center;gap:8px;flex-wrap:wrap;font-weight:700}
.xr-col.bad h3{color:#A33F31}
.xr-col.good h3{color:#0E9F6E}
.xr-col h3 span{font-weight:400;letter-spacing:0;color:var(--ink3);font-size:12.5px}
/* 「✓ 已成交」：正例是不是真成交，决定了老师敢不敢照着讲。
   目录名不作数（里面混着退单的），所以每一组都按原文核过再标，鼠标悬停给出依据。 */
.xr-col h3 .xr-deal{background:#E6F9F1;color:#0B7A55;border:1px solid #7FC4AE;border-radius:999px;
  padding:1px 8px 2px;font-size:11.5px;font-weight:700;letter-spacing:.02em;cursor:help;
  font-weight:700;white-space:nowrap}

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

/* ---------- 要点条（照《接通建联》页：①说明 + 圈号 + 竖色条） ---------- */
.xr-band{border-left:3px solid var(--line);border-radius:3px 6px 6px 3px;
  padding:5px 10px 6px;font-size:12.5px;line-height:1.62;font-weight:600;margin:2px 0 0}
.xr-band b{font-weight:800;margin-right:5px}
.xr-chips{display:flex;gap:3px;margin:0 4px 3px}
.xr-row.s .xr-chips{justify-content:flex-end}
.xr-row.c .xr-chips{justify-content:flex-start}
.xr-chip{color:#fff;font-size:10px;line-height:1.35;padding:1px 4px 2px;border-radius:3px;
  font-weight:700;letter-spacing:.02em}
.xr-row .xr-bub{position:relative}
.xr-bar{position:absolute;top:6px;bottom:6px;left:0;width:3px;border-radius:2px}
.xr-row.s .xr-bar{left:auto;right:0}
.xr-row.c .xr-bub.tg{padding-left:17px}
.xr-row.s .xr-bub.tg{padding-right:17px}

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


def stage_from_tags(defs, circ=None):
    """组卡头的阶段 chip（「①形态」那种）也要跟着 tags_def 走。

    定级探需的三个要点是「4 问 / 动机与顾虑 / 时间与资金门槛」，沿用价值传递
    写死的「形态/出口/落点」就串味了——老师会以为这页也在讲形态。配置里写了
    tags_def 就用它重建，没写（接通页四要件）还按原样。
    """
    out = {}
    for k, val in (defs or {}).items():
        try:
            i = int(k)
        except (TypeError, ValueError):
            continue
        name = str(val[0]) if val else ""
        color = str(val[1]) if len(val) > 1 else "#8C949F"
        out[i] = ((circ or {}).get(k, "") + name, color)
    return out or dict(STAGE)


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


def msgs_html(msgs, flag, notes=None, tags=None):
    """flag=bad/good → 命中句加红/绿光晕；客户左侧白气泡、老师右侧绿气泡。

    notes（可选）＝要点条：写在第 a 句之前一条「① 说明」，照《接通建联》页 cl-band 的做法。
    tags（可选）＝每句命中哪几项，[{k, a, b}]，**同一句可以给多个 k**（原面板就是这么标的：
    开场那一句同时是 ①②③）。给了 tags 就按 tags 标；没给才退回「按 notes 的区间整段挂一个号」。
    """
    notes = notes or []
    tags_at, band_at = {}, {}
    for nt in notes:
        k = str(nt.get("k", ""))
        a = int(nt.get("a", 0) or 0)
        if k in TAG_DEF and a >= 1:
            band_at.setdefault(a - 1, []).append(nt)
    for t in (tags if tags else notes):
        k = str(t.get("k", ""))
        if k not in TAG_DEF:
            continue
        a, b = int(t.get("a", 0) or 0), int(t.get("b", 0) or 0)
        if a < 1 or b < a:
            continue
        for i in range(a - 1, min(b, len(msgs))):
            tags_at.setdefault(i, [])
            if k not in tags_at[i]:
                tags_at[i].append(k)

    out = []
    for i, m in enumerate(msgs):
        for nt in band_at.get(i, []):
            out.append(band_html(nt))
        who = "c" if m.get("who") == "c" else "s"
        name = "客户" if who == "c" else "老师"
        tm = m.get("t") or ""
        cls = ["xr-row", who]
        bcls = ["xr-bub"]
        if m.get(flag):
            bcls.append(flag)
        if is_media(m.get("x", "")):
            bcls.append("img")
        ks = tags_at.get(i) or []
        head = ('<div class="xr-w2">%s%s</div>'
                % (name, ("　" + esc(tm)) if tm else ""))
        chips = ""
        if ks:
            cls.append("tg")
            bcls.append("tg")
            chips = ('<div class="xr-chips">%s</div>'
                     % "".join('<span class="xr-chip" style="background:%s">%s %s</span>'
                               % (TAG_DEF[k][1], CIRC[k], TAG_DEF[k][0]) for k in ks))
        bar = ""
        if ks:
            col = TAG_DEF[ks[0]][1] if len(ks) == 1 else \
                "linear-gradient(%s)" % ",".join(
                    "%s %d%% %d%%" % (TAG_DEF[k][1], j * 100 // len(ks), (j + 1) * 100 // len(ks))
                    for j, k in enumerate(ks))
            bar = '<i class="xr-bar" style="background:%s"></i>' % col
        out.append('<div class="%s">%s%s<div class="%s">%s%s</div></div>'
                   % (" ".join(cls), head, chips, " ".join(bcls), bar, esc(m.get("x", ""))))
    return '<div class="xr-ms">%s</div>' % "".join(out)


def verdict_html(v):
    return esc(v).replace("未达到", "<em>未达到</em>")


def modes_html(c, nmap):
    """卡头的「要点版 / 完整版」切换条。没有完整数据就不出这一行。"""
    nb, ng = (nmap or {}).get(c.get("no", ""), (0, 0))
    if not nb and not ng:
        return ""
    slim = len((c.get("bad") or {}).get("msgs") or []) + len(c["good"]["msgs"])
    return ('<div class="xrmodes">'
            '<button type="button" class="xrmode on" data-xmode="slim">要点版<b>%d</b>条</button>'
            '<button type="button" class="xrmode" data-xmode="full">完整版<b>%d</b>条</button>'
            '<span class="xrmtip">完整版左右两栏同时展开，可对着看</span></div>'
            % (slim, nb + ng))


TAG_DEF = {"1": ("自我介绍", "#2563EB", "#E8EFFF"), "2": ("称呼客户", "#0E9F6E", "#E6F9F1"),
           "3": ("说明来意", "#D97706", "#FFF4DF"), "4": ("客户回应", "#7C3AED", "#F2EBFE")}
CIRC = {"1": "①", "2": "②", "3": "③", "4": "④"}
# 完整版右栏的来源说明：各页说的不是同一份材料，配置里 src_note 可改
SRC_NOTE = "《价值传递》案例原文"


def js_tag_lines():
    """按当前 TAG_DEF / CIRC 生成 JS 里的 TG、TN 两行。

    这样「4 问 / 动机与顾虑 / 门槛」这类别的阶段口径，也能正确显示在
    完整版那一栏的标签上，不用另抄一份 JS。默认（四要件）生成结果与原字面量一致。
    """
    tg = ", ".join("'%s': ['%s', '%s', '%s']" % (k, TAG_DEF[k][1], CIRC.get(k, ""), TAG_DEF[k][2])
                   for k in sorted(TAG_DEF))
    tn = ", ".join("'%s': '%s'" % (k, TAG_DEF[k][0]) for k in sorted(TAG_DEF))
    return "  var TG = { %s };" % tg, "  var TN = { %s };" % tn


def band_html(nt):
    """一条要点说明：圈号 + 一句话，浅底 + 左侧同色竖线（照《接通建联》页的 cl-band）。"""
    k = str(nt.get("k", ""))
    if k not in TAG_DEF:
        return ""
    _, col, lig = TAG_DEF[k]
    return ('<div class="xr-band" style="color:%s;background:%s;border-left-color:%s">'
            '<b>%s</b> %s</div>' % (col, lig, col, CIRC[k], esc(nt.get("t", ""))))


def notes_ks(c):
    """这组用到的要点号（按出现顺序）。"""
    ks = []
    for nt in (c.get("good", {}).get("notes") or []):
        k = str(nt.get("k", ""))
        if k in TAG_DEF and k not in ks:
            ks.append(k)
    return ks


def tags_legend(c):
    """右栏头的要点图例：**固定四个**，跟《接通建联》页那块面板一样
    （①自我介绍 ②称呼客户 ③说明来意 ④客户回应），不随这组用没用到而增减。"""
    g = c.get("good", {})
    if not (g.get("tags") or g.get("notes")):
        return ""
    parts = "".join('<span><i style="background:%s"></i>%s%s</span>'
                    % (TAG_DEF[k][1], CIRC[k], TAG_DEF[k][0]) for k in sorted(TAG_DEF))
    return '<div class="xf-tags">%s</div>\n' % parts


def _tags_legend_unused(c):
    ks = []
    for t in (c.get("good", {}).get("tags") or []):
        k = str(t.get("k", ""))
        if k in TAG_DEF and k not in ks:
            ks.append(k)
    if not ks:
        return ""
    parts = "".join('<span><i style="background:%s"></i>%s%s</span>'
                    % (TAG_DEF[k][1], CIRC[k], TAG_DEF[k][0]) for k in sorted(ks))
    return '<div class="xf-tags">%s</div>\n' % parts


def full_html(c, nmap):
    """完整版两栏：左当时、右做对，各自滚动，中间不隔断 —— 一屏能对照。"""
    nb, ng = (nmap or {}).get(c.get("no", ""), (0, 0))
    if not nb and not ng:
        return ""
    g = c["good"]
    if not nb:
        # 只放正例的组：完整版只有右栏，铺满整个宽度。
        # 不画空的左栏 —— 会让人以为数据没取到
        return (
            '<div class="xfwrap" data-xmode-pane="full" hidden>\n'
            '<div class="xfcols one">\n'
            '<div class="xfcol good">\n'
            '<div class="xfchd"><b>做对的样子</b><span>%s · 完整 %d 条</span>%s'
            '<button type="button" class="xfjump" data-xjump="good">跳到对照处</button></div>\n'
            '%s'
            '<div class="xfchat" data-xside="good"></div>\n'
            '<p class="xffoot">来源：%s · 与本页上方卡片同源</p>\n'
            '<p class="xfnote"><b>好在　</b>%s</p>\n'
            '</div>\n'
            '</div>\n'
            '<p class="xflegend"><i class="l1"></i>黄框＝卡里用到的原话'
            '<i class="l2"></i>红／绿粗框＝卡里标出的那句</p>\n'
            '</div>'
            % (esc(g.get("case", "")), ng, deal_badge(g), tags_legend(c), esc(SRC_NOTE),
               esc(g.get("point", "")))
        )
    return (
        '<div class="xfwrap" data-xmode-pane="full" hidden>\n'
        '<div class="xfcols">\n'
        '<div class="xfcol bad">\n'
        '<div class="xfchd"><b>当时这么说</b><span>完整 %d 条</span>'
        '<button type="button" class="xfjump" data-xjump="bad">跳到对照处</button></div>\n'
        '<div class="xfchat" data-xside="bad"></div>\n'
        '<p class="xffoot">来源：鲁班质检会话原文 · 时间按库内记录</p>\n'
        '<p class="xfnote"><b>问题在哪　</b>%s</p>\n'
        '<p class="xfvd">%s</p>\n'
        '</div>\n'
        '<div class="xfcol good">\n'
        '<div class="xfchd"><b>做对的样子</b><span>%s · 完整 %d 条</span>%s'
        '<button type="button" class="xfjump" data-xjump="good">跳到对照处</button></div>\n'
        '%s'
        '<div class="xfchat" data-xside="good"></div>\n'
        '<p class="xffoot">来源：%s · 与本页上方卡片同源</p>\n'
        '<p class="xfnote"><b>好在　</b>%s</p>\n'
        '</div>\n'
        '</div>\n'
        '<p class="xflegend"><i class="l1"></i>黄框＝卡里用到的原话'
        '<i class="l2"></i>红／绿粗框＝卡里标出的那句<span>两栏各自滚动</span></p>\n'
        '</div>'
        % (nb, esc(c["bad"].get("point", "")),
           verdict_html(c["bad"].get("verdict", "")),
           esc(g.get("case", "")), ng, deal_badge(g), tags_legend(c), esc(SRC_NOTE),
           esc(g.get("point", "")))
    )


def deal_badge(g):
    """「✓ 已成交」小徽章。good.deal 写的是成交依据，悬停可见。
    不写就不标 —— 没核过的案例不能默认打勾。"""
    d = (g or {}).get("deal")
    if not d:
        return ""
    tip = d if isinstance(d, str) else "已按聊天原文确认成交"
    return '<span class="xr-deal" title="%s">✓ 已成交</span>' % esc(tip)


def item_html(c, nmap=None):
    no, color = STAGE.get(c.get("stage", 1), ("", "#8C949F"))
    g = c["good"]
    lv = c.get("level") or ""
    lv_html = ('<span class="xr-lv"><i>意向</i>%s</span>' % esc(lv)) if lv else ""
    # 定级探需的 type 与阶段名同义（「4 问」/「动机与顾虑」/「时间与资金门槛」），
    # 和右边那个 chip 撞在一起就成了「4 问 × ①4 问」。同义时只留 chip。
    type_txt = (c.get("type") or "").strip()
    if type_txt and no and type_txt == no[1:]:
        type_txt = ""
    type_html = ('<span class="xr-type">%s</span>' % esc(type_txt)) if type_txt else ""
    # good.deal 写了就标「✓ 已成交」，写的内容是成交依据（悬停可见）。
    # 不写就不标 —— 老页面（价值传递）没核过成交，不能默认打勾。
    deal_html = deal_badge(g)

    good_col = ('<div class="xr-col good"><h3>做对的样子 <span>%s · %s</span>%s</h3>\n'
                '%s\n'
                '<p class="xr-note"><b>好在　</b>%s</p></div>\n'
                % (esc(g.get("case", "")), esc(g.get("by", "")), deal_html,
                   msgs_html(g["msgs"], "good", g.get("notes"), g.get("tags")),
                   esc(g.get("point", ""))))

    # 只放正例的组（补进来的四问成交案例）：没有配套反例，左栏空着不如不画，
    # 一栏铺满反而好读。配置里写 only_good: true 走这条。
    only = bool(c.get("only_good"))
    if only:
        cols = '<div class="xr-cols only" data-xmode-pane="slim">\n' + good_col + '</div>\n'
        scene = ('<p class="xr-scene">同样的处境：<b>%s</b></p>\n'
                 % esc(scene_txt(c.get("scene", "")))) if c.get("scene") else ""
    else:
        cols = ('<div class="xr-cols" data-xmode-pane="slim">\n'
                '<div class="xr-col bad"><h3>当时这么说 <span>未达标 · 系统判定关联原话</span></h3>\n'
                '%s\n'
                '<p class="xr-note"><b>问题在哪　</b>%s</p>\n'
                '<p class="xr-vd">%s</p></div>\n'
                % (msgs_html(c["bad"]["msgs"], "bad"), esc(c["bad"].get("point", "")),
                   verdict_html(c["bad"].get("verdict", ""))) + good_col + '</div>\n')
        scene = ('<p class="xr-scene">同样的处境：<b>%s</b></p>\n'
                 % esc(scene_txt(c.get("scene", ""))))

    return (
        '<article class="xr" data-xno="%s">\n'
        '<div class="xr-h"><span class="xr-no">%s</span>%s'
        '<span class="xr-who">%s × %s</span><span class="xr-st" style="background:%s">%s</span>'
        '<span class="xr-meta">%s</span></div>\n'
        '%s'
        '%s\n'
        '%s'
        '%s'
        '<p class="xr-jg"><b>记这一句</b>%s</p>\n'
        '</article>'
        % (esc(c.get("no", "")), esc(c.get("no", "")), type_html,
           "招生老师", "客户",   # 对外页面不出现真实姓名，配置里的原名保留用于溯源
           color, esc(no), lv_html,
           scene,
           modes_html(c, nmap),
           cols,
           full_html(c, nmap),
           esc(c.get("judge", "")))
    )


NOTE_DEFAULT = "编号沿用《正反对照》页 · 每组可切「完整版」左右并排对照"


def block_html(label, sales, groups, nmap=None, off=None, note=None, head=None, head_case=None, tag="对照"):
    """head：块头标题，缺省是「本期有 N 条没讲对…」；可写 {n} 占位。
    head_case：块头右侧那行小字，给了就整行替换（不写「本页案例：X」那种）。
    为什么要有这两个：有的页面（方案报价）对照块是**独立追加**的，正例不是本页那张卡，
    再写「本页案例：赵先生」会指错人。"""
    head = (head or "本期有 <em>{n}</em> 条没讲对，正好是这个案例讲对的地方").replace("{n}", str(len(groups)))
    items = "\n".join(
        ("<!--\n%s\n-->" % item_html(c, nmap)) if (off and c.get("no") in off) else item_html(c, nmap)
        for c in groups)
    # 块头右侧那行小字按阶段配置走：定级探需/方案报价说的不是「编号沿用」那套。
    # 配置里的 head_note 由我们自己写，允许带 <br>，所以原样输出。
    if head_case is not None:
        xn = str(head_case)
    else:
        xn = ((note or "").strip() or esc(NOTE_DEFAULT)).replace("\n", "")
        xn = "本页案例：%s（%s）<br>%s" % (esc(label), esc(sales or ""), xn)
    return """<section class="xref %s" data-for="%s">
<div class="xref-hd"><span class="xt">%s</span><span class="xtt">%s</span><span class="xn">%s</span></div>
<div class="xref-body">
%s
</div>
</section>""" % (MARK, esc(label), tag, head, xn, items)


XF_JS = r"""
<script>
/* 卡内「要点版 / 完整版」：完整版左右两栏并排、各自滚动。
   数据在 #xfData，切到完整版才渲染（全站两千多条，不能进首屏 DOM）。
   由 注入对照块.py 生成，改配置重跑即可，别手改这一段。 */
(function () {
  var el = document.getElementById('xfData');
  if (!el) return;
  var D;
  try { D = JSON.parse(el.textContent); } catch (e) { return; }
  var MEDIA = { '图片': 1, '表情': 1, '文件': 1, '链接': 1, '语音': 1, '视频': 1, '聊天记录': 1, '14': 1, '28': 1 };

  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c];
    });
  }

  /* marks: [[句子下标, 1=卡里用到 / 2=卡里标红绿的那句], ...]
     同一段会话被多组引用，标记按组传进来 —— 切 01 只标 01 用到的句子。
     tags: {句子下标: ["1","4"]} —— 这句在完成哪一项（①自我介绍 ②称呼客户 ③说明来意 ④客户回应）。
     一套口径来自《接通建联》页，颜色不另起一套。 */
  var TG = { '1': ['#2563EB', '①', '#E8EFFF'], '2': ['#0E9F6E', '②', '#E6F9F1'],
             '3': ['#D97706', '③', '#FFF4DF'], '4': ['#7C3AED', '④', '#F2EBFE'] };
  /* 句子上方那个小标签要写全：光一个 ④ 看到中间就忘了是啥意思。
     要点条（xf-band）里只留圈号，不重复名称。 */
  var TN = { '1': '自我介绍', '2': '称呼客户', '3': '说明来意', '4': '客户回应' };

  function render(t, marks, tags, notes) {
    if (!t || !t.m || !t.m.length) return '<div class="xf-empty">这段记录没有取到原文</div>';
    var M = {}, k;
    for (k = 0; k < (marks || []).length; k++) M[marks[k][0]] = marks[k][1];
    /* notes: [{i:完整版下标, k:'1', t:'一句要点'}] —— 在这条消息前插一条要点说明，
       和要点版里那条一模一样，切过去位置也对得上 */
    var NB = {};
    for (k = 0; k < (notes || []).length; k++) NB[notes[k].i] = notes[k];
    var out = [], lastDay = '';
    for (var i = 0; i < t.m.length; i++) {
      var m = t.m[i];
      if (NB[i]) {
        var NC = TG[NB[i].k] || ['#8A8A8A', '', '#F2F2F2'];
        out.push('<div class="xf-band xf-note" style="color:' + NC[0] + ';background:' + (NC[2] || '#F2F2F2')
          + ';border-left-color:' + NC[0] + '"><b>' + NC[1] + '</b> ' + esc(NB[i].t) + '</div>');
      }
      /* band 伪消息：[band, '', 文本, 字色, 底色]。定级核对那两条要按四问的
         红／绿分色，老数据没有 3、4 位，走默认样式，行为不变。 */
      if (m[0] === 'band') {
        var bc = m[3] || '', bb = m[4] || '';
        out.push('<div class="xf-band"' + (bc ? ' style="color:' + esc(bc)
          + ';border-left-color:' + esc(bc) + ';background:' + esc(bb || 'rgba(255,255,255,.72)') + '"' : '')
          + '>' + esc(m[2]) + '</div>');
        continue;
      }
      var day = String(m[1] || '').slice(0, 5);
      if (day && day !== lastDay) {
        /* t.lab 可选：按天给「10 月 7 日 周三 · 建联 → 讲证书」这种带标题的日头。
           不给就还是默认的小日期条，老页面行为不变。 */
        var L = (t.lab || {})[day];
        if (L) {
          out.push('<div class="xf-dayhd"><b>' + esc(L[0]) + '</b>'
            + (L[1] ? '<span>' + esc(L[1]) + '</span>' : '') + '</div>');
        } else {
          out.push('<div class="xf-day"><span>' + esc(day) + '</span></div>');
        }
        lastDay = day;
      }
      var who = m[0] === 'c' ? 'c' : 's';
      var f = M[i] || 0;
      var media = !!MEDIA[m[3]];
      var tg = (tags || {})[i] || [];
      var cls = 'xf-r ' + who + (media ? ' m' : '') + (tg.length ? ' tg' : '')
        + (f === 2 ? ' hit2' : (f === 1 ? ' hit1' : ''));
      var bcls = 'xf-bub' + (media ? ' media' : '');
      var tm = m[1] ? ' title="' + esc(m[1]) + '"' : '';
      var chips = '', bar = '';
      if (tg.length) {
        chips = '<div class="xf-chips">';
        for (var q = 0; q < tg.length; q++) {
          var C = TG[tg[q]] || ['#8A8A8A', ''];
          chips += '<span class="xf-chip" style="background:' + C[0] + '">' + C[1]
            + (TN[tg[q]] ? ' ' + TN[tg[q]] : '') + '</span>';
        }
        chips += '</div>';
        /* 一句同属两项时色条画双色（接通页的做法）——硬分段，不用渐变过渡 */
        var stops = [];
        for (var r = 0; r < tg.length; r++) {
          var c2 = (TG[tg[r]] || ['#8A8A8A'])[0];
          stops.push(c2 + ' ' + (100 * r / tg.length) + '%');
          stops.push(c2 + ' ' + (100 * (r + 1) / tg.length) + '%');
        }
        bar = '<i class="xf-tgbar" style="background:' +
          (tg.length > 1 ? 'linear-gradient(' + stops.join(',') + ')' : stops[0].split(' ')[0]) + '"></i>';
      }
      out.push('<div class="' + cls + '">' + chips
        + '<div class="xf-nm">' + (who === 'c' ? '客户' : '老师') + '</div>'
        + '<div class="' + bcls + '"' + tm + '>' + bar + esc(m[2]) + '</div></div>');
    }
    return out.join('');
  }

  /* 自己算位移，比 scrollIntoView 稳（嵌套滚动容器里 smooth 经常不动） */
  function center(chat, hit, smooth) {
    if (!hit) return false;
    var cr = chat.getBoundingClientRect(), hr = hit.getBoundingClientRect();
    var top = Math.max(0, chat.scrollTop + (hr.top - cr.top) - chat.clientHeight / 2 + hr.height / 2);
    if (smooth && chat.scrollTo) chat.scrollTo({ top: top, behavior: 'smooth' });
    else chat.scrollTop = top;
    return true;
  }

  function load(card, no) {
    var g = D.groups[no];
    if (!g) return;
    var chats = card.querySelectorAll('.xfchat');
    for (var i = 0; i < chats.length; i++) {
      if (chats[i].getAttribute('data-done')) continue;
      var side = chats[i].getAttribute('data-xside'), t, mk, tg = {}, nt = [];
      if (side === 'bad') { t = D.bad[g.bad] || {}; mk = t.marks || []; }
      else {
        t = D.good[g.good] || {};
        mk = (t.marks || {})[no];
        tg = (t.tags || {})[no] || {};
        nt = (t.notes || {})[no] || [];
      }
      chats[i].innerHTML = render(t, mk, tg, nt);
      chats[i].setAttribute('data-done', '1');
    }
  }

  function setMode(card, m) {
    var btns = card.querySelectorAll('.xrmode');
    for (var i = 0; i < btns.length; i++) {
      btns[i].classList.toggle('on', btns[i].getAttribute('data-xmode') === m);
    }
    var panes = card.querySelectorAll('[data-xmode-pane]');
    for (var j = 0; j < panes.length; j++) {
      panes[j].hidden = panes[j].getAttribute('data-xmode-pane') !== m;
    }
    if (m !== 'full') return;
    var no = card.getAttribute('data-xno');
    load(card, no);
    // 短记录：两侧各自停在对照处，一左一右同一屏看「同一处怎么答」。
    // 长记录（整条线索，如接通页 242 条）：回到开头 —— 硬居中会把日头和第一天开头挤出去，
    // 读者反而不知道从哪看起；要对齐到某一句用栏里的「跳到对照处」。
    var chats = card.querySelectorAll('.xfchat');
    /* 定级核对那两条是单栏、跨好几天 —— 居中到某一句会把开头和日头挤出去，
       这里一律从头读；要对齐到四问落点用栏里的「跳到四问落点」。 */
    var gz = card.closest('#gradezone');
    for (var k = 0; k < chats.length; k++) {
      var ch = chats[k];
      if (gz || /^P\d/.test(no) || ch.querySelectorAll('.xf-r').length > 60) { ch.scrollTop = 0; continue; }
      center(ch, ch.querySelector('.hit2') || ch.querySelector('.hit1'), false);
    }
    // 切完把「切换条 + 两栏」框进一屏：以切换条为锚，不用再上下找
    var wrap = card.querySelector('.xfwrap'), bar = card.querySelector('.xrmodes');
    if (!wrap || !bar) return;
    var rb = bar.getBoundingClientRect(), rw = wrap.getBoundingClientRect();
    if (rb.top < 66 || rw.bottom > window.innerHeight - 6) {
      var cur = window.pageYOffset || document.documentElement.scrollTop;
      var y = Math.max(0, cur + rb.top - 68);
      // 远距离用平滑滚动会拖两秒（主页面 html 还设了 scroll-behavior:smooth），
      // 这里临时关掉它直接跳；只在近处才滑一下
      if (Math.abs(y - cur) > window.innerHeight * 1.2) {
        var root = document.documentElement, old = root.style.scrollBehavior;
        root.style.scrollBehavior = 'auto';
        window.scrollTo(0, y);
        root.style.scrollBehavior = old;
      } else {
        window.scrollTo({ top: y, behavior: 'smooth' });
      }
    }
  }

  document.addEventListener('click', function (e) {
    var t = e.target;
    if (!t.closest) return;
    var b = t.closest('.xrmode');
    if (b) {
      var card = b.closest('article');
      if (card) setMode(card, b.getAttribute('data-xmode'));
      return;
    }
    var j = t.closest('.xfjump');
    if (j) {
      var col = j.closest('.xfcol');
      var chat = col && col.querySelector('.xfchat');
      if (!chat) return;
      if (!center(chat, chat.querySelector('.hit2') || chat.querySelector('.hit1'), true)) {
        var old = j.textContent;
        j.textContent = '这组没有标出的句子';
        setTimeout(function () { j.textContent = old; }, 1400);
      }
    }
  });
})();
</script>"""


def resolve_tags(c, full):
    """配置里写的是**要点版**的句号（good.tags = [{k: 要点号, a: 第几句, b: 第几句}]），
    这里按原文逐句去完整版里定位下标 —— 同一句在 242 条里的位置不用手数。
    定位从上一个命中往后推进，避免「可以的」这种短句撞到前面那句。
    → {完整版下标: ["1","4"]}"""
    spec = (c.get("good") or {}).get("tags") or []
    if not spec or not full:
        return {}
    msgs = c["good"].get("msgs") or []
    out, pos, miss, seen_at = {}, 0, 0, {}
    for t in spec:
        k = str(t.get("k", ""))
        a, b = int(t.get("a", 0) or 0), int(t.get("b", 0) or 0)
        if k not in TAG_DEF or a < 1 or b < a:
            continue
        for idx in range(a - 1, b):
            if idx >= len(msgs):
                break
            # 显示版可能被截断（多行合并成两句），定位要用 raw 里的原文
            txt = (msgs[idx].get("raw") or msgs[idx].get("x") or "").strip()
            if not txt:
                continue
            if idx in seen_at:            # 同一句再挂第二个号，直接用上次算出的下标
                key = str(seen_at[idx])
                out.setdefault(key, [])
                if k not in out[key]:
                    out[key].append(k)
                continue
            hit = None
            for i in range(pos, len(full)):
                if (full[i][2] or "").strip() == txt:
                    hit = i
                    break
            if hit is None:                       # 上一处之后没有，回头全局找一次
                for i in range(len(full)):
                    if (full[i][2] or "").strip() == txt:
                        hit = i
                        break
            if hit is None:
                miss += 1
                continue
            key = str(hit)
            seen_at[idx] = hit
            out.setdefault(key, [])
            if k not in out[key]:
                out[key].append(k)
            pos = hit + 1
    if miss:
        print("  要点定位：组 %s 有 %d 句在完整版里没找到" % (c.get("no"), miss))
    return out


def resolve_notes(c, full):
    """配置里的 good.notes（要点版句号）→ 完整版下标，用于在完整版里插同一条要点说明。

    只按每条要点的**第一句**去定位（那条说明本来就写在这一句之前），
    同样从上一个命中往后推进，避免「好的」这种短句撞到前面。
    → [{"i": 完整版下标, "k": "1", "n": "短名", "t": "说明"}]
    """
    spec = (c.get("good") or {}).get("notes") or []
    if not spec or not full:
        return []
    msgs = c["good"].get("msgs") or []
    out, pos, miss = [], 0, 0
    for nt in spec:
        k = str(nt.get("k", ""))
        a = int(nt.get("a", 0) or 0)
        if k not in TAG_DEF or a < 1 or a > len(msgs):
            continue
        txt = (msgs[a - 1].get("raw") or msgs[a - 1].get("x") or "").strip()
        if not txt:
            continue
        hit = None
        for i in range(pos, len(full)):
            if (full[i][2] or "").strip() == txt:
                hit = i
                break
        if hit is None:
            for i in range(len(full)):
                if (full[i][2] or "").strip() == txt:
                    hit = i
                    break
        if hit is None:
            miss += 1
            continue
        out.append({"i": hit, "k": k, "n": nt.get("n", ""), "t": nt.get("t", "")})
        pos = hit + 1
    if miss:
        print("  要点条定位：组 %s 有 %d 条在完整版里没找到" % (c.get("no"), miss))
    return out


def resolve_note_tags(c, full):
    """notes 的 a..b 展开成「完整版下标 → 要点号」，气泡上的圈号靠它。"""
    spec = [{"k": str(nt.get("k", "")), "a": int(nt.get("a", 0) or 0), "b": int(nt.get("b", 0) or 0)}
            for nt in ((c.get("good") or {}).get("notes") or [])]
    if not spec:
        return {}
    fake = {"no": c.get("no"), "good": {"msgs": c["good"].get("msgs") or [], "tags": spec}}
    return resolve_tags(fake, full)


def apply_order_fix(m, pairs):
    """把 A 那条挪到 B 那条之后。pairs 是 [(A片段, B片段), …]。
    库里同一分钟内的消息顺序不可靠（按入库顺序排，不按真实发送顺序），
    常见「客户已经答了、老师才问」。这里按配置逐条人工校对，不做自动排序：
    自动判断「谁是回答」误判太多，会把正常的追问也打乱。"""
    ids = list(range(len(m)))        # 跟着消息一起挪，用来把 marks 的下标重映射回去
    for a, b in pairs or []:
        ia = next((i for i, x in enumerate(m) if x[0] in ("s", "c") and a in (x[2] or "")), None)
        if ia is None:
            continue
        item, iid = m.pop(ia), ids.pop(ia)
        ib = next((i for i, x in enumerate(m) if x[0] in ("s", "c") and b in (x[2] or "")), None)
        if ib is None:
            m.insert(ia, item)      # 定位不到就放回原位，不要凭空丢一条
            ids.insert(ia, iid)
            continue
        m.insert(ib + 1, item)
        ids.insert(ib + 1, iid)
    return {iid: pos for pos, iid in enumerate(ids)}


def remap_marks(marks, remap):
    """order_fix 挪了消息，marks 里存的旧下标要跟着挪，否则标绿会挂到别人身上。
    bad 的 marks 是 [[i, 1|2], …]；good 的是 {组号: [[i, 1|2], …]}。"""
    if not remap:
        return marks
    def one(seq):
        return [[remap.get(int(i), i), f] for i, f in (seq or [])]
    if isinstance(marks, dict):
        return {k: one(v) for k, v in marks.items()}
    return one(marks)


def build_payload(cfg, data):
    """配置 + 完整记录 → (每组的条数, 完整版要用的数据)。
    主页面注入和独立页生成共用这一份，口径不会分叉。"""
    nmap, payload = {}, {"bad": {}, "good": {}, "groups": {}}
    if not data:
        return nmap, payload
    ofix = cfg.get("order_fix") or {}
    for idx, c in enumerate(cfg["cases"], 1):
        b = (data.get("bad") or {}).get(c.get("id") or "")   # 补进来的正例组没有 id
        g = (data.get("good") or {}).get(c["good"]["case"])
        nmap[c.get("no")] = ((b or {}).get("n", 0), (g or {}).get("n", 0))
        # 键不用线索号：对外分享的页面里不能出现系统线索 ID
        bkey = "b%02d" % idx
        payload["groups"][c.get("no")] = {
            "bad": bkey, "good": c["good"]["case"],
            "type": c.get("type", ""),
        }
        if b:
            mb = [list(x) for x in b["m"]]
            rm = apply_order_fix(mb, (ofix.get("bad") or {}).get(str(c.get("no"))))
            payload["bad"][bkey] = {"n": b["n"], "m": mb,
                                    "marks": remap_marks(b.get("marks", []), rm)}
    # 不能用 set：跨进程 hash 随机化会让 JSON 键序每次都变，破坏幂等
    for lab in dict.fromkeys(c["good"]["case"] for c in cfg["cases"]):
        g = (data.get("good") or {}).get(lab)
        if g:
            mg = [list(x) for x in g["m"]]
            rm = apply_order_fix(mg, (ofix.get("good") or {}).get(lab))
            # marks 按组号索引：同一案例被多组引用，各标各的
            payload["good"][lab] = {"n": g["n"], "m": mg,
                                    "marks": remap_marks(g.get("marks", {}), rm)}
    return nmap, payload


def apply_tags(cfg, payload):
    """把配置里的要点句落到 payload 的完整版下标上。
    必须**在完整版数据定稿之后**调用：接通页的右栏会被 merge_full 换成 242 条全记录，
    拿 20 条的精简版去数下标会整体错位。"""
    for c in cfg.get("cases") or []:
        lab = (c.get("good") or {}).get("case")
        g = payload["good"].get(lab)
        if not g:
            continue
        tg = resolve_tags(c, g.get("m") or [])
        if tg:
            g.setdefault("tags", {})[c.get("no", "")] = tg
        nt = resolve_notes(c, g.get("m") or [])
        if nt:
            g.setdefault("notes", {})[c.get("no", "")] = nt
            # 配置里没写 tags 才由 notes 的区间兜底；写了就按 tags 走（同句可多号）
            if not tg:
                ntg = resolve_note_tags(c, g.get("m") or [])
                if ntg:
                    g.setdefault("tags", {})[c.get("no", "")] = ntg
    return payload


def tail_block(payload):
    """数据 + 脚本，整块挂在 </body> 前。不再有弹层 DOM —— 完整版就在卡片里。"""
    js = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    js_src = XF_JS
    if globals().get("JS_TAGS_OVERRIDE"):
        tg, tn = js_tag_lines()
        js_src = re.sub(r"  var TG = \{.*?\};", tg.replace("\\", "\\\\"), js_src, count=1, flags=re.S)
        js_src = re.sub(r"  var TN = \{.*?\};", tn.replace("\\", "\\\\"), js_src, count=1, flags=re.S)
    body = ('<script type="application/json" id="xfData">' + js + "</script>\n" + js_src)
    # 内容里不许出现 --> ，否则会把外层注释提前闭合（卡片正文本身就在注释里）
    assert "-->" not in js, "数据里出现了 --> ，会把外层注释提前闭合"
    return DATA_B + "\n" + body + "\n" + DATA_E, len(js.encode("utf-8"))


def inside_comment(page, pos):
    """这个位置是不是落在 <!-- --> 里面。
    有卡片把整块 <figure> 注释掉了（定级探需 m1 的「原文 · 整段聊天记录」），
    往里插东西等于白插，所以插之前要先问一句。"""
    for m in re.finditer(r"<!--.*?-->", page, re.S):
        if m.start() < pos < m.end():
            return True
    return False


def commented_nos(page):
    """页面上被 <!-- --> 整块注释掉的对照卡编号。
    用户会手动下线某几组（删掉不行 —— 删了我下次重建就复活了；注释是他实际用的方式）。
    重建时按这个集合把对应组重新注释，保证「他删的不复原」。"""
    off = set()
    for m in re.finditer(r"<!--(.*?)-->", page, re.S):
        off.update(re.findall(r'class="xr-no">(\d+)<', m.group(1)))
    return off


def _cut(page, begin, end):
    """删掉 begin..end 之间的块（含两端标记）。end 若是插入时补的换行，一起收回去。"""
    while True:
        i = page.find(begin)
        if i < 0:
            return page
        j = page.find(end, i)
        if j < 0:
            return page
        k = j + len(end)
        if page[k:k + 1] == "\n":
            k += 1
        page = page[:i] + page[k:]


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
        a, b = i, j + len(CSS_E)
        # 标记有时包着一整个 <style>（接通页就是这么插的），连标签一起去掉，
        # 否则每重跑一次就多一对空 <style>，而且标记文字会漏到页面上。
        # 注意：<style> 与标记之间常隔着换行，按 rstrip 后的真实长度定位，
        # 不能直接减 7 —— 差一个字符就会在页面上留下一个孤零零的「<」。
        head = page[:a].rstrip()
        wrap = head.endswith("<style>")
        if wrap:
            a = len(head) - len("<style>")
        tail = page[b:]
        lead = len(tail) - len(tail.lstrip())
        if tail.lstrip().startswith("</style>"):
            b += lead + len("</style>")
            # 注入时补的是 "\n</style>\n"，这个尾巴上的换行也得一起删，
            # 否则每重跑一次就在 </head> 前多攒一个空行（实测每次 +1 字节）。
            if wrap and page[b:b + 1] == "\n":
                b += 1
        page = page[:a] + page[b:]
    page = _cut(page, DATA_B, DATA_E)
    page = _cut(page, LEGACY_B, LEGACY_E)      # 抽屉版留下的旧块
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
    ap.add_argument("--data", default=os.path.join(HERE, DATA), help="完整聊天记录数据")
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--force", action="store_true", help="页面被手改过也照样覆盖（慎用）")
    a = ap.parse_args()

    if not a.dry and not guard.guard(a.page, force=a.force, note="注入对照块"):
        return 2

    x = json.load(io.open(a.cfg, encoding="utf-8"))
    v = json.load(io.open(a.vcfg, encoding="utf-8"))
    # 标签口径按配置走：接通页是四要件，价值传递是形态/出口/落点三项。
    # 配置没写就用本文件顶上的默认（四要件）——接通页走的是这条。
    if x.get("src_note"):
        globals()["SRC_NOTE"] = x["src_note"]
    if x.get("tags_def"):
        TAG_DEF = {k: tuple(val) for k, val in x["tags_def"].items()}
        globals()["TAG_DEF"] = TAG_DEF
        globals()["JS_TAGS_OVERRIDE"] = True
        if x.get("tags_circ"):
            globals()["CIRC"] = dict(x["tags_circ"])
        # 组卡头的阶段 chip 一起换口径，否则定级探需会顶着「①形态」的标签
        globals()["STAGE"] = stage_from_tags(TAG_DEF, globals().get("CIRC"))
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
    # 用户注释掉的那几组要记下来 —— 重建时照着注释回去，不然等于把他的删除复原了
    off = commented_nos(pages)
    if off:
        print("  页面上 %d 组处于注释状态（%s），重建后保持隐藏"
              % (len(off), "／".join(sorted(off))))
    pages = strip_old(pages)

    # CSS 注入到最后一个 </style> 前；页面上没有内联样式（老页走 assets/*.css）时，
    # 自己在 </head> 前补一块，别整页崩在断言上。
    k = pages.rfind("</style>")
    if k > 0:
        pages = pages[:k] + CSS_B + CSS + XF_CSS + CSS_E + pages[k:]
    else:
        h = pages.rfind("</head>")
        assert h > 0, "页面里既没有 </style> 也没有 </head>"
        pages = (pages[:h] + "<style>\n" + CSS_B + CSS + XF_CSS + CSS_E
                 + "\n</style>\n" + pages[h:])

    by_case = {}
    for c in x["cases"]:
        by_case.setdefault(c["good"]["case"], []).append(c)

    pages, banner_n = sync_banner(pages, by_case)
    if banner_n:
        print("  入口条组数已同步（%d 组）" % sum(len(g) for g in by_case.values()))
    else:
        print("  入口条未找到组数文案，跳过同步")

    # ---------- 完整记录的数据 ----------
    data = None
    if os.path.exists(a.data):
        data = json.load(io.open(a.data, encoding="utf-8"))
    else:
        print("  没有 %s，卡片不带「完整版」（先跑 准备完整记录.py）"
              % os.path.basename(a.data))

    nmap, payload = build_payload(x, data)
    apply_tags(x, payload)

    def _norm(s):
        return re.sub(r"[（）()·\s]", "", s)

    def art_end(page, s):
        """从 <article ...> 起做 depth 配对，返回闭合标签末尾位置。
        卡里嵌着对照区（每组又是 <article class="xr">），取第一个 </article> 会插进卡内部。"""
        depth = 0
        for m in re.finditer(r"<article\b|</article>", page[s:]):
            if m.group(0).startswith("</"):
                depth -= 1
                if depth == 0:
                    return s + m.end()
            else:
                depth += 1
        return -1

    def note_of(groups, x):
        return next((g.get("head_note") for g in groups if g.get("head_note")), x.get("head_note"))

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
    pending = {}
    # 两种挂法：
    #   ① 默认 —— 按 good.case 找到本页那张卡，插在卡里（价值传递/定级探需都是这样）；
    #   ② append —— 正例不在这页的卡上（方案报价：正例来自成交案例库），
    #      就把配置里的 blocks 依次拼起来，追加到指定卡之后，块头文案走 head/head_case。
    if x.get("append_after_article"):
        aid = x["append_after_article"]
        s = pages.find('<article id="%s"' % aid)
        assert s > 0, '追加位置：页面上找不到 <article id="%s">' % aid
        e = art_end(pages, s)
        assert e > 0, '追加位置：%s 没有闭合' % aid
        outs, n = [], 0
        for b in x.get("blocks") or []:
            key = b.get("key") or b.get("label")
            gs = [c for c in x["cases"] if c.get("block") == key]
            if not gs:
                continue
            outs.append(block_html(b.get("label", ""), "", gs, nmap, off,
                                   note=x.get("head_note"),
                                   head=b.get("head"), head_case=b.get("head_case")))
            n += len(gs)
        pages = pages[:e] + "\n" + "\n".join(outs) + pages[e:]
        report.append(("追加对照区", aid, n, "article", False))
        print("  追加 %d 个对照区 / %d 组，挂在 %s 之后" % (len(outs), n, aid))
    else:
        for case, groups in by_case.items():
            # 正例不在本页卡上时（成交案例库里的新面孔），配置用 default_article 指定挂到哪张卡
            # 挂载点优先级：页面上有这张卡就插卡里 → 组里指定的 default_article → 配置全局
            aid = (find_aid(pages, case)
                   or next((g.get("default_article") for g in groups if g.get("default_article")), None)
                   or x.get("default_article"))
            if not aid:
                report.append((case, "未匹配到案例", 0))
                continue
            s = pages.find('<article id="%s"' % aid)
            if s < 0:
                report.append((case, "页面找不到 %s" % aid, 0))
                continue
            if not find_aid(pages, case):
                # 借挂的卡：不在这里插，先攒起来——同插一个位置会让后插的跑到前面（倒序）
                # 只有正例的组（only_good）不能写「本期有 N 条没讲对」，它压根没配反例；
                # 块头右侧也别留「本页案例：XXX（）」那个空括号
                only = all(g.get("only_good") for g in groups)
                # 块头默认文案是按 ① 4 问写的，② 动机与顾虑的组在配置里用 head 覆盖
                only_head = next((g.get("head") for g in groups if g.get("head")), None) \
                    or "这组只放正例，没有配反例：四问问全的一个成交案例"
                pending.setdefault(aid, []).append(
                    (block_html(case, "", groups, nmap, off,
                                note=note_of(groups, x),
                                head=(only_head if only else
                                      next((g.get("head") for g in groups if g.get("head")), None)),
                                tag=("正例" if only else "对照"),
                                # 借挂的卡本来就不在页面上，写「本页案例：XXX（）」只会多个空括号
                                head_case=note_of(groups, x)),
                     case, len(groups), groups[0].get("no")))
                continue
            # 插在卡片 <figure> 内的末尾：卡片被整块注释时，对照块跟着一起藏，
            # 以后取消注释会一起回来；卡片正常时它就长在卡片底部。
            #
            # 但有的卡片把「原文 · 整段聊天记录」那整块 <figure> 注释掉了（定级探需 m1 就是），
            # 直接找第一个 </figure> 会插进注释里 —— 插进去等于没插，页面上一个字都看不到。
            # 所以只认注释之外的那个 </figure>，一个都没有就退回插在 </article> 前。
            a_end = pages.find("</article>", s)
            e, where = a_end, "article"
            for m in re.finditer(r"</figure>", pages[s:a_end]):
                p0 = s + m.start()
                if not inside_comment(pages, p0):
                    e, where = p0, "figure"
            note = note_of(groups, x)
            blk = block_html(case, sales.get(case, "") or sales.get(case.replace("·", "（") + "）", ""),
                             groups, nmap, off, note=note)
            hidden = inside_comment(pages, e)
            pages = pages[:e] + blk + pages[e:]
            report.append((case, aid, len(groups), where, hidden))

        # 借挂的组：按配置顺序一次拼好，插到那张卡真正的末尾
        # 借挂的组：按配置顺序一次拼好，插到那张卡真正的末尾。
        # sep_html：专题分隔块，插在 sep_before 那组之前（配置里的组号）。
        # 它也用 class="xref xref-auto"，所以重跑时会被 strip_old 一起清掉重建。
        sep = x.get("sep_html") or ""
        sep_before = str(x.get("sep_before") or "")
        for aid, items in pending.items():
            s0 = pages.find('<article id="%s"' % aid)
            e = art_end(pages, s0)
            buf, done = [], False
            for b, c, n, no in items:
                if sep and not done and str(no) == sep_before:
                    buf.append(sep)
                    done = True
                buf.append(b)
            if sep and not done and not any(str(x[3]) == sep_before
                                            for y in pending.values() for x in y):
                print("  ! 专题分隔：配置里的组号 %s 不在任何借挂组里，未插入" % sep_before)
            pages = pages[:e] + "".join(buf) + pages[e:]
            for b, c, n, no in items:
                report.append((c, aid + "(借挂)", n, "article-end", False))

    # ---------- 数据与脚本：一份，挂在 </body> 前 ----------
    if data:
        tail, kb = tail_block(payload)
        t = pages.rfind("</body>")
        assert t > 0, "页面里找不到 </body>"
        pages = pages[:t] + tail + "\n" + pages[t:]
        print("  完整记录：%d 段会话 %.0f KB 已内联（切到完整版才渲染）"
              % (len(payload["bad"]), kb / 1024.0))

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
