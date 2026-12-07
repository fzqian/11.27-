# -*- coding: utf-8 -*-
"""给定级探需的对照右栏补两个新正例（不动页面那张卡，只动右栏数据）。

数据两处要同步：
  `配置_定级探需对照.json`  cases[no].good  → 要点版那几句
  `数据_定级探需完整记录.json` good[lab]    → 完整版整段 + 每段高亮位置

用法：python _状态/补右栏案例.py [--dry]
"""
import argparse
import glob
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "_状态"))
sys.path.insert(0, os.path.join(HERE, "工具"))
sys.stdout.reconfigure(encoding="utf-8")

import 成交案例挑正例 as DEAL     # noqa: E402
import 姓名脱敏_完整版 as MASK     # noqa: E402
import 鲁班取数 as LB             # noqa: E402

CFG = os.path.join(HERE, "配置与数据", "配置_定级探需对照.json")
DATA = os.path.join(HERE, "配置与数据", "数据_定级探需完整记录.json")

SKIP = re.compile(r"^\s*(\[图片\]|\[表情\]|\[视频\]|\[语音\]|\[动画表情\]|\[文件\]|\[暂不支持的消息\]|\[链接\]|\[位置\]|\[小程序\]|撤回的消息)\s*$")

# 组号 → 案例、数据来源、取哪一段、要点版取哪几句
# picks 里第三项 = "c"/"s" 限定谁说的；第四项 = 是否标成「对照句」
SPEC = {
    "04": {
        "label": "王先生·河南",
        "deal": "11-12 客户报姓名电话、老师「扫码支付截图给我噢」，次日发入学须知",
        "xlsx": "老井盖了",
        "span": ("我想咨询一下咱们那边的收费", "在河南呢"),
        # 导出按秒排序，「长沙吧」「在河南呢」跑到了问句前面，挪回来
        "move": [("河南 你想去哪个校区", "无业游民"),
                 ("长沙吧", "河南 你想去哪个校区")],
        "picks": [
            ("你是想考证做教练还是提升自己的训练水平呀", None, False),
            ("考证吧其实我也没想好", "c", False),
            ("身高体重多少呀", None, True),
            ("断断续续的吧有几年了", "c", False),
            ("178 80", "c", False),
            ("那是在工作了是吧", None, False),
            ("不读了", "c", False),
            ("无业游民", "c", False),
            ("你想去哪个校区", None, False),
            ("长沙吧", "c", False),
        ],
        "note": "客户每句都只有几个字：考证但没想好、断断续续几年、不读了·无业游民。"
                "老师没因为答得短就跳过，一句接一句问到 178、80 这样的数字，"
                "四项（目的、训练经历、职业状态、想去的校区）全落在客户嘴里",
    },
    "05": {
        "label": "西藏客户",
        "deal": "11-15 当天成交：老师发入学必看，客户按模板报身高体重与到校时间",
        "key": "cd2bfd6a8f68f9e2c438ccb885c84e41",
        "span": ("请问咱是单纯自我提升还是有打算做教练呀", "练了差不多有三年多"),
        "picks": [
            ("请问咱是单纯自我提升还是有打算做教练呀", None, True),
            ("做教练", "c", False),
            ("我想在西藏当教练", "c", False),
            ("我刚毕业", "c", False),
            ("弟弟之前练了多久啦", None, False),
            ("练了差不多有三年多", "c", False),
        ],
        "note": "老师只问了两句——「自我提升还是做教练」「之前练了多久」——剩下的客户自己说了："
                "刚毕业、大学里除了练没太多了解、练了三年多。四问不是审出来的，问对两句就会自己长出来",
    },
}


def load_xlsx(key):
    for d in DEAL.DIRS:
        for p in sorted(glob.glob(os.path.join(d, "*.xlsx"))):
            c = DEAL.load(p)
            if c and key in c["cust"]:
                return c["msgs"]
    raise SystemExit("成交目录里没有 %s" % key)


