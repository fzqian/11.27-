# -*- coding: utf-8 -*-
"""删掉页面里两类冗余：
  A. 两张「案例卡」整块（figure#live1 / #live2 的聊天区 + 外层 article.qcard + 它们上方的编号条）
  B. 四条纯装饰编号（P01 页面头部 / P02 参考话术区 / P04 刘先生·成都 / P05 王先生·河南）

保留：P04/P05/P13 的对照卡本体（article.xr）、#gradezone。
幂等：连跑两次，第二次所有锚点都找不到 → 报「已完成」并原样退出。

用法： python _状态/删案例卡与编号条.py [--dry]
"""
import io, os, re, sys, hashlib, json, shutil, time

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(HERE, "定级探需(可用于案例分享).html")
REC = os.path.join(HERE, "_状态", "写入记录.json")
DRY = "--dry" in sys.argv

page = io.open(PAGE, encoding="utf-8").read()
orig = page
log = []


def cut(start_anchor, end_anchor, label, after=0):
    """删除 [start_anchor 位置, end_anchor 位置)。"""
    global page
    i = page.find(start_anchor, after)
    if i < 0:
        log.append("· 跳过 %s（找不到起点）" % label)
        return False
    j = page.find(end_anchor, i)
    if j < 0:
        log.append("· 跳过 %s（找不到终点）" % label)
        return False
    removed = j - i
    page = page[:i] + page[j:]
    log.append("✓ %s：删 %d 字符" % (label, removed))
    return True


def drop(anchor, end_anchor, label, after=0):
    return cut(anchor, end_anchor, label, after)


# ── A1. 案例卡 1（刘先生·成都）：P03 编号条 + article#m1 + figure#live1 的聊天区
i = page.find('<article id="m1"')
if i > 0:
    sec = page.find('<section class="xref xref-auto" data-for="刘先生·成都">', i)
    p03 = page.rfind('<div data-ptag="1"', 0, i)
    st = p03 if p03 > 0 else i
    log.append("✓ 案例卡1：删 %d 字符（含 P03 编号条与 figure#live1）" % (sec - st))
    page = page[:st] + page[sec:]
else:
    log.append("· 跳过 案例卡1（已删过）")

# ── A2. 案例卡 2（曾先生）：P12 编号条 + article#m2 + figure#live2 的聊天区
i = page.find('<article id="m2"')
if i > 0:
    sec = page.find('<section class="xref xref-auto" data-for="曾先生">', i)
    p12 = page.rfind('<div data-ptag="1"', 0, i)
    st = p12 if p12 > 0 else i
    log.append("✓ 案例卡2：删 %d 字符（含 P12 编号条与 figure#live2）" % (sec - st))
    page = page[:st] + page[sec:]
else:
    log.append("· 跳过 案例卡2（已删过）")

# ── A3. 两张卡删完，留下两处 </section></figure>\n</article>，收成 </section>
n = 0
while True:
    k = page.find("</section></figure>")
    if k < 0:
        break
    tail = page[k + len("</section></figure>"):]
    if tail.startswith("\n</article>"):
        page = page[:k] + "</section>" + tail[len("\n</article>"):]
        n += 1
    else:
        break
log.append("✓ 收口 </section></figure></article> × %d" % n)

# ── B1. P01 页面头部编号（只在 header.hero 里找，绝不能越界到页脚 .eyebrow）
h0 = page.find('<header class="hero">')
h1 = page.find('</header>', h0) if h0 >= 0 else -1
if h0 >= 0 and h1 > h0:
    seg = page[h0:h1]
    a = seg.find('<span data-ptag="1"')
    b1 = seg.find('<div class="eyebrow">')
    if 0 <= a < b1:
        page = page[:h0 + a] + page[h0 + b1:]
        log.append("✓ P01 编号条：删 %d 字符" % (b1 - a))
    else:
        log.append("· 跳过 P01（已删过）")
else:
    log.append("· 跳过 P01（找不到 header.hero）")

# ── B2. P02 参考话术区编号（限定在 sec-head 这一个 div 内）
h = page.find('<div class="sec-head rv">')
if h >= 0:
    h_end = page.find('</h2></div>', h)
    if h_end > h:
        seg = page[h:h_end]
        a = seg.find('<span data-ptag="1"')
        b2 = seg.find('<div class="sec-no">')
        if 0 <= a < b2:
            page = page[:h + a] + page[h + b2:]
            log.append("✓ P02 编号条：删 %d 字符" % (b2 - a))
        else:
            log.append("· 跳过 P02（已删过）")
    else:
        log.append("· 跳过 P02（sec-head 未闭合）")
else:
    log.append("· 跳过 P02（找不到 sec-head）")

# ── B3/B4. P04、P05 的 xref-hd（黑条头）
#     必须卡在「本 section 的 xref-hd → 本 section 的 xref-body」之间，
#     否则第二次跑会误吃下一个 section 的头。
for who in ("刘先生·成都", "王先生·河南"):
    i = page.find('<section class="xref xref-auto" data-for="%s">' % who)
    if i < 0:
        log.append("· 跳过 %s 的 xref-hd（找不到 section）" % who)
        continue
    b3 = page.find('<div class="xref-body">', i)
    a = page.find('<div class="xref-hd">', i)
    if b3 > i and i < a < b3 and (b3 - a) < 3000:
        page = page[:a] + page[b3:]
        log.append("✓ %s 的 xref-hd：删 %d 字符" % (who, b3 - a))
    else:
        log.append("· 跳过 %s 的 xref-hd（已删过或越界）" % who)

# ── 收尾：清掉多余空行（连续 3 个以上换行压成 2 个）
page = re.sub(r"\n{4,}", "\n\n\n", page)

print("\n".join(log))
print("\n字符数 %d → %d" % (len(orig), len(page)))

if page == orig:
    print("无改动，退出。")
    sys.exit(0)

if DRY:
    out = PAGE + ".dry"
    io.open(out, "w", encoding="utf-8").write(page)
    print("dry-run 写到", out)
    sys.exit(0)

# 大幅度删除保护：一次删超过 7 万字符说明锚点跑飞了，拒绝落盘
if len(orig) - len(page) > 70000:
    print("✗ 本次要删 %d 字符，超出安全阈值，已中止（未写文件）" % (len(orig) - len(page)))
    sys.exit(3)

# 备份（脚本自身再保一份，双保险）
bk = os.path.join(HERE, "_备份", "删案例卡与编号条_%s" % time.strftime("%Y%m%d-%H%M%S"))
os.makedirs(bk, exist_ok=True)
shutil.copy2(PAGE, os.path.join(bk, "定级探需.改前.html.bak"))

io.open(PAGE, "w", encoding="utf-8").write(page)
print("已写入；备份", bk)

# 更新写入基线（走 写入守护，格式与其他脚本一致）
sys.path.insert(0, os.path.join(HERE, "工具"))
try:
    import 写入守护 as guard
    guard.record(PAGE, note="删案例卡与编号条")
    print("基线已记录", guard.md5(PAGE))
except Exception as e:
    print("基线记录失败：", e)
