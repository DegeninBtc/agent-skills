#!/usr/bin/env python3
"""Build a standalone WeChat preview from a conservative Markdown subset."""
import argparse
import re
from html import escape
from pathlib import Path
from urllib.parse import urlsplit

TEMPLATE = Path(__file__).resolve().parents[1] / "assets/static-preview-template.html"
# foreground, paper, accent, shade, divider
THEMES = {
    "claude": ("#2b2824", "#fbfaf7", "#94551f", "#f6efe3", "#e7dece"),
    "openai": ("#151515", "#ffffff", "#191919", "#f6f8fa", "#e5e7eb"),
    "google": ("#202124", "#ffffff", "#155bb5", "#eaf3ff", "#dae4f0"),
}
TOKENS = re.compile(r"`([^`\n]+)`|\*\*([^*\n]+)\*\*|(!?)\[([^\]\n]*)\]\(([^()\n]+)\)")
FENCE = re.compile(r"^(`{3,}|~{3,}).*$")
HEADING = re.compile(r"^(#{1,6})\s+(.+)$")
BULLET = re.compile(r"^(\s*)([-+*]|\d+[.)])\s+(.+)$")


def web_link(url):
    if any(c.isspace() or ord(c) < 32 or c == "\\" for c in url):
        return False
    try:
        link = urlsplit(url)
        return link.scheme in ("https", "http") and link.hostname and link.username is None
    except ValueError:
        return False


def inline(line, accent, shade, notices):
    out, start = [], 0
    for match in TOKENS.finditer(line):
        out.append(escape(line[start:match.start()]))
        code, bold, image, label, dest = match.groups()
        if code is not None:
            out.append(f'<code style="padding:2px 4px;background:{shade};font-size:14px">{escape(code)}</code>')
        elif bold is not None:
            out.append(f'<strong style="font-weight:700;color:{accent}">{escape(bold)}</strong>')
        elif image:
            notices.add("图片需单独上传并替换文中图位。")
            out.append(f'<span style="color:{accent}">〔图位 · {escape(label or "图片")}〕</span>')
        elif web_link(dest):
            out.append(f'<a style="text-decoration:underline;color:{accent}" href="{escape(dest)}">{escape(label or dest)}</a>')
        else:
            notices.add("无法识别的链接已保留为文字。")
            out.append(escape(match[0]))
        start = match.end()
    out.append(escape(line[start:]))
    return "".join(out)


