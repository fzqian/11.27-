# -*- coding: utf-8 -*-
"""扫描各页面聊天正文里出现的个人名称 / 联系方式 / 线索号。

只读，不改任何文件。输出：
  1) 每个页面有多少条消息、多少个不同的发言人名称
  2) 正文里命中「人名线索」的句子（带上下文），按类型分组
  3) 线索号出现位置统计
"""
import io, re, json, glob, os, collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

# ---------- 消息提取 ----------
def dom_msgs(s):
    """<div class="cl-msg ..." data-who="X" ...> ... <span class="cl-txt">正文</span>"""
    out = []
    for m in re.finditer(
            r'class="cl-msg[^"]*"[^>]*?data-who="([^"]*)"[^>]*>'
            r'.*?<span class="cl-txt">(.*?)</span>', s, re.S):
        out.append((m.group(1), strip(m.group(2))))
    return out


def strip(t):
    t = re.sub(r"<[^>]+>", "", t)
    return (t.replace("&nbsp;", " ").replace("&amp;", "&")
             .replace("&lt;", "<").replace("&gt;", ">").replace("&quot;", '"'))


def row_msgs(s):
    """旧模板：<div class="row c"><div class="who">客户　时间</div><div class="bub">正文</div>"""
    out = []
    for m in re.finditer(
            r'<div class="row (c|s)"><div class="who">([^<]*)</div>'
            r'<div class="bub[^"]*">(.*?)</div>', s, re.S):
        who = strip(m.group(2)).split("\u3000")[0].split()[0] if m.group(2).strip() else ""
        out.append((who or ("客户" if m.group(1) == "c" else "老师"), strip(m.group(3))))
    return out


def json_msgs(s):
    """xfData / 内嵌 JSON 里的 [角色, 时间, 正文, 类型] 数组"""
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


# ---------- 人名线索规则 ----------
PATTERNS = [
    ("自报姓名/自称", r"(?:我是|我叫|我姓|叫我|你可以叫我|名字叫|免贵姓)[^，。,.！!？?\s]{0,12}"),
    ("带「老师」的称呼", r"[\u4e00-\u9fa5]{1,3}老师"),
    ("带「先生/女士」的称呼", r"[\u4e00-\u9fa5]{1,2}(?:先生|女士|小姐)"),
    ("手机号", r"1[3-9]\d{9}"),
    ("微信号/QQ", r"(?:微信|weixin|wx|vx|V信|扣扣|QQ)[^\u4e00-\u9fa5]{0,3}[\w\-]{5,20}"),
    ("称呼式姓名（哥/姐/总）", r"[\u4e00-\u9fa5]{1,2}(?:哥|姐|总|同学)"),
]


def scan():
    pages = sorted(glob.glob("*.html")) + sorted(glob.glob("_归档/旧首页/*.html"))
    summary = []
    hits = collections.defaultdict(list)   # (类型) -> [(页, 发言人, 句子, 命中词)]
    seen_sentence = set()

    for p in pages:
        s = io.open(p, encoding="utf-8").read()
        msgs = dom_msgs(s) or row_msgs(s)
        jm = json_msgs(s)
        allm = msgs + jm
        whos = collections.Counter(w for w, _ in allm if w)
        summary.append((p, len(allm), whos))

        for who, txt in allm:
            if not txt:
                continue
            for kind, pat in PATTERNS:
                for m in re.finditer(pat, txt):
                    word = m.group(0)
                    # 过滤明显不是人名的
                    if kind == "带「老师」的称呼" and word in ("招生老师", "老师"):
                        continue
                    if kind == "带「先生/女士」的称呼" and word in ("先生", "女士"):
                        continue
                    key = (p, who, txt, word)
                    if key in seen_sentence:
                        continue
                    seen_sentence.add(key)
                    hits[kind].append((p, who, txt, word))

    return summary, hits


def main():
    summary, hits = scan()
    print("=" * 78)
    print("一、各页发言人名称")
    print("=" * 78)
    for p, n, whos in summary:
        if not n:
            continue
        print("\n%s   消息 %d 条" % (p, n))
        for k, v in whos.most_common():
            print("    %-16s %5d 条" % (k, v))

    print()
    print("=" * 78)
    print("二、正文里命中人名 / 联系方式的句子")
    print("=" * 78)
    total = 0
    for kind, _ in PATTERNS:
        rows = hits.get(kind, [])
        if not rows:
            continue
        print("\n### %s   共 %d 处" % (kind, len(rows)))
        for p, who, txt, word in rows:
            total += 1
            t = txt.replace("\n", " ⏎ ")
            print("  [%s] %s说：%s" % (os.path.basename(p), who, t[:150]))
            print("        ↑ 命中「%s」" % word)
    print("\n合计命中 %d 处" % total)

    # 线索号
    print()
    print("=" * 78)
    print("三、线索号出现位置")
    print("=" * 78)
    for p in sorted(glob.glob("*.html")) + sorted(glob.glob("_归档/旧首页/*.html")):
        s = io.open(p, encoding="utf-8").read()
        ids = re.findall(r"线索\s*(?:ID)?\s*([0-9]{6})", s)
        plain = len(re.findall(r"1[0-9]{5}", s))
        if ids or "线索" in s:
            print("%-46s 带号 %3d 处，文中出现「线索」%3d 次，任意 6 位数字 %3d 处"
                  % (p, len(ids), s.count("线索"), plain))
            if ids:
                print("     号码：%s" % "、".join(sorted(set(ids), key=ids.index)))


if __name__ == "__main__":
    main()
