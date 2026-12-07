# -*- coding: utf-8 -*-
"""给《正反对照》每一组准备「完整聊天记录」，供页面上的抽屉展开用。

两个来源，故意不同：
  左（当时这么说）  = 鲁班接口按 conversation_key 拉的全量原文 —— 页面上没有这段，
                       必须从库里取，才能证明对照卡没断章取义；
  右（做对的样子）  = 《配置_价值传递.json》里该案例的原文 —— 和页面上方那张卡
                       完全一致，客户点开不会看到两份不一样的「原文」。

（成交案例的原始会话在库里查不到：按真名 / 昵称反查均 0 命中，
  这批数据只覆盖质检抽样到的会话，所以右侧只能取配置。）

产出：数据_完整记录.json（内联进页面，点击时才渲染，不占首屏）

用法：
    python 准备完整记录.py            # 有缓存就用缓存，不联网
    python 准备完整记录.py --refresh  # 强制重新取数
"""
import argparse
import io
import json
import os
import re
import time

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "配置与数据", "数据_完整记录.json")
XCFG = os.path.join(HERE, "配置与数据", "配置_正反对照.json")
VCFG = os.path.join(HERE, "配置与数据", "配置_价值传递.json")

VOICE = re.compile(r"(\d+)''\s*转文字")


def norm(s):
    """比对用：去掉微信引用前缀里的空格差异。"""
    return re.sub(r"\s+", "", str(s or ""))


def load_types():
    """按 message_type 决定气泡样式。"""
    MEDIA = {"图片", "表情", "文件", "链接", "语音", "视频", "聊天记录", "14", "28"}
    return MEDIA


def fetch_leads(cfg, rows, lb):
    """16 组反例 → 全量会话。"""
    idx = {}
    for r in rows:
        idx.setdefault(str((r.get("detail") or {}).get("crm_clue_id")), r)
    out = {}
    for c in cfg["cases"]:
        r = idx.get(c["id"])
        if not r:
            print("  跳过 %s：库里找不到这条线索" % c["id"])
            continue
        ms = lb.q("tide_message_detail", {
            "conversation_key": "eq." + r["conversation_key"],
            "order": "message_at.asc",
            "select": "sender_role,message_at,message_text,message_type",
        })
        items = []
        for m in ms:
            txt = m.get("message_text") or ""
            txt = VOICE.sub(lambda x: "〔语音 %s 秒〕" % x.group(1), txt)
            items.append([
                "c" if m.get("sender_role") == "客户" else "s",
                (m.get("message_at") or "")[5:16].replace("T", " "),
                txt,
                m.get("message_type") or "文本",
            ])
        # 对照卡用到的那几句：按角色 + 文本顺序匹配，记下位置，不写进 items
        # （同一段会话会被多组引用，标记必须按组存，否则点开 01 会看到 08 的句子）
        marks = []
        p = 0
        for src in c["bad"]["msgs"]:
            role = "c" if src.get("who") == "c" else "s"
            want = norm(src.get("x"))
            find_at = -1
            for i in range(p, len(items)):
                if items[i][0] == role and norm(items[i][2]) == want:
                    find_at = i
                    break
            if find_at < 0:
                # 退一步：全表找第一个未标记的
                for i in range(len(items)):
                    if items[i][0] == role and norm(items[i][2]) == want:
                        if not any(x[0] == i for x in marks):
                            find_at = i
                            break
            if find_at >= 0:
                marks.append([find_at, 2 if src.get("bad") else 1])
                p = find_at + 1
        out[c["id"]] = {
            "no": c.get("no"),
            "teacher": c.get("teacher"),
            "customer": c.get("customer"),
            "n": len(items),
            "m": items,
            "marks": marks,
        }
    return out


