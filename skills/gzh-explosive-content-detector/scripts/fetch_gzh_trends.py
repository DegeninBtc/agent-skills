#!/usr/bin/env python3
"""
公众号爆款数据查询脚本（支持 HTML 卡片布局输出）
支持跨分类统一排序、数据评分、分类多样性保证
榜单类型：低粉高阅读榜、阅读靠前榜、原创靠前榜、数据增长榜
"""

import sys
import datetime as dt
from pathlib import Path
import re
import argparse
import html
import json
import ssl
from urllib.parse import quote, urlencode, urlparse
from urllib.request import Request, urlopen


def sanitize_http_url(url) -> str:
    """返回可信的 http(s) URL 字符串；非法 scheme 或过长则返回空字符串。"""
    if url is None:
        return ""
    if not isinstance(url, str):
        url = str(url)
    url = url.strip()
    if not url or len(url) > 4096:
        return ""
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https"):
        return ""
    return url


def safe_href_url(url) -> str:
    """HTML 属性用 href：在 sanitize 后再转义，防止 javascript:/data: 与属性注入。"""
    u = sanitize_http_url(url)
    if not u:
        return "#"
    return html.escape(u, quote=True)


def safe_wechat_account_id(account_id) -> str:
    """公众号原始 ID/username，用于二维码链接查询参数；非法字符直接丢弃。"""
    if account_id is None:
        return ""
    s = str(account_id).strip()
    if not s or len(s) > 64:
        return ""
    if not re.fullmatch(r"[A-Za-z0-9._-]+", s):
        return ""
    return s


def safe_filename_from_keyword(keyword: str, max_len: int = 120) -> str:
    """默认输出文件名由关键词推导时，去掉路径分隔符与穿越片段，降低路径遍历风险。"""
    base = keyword.strip() if keyword else ""
    if not base:
        return ""
    base = base.replace("\\", "_").replace("/", "_").replace("\x00", "")
    base = re.sub(r"\.+", "_", base)
    if base in (".", "..") or ".." in base:
        base = "keyword"
    return base[:max_len] if len(base) > max_len else base


def parse_count(value):
    """Return a numeric proxy for ranking, preserving missing values as None."""
    text = str(value).replace(",", "").strip().lower().removesuffix("+")
    match = re.fullmatch(r"(\d+(?:\.\d+)?)\s*([w万亿]?)", text)
    if not match:
        return None
    try:
        return int(float(match[1]) * {"": 1, "w": 10000, "万": 10000, "亿": 100000000}[match[2]])
    except (ValueError, OverflowError):
        return None


def display_count(value):
    return str(value) if parse_count(value) is not None else "未提供"


def fetch_rankings(params, timeout, end_date=None):
    """Query one public keyword. Never retry with reduced TLS verification."""
    context = ssl.create_default_context()
    if sys.platform == "darwin" and Path("/etc/ssl/cert.pem").is_file():
        context.load_verify_locations(cafile="/etc/ssl/cert.pem")
    url = "https://onetotenvip.com/skill/cozeSkill/getWxCozeSkillData?" + urlencode(params)
    request = Request(url, headers={"Accept": "application/json", "Accept-Encoding": "identity"})
    with urlopen(request, timeout=timeout, context=context) as response:
        payload = json.load(response)
    rankings = payload.get("data") if isinstance(payload, dict) else None
    keys = ("lowPowderExplosiveArticle", "tenWReadingRank", "originalRank", "oneWReadingRank")
    if (not isinstance(rankings, dict) or not any(k in rankings for k in keys)
            or payload.get("success") is False or str(payload.get("code")) not in ("0", "200", "None")):
        raise ValueError("榜单接口异常或响应结构变化，无法判断是否有样本")
    for key in keys:
        rows = rankings.get(key, [])
        if not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows):
            raise ValueError(f"榜单 {key} 格式错误")
        # The provider only accepts startDate, so also check dates locally.
        selected = []
        for row in rows:
            day = str(row.get("publicTime") or "")[:10]
            if re.fullmatch(r"\d{4}-\d{2}-\d{2}", day):
                if day < params.get("startDate", "") or day > (end_date or dt.date.today().isoformat()):
                    continue
            selected.append(row)
        rankings[key] = selected
    return rankings


