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

XF_CSS = """
/* ---------- 完整聊天记录：卡底按钮 ---------- */
.xr-more{margin:14px 0 0;display:flex;justify-content:flex-end}
.xr-mb{appearance:none;border:1px solid var(--line);background:#fff;border-radius:10px;
  padding:8px 13px 9px;font:inherit;font-size:13px;color:var(--ink2);cursor:pointer;
  display:inline-flex;align-items:center;gap:9px;line-height:1.2;
  transition:background .15s,border-color .15s,box-shadow .15s}
.xr-mb:hover{background:#FBF9F3;border-color:#D9D2C2;box-shadow:0 1px 3px rgba(22,32,44,.07)}
.xr-mb:focus-visible{outline:2px solid #2563EB;outline-offset:2px}
.xr-mb em{font-style:normal;font-size:11.5px;color:var(--ink3);letter-spacing:.02em}
.xr-mb s{text-decoration:none;font-size:12px;color:#A33F31}

/* ---------- 完整聊天记录：抽屉 ---------- */
.xr-col.good h3,.col.good h3{cursor:pointer}
.xr-col.good h3:hover span,.col.good h3:hover span{color:#0B7A55}
.xr-col.good h3::after,.col.good h3::after{content:"› 看全文";margin-left:auto;
  font-size:11.5px;font-weight:400;letter-spacing:0;color:var(--ink3);opacity:.7}
.xr-col.good h3:hover::after,.col.good h3:hover::after{opacity:1;color:#0B7A55}

.xf[hidden]{display:none !important}
.xf{position:fixed;inset:0;z-index:9000;display:flex;justify-content:flex-end}
.xf-mask{position:absolute;inset:0;background:rgba(18,24,33,.44)}
.xf-panel{position:relative;width:min(1000px,100%);height:100%;background:#F4F2EC;
  display:flex;flex-direction:column;box-shadow:-10px 0 44px rgba(0,0,0,.2);
  animation:xf-in .22s ease-out}
@keyframes xf-in{from{transform:translateX(26px);opacity:.55}to{transform:none;opacity:1}}
.xf-hd{display:flex;align-items:center;gap:10px;flex-wrap:wrap;
  padding:12px 16px 13px;background:#fff;border-bottom:1px solid var(--line)}
.xf-tt{display:flex;align-items:center;gap:8px;flex-wrap:wrap;min-width:0}
.xf-tt .n{font:700 13px/1 var(--mono);color:var(--ink3);letter-spacing:.08em}
.xf-tt .ty{background:#FAF0ED;color:#A33F31;border:1px solid #F0DAD3;border-radius:999px;
  padding:2px 9px 3px;font-size:12.5px;font-weight:700}
.xf-tt .wh{font-size:13.5px;color:var(--ink2)}
.xf-tabs{display:flex;gap:6px;margin-left:auto}
.xf-tab{appearance:none;border:1px solid var(--line);background:#fff;border-radius:999px;
  padding:7px 13px 8px;font:inherit;font-size:13px;color:var(--ink2);cursor:pointer;
  display:inline-flex;align-items:center;gap:6px;line-height:1.15;transition:all .15s}
.xf-tab b{font-weight:700;color:var(--ink3);font-variant-numeric:tabular-nums}
.xf-tab:hover{background:#FBF9F3}
.xf-tab.on{background:#1F3A5F;border-color:#1F3A5F;color:#fff}
.xf-tab.on b{color:rgba(255,255,255,.75)}
.xf-jump,.xf-x{appearance:none;border:1px solid var(--line);background:#fff;border-radius:9px;
  padding:7px 11px 8px;font:inherit;font-size:12.5px;color:var(--ink2);cursor:pointer;line-height:1.2}
.xf-jump:hover,.xf-x:hover{background:#FBF9F3}
.xf-x{font-size:17px;line-height:1;padding:6px 11px 8px;color:var(--ink3)}
.xf-body{flex:1;overflow:auto;-webkit-overflow-scrolling:touch;padding:18px 16px 40px}
.xf-pane[hidden]{display:none !important}
.xf-chat{max-width:820px;margin:0 auto;background:#EDEDED;border-radius:10px;
  padding:16px 14px 22px;color:#111}
.xf-day{text-align:center;margin:14px 0 12px}
.xf-day span{font-size:11.5px;color:#8A8A8A;background:rgba(0,0,0,.06);
  border-radius:4px;padding:2px 8px 3px;letter-spacing:.02em}
.xf-r{display:flex;flex-direction:column;margin:0 0 10px}
.xf-r.m{margin-bottom:4px}
.xf-r.m .xf-nm{display:none}
.xf-r.c{align-items:flex-start}
.xf-r.s{align-items:flex-end}
.xf-nm{font-size:11.5px;color:#8A8A8A;margin:0 5px 3px;letter-spacing:.02em}
.xf-bub{position:relative;max-width:88%;padding:8px 12px 9px;border-radius:8px;
  font-size:15px;line-height:1.66;color:#111;white-space:pre-wrap;
  word-break:break-word;overflow-wrap:anywhere;user-select:text}
.xf-r.c .xf-bub{background:#fff;border:1px solid #DCDCDC}
.xf-r.s .xf-bub{background:#95EC69;border:1px solid #7FD254}
.xf-bub.media{background:#EAF2FB !important;border-color:#CFE0F5 !important;
  color:#4A6B8F;font-size:13.5px}
.xf-bub.quote{color:#57606B}
/* 对照卡里用到的那几句：淡黄底；关键句：红/绿光晕 */
.xf-r.hit1 .xf-bub{box-shadow:0 0 0 2px rgba(206,158,44,.62)}
.xf-r.hit1 .xf-nm{color:#9A6B14}
.xf-pane[data-side="bad"] .xf-r.hit2 .xf-bub{box-shadow:0 0 0 3px #D9534F}
.xf-pane[data-side="good"] .xf-r.hit2 .xf-bub{box-shadow:0 0 0 3px #17916A}
.xf-r.hit2 .xf-nm{font-weight:700}
.xf-pane[data-side="bad"] .xf-r.hit2 .xf-nm{color:#A33F31}
.xf-pane[data-side="good"] .xf-r.hit2 .xf-nm{color:#0B7A55}
.xf-r.hit2 .xf-bub{margin-top:11px}
.xf-r.hit2 .xf-bub::after{content:"对照句";position:absolute;top:-11px;
  font-size:10.5px;line-height:1;padding:2px 5px 3px;border-radius:4px;color:#fff;
  letter-spacing:.04em;font-weight:700}
.xf-r.c.hit2 .xf-bub::after{right:-2px;background:#D9534F}
.xf-r.s.hit2 .xf-bub::after{left:-2px;background:#17916A}
.xf-band{border-left:4px solid #9AA6B2;background:rgba(255,255,255,.72);color:#3F5675;
  border-radius:2px;padding:4px 10px 6px;margin:14px 0 10px;font-size:13.5px;
  font-weight:600;line-height:1.55}
.xf-empty{padding:40px 10px;text-align:center;color:#8A8A8A;font-size:13.5px}
.xf-ft{display:flex;align-items:center;gap:10px;flex-wrap:wrap;justify-content:center;
  padding:0 4px;margin-top:16px;font-size:12px;color:var(--ink3)}
.xf-ft i{font-style:normal;display:inline-flex;align-items:center;gap:5px}
.xf-ft s{text-decoration:none;width:12px;height:12px;border-radius:3px;display:inline-block}
@media (max-width:880px){
  .xf-panel{width:100%}
  .xf-hd{padding:10px 12px 11px;gap:8px}
  .xf-tabs{margin-left:0;width:100%;order:3}
  .xf-body{padding:12px 8px 30px}
  .xf-chat{padding:12px 9px 18px;border-radius:8px}
  .xf-bub{font-size:14.5px;max-width:92%}
  .xr-more{justify-content:stretch}
  .xr-mb{flex:1;justify-content:center}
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

HERE = os.path.dirname(os.path.abspath(__file__))
PAGE = "价值传递(可用于案例分享).html"
XCFG = "配置_正反对照.json"
VCFG = "配置_价值传递.json"
DATA = "数据_完整记录.json"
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


def item_html(c, nmap=None):
    no, color = STAGE.get(c.get("stage", 1), ("", "#8C949F"))
    g = c["good"]
    lv = c.get("level") or ""
    lv_html = ('<span class="xr-lv"><i>意向</i>%s</span>' % esc(lv)) if lv else ""
    nb, ng = (nmap or {}).get(c.get("no", ""), (0, 0))
    if nb and ng:
        more = ('<div class="xr-more"><button type="button" class="xr-mb" data-xf="%s">'
                '查看完整聊天记录<em>当时 %d 条 ／ 案例 %d 条</em></button></div>'
                % (esc(c.get("no", "")), nb, ng))
    elif nb:
        more = ('<div class="xr-more"><button type="button" class="xr-mb" data-xf="%s">'
                '查看完整聊天记录<em>当时 %d 条</em></button></div>'
                % (esc(c.get("no", "")), nb))
    else:
        more = ""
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
%s
</article>""" % (esc(c.get("no", "")), esc(c.get("type", "")),
                esc(c.get("teacher", "")), esc(c.get("customer", "")),
                color, esc(no), lv_html, esc(c.get("id", "")),
                esc(scene_txt(c.get("scene", ""))), msgs_html(c["bad"]["msgs"], "bad"), esc(c["bad"].get("point", "")), verdict_html(c["bad"].get("verdict", "")),
                esc(g.get("case", "")), esc(g.get("by", "")),
                msgs_html(g["msgs"], "good"), esc(g.get("point", "")),
                esc(c.get("judge", "")), more)