def load_luban(key):
    rows = LB.q("tide_message_detail", {"conversation_key": "eq." + key,
                                        "select": "sender_role,message_at,message_text",
                                        "order": "message_at.asc"})
    out = []
    for m in rows:
        out.append({"who": "s" if m.get("sender_role") == "员工" else "c",
                    "t": (m.get("message_at") or "").replace("T", " ")[5:16],
                    "x": (m.get("message_text") or "").strip()})
    return out


def find(msgs, frag, start=0):
    for i in range(start, len(msgs)):
        if frag in (msgs[i].get("x") or ""):
            return i
    return -1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()

    cfg = json.load(io.open(CFG, encoding="utf-8"))
    data = json.load(io.open(DATA, encoding="utf-8"))
    by_no = {c["no"]: c for c in cfg["cases"]}

    for no, sp in SPEC.items():
        msgs = load_luban(sp["key"]) if sp.get("key") else load_xlsx(sp["xlsx"])
        s = find(msgs, sp["span"][0])
        e = find(msgs, sp["span"][1], s)
        if s < 0 or e < 0:
            raise SystemExit("组%s 定位失败：%s" % (no, sp["label"]))
        seg = []
        for m in msgs[s:e + 1]:
            t = (m.get("x") or "").strip()
            if not t or SKIP.match(t) or t.startswith("http"):
                continue
            seg.append({"who": m["who"], "t": (m.get("t") or "")[5:16].replace("T", " "),
                        "x": MASK.mask(t)})
        for frag, after in sp.get("move", []):
            j = next((x for x, m in enumerate(seg) if frag in m["x"]), -1)
            k = next((x for x, m in enumerate(seg) if after in m["x"]), -1)
            if j < 0 or k < 0:
                raise SystemExit("组%s move 失败：%s" % (no, frag))
            seg.insert(k + 1, seg.pop(j))
        print("组%s %s：%d → %d，取 %d 条" % (no, sp["label"], s, e, len(seg)))

        # 要点版取句
        msgs_out, marks, used = [], [], set()
        for frag, who, star in sp["picks"]:
            hit = -1
            for j, m in enumerate(seg):
                if j in used or (who and m["who"] != who):
                    continue
                if frag in m["x"]:
                    hit = j
                    break
            if hit < 0:
                raise SystemExit("组%s「%s」在段里找不到" % (no, frag))
            used.add(hit)
            msgs_out.append({"who": seg[hit]["who"], "t": seg[hit]["t"], "x": seg[hit]["x"],
                             **({"good": True} if star else {})})
            marks.append([hit, 2 if star else 1])

        print("   要点版 %d 句，标绿 %s" % (len(msgs_out), [m["x"][:10] for m in msgs_out if m.get("good")]))
        for m in msgs_out:
            print("     %s %s" % ("师" if m["who"] == "s" else "客", m["x"][:46]))

        c = by_no[no]
        c["good"] = {"case": sp["label"], "by": "招生老师", "deal": sp["deal"],
                     "msgs": msgs_out}
        data["good"][sp["label"]] = {
            "n": len(seg),
            "m": [[m["who"], m["t"], m["x"], "文本"] for m in seg],
            "marks": {no: marks},
        }
        # 组卡 chip 与批注
        st = str(c.get("stage") or 1)
        st_name = (cfg.get("tags_def") or {}).get(st, ["4 问"])[0]
        c["good"]["tags"] = [{"k": st, "a": i + 1, "b": i + 1}
                             for i, m in enumerate(msgs_out) if m["who"] == "s"]
        c["good"]["notes"] = [{"k": st, "n": st_name, "t": sp["note"],
                               "a": 1, "b": len(msgs_out)}]
        print()

    if a.dry:
        print("dry：不写文件")
        return
    io.open(CFG, "w", encoding="utf-8", newline="\n").write(
        json.dumps(cfg, ensure_ascii=False, indent=2) + "\n")
    io.open(DATA, "w", encoding="utf-8", newline="\n").write(
        json.dumps(data, ensure_ascii=False, separators=(",", ":")))
    print("写入 %s / %s" % (os.path.basename(CFG), os.path.basename(DATA)))


if __name__ == "__main__":
    main()
