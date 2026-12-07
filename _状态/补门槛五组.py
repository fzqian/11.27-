# -*- coding: utf-8 -*-
"""给《定级探需》② 动机与顾虑 补 5 个「做对了」的成交案例（组 15–19）。

为什么要这一批：② 原来只有 4 组（02/07/09 曾先生 + 03/06/08 唐先生），
翻来覆去就两个人，老师看完记不住新东西。这次从「成交 优秀案例聊天记录」里
挑 5 个**不同处境**的人，每个只负责一个角度：

    15 阿清·南京   走不走得开：离职要一个月、家里让干到 12 月 → 班次当场挪
    16 阿鑫·长沙   学不学得起：反复砍价，老师把「是不是存款不够」问出口
    17 小刘·成都   家里支不支持：一句「和家里商量了不」问出花呗分期和「青春饭」
    18 阿裴·南京   「回去商量」怎么接：把「跟谁商量、卡在哪」问出来
    19 小帅·南京   父母要一起来看：把家长来访变成可退可延期的预定

口径：
  · 文字全部从 xlsx 取原文，不手抄（`x` 只做必要的脱敏/截断，`raw` 放原文用于定位）；
  · 每组要点版 7–9 句，tags 只挂 ②（k=2）；
  · 完整版 = 整段会话（用户 2026-12-03 明确要求，不许再截一段）；
  · xlsx 的时间带秒，按秒排序——同分钟内导出顺序是新→旧，只按分钟排会颠倒。

用法：
    python _状态/补门槛五组.py --dry
    python _状态/补门槛五组.py
"""
import argparse
import glob
import io
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
import openpyxl  # noqa: E402

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "_状态"))
sys.path.insert(0, os.path.join(HERE, "工具"))
import 姓名脱敏_完整版 as MASK  # noqa: E402

DIRS = [r"C:\Users\admin\Desktop\成交 优秀案例聊天记录",
        r"C:\Users\admin\Desktop\邓老师成交聊天记录"]
CFG = os.path.join(HERE, "配置与数据", "配置_定级探需对照.json")
DATA = os.path.join(HERE, "配置与数据", "数据_定级探需完整记录.json")

# 客户昵称 → 页面化名。老师话里叫到的名字也要一起换。
ALIAS = {"清新": "阿清·南京", "Nuts": "阿鑫·长沙", "劉錫元": "小刘·成都",
         "pearrrr": "阿裴·南京", "Karch": "小帅·南京"}
RENAME = [("佳鑫", "阿鑫"), ("范教练 ", ""), ("郝帅", "小帅"), ("小刘", "小刘")]


def load(name):
    """按昵称找 xlsx，按**秒**排成旧→新。"""
    for d in DIRS:
        for p in sorted(glob.glob(os.path.join(d, "*.xlsx"))):
            wb = openpyxl.load_workbook(p, read_only=True, data_only=True)
            ws = wb[wb.sheetnames[0]]
            rows = list(ws.iter_rows(values_only=True))
            if not rows:
                continue
            head = rows[0]
            try:
                ci = {k: head.index(k) for k in
                      ("发送人", "发送人身份", "会话内容", "发送时间")}
            except ValueError:
                continue
            msgs = []
            for r in rows[1:]:
                if not r[ci["会话内容"]]:
                    continue
                msgs.append({
                    "who": "s" if str(r[ci["发送人身份"]] or "").strip() == "员工" else "c",
                    "name": str(r[ci["发送人"]] or ""),
                    "t": str(r[ci["发送时间"]] or ""),
                    "x": str(r[ci["会话内容"]] or "").strip(),
                })
            wb.close()
            if not msgs:
                continue
            cust = sorted({m["name"] for m in msgs if m["who"] == "c"})
            if any(name in c for c in cust):
                msgs.sort(key=lambda m: m["t"])          # 秒级，别用 [:16]
                return msgs
    raise SystemExit("找不到会话：%s" % name)


def clean(s):
    for a, b in RENAME:
        s = s.replace(a, b)
    return MASK.mask(s)


