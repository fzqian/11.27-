#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
鲁班看板取数（不走截图，直接读接口）

链路（已验证 2026-11-25）：
  1) GET https://admin.betterwestar.com/admin/databoard.htmlfile/getFileUrl?id=<页id>
     -> data.file_url  指向一个静态 HTML（即看板本体，无需 token）
  2) 该 HTML 里内嵌 <script type="application/json"> 快照 3MB + window.__TIDE_CONFIG__
     -> 拿到 Supabase 地址与 anonKey（anonKey 是公开的 anon 角色）
  3) Supabase REST（PostgREST 风格）：
     tide_metric_evidence  质检证据行（crm_clue_id / problem_types / checks / anchor_msgids）
     tide_message_detail   逐条消息原文（msgid -> message_text，逐字可用）
     tide_conversation_snapshot  会话快照
     tide_metric_result / tide_staff_snapshot / tide_run

用法：
  python 鲁班取数.py census                # 各阶段未达标条数
  python 鲁班取数.py list Q_S3 --level A,B  # 列价值传递未达标清单
  python 鲁班取数.py talk <线索id>          # 打印该线索的完整对话原文
  python 鲁班取数.py msg <msgid> [...]      # 按 msgid 取原文
  python 鲁班取数.py json                  # 导出快照 JSON 到 _接口探测/snapshot.json

