"""Local, read-only review for a single X account. Schema in references/workshop.md."""
import argparse
import csv
import re
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
from statistics import median

TYPES = ('原创', '长文', '引用', '串推自回复', '转发')
HEADER = re.compile(
    r'^(\d{5}) ｜ (\d{4}-\d\d-\d\d) [^\n]+?｜ \[([^\]]+)\] ｜ 曝光 ([\d,]+) / 赞 ([\d,]+)[^\n]*\n'
    r'链接：https://x\.com/(\w+)/status/(\d+)', re.M)
REPLY = re.compile(r'^续帖自回复原帖：https://x\.com/\w+/status/(\d+)', re.M)
QUOTE = re.compile(r'^▸ 引用原帖 [^\n]*/status/(\d+)', re.M)


def archive(path):
    text = path.read_text(encoding='utf-8-sig')
    section = re.search(r'^三、主推文全档.*$', text, re.M)
    if section:
        text = text[section.end():]
    matches = list(HEADER.finditer(text))
    if not matches or len(matches) != len(re.findall(r'^\d{5} ｜ \d{4}-', text, re.M)):
        raise ValueError(f'{path.name} 的条目格式不匹配，请检查是否为三卷同格式 TXT')
    for i, match in enumerate(matches):
        number, day, label, views, likes, account, key = match.groups()
        block = text[match.end():matches[i+1].start() if i+1 < len(matches) else None]
        parent, quote = REPLY.search(block), QUOTE.search(block)
        yield dict(id=key, date=day, type=label, impressions=views, likes=likes,
                   account=account.lower(), number=number,
                   parent_id=parent[1] if parent else '', quote_id=quote[1] if quote else '')


def table(path):
    with path.open(encoding='utf-8-sig', newline='') as file:
        reader = csv.DictReader(file)
        missing = {'id', 'date', 'type', 'impressions', 'likes'} - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f'{path.name} 缺少列 {sorted(missing)}')
        for row in reader:
            if None in row:
                raise ValueError(f'{path.name} 第 {reader.line_num} 行列数有误')
            yield {key: (value or '').strip() for key, value in row.items()}


def load(paths):
    records = {}
    for path in paths:
        rows = table(path) if path.suffix.lower() == '.csv' else archive(path)
        for row in rows:
            key = row['id']
            if not key or key in records:
                raise ValueError(f'帖子 ID 为空或重复 {key}，请每帖只保留同一观察时长的一次记录')
            row['date'] = date.fromisoformat(row['date']).isoformat()
            kind = row['type'].split('·')[0]
            row['type'] = '长文' if row['type'] == '原创·X长文' else kind
            if row['type'] not in TYPES:
                raise ValueError(f'{key} 帖型不明，请使用 {TYPES}')
            for field in ('impressions', 'likes', 'outcome'):
                value = row.get(field, '').replace(',', '')
                if value and not value.isdecimal():
                    raise ValueError(f'{key} 的 {field} 应为非负整数或留空')
                row[field] = int(value) if value else None
            records[key] = row
    if not records:
        raise ValueError('未读到记录')
    if len({p.get('account', '').lower() for p in records.values()}) > 1:
        raise ValueError('请每次只分析一个账号，勿混用数据来源')
    return records


def summary(name, rows):
    def cell(field):
        values = [r[field] for r in rows if r[field] is not None]
        return f'{median(values):,} ({len(values)})' if values else '—'
    # Use only paired measurements. An untracked outcome is not a failed conversion.
    paired = [r for r in rows if r['impressions'] and r['outcome'] is not None]
    rate = '—'
    if paired:
        value = sum(r['outcome'] for r in paired) * 1000 / sum(r['impressions'] for r in paired)
        rate = f'{value:,.2f} ({len(paired)})'
    print(f'| {name.replace("|", "／")} | {len(rows)} | {cell("impressions")} | '
          f'{cell("likes")} | {cell("outcome")} | {rate} |')


def report(records):
    rows = list(records.values())
    counts = Counter(r['type'] for r in rows)
    main = [r for r in rows if r['type'] in TYPES[:3]]
    replies = [r for r in rows if r['type'] == '串推自回复']
    print(f'共 {len(rows)} 条，独立主帖 {len(main)} 条。' +
          '，'.join(f'{k} {counts[k]}' for k in TYPES) + '。')
    print('括号内为各指标的有效样本数。结果列使用同一种目标动作。每千次曝光仅计结果已知且曝光为正的帖子。\n')
    print('| 分组 | 条数 | 曝光中位数 | 赞中位数 | 结果中位数 | 每千次曝光的结果数 |')
    print('| --- | ---: | ---: | ---: | ---: | ---: |')
    summary('独立主帖', main)
    for kind in TYPES[:4]:
        group = [p for p in rows if p['type'] == kind]
        if group:
            summary(kind, group)
    groups = defaultdict(list)
    for p in main:
        groups[p['date'][:7]].append(p)
        if p.get('topic'):
            groups['主题 · ' + p['topic']].append(p)
    for name in sorted(groups):
        summary(name, groups[name])
    # Compare IDs as strings. A match needs the quoted post to be in the same account archive.
    linked = [p for p in replies if p.get('quote_id') in records]
    self_quotes = [p for p in main if p['type'] == '引用' and p.get('quote_id') in records]
    print(f'\n独立引用中有 {len(self_quotes)} 条引用了表内自己的帖子。'
          f'自回复中有 {len(linked)} 条引用表内自己的帖子。表外关系未知。')
    if rows[0].get('number') and all(p.get('number') for p in rows):
        bridges = [p for p in linked if p.get('parent_id') in records and
                   records[p['parent_id']]['number'] < records[p['quote_id']]['number'] < p['number']]
        print(f'按归档编号，{len(bridges)} 条自回复从旧帖指向较新帖，'
              f'涉及 {len(set(p["quote_id"] for p in bridges))} 个较新帖。')
    print('不同月份、主题和帖型可能重叠。请按观察时长复核，不据此推断因果。')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('paths', type=Path, nargs='+', help='同账号的归档 TXT 分卷或标准化 CSV')
    args = parser.parse_args()
    try:
        report(load(args.paths))
    except (ValueError, OSError, csv.Error) as exc:
        parser.error(str(exc))
