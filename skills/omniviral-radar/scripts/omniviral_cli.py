#!/usr/bin/env python3
"""OmniViral Radar • Free SFT adapter for X drafts, based on ayi-ai/omniviral-radar 5b933c3 (MIT)."""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import webbrowser
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path
from urllib.parse import urlsplit

from radar_view import render_editorial_html

HOME = Path.home()
ROOT = Path(__file__).resolve().parents[1]
OUTPUT = HOME / 'Documents' / 'ChatGPT' / 'X运营' / 'output' / 'X选题雷达'
MODES = ("viral", "truth", "hunt")
LABELS = {"public": "公开网页选编 · 未调用 Monid", "example": "上游离线样例 · 未重新采集", "monid": "Monid 免费接口"}

# Physical Zero-Cost Allowlist: ONLY Monid Simple Free Tools (sft) $0.00/call social endpoints.
ZERO_COST_ALLOWLIST: frozenset[tuple[str, str]] = frozenset({
    ("sft", "/free/youtube/search"),
    ("sft", "/free/youtube/video"),
    ("sft", "/free/youtube/transcript"),
    ("sft", "/free/youtube/comments"),
    ("sft", "/free/youtube/channel"),
    ("sft", "/free/youtube/channel-videos"),
    ("sft", "/free/tiktok/search"),
    ("sft", "/free/tiktok/profile"),
    ("sft", "/free/tiktok/videos"),
    ("sft", "/free/tiktok/video"),
    ("sft", "/free/tiktok/transcript"),
    ("sft", "/free/tiktok/comments"),
    ("sft", "/free/reddit/search"),
    ("sft", "/free/reddit/subreddit-posts"),
    ("sft", "/free/reddit/post"),
    ("sft", "/free/reddit/comments"),
    ("sft", "/free/reddit/user"),
})


def assert_zero_cost_endpoint(provider: str, endpoint: str) -> None:
    if (provider, endpoint) not in ZERO_COST_ALLOWLIST:
        raise PermissionError("仅允许 sft 下的三平台免费白名单")


def _extract_hook_snippet(transcript_obj: dict | None, max_chars: int = 240) -> str:
    if not transcript_obj:
        return ""
    segs = transcript_obj.get("segments") or []
    if isinstance(segs, list):
        early = [s.get("text", "").strip() for s in segs[:5] if isinstance(s, dict) and isinstance(s.get("text"), str)]
        joined = " ".join(early).strip()
        if joined:
            return joined[:max_chars]
    txt = clean(transcript_obj.get("text"), max_chars)
    return txt[:max_chars]


class StopSweep(RuntimeError):
    """Do not switch providers or retry on authentication, price or quota errors."""


def zero_usd(value):
    if isinstance(value, dict):
        if value.get("currency", "USD") != "USD":
            return False
        value = value.get("value")
    if value is None or isinstance(value, bool):
        return False
    try:
        return Decimal(str(value)).is_zero()
    except InvalidOperation:
        return False


def check_quote(endpoint, doc):
    assert_zero_cost_endpoint("sft", endpoint)
    price = doc.get("price") or {}
    if (doc.get("provider") != "sft" or doc.get("endpoint") != endpoint
            or not isinstance(price, dict)
            or price.get("type") not in ("PER_CALL", "FREE")
            or price.get("currency", "USD") != "USD"
            or not zero_usd(price.get("amount"))
            or (price.get("flatFee") is not None and not zero_usd(price["flatFee"]))
            or any(price.get(k) for k in ("tiers", "variants", "default", "surcharges", "fees"))):
        raise StopSweep(f"{endpoint} 未确认固定零价，已拦截。")


def _run_monid_cli(*args):
    binary = HOME / ".local/bin/monid"
    exe = str(binary) if binary.is_file() else shutil.which("monid")
    if not exe:
        raise StopSweep("未找到 monid CLI。")
    env = {**os.environ, "NO_COLOR": "1", "MONID_API_BASE_URL": "https://api.monid.ai",
           "PATH": str(HOME / ".local/bin") + os.pathsep + os.environ.get("PATH", "")}
    try:
        proc = subprocess.run([exe, *args, "-j"], env=env, text=True, capture_output=True,
                              timeout=75, stdin=subprocess.DEVNULL)
        doc = json.loads(proc.stdout, parse_float=Decimal)
    except (OSError, ValueError, subprocess.TimeoutExpired):
        raise StopSweep(f"Monid {args[0]} 超时或返回格式异常。请先核对记录，勿重复提交。") from None
    if not isinstance(doc, dict):
        raise StopSweep("Monid 回执格式不符。")
    if proc.returncode or doc.get("error"):
        e = doc.get("error") or {}
        code = e.get("code", "") if isinstance(e, dict) else ""
        if code == "AUTH_FAILED":
            raise StopSweep("Monid 尚未认证，请在本机终端运行 ~/.local/bin/monid keys add -l main。")
        if code == "RATE_LIMITED":
            raise StopSweep("免费额度受限，已停止。请待额度恢复。")
        if args[0] != "run" or not doc.get("runId"):
            raise StopSweep(f"Monid {args[0]} 失败，未切换接口。")
    return doc


