# -*- coding: utf-8 -*-
"""把同一个脱敏口径同步到数据源和配置，避免以后重跑生成器时人名回流。

作用对象：配置与数据/*.json（纯文本层面替换，不动结构）
校验：替换后必须仍能 json.loads，且条目数、键集合不变。
"""
import io, os, sys, json, glob

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, os.path.join(ROOT, "_状态"))

from 客户老师脱敏 import SENT, DUP, NICKS   # noqa: E402

DRY = "--dry" in sys.argv


def xform(s):
    for a, b in SENT + DUP:
        s = s.replace(a, b)
    for nm in NICKS:
        for pre in ('"', '\\"', "“", "「", "&quot;"):
            s = s.replace(pre + nm + "：", pre + "客户：")
    return s


def shape(o):
    """结构指纹：类型 + 键集合，用于确认替换没破坏结构。"""
    if isinstance(o, dict):
        return ("d", tuple(sorted(o.keys())), tuple(sorted((k, shape(v)) for k, v in o.items() if k != "m")))
    if isinstance(o, list):
        return ("l", len(o))
    return type(o).__name__


def main():
    for p in sorted(glob.glob("配置与数据/*.json")):
        s = io.open(p, encoding="utf-8").read()
        before = json.loads(s)
        new = xform(s)
        if new == s:
            print("%-40s 无需改动" % p.split("/")[-1])
            continue
        after = json.loads(new)          # 解析失败会直接抛错，算保护
        assert shape(before) == shape(after), "%s 结构变了！" % p
        n = sum(1 for a, b in SENT + DUP if a in s)
        print("%-40s 替换 %d 类规则，%d → %d 字节，结构校验通过"
              % (p.split("/")[-1], n, len(s.encode()), len(new.encode())))
        if not DRY:
            io.open(p, "w", encoding="utf-8", newline="").write(new)


if __name__ == "__main__":
    main()
