# -*- coding: utf-8 -*-
"""去掉所有页面上的线索号。

处理四类：
  1. HTML 标签：card-id / xr-id 里的「线索 NNNNNN」整块删除
  2. 正文句子：「（线索 NNNNNN）」删括号、「线索 NNNNNN · 」删前缀
  3. 说明文案：把「线索 ID 可回系统核对」这类改成不带线索的说法
  4. 内嵌 JSON：bad 对象的键、groups[no].bad 一起改名，teacher/customer 字段删除

只改这些，其他字节不动。运行后可反复跑，幂等。
"""
import io, os, re, json, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

PAGES = ["index.html", "价值传递(可用于案例分享).html",
         "价值传递-正反对照(可用于案例分享).html", "招生谈单题库.html",
         "_归档/旧首页/index.html"]

DRY = "--dry" in sys.argv


def fix_html(s):
    n = {}

    # 1) 整块小标签
    for cls in ("card-id", "xr-id"):
        pat = re.compile(r'\s*<span class="%s">\s*线索\s*\d{6}\s*</span>' % cls)
        s, k = pat.subn("", s)
        n[cls] = k

    # 2) 正文句子里的括号与前缀（全角 / 半角括号）
    pat = re.compile(r'[（(]线索\s*\d{6}[）)]')
    s, k = pat.subn("", s)
    n["括号"] = k

    pat = re.compile(r'线索\s*\d{6}\s*[·・]\s*')
    s, k = pat.subn("", s)
    n["前缀"] = k

    # 2b) 「01 组（168584）」→「01 组」
    pat = re.compile(r'(\d{1,2})\s*组[（(]\s*\d{6}\s*[）)]')
    s, k = pat.subn(r'\1 组', s)
    n["组号括号"] = k

    # 3) 文案
    texts = [
        (" · 线索 ID 可回系统核对", ""),
        ("，凭线索 ID 可回系统检索", ""),
        ("，按线索 ID 可逐条回系统核对", ""),
    ]
    for a, b in texts:
        if a in s:
            s = s.replace(a, b)
            n["文案" + a[:6].strip()] = 1

    return s, n


def fix_json(s):
    """bad 键改名、groups.bad 跟着改、删 teacher/customer。返回 (新串, 说明)"""
    m = re.search(r'(<script type="application/json" id="xfData">)(.*?)(</script>)', s, re.S)
    if not m:
        return s, None
    d = json.loads(m.group(2))

    old_keys = list(d.get("bad", {}).keys())
    rename, i = {}, 0
    for k in old_keys:
        if re.fullmatch(r"\d{6}", str(k)):
            i += 1
            rename[k] = "b%02d" % i

    new_bad = {}
    for k, v in d.get("bad", {}).items():
        new_bad[rename.get(k, k)] = v
    d["bad"] = new_bad

    dropped = 0
    for no, g in d.get("groups", {}).items():
        if str(g.get("bad")) in rename:
            g["bad"] = rename[str(g["bad"])]
        for f in ("teacher", "customer"):
            if f in g:
                g.pop(f)
                dropped += 1

    out = json.dumps(d, ensure_ascii=False, separators=(",", ":"))
    return s[:m.start(2)] + out + s[m.end(2):], (len(rename), dropped)


def main():
    for p in PAGES:
        if not os.path.exists(p):
            continue
        s = io.open(p, encoding="utf-8").read()
        before = len(s.encode("utf-8"))

        s, detail = fix_html(s)
        s, jd = fix_json(s)

        # 自检：确认再无「线索 + 6 位数字」
        left = re.findall(r"线索\s*(?:ID)?\s*[·・]?\s*\d{6}", s)
        print("%-44s %d→%d 字节 | %s | JSON %s | 残留 %d"
              % (p, before, len(s.encode('utf-8')),
                 " ".join("%s%d" % (k, v) for k, v in detail.items() if v) or "-",
                 ("键改名 %d、删字段 %d" % jd) if jd else "无", len(left)))
        if left:
            print("    ! 残留样例:", left[:3])

        if not DRY:
            io.open(p, "w", encoding="utf-8", newline="").write(s)


if __name__ == "__main__":
    main()
