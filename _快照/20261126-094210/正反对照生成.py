#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
价值传递 · 正反对照页生成器
--------------------------------------------------------------------------
读  配置_正反对照.json
出  价值传递-正反对照(可用于案例分享).html

一页说清一件事：同一个客户问题，未达标的那次怎么答的、做对的那次怎么答的。
左边「当时这么说」来自质检系统（线索 ID 可核对），右边「做对的样子」来自
《价值传递》页的成交／在读案例，两边原话都逐字，不改。

用法：
    python 正反对照生成.py                  # 用同目录的配置生成
    python 正反对照生成.py 配置.json --out x.html
    python 正反对照生成.py --force          # 页面被手改过也照样覆盖（慎用）
"""
import io
import json
import os
import sys

import 写入守护 as guard
from 注入对照块 import (DRAWER, DRW_B, DRW_E, XF_CSS, XF_JS,
                        build_payload, drawer_block)

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_CFG = "配置_正反对照.json"
DATA = "数据_完整记录.json"


def esc(s):
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            .replace('"', "&quot;"))


CSS = r"""
:root{
  --bg:#F5F2EC; --paper:#FFFFFF; --ink:#16202C; --ink2:#5A6472; --ink3:#8C949F;
  --line:#E6E1D6; --line2:#EFEBE2; --navy:#1F3A5F; --navy2:#2C527F;
  --red:#A33F31; --redbg:#FDF8F6; --redline:#F0DAD3; --redmark:#E8A79B;
  --green:#0E9F6E; --greenbg:#F7FBFA; --greenline:#D6E8E2; --greenmark:#7FC4AE;
  --blue:#2563EB; --orange:#D97706;
  --mono:"SFMono-Regular",Consolas,"Liberation Mono",Menlo,monospace;
}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{
  margin:0; background:var(--bg); color:var(--ink);
  font:16px/1.72 "PingFang SC","Hiragino Sans GB","Microsoft YaHei","Source Han Sans SC",sans-serif;
  -webkit-font-smoothing:antialiased;
}
a{color:var(--navy2);text-decoration:none}
a:hover{text-decoration:underline}

/* ---------- 导航 ---------- */
.nav{position:sticky;top:0;z-index:20;background:rgba(245,242,236,.94);
  backdrop-filter:saturate(1.2) blur(8px);border-bottom:1px solid var(--line)}
.nav-in{max-width:1180px;margin:0 auto;padding:0 28px;height:60px;display:flex;align-items:center;gap:22px}
.nav-brand{display:flex;align-items:center;gap:9px;font-weight:700;font-size:15px;letter-spacing:.02em}
.nav-brand i{width:9px;height:9px;border-radius:2px;background:var(--red);display:block}
.nav-links{margin-left:auto;display:flex;gap:18px;font-size:14px;color:var(--ink2)}
.nav-links a.on{color:var(--navy);font-weight:700}
.nav-here{color:var(--ink3);font-size:13px}

