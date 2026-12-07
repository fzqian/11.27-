# -*- coding: utf-8 -*-
"""写入守护 —— 防止脚本把用户手改过的页面覆盖掉。

规则（2026-11-25 用户明确要求）：
  页面上手动改过 / 删过的内容，一律不许自动复原；
  但需要复原时，必须能从快照整份还原（见 快照.py）。

做法：每次脚本写文件后，把该文件的 md5 记进 `_状态/写入记录.json`。
下次写之前比对：如果磁盘上的 md5 跟记录不一致，说明文件在脚本之外被改过
（手动删卡、改字、调样式都算），此时拒绝写入，除非显式 --force。

用法（在生成脚本里）：
    import 写入守护 as guard
    if not guard.guard(path, force=args.force, note='注入对照块'):
        return 2
    ... 写文件 ...
    guard.record(path)
"""
import hashlib
import io
import json
import os
import time

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATE_DIR = os.path.join(HERE, "_状态")
STATE = os.path.join(STATE_DIR, "写入记录.json")


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _key(path):
    try:
        return os.path.relpath(os.path.abspath(path), HERE).replace("\\", "/")
    except ValueError:
        return os.path.abspath(path)


def _load():
    if not os.path.exists(STATE):
        return {}
    try:
        return json.load(io.open(STATE, encoding="utf-8"))
    except Exception:
        return {}


def _save(d):
    os.makedirs(STATE_DIR, exist_ok=True)
    io.open(STATE, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1))


def _outside(path):
    """项目目录以外的文件（demo / selftest 的临时产物）不纳入守护与记录。"""
    try:
        return not os.path.abspath(path).startswith(HERE + os.sep)
    except ValueError:
        return True


def record(path, note=""):
    """记录本次写入后的 md5，作为下一次比对的基线。"""
    if not os.path.exists(path) or _outside(path):
        return
    d = _load()
    d[_key(path)] = {"md5": md5(path), "ts": time.strftime("%Y-%m-%d %H:%M:%S"),
                     "size": os.path.getsize(path), "note": note or d.get(_key(path), {}).get("note", "")}
    _save(d)


def guard(path, force=False, note=""):
    """True = 可以写；False = 文件在脚本之外被改过，停手。"""
    if not os.path.exists(path) or _outside(path):
        return True
    d = _load()
    rec = d.get(_key(path))
    cur = md5(path)
    if rec is None:
        print("  [守护] %s 没有写入记录，本次作为基线记录，允许写入" % os.path.basename(path))
        return True
    if rec.get("md5") == cur:
        return True
    print("")
    print("  [守护] 停手：%s 在上次脚本写入之后被改过（手动改/删/调样式都算）。" % os.path.basename(path))
    print("         上次脚本写入：%s（md5 %s…）" % (rec.get("ts"), (rec.get("md5") or "")[:8]))
    print("         现在磁盘上  ：md5 %s…" % cur[:8])
    print("         按约定，你改过的内容不会被自动复原。三种选择：")
    print("           1) 什么都不做 —— 就保持你现在的手改版；")
    print("           2) 想先留一手 —— python 快照.py save 手改后 ")
    print("           3) 确认要覆盖 —— 加 --force 重跑（会先自动备份到 _备份/）")
    if not force:
        return False
    print("         --force 已指定，继续写入（旧版仍会备份到 _备份/）")
    return True


def forget(path):
    d = _load()
    d.pop(_key(path), None)
    _save(d)


def status(paths):
    d = _load()
    for p in paths:
        k = _key(p)
        rec = d.get(k)
        if not os.path.exists(p):
            print("  %-46s 文件不存在" % k)
            continue
        cur = md5(p)
        if rec is None:
            print("  %-46s 无记录（未设为基线）" % k)
        elif rec.get("md5") == cur:
            print("  %-46s 与上次脚本写入一致" % k)
        else:
            print("  %-46s !! 已被手改（记录于 %s）" % (k, rec.get("ts")))


if __name__ == "__main__":
    import sys
    files = ["价值传递(可用于案例分享).html", "价值传递-正反对照(可用于案例分享).html"]
    if len(sys.argv) > 1:
        files = sys.argv[1:]
    status([os.path.join(HERE, f) for f in files])
