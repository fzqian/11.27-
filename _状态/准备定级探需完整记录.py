# -*- coding: utf-8 -*-
"""给《定级探需》对照卡准备「完整版」数据 —— 老师要能逐句溯源。

左（当时这么说）= 鲁班接口按 conversation_key 拉的整段原文（页面上没有这段）；
右（做对的样子）= 《配置_定级探需.json》里该案例的原文（与页面上方卡片同源）。

产出：配置与数据/数据_定级探需完整记录.json

用法：
    python _状态/准备定级探需完整记录.py            # 有缓存用缓存
    python _状态/准备定级探需完整记录.py --refresh   # 强制重取
"""
import argparse
import datetime as dt
import io
import json
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "工具"))
sys.path.insert(0, os.path.join(HERE, "_状态"))
sys.stdout.reconfigure(encoding="utf-8")

import 鲁班取数 as LB      # noqa: E402
import 鲁班对照取数 as R   # noqa: E402
import 姓名脱敏_完整版 as MASK  # noqa: E402

OUT = os.path.join(HERE, "配置与数据", "数据_定级探需完整记录.json")
CFG = os.path.join(HERE, "配置与数据", "配置_定级探需对照.json")
VCFG = os.path.join(HERE, "配置与数据", "配置_定级探需.json")

VOICE = re.compile(r"(\d+)''\s*转文字")


def norm(s):
    return re.sub(r"[（）()·\s]", "", str(s or ""))


def variants(text):
    """同一条消息在库里有几种写法：
    纯文本 / 「“客户：xxx” ------ 老师的话」（引用回复）/ 「撤回的消息 xxx」。"""
    out = []
    t = str(text or "")
    cands = [t]
    if "------" in t:
        cands.append(t.split("------", 1)[1])
    for c in list(cands):
        cands.append(c.replace("撤回的消息", ""))
    for c in cands:
        n = norm(c)
        if n and n not in out:
            out.append(n)
    return out


def same(role, text, want):
    return want in variants(text)


def cn_time(v):
    """库内是 UTC，页面给老师看的是本地时间，+8。"""
    try:
        d = dt.datetime.fromisoformat((v or "").replace("Z", "+00:00"))
        return (d + dt.timedelta(hours=8)).strftime("%m-%d %H:%M")
    except Exception:
        return (v or "")[5:16].replace("T", " ")


def build_bad(cfg):
    rows = LB.evidence("Q_S2", level="A,B")
    idx = {str((r.get("detail") or {}).get("crm_clue_id")): r for r in rows}
    # 有的反例不在 S2 里（比如「承诺学费全额退返」落在异议处理），
    # 只按 Q_S2 取会整段拉空 —— 全量再兜一遍，已有键不覆盖。
    for r in LB.evidence():
        k = str((r.get("detail") or {}).get("crm_clue_id"))
        idx.setdefault(k, r)
    out = {}
    for c in cfg["cases"]:
        if not c.get("id"):          # 只放正例的组（10–14 里没配反例的）没有线索号
            continue
        r = idx.get(c["id"])
        if not r:
            print("  跳过 %s：库里找不到这条线索" % c["id"])
            continue
        items = []
        for m in R.conv(r["conversation_key"]):
            txt = VOICE.sub(lambda x: "〔语音 %s 秒〕" % x.group(1), m.get("message_text") or "")
            items.append([
                "c" if m.get("sender_role") != "员工" else "s",
                cn_time(m.get("message_at")),
                txt,
                m.get("message_type") or "文本",
            ])
        marks, p = [], 0
        for src in c["bad"]["msgs"]:
            role = "c" if src.get("who") == "c" else "s"
            want = norm(src.get("raw") or src.get("x"))
            hit = -1
            for i in range(p, len(items)):
                if items[i][0] == role and same(role, items[i][2], want):
                    hit = i
                    break
            if hit < 0:
                for i in range(len(items)):
                    if (items[i][0] == role and same(role, items[i][2], want)
                            and not any(x[0] == i for x in marks)):
                        hit = i
                        break
            if hit >= 0:
                marks.append([hit, 2 if src.get("bad") else 1])
                p = hit + 1
            else:
                print("  ! %s 组%s 这句在原文里没定位到：%s" % (c["id"], c["no"], want[:24]))
        # 姓名脱敏放在定位之后：marks 是按原文算的位置，换字不影响下标
        for it in items:
            if it[0] != "band":
                it[2] = MASK.mask(it[2])
        out[c["id"]] = {"no": c.get("no"), "teacher": c.get("teacher"),
                        "customer": c.get("customer"), "n": len(items),
                        "m": items, "marks": marks}
    return out


