# -*- coding: utf-8 -*-
"""给《方案报价》对照卡准备「完整版」数据 —— 老师要能逐句溯源。

左（当时这么说）＝ 鲁班接口按 conversation_key 拉的整段原文；
右（做对的样子）＝ 桌面成交案例 xlsx 的整段原文（已核过成交）。

产出：配置与数据/数据_方案报价完整记录.json
用法：
    python _状态/准备方案报价完整记录.py
    python _状态/准备方案报价完整记录.py --refresh   # 清鲁班缓存重取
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

import 鲁班取数 as LB          # noqa: E402
import 鲁班对照取数 as R       # noqa: E402
import 成交案例挑正例 as DEAL  # noqa: E402
import 姓名脱敏_完整版 as MASK  # noqa: E402

OUT = os.path.join(HERE, "配置与数据", "数据_方案报价完整记录.json")
CFG = os.path.join(HERE, "配置与数据", "配置_方案报价对照.json")

VOICE = re.compile(r"(\d+)''\s*转文字")
QUOTE = re.compile(r'^[“"]([^”"\n]{1,80})[：:]')


def deref(txt, who):
    """引用回复的长昵称前缀 → 客户／老师（姓名表覆盖不到三四十字的组合）。"""
    t = txt
    if QUOTE.match(t):
        t = QUOTE.sub('“客户：' if who == "s" else '“老师：', t, count=1)
    # 引用回复里的 ------ 是库内的分隔符，页面上换成箭头，别让老师看到技术符号。
    # 前缀里的换行也去掉，否则一行字被拆成三行（"客户：/ 正文 / ↪ 回答"）。
    t = t.replace("\u201c\u5ba2\u6237\uff1a\n", "\u201c\u5ba2\u6237\uff1a").replace("\u201c\u8001\u5e08\uff1a\n", "\u201c\u8001\u5e08\uff1a")
    return re.sub(r"\s*-{4,}\s*", " \u21aa ", t)


def norm(s):
    return re.sub(r"[（）()·\s]", "", str(s or ""))


def variants(text):
    out, t = [], str(text or "")
    for c in [t] + ([t.split("------", 1)[1]] if "------" in t else []):
        c = c.replace("撤回的消息", "")
        n = norm(c)
        if n and n not in out:
            out.append(n)
    return out


def same(text, want):
    return want in variants(text)


def cn_time(v):
    try:
        d = dt.datetime.fromisoformat((v or "").replace("Z", "+00:00"))
        return (d + dt.timedelta(hours=8)).strftime("%m-%d %H:%M")
    except Exception:
        return (v or "")[5:16].replace("T", " ")


def mark(items, msgs, flag_key):
    """把配置里挑出来的那几句，在整段原文里定位 → [[下标, 1/2]]。"""
    marks, p = [], 0
    for src in msgs:
        role = "c" if src.get("who") == "c" else "s"
        want = norm(src.get("raw") or src.get("x"))
        hit = -1
        for i in range(p, len(items)):
            if items[i][0] == role and same(items[i][2], want):
                hit = i
                break
        if hit < 0:
            for i in range(len(items)):
                if (items[i][0] == role and same(items[i][2], want)
                        and not any(x[0] == i for x in marks)):
                    hit = i
                    break
        if hit >= 0:
            marks.append([hit, 2 if src.get(flag_key) else 1])
            p = hit + 1
        else:
            print("  ! 这句没定位到：%s" % want[:26])
    return marks


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    a = ap.parse_args()

    cfg = json.load(io.open(CFG, encoding="utf-8"))
    if a.refresh and os.path.isdir(R.CACHE):
        for f in os.listdir(R.CACHE):
            os.remove(os.path.join(R.CACHE, f))
        print("已清缓存")

    # ---------- 左：本期未达标（鲁班）
    rows = LB.evidence("Q_S4", level="A")
    idx = {str((r.get("detail") or {}).get("crm_clue_id")): r for r in rows}
    bad = {}
    for c in cfg["cases"]:
        r = idx.get(c["id"])
        if not r:
            print("  跳过 %s：库里找不到这条线索" % c["id"])
            continue
        items = []
        for m in R.conv(r["conversation_key"]):
            txt = VOICE.sub(lambda x: "〔语音 %s 秒〕" % x.group(1), m.get("message_text") or "")
            items.append(["c" if m.get("sender_role") != "员工" else "s",
                          cn_time(m.get("message_at")), txt, m.get("message_type") or "文本"])
        marks = mark(items, c["bad"]["msgs"], "bad")
        for it in items:
            if it[0] != "band":
                it[2] = MASK.mask(deref(it[2], it[0]))
        bad[c["id"]] = {"no": c.get("no"), "teacher": c.get("teacher"),
                        "customer": c.get("customer"), "n": len(items),
                        "m": items, "marks": marks}

    # ---------- 右：已成交正例（桌面 xlsx）
    want = {}
    for c in cfg["cases"]:
        want.setdefault(c["good"]["from"], []).append(c)
    files = {}
    import glob
    for d in DEAL.DIRS:
        for p in sorted(glob.glob(os.path.join(d, "*.xlsx"))):
            c = DEAL.load(p)
            if c and c["msgs"]:
                files.setdefault(c["cust"], c)
    good = {}
    for who, cs in want.items():
        src = next((v for k, v in files.items() if who in k), None)
        if not src:
            print("  跳过正例 %s：成交库找不到" % who)
            continue
        items = []
        for m in src["msgs"]:
            items.append(["c" if m["who"] == "c" else "s",
                          cn_time(m.get("t")), m.get("x") or "", "文本"])
        per = {}
        for c in cs:
            per[c["no"]] = mark(items, c["good"]["msgs"], "good")
        for it in items:
            it[2] = MASK.mask(deref(it[2], it[0]))
        good[cs[0]["good"]["case"]] = {
            "n": len(items), "m": items, "marks": per,
            "teacher": src["staff"].replace("体德智训-", ""), "customer": src["cust"],
        }

    data = {"built": time.strftime("%Y-%m-%d %H:%M"), "bad": bad, "good": good}
    s = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    if os.path.exists(OUT):
        import shutil
        shutil.copy2(OUT, OUT + ".bak")
    io.open(OUT, "w", encoding="utf-8", newline="\n").write(s)
    print("\n写出 %s（%.1f KB）" % (os.path.basename(OUT), len(s.encode("utf-8")) / 1024))
    for c in cfg["cases"]:
        d = bad.get(c["id"], {})
        need, hit = len(c["bad"]["msgs"]), len(d.get("marks") or [])
        print("  左 %s 线索%-7s 全文%3d条 标出%2d/%2d%s"
              % (c["no"], c["id"], d.get("n", 0), hit, need, "" if hit == need else "  ← 不齐"))
    for lab, d in good.items():
        for no, mk in d["marks"].items():
            need = len(next(c for c in cfg["cases"] if c["no"] == no)["good"]["msgs"])
            print("  右 %-12s 组%s 全文%3d条 标出%2d/%2d%s"
                  % (lab, no, d["n"], len(mk), need, "" if len(mk) == need else "  ← 不齐"))


if __name__ == "__main__":
    main()