def cells(line):
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def render(source, style, include_title, fallback):
    ink, paper, accent, shade, line = THEMES[style]
    notices = set()

    def rich(s):
        return inline(s, accent, shade, notices)

    rows = source.strip().splitlines()
    title = rows[0][2:].strip() if rows and rows[0].startswith("# ") else ""
    if title and not include_title:
        rows.pop(0)
    if not "".join(rows).strip():
        raise ValueError("缺少正文，请检查原稿或使用 --include-title。")
    body = [f'<section style="max-width:677px;box-sizing:border-box;margin:0 auto;padding:22px 20px 12px;background:{paper};color:{ink};font-family:-apple-system,BlinkMacSystemFont,Segoe UI,PingFang SC,Microsoft YaHei,sans-serif;font-size:16px;line-height:1.9;letter-spacing:0.035em;overflow-wrap:anywhere;text-align:left">']
    i = 0
    while i < len(rows):
        raw = rows[i]
        s = raw.strip()
        i += 1
        if not s:
            continue
        fence = FENCE.fullmatch(s)
        heading = HEADING.fullmatch(s)
        bullet = BULLET.fullmatch(raw)
        if fence:
            marker = fence.group(1)
            code = []
            while i < len(rows) and rows[i].strip() != marker:
                code.append(rows[i])
                i += 1
            if i == len(rows):
                notices.add("存在未闭合代码块，请核对原稿。")
            i += 1
            text = escape("\n".join(code))
            body.append(f'<pre style="white-space:pre-wrap;word-break:break-all;font-size:14px;line-height:1.65;padding:12px;border-radius:6px;background:{shade}"><code>{text}</code></pre>')
        elif heading:
            level = min(3, len(heading.group(1)))
            size = (26, 21, 18)[level - 1]
            extra = {"claude": f"color:{accent}", "openai": f"border-bottom:2px solid {accent};padding-bottom:7px",
                     "google": f"color:{accent};border-left:4px solid {accent};padding-left:10px"}[style]
            top = 24 if len(body) > 1 else 0
            body.append(f'<h{level} style="font-weight:700;line-height:1.45;font-size:{size}px;margin:{top}px 0 14px;{extra}">{rich(heading.group(2))}</h{level}>')
        elif s.startswith(">"):
            quotes = [rich(s[1:].strip())]
            while i < len(rows) and rows[i].lstrip().startswith(">"):
                quotes.append(rich(rows[i].lstrip()[1:].strip()))
                i += 1
            body.append(f'<blockquote style="padding:11px 16px;margin:16px 0 22px;border-left:3px solid {accent};background:{shade};font-size:15px">{"<br>".join(quotes)}</blockquote>')
        elif bullet:
            indent, mark, content = bullet.groups()
            marker = "•" if mark in "-+*" else mark
            offset = min(4, len(indent) // 2) * 16
            body.append(f'<p style="margin:0 0 10px {offset}px;padding-left:20px;text-indent:-20px"><strong style="color:{accent}">{marker}</strong>　{rich(content)}</p>')
        elif ("|" in s and i < len(rows) and "|" in rows[i] and len(cells(s)) == len(cells(rows[i]))
              and all(re.fullmatch(r":?-{3,}:?", x) for x in cells(rows[i]))):
            table = [cells(s)]
            i += 1
            while i < len(rows) and "|" in rows[i] and len(cells(rows[i])) == len(table[0]):
                table.append(cells(rows[i]))
                i += 1
            if len(table[0]) > 4:
                notices.add("表格超过四列，请检查窄屏效果。")
            body.append('<table style="width:100%;border-collapse:collapse;table-layout:fixed;font-size:14px;line-height:1.6;margin:15px 0 22px;word-break:break-word">')
            for n, row in enumerate(table):
                tag, bg = ("td", paper) if n else ("th", shade)
                body.append("<tr>")
                for cell in row:
                    body.append(f'<{tag} style="text-align:left;padding:7px;border:1px solid {line};background:{bg}">{rich(cell)}</{tag}>')
                body.append("</tr>")
            body.append("</table>")
        else:
            body.append(f'<p style="margin:0 0 18px">{rich(s)}</p>')
    body.append("</section>")
    values = {"TITLE": escape(title or fallback), "ARTICLE_HTML": "\n".join(body),
              "NOTES": " ".join(sorted(notices)), "ACCENT": accent}
    template = TEMPLATE.read_text(encoding="utf-8")
    return re.sub(r"\{\{([A-Z_]+)\}\}", lambda m: values[m[1]], template), notices


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source", type=Path)
    cli.add_argument("-o", "--output", required=True, type=Path)
    cli.add_argument("--style", choices=THEMES, default="claude")
    cli.add_argument("--include-title", action="store_true")
    args = cli.parse_args()
    try:
        if args.output.suffix.lower() not in (".html", ".htm") or args.source.resolve() == args.output.resolve():
            cli.error("请指定与原稿不同的 .html 输出文件。")
        html, warnings = render(args.source.read_text(encoding="utf-8-sig"), args.style, args.include_title, args.source.stem)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("x", encoding="utf-8") as out:
            out.write(html)
        print(args.output.resolve())
        for warning in sorted(warnings):
            print(warning)
    except (ValueError, OSError) as error:
        cli.error(str(error))


if __name__ == "__main__":
    main()
