#!/usr/bin/env python3
"""Local-only X digest renderer. Recording a status never sends mail."""
import argparse, hashlib, html, json, re, subprocess, sys, tempfile, unicodedata
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlsplit

ZONE = timezone(timedelta(hours=8))
HOME = Path.home() / 'Documents'
PROJECT = HOME / 'ChatGPT/X运营'
ROOT = (PROJECT / 'output' if PROJECT.is_dir() else HOME) / 'X选题雷达'
METRICS = dict(views='次观看', likes='赞', reposts='转帖', bookmarks='收藏')
CHECK = Path(__file__).resolve().with_name('check-post.cjs')


def insist(ok, message):
    if not ok:
        raise ValueError(message)


def date(s):
    d = datetime.fromisoformat(s.replace('Z', '+00:00'))
    insist(d.utcoffset() is not None, '时间需要时区')
    return d.astimezone(ZONE)


def source(url):
    u = urlsplit(url)
    m = re.fullmatch(r'/([a-zA-Z0-9_]{1,15})/status/([0-9]+)(?:/video/1)?/?', u.path)
    insist(u.scheme == 'https' and u.netloc.lower() in ('twitter.com', 'www.twitter.com',
            'x.com', 'www.x.com', 'mobile.twitter.com') and m, '请用 X 单视频原帖地址 ' + url)
    return 'https://x.com/%s/status/%s' % m.groups()


def norm(s):
    return re.sub(r'[\W_]', '', unicodedata.normalize('NFKC', s).casefold())


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode='w', encoding='utf8', dir=path.parent, delete=False) as f:
        f.write(value)
    Path(f.name).replace(path)


def read(p):
    return json.loads(p.read_text(encoding='utf8'))


def archive(p, b):
    save(p, json.dumps(b, ensure_ascii=False, indent=2))


def history(root):
    old, pending = {}, {}
    seed = root / '历史排除.tsv'
    if seed.is_file():
        for line in seed.read_text(encoding='utf-8-sig').splitlines():
            if line.strip():
                i, w = line.split('\t', 1)
                insist(i.isdigit() and norm(w), '核实历史排除.tsv')
                old[i] = w
    for p in sorted((root / '.cfeng').glob('*.json')):
        b = read(p)
        if b['status'] == 'pending':
            pending[p.stem] = b
        elif b['status'] != 'cancelled':
            old.update((a['id'], a['work']) for a in b['items'])
    return old, pending


def copies(a):
    yield a['body'], a['url'] + '/video/1'
    if a.get('reply'):
        yield a['reply']['text'], a['reply']['url']


def check(items, mode):
    posts = [(i, j, text + '\n' + url) for i,a in enumerate(items,1)
             for j,(text,url) in enumerate(copies(a))]
    proc = subprocess.run(['node', str(CHECK), '--json'], text=True, capture_output=True,
                          input=json.dumps([p[2] for p in posts], ensure_ascii=False))
    insist(proc.returncode in (0,1) and proc.stdout, proc.stderr or '字符校验失败')
    reports = json.loads(proc.stdout)
    insist(len(reports)==len(posts), '缺少校验结果')
    for (i,j,_), r in zip(posts,reports):
        allowed = ['too_long'] if not j and mode=='long' else []
        insist(not set(r['issues']).difference(allowed) and r['urls']==1, f'检查第{i}条 {r}')
        print(i, '首评' if j else '主帖', r['weightedLength'], '加权字符', *r['hints'])


def verify(a, hours, now):
    a['url'] = source(a['url'])
    a['id'] = a['url'].split('/')[-1]
    a['body'] = a['body'].strip()
    insist(norm(a['work']) and a['body'] and a['title'].strip() and a['evidence'].strip(), '缺题目、作品名、正文或依据')
    start, end = date(a['published']), date(a['observed'])
    insist(start<=end<=now+timedelta(minutes=1) and start<=now, '时间顺序不正确')
    a['outside'] = now-start>timedelta(hours=hours)
    insist(not a['outside'] or a.get('exception','').strip(), '超时，请更换或注明例外 ' + a['work'])
    counts = [a[k] for k in METRICS if a.get(k) is not None]
    insist(counts and all(type(v) is int and v>=0 for v in counts), '缺少可核实的互动数')
    for text,url in [*copies(a), ('来源', a.get('source') or a['url'])]:
        u = urlsplit(url)
        insist(u.scheme=='https' and u.hostname and not u.username and not re.search(r'[\s<>"\x00-\x1f]',url), '无效链接')
        insist(text.strip() and 'http://' not in text and 'https://' not in text, '文案不能为空，网址单列')


def esc(s):
    return html.escape(s).replace('\n','<br>')


def link(u, label=None):
    return '<a style="color:#006966;word-break:break-all" href="{}">{}</a>'.format(esc(u), esc(label or u))


