"""Extract audio transients, estimate tempo and propose a 4/4 cut grid.
All times are seconds from presentation time zero. No audio is synthesized.
"""
import argparse
import json
from pathlib import Path
import numpy as np
from scipy.signal import find_peaks,correlate
from scipy.ndimage import gaussian_filter1d,median_filter
import subprocess as sp

def pcm(path, sr=22050, seconds=None):
    """Decode the first audio stream; an empty track must not pass as music."""
    cmd = ['ffmpeg','-nostdin','-v','error','-i',str(path),'-map','0:a:0','-vn']
    if seconds is not None:
        cmd.extend(['-t', str(seconds)])
    raw = sp.check_output(cmd+['-ac','1','-ar',str(sr),'-f','f32le','pipe:1'])
    x = np.frombuffer(raw, '<f4')
    if x.size < sr // 10 or not np.all(np.isfinite(x)) or np.max(abs(x)) < .0001:
        raise ValueError('Missing, silent or undecodable audio.')
    return x


def flux(path):
    sr=22050
    x=pcm(path,sr)
    hop=110
    win=768
    z=np.lib.stride_tricks.sliding_window_view(np.pad(x,win//2),win)[::hop]
    bank=np.hanning(win).astype('f')
    last=np.zeros((1,win//2+1),'f')
    blocks=[]
    for start in range(0,len(z),4096):
        a=np.log1p(5*np.abs(np.fft.rfft(z[start:start+4096]*bank,axis=1)))
        d=np.maximum(np.diff(a,axis=0,prepend=last),0)
        last=a[-1:]
        blocks.append(d.mean(axis=1))
    f=gaussian_filter1d(np.concatenate(blocks),1.)
    t=np.arange(len(f))*hop/sr
    return t,f,len(x)/sr

def analyse(path,beats_per_bar=4,tempo_override=None):
    t,f,duration=flux(path)
    step=float(t[1])
    local=median_filter(f,41)
    env=np.maximum(f-local*.7,0)
    p=find_peaks(env, distance=round(.065/step),prominence=max(.0001,float(np.percentile(env,95))*.125))[0]
    data={'input':Path(path).name,'duration_s':round(duration,6),'resolution_ms':round(step*1000,3),
          'transients':[{'s':round(float(t[i]),5),'strength':round(float(f[i]),5)} for i in p],
          'bpm':None,'bars':[],'cut_s':[],'beat_s':[],'meter':beats_per_bar}
    if len(p)<3:return data
    a=env-env.mean()
    cor=correlate(a,a,method='fft')[len(a)-1:]
    lo,hi=round(60/190/step),min(round(60/68/step),len(a)-2)
    if hi<=lo:return data
    lag=lo+np.argmax(cor[lo:hi+1])
    y1,y2,y3=cor[lag-1:lag+2]
    lag+=float(.5*(y1-y3)/(y1-2*y2+y3+1e-12))
    tempo=60/(lag*step)
    data["raw_bpm"]=round(float(tempo),4)
    tempo=tempo_override or round(tempo)
    period=60/tempo
    bar=period*beats_per_bar
    # Circular phase of the most accented onsets. Phase ambiguity is normal for syncopation.
    phase=np.arange(0,bar,step)
    score=np.zeros_like(phase)
    for j in p:
        dx=(t[j]-phase+bar/2)%bar-bar/2
        score+=env[j]**1.5*np.exp(-.5*(dx/.030)**2)
    zero=float(phase[np.argmax(score)])
    data.update(bpm=round(float(tempo),3),first_downbeat_s=round(zero,4),
                tempo_correlation=round(float(cor[round(lag)]/max(cor[0],1e-10)),4))
    data['beat_s']=[round(float(i),4) for i in np.arange(zero%period,duration,period)]
    threshold=np.percentile(env,95)*.45
    for j in np.arange(zero,duration,bar):
        end=min(j+bar,duration)
        sel=p[(t[p]>=j-.045)&(t[p]<end-.045)&(env[p]>threshold)]
        dens=len(sel)/max(.1,end-j)
        data['cut_s'].append(round(float(j),4))
        data['bars'].append({'start_s':round(float(j),4),'end_s':round(float(end),4),
            'events_s':np.round(t[sel],4).tolist(),'hits_per_second':round(dens,3),
            'density':'dense' if dens>2.3/period else 'medium' if dens>=1.5/period else 'sparse'})
    return data


def map_classic(data):
    """Report measured transients next to the 30 fps editing grid, without fabricating matches."""
    template = Path(__file__).resolve().parents[1] / 'templates' / 'plan_template_8bar_140bpm.json'
    plan = json.loads(template.read_text('utf8'))
    markers = data['transients']
    def match(seconds, frame, radius=.052):
        nearby = [v for v in markers if abs(v['s'] - seconds) <= radius]
        hit = max(nearby, key=lambda v: v['strength'], default=None)
        return dict(target_s=seconds, frame=frame, detected_s=hit['s'] if hit else None,
                    offset_ms=round(1000*(frame/plan['fps'] - hit['s']), 2) if hit else None)
    bars = []
    for s in plan['shots']:
        a, b = s['drop_s']
        bars.append(dict(start=s['start'], end=s['end'], rhythm=s['rhythm'],
                         hits=[match(e['seconds'],e['frame']) for e in s['events']],
                         drop=match((a+b)/2,s['drop_frame'],max(.052,(b-a)/2+.005)), peak=s['peak']))
    data['classic'] = dict(fps=plan['fps'], bpm=plan['bpm'], bars=bars, endcard=plan['endcard']['start'],
                           frames=plan['frames'], hits=sum(len(b['hits']) for b in bars),
                           matches=sum(e['detected_s'] is not None for b in bars for e in b['hits']))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('audio', type=Path)
    ap.add_argument('-o','--output',type=Path,default=Path('beats.json'))
    ap.add_argument('--meter',type=int,default=4)
    ap.add_argument('--bpm',type=float,help='Override tempo if the estimator found half or double time')
    ap.add_argument('--classic',action='store_true',help='Compare with the 49-event, 140 BPM editing grid')
    ap.add_argument('--force',action='store_true')
    args = ap.parse_args()
    if not 1 <= args.meter <= 16 or (args.bpm is not None and not 30 <= args.bpm <= 300):
        ap.error('Invalid meter or tempo')
    if args.output.suffix.lower() != '.json' or args.output.resolve() == args.audio.resolve():
        ap.error('Choose a distinct .json output')
    if args.output.exists() and not args.force:
        ap.error('Output exists. Choose another path or use --force.')
    data = analyse(args.audio,args.meter,args.bpm)
    if args.classic:
        map_classic(data)
        print('Classic transient matches',data['classic']['matches'],'/',data['classic']['hits'])
    args.output.parent.mkdir(exist_ok=True, parents=True)
    args.output.write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding='utf8')
    print(args.output,'BPM',data['bpm'],'bars',len(data['bars']),'transients',len(data['transients']))
    if not data['bpm']:
        print("No reliable periodic beat. Inspect the transients before editing.")


if __name__=='__main__':
    main()