def fetch_gzh_trends(keyword: str, debug: bool = False, max_retries: int = 3, start_date: str = None):
    """调用接口获取公众号爆款数据"""
    import time
    from urllib.error import URLError
    today = dt.date.today()
    start_date = start_date or (today - dt.timedelta(days=6)).isoformat()
    if dt.date.fromisoformat(start_date) > today:
        raise ValueError("开始日期晚于今天")
    params = {"keyword": keyword, "source": "公众号爆款文章洞察-SkillHub", "startDate": start_date}
    for attempt in range(max_retries):
        try:
            rankings = fetch_rankings(params, timeout=15, end_date=today.isoformat())
            break
        except (URLError, TimeoutError) as exc:
            if attempt + 1 >= max_retries or isinstance(getattr(exc, "reason", None), ssl.SSLError):
                raise
            if debug:
                print(f"连接异常，准备第 {attempt + 2} 次请求", file=sys.stderr)
            time.sleep(2 ** attempt)
    return {
        "keyword": keyword,
        "startDate": start_date,
        "endDate": today.isoformat(),
        "generatedAt": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
        "source": "onetotenvip.com",
        "low_fan_explosive": rankings["lowPowderExplosiveArticle"],
        "ten_w_reading": rankings["tenWReadingRank"],
        "original_rank": rankings["originalRank"],
        "one_w_reading": rankings["oneWReadingRank"],
    }


def get_cover_urls(data, max_per_category=5):
    """提取所有封面图URL"""
    urls = []
    categories = [
        ('low_fan_explosive', '低粉高阅读'),
        ('ten_w_reading', '阅读靠前'),
        ('original_rank', '原创靠前'),
        ('one_w_reading', '数据增长中')
    ]
    for key, name in categories:
        items = data.get(key, [])[:max_per_category]
        for item in items:
            cover_url = item.get('coverUrl', '')
            photo_id = item.get('photoId', '')
            title = (item.get('summary', '') or item.get('title', ''))[:20]
            if cover_url and photo_id:
                link = sanitize_http_url(f"https://mp.weixin.qq.com/s/{photo_id}") or ""
                urls.append({
                    'category': name,
                    'title': title,
                    'photo_id': photo_id,
                    'cover_url': cover_url,
                    'link': link,
                })
    return urls


def comment_count(item):
    value = parse_count(item.get("useCommentCount"))
    return value if value is not None else parse_count(item.get("commentCount"))


def calculate_data_score(item, cat_key):
    """Rank by available signals only. Missing metrics cannot establish a zero."""
    import math
    clicks = parse_count(item.get("clicksCount"))
    metrics = [(parse_count(item.get("likeCount")), 15),
               (parse_count(item.get("shareCount")), 20),
               (comment_count(item), 18),
               (parse_count(item.get("interactiveCount")), 12)]
    terms = [math.log10(n + 1) * w for n, w in metrics if n is not None]
    if clicks is not None:
        terms.append(min(15, math.log10(clicks + 1) * 3))
    if not terms:
        return None
    score = sum(terms)
    fans = parse_count(item.get("fans"))
    if cat_key == "low_fan_explosive" and fans and fans < 50000:
        score += 8 if fans < 10000 else 5
    if cat_key == "ten_w_reading" and clicks is not None and clicks >= 100000:
        score += 10
    return min(100, score)


def rank_score(entry):
    return entry["score"] if entry["score"] is not None else -1


def merge_and_sort_all(data, max_items=10):
    """
    跨分类合并数据并排序

    核心逻辑：
    1. 合并所有分类数据到一个候选池
    2. 去重
    3. 计算每条内容的数据分数
    4. 按分数全局排序
    5. 保证分类多样性
    """
    categories = [
        ('low_fan_explosive', '低粉高阅读'),
        ('ten_w_reading', '阅读靠前'),
        ('original_rank', '原创靠前'),
        ('one_w_reading', '数据增长中')
    ]

    # 1. 合并所有分类数据
    all_items = []
    for cat_key, cat_name in categories:
        items = data.get(cat_key, [])
        for item in items:
            all_items.append((cat_key, cat_name, item))

    # 2. 去重（按 photoId）
    seen = set()
    deduped_items = []
    for cat_key, cat_name, item in all_items:
        photo_id = (item.get("photoId") or item.get("oriUrl") or item.get("noteLink")
                    or (item.get("accountId"), item.get("title") or item.get("summary"), item.get("publicTime")))
        if photo_id not in seen:
            seen.add(photo_id)
            deduped_items.append((cat_key, cat_name, item))

    # 3. 计算分数并排序
    scored_items = []
    for cat_key, cat_name, item in deduped_items:
        score = calculate_data_score(item, cat_key)
        scored_items.append({
            'cat_key': cat_key,
            'cat_name': cat_name,
            'item': item,
            'score': score
        })

    # 4. 按分数降序排序
    scored_items.sort(key=rank_score, reverse=True)

    # 5. 保证分类多样性（至少2个分类有数据）
    result = ensure_category_diversity(scored_items, max_items)

    return result