# ---------------- 五组 ----------------
# msgs: (原文片段, who, 是否标绿, 显示用文字 or None)
# 用片段定位、不用下标：xlsx 同一分钟内导出顺序是新→旧，按分钟排和按秒排不是一套下标。
G = [
    dict(no="15", src="清新", case="阿清·南京",
         deal="10-16 交定金（老师「好滴，收到啦」），12-16 入班",
         head_note="<b>对照案例：阿清·南京</b>（10-16 交定金，12-16 入班）"
                   "<br>「什么时候能来」落到离职审批和家里这两件事上",
         judge="「能不能来」不是问「你什么时候有空」，是问「离职批不批、家里同不同意」。",
         msgs=[("我想问一下，我明年年后三月份能报名嘛", "c", 0, None),
               ("老师我这个离职要一个月正式工", "c", 1, None),
               ("那你现在是还没提离职对吧", "s", 1, None),
               ("我20几号打离职，正好赶上11月25号", "c", 0, None),
               ("你来学习跟家里都说了吧", "s", 1, None),
               ("那就等你跟家里沟通完，没问题的话", "s", 0, None),
               ("我晚上打电话跟家里说一声", "c", 0, None),
               ("老师我跟家里商量好了，家里让我干到12月再去", "c", 1, None),
               ("可以的，那先预定南京校区12.16号的班次", "s", 0, None)],
         note="客户自己交代了「我现在还在上班」「我这个离职要一个月正式工」，"
              "老师没当闲聊听完就算，接一句「那你现在是还没提离职对吧」，"
              "把「什么时候能来」钉在离职流程上；客户答「20 几号打离职，正好赶上 11 月 25 号」，"
              "日子具体到天。第二问「你来学习跟家里都说了吧」，老师把话收成动作："
              "「等你跟家里沟通完，明天就把班次定下来」。",
         point="客户自己说的「明年年后三月份能报名嘛，我现在还在上班」，如果只记下「三月」，"
               "这单就悬在半空。后面两句是他自己交的底：「我这个离职要一个月正式工」"
               "「20 几号打离职，正好赶上 11 月 25 号」——离职要提前一个月交报告，"
               "这才是「能不能来」的真实卡点。老师接的是确认「那你现在是还没提离职对吧」，"
               "再问「你来学习跟家里都说了吧」，然后一句话把日期约死：「等你跟家里沟通完，"
               "没问题的话，我们明天就把班次定下来」。第二天家里改口「干到 12 月再去」，"
               "老师一句没劝，直接把班次挪到 12.16——时间从头到尾是可执行的日期。"),

    dict(no="16", src="Nuts", case="阿鑫·长沙",
         deal="11-10 交 500 定金、拉进班级群，次日开学",
         head_note="<b>对照案例：阿鑫·长沙</b>（11-10 交定金，次日开学）"
                   "<br>砍了四轮价，老师直接把「是不是存款不够」问出口",
         judge="客户反复砍价，不一定是嫌贵——可能是钱不够。这句要敢问出口。",
         msgs=[("我就是想知道学费还能再减免一些吗", "c", 0, None),
               ("你现在是不是存款不够来体德学习的", "s", 1, None),
               ("是的", "c", 0, None),
               ("投资了一些项目失败了", "c", 0, None),
               ("也没有找到好的工作", "c", 0, None),
               ("现在存款差不多只够交个学费了", "c", 1, None),
               ("难怪。你还搞过投资", "s", 1, None)],
         note="客户连着几轮都在砍价，老师前面讲的是口碑、是「便宜没有无缘无故的」，"
              "越讲客户越纠结。老师换了个问法，把猜的直接说出口："
              "「是不是存款不够，所以才纠结的」——客户三句话全交了："
              "没找到好工作、投资失败、存款只够交学费。",
         point="「我就是想知道学费还能再减免一些吗」这句话，前面几轮老师的回应是讲品牌、讲口碑、"
               "讲一分钱一分货，客户越听越沉默。老师把话挑明：「你现在是不是存款不够"
               "来体德学习的」「是不是存款不够，所以才纠结的」。客户当场答「是的」，"
               "后面三句是全部底牌：没找到好工作、投资了一些项目失败、存款只够交学费。"
               "门槛露出来之后，老师给的不是折扣，是路径——退伍军人加跨年优惠算到 19800，"
               "学完直接去面健萌、五险一金。"),

    dict(no="17", src="劉錫元", case="小刘·成都",
         deal="11-24 交 500 定金，定明年六月班，全款 24800",
         head_note="<b>对照案例：小刘·成都</b>（11-24 交 500 定金，定明年六月班）"
                   "<br>一句「和家里人商量了不」，问出花呗分期和「青春饭」",
         judge="家里说「都随你」不代表没顾虑——「我妈最多顾虑一下是青春饭」这句要接住。",
         msgs=[("目前有和家里人商量学习的事情不", "s", 1, None),
               ("我自己的计划是明年六月份去培训", "c", 0, None),
               ("我现在的想法是先去南方打几个月工", "c", 1,
                "我现在的想法是先去南方打几个月工，原因是：\n"
                "1.我没有什么社会经验，我想先试试水。\n"
                "2.我之前用花呗什么的，有点分期付款要解决一下。"),
               ("家里人是支持你做这一块的不", "s", 0, None),
               ("他们除了吃喝嫖赌不支持", "c", 0, None),
               ("我妈最多顾虑一下健身教练是青春饭", "c", 1, None),
               ("那生命周期就很短，但如果是专业过硬", "s", 0, None),
               ("那我要是定了25200的课程", "c", 0, None),
               ("最后我在确认一下，我现在交定金500", "c", 1, None)],
         note="老师问的不是「你什么时候能来」，是「目前有和家里人商量学习的事情不」。"
              "客户一口气交了底：明年六月才毕业、想先去南方打几个月工、花呗分期要还。"
              "再追一句「家里人是支持你做这一块的不」，客户说「他们除了吃喝嫖赌不支持，"
              "别的都让我随意」，紧接着自己补上唯一的顾虑「我妈最多顾虑一下健身教练是青春饭」——"
              "老师没绕，直接答：专业过硬、会员累积，越做越吃香，像医生一样。",
         point="「你自己的话，目前有和家里人商量学习的事情不？」这一问，问出来的不是「同意不同意」，"
               "是整张底牌：明年六月才毕业、想先去南方打几个月工、花呗有分期要还、体脂太高想先减下来。"
               "再追一句「家里人是支持你做这一块的不」，客户说「他们除了吃喝嫖赌不支持，别的都让我随意」——"
               "这句话听着像没问题，但下一句他自己把真顾虑交了出来：「我妈最多顾虑一下健身教练是青春饭」。"
               "老师没绕过去，直接答「专业过硬、会员累积，越做越吃香，像医生一样」。"
               "最后是他主动确认「现在交 500 定金，明年六月交全款 24800」。"),

    dict(no="18", src="pearrrr", case="阿裴·南京",
         deal="10-27 老师「可以进班级群啦」，已入班",
         head_note="<b>对照案例：阿裴·南京</b>（10-27 进班级群）"
                   "<br>客户说「回去商量」，老师把「跟谁商量、卡在哪」问出来了",
         judge="「我回去商量一下」不是结束语，是问「家里谁做主、卡在哪」的入口。",
         msgs=[("弟弟是已经辞职了不", "s", 0, None),
               ("目前就是待业加健身", "c", 0, None),
               ("到时候跟家里人商量商量不", "s", 1, None),
               ("我明天商量一下", "c", 0, None),
               ("也可以拉个群，我直接进行解答", "s", 1, None),
               ("有些时候，爸妈考虑的角度跟咱自己考虑的角度不一样", "s", 0, None),
               ("我妈也是支持的，但是费用他们不知道", "c", 1, None),
               ("咱爸妈是已经商量过了噻", "s", 0, None),
               ("商量过了", "c", 0, None)],
         note="客户说「我明天商量一下」，最常见的接法是「好的，商量好联系我」，"
              "这句就等于把单子放回去了。老师接的是跟家里人商量商量，"
              "再给个具体办法「也可以拉个群，我直接进行解答」，"
              "然后补一句爸妈考虑的角度不一样。客户当场交了实底。",
         point="「我明天商量一下」——大多数老师会回「好的，商量好联系我」，这句等于把单子放回客户手里。"
               "老师接的是「到时候跟家里人商量商量不」，还给了一个具体的办法「也可以拉个群，我直接进行解答」，"
               "再补一句「有些时候，爸妈考虑的角度跟咱自己考虑的角度不一样」。客户当场交了底："
               "「我妈也是支持的，但是费用他们不知道」。门槛不是「同不同意」，是「家里不知道要花多少钱」。"
               "第二天老师一句「咱爸妈是已经商量过了噻」，客户答「商量过了」，10-27 进班级群。"),

    dict(no="19", src="Karch", case="小帅·南京",
         deal="11-05 老师「可以进一下班级群咯」，已入班",
         head_note="<b>对照案例：小帅·南京</b>（11-05 进班级群）"
                   "<br>「父母要一起来看」——把家长来访变成可退可延期的预定",
         judge="父母愿意来，是最好的一次「把话说给掏钱的人听」；别只回一句「欢迎」。",
         msgs=[("我父母说想二十多号一起去看看", "c", 1, None),
               ("不过我建议你是可以先预定", "s", 0, None),
               ("提前定，如果感觉不合适，到校在提前来学校参观", "s", 1, None),
               ("其实10.28是最近能在年前毕业的", "s", 0, None),
               ("有点赶，就延期到11.11", "s", 0, None),
               ("但是父亲这边有点事情要处理", "c", 0, None),
               ("那我明后天给你答复", "c", 0, None)],
         note="客户说「我父母说想二十多号一起去看看」——这句话里既是门槛（家里要来人），"
              "也是机会（父母愿意来）。老师没说「欢迎来看」，而是把定金变成一个低风险动作："
              "不合适可退、可以延期改期。父亲临时有事，老师立刻给两条路。",
         point="「我父母说想二十多号一起去看看」——这句话里既是门槛，也是机会。老师没回「欢迎来看」，"
               "而是把定金变成一个低风险动作：「提前定，如果感觉不合适，到校提前来学校参观，"
               "不合适我们是可以退的定金」「可以延期改期」。老师还替他算了一笔："
               "「其实 10.28 是最近能在年前毕业的」，父亲有事就「有点赶，就延期到 11.11」。"
               "父母这一关从「要不要同意」变成「哪天来看」。"),
]


