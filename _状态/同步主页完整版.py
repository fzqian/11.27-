# -*- coding: utf-8 -*-
"""把完整版那套脚本换成最新（支持要点条 + 彩标），并把 notes 写进主页内嵌的 xfData。

主页不能整体 rebuild（会冲掉用户注释下线的卡和手改文案），所以只动 DATA 块：
  <!--XR-DATA-S-->  <script id=xfData>…</script>  <script>渲染脚本</script>  <!--XR-DATA-E-->
里面的 JSON 只补 notes，不重算已有内容。

幂等：JSON 每次按配置重算 notes 键，脚本整段替换为常量，跑几次一样。
"""
import importlib.util
import io
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, os.path.join(str(HERE), "工具"))

spec = importlib.util.spec_from_file_location("xref", str(HERE / "注入对照块.py"))
xref = importlib.util.module_from_spec(spec)
spec.loader.exec_module(xref)

PAGE = HERE / "价值传递(可用于案例分享).html"
CFG = HERE / "配置与数据" / "配置_正反对照.json"
S_, E_ = "<!--XR-DATA-S-->", "<!--XR-DATA-E-->"


def main():
    page = io.open(PAGE, encoding="utf-8").read()
    i, j = page.find(S_), page.find(E_)
    assert i > 0 and j > i, "找不到 DATA 标记"
    blk = page[i:j]

    k = blk.find('<script type="application/json" id="xfData">')
    e = blk.find("</script>", k)
    head = blk.find(">", k) + 1
    D = json.loads(blk[head:e])

    cfg = json.loads(CFG.read_text(encoding="utf-8"))
    added = []
    for c in cfg["cases"]:
        lab = c["good"]["case"]
        g = D["good"].get(lab)
        if not g:
            continue
        nt = xref.resolve_notes(c, g.get("m") or [])
        if nt:
            g.setdefault("notes", {})[c["no"]] = nt
            ntg = xref.resolve_note_tags(c, g.get("m") or [])
            if ntg:
                g.setdefault("tags", {})[c["no"]] = ntg
            added.append((c["no"], lab, len(nt), len(ntg)))

    js = json.dumps(D, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    assert "-->" not in js, "数据里出现 -->，会提前闭合外层注释"
    new_block = (S_ + "\n" + '<script type="application/json" id="xfData">' + js
                 + "</script>\n" + xref.XF_JS + "\n" + E_)
    page = page[:i] + new_block + page[j + len(E_):]

    io.open(PAGE, "w", encoding="utf-8", newline="\n").write(page)
    print("notes 写入：", added)
    print("DATA 块 %d → %d 字节；页面 %d 字节" % (len(blk.encode()), len(new_block.encode()), len(page.encode())))


if __name__ == "__main__":
    main()