def call_free_endpoint(endpoint, body, ledger):
    assert_zero_cost_endpoint("sft", endpoint)
    check_quote(endpoint, _run_monid_cli("inspect", "-p", "sft", "-e", endpoint))
    row = {"endpoint": endpoint, "status": "未确认", "cost": "未核实"}
    ledger.append(row)
    run = _run_monid_cli("run", "-p", "sft", "-e", endpoint, "-i",
                         json.dumps(body, ensure_ascii=False), "-w", "45")
    if (not run.get("runId") or run.get("provider", "sft") != "sft"
            or run.get("endpoint", endpoint) != endpoint):
        raise StopSweep("缺少有效回执，已停止。")
    if not zero_usd(run.get("cost")):
        raise StopSweep("回执费用缺失或非零，已停止。请核对 Monid 记录。")
    row["cost"] = "$0.00"
    status = run.get("status")
    pr = run.get("providerResponse") or {}
    http = pr.get("httpStatus") if isinstance(pr, dict) else None
    if http == 429:
        row["status"] = "限流"
        raise StopSweep("触发限流，已停止。")
    if status not in ("COMPLETED", "FAILED"):
        raise StopSweep("调用被拦截或尚未完成，请先核对 Monid 记录。")
    if (status != "COMPLETED" or run.get("error") or not isinstance(pr, dict) or pr.get("error")
            or (http is not None and (not isinstance(http, int) or not 200 <= http < 300))):
        row["status"] = "失败"
        return {}
    payload = pr.get("data") if pr.get("data") is not None else run.get("output")
    if not isinstance(payload, dict) or payload.get("error"):
        row["status"] = "无有效内容"
        return {}
    row["status"] = "已返回"
    return payload


def real_url(url, platform):
    if not isinstance(url, str) or re.search(r'[\s<>"\\\x00-\x1f]', url):
        return False
    try:
        parsed = urlsplit(url)
        host = parsed.hostname or ""
        domains = {"YouTube": ("youtube.com", "youtu.be"), "TikTok": ("tiktok.com",),
                   "Reddit": ("reddit.com",)}.get(platform, ())
        return (parsed.scheme == "https" and parsed.username is None and parsed.port in (None, 443)
                and any(host == d or host.endswith("." + d) for d in domains))
    except ValueError:
        return False


def clean(raw, limit=300):
    return " ".join(str(raw or "").split())[:limit]


def number(n):
    try:
        return int(n) if n is not None else None
    except (ValueError, TypeError, OverflowError):
        return None


def rows(payload, key):
    pool = payload.get(key)
    return [x for x in pool if isinstance(x, dict)] if isinstance(pool, list) else []


