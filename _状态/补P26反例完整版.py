# -*- coding: utf-8 -*-
"""补 P26 反例的完整版数据。

问题：重做四问卡.py 把 groups["P26"]["bad"] 写成 "P26"，但 payload["bad"] 从来没写过，
完整版左栏就渲染成「这段记录没有取到原文」，而卡头还写着「完整 13 条」。

做法：从 _成交池.json 取该客户整段 105 条（ccedb8c844），按 xfData 的 bad 结构写入
{n, m:[[who,t,x,文本]], marks}，并把卡头的「完整 13 条」改成「完整 105 条」。
只在 P26 那张卡上改，不动其它组。幂等：已有 100 条以上就跳过数据写入。
"""
import hashlib
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "_状态"))
sys.stdout.reconfigure(encoding="utf-8")

import 重做四问卡 as R  # noqa: E402  复用 cn_time / mask

PAGE = os.path.join(HERE, "定级探需(可用于案例分享).html")
POOL = os.path.join(HERE, "_状态", "_成交池.json")
BAD_KEY = "ccedb8c844"
MARK_TXT = ("好兄弟，咱们现在健身多久了呢",
            "你目前是在职还是待业呀",
            "没问题，那我先介绍课程吧")

page = io.open(PAGE, encoding="utf-8").read()
orig = page

m = re.search(r'(<script type="application/json" id="xfData">)(.*?)(</script>)', page, re.S)
if not m:
    raise SystemExit("找不到 #xfData")

data = json.loads(m.group(2))
g = data.get("groups", {}).get("P26")
if not g:
    raise SystemExit("groups 里没有 P26")

pool = json.load(io.open(POOL, encoding="utf-8"))
idx = {k[:10]: k for k in pool["keys"]}
rows = pool["msgs"][idx[BAD_KEY]]

old = data.get("bad", {}).get("P26") or {}
if len(old.get("m") or []) >= 100:
    print("P26 反例完整版已存在（%d 条），跳过写入" % len(old["m"]))
else:
    mm, marks = [], []
    for i, (role, at, txt) in enumerate(rows):
        mm.append(["s" if role == "员工" else "c", R.cn_time(at), R.mask(txt), "文本"])
        if any(t in txt for t in MARK_TXT):
            marks.append([i, 2])
    data.setdefault("bad", {})["P26"] = {"n": len(mm), "m": mm, "marks": marks}
    g["bad"] = "P26"
    js = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    assert "-->" not in js
    page = page[:m.start(2)] + js + page[m.end(2):]
    print("写入反例完整版：%d 条，标红 %d 处" % (len(mm), len(marks)))

# 卡头条数：只在 P26 那段里改
st = page.find('<!--SIWEN-B-->')
en = page.find('<!--SIWEN-E-->')
if st > 0 and en > st:
    seg = page[st:en]
    if "<span>完整 13 条</span>" in seg:
        seg = seg.replace("<span>完整 13 条</span>", "<span>完整 105 条</span>", 1)
        page = page[:st] + seg + page[en:]
        print("卡头改为完整 105 条")

if page != orig:
    io.open(PAGE, "w", encoding="utf-8").write(page)
    print("写入完成：%d 字符" % len(page))
print("md5:", hashlib.md5(io.open(PAGE, encoding="utf-8").read().encode("utf-8")).hexdigest())
