# -*- coding: utf-8 -*-
"""定级探需页三张正例卡 —— 回到鲁班全量会话里核成交。

页面里的卡是脱敏后的片段（130/216/350 条），成交与否得看整条会话有没有付款/入学。
做法：拿卡里足够独特的一句原文，在 tide_message_detail 里 ilike 找出 conversation_key，
再把整条会话拉下来（可能比页面上长），在整条里找成交证据句。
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

# 每张卡取一句最独特的原话做锚点
ANCHOR = {
    "曲先生": "行~兄弟咱这边从课程内容，证书区别，学费价格，还有就业这块儿一一和你介绍一下",
    "艾先生": "并邀请了龙容城进校上公开课来着",
    "凌先生": "我付一下订金",
}

PAY = re.compile(
    r"定金|订金|交好|付了|已付|付款|转账|收到|截图|扫码|缴费|交了钱|"
    r"拉.{0,4}群|入学|开课|录取|尾款|全款|学费.{0,6}(交|付)|"
    r"退费|退定金|不来了|延期"
)


def find_conv(frag):
    """用原话片段找 conversation_key。"""
    p = {"message_text": "ilike.*%s*" % frag, "select": "msgid,conversation_key,sender_role,message_at,message_text"}
    rows = LB.q("tide_message_detail", dict(p, **{"limit": "5"}))
    return rows


def full_conv(key):
    p = {
        "conversation_key": "eq." + key,
        "select": "msgid,sender_role,message_at,message_text",
        "order": "message_at.asc",
    }
    return LB.q("tide_message_detail", p)


def main():
    only = sys.argv[1] if len(sys.argv) > 1 else ""
    for name, frag in ANCHOR.items():
        if only and only not in name:
            continue
        print("=" * 24, name)
        try:
            rows = find_conv(frag)
        except Exception as e:
            print("  查询失败：", e)
            continue
        if not rows:
            print("  库里搜不到这句话 → 该卡不是鲁班抽样会话，核不到")
            continue
        key = rows[0]["conversation_key"]
        msgs = full_conv(key)
        days = sorted({(m.get("message_at") or "")[:10] for m in msgs if m.get("message_at")})
        print("  会话 %s｜%d 条｜%s → %s（%d 天）" % (key[:18], len(msgs), days[0] if days else "", days[-1] if days else "", len(days)))
        hit = []
        for i, m in enumerate(msgs):
            t = (m.get("message_text") or "").replace("\n", " ")
            if PAY.search(t):
                hit.append((i, "师" if m.get("sender_role") == "员工" else "客", t))
        print("  付款/入学相关 %d 句：" % len(hit))
        for i, who, t in hit[:24]:
            print("   [%3d] %s %s" % (i, who, t[:110]))
        # 会话末尾
        print("  末 6 条：")
        for m in msgs[-6:]:
            print("     %s %s" % ("师" if m.get("sender_role") == "员工" else "客",
                                  (m.get("message_text") or "")[:90].replace("\n", " ")))


if __name__ == "__main__":
    main()
