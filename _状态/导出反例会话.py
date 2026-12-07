# -*- coding: utf-8 -*-
"""把两段「待优化」会话从鲁班缓存导出成固定文件，供生成器稳定读取。

源：_状态/临时/会话缓存/<key>.json（鲁班对照取数 拉的）
出：_状态/_反例_P27.json / _反例_P28.json
     [{"role": "员工"/"客户", "at": ISO, "text": 原文, "msgid": ...}, ...]

缓存目录可能被清，所以单独存一份；只读，不改内容。
"""
import glob
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding="utf-8")

CACHE = os.path.join(HERE, "_状态", "临时", "会话缓存")
TARGET = {"P27": "0a330c5ad7", "P28": "2cbfa22eee"}


def main():
    for no, pref in TARGET.items():
        fs = [p for p in glob.glob(os.path.join(CACHE, pref + "*.json"))]
        if not fs:
            raise SystemExit("缓存里找不到 %s（%s）" % (pref, no))
        rows = json.load(io.open(fs[0], encoding="utf-8"))
        out = [{"role": r.get("sender_role") or "",
                "at": r.get("message_at") or "",
                "text": r.get("message_text") or "",
                "msgid": r.get("msgid") or ""} for r in rows]
        d = os.path.join(HERE, "_状态", "_反例_%s.json" % no)
        json.dump(out, io.open(d, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
        print("%s ← %s  %d 条" % (os.path.basename(d), pref, len(out)))


if __name__ == "__main__":
    main()
