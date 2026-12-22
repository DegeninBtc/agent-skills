#!/usr/bin/env python3
"""公众号文章项目工具：init / status / approve / check / cover / layout。只用标准库，不联网。"""
import argparse
import html
import json
import re
import struct
import sys
from datetime import date
from pathlib import Path

GATES = ["topic", "outline", "draft", "title", "final"]
RATIO, SAFE = 2.35, 1 / 2.35
FILES = {
    "01-idea.md": "# 灵感原文\n\n\n# 真正想说的一句话\n\n",
    "02-topic.md": "# 候选角度\n\n| 角度 | 读者 | 为什么由我写 | 证据 | 需求/独特/可完成 |\n|---|---|---|---|---|\n\n# 选定\n\n",
    "03-outline.md": "# 大纲（带字数配额）\n\n",
    "article.md": "",
    "facts.md": "| 说法 | 出处 | 状态 |\n|---|---|---|\n",
}
CLICHES = ["本质上", "说白了", "换句话说", "值得注意的是", "综上所述", "笔者认为", "随着AI的发展", "随着 AI 的发展", "共勉"]
VAGUE = re.compile(r"某(?:公司|用户|大厂|企业|平台|博主)")
BLANK = re.compile(r"(?<![A-Za-z0-9])[xX]{3,}(?![A-Za-z0-9])|【待[补填核][^】]*】|\bTODO\b")
IMAGE = re.compile(r"!\[([^\]]*)\]\(([^)\s]+)\)")
LINK = re.compile(r"(?<!!)\[([^\]]+)\]\((https?://[^)\s]+)\)")


def read(p):
    return p.read_text(encoding="utf-8") if p.is_file() else ""


def meta(d):
    p = d / "meta.json"
    if not p.is_file():
        sys.exit(f"{d} 不是文章项目，先运行 init")
    return json.loads(read(p))