def run_live_sweep(topic, mode):
    _run_monid_cli("whoami")
    ledger, hooks, pains, seen = [], [], [], set()
    warning = ""
    try:
        # Use one topic for the viral brief. Avoid requiring several unrelated terms in every post.
        queries = {"viral": [topic], "truth": [topic + " problem", topic],
                   "hunt": [topic + " alternative", topic + " any tool", topic]}
        for query in queries[mode]:
            data = call_free_endpoint("/free/reddit/search",
                {"query": query, "sort": "top", "postedWithin": "this-month", "limit": 8}, ledger)
            for p in rows(data, "posts"):
                url = p.get("url") or p.get("permalink")
                if isinstance(url, str) and url.startswith("/r/"):
                    url = "https://www.reddit.com" + url
                if not real_url(url, "Reddit") or url in seen or not p.get("title"):
                    continue
                seen.add(url)
                pains.append({"subreddit": "r/" + clean(p.get("subreddit")).removeprefix("r/"),
                              "title": clean(p["title"]), "excerpt": clean(p.get("text") or p.get("selftext"), 450),
                              "score": number(p.get("likes", p.get("score"))),
                              "comments": number(p.get("comments", p.get("numComments"))), "url": url})
                if len(pains) >= 6:
                    break
            if len(pains) >= 6 or (pains and mode != "hunt"):
                break
        # Fetch at most one transcript per platform. Retain the source if captions are unavailable.
        for platform in (("YouTube", "TikTok") if mode != "hunt" else ()):
            slug = platform.lower()
            params = {"query": topic, "limit": 6}
            if platform == "TikTok":
                params["sortBy"] = "most-liked"
            else:
                params["query"] += " review" if mode == "truth" else " workflow"
            result = call_free_endpoint(f"/free/{slug}/search", params, ledger)
            videos = rows(result, "videos")
            videos.sort(key=lambda x: number(x.get("views" if slug == "youtube" else "likes")) or 0,
                        reverse=True)
            candidates = []
            for video in videos:
                url = video.get("url")
                if not real_url(url, platform) or url in seen:
                    continue
                seen.add(url)
                by = video.get("channel") or video.get("author") or {}
                if isinstance(by, dict):
                    by = by.get("name") or by.get("handle")
                record = {"platform": platform, "title": clean(video.get("title") or video.get("text") or topic),
                          "author": clean(by), "views": number(video.get("views")),
                          "likes": number(video.get("likes")), "duration_sec": number(video.get("durationSeconds")),
                          "url": url, "opening_transcript": ""}
                candidates.append(record)
                hooks.append(record)
                if len(candidates) == 2:
                    break
            if candidates:
                pick = candidates[0]
                tr = call_free_endpoint(f"/free/{slug}/transcript", {"video": pick["url"]}, ledger)
                pick["opening_transcript"] = _extract_hook_snippet(tr)
                if not pick["opening_transcript"] and ledger[-1]["status"] == "已返回":
                    ledger[-1]["status"] = "无字幕"
    except StopSweep as exc:
        warning = str(exc)
    if not hooks and not pains:
        raise StopSweep(f"{warning or '未取得带原始链接的候选。'} 本次提交 {len(ledger)} 次，未生成选题。")
    cost = "$0.00" if all(r["cost"] == "$0.00" for r in ledger) else "未核实"
    return {"topic": topic, "mode": mode, "generated_at": stamp(), "source_kind": "monid",
            "billing_audit": {"total_calls": len(ledger), "total_cost_usd": cost},
            "viral_hooks": hooks, "pain_points": pains, "runs_ledger": ledger, "warning": warning}


def stamp():
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

def read_bundle(path, source=None):
    obj = json.loads(path.read_text(encoding="utf-8"))
    kind = source or obj.get("source_kind", "example")
    if kind not in LABELS or obj.get("mode") not in MODES or not clean(obj.get("topic")):
        raise ValueError("缺少来源类型、主题或模式。")
    result = {"source_kind": kind, "topic": clean(obj["topic"]), "mode": obj["mode"],
              "generated_at": obj.get("generated_at") or stamp(), "runs_ledger": [],
              "billing_audit": {"total_calls": 0, "total_cost_usd": "$0.00"}}
    if kind == "monid":
        result.update({k: obj[k] for k in ("billing_audit", "runs_ledger", "warning") if k in obj})
    links = set()
    for field in ("viral_hooks", "pain_points"):
        result[field] = []
        for item in rows(obj, field):
            pl = item.get("platform") if field == "viral_hooks" else "Reddit"
            if not real_url(item.get("url"), pl) or not clean(item.get("title")):
                raise ValueError("来源缺标题或三平台的 HTTPS 原文链接。")
            if item["url"] not in links:
                links.add(item["url"])
                result[field].append({k: v for k, v in item.items() if k in (
                    "title", "url", "platform", "author", "views", "likes", "duration_sec",
                    "opening_transcript", "subreddit", "score", "comments", "excerpt", "note")})
    if not links:
        raise ValueError("缺少可核对来源。")
    if obj.get("story") and kind != "example":
        story = obj["story"]
        if not story.get("sources") or not set(story["sources"]) <= links:
            raise ValueError("草稿需引用本次清单中的来源。")
        result["story"] = {k: story[k] for k in ("title", "angle", "draft", "sources") if k in story}
    return result


