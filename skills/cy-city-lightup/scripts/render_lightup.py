"""Static-photo light choreography. All spatial data is stored in a JSON plan."""
import argparse
import json
import os
import subprocess as sp
import sys
import tempfile
sys.dont_write_bytecode = True
from check_env import font_path
from beat_detect import pcm
from pathlib import Path
import cv2 as cv
import numpy as np
from PIL import Image,ImageDraw,ImageFont
cv.setNumThreads(7)

def smooth(x):
    x=min(1.,max(0.,x))
    return x*x*(3-2*x)

def mix(a,b,w):
    return cv.addWeighted(a,1-w,b,w,0)

def photo(path,shot,w,h):
    img=cv.imdecode(np.fromfile(path,dtype=np.uint8),cv.IMREAD_COLOR)
    if img is None:raise ValueError(path)
    H,W=img.shape[:2]
    cw=min(W,round(H*w/h));ch=min(H,round(W*h/w))
    u,v=shot.get('crop',[.5,.5])
    left=round((W-cw)*u);top=round((H-ch)*v)
    zx,zy,zwidth=shot.get('window',[0,0,1])
    left+=round(zx*cw);top+=round(zy*ch)
    cw=round(zwidth*cw);ch=round(zwidth*ch)
    if cw<1 or ch<1 or top<0 or left<0 or top+ch>H+1 or left+cw>W+1:raise ValueError('crop outside bounds')
    img=cv.resize(img[top:top+ch,left:left+cw],(w,h),interpolation=cv.INTER_AREA if cw>=w else cv.INTER_CUBIC)
    if 'grade' in shot:
        g=shot['grade']
        y=(np.arange(256)/255.)**g.get('gamma',1.)
        img=cv.LUT(img,np.uint8(np.clip(255*y*g.get('gain',1),0,255)))
        gray=cv.cvtColor(cv.cvtColor(img,cv.COLOR_BGR2GRAY),cv.COLOR_GRAY2BGR)
        img=mix(gray,img,g.get('saturation',1.))
    return img

def tone(img,target):
    y=cv.cvtColor(img,cv.COLOR_BGR2GRAY)
    # A restrained shadow lift keeps structure visible in skies and silhouettes.
    curve=(np.arange(256)/255.)**.79
    a=(target-10)/max(.01,curve[y].mean())
    lut=np.uint8(np.clip(10+a*curve,0,139))
    m=cv.LUT(y,lut)
    base=cv.merge((cv.add(m,2),m,cv.subtract(m,1)))
    return base,y