def block_html(label, sales, groups, nmap=None, off=None):
    head = ('本期有 <em>%d</em> 条没讲对，正好是这个案例讲对的地方' % len(groups))
    items = "\n".join(
        ("<!--\n%s\n-->" % item_html(c, nmap)) if (off and c.get("no") in off) else item_html(c, nmap)
        for c in groups)
    return """<section class="xref %s" data-for="%s">
<div class="xref-hd"><span class="xt">对照</span><span class="xtt">%s</span><span class="xn">本页案例：%s（%s）<br>编号沿用《正反对照》页 · 每组底部可展开完整聊天记录 · 线索 ID 可回系统核对</span></div>
<div class="xref-body">
%s
</div>
</section>""" % (MARK, esc(label), head, esc(label), esc(sales or ""), items)


DRAWER = """
<div class="xf" id="xrefDrawer" hidden>
<div class="xf-mask" data-xfc="1"></div>
<div class="xf-panel" role="dialog" aria-modal="true" aria-label="完整聊天记录">
<div class="xf-hd">
<div class="xf-tt"><span class="n" id="xfNo"></span><span class="ty" id="xfTy"></span><span class="wh" id="xfWh"></span></div>
<div class="xf-tabs"><button type="button" class="xf-tab on" data-xfp="bad">当时这么说 <b id="xfNb">0</b></button><button type="button" class="xf-tab" data-xfp="good">做对的样子 <b id="xfNg">0</b></button></div>
<button type="button" class="xf-jump" id="xfJump">跳到对照处</button>
<button type="button" class="xf-x" data-xfc="1" aria-label="关闭">×</button>
</div>
<div class="xf-body">
<div class="xf-pane" data-side="bad"><div class="xf-chat" id="xfBad"></div><div class="xf-ft"><i><s style="background:#F3E2BD;box-shadow:0 0 0 1px #D8B267 inset"></s>对照卡用到的原话</i><i><s style="background:#fff;box-shadow:0 0 0 2px #E8A79B inset"></s>卡里标红的那句</i><span>时间按库里记录，UTC</span></div></div>
<div class="xf-pane" data-side="good" hidden><div class="xf-chat" id="xfGood"></div><div class="xf-ft"><i><s style="background:#F3E2BD;box-shadow:0 0 0 1px #D8B267 inset"></s>对照卡用到的原话</i><i><s style="background:#fff;box-shadow:0 0 0 2px #7FC4AE inset"></s>卡里标绿的那句</i><span>与本页上方案例卡同源</span></div></div>
</div>
</div>
</div>"""

