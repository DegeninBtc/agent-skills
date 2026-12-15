#!/usr/bin/env python3
"""Build a data-driven offline walkthrough or a separate static site. Python 3.9+."""
import argparse
import base64
import html
import json
import math
import mimetypes
import re
import shutil
from collections import deque
from pathlib import Path

ASSETS = Path(__file__).resolve().parents[1] / 'assets'
SIZES = {
    'sofa':(138,57,52), 'bed':(106,129,65), 'chair':(30,33,52),
    'table':(106,56,45), 'desk':(90,43,45), 'island':(137,62,56),
    'cabinet':(91,34,130), 'shelf':(94,28,141), 'rug':(166,110,1),
    'plant':(37,37,55), 'lamp':(28,28,103), 'pendant':(32,32,178),
    'hearth':(103,40,107), 'tub':(100,48,39), 'vanity':(79,35,54),
    'toilet':(27,42,43), 'tree':(88,88,154),
}
PAINT = set('wood oak walnut brass cream sage terra light fire plaster panel caramel bread teak sky'.split())


def check(test, why):
    if not test:
        raise ValueError(why)


def number(n, label, lo=-1e6, hi=1e6):
    check(type(n) in (int, float) and math.isfinite(n) and lo <= n <= hi, f'{label} 应在 {lo} 到 {hi} 之间')
    return n


def paint(c):
    check(isinstance(c,str) and (c in PAINT or re.fullmatch('#[a-fA-F0-9]{6}',c)), f'未知颜色 {c}')
    return c


