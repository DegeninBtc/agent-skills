#!/usr/bin/env python3
"""Offline editorial checks for a short Markdown or plain text draft."""
import argparse
import re
from pathlib import Path

GAP = re.compile(
    r"(?<![A-Za-z0-9_])(?:x{3,}|tbd|todo)(?![A-Za-z0-9_])|"
    r"【(?:待补|待核|待确认|此处|插入)[^】]*】|"
    r"〔图位[^〕]*〕|\{\{[^{}\n]+\}\}|（待(?:补|核实|确认)[^）]*）",
    re.I,
)
FENCE = re.compile(r"^\s*([~]{3,}|[\x60]{3,})")
LINK = re.compile(r"(!?)\[([^\]]*)\]\([^()\n]*\)")


def check(text, limit=None):
    title, count, issues, fence, seen = "", 0, [], "", False
    for num, raw in enumerate(text.splitlines(), 1):
        s = raw.strip()
        if not s:
            continue
        if fence:
            if re.fullmatch(re.escape(fence[0]) + "{%d,}" % len(fence), s):
                fence = ""
            else:
                count += len("".join(raw.split()))
            continue
        fm = FENCE.match(s)
        if fm:
            fence, seen = fm[1], True
            continue
        is_title = not seen and s.startswith("# ")
        seen = True
        visible = LINK.sub(lambda m: "" if m[1] else m[2], s)
        plain = re.sub(r"\x60+[^\x60]*\x60+", "", visible)
        for match in GAP.finditer(plain):
            issues.append(f"第 {num} 行疑似留空 {match[0][:36]}")
        if is_title:
            title = s[2:].strip()
            continue
        if re.fullmatch(r"\|?[\-: |]+\|?", visible) and "-" in visible:
            continue
        visible = re.sub(r"^(?:#{1,6}|>|[-+*]|\d+[.)])\s+", "", visible)
        visible = re.sub(r"[*]{2}|__|\x60+", "", visible)
        if visible.strip().startswith("|") and visible.strip().endswith("|"):
            visible = visible.replace("|", "")
        count += len("".join(visible.split()))
    if fence:
        issues.append("代码围栏尚未闭合")
    if not count:
        issues.append("没有正文")
    if limit is not None and count > limit:
        issues.append(f"超过目标 {count - limit} 个字符")
    return title, count, issues


def main():
    ap = argparse.ArgumentParser(description="检查 Markdown 稿件的留空和估算长度")
    ap.add_argument("file", type=Path)
    ap.add_argument("--limit", type=int)
    args = ap.parse_args()
    if args.limit is not None and args.limit <= 0:
        ap.error("--limit 必须为正整数")
    try:
        result = check(args.file.read_text(encoding="utf-8-sig"), args.limit)
    except (OSError, UnicodeError) as error:
        ap.error(str(error))
    title, count, issues = result
    print(f"标题 {len(title)} 字符，正文约 {count} 个非空白字符（含标点，不计首行一级标题、常见标记及图片）")
    for issue in issues:
        print(issue)
    return int(bool(issues))


if __name__ == "__main__":
    raise SystemExit(main())