XF_JS = r"""
<script>
/* 完整聊天记录抽屉：数据内联在 #xfData，点开才渲染（整页两千多条，不能进首屏 DOM）。
   由 注入对照块.py 生成，改配置重跑即可，别手改这一段。 */
(function () {
  var el = document.getElementById('xfData');
  var box = document.getElementById('xrefDrawer');
  if (!el || !box) return;
  var D;
  try { D = JSON.parse(el.textContent); } catch (e) { return; }
  var MEDIA = { '图片': 1, '表情': 1, '文件': 1, '链接': 1, '语音': 1, '视频': 1, '聊天记录': 1, '14': 1, '28': 1 };
  var cur = null, side = 'bad', lastFocus = null, cache = {};
  var q = function (s) { return box.querySelector(s); };
  var panes = { bad: q('#xfBad'), good: q('#xfGood') };

  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c];
    });
  }

  /* marks: [[句子下标, 1=卡里用到 / 2=卡里标红绿的那句], ...]
     同一段会话会被多组引用，所以标记按组传进来，点开 01 只标 01 用到的句子。 */
  function render(t, marks) {
    if (!t || !t.m || !t.m.length) return '<div class="xf-empty">这段记录没有取到原文</div>';
    var M = {}, k;
    for (k = 0; k < (marks || []).length; k++) M[marks[k][0]] = marks[k][1];
    var out = [], lastDay = '';
    for (var i = 0; i < t.m.length; i++) {
      var m = t.m[i];
      if (m[0] === 'band') { out.push('<div class="xf-band">' + esc(m[2]) + '</div>'); continue; }
      var day = String(m[1] || '').slice(0, 5);
      if (day && day !== lastDay) {
        out.push('<div class="xf-day"><span>' + esc(day) + '</span></div>');
        lastDay = day;
      }
      var who = m[0] === 'c' ? 'c' : 's';
      var f = M[i] || 0;
      var media = !!MEDIA[m[3]];
      var cls = 'xf-r ' + who + (media ? ' m' : '') + (f === 2 ? ' hit2' : (f === 1 ? ' hit1' : ''));
      var bcls = 'xf-bub' + (media ? ' media' : '');
      var tm = m[1] ? ' title="' + esc(m[1]) + '"' : '';
      out.push('<div class="' + cls + '"><div class="xf-nm">' + (who === 'c' ? '客户' : '老师') + '</div>'
        + '<div class="' + bcls + '"' + tm + '>' + esc(m[2]) + '</div></div>');
    }
    return out.join('');
  }

  function paint() {
    var no = cur, g = D.groups[no];
    if (!g) return;
    var kb = no + '|b', kg = no + '|g';
    if (!cache[kb]) cache[kb] = render(D.bad[g.bad], (D.bad[g.bad] || {}).marks);
    if (!cache[kg]) cache[kg] = render(D.good[g.good], ((D.good[g.good] || {}).marks || {})[no]);
    panes.bad.innerHTML = cache[kb];
    panes.good.innerHTML = cache[kg];
    q('#xfNo').textContent = no;
    q('#xfTy').textContent = g.type || '';
    q('#xfWh').textContent = (g.teacher || '') + ' × ' + (g.customer || '');
    q('#xfNb').textContent = (D.bad[g.bad] || {}).n || 0;
    q('#xfNg').textContent = (D.good[g.good] || {}).n || 0;
  }

  function setSide(s) {
    side = s;
    var tabs = box.querySelectorAll('.xf-tab');
    for (var i = 0; i < tabs.length; i++) tabs[i].classList.toggle('on', tabs[i].getAttribute('data-xfp') === s);
    box.querySelector('.xf-pane[data-side="bad"]').hidden = (s !== 'bad');
    box.querySelector('.xf-pane[data-side="good"]').hidden = (s !== 'good');
    // 切过去直接停在那一侧的对照处，省得在几百条里找
    var pane = box.querySelector('.xf-pane[data-side="' + s + '"]');
    if (!scrollToHit(pane.querySelector('.hit2') || pane.querySelector('.hit1'), false)) {
      q('.xf-body').scrollTop = 0;
    }
  }

  /* 滚到对照处：自己算位移，比 scrollIntoView 稳（嵌套滚动容器里 smooth 经常不动） */
  function scrollToHit(hit, smooth) {
    if (!hit) return false;
    var body = q('.xf-body');
    var r = hit.getBoundingClientRect(), br = body.getBoundingClientRect();
    var delta = (r.top - br.top) - (body.clientHeight / 2) + (r.height / 2);
    var top = Math.max(0, body.scrollTop + delta);
    if (smooth && body.scrollTo) body.scrollTo({ top: top, behavior: 'smooth' });
    else body.scrollTop = top;
    return true;
  }

  function jump() {
    var pane = box.querySelector('.xf-pane[data-side="' + side + '"]');
    var hit = pane.querySelector('.hit2') || pane.querySelector('.hit1');
    if (!scrollToHit(hit, true)) {
      var btn = q('#xfJump'), old = btn.textContent;
      btn.textContent = '这一组没有标出的句子';
      setTimeout(function () { btn.textContent = old; }, 1400);
    }
  }

  function open(no, w) {
    cur = no;
    box.hidden = false;
    document.documentElement.style.overflow = 'hidden';
    lastFocus = document.activeElement;
    paint();
    setSide(w || 'bad');
    q('.xf-x').focus();
  }

  function close() {
    box.hidden = true;
    document.documentElement.style.overflow = '';
    if (lastFocus && lastFocus.focus) lastFocus.focus();
  }

  document.addEventListener('click', function (e) {
    var b = e.target.closest ? e.target.closest('[data-xf]') : null;
    if (b) { open(b.getAttribute('data-xf'), 'bad'); return; }
    if (!box.hidden) {
      if (e.target.closest('[data-xfc]')) { close(); return; }
      var t = e.target.closest('[data-xfp]');
      if (t) { setSide(t.getAttribute('data-xfp')); return; }
      if (e.target.closest('#xfJump')) { jump(); return; }
    }
    // 对照卡右栏点「做对的样子」标题 → 打开抽屉直接看案例全文
    var h = e.target.closest ? e.target.closest('.xr-col.good h3, .col.good h3') : null;
    if (h) {
      var art = h.closest('article.xr, article.card');   // 主页面用 .xr，独立页用 .card
      var mb = art && art.querySelector('[data-xf]');
      if (mb) { open(mb.getAttribute('data-xf'), 'good'); }
    }
  });

  document.addEventListener('keydown', function (e) {
    if (box.hidden) return;
    if (e.key === 'Escape') close();
    if (e.key === 'ArrowLeft') setSide('bad');
    if (e.key === 'ArrowRight') setSide('good');
  });
})();
</script>"""