def render(root,key,b):
    md = ['# '+b['subject'],b['intro']]
    parts = ['<div style="max-width:650px;font:15px/1.7 Arial,sans-serif;color:#203741">',
             '<h2>'+esc(b['subject'])+'</h2><p>'+esc(b['intro'])+'</p>']
    for i,a in enumerate(b['items'],1):
        title = f"{i:02d}　{a['title']}"
        meta = date(a['published']).strftime('%m-%d %H:%M 发布')+'　'+'　'.join(
            f'{a[k]:,} {label}' for k,label in METRICS.items() if a.get(k) is not None)
        if a['outside']:
            meta += '　超出优先时段，'+a['exception']
        u = a['url']
        label = '@'+u.split('/')[3]+' 原帖'
        ref = a.get('source')
        row = f'[{label}]({u})'+(f'　[补充来源]({ref})' if ref else '')
        md += ['## '+title, row+'　'+meta]
        parts.append('<hr><h3>'+esc(title)+'</h3><p>'+link(u,label)+('　'+link(ref,'补充来源') if ref else '')+'<br>'+esc(meta)+'</p>')
        for j,(text,url) in enumerate(copies(a)):
            if j:
                md.append('可选首评')
                parts.append('<p><b>可选首评</b></p>')
            fence = chr(96)*3
            md.append(fence+'text\n'+text+'\n'+url+'\n'+fence)
            style = '' if j else 'background:#f2f8f7;padding:14px;border-left:3px solid #19857c'
            parts.append(f'<div style="{style}">{esc(text)}<br>{link(url)}</div>')
    dates = sorted(date(a['observed']) for a in b['items'])
    foot = f'均为北京时间。X 原帖数据采集于 {dates[0]:%Y-%m-%d %H:%M} 至 {dates[-1]:%m-%d %H:%M}。'
    md.append(foot)
    parts.append('<p>'+foot+'</p></div>')
    for ext, text in [('md','\n\n'.join(md)+'\n'),('html','<meta charset="utf-8">'+''.join(parts))]:
        path = root / f'{key}-长风式视频文案.{ext}'
        save(path, text)
        print(path)


def prepare(args,root,old,pending):
    b = read(args.file)
    items = b['items']
    insist(b['subject'].strip() and '\n' not in b['subject'] and b['intro'].strip(), '核对主题和导语')
    insist(len(items)==args.count>0 and args.hours>0, '核对数量与时间范围')
    now = datetime.now(ZONE)
    for a in items:
        verify(a,args.hours,now)
        n = len(''.join(a['body'].split()))
        if args.mode=='long' and not 200<=n<=300:
            print('复核篇幅', a['title'], n)
    b.update(mode=args.mode,hours=args.hours)
    stamp = max(date(a['observed']) for a in items).strftime('%Y%m%d-%H%M-')
    key = stamp+hashlib.sha256(json.dumps(b,sort_keys=True).encode()).hexdigest()[:8]
    for k,other in pending.items():
        if k!=key:
            old.update((a['id'],a['work']) for a in other['items'])
    names = {norm(w) for w in old.values()}
    for a in items:
        insist(a['id'] not in old and norm(a['work']) not in names, '重复或待核验 '+a['work']+' '+a['url'])
        old[a['id']]=a['work']
        names.add(norm(a['work']))
    check(items,args.mode)
    render(root,key,b)
    b.update(status='pending', prepared=now.isoformat())
    archive(root/'.cfeng'/(key+'.json'),b)
    print('待核验',key)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,default=ROOT)
    sub=parser.add_subparsers(dest='cmd',required=True)
    sub.add_parser('history')
    p=sub.add_parser('prepare')
    p.add_argument('file',type=Path)
    p.add_argument('--count',type=int,default=5)
    p.add_argument('--hours',type=float,default=24.0)
    p.add_argument('--mode',choices=('long','standard'),default='long')
    rec=sub.add_parser('record')
    rec.add_argument('key')
    rec.add_argument('status',choices=('sent','delivered','shared','cancelled'))
    args=parser.parse_args()
    root=args.out.expanduser().resolve()
    old,pending=history(root)
    if args.cmd=='history':
        print(root,'历史排除',len(old))
        for i,w in old.items():
            print(i,w)
        for key,b in pending.items():
            print('待核验',key,b['subject'],[a['work'] for a in b['items']])
    elif args.cmd=='prepare':
        prepare(args,root,old,pending)
    else:
        insist(re.fullmatch(r'\d{8}-\d{4}-[0-9a-f]{8}',args.key),'批次编号无效')
        path=root/'.cfeng'/(args.key+'.json')
        b=read(path)
        insist(b['status'] in ('pending',args.status) or (b['status'],args.status)==('sent','delivered'),'不能回退已核实状态')
        if b['status']!=args.status:
            b.update(status=args.status,recorded=datetime.now(ZONE).isoformat())
            archive(path,b)
        print(args.key,b['status'])


if __name__=='__main__':
    try:
        main()
    except (ValueError,KeyError,TypeError,OSError,AttributeError) as e:
        sys.exit(f'检查输入或运行环境 {e}')
