# -*- coding: utf-8 -*-
"""价值传递对照卡：给「做对的样子」那栏的句子加三项目标标签（①课程形态 ②学习出口 ③客户落点）。

为什么不重跑 注入对照块.py：
  这页被手改过多次（卡片头「成交案例对比1」、老师名、十几组被 <!-- --> 注释掉），
  重跑生成器会把手改全冲掉。所以只替换每张卡 good 侧的 <div class="xr-ms"> 片段，
  其余字节一个不动。

标签怎么来：
  20 组的好例其实只由 25 句原文片段拼成，同一句在多组重复出现。
  所以按「句子开头」建一张表，逐句查，一处判定全组通用，不会出现同句两个标法。

用法：
    python _状态/给价值传递加标签.py --dry
    python _状态/给价值传递加标签.py
"""
import argparse
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(str(HERE), "工具"))
import 注入对照块 as inj                                    # noqa: E402

PAGE = os.path.join(HERE, "价值传递(可用于案例分享).html")
CFG = os.path.join(HERE, "配置与数据", "配置_正反对照.json")

# 三项：跟本页 xr-st 的 ①形态 ②出口 ③落点 同一套颜色与顺序
DEF3 = {
    "1": ("课程形态", "#2563EB", "#E8EFFF"),
    "2": ("学习出口", "#0E9F6E", "#E6F9F1"),
    "3": ("客户落点", "#D97706", "#FFF4DF"),
}
CIRC3 = {"1": "①", "2": "②", "3": "③"}

# 句子开头（够区分即可）→ 这句在完成哪几项
# 1 课程形态：课程结构/时长/模式/课时/费用包含什么
# 2 学习出口：就业流程、合作单位、薪资、职业路径
# 3 客户落点：结合客户的城市/基础/顾虑作答
SENT = [
    ("那我就先从我们3个月", ["1"]),
    ("咱们课程是独创的", ["1"]),
    ("看您之前有个初步了解", ["3"]),
    ("这就是我们的课程体系了", ["1"]),
    ("可以啊兄弟，我给你讲下我们的就业流程", ["2"]),
    ("我发我们学校的详细就业流程", ["2"]),
    ("我这会在我们校区的食堂吃饭", ["2", "3"]),
    ("就业工资跟就业单位发展前景", ["2"]),
    ("因为做教练的话", ["2"]),
    ("如果你不局限于一定要回柳州", ["2", "3"]),
    ("你是在哪个城市呢", ["3"]),
    ("所以你之后是想回柳州", ["3"]),
    ("兄弟，你可以看一下，这是我们体德推荐就业", ["2"]),
    ("（引“看这种没用", ["2", "3"]),
    ("那你就适合先在广州学习", ["3"]),
    ("好的，天龙，我把课程费用发给你看看先", ["1"]),
    ("以上价格包含", ["1"]),
    ("三个月培训➕练体型", ["1", "2"]),
    ("就业方面跟你说一下吧", ["2", "3"]),
    ("就业方面是保姆式就业推荐服务", ["2"]),
    ("全国有上千家就业合作单位", ["2"]),
    ("28号的班能赶得上不", ["1", "3"]),
    ("这是部分学生的薪资情况", ["2"]),
    ("（引“您是老师", ["3"]),
    ("如果你想在南京工作的话", ["2", "3"]),
]


def tags_for(msgs):
    """逐句查表，客户句不标。返回 [{k,a,b}]，a/b 从 1 起。"""
    out, miss = [], []
    for i, m in enumerate(msgs, 1):
        if m.get("who") == "c":
            continue
        t = (m.get("x") or "").strip()
        hit = None
        for pfx, ks in SENT:
            if t.startswith(pfx):
                hit = ks
                break
        if hit is None:
            miss.append((i, t[:40]))
            continue
        for k in hit:
            out.append({"k": k, "a": i, "b": i})
    return out, miss


def balanced(seg, start):
    depth, i = 0, start
    tag = re.compile(r"<(/?)div\b[^>]*>")
    while True:
        m = tag.search(seg, i)
        if not m:
            return seg[start:]
        if m.group(1):
            depth -= 1
            if depth == 0:
                return seg[start:m.end()]
        else:
            depth += 1
        i = m.end()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()

    inj.TAG_DEF, inj.CIRC = DEF3, CIRC3

    page = io.open(PAGE, encoding="utf-8").read()
    cfg = json.load(io.open(CFG, encoding="utf-8"))
    byid = {str(c.get("id")): c for c in cfg["cases"]}

    done, skip, unknown = [], [], []
    starts = [m.start() for m in re.finditer(r'<article class="xr" data-xno=', page)]
    for s in reversed(starts):
        seg_end = page.find("</article>", s)
        seg = page[s:seg_end]
        m = re.search(r"线索\s*(\d+)", seg)
        cid = m.group(1) if m else "?"
        c = byid.get(cid)
        if not c:
            skip.append((cid, "配置里没有"))
            continue
        tags, miss = tags_for(c["good"]["msgs"])
        for i, t in miss:
            unknown.append((cid, i, t))
        if not tags:
            skip.append((cid, "没有标签"))
            continue

        k = seg.find('<div class="xr-col good">')
        t = seg.find('<div class="xr-ms">', k)
        if k < 0 or t < 0:
            skip.append((cid, "找不到 good 栏"))
            continue
        old = balanced(seg, t)
        new = inj.msgs_html(c["good"]["msgs"], "good", None, tags)
        if old == new:
            skip.append((cid, "已经是这样"))
            continue
        page = page[:s + t] + new + page[s + t + len(old):]
        done.append((cid, len(tags)))

    print("已替换 %d 张卡" % len(done))
    for cid, n in done:
        print("   线索 %s：%d 条标签" % (cid, n))
    if skip:
        print("跳过：" + "；".join("%s(%s)" % x for x in skip))
    if unknown:
        print("⚠ 没进表的句子 %d 条：" % len(unknown))
        for cid, i, t in unknown:
            print("   线索 %s 第 %d 句 %s" % (cid, i, t))

    if a.dry:
        print("（dry run，未写文件）")
        return
    io.open(PAGE, "w", encoding="utf-8", newline="\n").write(page)
    print("已写入 %s 字节" % len(page.encode("utf-8")))


if __name__ == "__main__":
    main()
