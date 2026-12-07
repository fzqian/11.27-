# -*- coding: utf-8 -*-
"""把「动机与顾虑」和「时间与资金门槛」并成同一个要点 ②（名为「动机与顾虑」）。

原来聊天记录里是 ①4 问 / ②动机与顾虑 / ③时间与资金门槛 三色三号；判分口径里
②本来就带着「时间与资金门槛」，所以聊天标注改成两号：①/②，颜色只剩蓝与绿。

改动面：
  页面   hero 三卡、常驻口径条、9 处图例（要点版/完整版各一份）、
         36 条 ③门槛 的气泡 chip / 色条 / 要点条、3 处 〔①②③…〕说明、meta
  配置   对照配置 tags_def / tags_circ（只留 1、2）、组 09/03/08 的 stage / type
         / notes.k；卡片配置的 hero / stages / items.k

用法：python _状态/合并门槛要点.py [--dry]
"""
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(HERE, "定级探需(可用于案例分享).html")
CFG = os.path.join(HERE, "配置与数据", "配置_定级探需对照.json")
VCFG = os.path.join(HERE, "配置与数据", "配置_定级探需.json")

GREEN, GBG = "#0E9F6E", "#E6F9F1"
ORANGE, OBG = "#D97706", "#FFF4DF"
BLUE, BBG = "#2563EB", "#E8EFFF"

NAME = "动机与顾虑"          # 合并后的要点名
CHIP = "②动机门槛"          # 气泡上的小标签
LEGEND_EM = "为什么想学 / 最怕什么 / 学得起、走得开吗"


def sub1(text, old, new, n=1, label=""):
    """精确替换，命中数不对就报错 —— 免得静默漏改。"""
    got = text.count(old)
    if got != n:
        raise SystemExit("× %s 命中 %d 次（应为 %d）：%s" % (label or old[:24], got, n, old[:60]))
    return text.replace(old, new)


# ---------------------------------------------------------------- 页面

def patch_page(s):
    # 1. hero：第二张卡并进门槛，第三张卡的角标从误写的 ② 改回 ③
    s = sub1(s,
             '<div class="st s2"><span class="stn">②</span><b>动机与顾虑</b>\n'
             '        <span class="stk">判销售的行动</span><p>为什么想学、最担心什么、时间与资金门槛</p>',
             '<div class="st s2"><span class="stn">②</span><b>%s</b>\n'
             '        <span class="stk">判销售的行动</span><p>为什么想学、最怕什么、时间与资金够不够</p>' % NAME,
             label="hero 第二卡")
    s = sub1(s,
             '<div class="st s3"><span class="stn">②</span><b>系统内定级与对话内容一致</b>',
             '<div class="st s3"><span class="stn">③</span><b>系统内定级与对话内容一致</b>',
             label="hero 第三卡角标")
    s = sub1(s,
             '<div class="hero-meta"><span>4 问跑够两项、动机与顾虑各问出一条、时间与资金有答复；三条独立算，不合并成一个分数</span>',
             '<div class="hero-meta"><span>4 问跑够两项、动机与顾虑各问出一条；三条独立算，不合并成一个分数</span>',
             label="hero-meta")

    # 2. 常驻口径条
    s = sub1(s,
             '<li class="qrail-it" style="--c:#0E9F6E"><b>动机与顾虑</b><p>为什么想学、最怕什么</p>'
             '<i>客户说出具体的事，不是「想了解一下」</i></li>',
             '<li class="qrail-it" style="--c:#0E9F6E"><b>%s</b><p>为什么想学、最怕什么、学得起、走得开吗</p>'
             '<i>客户说出具体的事，不是「想了解一下」</i></li>' % NAME,
             label="qrail 第二项")

    # 3. 图例：三色两号 → 两色两号
    old_lg = ('<div class="cl-legend"><span class="cl-lg"><i style="background:%s"></i>'
              '<b style="color:%s">①4 问</b><em>四项跑到几项</em></span>'
              '<span class="cl-lg"><i style="background:%s"></i><b style="color:%s">②动机与顾虑</b>'
              '<em>为什么想学 / 最怕什么</em></span>'
              '<span class="cl-lg"><i style="background:%s"></i><b style="color:%s">③时间与资金门槛</b>'
              '<em>学得起、走得开吗</em></span></div>' % (BLUE, BLUE, GREEN, GREEN, ORANGE, ORANGE))
    new_lg = ('<div class="cl-legend"><span class="cl-lg"><i style="background:%s"></i>'
              '<b style="color:%s">①4 问</b><em>四项跑到几项</em></span>'
              '<span class="cl-lg"><i style="background:%s"></i><b style="color:%s">②%s</b>'
              '<em>%s</em></span></div>' % (BLUE, BLUE, GREEN, GREEN, NAME, LEGEND_EM))
    s = sub1(s, old_lg, new_lg, n=6, label="聊天图例")

    # 4. 气泡 chip / 左侧色条 / 数据键：③ 全部并到 ②
    s = sub1(s, 'cl-chip" style="background:%s">③门槛' % ORANGE,
             'cl-chip" style="background:%s">%s' % (GREEN, CHIP), n=28, label="③门槛 chip")
    s = sub1(s, 'cl-chip" style="background:%s">②动机顾虑' % GREEN,
             'cl-chip" style="background:%s">%s' % (GREEN, CHIP), n=21, label="②动机顾虑 chip")
    s = sub1(s, '<i class="cl-bar" style="background:%s"></i>' % ORANGE,
             '<i class="cl-bar" style="background:%s"></i>' % GREEN, n=36, label="③ 色条")
    s = sub1(s, 'data-k="3"', 'data-k="2"', n=36, label="③ 气泡 data-k")

    # 5. 要点条：橙色「③ 门槛 · 」→ 绿色「② 门槛 · 」
    s = sub1(s, 'background:%s;border-left-color:%s;color:%s">③ 门槛 · ' % (OBG, ORANGE, ORANGE),
             'background:%s;border-left-color:%s;color:%s">② 门槛 · ' % (GBG, GREEN, GREEN),
             n=14, label="③ 要点条")

    # 6. 说明文字
    s = sub1(s, '〔①②③ = 4 问／动机与顾虑／时间与资金门槛〕', '〔①② = 4 问／%s〕' % NAME, n=3,
             label="复制用的表头说明")
    s = sub1(s, '三层怎么判（4 问 / 动机与顾虑 / 时间与资金门槛）', '两层怎么判（4 问 / %s）' % NAME,
             label="meta description")
    s = sub1(s, ' · 三层标注</div>', ' · 两层标注</div>', n=3, label="完整版标题")

    # 顺带把完整版 JS 里那句注释的口径写对（TG/TN 由注入脚本按 tags_def 重出）
    s = s.replace('（①自我介绍 ②称呼客户 ③说明来意 ④客户回应）。',
                  '（①4 问 ②动机与顾虑）。')
    return s


