# -*- coding: utf-8 -*-
"""把定级探需里「新增正例」的完整版补成整段会话，不再是节选。

之前 04/05/10–14 七组为了页面好看，只截了「要点那几句」附近的一段
（赵先生 43 条、于先生 39 条、昱先生 41 条、小薯条 27 条、体育生 29 条…），
点「完整版」看到的其实是 30–40 条，不是整段。这里改成：从源头拉整段。

  · 鲁班会话（tide_message_detail）—— 165 / 122 / 151 / 339 / 84 / 1082 条
  · 成交 xlsx（王先生·河南）—— 409 条，按**秒**排序（只按分钟排会把同分钟的话颠倒）

同时修两处历史问题：
  · 时间原来直接切 UTC 串，页面上比北京时间早 8 小时（赵先生 03:13 实为 11:13）；
  · 西藏客户的时间被切了两刀，只剩「 10:22」，连日期都没了。

要点版那 10 句不动，只更新：
  数据_定级探需完整记录.json  good[案例] = {n, m, marks}
  （marks 按新全文重算下标，配置里的 t 也顺手改成正确时间）

用法：
    python _状态/补全正例全文.py --dry
    python _状态/补全正例全文.py
"""
import argparse
import datetime as dt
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

import 姓名脱敏_完整版 as MASK      # noqa: E402
import 成交案例挑正例 as DEAL       # noqa: E402
import 鲁班取数 as LB               # noqa: E402

CFG = os.path.join(HERE, "配置与数据", "配置_定级探需对照.json")
DATA = os.path.join(HERE, "配置与数据", "数据_定级探需完整记录.json")

VOICE = re.compile(r"(\d+)''\s*转文字")

# 案例 → 源头。鲁班的 key 是 conversation_key（会话整段，不按批次截）
SRC = {
    "王先生·河南": {"src": "xlsx", "key": "老井盖了"},
    "西藏客户": {"src": "luban", "key": "cd2bfd6a8f68f9e2c438ccb885c84e41"},
    "赵先生·郑州": {"src": "luban", "key": "7e5b2ee0f41578c392fa0607227b6cdf"},
    "于先生·江门": {"src": "luban", "key": "c5a78a4f9580dc367a36690acd7670c9"},
    "昱先生·浏阳": {"src": "luban", "key": "07811600f6bf54a06948f712e1e5f967"},
    "小薯条": {"src": "luban", "key": "fabe9e2682edde15738382554f28b53f"},
    "体育生": {"src": "luban", "key": "873a35677619999f0820bd260a412cf7"},
}


def norm(s):
    return re.sub(r"[（）()·\s]", "", str(s or ""))


def local_time(v):
    """库内 UTC → 北京时间。原来直接切串，页面上早 8 小时。"""
    try:
        d = dt.datetime.fromisoformat((v or "").replace("Z", "+00:00"))
        return (d + dt.timedelta(hours=8)).strftime("%m-%d %H:%M")
    except Exception:
        return (v or "")[5:16].replace("T", " ")


def load_luban(key):
    rows = LB.q("tide_message_detail", {"conversation_key": "eq." + key,
                                        "select": "sender_role,message_at,message_text,message_type",
                                        "order": "message_at.asc"})
    out = []
    for m in rows:
        txt = VOICE.sub(lambda x: "〔语音 %s 秒〕" % x.group(1), m.get("message_text") or "")
        txt = txt.strip()
        if not txt:
            continue
        out.append(["s" if m.get("sender_role") == "员工" else "c",
                    local_time(m.get("message_at")),
                    MASK.mask(txt),
                    m.get("message_type") or "文本"])
    return out


def load_xlsx(key):
    for d in DEAL.DIRS:
        for p in sorted(glob.glob(os.path.join(d, "*.xlsx"))):
            c = DEAL.load(p)
            if c and key in c["cust"]:
                # DEAL.load 只按分钟排，同一分钟里导出顺序是新→旧，会颠倒；
                # 这里重读一次按秒排（源表有秒）
                import openpyxl
                wb = openpyxl.load_workbook(p, read_only=True, data_only=True)
                ws = wb[wb.sheetnames[0]]
                rows = list(ws.iter_rows(values_only=True))
                head = rows[0]
                ci = {n: head.index(n) for n in ("发送人身份", "会话内容", "发送时间")}
                tmp = []
                for r in rows[1:]:
                    if not r[ci["会话内容"]] or not r[ci["发送时间"]]:
                        continue
                    tmp.append((str(r[ci["发送时间"]]),
                                "s" if str(r[ci["发送人身份"]] or "").strip() == "员工" else "c",
                                str(r[ci["会话内容"]]).strip()))
                tmp.sort(key=lambda x: x[0])
                out = []
                for ts, who, txt in tmp:
                    out.append([who, ts[5:16], MASK.mask(VOICE.sub(
                        lambda x: "〔语音 %s 秒〕" % x.group(1), txt)), "文本"])
                return out
    raise SystemExit("成交目录里没有 %s" % key)