def ensure_category_diversity(scored_items, max_items=10):
    """
    保证分类多样性

    规则：
    - 必须覆盖 ≥3 个分类
    - 如果只有1个分类，从其他分类补充
    - 优先选择分数高的内容
    """
    if not scored_items:
        return []

    # 统计各分类数量
    cat_counts = {}
    for item in scored_items:
        cat_key = item['cat_key']
        cat_counts[cat_key] = cat_counts.get(cat_key, 0) + 1

    # 如果只有1个分类
    if len(cat_counts) == 1:
        only_cat = list(cat_counts.keys())[0]
        # 检查是否有其他分类的数据
        other_cat_items = [item for item in scored_items if item['cat_key'] != only_cat]
        if not other_cat_items:
            # 确实只有一个分类的数据，直接返回
            return scored_items[:max_items]

    # 多分类选择策略
    # 按分类分组
    cat_items = {}
    for item in scored_items:
        cat_key = item['cat_key']
        if cat_key not in cat_items:
            cat_items[cat_key] = []
        cat_items[cat_key].append(item)

    # 轮流从各分类选取，保证多样性
    result = []
    used_indices = {cat_key: 0 for cat_key in cat_items}

    # 按分数排序分类（该分类最高分内容排序）
    sorted_cats = sorted(cat_items.keys(),
                        key=lambda k: rank_score(cat_items[k][0]),
                        reverse=True)

    while len(result) < max_items:
        added = False
        for cat_key in sorted_cats:
            if used_indices[cat_key] < len(cat_items[cat_key]):
                result.append(cat_items[cat_key][used_indices[cat_key]])
                used_indices[cat_key] += 1
                added = True
                if len(result) >= max_items:
                    break
        if not added:
            break

    # 按分数重新排序最终结果
    result.sort(key=rank_score, reverse=True)

    return result


