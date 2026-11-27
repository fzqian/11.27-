# -*- coding: utf-8 -*-
"""快照 —— 页面 + 配置 + 生成脚本的整份存档与还原。

为什么需要它：
  这套材料的页面是会被手动改、手动删卡的。改完之后再跑生成脚本，内容会被「复原」，
  所以 `写入守护.py` 会在检测到手改时停手。停手之后要恢复成一个已知状态，
  靠的就是这里的快照（整份文件，不是 diff）。

用法：
  python 快照.py save 备注            # 存一份快照，返回它的 id
  python 快照.py list                # 看有哪些快照（时间 / 备注 / 组数 / 大小）
  python 快照.py diff <id>           # 看当前文件与某个快照的差异
  python 快照.py restore <id>        # 整份还原（先把当前版本备份到 _备份/还原前_*/）
  python 快照.py restore <id> --to 某目录   # 只导出到别处，不动原文件
  id 可以只写前缀，例如 20261125-17
"""
import hashlib
import io
import json
import os
import re
import shutil
import sys
import time

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SNAP = os.path.join(HERE, "_快照")

# 内容：会被还原的部分（页面 + 配置 + 说明）
CONTENT = [
    "价值传递(可用于案例分享).html",
    "价值传递-正反对照(可用于案例分享).html",
    "配置与数据/配置_正反对照.json",
    "配置与数据/配置_价值传递.json",
    "配置与数据/数据_完整记录.json",
    "接通建联(可用于案例分享).html",
    "配置与数据/配置_接通建联对照.json",
    "配置与数据/配置_接通建联.json",
    "配置与数据/数据_接通记录.json",
    "配置与数据/数据_接通全记录.json",
    "文档/00_数据来源说明.md",
    "文档/套件说明.md",
]

# 工具：只归档，不参与还原（旧快照里的脚本可能是旧版本，还原回去会把后来的修复冲掉）
TOOLS = [
    "工具/注入对照块.py",
    "工具/正反对照生成.py",
    "工具/准备完整记录.py",
    "工具/准备接通记录.py",
    "工具/注入接通对照.py",
    "工具/准备接通全记录.py",
    "工具/注入全记录.py",
    "工具/折叠未成交.py",
    "工具/写入守护.py",
    "工具/快照.py",
]

FILES = CONTENT + TOOLS


def _rel(name):
    """老快照里存的是扁平文件名；按 2026-11-27 整理后的目录结构补上位置。"""
    if "/" in name:
        return name
    if name.endswith(".md"):
        return "文档/" + name
    if name.startswith("配置_") or name.startswith("数据_"):
        return "配置与数据/" + name
    return name


def _is_tool(name):
    return name in TOOLS or name.endswith(".py")


def _put(base, name):
    """在 base 下按 name 的相对路径落盘，缺目录就建。"""
    dst = os.path.join(base, name)
    d = os.path.dirname(dst)
    if d:
        os.makedirs(d, exist_ok=True)
    return dst


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def group_stats():
    """从配置与页面里读几个关键数字，方便一眼认出快照是哪一版。"""
    st = {}
    p = os.path.join(HERE, "配置与数据", "配置_正反对照.json")
    if os.path.exists(p):
        try:
            c = json.load(io.open(p, encoding="utf-8"))
            st["配置组数"] = len(c.get("cases") or [])
            by = {}
            for x in c.get("cases") or []:
                by[x.get("good", {}).get("case", "?")] = by.get(x.get("good", {}).get("case", "?"), 0) + 1
            st["分组"] = " / ".join("%s %d" % (k, v) for k, v in by.items())
        except Exception:
            pass
    p = os.path.join(HERE, "价值传递(可用于案例分享).html")
    if os.path.exists(p):
        t = io.open(p, encoding="utf-8").read()
        st["页面卡片"] = len(re.findall(r'<article class="xr"[\s>]', t))
        st["对照块"] = t.count('<section class="xref xref-auto"')
    return st


