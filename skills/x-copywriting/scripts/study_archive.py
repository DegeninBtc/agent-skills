#!/usr/bin/env python3
"""读推文归档，比较不同写法的相对曝光。只用标准库，只读本地文件。

支持的行格式（序号开头，字段用 ｜ 分隔，可带 Markdown 加粗和反斜杠转义）：
  00001 ｜ 2026-12-15 19:56 EST（2026-12-16 08:56 北京）｜ [原创] ｜ 曝光 4,604 / 赞 47 ｜ 链接 ｜ 正文

相对曝光 = 这条的曝光 ÷ 前后各 25 条主帖的曝光中位数，用来抵消账号涨粉的影响。
结果只说明相关，不说明因果。
"""
import argparse
import json
import math
import random
import re
import statistics
import sys
from pathlib import Path

WINDOW = 25
START = re.compile(r"\n(?=\**\d{4,5} ?｜ ?\d{4}-\d\d-\d\d)")
HEAD = re.compile(
    r"\**(?P<no>\d{4,5}) ?｜ ?(?P<local>\d{4}-\d\d-\d\d \d\d:\d\d)[^（｜]*"
    r"(?:（(?P<bj>\d{4}-\d\d-\d\d \d\d:\d\d)[^）]*）)? ?｜ ?\[(?P<type>[^\]]+)\] ?｜ ?"
    r"曝光 (?P<views>[\d,]+) / 赞 (?P<likes>[\d,]+)(?P<rest>.*)", re.S)
TYPES = {"original": "原创", "quote": "引用", "reply": "回复", "retweet": "转发"}
CUT = re.compile(r"【引用帖|【续自|｜ 引用原帖|\*\*▸ 引用原帖|\n#{1,4} |\n第[一二三四五六]、")

FEATURES = {
    "写清工具链（A → B → C 或 A + B + C）": r"→.*→|\+.*\+",
    "写明开源或免费": r"开源|免费|白嫖",
    "指向评论区资源": r"评论区|首评",
    "写出耗时": r"\d+\s*(?:小时|分钟|天|秒)",
    "写出金额": r"\d[\d.,]*\s*(?:美元|美金|刀|元|块)|[$¥]\s?\d",
    "纯代码或零素材": r"纯代码|零外部|无外部|没有任何外部",
    "惊叹词起手": r"\A\W*(?:卧槽|我靠|牛逼|炸裂|太|绝了|疯|离谱|这就有点|你敢信)",
    "拿知名作品对标": r"GTA|皮克斯|好莱坞|迪士尼|黑神话|3A|电影级|任天堂|塞尔达",
    "问句结尾": r"[？?]\W*\Z",
    "「不是…而是…」": r"不是.{1,25}而是",
}


def number(text):
    return int(text.replace(",", ""))


def parse(path):
    text = re.sub(r"\\([^\w\s])", r"\1", path.read_text(encoding="utf-8"))
    posts, broken = {}, []
    for chunk in START.split("\n" + text)[1:]:
        match = HEAD.match(chunk)
        if not match:
            broken.append(chunk[:60].replace("\n", " "))
            continue
        rest = match["rest"]
        link = re.search(r"https?://(?:x|twitter)\.com/\w+/status/\d+", rest)
        tags = "".join(re.findall(r"\[(?:含[^\]]*|贴他人[^\]]*)\]", rest[:400]))
        body = CUT.split(rest)[0]
        body = re.sub(r"https?://\S+|\[(?:含[^\]]*|贴他人[^\]]*)\]|链接：|\*\*", "", body)
        post = {
            "no": match["no"], "time": match["bj"] or match["local"],
            "type": TYPES.get(match["type"], match["type"]),
            "views": number(match["views"]), "likes": number(match["likes"]),
            "url": link[0] if link else "", "tags": tags, "text": body.strip(" ｜\n"),
        }
        key = post["url"] or (path.name, post["no"])
        if key not in posts or len(post["text"]) > len(posts[key]["text"]):
            posts[key] = post
    return posts, broken


def media(post):
    tags = post["tags"]
    for label, mark in (("他人视频", "贴他人视频"), ("自有视频", "含视频"), ("GIF", "GIF"), ("图片", "含图片")):
        if mark in tags:
            return label
    return "纯文字"


def length(post):
    return len(re.sub(r"\s", "", post["text"]))


def add_reach(posts):
    """需在全部主帖上计算，再做筛选，否则基线会变。"""
    views = [p["views"] for p in posts]
    for i, post in enumerate(posts):
        near = views[max(0, i - WINDOW):i] + views[i + 1:i + 1 + WINDOW]
        post["reach"] = post["views"] / max(statistics.median(near), 1)