def build_good(cfg, vcfg, prev=None):
    by_label = {cs["customer"]["label"]: cs for cs in vcfg["cases"]}
    out = {}
    for lab in dict.fromkeys(c["good"]["case"] for c in cfg["cases"]):
        cs = by_label.get(lab)
        if not cs:
            # 不在这页卡片上的正例（王先生·河南、西藏客户）：完整版数据由
            # `_状态/补右栏案例.py` 写，这里原样保留，别把人家删了
            if prev and lab in (prev.get("good") or {}):
                out[lab] = prev["good"][lab]
                print("  保留案例 %s：来自补右栏案例.py" % lab)
            else:
                print("  跳过案例 %s：配置_定级探需 里没有" % lab)
            continue
        items = []
        for it in cs["items"]:
            if it.get("t") == "band":
                # 要点并入：门槛（原来的 ③）算 ② 的一半，号也一起并过去
                bk = it.get("k")
                if str(bk) == "3":
                    bk = 2
                bt = it.get("x") or ""
                bcirc = {1: "①", 2: "②"}.get(bk) if isinstance(bk, int) else None
                # 完整版里这条要点条不带圈号，读者看不出属于哪一项 —— 补上，和要点版一致
                if bcirc and not bt.startswith(bcirc):
                    bt = bcirc + " " + bt
                items.append(["band", bk, bt, "band"])
            elif it.get("t") == "msg":
                items.append(["c" if it.get("who") == "c" else "s",
                              it.get("t2") or it.get("tm") or "", it.get("x") or "", "文本"])
        marks = {}
        for c in cfg["cases"]:
            if c["good"]["case"] != lab:
                continue
            got, p = [], 0
            for src in c["good"]["msgs"]:
                role = "c" if src.get("who") == "c" else "s"
                want = norm(src.get("raw") or src.get("x"))
                hit = -1
                for i in range(p, len(items)):
                    if items[i][0] == role and same(role, items[i][2], want):
                        hit = i
                        break
                if hit < 0:
                    for i in range(len(items)):
                        if (items[i][0] == role and same(role, items[i][2], want)
                                and not any(x[0] == i for x in got)):
                            hit = i
                            break
                if hit >= 0:
                    got.append([hit, 2 if src.get("good") else 1])
                    p = hit + 1
            marks[c.get("no")] = got
        out[lab] = {"n": sum(1 for i in items if i[0] != "band"), "m": items, "marks": marks}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    a = ap.parse_args()

    cfg = json.load(io.open(CFG, encoding="utf-8"))
    vcfg = json.load(io.open(VCFG, encoding="utf-8"))
    if a.refresh:
        for f in os.listdir(R.CACHE) if os.path.isdir(R.CACHE) else []:
            os.remove(os.path.join(R.CACHE, f))
        print("已清缓存")

    prev = None
    if os.path.exists(OUT):
        try:
            prev = json.load(io.open(OUT, encoding="utf-8"))
        except Exception:
            prev = None
    bad = build_bad(cfg)
    good = build_good(cfg, vcfg, prev)
    data = {"built": time.strftime("%Y-%m-%d %H:%M"), "bad": bad, "good": good}
    s = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    io.open(OUT, "w", encoding="utf-8", newline="\n").write(s)

    print("\n写出 %s（%.1f KB）" % (os.path.basename(OUT), len(s.encode("utf-8")) / 1024))
    for c in cfg["cases"]:
        if not c.get("id"):
            continue
        d = bad.get(c["id"], {})
        need = len(c["bad"]["msgs"])
        hit = len(d.get("marks") or [])
        print("  %s 线索%-7s 全文%3d条 标出%2d/%2d%s"
              % (c["no"], c["id"], d.get("n", 0), hit, need,
                 "" if hit == need else "  ← 有句子没定位到"))
    for lab, d in good.items():
        for no, mk in (d.get("marks") or {}).items():
            need = sum(len(c["good"]["msgs"]) for c in cfg["cases"]
                       if c["good"]["case"] == lab and c.get("no") == no)
            print("  %-10s 组%s 原文%3d条 标出%2d/%2d%s"
                  % (lab, no, d["n"], len(mk), need, "" if len(mk) == need else "  ← 检查"))


if __name__ == "__main__":
    main()