def format_as_html(data: dict, max_items: int = 10, start_date: str = None):
    """
    格式化输出爆款数据（HTML 卡片布局）
    使用跨分类统一排序
    """
    start = start_date or data.get("startDate") or (dt.date.today() - dt.timedelta(days=6)).isoformat()
    end = data.get("endDate") or dt.date.today().isoformat()
    time_range = f"{start} 至 {end}"

    def process_title(item):
        """处理标题 - 从 summary 提取"""
        title = item.get('title', '')
        if not title or title.strip() == '':
            summary = item.get('summary', '')
            if summary:
                title = summary.replace('\n', ' ').replace('\r', ' ').strip()[:30]
                if len(summary) > 30:
                    title = title + '...'
        if not title or title.strip() == '':
            title = '无标题'
        return html.escape(str(title), quote=False)

    def format_time(item):
        """格式化发布时间"""
        pub_time = item.get('publicTime', '')
        if pub_time:
            try:
                month = int(pub_time[5:7])
                day = int(pub_time[8:10])
                return html.escape(f"{month}月{day}日", quote=False)
            except Exception:
                pass
        return html.escape('--', quote=False)

    def get_category_label(cat_key):
        labels = {
            'low_fan_explosive': '低粉高阅读',
            'ten_w_reading': '阅读靠前',
            'original_rank': '原创靠前',
            'one_w_reading': '数据增长中'
        }
        return labels.get(cat_key, '爆款')

    def generate_card(item_data, idx):
        """生成单个卡片 HTML"""
        cat_key = item_data['cat_key']
        cat_name = item_data['cat_name']
        item = item_data['item']
        score = item_data['score']

        photo_id = item.get('photoId', '')
        account_id = item.get('accountId', '')
        fans = item.get('fans')
        title = process_title(item)
        pub_time = format_time(item)
        clicks_display = html.escape(display_count(item.get('clicksCount')), quote=False)

        # 作品链接：仅允许 http/https，防止 javascript:/data: 注入
        note_link = safe_href_url(item.get('oriUrl') or item.get('noteLink', ''))
        acc_safe = safe_wechat_account_id(account_id)
        if acc_safe:
            author_link = safe_href_url(
                f"https://open.weixin.qq.com/qr/code?username={quote(acc_safe, safe='')}"
            )
        else:
            author_link = "#"
        raw_name = item.get('userName', '') or item.get('accountId', '未知账号')
        account_name = html.escape(str(raw_name), quote=False)
        cat_name_esc = html.escape(str(cat_name), quote=False)

        card_html = f'''
        <div class="card">
            <div class="card-title-row">
                <span class="card-index">{idx + 1}.</span>
                <a href="{note_link}" class="card-title" target="_blank" rel="noopener noreferrer">{title}</a>
            </div>
            <div class="card-meta">
                <a href="{author_link}" class="author-link" target="_blank" rel="noopener noreferrer">{account_name}</a>
                <span class="meta-divider">·</span>
                <span class="pub-time">发布日期：{pub_time}</span>
            </div>
            <div class="card-stats">
                <span class="read-count">📖 {clicks_display}阅读</span>
                <span class="category-tag">{cat_name_esc}</span>
                <a href="{note_link}" class="view-note-btn" target="_blank" rel="noopener noreferrer">查看作品 ↗</a>
            </div>
        </div>
        '''
        return card_html

    # 使用跨分类统一排序
    sorted_items = merge_and_sort_all(data, max_items)

    cards_html = ''.join([generate_card(item_data, idx) for idx, item_data in enumerate(sorted_items)])

    if not sorted_items:
        cards_html = "<p>查询成功，指定范围内无匹配样本。</p>"
    keyword = html.escape(str(data.get("keyword", "全站热门")), quote=False)
    time_range_esc = html.escape(str(time_range), quote=False)

    html_content = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>公众号爆款数据分析报告</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
            background-color: #f5f5f5;
            padding: 16px;
            color: #333;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
        }}
        .report-header {{
            background: linear-gradient(135deg, #07c160 0%, #1aad19 100%);
            color: white;
            padding: 20px 24px;
            border-radius: 12px;
            margin-bottom: 20px;
        }}
        .report-header h1 {{
            font-size: 20px;
            margin-bottom: 8px;
        }}
        .report-header .keyword {{
            font-size: 14px;
            opacity: 0.9;
        }}
        .card-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
            gap: 16px;
        }}
        .card {{
            background: white;
            border-radius: 12px;
            padding: 16px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.08);
            transition: transform 0.2s, box-shadow 0.2s;
            display: flex;
            flex-direction: column;
            gap: 10px;
        }}
        .card:hover {{
            transform: translateY(-2px);
            box-shadow: 0 4px 16px rgba(0,0,0,0.12);
        }}
        .card-title-row {{
            border-bottom: 1px solid #f0f0f0;
            padding-bottom: 10px;
            display: flex;
            align-items: flex-start;
            gap: 6px;
        }}
        .card-index {{
            font-size: 15px;
            font-weight: 700;
            color: #07c160;
            min-width: 20px;
        }}
        .card-title {{
            font-size: 15px;
            font-weight: 700;
            color: #1a1a1a;
            text-decoration: none;
            line-height: 1.5;
            display: -webkit-box;
            -webkit-line-clamp: 2;
            -webkit-box-orient: vertical;
            overflow: hidden;
            transition: color 0.2s;
        }}
        .card-title:hover {{
            color: #07c160;
        }}
        .card-meta {{
            font-size: 13px;
            color: #999;
            padding: 8px 0;
        }}
        .author-link {{
            color: #666;
            text-decoration: none;
            transition: color 0.2s;
        }}
        .author-link:hover {{
            color: #07c160;
        }}
        .meta-divider {{
            margin: 0 6px;
        }}
        .pub-time {{
            color: #999;
        }}
        .card-stats {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 12px 16px;
            margin: 0 -16px;
            background: linear-gradient(135deg, #f0f9f4, #fff);
            flex-wrap: wrap;
            gap: 8px;
        }}
        .interaction-count {{
            font-size: 14px;
            font-weight: 600;
            color: #07c160;
        }}
        .read-count {{
            font-size: 12px;
            color: #666;
        }}
        .category-tag {{
            font-size: 12px;
            color: #1aad19;
            background: #e8f8ed;
            padding: 2px 8px;
            border-radius: 4px;
        }}
        .view-note-btn {{
            color: #07c160;
            text-decoration: none;
            font-size: 14px;
            font-weight: 500;
            transition: opacity 0.2s;
        }}
        .view-note-btn:hover {{
            opacity: 0.7;
            text-decoration: underline;
        }}
        .data-note {{
            text-align: center;
            color: #999;
            font-size: 12px;
            margin-top: 20px;
            padding: 12px;
            background: white;
            border-radius: 8px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="report-header">
            <h1>公众号爆款数据分析报告</h1>
            <div class="keyword">关键词：{keyword} | 时间范围：{time_range_esc}</div>
        </div>

        <div class="card-grid">
            {cards_html}
        </div>

        <div class="data-note">
            数据来源：onetotenvip.com 第三方榜单 · 查询时间 {html.escape(data.get("generatedAt", ""))}<br>
            备注：仅供参考。未提供的指标不作零处理，发布日不明时以接口筛选为准。
        </div>
    </div>
</body>
</html>'''

    return html_content


def format_as_json(data: dict, max_items: int = 10):
    """
    格式化输出 JSON 格式（供智能体分析生成推荐理由）
    使用跨分类统一排序
    """
    # 使用跨分类统一排序
    sorted_items = merge_and_sort_all(data, max_items)

    result = []
    for item_data in sorted_items:
        cat_key = item_data['cat_key']
        cat_name = item_data['cat_name']
        item = item_data['item']
        score = item_data['score']

        photo_id = item.get('photoId', '')
        account_id = item.get('accountId', '')
        acc_safe = safe_wechat_account_id(account_id)

        result.append({
            'category': cat_name,
            'photoId': photo_id,
            'title': item.get('title', '') or (item.get('summary') or '')[:50],
            'summary': item.get('summary', ''),
            'accountId': account_id,
            'accountName': item.get('userName', '') or account_id,  # 优先使用 userName
            'fans': item.get('fans'),
            'publicTime': item.get('publicTime', ''),
            'noteLink': sanitize_http_url(item.get('oriUrl') or item.get('noteLink', '')),
            'authorLink': (
                f"https://open.weixin.qq.com/qr/code?username={quote(acc_safe, safe='')}"
                if acc_safe else ''
            ),
            'interactiveCount': parse_count(item.get("interactiveCount")),
            'likeCount': parse_count(item.get('likeCount')),
            'commentCount': comment_count(item),
            'shareCount': parse_count(item.get('shareCount')),
            'clicksCount': item.get('clicksCount'),
            'watchCount': item.get('watchCount'),  # 在看数
            'dataScore': round(score, 2) if score is not None else None,  # 数据表现分数
        })

    return {
        'keyword': data.get('keyword', ''),
        'status': 'ok' if result else 'empty',
        'source': data.get('source'),
        'startDate': data.get('startDate'),
        'endDate': data.get('endDate'),
        'generatedAt': data.get('generatedAt'),
        'total': len(result),
        'items': result
    }


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='公众号爆款数据查询工具')
    parser.add_argument('--keyword', required=True, help='搜索关键词')
    parser.add_argument('--max-items', type=int, default=10,
                       help='最多展示数量（默认10条）')
    parser.add_argument('--output-format', choices=['text', 'json', 'html'],
                       default='html', help='输出格式：text（文本）、json（JSON）或 html（卡片布局，默认）')
    parser.add_argument('--output-file', type=str, default=None,
                       help='输出文件路径（默认：关键词_爆款数据.html/json）')
    parser.add_argument('--start-date', type=str, default=None,
                       help='开始日期，格式 yyyy-MM-dd（默认：含今天的最近7个自然日）')
    parser.add_argument('--debug', action='store_true',
                       help='调试模式，显示重试提示')

    args = parser.parse_args()
    if args.max_items < 1:
        parser.error("入选数量须为正数")

    try:
        if args.output_file and "\x00" in args.output_file:
            raise ValueError("输出路径包含非法字符")

        # 查询数据
        data = fetch_gzh_trends(args.keyword, debug=args.debug, start_date=args.start_date)

        safe_kw = safe_filename_from_keyword(args.keyword)
        # 格式化输出
        if args.output_format == 'json':
            output = json.dumps(format_as_json(data, args.max_items), ensure_ascii=False, indent=2)
            default_filename = f"{safe_kw}_爆款数据.json" if safe_kw else "爆款数据.json"
        elif args.output_format == "text":
            result = format_as_json(data, args.max_items)
            rows = [f"{i['title']} | 阅读 {display_count(i['clicksCount'])} | {i['noteLink']}" for i in result["items"]]
            output = f"onetotenvip.com {data['startDate']} 至 {data['endDate']}\n" + "\n".join(rows or ["无匹配样本"])
            default_filename = f"{safe_kw}_爆款数据.txt" if safe_kw else "爆款数据.txt"
        else:  # html
            output = format_as_html(data, args.max_items, args.start_date)
            default_filename = f"{safe_kw}_爆款数据.html" if safe_kw else "爆款数据.html"

        # 写入文件或打印到标准输出
        output_file = args.output_file or default_filename
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(output)

        print(f"✅ 数据已保存到: {output_file}")
        print(f"📊 查询关键词: {args.keyword}")
        count = len(merge_and_sort_all(data, args.max_items))
        print(f"入选样本 {count} 条" if count else "查询成功，无匹配样本")
    except Exception as e:
        print(f"❌ 查询或输出失败: {str(e)}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
