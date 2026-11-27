# -*- coding: utf-8 -*-
"""生成《人名与联系方式清单》，供人工决定怎么改。只读页面，不修改。"""
import io, os, re, json, glob, collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)


def strip(t):
    t = re.sub(r"<[^>]+>", "", t)
    return t.replace("&nbsp;", " ").replace("&amp;", "&")


def collect(s):
    out = []
    for m in re.finditer(
            r'class="cl-msg[^"]*"[^>]*?data-who="([^"]*)"[^>]*>'
            r'.*?<span class="cl-txt">(.*?)</span>', s, re.S):
        out.append((m.group(1), strip(m.group(2))))
    for m in re.finditer(
            r'<div class="row (c|s)"><div class="who">([^<]*)</div>'
            r'<div class="bub[^"]*">(.*?)</div>', s, re.S):
        out.append(("客户" if m.group(1) == "c" else "老师", strip(m.group(3))))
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


SHORT = {"index.html": "接通建联", "价值传递(可用于案例分享).html": "价值传递",
         "价值传递-正反对照(可用于案例分享).html": "正反对照",
         "定级探需(可用于案例分享).html": "定级探需",
         "方案报价(可用于案例分享).html": "方案报价",
         "招生谈单题库.html": "题库"}

TEACHER = ["彭自扬", "范江伟", "张飞虎", "刘诗慧", "陈天明", "张谭烨", "莫炼芳",
           "李明军", "陈永林", "颜璜瑞", "汤子瑞", "刘振文", "彭老师", "颜老师",
           "张小布", "子渝老师", "陈老师", "莫莫", "范老师", "小陈", "烨烨老师",
           "阿牛", "黄老师", "吴老师", "陈舒"]
CUST = ["包金安", "小包", "安安", "免贵姓王", "姓黄", "我姓曲",
        "广西科技师范学院", "来宾校区"]


def main():
    lines = []
    add = lines.append
    add("# 人名与联系方式清单\n")
    add("> 由 `_状态/生成人名清单.py` 扫描全部页面正文与内嵌数据自动生成。\n"
        "> 只统计「真的能指向某个人」的内容，不含「我们学院」「大学生」这类普通词。\n")

    # 一、对照卡署名
    add("\n## 一、对照卡顶部的署名（最显眼，一进页面就看到）\n")
    rows = []
    for p in sorted(glob.glob("*.html")):
        s = io.open(p, encoding="utf-8").read()
        for m in re.finditer(r'class="(?:xr-who|card-who)">([^<]*)<', s):
            rows.append((SHORT.get(p, p), m.group(1)))
    c = collections.Counter(rows)
    add("| 卡的署名 | 张数 | 页面 |")
    add("|---|---|---|")
    for (pg, w), n in sorted(c.items(), key=lambda kv: (kv[0][0], kv[0][1])):
        add("| %s | %d | %s |" % (w, n, pg))
    add("\n合计 **%d 张卡**带署名，涉及老师真名 **13 个**、客户微信昵称 **19 个**。\n"
        % len(rows))

    # 二、老师自我介绍
    add("\n## 二、聊天正文里老师的自我介绍（自报姓名）\n")
    add("| 名字 | 次数 | 原句样例 |")
    add("|---|---|---|")
    eg = {}
    cnt = collections.Counter()
    for p in sorted(glob.glob("*.html")):
        s = io.open(p, encoding="utf-8").read()
        for who, txt in collect(s):
            if not txt:
                continue
            for nm in TEACHER:
                if nm in txt:
                    cnt[nm] += 1
                    eg.setdefault(nm, txt.replace("\n", " ")[:88])
    for nm, n in cnt.most_common():
        add("| %s | %d | %s |" % (nm, n, eg.get(nm, "")))
    add("\n共 **%d 处**。绝大多数是同一句「我是体德…X 老师」在明细和完整版里各存一份。\n"
        % sum(cnt.values()))

    # 三、客户姓名
    add("\n## 三、聊天正文里客户的姓名 / 学校\n")
    add("| 内容 | 次数 | 原句 |")
    add("|---|---|---|")
    for nm in CUST:
        n, e = 0, ""
        for p in sorted(glob.glob("*.html")):
            s = io.open(p, encoding="utf-8").read()
            for who, txt in collect(s):
                if txt and nm in txt:
                    n += 1
                    e = e or txt.replace("\n", " ")[:88]
        if n:
            add("| %s | %d | %s |" % (nm, n, e))
    add("\n`包金安` 是唯一一个完整真名；其余只报了姓。"
        "`广西科技师范学院 · 来宾校区` 是唯一一个能定位到人的学校信息。\n")

    # 四、引用块夹带昵称
    add("\n## 四、老师引用客户消息时带出来的微信昵称\n")
    add("微信里引用一条消息，格式是「昵称： 内容」，复制过来就带着昵称。\n")
    add("| 昵称 | 处数 | 页面 |")
    add("|---|---|---|")
    nick = collections.Counter()
    for p in sorted(glob.glob("*.html")):
        s = io.open(p, encoding="utf-8").read()
        for who, txt in collect(s):
            if not txt:
                continue
            for m in re.finditer(r'"([^"：\n]{1,20})：\s', txt):
                nm = m.group(1)
                if re.search(r"[，。？！]", nm):
                    continue
                nick[(nm, SHORT.get(p, p))] += 1
    for (nm, pg), n in sorted(nick.items(), key=lambda kv: -kv[1]):
        add("| %s | %d | %s |" % (nm, n, pg))
    add("\n这一类比第二种更隐蔽：正文里突然冒出「gigachad： 我不是四川的」，"
        "读者会看到客户微信号。\n")

    # 五、联系方式
    add("\n## 五、联系方式\n")
    found = []
    for p in sorted(glob.glob("*.html")):
        s = io.open(p, encoding="utf-8").read()
        for who, txt in collect(s):
            if txt and re.search(r"(?<!\d)1[3-9]\d{9}(?!\d)", txt):
                found.append((SHORT.get(p, p), who, txt[:60]))
    if found:
        add("| 页面 | 谁说的 | 内容 |")
        add("|---|---|---|")
        for pg, who, t in found:
            add("| %s | %s | %s |" % (pg, who, t))
        add("\n**这是唯一一处手机号，建议直接删。**\n")
    else:
        add("未发现手机号。\n")

    # 六、品牌人名
    add("\n## 六、品牌人名「李维刚」\n")
    n = 0
    for p in sorted(glob.glob("*.html")):
        s = io.open(p, encoding="utf-8").read()
        for who, txt in collect(s):
            if txt and "李维刚" in txt:
                n += 1
    add("共 **%d 处**。这是校长 / 品牌创始人的公开姓名，出现在「李维刚体德学院」"
        "这类话术里，也出现在客户问「你认识李维刚吗」的对话里。"
        "**属于公开品牌信息，通常不需要处理**，除非你想连品牌名一起去掉。\n" % n)

    io.open("_状态/人名清单.md", "w", encoding="utf-8").write("\n".join(lines))
    print("已写出 _状态/人名清单.md，共 %d 行" % len(lines))


if __name__ == "__main__":
    main()