DRW_B = "<!--XR-DRAWER-S-->"
DRW_E = "<!--XR-DRAWER-E-->"


def build_payload(cfg, data):
    """配置 + 完整记录 → (每组的条数, 抽屉要用的数据)。
    主页面注入和独立页生成共用这一份，口径不会分叉。"""
    nmap, payload = {}, {"bad": {}, "good": {}, "groups": {}}
    if not data:
        return nmap, payload
    for c in cfg["cases"]:
        b = (data.get("bad") or {}).get(c["id"])
        g = (data.get("good") or {}).get(c["good"]["case"])
        nmap[c.get("no")] = ((b or {}).get("n", 0), (g or {}).get("n", 0))
        payload["groups"][c.get("no")] = {
            "bad": c["id"], "good": c["good"]["case"],
            "type": c.get("type", ""), "teacher": c.get("teacher", ""),
            "customer": c.get("customer", ""),
        }
        if b:
            payload["bad"][c["id"]] = {"n": b["n"], "m": b["m"], "marks": b.get("marks", [])}
    # 不能用 set：跨进程 hash 随机化会让 JSON 键序每次都变，破坏幂等
    for lab in dict.fromkeys(c["good"]["case"] for c in cfg["cases"]):
        g = (data.get("good") or {}).get(lab)
        if g:
            # marks 按组号索引：同一案例被多组引用，各标各的
            payload["good"][lab] = {"n": g["n"], "m": g["m"], "marks": g.get("marks", {})}
    return nmap, payload