def prepare(raw):
    """Use image coordinates in the project file and 60 world units/m in the renderer."""
    scale = 60 / number(raw.get('ppm',60),'ppm',1,5000)
    def val(v): return round(number(v,'坐标') * scale,4)
    def vec(a,n):
        check(isinstance(a,list) and len(a)==n, f'需要 {n} 个坐标值，收到 {a}')
        return [val(x) for x in a]
    def word(s):
        check(isinstance(s,str) and s.strip(), '标题、房间和站点名称不能为空')
        return s.strip()
    w,h=vec(raw['size'],2)
    ceil=val(raw.get('ceiling',178/scale))
    check(80<=w<=3600 and 80<=h<=3600 and 125<=ceil<=350,'请核对 size、ppm 和 ceiling，画布每边应在 1.34 至 60 米之间，层高约 2.1 至 5.8 米')
    rooms=[];walls=[];items=[];stops=[];blocks=[];lights=[]
    def inside(x,z):
        return any(r['rect'][0]<=x<=r['rect'][2] and r['rect'][1]<=z<=r['rect'][3] for r in rooms)
    for row in raw['rooms']:
        a,b,c,d=vec(row['rect'],4)
        floor=row.get('floor','wood')
        check(0<=a<c<=w and 0<=b<d<=h, f'房间矩形越界或顺序错误 {row}')
        check(floor in ('wood','bath','tile'),f'未知地面 {floor}')
        for r in rooms:
            x,y,u,v=r['rect']
            check(max(a,x)>=min(c,u) or max(b,y)>=min(d,v),f"房间重叠 {r['name']} / {row['name']}")
        rooms.append(dict(name=word(row['name']),rect=[a,b,c,d],floor=floor))
    check(rooms and raw['walls'] and raw['stops'],'至少需要一个区域、一个墙段和一个站点')
    for row in raw['walls']:
        a,b,c,d=vec(row['line'],4)
        kind=row.get('type','wall')
        check((a==c) != (b==d), f'仅支持非零水平或垂直墙段 {row}')
        check(kind in ('wall','door','entry','window','high','opening'),f'未知墙类型 {kind}')
        side=row.get('side',1)
        thick=val(row.get('thickness',10/scale))
        check(side in (1,-1) and 0<thick<80 and 0<=min(a,c)<=max(a,c)<=w and 0<=min(b,d)<=max(b,d)<=h, f'墙段参数错误 {row}')
        a,c=sorted([a,c]);b,d=sorted([b,d])
        walls.append(dict(line=[a,b,c,d],type=kind,side=side,thickness=thick))
        if kind not in ('opening','door'):
            dx,dz=(thick/2,0) if a==c else (0,thick/2)
            blocks.append([a-dx,b-dz,c+dx,d+dz])
    for row in raw.get('items',[]):
        k=row['kind']
        check(k in SIZES,f'未知家具 {k}，可选 {list(SIZES)}')
        x,z=val(row['x']),val(row['z'])
        check(inside(x,z),f'家具中心在房间之外 {row}')
        yaw=number(row.get('yaw',0),'yaw')%360
        dx,dz,dy=[val(row[t]) if t in row else v for t,v in zip('wdh',SIZES[k])]
        if k=='pendant' and 'h' not in row: dy=ceil
        check(min(dx,dz,dy)>0 and dy<=ceil and dx<=w+h and dz<=w+h,f'家具尺寸异常 {row}')
        obj=dict(kind=k,x=x,z=z,w=dx,d=dz,h=dy,yaw=yaw)
        if 'color' in row: obj['color']=paint(row['color'])
        items.append(obj)
        if row.get('solid',k not in ('rug','pendant')):
            s=abs(math.sin(math.radians(yaw)));c=abs(math.cos(math.radians(yaw)))
            rx,rz=(c*dx+s*dz)/2,(c*dz+s*dx)/2
            blocks.append([x-rx,z-rz,x+rx,z+rz])
        if k in ('lamp','pendant','hearth'):
            lights.append([x,dy*(.76 if k!='hearth' else .4),z,1.18 if k!='lamp' else .78])
    for extra in raw.get('blocks',[]):
        r=vec(extra,4)
        check(r[0]<r[2] and r[1]<r[3],f'额外碰撞框顺序错误 {r}')
        blocks.append(r)
    for r in rooms:
        a,b,c,d=r['rect']
        lights.append([(a+c)/2,ceil*.73,(b+d)/2,1.05])
    if 'lights' in raw:
        lights=[vec(a[:3],3)+[number(a[3],'光强',0,5)] for a in raw['lights']]
        check(0<len(lights)<=20,'lights 应为 1–20 盏灯')
    def allowed(x,z):
        return inside(x,z) and not any(a-6.6<x<c+6.6 and b-6.6<z<d+6.6 for a,b,c,d in blocks)
    for i,r in enumerate(raw['stops']):
        name=word(r['name'])
        start=vec(r['from'],6);end=vec(r.get('to',r['from']),6)
        pin=vec(r['pin'],2) if 'pin' in r else [start[0],start[2]]
        check(inside(*pin),f'站点 {name} 的户型标记在室外')
        light=r.get('light',[0,0])
        check(isinstance(light,list) and len(light)==2,'light 为两个 0–2 之间的数值')
        for s in light: number(s,'light',0,2)
        count=max(20,math.ceil(math.dist(start[:3],end[:3])/2))
        for j in range(count+1):
            x,y,z,tx,ty,tz=[a+(b-a)*j/count for a,b in zip(start,end)]
            check(allowed(x,z) and 8<y<ceil-6,f'镜头 {name} 与墙体或家具相交或越界，在图中 ({x/scale:.1f}, {z/scale:.1f}) 附近')
            check(math.hypot(x-tx,z-tz)>2,f'{name} 镜头水平朝向不明')
        stops.append({'name':name,'text':str(r.get('text','')),'from':start,'to':end,'pin':pin,'light':light})
    # Connected walkable cells are a separate invariant from clear camera paths.
    if len(stops)>1:
        step=max(3,math.ceil(max(w,h)/550))
        def nearest(p):
            x,z=p[0],p[2]
            return min(((a,b) for a in range(round(x/step)-2,round(x/step)+3)
                      for b in range(round(z/step)-2,round(z/step)+3) if allowed(a*step,b*step)),
                      key=lambda q:math.hypot(x-q[0]*step,z-q[1]*step),default=None)
        start=nearest(stops[0]['from'])
        check(start is not None,'入口活动空间过窄')
        queue=deque([start]);seen={start};targets={nearest(s['from']) for s in stops}
        while queue and targets:
            x,z=queue.popleft();targets.discard((x,z))
            for a,b in ((x-1,z),(x+1,z),(x,z-1),(x,z+1)):
                if (a,b) in seen:continue
                seen.add((a,b))
                if allowed(a*step,b*step):queue.append((a,b))
        missing=[s['name'] for s in stops if nearest(s['from']) in targets]
        check(not missing,f'从首站无法步行到达 {missing}，请检查门洞、墙段和家具间距')
    start=raw.get('start',0)
    check(type(start) is int and 0<=start<len(stops),'start 从 0 开始计数')
    intro=number(raw.get('intro',6),'intro',0,90)
    palette=raw.get('palette',{})
    check(set(palette)<=PAINT and all(isinstance(v,str) and re.fullmatch('#[a-fA-F0-9]{6}',v) for v in palette.values()), 'palette 使用材质别名和 #RRGGBB 颜色')
    return dict(title=word(raw['title']),subtitle=word(raw.get('subtitle','全屋漫游')),size=[w,h],
        ceiling=ceil,rooms=rooms,walls=walls,items=items,stops=stops,blocks=blocks,lights=lights[:20],
        palette={k:paint(v) for k,v in palette.items()},start=start,intro=intro,
        seconds=number(raw.get('seconds',6),'seconds',1,180),scale=scale,
        north=val(raw.get('north',h/(2*scale))),seed=int(number(raw.get('seed',1593),'seed')))