/* ---------- 布局 ---------- */
.wrap{max-width:1180px;margin:0 auto;padding:0 28px}
.hero{padding:60px 0 10px}
.eyebrow{font:700 11.5px/1 var(--mono);letter-spacing:.18em;color:var(--red);text-transform:uppercase}
.hero h1{font-size:44px;line-height:1.22;margin:16px 0 0;letter-spacing:-.01em}
.hero h1 em{font-style:normal;color:var(--red);border-bottom:3px solid var(--redline)}
.lead{margin:20px 0 0;max-width:840px;font-size:17px;line-height:1.85;color:#3C4553}
.stats{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin:32px 0 0}
.stat{background:var(--paper);border:1px solid var(--line);border-radius:14px;padding:16px 18px 18px}
.stat b{display:block;font-size:32px;line-height:1.1;letter-spacing:-.02em}
.stat span{display:block;margin-top:6px;font-size:13.5px;color:var(--ink2);font-weight:600}
.stat em{display:block;margin-top:2px;font-style:normal;font-size:12.5px;color:var(--ink3)}

.how{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin:26px 0 0}
.how .chip{background:var(--paper);border:1px solid var(--line);border-radius:10px;
  padding:10px 12px;font-size:13px;color:var(--ink2);line-height:1.6}
.how .chip b{display:inline-block;color:#fff;font-size:12px;padding:1px 8px;border-radius:999px;
  font-weight:700;margin-right:6px;vertical-align:1px}
.how .chip i{font-style:normal;color:var(--ink);font-weight:700;margin-right:6px}

.readme{margin:24px 0 0;padding:14px 18px;background:#FBF9F3;border:1px solid var(--line);
  border-left:3px solid var(--navy);border-radius:8px;font-size:14px;color:#4A5462;line-height:1.75}

/* ---------- 对照卡 ---------- */
.card{background:var(--paper);border:1px solid var(--line);border-radius:16px;
  padding:24px 26px 26px;margin:26px 0;box-shadow:0 1px 2px rgba(22,32,44,.04)}
.card-h{display:flex;align-items:center;gap:10px;flex-wrap:wrap}
.card-no{font:700 13px/1 var(--mono);color:var(--ink3);letter-spacing:.08em}
.tag{background:var(--redbg);color:var(--red);border:1px solid var(--redline);
  border-radius:999px;padding:2px 10px 3px;font-size:12.5px;font-weight:700}
.card-who{color:var(--ink2);font-size:13.5px}
.card-meta{margin-left:auto;display:flex;align-items:center;gap:8px}
.card-id{font:600 12.5px/1 var(--mono);color:var(--ink3);
  border:1px dashed var(--line);border-radius:6px;padding:4px 8px;background:#FCFBF7}
.lv{font:700 12px/1 var(--mono);color:var(--ink2);background:#EFF4F3;
  border:1px solid var(--line);border-radius:999px;padding:3px 9px 4px;letter-spacing:.04em}
.lv i{font-style:normal;color:var(--ink3);font-weight:600;margin-right:3px}
.card-scene{margin:14px 0 16px;font-size:15.5px;color:#3C4553}
.card-scene b{color:var(--ink)}

.cols{display:grid;grid-template-columns:1fr 1fr;gap:18px}
.col{border:1px solid var(--line);border-radius:12px;padding:16px 18px 18px;background:#FCFBF8;
  display:flex;flex-direction:column}
.col.bad{background:var(--redbg);border-color:var(--redline)}
.col.good{background:var(--greenbg);border-color:var(--greenline)}
.col h3{margin:0 0 4px;font-size:13px;letter-spacing:.08em;display:flex;align-items:center;gap:8px}
.col.bad h3{color:var(--red)}
.col.good h3{color:var(--green)}
.col h3 span{font-weight:400;letter-spacing:0;color:var(--ink3);font-size:12.5px}
.msgs{margin-top:12px;display:flex;flex-direction:column;gap:9px}
.row{display:flex;flex-direction:column;max-width:100%}
.row.c{align-items:flex-start}
.row.s{align-items:flex-end}
.who{font-size:11.5px;color:var(--ink3);margin:0 4px 3px}
.bub{max-width:94%;padding:8px 12px 9px;border-radius:10px;font-size:15px;line-height:1.65;
  word-break:break-word;overflow-wrap:anywhere}
.row.c .bub{background:#fff;border:1px solid #DCDCDC}
.row.s .bub{background:#95EC69;border:1px solid #7FD254}
.row.s .bub.img{background:#EAF2FB;border:1px solid #CFE0F5;color:#4A6B8F;font-size:13.5px}
.bub.bad{box-shadow:0 0 0 2px var(--redmark)}
.bub.good{box-shadow:0 0 0 2px var(--greenmark)}
.note{margin:14px 0 0;padding:10px 0 0 12px;margin-top:auto;border-left:3px solid var(--line);font-size:14.5px;color:#3C4553;line-height:1.8}
.col.bad .note{border-left-color:var(--redmark)}
.col.good .note{border-left-color:var(--greenmark)}
.col.bad .note b{color:var(--red)}
.col.good .note b{color:var(--green)}
.verdict{margin:12px 0 0;font:12.5px/1.6 var(--mono);color:var(--ink3)}

.judge{margin:20px 0 0;padding-top:16px;border-top:1px dashed var(--line);display:flex;gap:12px;align-items:flex-start}
.card-h .st{font-size:12px;font-weight:700;color:#fff;padding:2px 9px 3px;border-radius:999px;letter-spacing:.02em}
.judge p{margin:0;font-size:15.5px;line-height:1.75;color:#26303C}
.judge p b{color:var(--red)}

/* ---------- 页脚 ---------- */
footer{margin-top:44px;padding:28px 0 60px;border-top:1px solid var(--line);
  color:var(--ink2);font-size:13.5px;line-height:1.85}
footer .eyebrow{margin-bottom:10px}
footer p{margin:0;max-width:900px}

@media (max-width:900px){
  .wrap{padding:0 18px}
  .hero{padding:36px 0 6px}
  .hero h1{font-size:29px}
  .lead{font-size:15.5px}
  .stats{grid-template-columns:1fr 1fr}
  .how{grid-template-columns:1fr}
  .stat b{font-size:26px}
  .cols{grid-template-columns:1fr}
  .card{padding:18px 16px 20px;border-radius:14px}
  .card-meta{margin-left:0;flex-wrap:wrap}
  .nav-in{padding:0 16px;gap:12px}
  .nav-links{display:none}
  .bub{font-size:14.5px}
  .judge p{font-size:15px}
}
@media print{
  body{background:#fff}
  .nav{display:none}
  .card{break-inside:avoid;box-shadow:none}
}
"""


def nav_html(cfg):
    items = cfg.get("nav") or [
        {"label": "接通建联", "href": "接通建联(可用于案例分享).html"},
        {"label": "定级探需", "href": "定级探需(可用于案例分享).html"},
        {"label": "价值传递", "href": "价值传递(可用于案例分享).html"},
        {"label": "方案报价", "href": "方案报价(可用于案例分享).html"},
    ]
    links = "".join('<a href="%s">%s</a>' % (esc(i["href"]), esc(i["label"])) for i in items)
    return ('<nav class="nav"><div class="nav-in">'
            '<div class="nav-brand"><i></i><span>%s</span></div>'
            '<div class="nav-links">%s<span class="nav-here">· 正反对照</span></div>'
            '</div></nav>' % (esc(cfg.get("brand", "体德智训")), links))


def msgs_html(msgs, side):
    out = []
    for m in msgs:
        who = "c" if m["who"] == "c" else "s"
        name = "客户" if who == "c" else "老师"
        t = m.get("t") or ""
        head = ('<div class="who">%s%s</div>' % (esc(name), ("　" + esc(t)) if t else ""))
        cls = "bub"
        if m.get("bad"):
            cls += " bad"
        if m.get("good"):
            cls += " good"
        if str(m["x"]).startswith("[图片]") or str(m["x"]).startswith("[视频号]"):
            cls += " img"
        out.append('<div class="row %s">%s<div class="%s">%s</div></div>'
                   % (who, head, cls, esc(m["x"]).replace("\n", "<br>")))
    return '<div class="msgs">%s</div>' % "".join(out)


def verdict_html(v):
    out = esc(v).replace("未达到", '<b style="color:#A33F31">未达到</b>')
    return out


def stage_chip(stages, no):
    for i, s in enumerate(stages, 1):
        if str(s["no"]) == str(no) or str(i) == str(no):
            return ('<span class="st" style="background:%s">%s%s</span>'
                    % (s["color"], esc(s["no"]), esc(s["name"])))
    return ""


def level_chip(lv):
    if not lv:
        return ""
    return '<span class="lv"><i>意向</i>%s</span>' % esc(str(lv))


def more_html(c, nmap):
    nb, ng = (nmap or {}).get(c.get("no", ""), (0, 0))
    if not nb and not ng:
        return ""
    if nb and ng:
        tip = "当时 %d 条 ／ 案例 %d 条" % (nb, ng)
    else:
        tip = "当时 %d 条" % nb
    return ('<div class="xr-more"><button type="button" class="xr-mb" data-xf="%s">'
            '查看完整聊天记录<em>%s</em></button></div>'
            % (esc(c.get("no", "")), esc(tip)))


def case_html(c, cfg, nmap=None):
    stages = cfg["stages"]
    bad, good = c["bad"], c["good"]
    good_title = "做对的样子 · %s（%s）" % (good["case"], good["by"])
    return f"""<article class="card">
  <div class="card-h">
    <span class="card-no">{esc(c['no'])}</span>
    <span class="tag">{esc(c['type'])}</span>
    <span class="card-who">{esc(c['teacher'])} × {esc(c['customer'])}</span>
    {stage_chip(stages, c['stage'])}
    <span class="card-meta">{level_chip(c.get('level'))}<span class="card-id">线索 {esc(c['id'])}</span></span>
  </div>
  <p class="card-scene">同样的处境：<b>{esc(c['scene'])}</b></p>
  <div class="cols">
    <div class="col bad">
      <h3>当时这么说 <span>未达标 · 系统判定关联原话</span></h3>
      {msgs_html(bad['msgs'], 'bad')}
      <p class="note"><b>问题在哪　</b>{esc(bad['point'])}</p>
      <p class="verdict">{verdict_html(bad['verdict'])}</p>
    </div>
    <div class="col good">
      <h3>做对的样子 <span>{esc(good['case'])} · {esc(good['by'])}</span></h3>
      {msgs_html(good['msgs'], 'good')}
      <p class="note"><b>好在　</b>{esc(good['point'])}</p>
    </div>
  </div>
  <div class="judge"><p>{esc(c['judge'])}</p></div>
  {more_html(c, nmap)}
</article>"""


def render(cfg, nmap=None, drawer=""):
    stages = cfg["stages"]
    how = "".join('<span class="chip"><b style="background:%s">%s</b><i>%s</i>%s</span>'
                  % (s["color"], esc(s["no"]), esc(s["name"]), esc(s["text"]))
                  for s in stages)
    stats = "".join('<div class="stat"><b>%s</b><span>%s</span><em>%s</em></div>'
                    % (esc(s["n"]), esc(s["k"]), esc(s["d"])) for s in cfg["stats"])
    cards = "\n".join(case_html(c, cfg, nmap) for c in cfg["cases"])
    h1 = "<br>".join(esc(x).replace("&lt;em&gt;", "<em>").replace("&lt;/em&gt;", "</em>")
                     for x in cfg["h1"])
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(cfg['title'])}</title>
<style>{CSS}{XF_CSS}</style>
</head>
<body>
{nav_html(cfg)}
<div class="wrap">
  <header class="hero">
    <div class="eyebrow">{esc(cfg['eyebrow'])}</div>
    <h1>{h1}</h1>
    <p class="lead">{esc(cfg['lead'])}</p>
    <div class="stats">{stats}</div>
    <div class="how">{how}</div>
    <p class="readme">{esc(cfg['readme'])}</p>
  </header>
{cards}
  <footer>
    <div class="eyebrow">{esc(cfg['footer_eyebrow'])}</div>
    <p>{esc(cfg['footer_note'])}</p>
  </footer>
</div>
{drawer}
</body>
</html>
"""


def main(argv):
    cfg_path = argv[1] if len(argv) > 1 and not argv[1].startswith("-") else os.path.join(HERE, DEFAULT_CFG)
    cfg = json.load(io.open(cfg_path, encoding="utf-8"))
    cfg.setdefault("stages", cfg.get("how") or [])
    out = os.path.join(HERE, cfg["out"])
    for i, a in enumerate(argv):
        if a == "--out" and i + 1 < len(argv):
            out = argv[i + 1]
    data = None
    dp = os.path.join(HERE, DATA)
    if os.path.exists(dp):
        data = json.load(io.open(dp, encoding="utf-8"))
    else:
        print("  没有 %s，卡片不带「查看完整聊天记录」（先跑 准备完整记录.py）" % DATA)
    nmap, payload = build_payload(cfg, data)
    drawer, kb = ("", 0)
    if data:
        drawer, kb = drawer_block(payload)
    page = render(cfg, nmap, drawer)
    if not guard.guard(out, force="--force" in argv, note="正反对照生成"):
        return 2
    if os.path.exists(out):
        keep = os.path.join(HERE, "_备份", "正反对照-覆盖前-%s.html.bak" % __import__("time").strftime("%m%d-%H%M%S"))
        os.makedirs(os.path.dirname(keep), exist_ok=True)
        import shutil
        shutil.copy2(out, keep)
        print("  旧版已备份：%s" % os.path.relpath(keep, HERE))
    io.open(out, "w", encoding="utf-8", newline="\n").write(page)
    guard.record(out, note="正反对照生成")
    print("写出 %s（%d 字节，%d 组对照）" % (os.path.basename(out), len(page.encode("utf-8")), len(cfg["cases"])))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
