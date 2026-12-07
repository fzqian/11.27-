# -*- coding: utf-8 -*-
"""本页自带案例卡 —— 回鲁班全量会话核成交。

三页页面上的「本页案例」都是脱敏片段，客户名是化名，成交库对不上。
但它们的原话能在鲁班 tide_message_detail 里 ilike 到，拉整条会话就能看到
片段之后发生了什么（付款、入学、退单）。

用法：
  python _状态/核成交_本页案例.py 定级探需
  python _状态/核成交_本页案例.py 方案报价
  python _状态/核成交_本页案例.py 价值传递 --show 40
"""
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "工具"))
sys.stdout.reconfigure(encoding="utf-8")

import 鲁班取数 as LB  # noqa: E402

CFG = {
    "定级探需": "配置_定级探需.json",
    "方案报价": "配置_方案报价.json",
    "价值传递": "配置_价值传递.json",
}

PAY = re.compile(
    r"定金|订金|交好|付了|已付|付款|转账|收到了|系统收到|截图|扫码|缴费|"
    r"拉.{0,4}群|入学|开班|上课|床铺|宿舍|退费|退定金|不来了|延期|全款|尾款"
)
SKIP = re.compile(r"\[图片\]|\[视频|\[表情|\[语音|笔记$|^\[小程序\]|撤回")
PHONE = re.compile(r"1[3-9]\d{9}")


def anchors(card, top=6):
    """从卡里挑可用于检索的原话。

    客户先、老师后 —— 老师那套话术（3+9+两年、宿舍介绍）十条会话里八条一样，
    拿去检索会命中别人的会话（凌先生那张就撞过：350 条那张被 95 条的顶掉）。
    客户的句子才是这条会话独有的。
    """
    c, s = [], []
    for it in card.get("items") or []:
        if it.get("t") != "msg":
            continue
        x = (it.get("x") or "").strip()
        if len(x) < 12 or len(x) > 90 or SKIP.search(x) or PHONE.search(x):
            continue
        (c if it.get("who") == "c" else s).append(x)
    # 客户的长句优先，其次老师的
    c.sort(key=len, reverse=True)
    s.sort(key=len, reverse=True)
    return (c[:top] + s[:top])


def find_conv(frag):
    rows = LB.q("tide_message_detail", {
        "message_text": "ilike.*%s*" % frag.replace("*", ""),
        "select": "conversation_key,message_at,message_text",
        "limit": "3",
    })
    return rows


def main():
    page = sys.argv[1] if len(sys.argv) > 1 else "定级探需"
    show = int(sys.argv[sys.argv.index("--show") + 1]) if "--show" in sys.argv else 16
    cfg = json.load(io.open(os.path.join(HERE, "配置与数据", CFG[page]), encoding="utf-8"))

    for card in cfg["cases"]:
        label = (card.get("customer") or {}).get("label") or card.get("id")
        print("=" * 26, card.get("id"), label, "｜片段 %d 条" % (card.get("total") or 0))
        key = None
        total = int(card.get("total") or 0)
        for frag in anchors(card):
            try:
                rows = find_conv(frag)
            except Exception as e:
                print("   检索失败", e)
                continue
            if not rows:
                continue
            # 一句通用话术可能命中好几条会话，取条数最接近卡片片段的那条
            best, gap = None, 10 ** 9
            for r in rows:
                k = r["conversation_key"]
                n = LB.count("tide_message_detail", {"conversation_key": "eq." + k}) or 0
                if total and abs(n - total) < gap:
                    best, gap = k, abs(n - total)
                elif not total and best is None:
                    best = k
            if best:
                key = best
                print("   锚点命中：%s（%d 条，卡片 %d 条）" % (frag[:30], LB.count("tide_message_detail", {"conversation_key": "eq." + best}) or 0, total))
                break
        if not key:
            print("   ✗ 库里搜不到这张卡的原话 → 不在质检抽样范围，核不到")
            continue
        msgs = LB.q("tide_message_detail", {
            "conversation_key": "eq." + key,
            "select": "sender_role,message_at,message_text",
            "order": "message_at.asc",
        })
        days = sorted({(m.get("message_at") or "")[:10] for m in msgs if m.get("message_at")})
        print("   全量 %d 条｜%s → %s（%d 天）" % (len(msgs), days[0], days[-1], len(days)))
        hit = [(i, "师" if m.get("sender_role") == "员工" else "客",
                (m.get("message_text") or "").replace("\n", " "))
               for i, m in enumerate(msgs) if PAY.search(m.get("message_text") or "")]
        print("   付款/入学 相关 %d 句" % len(hit))
        for i, who, t in hit[:show]:
            print("     [%3d] %s %s" % (i, who, t[:100]))


if __name__ == "__main__":
    main()
