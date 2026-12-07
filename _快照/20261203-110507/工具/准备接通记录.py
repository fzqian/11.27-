# -*- coding: utf-8 -*-
"""给《接通建联》的对照卡片准备「完整聊天记录」。

和价值传递同一套结构，只是取数指标换成 Q_S1（接入建联）、
正面范本换成《配置_接通建联.json》里的两张卡（黄女士 / 杜先生）。

  左（当时这么说） = 鲁班接口按 conversation_key 拉的全量原文（Q_S1 未达标，A+B 级）
  右（做对的样子） = 《配置_接通建联.json》里该卡的 items，与页面同源

产出：数据_接通记录.json

用法：
    python 准备接通记录.py            # 有缓存就用缓存
    python 准备接通记录.py --refresh  # 强制重新取数
"""
import argparse
import io
import json
import os
import time

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "配置与数据", "数据_接通记录.json")
XCFG = os.path.join(HERE, "配置与数据", "配置_接通建联对照.json")
VCFG = os.path.join(HERE, "配置与数据", "配置_接通建联.json")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    a = ap.parse_args()

    cfg = json.load(io.open(XCFG, encoding="utf-8"))
    vcfg = json.load(io.open(VCFG, encoding="utf-8"))

    if os.path.exists(OUT) and not a.refresh:
        d = json.load(io.open(OUT, encoding="utf-8"))
        ok = set(d.get("bad", {})) == set(c["id"] for c in cfg["cases"])
        if ok:
            print("已有缓存 %s（%d 组 + %d 案例），要重取加 --refresh"
                  % (os.path.basename(OUT), len(d["bad"]), len(d["good"])))
            return
        print("缓存与配置不一致，重新取数")

    import importlib.util
    spec = importlib.util.spec_from_file_location("prep", os.path.join(HERE, "准备完整记录.py"))
    prep = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(prep)
    spec2 = importlib.util.spec_from_file_location("lb", os.path.join(HERE, "鲁班取数.py"))
    lb = importlib.util.module_from_spec(spec2)
    spec2.loader.exec_module(lb)

    print("拉取 %d 组反例的完整会话（Q_S1 · A+B 级）…" % len(cfg["cases"]))
    rows = lb.evidence("Q_S1", level="A,B")
    print("  未达标准 %d 条" % len(rows))
    bad = prep.fetch_leads(cfg, rows, lb)
    good = prep.build_good(cfg, vcfg)

    data = {"built": time.strftime("%Y-%m-%d %H:%M"), "bad": bad, "good": good}
    s = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    io.open(OUT, "w", encoding="utf-8", newline="\n").write(s)
    print("\n写出 %s（%.1f KB）" % (os.path.basename(OUT), len(s.encode("utf-8")) / 1024))

    miss = 0
    for c in cfg["cases"]:
        d = bad.get(c["id"], {})
        need = len(c["bad"]["msgs"])
        hit = len(d.get("marks") or [])
        if hit != need:
            miss += 1
        print("  %s 线索%-7s 全文%3d条 标出%2d/%2d%s"
              % (c.get("no"), c["id"], d.get("n", 0), hit, need,
                 "" if hit == need else "  ← 检查"))
    for lab, d in good.items():
        for no, mk in (d.get("marks") or {}).items():
            need = sum(len(c["good"]["msgs"]) for c in cfg["cases"]
                       if c["good"]["case"] == lab and c.get("no") == no)
            print("  %-8s 组%s 原文%3d条 标出%2d/%2d%s"
                  % (lab, no, d["n"], len(mk), need, "" if len(mk) == need else "  ← 检查"))
            if len(mk) != need:
                miss += 1
    if miss:
        print("\n有 %d 组的原话没能在完整会话里全部定位" % miss)


if __name__ == "__main__":
    main()
