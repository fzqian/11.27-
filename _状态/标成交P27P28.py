# -*- coding: utf-8 -*-
"""给四问卡 P27 / P28 补「✓ 已成交」胶囊（P26 已有）。

幂等：两处都已存在 xr-deal 则跳过；只做字符串插入，不重建任何块。
依据：两条 conversation_key 均在 _状态/_成交池.json 的 279 个已成交会话内。
"""
import io
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(HERE, "定级探需(可用于案例分享).html")

CARDS = [
    dict(
        no="P27", who="客户·深圳", n="完整 217 条",
        tip="11-09 客户「今年没空线下过来，明年 6 月份吧来三个月线下」；该会话在成交池（279 个已成交会话）内",
    ),
    dict(
        no="P28", who="客户·在职转行", n="完整 519 条",
        tip="客户「健身一年、想考个证转行、现在在职」；该会话在成交池（279 个已成交会话）内",
    ),
]


def span(c):
    return ('<span class="xr-deal" title="%s">✓ 已成交</span>' % c["tip"])


def main():
    dry = "--dry" in sys.argv
    page = io.open(PAGE, encoding="utf-8").read()
    orig_len = len(page)
    report = []

    for c in CARDS:
        span_html = span(c)

        # ① 要点版正例栏 h3
        a_old = '<div class="xr-col good"><h3>做对的样子 <span>%s · 招生老师</span></h3>' % c["who"]
        a_new = '<div class="xr-col good"><h3>做对的样子 <span>%s · 招生老师</span>%s</h3>' % (c["who"], span_html)
        # ② 完整版栏头
        b_old = '<div class="xfchd"><b>做对的样子</b><span>%s · %s</span><button' % (c["who"], c["n"])
        b_new = ('<div class="xfchd"><b>做对的样子</b><span>%s · %s</span>%s<button'
                 % (c["who"], c["n"], span_html))

        for tag, o, n in (("栏头", a_old, a_new), ("完整版栏头", b_old, b_new)):
            if n in page:
                report.append("%s %s：已标，跳过" % (c["no"], tag))
                continue
            cnt = page.count(o)
            if cnt != 1:
                print("!! %s %s 锚点命中 %d 次，中止" % (c["no"], tag, cnt))
                return 2
            page = page.replace(o, n)
            report.append("%s %s：已插入" % (c["no"], tag))

    print("\n".join(report))
    print("长度 %d -> %d" % (orig_len, len(page)))

    if dry:
        out = PAGE + ".dry"
        io.open(out, "w", encoding="utf-8").write(page)
        print("干跑写入", out)
        return 0

    io.open(PAGE, "w", encoding="utf-8").write(page)
    print("已写入", PAGE)
    return 0


if __name__ == "__main__":
    sys.exit(main())