def build_good(cfg, vcfg):
    """两个成交案例 → 配置里的原文（与页面上的卡片同源）。"""
    by_label = {}
    for cs in vcfg["cases"]:
        lab = cs["customer"]["label"]
        by_label[lab] = cs
        by_label[lab.replace("（", "·").replace("）", "")] = cs
    out = {}
    for case in sorted({c["good"]["case"] for c in cfg["cases"]}):
        cs = by_label.get(case)
        if not cs:
            print("  跳过案例 %s：配置_价值传递 里没有" % case)
            continue
        items = []
        for it in cs["items"]:
            if it.get("t") == "band":
                items.append(["band", it.get("k") or "", it.get("x") or "", "band"])
            elif it.get("t") == "msg":
                items.append([
                    "c" if it.get("who") == "c" else "s",
                    it.get("t2") or it.get("tm") or "",
                    it.get("x") or "",
                    "文本",
                ])
        # 同一案例被多组引用，标记按组存：{组号: [[位置, 强弱], ...]}
        marks = {}
        for c in cfg["cases"]:
            if c["good"]["case"] != case:
                continue
            got = []
            p = 0
            for src in c["good"]["msgs"]:
                role = "c" if src.get("who") == "c" else "s"
                want = norm(src.get("x"))
                hit = -1
                for i in range(p, len(items)):
                    if items[i][0] == role and norm(items[i][2]) == want:
                        hit = i
                        break
                if hit < 0:
                    # 配置里的句子不一定按原文顺序排，回头找第一个没标过的
                    for i in range(len(items)):
                        if (items[i][0] == role and norm(items[i][2]) == want
                                and not any(x[0] == i for x in got)):
                            hit = i
                            break
                if hit >= 0:
                    got.append([hit, 2 if src.get("good") else 1])
                    p = hit + 1
            marks[c.get("no")] = got
        out[case] = {
            "n": sum(1 for i in items if i[0] != "band"),
            "m": items,
            "marks": marks,
        }
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    a = ap.parse_args()

    cfg = json.load(io.open(XCFG, encoding="utf-8"))
    vcfg = json.load(io.open(VCFG, encoding="utf-8"))

    if os.path.exists(OUT) and not a.refresh:
        d = json.load(io.open(OUT, encoding="utf-8"))
        ok = (set(d.get("bad", {})) == set(c["id"] for c in cfg["cases"]))
        if ok:
            print("已有缓存 %s（%d 组 + %d 案例），要重取加 --refresh"
                  % (os.path.basename(OUT), len(d["bad"]), len(d["good"])))
            return
        print("缓存与配置不一致，重新取数")

    import importlib.util
    spec = importlib.util.spec_from_file_location("lb", os.path.join(HERE, "鲁班取数.py"))
    lb = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(lb)

    print("拉取 %d 组反例的完整会话…" % len(cfg["cases"]))
    rows = lb.evidence("Q_S3", level="A")
    bad = fetch_leads(cfg, rows, lb)
    good = build_good(cfg, vcfg)

    data = {
        "built": time.strftime("%Y-%m-%d %H:%M"),
        "bad": bad,
        "good": good,
    }
    s = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    io.open(OUT, "w", encoding="utf-8", newline="\n").write(s)

    print("\n写出 %s（%.1f KB）" % (os.path.basename(OUT), len(s.encode("utf-8")) / 1024))
    miss = 0
    for c in cfg["cases"]:
        d = bad.get(c["id"], {})
        need = len(c["bad"]["msgs"])
        hit = len(d.get("marks") or [])
        flag = "" if hit == need else "  ← 只对上一半，检查"
        if hit != need:
            miss += 1
        print("  %s 线索%-7s 全文%3d条 标出%2d/%2d%s"
              % (c.get("no"), c["id"], d.get("n", 0), hit, need, flag))
    for lab, d in good.items():
        for no, mk in (d.get("marks") or {}).items():
            need = sum(len(c["good"]["msgs"]) for c in cfg["cases"]
                       if c["good"]["case"] == lab and c.get("no") == no)
            print("  %-10s 组%s 原文%3d条 标出%2d/%2d%s"
                  % (lab, no, d["n"], len(mk), need, "" if len(mk) == need else "  ← 检查"))
            if len(mk) != need:
                miss += 1
    if miss:
        print("\n有 %d 组对照卡的原话没能在完整会话里全部定位（可能被引用格式截断）" % miss)


if __name__ == "__main__":
    main()
