# -*- coding: utf-8 -*-
"""把误加到价值传递页的「要点条 / 圈号 / 竖色条」清掉，其余一个字节不动。

用户 2026-11-26 17:45：「把刚刚做错到价值传递的那些颜色点去掉，但是不要动我其他板块，
价值传递我刚刚又改了东西的」—— 所以不能从备份还原，只能做元素级删除。

清三处：
1) 卡片内联 HTML（主页 .xr-band/.xr-chips/.xr-bar，独立页 .band/.chips/.bar）
2) 气泡上的 tg 类（挂着圈号和内边距）
3) 内嵌 JSON 的 notes / tags（完整版 JS 靠它们画要点条和圈号）

删完做「反向校验」：把待删片段正则替换成空后，改前改后必须逐字节一致。
"""
import io
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
MAIN = HERE / "价值传递(可用于案例分享).html"
STD = HERE / "价值传递-正反对照(可用于案例分享).html"
CFG = HERE / "配置与数据" / "配置_正反对照.json"


def drop_html(s, main_page):
    """删掉卡片里的彩标元素（非贪婪到闭合标签）。"""
    n = {}
    if main_page:
        pats = [
            (r'<div class="xr-band"[^>]*>.*?</div>\n?', "band"),
            (r'<div class="xr-chips">.*?</div>\n?', "chips"),
            (r'<i class="xr-bar"[^>]*></i>', "bar"),
        ]
    else:
        pats = [
            (r'<div class="band"[^>]*>.*?</div>\n?', "band"),
            (r'<div class="chips">.*?</div>\n?', "chips"),
            (r'<i class="bar"[^>]*></i>', "bar"),
        ]
    pats.append((r'<div class="xf-tags">.*?</div>\n?', "xf-tags"))  # 完整版右栏的要点图例
    for pat, name in pats:
        s, k = re.subn(pat, "", s, flags=re.S)
        n[name] = k
    # tg 类：.xr-row s tg / .xr-bub tg（独立页是 .row s tg / .bub tg）
    prefix = "xr-" if main_page else ""
    s, a = re.subn(r'(class="%srow [sc]) tg(?: tg)*"' % prefix, r'\1"', s)
    s, b = re.subn(r'(class="%sbub) tg"|(class="%sbub [^"]*?) tg"' % (prefix, prefix), lambda m: (m.group(1) or m.group(2)) + '"', s)
    n["tg"] = a + b
    return s, n


def drop_json(s):
    """内嵌 xfData：删掉每组 good 里的 notes / tags（没有就不动）。"""
    k = s.find('<script type="application/json" id="xfData">')
    if k < 0:
        return s, {}
    k2 = s.find(">", k) + 1
    e = s.find("</script>", k2)
    data = json.loads(s[k2:e])
    hit = {}
    for lab, v in (data.get("good") or {}).items():
        for key in ("notes", "tags"):
            # 只有真有内容才删；空的留着，别把结构改樣
            if v.get(key):
                hit["%s.%s" % (lab, key)] = len(v[key])
                v.pop(key)
    out = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    return s[:k2] + out + s[e:], hit


def canon(s, main_page):
    """把待删片段抹平，用于反向校验。"""
    s = re.sub(r'<div class="xf-tags">.*?</div>\n?', "", s, flags=re.S)
    if main_page:
        s = re.sub(r'<div class="xr-band"[^>]*>.*?</div>\n?', "", s, flags=re.S)
        s = re.sub(r'<div class="xr-chips">.*?</div>\n?', "", s, flags=re.S)
        s = re.sub(r'<i class="xr-bar"[^>]*></i>', "", s)
        s = re.sub(r'(class="xr-row [sc]) tg(?: tg)*"', r'\1"', s)
        s = re.sub(r'(class="xr-bub) tg"|(class="xr-bub [^"]*?) tg"', lambda m: (m.group(1) or m.group(2)) + '"', s)
    else:
        s = re.sub(r'<div class="band"[^>]*>.*?</div>\n?', "", s, flags=re.S)
        s = re.sub(r'<div class="chips">.*?</div>\n?', "", s, flags=re.S)
        s = re.sub(r'<i class="bar"[^>]*></i>', "", s)
        s = re.sub(r'(class="row [sc]) tg(?: tg)*"', r'\1"', s)
        s = re.sub(r'(class="bub) tg"|(class="bub [^"]*?) tg"', lambda m: (m.group(1) or m.group(2)) + '"', s)
    # JSON 里的 notes/tags
    k = s.find('<script type="application/json" id="xfData">')
    if k >= 0:
        k2 = s.find(">", k) + 1
        e = s.find("</script>", k2)
        try:
            d = json.loads(s[k2:e])
            for v in (d.get("good") or {}).values():
                for key in ("notes", "tags"):
                    if v.get(key):
                        v.pop(key)
            s = s[:k2] + json.dumps(d, ensure_ascii=False, separators=(",", ":")) + s[e:]
        except Exception:
            pass
    return s


def main():
    dry = "--dry" in sys.argv
    ok = True
    for path, main_page in ((MAIN, True), (STD, False)):
        old = io.open(path, encoding="utf-8").read()
        new = old
        new, n = drop_html(new, main_page)
        new, j = drop_json(new)
        same = canon(old, main_page) == canon(new, main_page)
        print("%s\n  删除 %s ｜ JSON %s\n  反向校验（只动了这些片段）: %s  字节 %d → %d"
              % (path.name, n, j or "无", "通过" if same else "不一致", len(old.encode()), len(new.encode())))
        ok = ok and same
        if not dry:
            io.open(path, "w", encoding="utf-8", newline="\n").write(new)

    # 配置里的 notes 一并清掉，否则重跑生成器又会带出来
    cfg = json.load(io.open(CFG, encoding="utf-8"))
    removed = []
    for c in cfg["cases"]:
        g = c.get("good") or {}
        if g.get("notes"):
            removed.append("%s.notes" % c.get("no"))
            g.pop("notes")
    if removed and not dry:
        io.open(CFG, "w", encoding="utf-8", newline="\n").write(
            json.dumps(cfg, ensure_ascii=False, indent=1))
    print("配置清理:", removed or "无")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
