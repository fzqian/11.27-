# -*- coding: utf-8 -*-
"""建「已成交会话池」：全款 + 老师侧硬成交话术，批量拉消息缓存到本地。

不做判定，只收集原料，判定在 _状态/挑四问成交案例2.py 里做。
用法：python _状态/建成交会话池.py
输出：_状态/_成交池.json  {keys:[...], msgs:{key:[...]}}
"""
import io
import json
import os
import sys
import urllib.parse

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "工具"))
sys.stdout.reconfigure(encoding="utf-8")

import 鲁班取数 as LB  # noqa: E402

CFG = LB.discover()
HDR = {"apikey": CFG["anon_key"], "Authorization": "Bearer " + CFG["anon_key"]}

# 只认「入学之后才会出现」的话，咨询阶段就会发的（宿舍、校区）一律不要
SIGS = ["入学必看", "拉班级群", "拉个班级群", "报名成功", "系统收到", "付款截图",
        "扫这个码", "人脸识别", "提前到校", "分班", "已入学", "学费已", "定金收到"]
OUT = os.path.join(HERE, "_状态", "_成交池.json")


def page_all(table, params, size=1000, cap=300000):
    out, off = [], 0
    while True:
        q = dict(params)
        q["limit"] = str(size)
        q["offset"] = str(off)
        url = "%s/rest/v1/%s?%s" % (CFG["url"], table, urllib.parse.urlencode(q))
        d = json.loads(LB._get(url, HDR).decode("utf-8"))
        out += d
        if len(d) < size:
            break
        off += size
        if off > cap:
            break
    return out


def main():
    keys = set()
    paid = json.load(io.open(os.path.join(HERE, "_状态", "_成交名单.json"), encoding="utf-8"))["paid"]
    keys.update(paid)
    print("全款成交 %d" % len(paid))

    for s in SIGS:
        rows = page_all("tide_message_detail",
                        {"select": "conversation_key",
                         "sender_role": "eq.员工",
                         "message_text": "ilike.*%s*" % s})
        got = set(x["conversation_key"] for x in rows if x.get("conversation_key"))
        keys.update(got)
        print("  %-8s %4d 会话（累计 %d）" % (s, len(got), len(keys)))

    keys = sorted(keys)
    print("池子合计 %d 个会话，开始拉消息…" % len(keys))

    msgs = {}
    for i in range(0, len(keys), 40):
        batch = keys[i:i + 40]
        cond = "in.(%s)" % ",".join(batch)
        rows = page_all("tide_message_detail",
                        {"conversation_key": cond,
                         "select": "conversation_key,sender_role,message_at,message_text",
                         "order": "message_at.asc"})
        for r in rows:
            msgs.setdefault(r["conversation_key"], []).append(
                [r.get("sender_role") or "", (r.get("message_at") or "")[:19],
                 (r.get("message_text") or "").replace("\n", " ").strip()])
        print("  %d/%d 会话，已收 %d 条消息" % (min(i + 40, len(keys)), len(keys),
                                          sum(len(v) for v in msgs.values())))

    json.dump({"keys": keys, "msgs": msgs}, io.open(OUT, "w", encoding="utf-8"),
              ensure_ascii=False)
    print("写出 %s（%.1f MB）" % (OUT, os.path.getsize(OUT) / 1048576))


if __name__ == "__main__":
    main()
