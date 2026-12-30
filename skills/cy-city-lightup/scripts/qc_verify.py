"""Verify decoded pictures, temporal onsets and packet-level audio identity. Create review sheets."""
import argparse
import hashlib
import json
import subprocess as sp
import sys
sys.dont_write_bytecode = True
from pathlib import Path
from fractions import Fraction
import cv2 as cv
import numpy as np
from PIL import Image,ImageDraw
from beat_detect import flux, pcm
from check_env import label_font, font_path
from render_lightup import geometry,transform,wave_masks,read_plan,dimensions,copy_audio

def probe(path):
    meta=json.loads(sp.check_output(['ffprobe','-v','error','-of','json','-show_entries',
        'stream=codec_name,codec_type,width,height,pix_fmt,r_frame_rate,avg_frame_rate,nb_frames,duration,start_time,sample_rate,channels,time_base:format=duration',str(path)]))
    v=next((a for a in meta['streams'] if a['codec_type']=='video'),None)
    a=next((a for a in meta['streams'] if a['codec_type']=='audio'),None)
    if not a:raise ValueError(f'No audio stream in {path.name}')
    packets=json.loads(sp.check_output(['ffprobe','-v','error','-of','json','-select_streams','a:0','-show_packets','-show_data_hash','sha256',
        '-show_entries','packet=pts,dts,duration,size,data_hash',str(path)]))['packets']
    digest=sp.check_output(['ffmpeg','-v','error','-i',str(path),'-map','0:a:0','-c','copy','-f','hash','-']).decode().strip()
    return {'file':path.name,'video':v,'audio':a,'duration_s':float(meta['format']['duration']),
        'payload_sha256':digest,'audio_packets':len(packets),'timestamped_packets_sha256':hashlib.sha256(json.dumps(packets,sort_keys=True).encode()).hexdigest()}

def verify(video, source, meta, src, w, h, plan):
    a, v = meta['audio'], meta['video']
    if not v:
        raise ValueError('No video stream.')
    duration = plan['frames'] / plan['fps']
    original = src['audio']
    direct = copy_audio(original['codec_name'],float(original.get('duration',src['duration_s'])),duration)
    meta['audio_mode'] = 'copy' if direct else 'transcode'
    meta['same_packets'] = all(src[k]==meta[k] for k in
        ['payload_sha256','audio_packets','timestamped_packets_sha256']) and all(
        original.get(k) == a.get(k) for k in ('duration','start_time','time_base'))
    # AAC transcoding changes bytes. Compare decoded waveforms at the same sample positions.
    x, y = (pcm(p, seconds=duration) for p in (source,video))
    count = min(len(x),len(y))
    x,y = x[:count].astype('float64'),y[:count].astype('float64')
    corr = float(np.dot(x,y)/(np.linalg.norm(x)*np.linalg.norm(y)+1e-16))
    meta['pcm_correlation'] = round(corr,6)
    meta['audio_match'] = meta['same_packets'] if direct else corr > .93
    meta['audio_offset_ms'] = 1000*float(a['start_time'])
    meta['stream_ok'] = all([
        v['codec_name']=='h264',v['pix_fmt']=='yuv420p',v['width']==w,v['height']==h,
        Fraction(v['r_frame_rate'])==Fraction(v['avg_frame_rate'])==plan['fps'],
        int(v['nb_frames'])==plan['frames'],abs(float(v['duration'])-duration)<.0001,
        abs(meta['duration_s']-duration)<.05,float(v['start_time'])==float(a['start_time'])==0,
        abs(float(a['duration'])-duration)<.05, a['codec_name']=='aac',meta['audio_match']])
    return meta


