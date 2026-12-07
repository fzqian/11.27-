# -*- coding: utf-8 -*-
"""从鲁班未达标批次里，按三个切口找反例（客户递门槛 → 老师没接）。

① 付款人≠决策人：客户提「家里/姐/妈/对象」+ 商量/出钱，老师不追问那个人
② 顾虑没落到数字日期：客户提钱/时间，老师不问「多少 / 几号」
③ 终止信号后转产品：客户说「考虑/再看看」，老师接着讲课程/报价

用法：python _状态/挑鲁班反例.py 1|2|3 [扫描条数]
"""
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "工具"))
sys.path.insert(0, os.path.join(HERE, "_状态"))
sys.stdout.reconfigure(encoding="utf-8")

import 鲁班取数 as LB      # noqa: E402
import 鲁班对照取数 as R   # noqa: E402

P1 = re.compile(r"(我姐|我妈|我爸|我哥|我弟|父母|家里|家人|老婆|老公|对象|女朋友|男朋友|"
                r"商量|不同意|不支持|让我问)")
P1S = re.compile(r"(谁出|谁交|谁给|谁掏|跟谁|他.*(担心|顾虑)|她.*(担心|顾虑)|他们.*(担心|顾虑)|"
                 r"拉.*群|加.*(姐|妈|爸|家)|带.*(家人|父母|姐|妈)|主要.*(顾虑|担心)|卡在)")
P2M = re.compile(r"(贵|学费|多少钱|价格|预算|分期|花呗|存款|钱不够|没钱|工资低)")
P2MS = re.compile(r"(多少|几千|几万|差多少|能拿出|手上|每月|每个月|首付|分几期|几期|一个月.*(挣|赚|拿))")
P2T = re.compile(r"(几月|几号|什么时候|哪天|年后|过完年|辞职|离职|请假|走不开|没时间)")
P2TS = re.compile(r"(几月|几号|哪天|什么时候.*(走|来|辞|定)|提前.*(提|说)|批.*(下来|不批))")
P3 = re.compile(r"(再考虑|考虑一下|再想想|再等等|商量一下|下次|暂时不|先不|不学了|再说吧|再看看吧)")
P3S = re.compile(r"(考虑哪|顾虑|担心|卡在|什么原因|为什么|是哪.*(块|方面)|差.*(哪|什么)|"
                 r"是不是.*(钱|时间|家里)|方便.*(聊|说))")
PROD = re.compile(r"(课程|班|开班|学费|价格|优惠|定金|报名|截图|小程序|视频|岗位|就业|"
                  r"证书|宿舍|校区|地址|定位)")


def uniq_keys(limit):
    cfg = LB.discover()
    rows = LB.q("tide_metric_evidence", {
        "run_id": "eq." + cfg["report_run_id"],
        "detail->>period_key": "eq.current",
        "outcome": "eq.未达标准",
        "order": "evidence_id.asc",
    }, page=1000)
    out, seen = [], set()
    for r in rows:
        d = r.get("detail") or {}
        if str(d.get("stage") or "") not in ("Q_S2", "2", ""):
            pass
        k = r.get("conversation_key")
        if not k or k in seen:
            continue
        seen.add(k)
        out.append(r)
        if len(out) >= limit:
            break
    return out


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "3"
    limit = int(sys.argv[2]) if len(sys.argv) > 2 else 60
    rows = uniq_keys(limit)
    print("候选会话", len(rows))
    hits = []
    for n, r in enumerate(rows, 1):
        try:
            ms = R.conv(r["conversation_key"])
        except Exception as e:
            continue
        if not ms:
            continue
        if n % 10 == 0:
            print("  ...", n, file=sys.stderr)
        for i, m in enumerate(ms):
            if m.get("sender_role") == "员工":
                continue
            t = m.get("message_text") or ""
            if len(t) < 3:
                continue
            s_next = [x for x in ms[i + 1:i + 9] if x.get("sender_role") == "员工"][:4]
            s_txt = " ".join((x.get("message_text") or "") for x in s_next)
            if not s_next:
                continue
            ok = False
            if mode == "1" and P1.search(t) and not P1S.search(s_txt):
                ok = True
            elif mode == "2" and P2M.search(t) and not P2MS.search(s_txt):
                ok = True
            elif mode == "2b" and P2T.search(t) and not P2TS.search(s_txt):
                ok = True
            elif mode == "3" and P3.search(t) and not P3S.search(s_txt) and PROD.search(s_txt):
                ok = True
            if ok:
                hits.append({
                    "clue": (r.get("detail") or {}).get("crm_clue_id"),
                    "staff": r.get("staff_name"),
                    "cust": r.get("customer_name"),
                    "key": r["conversation_key"],
                    "n": len(ms),
                    "i": i,
                    "c": t,
                    "s": [x.get("message_text") or "" for x in s_next],
                })
    print(f"\n命中 {len(hits)}\n")
    for h in hits:
        print(f"===== 线索{h['clue']} {h['staff']} / {h['cust']} ({h['n']}条) =====")
        print("C:", h["c"][:150].replace("\n", " ⏎ "))
        for s in h["s"]:
            print("  S:", s[:130].replace("\n", " ⏎ "))
        print()


if __name__ == "__main__":
    main()