def brief(data):
    audit = data["billing_audit"]
    items = data["viral_hooks"] + data["pain_points"]
    lines = [f'# {data["topic"]} · X 选题', "",
             f'{LABELS[data["source_kind"]]} ｜ {data["generated_at"]} ｜ Monid 数据调用 {audit["total_calls"]} 次，费用 {audit["total_cost_usd"]}', ""]
    if data.get("warning"):
        lines += ["采集未完成。" + data["warning"], ""]
    if data.get("story"):
        s = data["story"]
        lines += ["## " + s.get("title", ""), "", s.get("angle", ""), ""]
        if s.get("draft"):
            lines += ["### X 草稿", "", s["draft"], ""]
        lines += [" ".join(f"[出处 {i}](<{link}>)" for i, link in enumerate(s["sources"], 1)), ""]
    lines += ["## 线索与出处", "", "视频简介、开场转写与社区自述各有局限。引述前回到原文，区分个人体验和可核实结论。", ""]
    def plain(t):
        return re.sub(r'([\\*<>\[\]`_!#|])', r'\\\1', clean(t, 450))
    for i, item in enumerate(items, 1):
        who = item.get("platform") or item.get("subreddit") or "Reddit"
        lines += [f'### {i}. {plain(who)} · {plain(item["title"])}', ""]
        if item.get("note"):
            lines += [plain(item["note"]), ""]
        excerpt = item.get("opening_transcript") or item.get("excerpt")
        if excerpt:
            lines += ["> " + plain(excerpt), ""]
        lines += [f'[查看原文](<{item["url"]}>)', ""]
    return "\n".join(lines)


def save_bundle(data, folder=None):
    if not folder:
        slug = re.sub(r"[^\w.-]+", "-", data["topic"])[:48].strip(".-") or "topic"
        folder = OUTPUT / (datetime.now().strftime("%Y%m%d-%H%M%S-%f") + "-" + slug + "-" + data["source_kind"])
    folder.mkdir(exist_ok=True, parents=True, mode=0o700)
    report = folder / "report.html"
    paths = (folder / "omniviral_bundle.json", folder / "X选题.md", report)
    if any(p.exists() for p in paths):
        raise FileExistsError("目标目录已有选题，请换新目录。")
    docs = (json.dumps(data, ensure_ascii=False, indent=2) + "\n", brief(data), render_editorial_html(data))
    for path, doc in zip(paths, docs):
        with path.open("x", encoding="utf-8") as f:
            f.write(doc)
        print(path.resolve())
    return report


def main():
    parser = argparse.ArgumentParser(description="OmniViral Radar · X 选题，仅限三平台免费接口", allow_abbrev=False)
    subs = parser.add_subparsers(dest="cmd", required=True)
    for name in ("sweep", "example", "import-public", "render-report"):
        sub = subs.add_parser(name, allow_abbrev=False)
        sub.add_argument("--out", type=Path, required=name == "render-report")
        sub.add_argument("--open", action="store_true")
        if name == "sweep":
            sub.add_argument("--topic", required=True)
            sub.add_argument("--mode", choices=MODES, default="viral")
        elif name != "example":
            sub.add_argument("--data", type=Path, required=True)
    subs.add_parser("self-test")
    args = parser.parse_args()
    if args.cmd == "self-test":
        import unittest
        suite = unittest.defaultTestLoader.discover(str(ROOT / "tests"))
        return int(not suite.countTestCases() or not unittest.TextTestRunner().run(suite).wasSuccessful())
    if args.cmd == "render-report":
        data = read_bundle(args.data)
        report = args.out
        if report.suffix.lower() != ".html":
            raise ValueError("看板文件使用 .html 后缀。")
        report.parent.mkdir(exist_ok=True, parents=True)
        report.write_text(render_editorial_html(data), encoding="utf-8")
        print(report.resolve())
    else:
        if args.out and any((args.out / n).exists() for n in ("X选题.md", "report.html", "omniviral_bundle.json")):
            raise FileExistsError("已有结果，未发起请求。请使用新目录。")
        if args.cmd == "sweep":
            if not args.topic.strip() or len(args.topic) > 140 or re.search(r"monid_\w+_", args.topic):
                raise ValueError("请给一个不含密钥的公开短关键词。")
            data = run_live_sweep(clean(args.topic), args.mode)
        elif args.cmd == "example":
            data = read_bundle(ROOT / "examples/claude-code.json", "example")
        else:
            data = read_bundle(args.data, "public")
        report = save_bundle(data, args.out)
    if args.open:
        webbrowser.open(report.resolve().as_uri())
    if data.get("warning"):
        print(f'仅取得部分素材。{data["warning"]}', file=sys.stderr)
        return 3
    return 0


if __name__ == "__main__":
    os.umask(0o077)
    try:
        sys.exit(main())
    except (OSError, ValueError, StopSweep) as exc:
        sys.exit(f"停止。{exc}")
