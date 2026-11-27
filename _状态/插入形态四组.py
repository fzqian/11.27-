# -*- coding: utf-8 -*-
"""在 01（168584）后面插入 4 组「形态」对照：A/B/C/D 四条线索。

反例段逐字取自鲁班库内原文（_状态/form_msgs.json 是 tide_message_detail 原样落盘），
不做改写；正例沿用 01 那组曾先生的 3+9+两年复训两句。

跑完接着：
    python 准备完整记录.py --refresh   # 补 4 条的完整会话 + marks
    python 正反对照生成.py             # 重建独立对照页（不动主页面）
"""
import io
import json
import shutil
import time

CFG = "配置与数据/配置_正反对照.json"
MSGS = "_状态/form_msgs.json"
BAD = "_状态/form_bad.json"

# 每条：线索 / 客户(库内名) / 老师 / 客户标签 / 处境 / 摘录下标 / 标红句下标 / 问题在哪 / 记这一句
NEW = [
    dict(
        id="166938", teacher="彭自扬", customer="慢慢", nick="慢慢",
        scene="客户 23 岁、练了两三年、朋友介绍过来的，第一句就是「想了解一下咋们的机构」",
        idx=[0, 1, 4, 38, 42, 43, 44, 45, 46],
        bad_at=[42, 43],
        point="客户问的是「机构」，老师回的是校区视频号、一篇「保姆级介绍」笔记，"
              "加一句「这个是我们长沙校区的环境和我们三个月的一个课程内容」。"
              "三个月之外——九个月线上、两年内一次免费复训、两个阶段怎么接——一句没讲。"
              "客户收尾只留下「行，等会儿我看看」「我这边可能在忙」，再没问第二句课程的事。",
        judge="「想了解一下机构」要的不是资料，是一段能听懂的结构；发十个链接，不如把 3＋9＋两年讲清。",
    ),
    dict(
        id="168200", teacher="范江伟", customer="豆生", nick="豆生",
        scene="客户人在上海，连招呼都省了，第一句就要「咱有四个月的培训规划图片之类的吗」",
        idx=[0, 1, 2, 4, 8, 10, 17, 26],
        bad_at=[2, 4, 26],
        point="客户第一句要规划，老师先回「晚点把那个具体课程学习的内容详细的发给你」，"
              "紧接一句「这会儿刚好在开车」，然后是一张图、两段视频、一句「你先看看」。"
              "第二天补的「三个月的 4 个针对性的阶段课程」也只是把板块又说了一遍："
              "三个月怎么排、之后九个月线上、两年内能不能复训，全程没有一句口述。",
        judge="客户开口就要规划，是讲形态最好的时机；一句「在开车」，把这个时机让给了十个附件。",
    ),
    dict(
        id="169118", teacher="张飞虎", customer="我是当天才的料", nick="在校生",
        scene="客户是南京的在校女生，想的是「提升健身水平、减脂」，问的第二件事是价格",
        idx=[1, 7, 20, 23, 24, 25, 26, 32],
        bad_at=[23, 26],
        point="客户说想提升水平、减脂，老师第三句就报「3 个月的模式，学费 1.9~2.6W，可以考教练证」；"
              "客户回「OK 我考虑一下」，老师这才补「虽然是 3 个月的课程，但分 4 个阶段内容」加三张图。"
              "九个月线上、两年复训依旧没有，客户要的「把身材练好」和这个教练班之间怎么对上，也没讲。",
        judge="先报价再讲形态，是先给数字后给理由；客户的「考虑一下」多半不是嫌贵，是没听懂这两万买的是什么。",
    ),
    dict(
        id="166976", teacher="刘诗慧", customer="圆", nick="圆",
        scene="客户是成都的前化妆师想转行，聊到第二天说想直接到校区看看——老师从头到尾在发物料",
        idx=[0, 2, 4, 5, 6, 18, 40, 41, 42],
        bad_at=[5],
        point="开场四条图册小程序（成都校区的环境、食堂、住宿，加培育体系），"
              "配一句「姐妹，这是我们课程内容，你可以瞅瞅」，接着十几条上课视频、就业流程、双选会。"
              "客户全程只说了三句，其中两句是「今天去太晚了」「明天还开不？明天去看可以」。"
              "三个月怎么排、九个月线上、两年复训，一条都没口述——她能看到的很多，能听懂的只有「我们课程内容」。",
        judge="客户都抬脚要来看校区了，她来了要看的是三个月怎么过；十条视频，不如一条 3＋9＋两年。",
    ),
]


