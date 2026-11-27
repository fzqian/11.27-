# -*- coding: utf-8 -*-
"""精确扫描：页面聊天正文里真正带个人名称的句子。

只读不改。分类输出，便于人工判断怎么改：
  A 老师自我介绍（含真名/花名/品牌人名）
  B 客户自报姓名
  C 正文里出现客户的微信昵称（引用块或 @）
  D 对照卡头部的人名（xr-who / card-who）
  E 线索号
"""
import io, re, json, glob, os, collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)


def strip(t):
    t = re.sub(r"<[^>]+>", "", t)
    return (t.replace("&nbsp;", " ").replace("&amp;", "&")
             .replace("&lt;", "<").replace("&gt;", ">").replace("&quot;", '"'))


def dom_msgs(s):
    out = []
    for m in re.finditer(
            r'class="cl-msg[^"]*"[^>]*?data-who="([^"]*)"[^>]*>'
            r'.*?<span class="cl-txt">(.*?)</span>', s, re.S):
        out.append((m.group(1), strip(m.group(2))))
    return out


def row_msgs(s):
    out = []
    for m in re.finditer(
            r'<div class="row (c|s)"><div class="who">([^<]*)</div>'
            r'<div class="bub[^"]*">(.*?)</div>', s, re.S):
        who = strip(m.group(2)).split("\u3000")[0].strip()
        out.append((who or ("客户" if m.group(1) == "c" else "老师"), strip(m.group(3))))
    return out


def json_msgs(s):
    out = []
    for blk in re.findall(r'<script type="application/json"[^>]*>(.*?)</script>', s, re.S):
        try:
            d = json.loads(blk)
        except Exception:
            continue
        def walk(o):
            if isinstance(o, dict):
                for k, v in o.items():
                    if k == "m" and isinstance(v, list):
                        for it in v:
                            if isinstance(it, list) and len(it) >= 3 and isinstance(it[2], str):
                                out.append(("老师" if it[0] == "s" else "客户", it[2]))
                    else:
                        walk(v)
            elif isinstance(o, list):
                for v in o:
                    walk(v)
        walk(d)
    return out


# ---- A 老师自我介绍：自称里带「我是…老师/教练/顾问」或「我是…（体德|李维刚）」 ----
RE_TEACHER_SELF = re.compile(
    r"(?:我是|我叫)[^，。！？\n~～]{0,26}?"
    r"(?:老师|教练|顾问|规划师|导师|阿牛|莫莫|小陈|子渝|烨烨)"
    r"|(?:我是|我叫)[^，。！？\n]{0,26}?(?:体德|李维刚)")
# ---- B 客户自报姓名 ----
RE_CUST_NAME = re.compile(
    r"(?:我叫|我姓|免贵姓|叫我)[\u4e00-\u9fa5A-Za-z]{1,4}(?!把|一起|看|来|去|交|说|做|学|知道)"
    r"|[，。\s][\u4e00-\u9fa5]{2,3}(?=，可以叫我|,可以叫我)")
# ---- C 引用块里的昵称：「昵称： 内容」 ----
RE_QUOTE_NICK = re.compile(r'"([^"：\n]{2,14})：\s')
# ---- 品牌人名 ----
BRAND = "李维刚"


def main():
    pages = sorted(glob.glob("*.html"))
    res = collections.defaultdict(list)  # 分类 -> (页, 谁, 句子)
    seen = set()

    for p in pages:
        s = io.open(p, encoding="utf-8").read()
        msgs = dom_msgs(s) + json_msgs(s)
        if not msgs:
            msgs = row_msgs(s)
        for who, txt in msgs:
            if not txt:
                continue
            is_teacher = who in ("招生老师", "老师") or "老师" in who
            for m in RE_TEACHER_SELF.finditer(txt):
                if is_teacher:
                    key = (p, "A", m.group(0))
                    if key not in seen:
                        seen.add(key)
                        res["A 老师自我介绍"].append((p, who, txt))
                        break
            if not is_teacher and RE_CUST_NAME.search(txt):
                key = (p, "B", txt[:20])
                if key not in seen:
                    seen.add(key)
                    res["B 客户自报姓名"].append((p, who, txt))
            for m in RE_QUOTE_NICK.finditer(txt):
                nick = m.group(1)
                if is_teacher and 2 <= len(nick) <= 14 and not re.search(r"[，。？！]", nick):
                    key = (p, "C", nick, txt[:20])
                    if key not in seen:
                        seen.add(key)
                        res["C 正文夹带客户昵称"].append((p, who, txt))
                        break
            if BRAND in txt:
                key = (p, "D", txt[:20])
                if key not in seen:
                    seen.add(key)
                    res["D 品牌人名「李维刚」"].append((p, who, txt))

    for k in ("A 老师自我介绍", "B 客户自报姓名", "C 正文夹带客户昵称", "D 品牌人名「李维刚」"):
        rows = res.get(k, [])
        print("=" * 76)
        print("%s   共 %d 条（去重后）" % (k, len(rows)))
        print("=" * 76)
        bypage = collections.Counter(os.path.basename(p) for p, _, _ in rows)
        for pg, n in bypage.most_common():
            print("   %-44s %3d" % (pg, n))
        print()
        for p, who, txt in rows[:40]:
            print("  [%s] %s：%s" % (os.path.basename(p), who, txt.replace("\n", " ⏎ ")[:120]))
        if len(rows) > 40:
            print("  ... 另有 %d 条" % (len(rows) - 40))
        print()

    # D 对照卡人名
    print("=" * 76)
    print("E 对照卡头部人名")
    print("=" * 76)
    for p in pages:
        s = io.open(p, encoding="utf-8").read()
        whos = re.findall(r'class="xr-who">([^<]*)<', s)
        card = re.findall(r'class="card-who">([^<]*)<', s)
        if whos or card:
            print("%s：xr-who %d 处、card-who %d 处" % (p, len(whos), len(card)))
            for w in sorted(set(whos + card)):
                print("    ", w)


if __name__ == "__main__":
    main()