def save(d, m):
    (d / "meta.json").write_text(json.dumps(m, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def strip_code(text):
    return re.sub(r"```.*?```", "", text, flags=re.S)


def plain(text):
    text = IMAGE.sub("", strip_code(text))
    text = LINK.sub(r"\1", text)
    return re.sub(r"[#>*`|_-]", "", text)


def count(text):
    """汉字按字计，连续的英文或数字算一个。"""
    return len(re.findall(r"[\u4e00-\u9fff]|[A-Za-z0-9][A-Za-z0-9.+'-]*", plain(text)))


def paragraphs(text):
    for block in re.split(r"\n\s*\n", strip_code(text)):
        block = block.strip()
        if block and not re.match(r"(#|\||[-*+] |\d+[.、] |>|!\[|---)", block):
            yield block


def image_size(p):
    b = p.read_bytes()
    if b[:8] == b"\x89PNG\r\n\x1a\n":
        return struct.unpack(">II", b[16:24])
    if b[:2] == b"\xff\xd8":
        i = 2
        while i + 9 < len(b):
            if b[i] != 0xFF:
                i += 1
                continue
            m = b[i + 1]
            if m == 0xFF:
                i += 1
            elif 0xC0 <= m <= 0xCF and m not in (0xC4, 0xC8, 0xCC):
                h, w = struct.unpack(">HH", b[i + 5:i + 9])
                return w, h
            elif m == 1 or 0xD0 <= m <= 0xD9:
                i += 2
            else:
                i += 2 + struct.unpack(">H", b[i + 2:i + 4])[0]
    raise ValueError("只支持 PNG 和 JPEG")


def find_cover(d):
    return next((d / f"cover.{e}" for e in ("png", "jpg", "jpeg") if (d / f"cover.{e}").is_file()), None)


def cover_report(d):
    p = find_cover(d)
    if not p:
        return None, ["缺少封面 cover.png 或 cover.jpg"]
    try:
        w, h = image_size(p)
    except (ValueError, struct.error) as e:
        return None, [f"{p.name}：{e}"]
    errs = [] if abs(w / h - RATIO) <= 0.03 else [f"封面比例 {w / h:.2f}，应为 2.35"]
    if w < 900:
        errs.append(f"封面宽 {w}px，建议至少 900px")
    left = round((w - h) / 2)
    return f"{p.name} {w}×{h}，分享安全区 x {left}–{left + h}（中间 {h}px）", errs


def check(d, stage):
    m, text = meta(d), read(d / "article.md")
    err, warn = [], []
    if not text.strip():
        return ["article.md 是空的"], []
    for x in sorted(set(BLANK.findall(plain(text)))):
        err.append(f"正文还有占位：{x}")
    n = count(text)
    lo, hi = (1500, 4000) if m["type"] == "long" else (1, 1000)
    if not lo <= n <= hi:
        (err if m["type"] == "short" else warn).append(f"字数约 {n}，目标 {lo}–{hi}")
    if n > 2000 and not re.search(r"^## ", text, re.M):
        warn.append("超过 2000 字但没有 ## 小节")
    limit = 90 if m["type"] == "long" else 70
    for p in paragraphs(text):
        if count(p) > limit:
            warn.append(f"段落 {count(p)} 字，建议断开：{plain(p)[:18]}…")
    body = plain(text)
    for c in CLICHES:
        if c in body:
            warn.append(f"套话「{c}」{body.count(c)} 次")
    if len(re.findall(r"不是[^。！？\n]{1,30}而是", body)) > 1:
        warn.append("“不是…而是…”超过 1 次")
    for x in sorted(set(VAGUE.findall(body))):
        warn.append(f"“{x}”像虚构案例，换成具体对象或删掉")
    if "我" not in body:
        warn.append("全文没有“我”，看不出作者自己的判断")
    rows = [[c.strip() for c in l.strip().strip("|").split("|")] for l in read(d / "facts.md").splitlines() if l.startswith("|")]
    rows = [r for r in rows if len(r) >= 3 and r[0] != "说法" and not set(r[0]) <= set("-: ")]
    if re.search(r"\d", body) and not rows:
        warn.append("正文有数字，但 facts.md 没有记录")
    for r in rows:
        if r[2] not in ("已核实", "用户亲历"):
            err.append(f"事实未核实：{r[0]}")
        elif r[2] == "已核实" and not r[1]:
            err.append(f"标了已核实但没写出处：{r[0]}")
    for _, src in IMAGE.findall(text):
        if not re.match(r"https?://", src) and not (d / src).is_file():
            err.append(f"图片不存在：{src}")
    if stage == "publish":
        for g in GATES[:4]:
            if g not in m["approved"] and not (g == "outline" and m["type"] == "short"):
                err.append(f"用户还没确认：{g}")
        ok = m["approved"].get("draft")
        if ok and ok["article"] != digest(text):
            err.append("正文在用户确认后改过，请用户重新确认 draft")
        t, s = m.get("title", ""), m.get("digest", "")
        if not t:
            err.append("meta.json 没有 title")
        if len(t) > 64:
            err.append(f"标题 {len(t)} 字符，超过 64")
        if not s:
            warn.append("没有摘要，后台会取正文开头")
        if len(s) > 120:
            err.append(f"摘要 {len(s)} 字符，超过 120")
        err += cover_report(d)[1]
        out = d / "wechat.html"
        if not out.is_file():
            err.append("还没生成 wechat.html")
        elif f'data-src-hash="{digest(text)}"' not in read(out):
            err.append("正文在排版后改过，重新运行 layout")
    return err, warn


def digest(text):
    import hashlib
    return hashlib.sha256(text.encode()).hexdigest()[:16]


def render(text, accent):
    """常用 Markdown 转公众号行内样式 HTML。"""
    links, base = [], "font-size:16px;line-height:1.8;color:#2b2b2b;"

    def inline(s):
        codes = []

        def keep(m):
            codes.append(html.escape(m[1]))
            return f"\x00{len(codes) - 1}\x00"

        s = html.escape(re.sub(r"`([^`]+)`", keep, s), quote=False)

        def link(m):
            links.append((m[1], m[2]))
            return f'<span style="color:{accent};">{m[1]}<sup>[{len(links)}]</sup></span>'

        s = LINK.sub(link, s)
        s = re.sub(r"\*\*(.+?)\*\*", rf'<strong style="color:{accent};">\1</strong>', s)
        s = re.sub(r"(?<!\*)\*([^*\s][^*]*)\*(?!\*)", r"<em>\1</em>", s)
        return re.sub(r"\x00(\d+)\x00", lambda m: f'<code style="background:#f4f2ee;padding:2px 5px;border-radius:3px;font-size:14px;">{codes[int(m[1])]}</code>', s)

    out, lines, i = [], text.replace("\r\n", "\n").split("\n"), 0
    special = re.compile(r"#{1,6} |```|>|[-*+] |\d+\. |\||!\[|(?:-{3,}|\*{3,})\s*$")
    while i < len(lines):
        l = lines[i].strip()
        if not l:
            i += 1
        elif l.startswith("```"):
            j = i + 1
            while j < len(lines) and not lines[j].strip().startswith("```"):
                j += 1
            code = "<br>".join(html.escape(x).replace(" ", "&nbsp;") for x in lines[i + 1:j])
            out.append(f'<section style="margin:18px 0;padding:14px;background:#f4f2ee;border-radius:6px;font-family:Menlo,Consolas,monospace;font-size:13px;line-height:1.6;overflow-x:auto;">{code}</section>')
            i = j + 1
        elif m := re.match(r"(#{1,6}) (.+)", l):
            if len(m[1]) == 1 and not out:
                pass  # 首个一级标题就是文章标题，后台单独填写
            elif len(m[1]) <= 2:
                out.append(f'<h2 style="margin:36px 0 16px;padding-left:10px;border-left:4px solid {accent};font-size:20px;line-height:1.4;color:#1a1a1a;">{inline(m[2])}</h2>')
            else:
                out.append(f'<h3 style="margin:26px 0 12px;font-size:17px;line-height:1.5;color:#1a1a1a;">{inline(m[2])}</h3>')
            i += 1
        elif m := IMAGE.match(l):
            name, alt = html.escape(m[2]), html.escape(m[1])
            out.append(f'<section style="margin:20px 0;padding:22px 12px;border:1px dashed {accent};text-align:center;font-size:14px;color:{accent};" data-image="{name}">【在此上传图片：{name}】<br>{alt}</section>')
            i += 1
        elif re.match(r"(?:-{3,}|\*{3,})\s*$", l):
            out.append('<section style="margin:28px auto;width:40%;border-top:1px solid #ddd;"></section>')
            i += 1
        elif l.startswith(">"):
            q = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                q.append(inline(lines[i].strip()[1:].strip()))
                i += 1
            out.append(f'<blockquote style="margin:18px 0;padding:12px 16px;background:#faf8f4;border-left:3px solid {accent};{base}font-size:15px;">{"<br>".join(q)}</blockquote>')
        elif l.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                r = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-+:?", c) for c in r):
                    rows.append(r)
                i += 1
            trs = ""
            for k, r in enumerate(rows):
                tag, st = ("th", "background:#f4f2ee;font-weight:bold;") if k == 0 else ("td", "")
                trs += "<tr>" + "".join(f'<{tag} style="border:1px solid #ddd;padding:8px;font-size:14px;line-height:1.6;text-align:left;{st}">{inline(c)}</{tag}>' for c in r) + "</tr>"
            out.append(f'<table style="width:100%;margin:18px 0;border-collapse:collapse;color:#2b2b2b;">{trs}</table>')
        elif re.match(r"[-*+] |\d+\. ", l):
            tag, pat = ("ol", r"\d+\. ") if l[0].isdigit() else ("ul", r"[-*+] ")
            items = []
            while i < len(lines) and re.match(pat, lines[i].strip()):
                items.append(inline(re.sub(pat, "", lines[i].strip(), count=1)))
                i += 1
            lis = "".join(f'<li style="margin:6px 0;">{x}</li>' for x in items)
            out.append(f'<{tag} style="margin:14px 0;padding-left:24px;{base}">{lis}</{tag}>')
        else:
            para = [l]
            i += 1
            while i < len(lines) and lines[i].strip() and not special.match(lines[i].strip()):
                para.append(lines[i].strip())
                i += 1
            out.append(f'<p style="margin:16px 0;{base}">{"<br>".join(inline(x) for x in para)}</p>')
    if links:
        refs = "<br>".join(f"[{k}] {t}：{u}" for k, (t, u) in enumerate(links, 1))
        out.append(f'<section style="margin:32px 0 0;font-size:13px;line-height:1.8;color:#777;word-break:break-all;">参考链接<br>{refs}</section>')
    return "\n".join(out)


PAGE = """<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><style>body{{margin:0;background:#eceae5;font-family:-apple-system,"PingFang SC","Microsoft YaHei",sans-serif}}
.bar{{position:sticky;top:0;display:flex;gap:12px;align-items:center;flex-wrap:wrap;padding:12px 16px;background:#fff;border-bottom:1px solid #ddd;font-size:14px}}
button{{padding:9px 16px;border:0;border-radius:6px;background:{accent};color:#fff;font-size:14px;cursor:pointer}}
main{{box-sizing:border-box;max-width:677px;margin:20px auto;padding:20px;background:#fff}}h1{{font-size:22px;line-height:1.4}}</style></head>
<body data-src-hash="{hash}"><div class="bar"><button id="b">复制到公众号</button><span id="s" role="status">共 {images} 张图需要在后台上传</span></div>
<main><h1>{title}</h1><div id="a">
{body}
</div></main><script>
const a=document.getElementById('a'),s=document.getElementById('s');
document.getElementById('b').onclick=async()=>{{try{{await navigator.clipboard.write([new ClipboardItem({{
'text/html':new Blob([a.innerHTML],{{type:'text/html'}}),'text/plain':new Blob([a.innerText],{{type:'text/plain'}})}})]);
s.textContent='已复制，粘贴到公众号正文，再按占位框上传图片';}}catch(e){{const r=document.createRange();r.selectNodeContents(a);
const g=getSelection();g.removeAllRanges();g.addRange(r);const ok=document.execCommand('copy');g.removeAllRanges();
s.textContent=ok?'已复制，粘贴到公众号正文，再按占位框上传图片':'复制失败，请手动全选正文复制';}}}};
</script></body></html>
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("init", "status", "approve", "check", "cover", "layout"):
        p = sub.add_parser(name)
        p.add_argument("dir", type=Path)
        if name == "init":
            p.add_argument("--title", default="")
            p.add_argument("--type", choices=["long", "short"], default="long")
        elif name == "approve":
            p.add_argument("gate", choices=GATES)
        elif name == "check":
            p.add_argument("--stage", choices=["draft", "publish"], default="draft")
        elif name == "layout":
            p.add_argument("--accent", default="#b5402f")
    a = ap.parse_args()
    d = a.dir
    if a.cmd == "init":
        if (d / "meta.json").exists():
            sys.exit(f"{d} 已经存在，用 status 查看进度")
        (d / "images").mkdir(parents=True, exist_ok=True)
        for f, t in FILES.items():
            if not (d / f).exists():
                (d / f).write_text(t, encoding="utf-8")
        save(d, {"working_title": a.title, "type": a.type, "created": str(date.today()), "title": "", "digest": "", "cover_text": "", "approved": {}})
        print(f"已建立 {d}")
        return 0
    m = meta(d)
    if a.cmd == "approve":
        if a.gate == "draft" and check(d, "draft")[0]:
            sys.exit("正文还有错误，先运行 check")
        if a.gate == "title" and not m.get("title"):
            sys.exit("先把用户选定的标题写进 meta.json")
        if a.gate == "final" and check(d, "publish")[0]:
            sys.exit("发布检查没通过，先运行 check --stage publish")
        m["approved"][a.gate] = {"date": str(date.today()), "article": digest(read(d / "article.md"))}
        save(d, m)
        print(f"已记录用户确认：{a.gate}")
        return 0
    if a.cmd == "status":
        text = read(d / "article.md")
        print(f"{m.get('title') or m['working_title'] or d.name}（{m['type']}，约 {count(text)} 字）")
        for g in GATES:
            print(("  ✓ " if g in m["approved"] else "  · ") + g + (f"  {m['approved'][g]['date']}" if g in m["approved"] else ""))
        ok = m["approved"].get("draft")
        if ok and ok["article"] != digest(text):
            print("  ! 正文在用户确认后又改过，请重新确认 draft")
        stale = [g for g in ("draft", "final") if g in m["approved"] and m["approved"][g]["article"] != digest(text)]
        todo = [g for g in GATES if (g not in m["approved"] or g in stale) and not (g == "outline" and m["type"] == "short")]
        print("下一个确认点：" + (todo[0] if todo else "无，可以分发和复盘"))
        return 0
    if a.cmd == "cover":
        info, errs = cover_report(d)
        if info:
            print(info)
        print(*("错误：" + e for e in errs), sep="\n") if errs else print("比例通过。请裁出安全区，用眼睛确认关键词完整")
        return bool(errs)
    if a.cmd == "layout":
        if not re.fullmatch(r"#[0-9a-fA-F]{6}", a.accent):
            sys.exit("--accent 要写成 #rrggbb")
        text = read(d / "article.md")
        if not text.strip():
            sys.exit("article.md 是空的")
        body = render(text, a.accent)
        title = html.escape(m.get("title") or m["working_title"] or "未定标题")
        (d / "wechat.html").write_text(PAGE.format(title=title, accent=a.accent, hash=digest(text), images=body.count("data-image="), body=body), encoding="utf-8")
        print(f"已生成 {d / 'wechat.html'}")
        return 0
    err, warn = check(d, a.stage)
    print(*("错误：" + e for e in err), *("警告：" + w for w in warn), sep="\n")
    print(f"{'未通过' if err else '通过'}：{len(err)} 个错误，{len(warn)} 个警告")
    return bool(err)


if __name__ == "__main__":
    sys.exit(main())