def locate(full, frag, who, used):
    """先找整句完全相等的，再退化成包含——「是的」「商量过了」这种短句要精确匹配。
    不按顺序推进：真实顺序和要点版的讲解顺序不一定一致，同一句也不许用两次。"""
    for i in range(len(full)):
        if i in used or full[i]["who"] != who:
            continue
        if full[i]["x"].strip() == frag:
            return i
    for i in range(len(full)):
        if i in used or full[i]["who"] != who:
            continue
        if frag in full[i]["x"]:
            return i
    return -1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()

    cfg = json.load(io.open(CFG, encoding="utf-8"))
    data = json.load(io.open(DATA, encoding="utf-8"))
    old = {c["no"]: c for c in cfg["cases"] if c["no"] in {g["no"] for g in G}}

    for g in G:
        full = load(g["src"])
        msgs, marks = [], []
        used = set()
        for frag, who, good, disp in g["msgs"]:
            i = locate(full, frag, who, used)
            if i < 0:
                raise SystemExit("组%s 找不到这一句：%s" % (g["no"], frag))
            used.add(i)
            m = full[i]
            raw = m["x"]
            txt = clean(disp if disp is not None else raw)
            item = {"who": m["who"], "t": m["t"][5:16], "x": txt}
            if good:
                item["good"] = True
            if disp is not None:            # 截断/改写过，定位要用原文
                item["raw"] = raw
            msgs.append(item)
            marks.append([i, 2 if good else 1])

        case = {
            "no": g["no"], "stage": 2, "kind": "stage",
            "default_article": "m3", "only_good": True,
            "head": "这组只放正例，没有配反例：② 动机与顾虑问到底的一个成交案例",
            "type": "动机与顾虑", "head_note": g["head_note"], "judge": g["judge"],
            "good": {
                "case": g["case"], "by": "招生老师", "deal": g["deal"],
                "msgs": msgs,
                "tags": [{"k": "2", "a": j + 1, "b": j + 1}
                         for j, m in enumerate(msgs) if m.get("good")],
                "notes": [{"k": "2", "n": "动机与顾虑", "t": g["note"],
                           "a": 1, "b": len(msgs)}],
                "point": g["point"],
            },
        }
        if g["no"] in old:
            cfg["cases"][cfg["cases"].index(old[g["no"]])] = case
        else:
            cfg["cases"].append(case)

        # 完整版一律整段原文，不跟着要点版的截断走
        rows = [["c" if m["who"] == "c" else "s", m["t"][5:16], clean(m["x"]), "文本"]
                for m in full]
        data.setdefault("good", {})[g["case"]] = {
            "n": len(rows), "m": rows,
            "marks": {g["no"]: marks},
        }
        print("组%s %-10s 要点版 %2d 句 / 完整版 %4d 条  标绿 %d"
              % (g["no"], g["case"], len(msgs), len(rows), sum(1 for _, mk in marks if mk == 2)))

    if a.dry:
        print("\n--dry，未写文件")
        return
    io.open(CFG, "w", encoding="utf-8", newline="\n").write(
        json.dumps(cfg, ensure_ascii=False, indent=1) + "\n")
    io.open(DATA, "w", encoding="utf-8", newline="\n").write(
        json.dumps(data, ensure_ascii=False, separators=(",", ":")))
    print("\n写出配置 %d 组 / 数据 %d 个案例" % (len(cfg["cases"]), len(data["good"])))


if __name__ == "__main__":
    main()