def hits(full, src_msgs):
    """每条要点句在整段里的下标。先往后找，找不到再全局找（同句重复时取未用过的那条）。"""
    out, p, used = [], 0, set()
    for src in src_msgs:
        role = "c" if src.get("who") == "c" else "s"
        want = norm(src.get("raw") or src.get("x"))
        hit = None
        for i in range(p, len(full)):
            if i not in used and full[i][0] == role and norm(full[i][2]) == want:
                hit = i
                break
        if hit is None:
            for i in range(len(full)):
                if i not in used and full[i][0] == role and norm(full[i][2]) == want:
                    hit = i
                    break
        if hit is None:                        # 允许「要点句是原文的一句」这种包含关系
            for i in range(len(full)):
                if i not in used and full[i][0] == role and want and want in norm(full[i][2]):
                    hit = i
                    break
        out.append(hit)
        if hit is not None:
            used.add(hit)
            p = hit + 1
    return out


def reorder(c, idx):
    """要点版那几句按真实说话顺序排。
    导出/摘句时顺序会乱（「178 80」排到了「断断续续」后面、「不读了」排到「那是在工作了」后面），
    排完把 tags 的句号与 notes 的区间一起跟着挪，否则 chip 会挂到别人头上。"""
    msgs = c["good"]["msgs"]
    if any(i is None for i in idx):
        return idx, []
    order = sorted(range(len(msgs)), key=lambda i: idx[i])
    if order == list(range(len(msgs))):
        return idx, []
    newpos = {old: new for new, old in enumerate(order)}
    c["good"]["msgs"] = [msgs[i] for i in order]
    for t in c["good"].get("tags") or []:
        a, b = int(t.get("a", 0) or 0), int(t.get("b", 0) or 0)
        if 1 <= a <= len(msgs) and 1 <= b <= len(msgs):
            t["a"], t["b"] = newpos[a - 1] + 1, newpos[b - 1] + 1
    for nt in c["good"].get("notes") or []:
        a, b = int(nt.get("a", 0) or 0), int(nt.get("b", 0) or 0)
        if 1 <= a <= len(msgs) and 1 <= b <= len(msgs):
            seg = [newpos[i] for i in range(a - 1, b)]
            nt["a"], nt["b"] = min(seg) + 1, max(seg) + 1
    return [idx[i] for i in order], [msgs[o]["x"][:18] for o in order]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()

    cfg = json.load(io.open(CFG, encoding="utf-8"))
    data = json.load(io.open(DATA, encoding="utf-8"))
    by_label = {}
    for c in cfg["cases"]:
        by_label.setdefault(c["good"]["case"], []).append(c)

    total_old = total_new = 0
    for lab, sp in SRC.items():
        if lab not in by_label:
            print("跳过 %s：配置里没有这组" % lab)
            continue
        full = load_luban(sp["key"]) if sp["src"] == "luban" else load_xlsx(sp["key"])
        old = (data.get("good") or {}).get(lab, {})
        n_old = old.get("n", 0)
        total_old += n_old
        total_new += len(full)

        marks, miss, moves = {}, [], []
        for c in by_label[lab]:
            idx = hits(full, c["good"]["msgs"])
            before = [c["good"]["msgs"][i]["x"][:12] for i in range(len(idx))]
            idx, _after = reorder(c, idx)
            if before != [c["good"]["msgs"][i]["x"][:12] for i in range(len(idx))]:
                moves.append(c.get("no"))
            for i, src in enumerate(c["good"]["msgs"]):
                if idx[i] is None:
                    miss.append((src.get("x") or "")[:24])
                else:
                    src["t"] = full[idx[i]][1]          # 顺手把 UTC/残缺的时间改正
            marks[c.get("no")] = [[idx[i], 2 if m.get("good") else 1]
                                  for i, m in enumerate(c["good"]["msgs"]) if idx[i] is not None]

        data["good"][lab] = {"n": len(full), "m": full, "marks": marks}
        flag = "" if not miss else "  ← %d 句没定位到：%s" % (len(miss), "；".join(miss))
        if moves:
            flag += "  ← 组%s 要点版按真实顺序重排" % "、".join(moves)
        print("%-10s %4d → %4d 条  标出 %s%s"
              % (lab, n_old, len(full),
                 "/".join(str(len(v)) for v in marks.values()), flag))

    print("\n合计 %d → %d 条" % (total_old, total_new))
    if a.dry:
        print("dry：不写文件")
        return
    io.open(CFG, "w", encoding="utf-8", newline="\n").write(
        json.dumps(cfg, ensure_ascii=False, indent=2) + "\n")
    s = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    io.open(DATA, "w", encoding="utf-8", newline="\n").write(s)
    print("写入 配置_定级探需对照.json / 数据_定级探需完整记录.json（%.0f KB）"
          % (len(s.encode("utf-8")) / 1024.0))


if __name__ == "__main__":
    main()