def blur(a,s):
    if s<.2:return a
    h,w=a.shape[:2]
    k=max(1,int(s/2.6))
    if k==1:return cv.GaussianBlur(a,(0,0),s)
    small=cv.resize(a,(max(1,w//k),max(1,h//k)),interpolation=cv.INTER_AREA)
    return cv.resize(cv.GaussianBlur(small,(0,0),s/k),(w,h),interpolation=cv.INTER_LINEAR)

def geometry(event,w,h):
    sc=w/960.
    mask=np.zeros((h,w),np.uint8)
    for item in event['shapes']:
        kind=item[0]
        if kind=='ellipse':
            x,y,rx,ry,*a=item[1:]
            cv.ellipse(mask,(round(x*sc),round(y*sc)),(round(rx*sc),round(ry*sc)),a[0] if a else 0,0,360,255,-1,cv.LINE_AA)
        elif kind=='strip':
            pts=np.rint(np.reshape(item[2:],(-1,2))*sc).astype('i')
            cv.polylines(mask,[pts],False,255,max(1,round(sc*item[1])),cv.LINE_AA)
        elif kind in ('poly','polygon'):
            pts=np.rint(np.reshape(item[1:],(-1,2))*sc).astype('i')
            cv.fillPoly(mask,[pts],255,cv.LINE_AA)
        else:raise ValueError(kind)
    if 'cutouts' in event:
        hole=geometry({'shapes':event['cutouts'],'feather':0},w,h)
        mask=cv.subtract(mask,hole)
    return blur(mask,event['feather']*sc)

def layer(img,y,event):
    h,w=y.shape;sc=w/960
    mask=geometry(event,w,h)
    x0,y0,r,b=cv.boundingRect(mask)
    if not r*b:raise ValueError(event)
    pad=round(42*sc)
    area=np.s_[max(0,y0-pad):y0+b+pad,max(0,x0-pad):x0+r+pad]
    color=img[area]
    l=y[area].astype('f')
    b,g,r=cv.split(color)
    warm=cv.subtract(r,b)
    high=cv.subtract(cv.max(cv.max(b,r),g),y[area])
    guide=event['guide']
    s=np.clip((l+warm*guide.get('warmth',.28)+high*.54-guide['low'])/guide['range'],0,1)
    k=guide['floor']
    alpha=mask[area].astype('f')/255*(k+(1-k)*(s*s*(3-2*s)))
    if guide.get('exclude_sky'):
        k=guide['exclude_sky']
        alpha*=np.clip((r.astype('f')-b+k[0])/k[1],0,1)
    if 'blue_red_gate' in guide:
        # Separate cool ridges or glass facades from adjoining warm sky pixels.
        low,high=guide['blue_red_gate']
        t=np.clip((b.astype('f')-r-low)/(high-low),0,1)
        alpha*=t*t*(3.-2.*t)
    alpha*=guide.get('opacity',1.)
    # Color stays on the photographed surface. Only the luminous component spills across its edge.
    core=np.uint8(alpha[:,:,None]*color)
    spread=blur(core,4.1*sc)
    halo=blur(core,13*sc)
    pulse=cv.addWeighted(core,event.get('flash',.31),spread,.125,0)
    pulse=cv.addWeighted(pulse,1,halo,.19,0)
    if event.get('limit_flash'):
        # Taper the flash on existing near-white emitters to protect facade detail.
        headroom=1-event['limit_flash']*(l/255.)**1.5
        pulse=np.uint8(pulse*headroom[:,:,None])
    return area,alpha,pulse

def transform(shot,n,w,h):
    t=(n-shot['start'])/(shot['end']-shot['start'])
    t=.74*t+.26*smooth(t)
    z=1+t*(shot['zoom']-1)
    dx,dy=shot['drift']
    return np.array([[z,0,(1-z)*w/2+t*dx*w/960],[0,z,(1-z)*h/2+t*dy*h/540]],'f')

def glint(img,points,gain,streak=.66):
    # Diffuse anamorphic horizontal flare with a very small white core at the tower tip.
    w=img.shape[1];sc=w/960
    for x,y in points:
        dx,dy=round(170*sc),round(30*sc)
        u,v=round(x*sc),round(y*sc)
        x0=max(u-dx,0);y0=max(v-dy,0)
        target=img[y0:v+dy,x0:u+dx]
        yy,xx=np.mgrid[:target.shape[0],:target.shape[1]].astype('f')
        xx=(xx+x0-u)/sc;yy=(yy+y0-v)/sc
        a=np.exp(-.5*((xx/57)**2+(yy/1.22)**2))*streak+np.exp(-.5*((xx/8)**2+(yy/8)**2))*.98
        target[:]=np.clip(target+a[:,:,None]*np.array([212,226,240],'f')*gain,0,255)
    return img

def wave_masks(spec,w,h):
    """Feathered skyline and normalized heights. Geometry follows the source photo before camera motion."""
    outline=np.asarray(spec['horizon'],dtype='f')
    x=np.linspace(0,960,w,dtype='f')
    y=np.linspace(0,540,h,dtype='f')[:,None]
    skyline=np.interp(x,outline[:,0],outline[:,1]).astype('f')[None,:]
    boundary=spec.get('edge',12)
    ground=np.clip(.5+(y-skyline)/(boundary*2),0,1)
    ground=ground*ground*(3-2*ground)
    # A shared elevation keeps the rising wave continuous above narrow, tall towers.
    # Only the ground/sky separation follows the detailed building silhouettes.
    if 'ramp_horizon' in spec:
        horizon=float(spec['ramp_horizon'])
        skyline=np.full_like(skyline,horizon)
        if not 0<horizon<540:raise ValueError('ramp_horizon')
    return ground,np.clip((y-skyline)/np.maximum(540-skyline,1),0,1),np.clip(y/skyline,0,1)

def wave_frame(scene,img,hot,masks,spec,n):
    ground,lower,upper=masks
    idx=n-spec['start']
    # Modulate each stop along its own height without an opaque horizontal wipe.
    # The delay tapers to zero at the endpoints, so each zone finishes at full opacity.
    def ramp(weight,field,bend):
        return weight+(2*field-1)*(weight*(1-weight)*bend)
    g=ramp(spec['land'][idx],lower,spec['land_bend'])
    a=ramp(spec['sky'][idx],upper,spec['sky_bend'])
    opacity=ground*g+(1-ground)*a
    target=mix(img,hot,spec['bloom'][idx])
    return cv.blendLinear(target,scene,opacity,1.-opacity)

def finale(scene,spec,n):
    """Wide horizontal optical bloom. The glow is additive and independent of the background fade."""
    i=n-spec['start']
    if not 0<=i<len(spec['envelope']):return scene
    gain=spec['envelope'][i]
    h,w=scene.shape[:2];sc=w/960
    out=scene.copy()
    for x,y in spec['points']:
        r=spec.get('radius',185)
        y0=max(0,round((y-86)*sc));y1=min(h,round((y+86)*sc))
        patch=out[y0:y1]
        dx=(np.arange(w,dtype='f')[None,:]/sc-x)
        dy=(np.arange(y0,y1,dtype='f')[:,None]/sc-y)
        halo=np.exp(-.5*((dx/34)**2+(dy/23)**2))*.47
        halo+=np.exp(-.5*((dx/11)**2+(dy/11)**2))*1.08
        flare=np.exp(-.5*((dx/r)**2+(dy/1.65)**2))*.98
        flare+=np.exp(-.5*((dx/(r*.85))**2+(dy/5.3)**2))*.22
        flare+=np.exp(-.5*((dx/1.3)**2+(dy/17)**2))*.56
        patch[:]=np.clip(patch+(halo[:,:,None]*np.array([219,242,255],'f')+
                       flare[:,:,None]*np.array([255,245,221],'f'))*gain,0,255)
    return out

def render_shot(plan,shot,folder,w,h):
    fps=plan['fps']
    img=photo(folder/shot['photo'],shot,w,h)
    base,y=tone(img,shot['gray'])
    layers=[]
    lit=img
    for e in shot['events']:
        area,alpha,pulse=layer(img,y,e)
        layers.append((e['frame'],area,alpha,pulse))
        emitter=e['guide'].get('emit_rgb')
        if emitter:
            # Local light from the real window pattern. Its mask stays inside the active layer.
            if lit is img:lit=img.copy()
            energy=np.clip((y[area].astype('f')-12.)/88,0,1)
            energy=(.35+.65*energy)*alpha
            radiance=energy+.44*blur(energy,3*w/960.)
            boost=np.clip(radiance[:,:,None]*np.array(emitter[::-1],'f'),0,255).astype('uint8')
            cv.add(lit[area],boost,dst=lit[area])
        # A sustained last beat can spread along adjacent architectural details.
        # Expansions share their parent's timing and never create new drum triggers.
        for extra in e.get('spread',[]):
            shape={**e,**extra}
            area,alpha,light=layer(img,y,shape)
            layers.append((e['frame']+extra['delay'],area,alpha,cv.convertScaleAbs(light,alpha=extra.get('spill',.4))))
    keep=base.copy()
    acc=np.zeros((h,w),'f')
    drop=shot['drop_frame'];peak=shot['peak']
    bloom=blur(img,w*.008)
    hot=cv.addWeighted(img,1.03,bloom,.081,1)
    fade=shot.get('fade')
    wave=shot.get('drop_wave')
    if wave:
        assert all(len(wave[key])==peak-wave['start'] for key in ('land','sky','bloom'))
        assert all(all(0<=a<=b<=1 for a,b in zip(wave[k],wave[k][1:])) for k in ('land','sky'))
        masks=wave_masks(wave,w,h)
    for n in range(shot['start'],shot['end']+1):
        # Alpha union is monotonic. Each highlight has its own short, non-retriggering envelope.
        active=[]
        for frame,area,alpha,pulse in layers:
            age=n-frame
            if age in (0,1):
                a=acc[area]
                np.maximum(a,alpha*(.43 if age==0 else 1.),out=a)
                keep[area]=cv.blendLinear(lit[area],base[area],a,1-a)
            if 0<=age<=4:active.append((area,pulse,[.45,1,.69,.31,.085][age]))
        scene=keep.copy() if active else keep
        for area,pulse,gain in active:
            patch=scene[area]
            cv.addWeighted(patch,1,pulse,gain,0,dst=patch)
        if wave and wave['start']<=n<peak:
            scene=wave_frame(scene,img,hot,masks,wave,n)
        elif n>=drop:
            if n<peak:
                t=(n-drop+1)/(peak-drop+1)
                scene=mix(keep,hot,.14+.86*smooth(t))
            else:
                scene=mix(hot,img,smooth((n-peak)/4))
        if shot.get('flare') and abs(n-shot['flare']['frame'])<3:
            scene=glint(scene.copy(),shot['flare']['points'],[1,.65,.21][abs(n-shot['flare']['frame'])],.035)
        if shot.get('glints') and abs(n-shot['glints']['frame'])<3:
            scene=glint(scene.copy(),shot['glints']['points'],[1,.48,.08][abs(n-shot['glints']['frame'])])
        if 'finale' in shot:scene=finale(scene,shot['finale'],n)
        scene=cv.warpAffine(scene,transform(shot,n,w,h),(w,h),flags=cv.INTER_CUBIC,borderMode=cv.BORDER_REFLECT101)
        if fade and n>=fade[0]:
            opacity=1-smooth((n-fade[0])/(fade[1]-fade[0]))
            scene=cv.convertScaleAbs(scene,alpha=opacity)
        yield scene

def title_frames(plan,w,h):
    spec=plan['endcard'];scale=w/1920.
    # Typeset one line at a time and align the bounding boxes, including the side bearings.
    layers=[]
    for text,sz,tracking,offset,opacity in [(spec['title'],47,4.5,-25,255),(spec['sub'],34,5.5,24,238)]:
        f=ImageFont.truetype(spec['font'],round(sz*scale*3))
        canvas=Image.new('L',(w*2,int(150*scale*3)))
        d=ImageDraw.Draw(canvas)
        x=10.
        for letter in text:
            d.text((x,6),letter,font=f,fill=opacity)
            x+=d.textlength(letter,font=f)+tracking*3*scale
        if not canvas.getbbox() or x > w*2:
            raise ValueError('Empty or excessively long end card line. Shorten the title.')
        glyphs=canvas.crop(canvas.getbbox())
        glyphs=glyphs.resize(tuple(round(s/3) for s in glyphs.size),Image.Resampling.LANCZOS)
        rect=np.array(glyphs)
        ph,pw=rect.shape
        layers.append((rect,(w-pw)//2,(h-ph)//2+round(offset*scale)))
    for n in range(spec['start'],plan['frames']):
        img=np.zeros((h,w),np.uint8)
        for j,(line,x,y) in enumerate(layers):
            a=(n-spec['start']+1-j*1.7)/(spec['peak']-spec['start']+1-j*1.7)
            ph,pw=line.shape
            edge=np.clip(a*1.6-.6*np.linspace(0,1,pw),0,1)
            img[y:y+ph,x:x+pw]=np.uint8(line*edge*smooth(a*1.8))
        glow=max(0,1-abs(n-spec['peak'])/5)
        if glow:img=cv.addWeighted(img,1,blur(img,5*scale),glow*.7,0)
        yield cv.cvtColor(img,cv.COLOR_GRAY2BGR)

def frame_source(plan,home,w,h):
    for s in plan['shots']:
        print(s['name'],s['start'],s['end'],flush=True)
        yield from render_shot(plan,s,home,w,h)
    yield from title_frames(plan,w,h)


def read_plan(path):
    """Validate the shared 30 fps, eight-shot format before opening an encoder."""
    plan = json.loads(path.read_text('utf-8-sig'))
    if plan['fps'] != 30 or plan.get('coords') != [960, 540] or len(plan['shots']) != 8:
        raise ValueError('Use 30 fps, 960 x 540 design coordinates and eight shots.')
    cursor = 0
    for shot in plan['shots']:
        events = shot['events']
        times = [e['frame'] for e in events]
        if not times or times != sorted(set(times)) or shot['start'] != cursor:
            raise ValueError('Non-contiguous shot or unordered hits: ' + shot['name'])
        if not cursor < times[0] <= times[-1] < shot['drop_frame'] < shot['peak'] <= shot['end']:
            raise ValueError('Check shot timing: ' + shot['name'])
        a, b = shot['drop_s']
        if not cursor/30 <= a <= b <= shot['end']/30:
            raise ValueError('Drop search window outside its shot.')
        for hit in events:
            if abs(hit['seconds'] * 30 - hit['frame']) > 1.01:
                raise ValueError('Hit time does not match frame: ' + hit['label'])
            if not hit['shapes'] or hit['feather'] <= 0 or hit['guide']['range'] <= 0:
                raise ValueError('Missing mask, feather or luminance range: ' + hit['label'])
            if not np.any(geometry(hit,640,360) > 114):
                raise ValueError('Empty or too faint mask: ' + hit['label'])
        if not all(0 <= v <= 1 for v in shot.get('crop', [.5,.5])):
            raise ValueError('crop values must be within [0, 1].')
        cursor = shot['end'] + 1
    tail = plan['endcard']
    if tail['start'] != cursor or not cursor < tail['peak'] < plan['frames']:
        raise ValueError('End card must follow the last shot.')
    s = plan['shots'][-1]
    wave = s['drop_wave']
    tip = s['finale']
    if len(s['events']) != 5 or s['events'][-1]['frame'] >= wave['start']:
        raise ValueError('Use four window hits, then the entire facade before the wave.')
    if s['peak'] - wave['start'] != 9 or s['drop_frame'] != wave['start'] + 4:
        raise ValueError('Use nine frames for the wave, with sky starting on its fifth frame.')
    for key in ('land', 'sky', 'bloom'):
        curve = wave[key]
        if len(curve) != 9 or any(not 0 <= x <= 1 for x in curve) or sorted(curve) != curve:
            raise ValueError('Invalid wave curve: ' + key)
    if not (wave['land'][0] > 0 and wave['sky'][:4] == [0]*4 and wave['sky'][4] > 0
            and wave['land'][-1] == wave['sky'][-1] == 1):
        raise ValueError('The ground must wake up before the sky, and both must reach full color.')
    if (not tip['points'] or tip['start'] <= s['peak'] or tip['start'] + 5 != s['end']
            or np.argmax(tip['envelope']) != 2 or s['fade'] != [s['end']-3, cursor]):
        raise ValueError('Check the finale, its peak and fade before the end card.')
    if not all(str(tail[k]).strip() for k in ('title','sub')):
        raise ValueError('Both title lines are required.')
    return plan


def dimensions(plan, width=None, height=None):
    if width is None and height is None:
        width, height = plan.get('width',2560), plan.get('height',1440)
    elif height is None:
        height = width * 9 // 16
    elif width is None:
        width = height * 16 // 9
    if min(width,height) < 180 or width*9 != height*16 or width%2 or height%2:
        raise ValueError('Choose even 16:9 dimensions, e.g. 2560 x 1440 or 1920 x 1080.')
    return width, height


def audio_info(path):
    data = json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','a:0',
                      '-show_entries','stream=codec_name,duration,start_time:format=duration',
                      '-of','json',str(path)]))
    if not data.get('streams'):
        raise ValueError('No audio track found.')
    a = data['streams'][0]
    return a['codec_name'], float(a.get('duration', data.get('format',{}).get('duration', 0)))


def copy_audio(codec, length, seconds):
    return codec == 'aac' and abs(length-seconds) <= 1/30


def render(path, width=None, height=None, dest=None, audio=None, force=False):
    plan = read_plan(path)
    home = path.parent
    if plan.get('selection_approved') is not True:
        raise ValueError('Gate 1: show the contact sheet and record user approval in selection_approved first.')
    w,h = dimensions(plan,width,height)
    audio = (audio or home/plan['audio']).resolve()
    dest = dest or home/plan['video']
    photos = [(home/s['photo']).resolve() for s in plan['shots']]
    if dest.suffix.lower() != '.mp4' or dest.resolve() in [path,audio,*photos]:
        raise ValueError('Choose a distinct MP4 output.')
    if dest.exists() and not force:
        raise FileExistsError(str(dest) + ' already exists. Choose another output or use --force.')
    for source in [audio,*photos]:
        if not source.is_file():
            raise FileNotFoundError(source)
    title = plan['endcard']
    if title.get('font','auto') == 'auto':
        cjk = any(ord(ch)>255 for ch in title['title'] + title['sub'])
        title['font'] = font_path('cjk' if cjk else 'light')
        if not title['font']:
            raise RuntimeError('Set LIGHTUP_CJK_FONT for East Asian titles.')
    else:
        title['font'] = str(home/title['font'])
    next(title_frames(plan,w,h))
    seconds = plan['frames']/plan['fps']
    codec,length = audio_info(audio)
    samples = pcm(audio,seconds=seconds)
    if len(samples)/22050 < seconds - 1/30:
        raise ValueError('Audio is too short. Supply a full-length track, without silent padding.')
    direct = copy_audio(codec,length,seconds)
    opts = ['-c:a','copy'] if direct else ['-af',f'atrim=duration={seconds:.9f},asetpts=PTS-STARTPTS',
                                            '-c:a','aac','-b:a','256k']
    print(f'{w} x {h} | {plan["frames"]} frames |', 'AAC copy' if direct else 'AAC encode, from start')
    dest.parent.mkdir(exist_ok=True,parents=True)
    cuts = [s['start'] for s in plan['shots']] + [title['start']]
    # Stage beside the destination. A failed process never truncates a previous movie.
    with tempfile.TemporaryDirectory(prefix='.lightup-',dir=dest.parent) as work:
        stage = Path(work)/'render.mp4'
        cmd = ['ffmpeg','-hide_banner','-nostdin','-v','error','-n',
               '-f','rawvideo','-pix_fmt','bgr24','-s',f'{w}x{h}','-framerate',str(plan['fps']),'-i','pipe:0',
               '-i',str(audio),'-map','0:v:0','-map','1:a:0','-map_metadata','-1','-map_chapters','-1',
               '-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=bicubic+accurate_rnd,format=yuv420p',
               '-c:v','libx264','-crf','17','-preset','fast','-threads',str(min(12,os.cpu_count() or 4)),
               '-pix_fmt','yuv420p','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709',
               '-force_key_frames',','.join(str(n/plan['fps']) for n in cuts),
               *opts,'-movflags','+faststart',str(stage)]
        with sp.Popen(cmd,stdin=sp.PIPE) as proc:
            for count,frame in enumerate(frame_source(plan,home,w,h),1):
                proc.stdin.write(memoryview(np.ascontiguousarray(frame)))
            proc.stdin.close()
            if proc.wait() or count != plan['frames']:
                raise RuntimeError('Incomplete render.')
        outcodec, duration = audio_info(stage)
        if outcodec != 'aac' or abs(duration-seconds) > .05:
            raise RuntimeError('Audio length or codec check failed.')
        pcm(stage,seconds=seconds)
        if dest.exists() and not force:
            raise FileExistsError(dest)
        stage.replace(dest)
    print(dest)


def grids(path, folder, force):
    """Draw design coordinates on the exact 16:9 crop; never touch original photos."""
    plan = read_plan(path)
    if plan.get('selection_approved') is not True:
        raise ValueError('Gate 1: get user approval before mapping photos.')
    folder.mkdir(exist_ok=True,parents=True)
    photos = [(path.parent / s['photo']).resolve() for s in plan['shots']]
    files = [folder / f'grid_{i:02}.jpg' for i in range(1,len(photos)+1)]
    if any(dst.resolve() in photos for dst in files):
        raise ValueError('A grid would replace a source photo.')
    if not force and any(dst.exists() for dst in files):
        raise FileExistsError('Grid already exists. Change --grid-dir or pass --force.')
    for shot,source,target in zip(plan['shots'],photos,files):
        img = photo(source,shot,960,540)
        grid = img.copy()
        for x in range(0,960,40):
            cv.line(grid,(x,0),(x,539),(255,248,190),1)
        for y in range(0,540,40):
            cv.line(grid,(0,y),(959,y),(255,248,190),1)
        img = mix(img,grid,.28)
        labels = [(x,(x+1,y)) for x in range(0,960,40) for y in (14,535)]
        labels += [(y,(x,y-1)) for y in range(40,540,40) for x in (1,932)]
        for value,pt in labels:
            cv.putText(img,str(value),pt,0,.39,(0,0,0),2,cv.LINE_AA)
            cv.putText(img,str(value),pt,0,.39,(255,255,255),1,cv.LINE_AA)
        cv.imencode('.jpg',img,[cv.IMWRITE_JPEG_QUALITY,97])[1].tofile(target)
    print('Crop grids:',folder)


if __name__=='__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('plan',type=Path)
    ap.add_argument('--width',type=int)
    ap.add_argument('--height',type=int)
    ap.add_argument('-o','--output',type=Path)
    ap.add_argument('--audio',type=Path)
    ap.add_argument('--force',action='store_true',help='Replace an existing movie after successful encoding.')
    ap.add_argument('--grid-dir',type=Path,help='Write only 960 x 540 calibration stills; do not render.')
    args=ap.parse_args()
    if args.grid_dir:
        grids(args.plan.resolve(),args.grid_dir,args.force)
        raise SystemExit(0)
    render(args.plan.resolve(),args.width,args.height,args.output,args.audio,args.force)
