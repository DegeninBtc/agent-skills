"""Offline, dependency-free view of a source-labelled X research bundle."""
from collections import Counter
from html import escape
import re
from urllib.parse import urlsplit


def _e(value):
    return escape("" if value is None else str(value), quote=True)


def _safe_url(value):
    if not isinstance(value, str) or re.search(r'[\x00-\x20\x7f\\]', value):
        return ""
    try:
        u = urlsplit(value)
    except ValueError:
        return ""
    host = r"(?:(?:[a-z0-9-]+\.)*(?:reddit|tiktok|youtube)\.com|youtu\.be)(?::443)?"
    if u.scheme != "https" or not re.fullmatch(host, u.netloc, re.I | re.ASCII):
        return ""
    return _e(value)


def _link(url, label):
    url = _safe_url(url)
    if not url:
        return ""
    return f'<a href="{url}" target="_blank" rel="noopener noreferrer">{_e(label)} ↗</a>'


def _stats(row, reddit):
    fields = (("score", "得分"), ("comments", "评论")) if reddit else (
        ("views", "播放"), ("likes", "赞"), ("duration_sec", "时长"))
    stats = []
    for key, label in fields:
        val = row.get(key)
        if val is None or isinstance(val, bool):
            continue
        try:
            num = int(val)
        except (TypeError, ValueError, OverflowError):
            continue
        if key == "duration_sec":
            if num <= 0:
                continue
            minutes, seconds = divmod(num, 60)
            hours, minutes = divmod(minutes, 60)
            t = (f"{hours}:" if hours else "") + f"{minutes:02}:{seconds:02}"
            stats.append(t)
        else:
            stats.append(f"{num:,} {label}")
    return " · ".join(stats)


def _item(row, kind, idx):
    reddit = kind == "Reddit"
    author = row.get("subreddit" if reddit else "author")
    text = row.get("excerpt" if reddit else "opening_transcript")
    note = f'<p class="note">{_e(row["note"])}</p>' if row.get("note") else ""
    detail = ""
    if text:
        label = "帖子摘录" if reddit else "开场转写"
        detail = f'<details><summary>{label}</summary><blockquote dir="auto">{_e(text)}</blockquote></details>'
    elif not reddit:
        detail = '<small>未附转写</small>'
    link = _link(row.get("url"), "看原帖" if reddit else "看视频") or "<small>无有效链接</small>"
    return f"""<article data-source="{_e(kind)}">
      <header><b><i>{idx:02}</i>{_e(kind)}</b><small>{_e(author)}</small></header>
      <div><h3 dir="auto">{_e(row.get('title') or '未提供标题')}</h3>{note}{detail}</div>
      <aside>{link}<small>{_stats(row, reddit)}</small></aside>
    </article>"""


def _story(story):
    if not story:
        return ""
    links = " ".join(_link(url, f"出处 {idx}") for idx, url in enumerate(story.get("sources") or [], 1))
    draft = ""
    if story.get("draft"):
        draft = f"""<div class="draft">
          <div class="line"><b>X 草稿</b><button type="button" id="copy" aria-live="polite">复制文案</button></div>
          <p id="copytext" dir="auto">{_e(story['draft'])}</p>
        </div>"""
    return f"""<section class="story">
      <div><span class="kicker">本期选题</span>
        <h2>{_e(story.get('title'))}</h2><p>{_e(story.get('angle'))}</p><div class="links">{links}</div>
      </div>{draft}</section>"""


def render_editorial_html(data: dict) -> str:
    """Render data without upstream boilerplate, remote assets or executable input."""
    topic = _e(data.get("topic") or "待选主题")
    mode = {"viral": "找开头", "hunt": "挖需求", "truth": "核对说法"}.get(data.get("mode"), "选题")
    source = data.get("source_kind")
    online = source == "monid"
    label = {"monid": "Monid 在线采集", "public": "公开网页选编 · 未调用 Monid",
             "example": "仓库离线样例 · 非实时数据"}.get(source, "本地导入 · 来源待核实")
    audit = data.get("billing_audit") or {}
    runs = data.get("runs_ledger") or []
    calls = _e(audit.get("total_calls", len(runs))) if online else "0"
    cost = _e(audit.get("total_cost_usd") or "未核实") if online else "$0.00"
    warning = f'<p class="note">采集未完成。{_e(data["warning"])}</p>' if data.get("warning") else ""
    ledger = ""
    if online and runs:
        rows = "".join("<tr>" + "".join(f"<td>{_e(r.get(field))}</td>" for field in ("endpoint", "status", "cost"))
                       + "</tr>" for r in runs)
        ledger = f"""<details class="ledger"><summary>查看 Monid 调用记录</summary>
         <table><thead><tr><th>接口</th><th>状态</th><th>费用</th></tr></thead>
         <tbody>{rows}</tbody></table></details>"""
    records = []
    for row in data.get("viral_hooks") or []:
        name = str(row.get("platform", "")).lower()
        records.append(({"tiktok": "TikTok", "youtube": "YouTube"}.get(name, "视频"), row))
    records.extend(("Reddit", row) for row in data.get("pain_points") or [])
    counts = Counter(kind for kind, _ in records)
    tabs = "".join(
        f'<button type="button" aria-pressed="{str(not name).lower()}" data-filter="{name}">{name or "全部"} <span>{n}</span></button>'
        for name, n in [("", len(records)), *counts.items()]
    )
    items = "".join(_item(r, k, i) for i, (k, r) in enumerate(records, 1))
    if not items:
        items = "<p>本次没有可用素材。</p>"
    return f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<meta name="referrer" content="no-referrer">