# ---------------------------------------------------------------- 配置

def patch_cfg():
    d = json.load(io.open(CFG, encoding="utf-8"))
    d["tags_def"] = {"1": ["4 问", BLUE, BBG], "2": [NAME, GREEN, GBG]}
    d["tags_circ"] = {"1": "①", "2": "②"}
    n_grp = 0
    for c in d["cases"]:
        if str(c.get("stage")) == "3":
            c["stage"] = 2
            n_grp += 1
        if (c.get("type") or "").strip() == "时间与资金门槛":
            c["type"] = NAME
        for side in ("good", "bad"):
            o = c.get(side) or {}
            for key in ("tags", "notes"):
                for t in (o.get(key) or []):
                    if str(t.get("k")) == "3":
                        t["k"] = 2
                    # notes 还带一份要点的中文名（完整版要点条用它），一起改
                    if t.get("n") in ("动机与顾虑", "时间与资金门槛"):
                        t["n"] = NAME
    io.open(CFG, "w", encoding="utf-8", newline="\n").write(
        json.dumps(d, ensure_ascii=False, indent=1) + "\n")
    return n_grp


def patch_vcfg():
    d = json.load(io.open(VCFG, encoding="utf-8"))
    h = d.get("hero") or {}
    if (h.get("cards") or []):
        h["cards"] = [
            {"no": "①", "name": "4 问", "kicker": "判销售的行动", "lead": "四项现状跑够两项",
             "note": "做教练 / 训练经历 / 待业离职或在读 / 能接受线下学习"},
            {"no": "②", "name": NAME, "kicker": "判销售的行动",
             "lead": "为什么想学、最怕什么、时间与资金够不够",
             "note": "客户说出具体的事，不是「想了解一下」；时间和钱给出可核对的答复"},
            {"no": "③", "name": "系统内定级与对话内容一致", "kicker": "判销售的行动",
             "lead": "意向等级判断是否正确",
             "note": "一项为C级别，两项为B级别，三项及以上为A级别"},
        ]
    if (h.get("meta") or []):
        h["meta"][0] = "4 问跑够两项、%s各问出一条；三条独立算，不合并成一个分数" % NAME
    if d.get("stages"):
        d["stages"] = [
            {"no": 1, "mark": "①", "name": "4 问", "chip": "①4问",
             "color": BLUE, "bandbg": BBG, "legend": "四项跑到几项"},
            {"no": 2, "mark": "②", "name": NAME, "chip": CHIP,
             "color": GREEN, "bandbg": GBG, "legend": LEGEND_EM},
        ]
    for cs in d.get("cases") or []:
        for it in (cs.get("items") or []):
            k = it.get("k")
            if isinstance(k, list):            # 气泡上的要点号是个数组
                it["k"] = list(dict.fromkeys(2 if str(x) == "3" else x for x in k))
            elif str(k) == "3":
                it["k"] = 2
    d["desc"] = ("定级探需教材版：两层怎么判（4 问 / %s）+ 三组已成交案例原文，"
                 "聊天记录整段标色，逐字可查。" % NAME)
    io.open(VCFG, "w", encoding="utf-8", newline="\n").write(
        json.dumps(d, ensure_ascii=False, indent=1) + "\n")


def main():
    dry = "--dry" in sys.argv
    s = io.open(PAGE, encoding="utf-8").read()
    before = len(s)
    s2 = patch_page(s)
    print("页面 %d → %d 字节（%+d）" % (before, len(s2), len(s2) - before))
    left = len(re.findall(r"③", s2))
    print("页面剩余 ③：%d 处（应只有 CSS 注释与 JS 注释）" % left)
    for m in re.finditer(r"[^\n]*③[^\n]*", s2):
        t = m.group(0).strip()
        if "cl-" in t or "xf-" in t or "xr-" in t:
            print("  ! 还有标注里的 ③：", t[:120])
    if dry:
        print("（--dry，未写盘）")
        return
    io.open(PAGE, "w", encoding="utf-8", newline="\n").write(s2)
    n = patch_cfg()
    patch_vcfg()
    print("对照配置：%d 组的 stage 3→2；tags_def 留 1、2" % n)


if __name__ == "__main__":
    main()