def main():
    cfg = json.load(io.open(CFG, encoding="utf-8"))
    pool = json.load(io.open(MSGS, encoding="utf-8"))
    meta = {str(c["clue"]): c for c in json.load(io.open(BAD, encoding="utf-8"))}

    base = cfg["cases"][0]
    assert base["id"] == "168584", base["id"]
    good = json.loads(json.dumps(base["good"]))  # 曾先生那段，一字不改

    made = []
    for n in NEW:
        src = meta[n["id"]]
        raw = pool[src["key"]]
        msgs = []
        for i in n["idx"]:
            m = raw[i]
            assert i in n["idx"]
            msgs.append({
                "who": "c" if m["sender_role"] not in ("员工", "staff") else "s",
                "t": (m["message_at"] or "")[5:16].replace("T", " "),
                "x": m["message_text"] or "",
            })
            if i in n["bad_at"]:
                msgs[-1]["bad"] = True
        # 标红的下标必须真的落在摘录里
        assert len([m for m in msgs if m.get("bad")]) == len(n["bad_at"]), n["id"]
        made.append({
            "id": n["id"],
            "teacher": n["teacher"],
            "customer": n["customer"],
            "type": "课程形态未讲全 · 未结合客户情况",
            "level": "A",
            "stage": 1,
            "scene": n["scene"],
            "bad": {
                "msgs": msgs,
                "verdict": "课程形态 未达到｜学习产出 已达到｜结合客户情况 未达到",
                "point": n["point"],
            },
            "good": json.loads(json.dumps(good)),
            "judge": n["judge"],
        })
        print("  %s %s × %s  摘 %d 条，标红 %d 条" % (n["id"], n["teacher"], n["customer"],
                                                  len(msgs), len(n["bad_at"])))

    cases = [cfg["cases"][0]] + made + cfg["cases"][1:]
    for i, c in enumerate(cases, 1):
        c["no"] = "%02d" % i
    cfg["cases"] = cases

    # ---------- 文案里的数字跟着改 ----------
    st = cfg["stats"][1]
    st["n"], st["d"] = "20", "8 条形态 · 8 条出口 · 4 条落点"

    old = "从 191 条 A 级里挑 16 条：形态 4 条、出口 8 条、落点 4 条。"
    new = ("从 191 条 A 级里挑 20 条：形态 8 条、出口 8 条、落点 4 条。"
           "形态这一节这次补了 4 条（02—05），四条都是「形态没讲全、客户也没被结合」，"
           "正例统一用曾先生那段 3＋9＋两年复训。")
    assert old in cfg["lead"]
    cfg["lead"] = cfg["lead"].replace(old, new)

    for a, b in [("（03、11）", "（07、15）"), ("（04—06、14—16）", "（08—10、18—20）")]:
        assert a in cfg["readme"], a
        cfg["readme"] = cfg["readme"].replace(a, b)
    assert "04—06、14—16 六条" in cfg["footer_note"]
    cfg["footer_note"] = cfg["footer_note"].replace("04—06、14—16 六条", "08—10、18—20 六条")

    ts = time.strftime("%m%d-%H%M")
    shutil.copy2(CFG, "_备份/配置_正反对照-加形态四组前_%s.json.bak" % ts)
    io.open(CFG, "w", encoding="utf-8", newline="\n").write(
        json.dumps(cfg, ensure_ascii=False, indent=1))
    print("\n写出 %s：%d 组（%s）" % (CFG, len(cases), " ".join(c["no"] + "/" + c["id"] for c in cases[:6]) + " …"))


if __name__ == "__main__":
    main()