约定：所有"未达标准"都从 tide_metric_evidence 取，不要靠页面筛选。
"""
import json
import os
import sys
import urllib.parse
import urllib.request
from collections import Counter

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(HERE, "_接口探测", "_cache.json")
PAGE_ID = "140"

STAGE_NAME = {
    "Q_S1": "① 接入建联", "Q_S2": "② 定级探需", "Q_S3": "③ 价值传递",
    "Q_S4": "④ 方案报价", "Q_S5": "⑤ 异议处理", "Q_S6": "⑥ 逼单收口",
    "Q_A1": "态度与红线",
}
METRIC_NAME = {
    "Q_M001": "客户消息及时回复率", "Q_M002": "超24小时未回复会话率",
    "Q_M003": "首周多日跟进率", "Q_M004": "双向沟通率",
    "Q_M005": "需求四问完整率", "Q_M006": "线索一个月后联系率",
}


def _get(url, headers=None, timeout=120):
    req = urllib.request.Request(url, headers=headers or {})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def discover(force=False):
    """拿到 supabase url / anonKey / 最新质检批次。结果缓存。"""
    if not force and os.path.exists(CACHE):
        return json.load(open(CACHE, encoding="utf-8"))
    meta = _get("https://admin.betterwestar.com/admin/databoard.htmlfile/getFileUrl?id=" + PAGE_ID)
    meta = json.loads(meta.decode("utf-8"))
    if meta.get("code") != 200:
        raise RuntimeError("getFileUrl 失败: %s" % meta.get("msg"))
    file_url = meta["data"]["file_url"]
    html = _get(file_url).decode("utf-8", "replace")
    i = html.find("__TIDE_CONFIG__=")
    j = html.find("}", i)
    cfg = json.loads(html[i + len("__TIDE_CONFIG__="): j + 1])
    k = html.find('type="application/json"')
    s = html.find(">", k) + 1
    e = html.find("</script>", s)
    snap = json.loads(html[s:e])
    out = {
        "page_name": meta["data"].get("name"),
        "file_url": file_url,
        "url": cfg["url"].rstrip("/"),
        "anon_key": cfg["anonKey"],
        "snapshot_run_id": snap["run"]["run_id"],
        "report_run_id": snap["quality_overview"]["meta"]["report_run_id"],
        "report_id": snap["quality_overview"]["meta"]["report_id"],
        "week_end": snap["quality_overview"]["meta"]["week_end"],
        "rule_version": snap["quality_overview"]["meta"]["rule_version"],
        "definitions": {d["id"]: d for d in snap["quality_overview"]["meta"]["definitions"]},
    }
    os.makedirs(os.path.dirname(CACHE), exist_ok=True)
    json.dump(out, open(CACHE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return out


def q(table, params, page=1000):
    """查表，自动分页拿全。"""
    cfg = discover()
    hdr = {"apikey": cfg["anon_key"], "Authorization": "Bearer " + cfg["anon_key"]}
    out, offset = [], 0
    while True:
        p = dict(params)
        p["limit"] = str(page)
        p["offset"] = str(offset)
        url = "%s/rest/v1/%s?%s" % (cfg["url"], table, urllib.parse.urlencode(p))
        rows = json.loads(_get(url, hdr).decode("utf-8"))
        out += rows
        if len(rows) < page:
            break
        offset += page
    return out


def count(table, params):
    """精确计数（用 Range: 0-0 + Prefer: count=exact 读 Content-Range）。"""
    cfg = discover()
    hdr = {
        "apikey": cfg["anon_key"], "Authorization": "Bearer " + cfg["anon_key"],
        "Prefer": "count=exact", "Range": "0-0", "Range-Unit": "items",
    }
    p = dict(params)
    url = "%s/rest/v1/%s?%s" % (cfg["url"], table, urllib.parse.urlencode(p))
    req = urllib.request.Request(url, headers=hdr)
    with urllib.request.urlopen(req, timeout=120) as r:
        cr = r.headers.get("Content-Range") or ""
    try:
        return int(cr.split("/")[-1])
    except Exception:
        return None


def evidence(metric=None, outcome="未达标准", run=None, level=None):
    cfg = discover()
    p = {
        "run_id": "eq." + (run or cfg["report_run_id"]),
        "detail->>report_id": "eq." + cfg["report_id"],
        "detail->>period_key": "eq.current",
        "order": "evidence_at.desc,evidence_id.asc",
    }
    if metric:
        p["metric_id"] = "eq." + metric
    if outcome:
        p["outcome"] = "eq." + outcome
    rows = q("tide_metric_evidence", p)
    if level:
        want = {x.strip().upper() for x in level.split(",") if x.strip()}
        rows = [r for r in rows if (r.get("detail") or {}).get("intention_level") in want]
    return rows


def messages(msgids):
    if not msgids:
        return []
    cfg = discover()
    hdr = {"apikey": cfg["anon_key"], "Authorization": "Bearer " + cfg["anon_key"]}
    ids = ",".join(msgids)
    url = "%s/rest/v1/tide_message_detail?%s" % (
        cfg["url"],
        urllib.parse.urlencode({"msgid": "in.(%s)" % ids, "order": "message_at.asc"}),
    )
    return json.loads(_get(url, hdr).decode("utf-8"))


def talk_by_clue(clue_id, limit=400):
    """按线索 id 找会话，打印完整对话。线索id 在证据 detail.crm_clue_id 上。"""
    cfg = discover()
    p = {
        "run_id": "eq." + cfg["report_run_id"],
        "limit": "1",
    }
    # 先找证据行拿到 conversation_key / 客户名 / 老师名
    rows = q("tide_metric_evidence", dict(p, **{"evidence_id": "neq.x"}))
    hit = None
    for r in rows:
        if str((r.get("detail") or {}).get("crm_clue_id")) == str(clue_id):
            hit = r
            break
    if not hit:
        # 证据里没标线索，退一步：按客户名猜不到，直接提示
        raise SystemExit("未在证据行里找到线索 %s，可换 metric 再试或直接用 msg" % clue_id)
    msgs = messages((hit.get("detail") or {}).get("anchor_msgids") or [])
    print("老师:%s  客户:%s  会话:%s" % (hit.get("staff_name"), hit.get("customer_name"),
                                     hit.get("conversation_key")))
    for m in msgs:
        print("[%s] %s  %s" % (m.get("sender_role"), (m.get("message_at") or "")[:16],
                               m.get("message_text", "")))
    return msgs


def cmd_census():
    cfg = discover()
    print("批次 %s | 报表 %s | 周结束 %s" % (cfg["report_run_id"], cfg["report_id"], cfg["week_end"]))
    print("%-8s %-14s %8s" % ("指标", "名称", "未达标准"))
    tot = 0
    for mid in ["Q_S1", "Q_S2", "Q_S3", "Q_S4", "Q_S5", "Q_S6", "Q_A1"]:
        n = count("tide_metric_evidence", {
            "run_id": "eq." + cfg["report_run_id"],
            "metric_id": "eq." + mid,
            "outcome": "eq.未达标准",
        })
        tot += n or 0
        print("%-8s %-14s %8s" % (mid, STAGE_NAME.get(mid, ""), n))
    print("合计 %d" % tot)


def cmd_list(metric, level=None, show=15):
    rows = evidence(metric, level=level)
    print("%s 未达标准 %d 条%s" % (STAGE_NAME.get(metric, metric), len(rows),
                                 ("（意向 " + level + "）" if level else "")))
    c = Counter()
    lv = Counter()
    for r in rows:
        d = r.get("detail") or {}
        for p in (d.get("problem_types") or ["(未标注)"]):
            c[p] += 1
        lv[d.get("intention_level") or "?"] += 1
    print("问题类型:", c.most_common())
    print("意向等级:", dict(lv))
    print("\n前 %d 条：" % show)
    for r in rows[:show]:
        d = r.get("detail") or {}
        print("  线索%-7s %-6s %-10s %-7s %s" % (
            d.get("crm_clue_id"), r.get("staff_name"), r.get("customer_name"),
            d.get("intention_level"), "/".join(d.get("problem_types") or [])))
    return rows


def main():
    a = sys.argv[1:]
    if not a or a[0] == "census":
        cmd_census()
    elif a[0] == "list":
        metric = a[1] if len(a) > 1 else "Q_S3"
        level = None
        if "--level" in a:
            level = a[a.index("--level") + 1]
        cmd_list(metric, level)
    elif a[0] == "talk":
        talk_by_clue(a[1])
    elif a[0] == "msg":
        for m in messages(a[1:]):
            print("[%s] %s  %s" % (m.get("sender_role"), (m.get("message_at") or "")[:16],
                                   m.get("message_text", "")))
    elif a[0] == "json":
        cfg = discover(force=True)
        print(json.dumps(cfg, ensure_ascii=False, indent=1)[:1500])
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