def thumb(x,w):
    return cv.resize(x,(w,w*9//16),interpolation=cv.INTER_AREA)

def decode(path,plan,selection):
    # Decode at the source resolution. Keep small measurements and only requested stills.
    cap=cv.VideoCapture(str(path))
    stills={};gray=[];col=[];difference=[];border=[];title=[];events={};previous=None
    cuts=[s['start'] for s in plan['shots']]
    j=-1
    idx=0
    while cap.grab():
        ok,img=cap.retrieve()
        if not ok:raise ValueError('decode '+str(idx))
        if idx in selection:stills[idx]=thumb(img,800)
        small=thumb(img,640)
        y=cv.cvtColor(small,cv.COLOR_BGR2GRAY)
        chroma=cv.cvtColor(small,cv.COLOR_BGR2YCrCb)[:,:,1:].astype('f')-128
        c=np.hypot(chroma[:,:,0],chroma[:,:,1])
        gray.append(float(y.mean()));col.append(float(c.mean()))
        border.append(float(y[:,:120].mean()+y[:,-120:].mean()))
        title.append(float(y[135:225,230:410].mean()))
        difference.append(float(cv.absdiff(small,previous).mean()) if previous is not None else 0.)
        previous=small
        if idx in cuts:
            j=cuts.index(idx);s=plan['shots'][j]
            regions=[]
            for ev in s['events']:
                m=geometry(ev,640,360).astype('f')/255
                regions.append(np.where(m>.45))
                events[ev['frame']]={}
        if j>=0 and idx<=s['end']:
            # Register the moving frame to the photo. The signal is measured from the encoded MP4 only.
            mat=transform(s,idx,640,360)
            stable=cv.warpAffine(y.astype('f')+.70*c,mat,(640,360),flags=cv.INTER_LINEAR|cv.WARP_INVERSE_MAP,borderMode=cv.BORDER_REPLICATE)
            for ev,region in zip(s['events'],regions):
                at=ev['frame']
                if abs(idx-at)<=3:events[at][idx]=float(stable[region].mean())
        idx+=1
    cap.release()
    return stills,np.array(gray),np.array(col),np.array(difference),np.array(border),np.array(title),events

def onset(times,series):
    delta=np.diff(series)
    if not len(delta) or delta.max()<.5:return None
    # First rise that carries at least 40% of the strongest one-frame step.
    pos=np.flatnonzero(delta>=delta.max()*.40)[0]
    return int(times[pos+1])

def wave_profile(stills,shot):
    """Measure decoded RGB spread on either side of the registered skyline, excluding the tower."""
    wave=shot['drop_wave'];start=wave['start'];stop=shot['peak']-1
    h,w=stills[start].shape[:2]
    land,_,_=wave_masks(wave,w,h)
    tower=geometry(shot['events'][-1],w,h)>90
    outside=cv.dilate(tower.astype('uint8'),np.ones((17,17),np.uint8))==0
    regions={'land':(land>.98)&outside,'sky':(land<.02)&outside,'facade':tower}
    data={}
    for idx in range(shot['start'],shot['end']+1):
        img=stills[idx]
        m=transform(shot,idx,w,h)
        spread=np.ptp(img,axis=2)
        stable=cv.warpAffine(spread,m,(w,h),flags=cv.INTER_LINEAR|cv.WARP_INVERSE_MAP,borderMode=cv.BORDER_REPLICATE)
        row={key:round(float(stable[mask].mean()),3) for key,mask in regions.items()}
        row['luma']=round(float(cv.cvtColor(img,cv.COLOR_BGR2GRAY).mean()),3)
        row['color_area_pct']=round(100*float((spread>15).mean()),3)
        row['top_third_color_pct']=round(100*float((spread[:h//3]>15).mean()),3)
        data[idx]=row
    observed={}
    for zone in ['land','sky']:
        y0=data[start-1][zone]
        change=data[stop][zone]-y0
        observed[zone]=next((n for n in range(start-2,stop+1) if change>0 and
                              (data[n][zone]-y0)/change>=.04),None)
    tip=shot['finale']['start']
    flare_peak=max(range(tip-1,tip+5),key=lambda n:data[n]['luma'])
    before=shot['events'][-1]['frame']-1
    return {'method':'Mean max(RGB)-min(RGB) in registered sky and land masks outside the facade. Onset at 4% of the change from the frame before the wave to the last wave frame. Color area uses channel spread >15 out of 255 on an 800px-wide decode.',
            'land_onset':observed['land'],'sky_onset':observed['sky'],'star_luma_peak':flare_peak,
            'wave_pass':observed['land']==start and observed['sky']==shot['drop_frame']
                    and data[before]['facade']<data[start-1]['facade'] and flare_peak==tip+2
                    and all(data[n+1]['luma']<data[n]['luma'] for n in range(flare_peak,shot['end'])),
            'samples':data}

def measure(plan,path,selection):
    still,ys,cs,diff,border,title,events=decode(path,plan,selection)
    fps=plan['fps']
    if len(ys)!=plan['frames']:
        raise ValueError(f"Decoded {len(ys)} frames, expected {plan['frames']}")
    t,f,_=flux(path)
    floor=max(1e-5,float(np.percentile(f,95))*.055)
    shots=[];level=ys+.7*cs
    for s in plan['shots']:
        start=s['start']
        cut=int(start-3+np.argmax(diff[start-3:start+4])) if start else 0
        # Select an observed transient in the supplied beat window with half a hop of tolerance.
        a,b=s['drop_s']
        loc=np.flatnonzero((t>=a-.005)&(t<=b+.005))
        if not len(loc):raise ValueError('Audio ends before a drop window.')
        ix=loc[np.argmax(f[loc])]
        beat=float(t[ix])
        ids=np.arange(round(a*fps)-3,min(round(b*fps)+6,s['end']+1))
        wave=wave_profile(still,s) if 'drop_wave' in s else None
        drop=wave['sky_onset'] if wave else onset(ids,level[ids])
        peak_ids=np.arange(ids[0],min(s['end']+1,max(ids[-1]+1,s['peak']+3)))
        peak=int(peak_ids[np.argmax(level[peak_ids])])
        hit_rows=[]
        for ev in s['events']:
            sec=ev['seconds'];at=ev['frame']
            # Measure the maximum local spectral change within the annotated pulse.
            p=np.flatnonzero(abs(t-sec)<=.052)
            audio=float(t[p[np.argmax(f[p])]])
            frames=list(events[at])
            values=list(events[at].values())
            frame=onset(frames,values)
            hit_rows.append({'region':ev['label'],'annotated_s':sec,'flux_s':round(audio,5),'transient_present':bool(f[p].max()>=floor),'render_target_frame':at,'observed_frame':frame,
                'offset_vs_annotation_frames':None if frame is None else frame-round(sec*fps),
                'offset_vs_flux_ms':None if frame is None else round(1000*(frame/fps-audio),2),
                'offset_vs_target_frames':None if frame is None else frame-at,
                'offset_vs_flux_frames':None if frame is None else frame-round(audio*fps),
                'local_signal':[round(v,2) for v in values]})
        shots.append({'name':s['name'],'start':start,'observed_cut':cut,'cut_error_frames':cut-start,
            'gray_on_cut':round(float(ys[start]),2),'drop_window_s':[a,b],'audio_flux_s':round(beat,5),
            'accent_present':bool(f[ix]>=floor),'drop_observed_frame':drop,'drop_error_frames':None if drop is None else drop-round(beat*fps),
            'drop_error_ms':None if drop is None else round(1000*(drop/fps-beat),2),
            'target_peak':s['peak'],'observed_peak':peak,
            'exposure_curve':[[int(n),round(float(ys[n]),2),round(float(cs[n]),2)] for n in ids],
            'hits':hit_rows})
        if wave:shots[-1]['wave']=wave
    tail=plan['endcard']['start']
    blacks=np.flatnonzero((border<.05)&(np.arange(len(ys))>plan['shots'][-1]['peak']))
    first=int(blacks[0]) if len(blacks) else None
    hits=[row for s in shots for row in s['hits']]
    checks={'frames_decoded':len(ys),'hits_checked':len(hits),'title_cut':first,'title_cut_error_frames':None if first is None else first-tail,
        'title_center_luma_max':round(float(title[tail:].max()),2),'black_frames_in_shots':np.flatnonzero(ys[:tail]<1).tolist(),
        'cut_error_frames':[s['cut_error_frames'] for s in shots],
        'drop_errors_frames':[s['drop_error_frames'] for s in shots],
        'drop_errors_ms':[s['drop_error_ms'] for s in shots],
        'peak_errors_frames':[s['observed_peak']-s['target_peak'] for s in shots],
        'hit_exceptions':[v for v in hits if not v['transient_present'] or v['observed_frame'] is None or abs(v['offset_vs_flux_ms'])>33.33 or abs(v['offset_vs_annotation_frames'])>1]}
    checks['timing_pass']=bool(len(ys)==plan['frames'] and first==tail and not checks['black_frames_in_shots']
        and not any(checks['cut_error_frames']) and not any(checks['peak_errors_frames'])
        and all(r.get('wave',{}).get('wave_pass',True) for r in shots)
        and all(s['accent_present'] for s in shots) and not checks['hit_exceptions'] and all(v is not None and abs(v)<=33.33 for v in checks['drop_errors_ms']))
    return checks,shots,still


DARK = (13,17,24)
TEXT = (241,243,247)
MUTED = (168,183,200)
GOLD = (247,191,106)
SHEETS = ['overview_16.jpg','finale_10fps.jpg','detail.jpg']


def caption(board,x,y,value,width,size=22,color=TEXT):
    if not font_path('cjk') and not value.isascii():
        value = value.encode('ascii','ignore').decode().strip() or 'Photo'
    f = label_font(value,size)
    d = ImageDraw.Draw(board)
    while value and d.textlength(value,font=f)>width:
        value = value[:-1]
    d.text((x,y),value,font=f,fill=color,anchor='lt')


def tile(board,im,x,y,w):
    board.paste(Image.fromarray(cv.cvtColor(thumb(im,w),cv.COLOR_BGR2RGB)),(x,y))


def overview(plan,frames,folder):
    image = Image.new('RGB',(2656,1806),DARK)
    caption(image,28,25,plan['review']['label']+'   /   08 SHOTS',800,33)
    caption(image,850,33,'LEFT   Local lights      /      RIGHT   Full color peak',1190,24,MUTED)
    for j,s in enumerate(plan['shots']):
        x = 28 + j%2*1313
        y = 95 + j//2*424
        caption(image,x,y,f"{j+1:02}   {s['name']}",535,23,GOLD)
        local = s['events'][len(s['events'])//2]['frame']+1
        for k,n in enumerate([local,s['peak']]):
            caption(image,x+647*k+550,y+2,f'F {n:03}',86,19,MUTED)
            tile(image,frames[n],x+647*k,y+35,640)
    image.save(folder/SHEETS[0],quality=96,subsampling=0)


def sequence(plan):
    last = plan['shots'][-1]
    phase = plan['review'].get('wave_phase',2)
    if phase not in (0,1,2):
        raise ValueError('wave_phase must be 0, 1 or 2.')
    return list(range(last['start']+phase,last['end']+1,3))


def final_sheet(plan,frames,folder):
    scene = plan['shots'][-1]
    order = sequence(plan)
    canvas = Image.new('RGB',(2966,100+319*((len(order)+5)//6)),DARK)
    caption(canvas,28,24,'08   /   '+scene['name'],755,33)
    label = (f"10 fps    /    F{scene['events'][-1]['frame']} facade    "
             f"F{scene['drop_wave']['start']} ground    F{scene['drop_frame']} sky    "
             f"F{scene['peak']} peak    F{scene['finale']['start']+2} star")
    caption(canvas,810,30,label,2040,25,MUTED)
    for k,n in enumerate(order):
        x,y = 28+k%6*486,86+k//6*319
        tile(canvas,frames[n],x,y,480)
        color = GOLD if scene['events'][-1]['frame']<=n<=scene['peak'] or n==scene['finale']['start']+2 else MUTED
        caption(canvas,x,y+280,f'F {n:03}     {n/30:.3f} s',475,21,color)
    canvas.save(folder/SHEETS[1],quality=96,subsampling=0)


def detail_groups(plan):
    groups = []
    numbers = plan['review'].get('detail_shots',[1,5,8])
    if len(numbers)!=3 or numbers[-1]!=8 or not all(1<=n<=8 for n in numbers):
        raise ValueError('Choose two shot numbers followed by 8 for detail_shots.')
    for num in numbers:
        s = plan['shots'][num-1]
        seq = [(s['start'],'Base')]
        seq.extend((e['frame']+1,e['label']) for e in s['events'])
        if num!=8:
            seq.extend([(s['drop_frame'],'Drop'),(s['peak'],'Peak')])
        else:
            t = s['events'][-1]['frame']
            a,b,p = s['drop_wave']['start'],s['drop_frame'],s['peak']
            end = s['finale']['start']+2
            seq = seq[:5]+[(t,'Facade'),(t+1,'Crown'),(a,'Ground'),(b-1,'City'),
                           (b,'Sky'),(b+2,'Rise'),(p-1,'Full color'),(p,'Peak'),
                           (end-1,'Streak'),(end,'Star peak'),(s['end'],'Fade'),
                           (plan['endcard']['peak'],'Title'),(plan['frames']-1,'Hold')]
        groups.append((f"{num:02}   {s['name']}",seq))
    return groups


def details(plan,frames,folder):
    groups = detail_groups(plan)
    board = Image.new('RGB',(2966,98+sum(68+314*((len(seq)+5)//6) for _,seq in groups)),DARK)
    caption(board,28,24,plan['review']['label']+'   /   HIT SEQUENCE',2000,32)
    y = 92
    for title,seq in groups:
        caption(board,28,y,title,2440,25,GOLD)
        for k,(n,label) in enumerate(seq):
            x,top = 28+k%6*486,y+42+k//6*314
            tile(board,frames[n],x,top,480)
            caption(board,x,top+278,f'F {n:03}      {label}',473,20,MUTED)
        y += 68+314*((len(seq)+5)//6)
    board.save(folder/SHEETS[2],quality=96,subsampling=0)


def selection(plan):
    last = plan['shots'][-1]
    wanted = set(range(last['start'],last['end']+1))
    for s in plan['shots']:
        wanted.add(s['peak'])
        wanted.add(s['events'][len(s['events'])//2]['frame']+1)
    for _,seq in detail_groups(plan):
        wanted.update(n for n,_ in seq)
    return wanted


def wave_checks(shot,row,frames):
    wave = row['wave']
    samples = wave['samples']
    a,b,p = shot['drop_wave']['start'],shot['drop_frame'],shot['peak']
    wave['window_frames'] = [v['observed_frame'] for v in row['hits'][:-1]]
    wave['facade_onset'] = row['hits'][-1]['observed_frame']
    wave['ground_rises_first'] = all(samples[n]['land'] < samples[n+1]['land'] for n in range(a-1,b))
    wave['sky_rises_next'] = all(samples[n]['sky'] < samples[n+1]['sky'] for n in range(b-1,p-1))
    key = shot['finale']['start']+2
    x0,y0 = shot['finale']['points'][0]
    track = {}
    for n in range(key-3,key+4):
        im = frames[n]
        h,w = im.shape[:2]
        x,y = np.rint(transform(shot,n,w,h) @ np.array([x0*w/960,y0*h/540,1])).astype(int)
        if not 0<=x<w or not 2<=y<h-2:
            raise ValueError('The projected star is outside the frame. Check crop, drift and finale.points.')
        left,right = (x-w//4,x-w//12) if x>=w//2 else (x+w//12,x+w//4)
        track[n] = round(float(cv.cvtColor(im[y-2:y+3,left:right],cv.COLOR_BGR2GRAY).mean()),3)
    wave['star_line_luma'] = track
    wave['star_line_peak'] = max(track,key=track.get)
    wave['sequence_ok'] = (wave['wave_pass'] and wave['star_line_peak']==key
        and wave['ground_rises_first'] and wave['sky_rises_next']
        and wave['window_frames']==[e['frame'] for e in shot['events'][:-1]]
        and wave['facade_onset']==shot['events'][-1]['frame'])
    return wave['sequence_ok']


def verify_project(args,folder):
    path = args.plan.resolve()
    plan = read_plan(path)
    review = plan.setdefault('review',{})
    review.setdefault('label',plan.get('city','City'))
    video = (args.video or path.parent/plan['video']).resolve()
    source = (args.audio or path.parent/plan['audio']).resolve()
    w,h = dimensions(plan,args.width,args.height)
    src = probe(source)
    out = verify(video,source,probe(video),src,w,h,plan)
    checks,shots,frames = measure(plan,video,selection(plan))
    hits = [e for row in shots for e in row['hits']]
    low,high = review.get('check_gray',[36,41])
    gray = [s['gray_on_cut'] for s in shots]
    checks.update(gray_range=[min(gray),max(gray)],gray_pass=all(low<=y<=high for y in gray),
                  max_hit_error_ms=max((abs(e['offset_vs_flux_ms']) for e in hits if e['observed_frame'] is not None),default=None),
                  max_drop_error_ms=max((abs(v) for v in checks['drop_errors_ms'] if v is not None),default=None),
                  local_targets_exact=all(e['observed_frame']==e['render_target_frame'] for e in hits),
                  finale_10fps_frames=sequence(plan))
    checks['sequence_ok'] = wave_checks(plan['shots'][-1],shots[-1],frames)
    checks['title_present'] = checks['title_center_luma_max']>.05
    overview(plan,frames,folder)
    final_sheet(plan,frames,folder)
    details(plan,frames,folder)
    passed = all([out['stream_ok'],checks['timing_pass'],checks['gray_pass'],
                  checks['sequence_ok'],checks['title_present']])
    return {'pass':passed,'source':src,'output':out,'checks':checks,'shots':shots,'sheets':SHEETS,
            'method':{'audio':'Positive log spectral flux at 22050 Hz, 110 sample hop. Search ±52 ms for hits and the declared accent windows ±5 ms for drops.',
                      'visual':'Motion-compensated local luma + 0.70 chroma, onset at 40% of the maximum increase. The last drop uses measured sky onset.',
                      'exposure_curve':'Each row is [frame, mean luma, mean chroma]. Positive offsets mean video is late.',
                      'manual_review':'Inspect every board, all original photos and the sound before delivery.'}}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('plan',type=Path)
    ap.add_argument('--video',type=Path)
    ap.add_argument('--audio',type=Path)
    ap.add_argument('--width',type=int)
    ap.add_argument('--height',type=int)
    ap.add_argument('-o','--output-dir',type=Path,help='Defaults to the movie stem plus _qc.')
    ap.add_argument('--force',action='store_true')
    args = ap.parse_args()
    plan = json.loads(args.plan.read_text('utf-8-sig'))
    video = args.video or args.plan.parent/plan['video']
    folder = args.output_dir or video.with_name(video.stem+'_qc')
    folder.mkdir(exist_ok=True,parents=True)
    output = folder/'qc_report.json'
    protected = [args.plan,video,args.audio or args.plan.parent/plan['audio']]
    protected.extend(args.plan.parent/s['photo'] for s in plan['shots'])
    for f in [output,*[folder/name for name in SHEETS]]:
        if f.resolve() in {p.resolve() for p in protected}:
            ap.error('QC would replace a project input.')
        if f.exists() and not args.force:
            ap.error('QC results already exist. Choose another folder or pass --force.')
    try:
        report = verify_project(args,folder)
    except (ValueError,KeyError,IndexError,RuntimeError,OSError,sp.CalledProcessError,cv.error) as exc:
        report = {'pass':False,'error':str(exc)}
    output.write_text(json.dumps(report,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf8')
    print('PASS' if report['pass'] else 'FAIL', output, report.get('error',''))
    raise SystemExit(0 if report['pass'] else 1)


if __name__=='__main__':
    main()