def build(o):
    raw=json.loads(o.project.read_text(encoding='utf-8'))
    cfg=prepare(raw)
    site=o.site
    if site:
        check(not site.exists() or site.is_dir() and not any(site.iterdir()),'请指定一个新的或空的站点目录，防止误发其他文件')
    def asset(key,default,ext):
        if key not in raw:return default
        if not raw[key] and key!='sky':return None
        f=o.project.parent/raw[key]
        check(f.suffix.lower() in ext and f.is_file(),f'{key} 文件不存在或格式不支持 {f}')
        return f
    plan=asset('plan',None,('.png','.jpg','.jpeg','.webp'))
    sky=asset('sky',ASSETS/'lake.jpg',('.png','.jpg','.jpeg','.webp'))
    audio=asset('music',ASSETS/'theme.m4a',('.m4a','.mp3','.ogg','.wav'))
    if plan and plan.suffix.lower()=='.png':
        import struct
        with plan.open('rb') as fh:
            header=fh.read(24)
        check(header[:8]==bytes.fromhex('89504e470d0a1a0a') and len(header)==24,'底图不是有效 PNG')
        pw,ph=struct.unpack('>II',header[16:24])
        check(list(raw['size'])==[pw,ph],f'请将 size 和底图像素 {pw} × {ph} 对齐')
    if o.check:
        print('户型和路径检查通过');return
    if not o.html and not site:raise ValueError('请指定 --html、--site 或 --check')
    if site and o.html:
        check(site.resolve() not in o.html.resolve().parents,'请把离线版放在站点目录之外')
    if o.video:
        check(site and o.video.is_file() and o.video.suffix.lower()=='.mp4','--video 需要 --site 和已有的 MP4 文件')
    custom=o.scene.read_text(encoding='utf-8') if o.scene else ''
    read=lambda name:(ASSETS/name).read_text(encoding='utf-8')
    dump=lambda value:json.dumps(value,ensure_ascii=False,separators=(',',':'),allow_nan=False).replace('<',r'\u003c')
    for www in ([False] if o.html else [])+([True] if site else []):
        if www:(site/'assets').mkdir(parents=True,exist_ok=True)
        def media(f,stem):
            if f is None:return ''
            if www:
                dest='assets/'+stem+f.suffix.lower()
                shutil.copyfile(f,site/dest)
                return dest
            mime='audio/mp4' if f.suffix.lower()=='.m4a' else mimetypes.guess_type(str(f))[0]
            return 'data:'+mime+';base64,'+base64.b64encode(f.read_bytes()).decode('ascii')
        cad=media(plan if not www or o.share_plan else None,'plan')
        data='const cfg='+dump(cfg)+',CAD='+dump(cad)+',HILLS='+dump(media(sky,'sky'))+';\n'
        code=data+'\n'.join([read(n+'.js') for n in ['model','architecture','furniture','engine','tour','intro']]+[custom,read('controls.js')])
        out=read('shell.html').replace('__AUDIO__',media(audio,'music'))
        fallback=''
        if www and o.video:
            shutil.copyfile(o.video,site/'assets/tour.mp4')
            fallback='<a href="assets/tour.mp4">播放漫游短片</a>'
        out=out.replace('<!--fallback-->',fallback)
        if www:
            (site/'.nojekyll').touch()
            shutil.copyfile(ASSETS/'three.min.js',site/'assets/three.min.js')
            (site/'assets/tour.js').write_text(code,encoding='utf-8')
            scripts='<script src="assets/three.min.js"></script><script src="assets/tour.js"></script>'
        else:
            check('</script' not in custom.lower(),'自定义脚本不能包含 HTML 结束标签')
            scripts='<script>'+read('three.min.js')+'</script>\n<script>'+code+'</script>'
        out=out.replace('__TITLE__',html.escape(cfg['title'])).replace('__SUBTITLE__',html.escape(cfg['subtitle']))
        out=out.replace('<!--scripts-->',scripts)
        file=site/'index.html' if www else o.html
        file.parent.mkdir(exist_ok=True,parents=True)
        file.write_text(out,encoding='utf-8')
        print(file,'站点' if www else '离线',len(cfg['stops']),'站',cfg['intro']+len(cfg['stops'])*cfg['seconds'],'秒','图纸' if cad else '程序线稿')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('project',type=Path)
    p.add_argument('--html',type=Path,help='standalone HTML file')
    p.add_argument('--site',type=Path,help='empty directory for a static web build')
    p.add_argument('--check',action='store_true')
    p.add_argument('--share-plan',action='store_true',help='also include the source plan in the web build')
    p.add_argument('--scene',type=Path,help='optional trusted JS defining decorate(cfg)')
    p.add_argument('--video',type=Path,help='optional MP4 fallback for the web build')
    try:build(p.parse_args())
    except (ValueError,KeyError,IndexError,TypeError,OSError) as e:p.error(str(e))