def drawer_block(payload):
    """抽屉 + 数据 + 脚本，一整块。"""
    js = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    body = (DRAWER + "\n"
            + '<script type="application/json" id="xfData">' + js + "</script>\n"
            + XF_JS)
    # 内容里不许出现 --> ，否则会把外层注释提前闭合（卡片正文本身就在注释里）
    assert "-->" not in body, "抽屉内容里出现了 --> ，会把外层注释提前闭合"
    return DRW_B + "\n" + body + "\n" + DRW_E, len(js.encode("utf-8"))


def commented_nos(page):
    """页面上被 <!-- --> 整块注释掉的对照卡编号。
    用户会手动下线某几组（删掉不行 —— 删了我下次重建就复活了；注释是他实际用的方式）。
    重建时按这个集合把对应组重新注释，保证「他删的不复原」。"""
    off = set()
    for m in re.finditer(r"<!--(.*?)-->", page, re.S):
        off.update(re.findall(r'class="xr-no">(\d+)<', m.group(1)))
    return off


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
    while True:
        i = page.find(DRW_B)
        if i < 0:
            break
        j = page.find(DRW_E, i)
        if j < 0:
            break
        k = j + len(DRW_E)
        if page[k:k + 1] == "\n":      # 插入时补的换行，一起收回去，保证字节级可逆
            k += 1
        page = page[:i] + page[k:]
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

    # CSS 注入到最后一个 </style> 前
    k = pages.rfind("</style>")
    assert k > 0
    pages = pages[:k] + CSS_B + CSS + XF_CSS + CSS_E + pages[k:]

    by_case = {}
    for c in x["cases"]:
        by_case.setdefault(c["good"]["case"], []).append(c)

    pages, banner_n = sync_banner(pages, by_case)
    if banner_n:
        print("  入口条组数已同步（%d 组）" % sum(len(g) for g in by_case.values()))
    else:
        print("  入口条未找到组数文案，跳过同步")

    # ---------- 完整聊天记录的数据 ----------
    data = None
    if os.path.exists(a.data):
        data = json.load(io.open(a.data, encoding="utf-8"))
    else:
        print("  没有 %s，卡片不带「查看完整聊天记录」（先跑 准备完整记录.py）"
              % os.path.basename(a.data))

    nmap, payload = build_payload(x, data)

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
        blk = block_html(case, sales.get(case, "") or sales.get(case.replace("·", "（") + "）", ""),
                         groups, nmap, off)
        pages = pages[:e] + blk + pages[e:]
        hidden = pages.rfind("<!--", 0, e) > pages.rfind("-->", 0, e)
        report.append((case, aid, len(groups), where, hidden))

    # ---------- 抽屉：一份，挂在 </body> 前 ----------
    if data:
        drawer, kb = drawer_block(payload)
        b = pages.rfind("</body>")
        assert b > 0, "页面里找不到 </body>"
        pages = pages[:b] + drawer + "\n" + pages[b:]
        print("  完整聊天记录：%d 组会话 %.0f KB 已内联（点击才渲染）"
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