<title>{topic} · X 选题本</title><style>{_CSS}</style></head>
<body><main>
<div class="line mast"><b>◉ &nbsp; X 选题本 <span> / &nbsp; OmniViral Radar</span></b><time>{_e(data.get('generated_at'))}</time></div>
<div class="line head"><div><span class="kicker">{mode}</span><h1>{topic}</h1></div>
<div class="origin"><b>{label}</b><small>Monid 数据调用 {calls} 次 &nbsp; · &nbsp; 费用 {cost}</small></div></div>
{warning}{_story(data.get('story'))}
<div class="line sources"><h2>来源清单</h2><nav aria-label="按来源筛选">{tabs}</nav></div>
{items}{ledger}
<footer>视频转写和社区发言仅作选题线索。写稿前请核对原文、日期和数据口径。</footer>
</main><script>{_JS}</script></body></html>"""


_CSS = """
*{box-sizing:border-box}
:root{--ink:#162e2b;--dim:#536963;--rule:#ccd6cf;--green:#126553}
body{margin:0;background:#f9faf6;color:var(--ink);font:15px/1.62 -apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;overflow-wrap:anywhere}
main{max-width:1130px;margin:auto;padding:26px clamp(18px,4vw,60px)}
.line,nav,.links{display:flex;align-items:center;flex-wrap:wrap;gap:10px;justify-content:space-between}
.mast{border-bottom:2px solid var(--ink);padding-bottom:14px;font-size:15px}
.mast span,time,small,footer{color:var(--dim);font-size:13px;font-weight:400}
small{display:block;margin-top:5px}small:empty{display:none}
time,i,nav span,small{font-variant-numeric:tabular-nums}
.head{padding:28px 0;align-items:end}
.kicker{font-size:13px;color:#a14324;font-weight:700;letter-spacing:.14em}
h1,h2,h3,p{margin:0}h1{font:700 clamp(36px,5.4vw,62px)/1.16 Georgia,"Songti SC",serif;letter-spacing:-.025em}
h2{font-size:22px;line-height:1.35}h3{font-size:17px;line-height:1.45}
.origin{text-align:right}.origin b{color:var(--green)}
.story{background:#e6f0e9;padding:clamp(18px,3vw,32px);border-radius:14px;display:grid;gap:24px;grid-template-columns:repeat(auto-fit,minmax(min(320px,100%),1fr))}
.story h2{margin:9px 0 12px;font-size:25px}.story p,blockquote{white-space:pre-wrap}
.links{justify-content:start;gap:15px;margin-top:16px}
a,summary{color:var(--green);font-size:14px;font-weight:600;cursor:pointer}
a{text-underline-offset:4px}a:hover,summary:hover{color:#a14324}
.draft{background:#fff;padding:16px 20px 20px;border-radius:8px}.draft p{margin-top:8px}
button{cursor:pointer;font:inherit;font-size:13px;font-weight:600;background:transparent;color:var(--dim);padding:5px 12px;border:1px solid var(--rule);border-radius:20px}
button:hover{border-color:var(--green);color:var(--green)}
button[aria-pressed=true]{background:var(--ink);border-color:var(--ink);color:white}
:focus-visible{outline:3px solid #dd794b;outline-offset:3px}
nav{gap:6px;justify-content:start}.sources{padding:28px 0 15px;border-bottom:1px solid var(--ink)}
article{display:grid;grid-template-columns:16% minmax(0,1fr) 18%;gap:22px;padding:22px 0;border-bottom:1px solid var(--rule)}
article[hidden]{display:none}header b{display:flex;align-items:center;gap:10px}
i{font-size:12px;font-style:normal;font-weight:500;color:#a14324}
aside{text-align:right}details,.note{margin-top:8px}.note{color:#334e47}
blockquote{margin:10px 0 0;padding-left:12px;border-left:2px solid var(--rule);color:var(--dim)}
.ledger{margin:18px 0}table{width:100%;border-collapse:collapse;text-align:left;font-size:13px}
th,td{border-bottom:1px solid var(--rule);padding:8px}footer{padding:22px 0}
@media(max-width:760px){main{padding-top:16px}.origin{text-align:left;width:100%}.head{padding:20px 0}article{grid-template-columns:1fr;gap:10px}header,aside{display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap}small{margin-top:2px}nav button{padding:5px 9px}.story{gap:14px}.story h2{font-size:21px}}
@media print{nav,button{display:none}.story,article{break-inside:avoid}body{background:white}}
"""

_JS = """
const filters = document.querySelectorAll('[data-filter]');
filters.forEach(button => button.addEventListener('click', () => {
  filters.forEach(btn => btn.setAttribute('aria-pressed', String(btn === button)));
  const kind = button.dataset.filter;
  document.querySelectorAll('article').forEach(row => row.hidden = !!kind && row.dataset.source !== kind);
}));
const copy = document.getElementById('copy');
if (copy) copy.addEventListener('click', async () => {
  const text = document.getElementById('copytext');
  try {
    await navigator.clipboard.writeText(text.textContent);
    copy.textContent = '已复制';
  } catch {
    const range = document.createRange(), selection = window.getSelection();
    range.selectNodeContents(text);
    selection.removeAllRanges();
    selection.addRange(range);
    copy.textContent = '已选中，请手动复制';
  }
  setTimeout(() => copy.textContent = '复制文案', 2500);
});
"""