def summary(posts):
    reach = [p["reach"] for p in posts]
    return {"n": len(posts), "median": round(statistics.median(reach), 2),
            "over3x": round(sum(r >= 3 for r in reach) / len(reach), 2)}


def ratio(yes, no, rng, rounds=1000):
    """两组相对曝光的几何均值之比，附自助法 95% 区间。"""
    a, b = ([math.log(p["reach"] + 0.01) for p in group] for group in (yes, no))
    draws = sorted(statistics.fmean(rng.choices(a, k=len(a))) - statistics.fmean(rng.choices(b, k=len(b)))
                   for _ in range(rounds))
    return [round(math.exp(v), 2) for v in
            (statistics.fmean(a) - statistics.fmean(b), draws[int(rounds * .025)], draws[int(rounds * .975)])]


def study(posts, minimum):
    rng = random.Random(0)
    groups = {"类型": lambda p: p["type"], "媒体": media,
              "正文字数": lambda p: next(name for top, name in (
                  (20, "1–20"), (60, "21–60"), (100, "61–100"), (150, "101–150"), (220, "151–220"),
                  (300, "221–300"), (450, "301–450"), (math.inf, "451+")) if length(p) <= top)}
    result = {"总体": summary(posts)}
    for title, key in groups.items():
        table = {}
        for post in posts:
            table.setdefault(key(post), []).append(post)
        names = sorted(table, key=lambda k: (int(re.match(r"\d+", k)[0]) if re.match(r"\d", k) else 0, -len(table[k])))
        result[title] = {k: summary(table[k]) for k in names if len(table[k]) >= minimum}
    result["写法"] = {}
    for name, pattern in FEATURES.items():
        yes = [p for p in posts if re.search(pattern, p["text"], re.S)]
        no = [p for p in posts if not re.search(pattern, p["text"], re.S)]
        if min(len(yes), len(no)) >= minimum:
            value, low, high = ratio(yes, no, rng)
            result["写法"][name] = {**summary(yes), "ratio": value, "low": low, "high": high}
    return result


def show(result):
    for title, rows in result.items():
        if title == "总体":
            print(f"样本 {rows['n']} 条主帖")
            continue
        print(f"\n{title}")
        for name, row in rows.items():
            line = f"  {name}　n={row['n']}　相对曝光中位 {row['median']}　三倍以上 {row['over3x']:.0%}"
            if "ratio" in row:
                clear = "" if row["low"] > 1 or row["high"] < 1 else "　看不出差别"
                line += f"　对比未用 ×{row['ratio']}（{row['low']}–{row['high']}）{clear}"
            print(line)


def main():
    ap = argparse.ArgumentParser(description="比较归档里不同写法的相对曝光")
    ap.add_argument("files", nargs="+", type=Path)
    ap.add_argument("--since", default="", help="只统计这一天及以后，如 2026-11-01")
    ap.add_argument("--media", choices=["他人视频", "自有视频", "图片", "GIF", "纯文字"], help="只看一种媒体")
    ap.add_argument("--top", type=int, default=0, help="列出相对曝光最高的 N 条")
    ap.add_argument("--min", type=int, default=12, help="每组至少多少条才显示，默认 12")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    posts = {}
    for path in args.files:
        found, broken = parse(path)
        posts.update({k: v for k, v in found.items() if k not in posts or len(v["text"]) > len(posts[k]["text"])})
        numbers = sorted({int(p["no"]) for p in found.values()})
        gaps = [f"{a}→{b}" for a, b in zip(numbers, numbers[1:]) if b - a > 1]
        print(f"{path.name}：读到 {len(found)} 条，编号 {numbers[0] if numbers else '-'}–{numbers[-1] if numbers else '-'}"
              f"，断号 {'、'.join(gaps[:5]) or '无'}，无法解析 {len(broken)} 条", file=sys.stderr)
        for line in broken[:3]:
            print(f"  检查这一行是否被截断：{line}", file=sys.stderr)
    main_posts = sorted((p for p in posts.values() if re.match("原创|引用", p["type"])),
                        key=lambda p: (p["time"], p["no"]))
    if len(main_posts) < 2:
        ap.error("没有读到足够的主帖，请核对行格式。")
    add_reach(main_posts)
    chosen = [p for p in main_posts if p["time"] >= args.since and args.media in (None, media(p))]
    if not chosen:
        ap.error("筛选后没有主帖。")
    result = study(chosen, args.min)
    top = sorted(chosen, key=lambda p: -p["reach"])[:args.top]
    if args.json:
        print(json.dumps({"study": result, "top": top}, ensure_ascii=False, indent=1))
        return
    show(result)
    for post in top:
        print(f"\n×{post['reach']:.0f}　曝光 {post['views']:,}　{post['type']}·{media(post)}　{post['url']}\n  {post['text'][:120]}")


if __name__ == "__main__":
    main()