def cmd_save(note):
    ts = time.strftime("%Y%m%d-%H%M%S")
    sid = ts
    d = os.path.join(SNAP, sid)
    os.makedirs(d, exist_ok=True)
    man = {"id": sid, "ts": time.strftime("%Y-%m-%d %H:%M:%S"), "note": note or "", "files": {}}
    for name in FILES:
        src = os.path.join(HERE, name)
        if not os.path.exists(src):
            continue
        shutil.copy2(src, _put(d, name))
        man["files"][name] = {"md5": md5(src), "size": os.path.getsize(src)}
    man["stats"] = group_stats()
    io.open(os.path.join(d, "manifest.json"), "w", encoding="utf-8").write(
        json.dumps(man, ensure_ascii=False, indent=1))
    print("已存快照 %s%s" % (sid, ("（%s）" % note) if note else ""))
    for k, v in man["stats"].items():
        print("  %s：%s" % (k, v))
    print("  文件 %d 个，共 %d KB" % (len(man["files"]), sum(v["size"] for v in man["files"].values()) // 1024))
    return sid


def _snaps():
    if not os.path.isdir(SNAP):
        return []
    out = []
    for name in sorted(os.listdir(SNAP), reverse=True):
        mp = os.path.join(SNAP, name, "manifest.json")
        if os.path.exists(mp):
            try:
                out.append(json.load(io.open(mp, encoding="utf-8")))
            except Exception:
                pass
    return out


def _find(prefix):
    hits = [s for s in _snaps() if s["id"].startswith(prefix)]
    if not hits:
        print("找不到快照：%s" % prefix)
        print("现有的：")
        for s in _snaps():
            print("  %s" % s["id"])
        return None
    if len(hits) > 1:
        print("前缀匹配到多个快照，请写全一点：")
        for s in hits:
            print("  %s  %s" % (s["id"], s.get("note", "")))
        return None
    return hits[0]


def cmd_list():
    ss = _snaps()
    if not ss:
        print("还没有快照。用  python 快照.py save 备注  存一份。")
        return
    for s in ss:
        st = s.get("stats") or {}
        tot = sum(v["size"] for v in s.get("files", {}).values()) // 1024
        print("%s  %-26s %s" % (s["id"], (s.get("note") or "")[:26],
                                "｜".join("%s %s" % (k, v) for k, v in st.items())))
        print("           %d 个文件 / %d KB / %s" % (len(s.get("files", {})), tot, s.get("ts")))


def cmd_diff(prefix):
    s = _find(prefix)
    if not s:
        return
    print("与快照 %s（%s）比较（只比内容，脚本不参与）：" % (s["id"], s.get("note", "")))
    same = mod = miss = 0
    for name, meta in s.get("files", {}).items():
        if _is_tool(name):
            continue
        cur = os.path.join(HERE, _rel(name))
        if not os.path.exists(cur):
            print("  缺失  %s" % name)
            miss += 1
        elif md5(cur) == meta["md5"]:
            same += 1
        else:
            print("  不同  %s（快照 %d 字节 → 现在 %d 字节）" % (name, meta["size"], os.path.getsize(cur)))
            mod += 1
    print("  相同 %d / 不同 %d / 缺失 %d" % (same, mod, miss))


def cmd_restore(prefix, to=None):
    s = _find(prefix)
    if not s:
        return 1
    if to:
        os.makedirs(to, exist_ok=True)
        for name in s.get("files", {}):
            if _is_tool(name):
                continue
            shutil.copy2(os.path.join(SNAP, s["id"], name), _put(to, _rel(name)))
        print("已导出内容到 %s（原文件未动；脚本不导出）" % to)
        return 0

    # 先把当前版本整份备份，避免「还原」本身变成一次不可逆操作
    safe = os.path.join(HERE, "_备份", "还原前_%s_%s" % (s["id"], time.strftime("%m%d-%H%M%S")))
    os.makedirs(safe, exist_ok=True)
    n = 0
    for name in s.get("files", {}):
        if _is_tool(name):
            continue
        cur = os.path.join(HERE, _rel(name))
        if os.path.exists(cur):
            shutil.copy2(cur, _put(safe, _rel(name)))
            n += 1
    print("当前版本已备份到 %s（%d 个文件）" % (os.path.relpath(safe, HERE), n))

    for name in s.get("files", {}):
        if _is_tool(name):
            continue
        shutil.copy2(os.path.join(SNAP, s["id"], name), _put(HERE, _rel(name)))
    print("已还原快照 %s（%s）" % (s["id"], s.get("note", "")))
    print("  （脚本类文件只归档、不还原，避免把后来的修复冲回旧版本）")

    # 还原后重置写入基线，否则守护会认为「文件被手改过」
    try:
        import 写入守护 as guard
        for name in [x for x in CONTENT if x.endswith(".html")]:
            p = os.path.join(HERE, name)
            if os.path.exists(p):
                guard.record(p, note="还原自快照 %s" % s["id"])
        print("写入基线已重置为还原后的版本")
    except Exception as e:
        print("（写入基线未重置：%s）" % e)
    return 0


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 0
    cmd = argv[1]
    if cmd == "save":
        cmd_save(" ".join(argv[2:]).strip())
        return 0
    if cmd == "list":
        cmd_list()
        return 0
    if cmd == "diff" and len(argv) > 2:
        cmd_diff(argv[2])
        return 0
    if cmd == "restore" and len(argv) > 2:
        to = None
        if "--to" in argv:
            i = argv.index("--to")
            if i + 1 < len(argv):
                to = argv[i + 1]
        return cmd_restore(argv[2], to)
    print(__doc__)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
