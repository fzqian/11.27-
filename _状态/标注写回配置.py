# -*- coding: utf-8 -*-
"""把三项目标标签写回 配置_正反对照.json（留档，供以后重跑/独立页复用）。

标签判定表在 `给价值传递加标签.py` 的 SENT 里，这里只做一次搬运，不另立一份。
页面不动，纯配置。
"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(str(HERE), "工具"))
sys.path.insert(0, os.path.join(HERE, "_状态"))

import 给价值传递加标签 as lab                            # noqa: E402

CFG = os.path.join(HERE, "配置与数据", "配置_正反对照.json")


def main():
    s = io.open(CFG, encoding="utf-8").read()
    d = json.loads(s)

    # 三项定义：键、名称、主色、浅底
    d["tags_def"] = {k: [v[0], v[1], v[2]] for k, v in lab.DEF3.items()}
    d["tags_circ"] = dict(lab.CIRC3)

    n = 0
    for c in d["cases"]:
        tags, miss = lab.tags_for(c["good"]["msgs"])
        if miss:
            for i, t in miss:
                print("⚠ 线索 %s 第 %d 句没进表：%s" % (c.get("id"), i, t))
        c["good"]["tags"] = tags
        n += len(tags)
    print("写入 %d 组 / %d 条标签" % (len(d["cases"]), n))

    io.open(CFG, "w", encoding="utf-8", newline="\n").write(
        json.dumps(d, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
