"""Build the Shenzhen Spring Shoot OpenHouse example as an offline HTML file."""
from pathlib import Path
import argparse
import subprocess
import sys
import tempfile

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("output", type=Path)
parser.add_argument("--openhouse", type=Path, default=Path.home() / ".claude/skills/openhouse")
parser.add_argument("--three", type=Path, required=True, help="Path to the Three.js r128 browser bundle")
parser.add_argument("--three-license", type=Path, required=True, help="Path to the corresponding MIT license")
options = parser.parse_args()
for path in (options.openhouse / "scripts/build.py", options.three, options.three_license):
    if not path.is_file():
        parser.error(f"Expected a readable file at {path}")

here = Path(__file__).resolve().parent
skill = options.openhouse.resolve()
def read(name): return (here/name).read_text(encoding='utf-8')
def change(old,new):
    global page
    assert page.count(old)==1,old[:88]
    page=page.replace(old,new)
def section(a,b,insert):
    global page
    l=page.index(a)
    r=page.index(b,l)
    page=page[:l]+insert+'\n'+page[r:]
with tempfile.TemporaryDirectory() as work:
    fig=Path(work)/'figure.html'
    fig.write_text(read('figure.html').replace('/* PLAZA */', read('plaza.js')), encoding='utf-8')
    target=Path(work)/'card.html'
    subprocess.run([sys.executable,skill/'scripts/build.py',fig,here/'card.json',target],check=True)
    page = target.read_text(encoding="utf-8")
# No requests to external CDNs, including on first open.
license_text=(skill / 'LICENSE').read_text(encoding='utf-8') + '\n' + options.three_license.read_text(encoding='utf-8')
section('<link rel="preconnect" href="https://fonts.googleapis.com">','<script>window.OPENHOUSE',
        '<script>/*\n'+license_text+'\n*/\n'+options.three.read_text(encoding='utf-8')+'\n</script>')
section('function faceCanvas(){','/* ---------- the three.js scene:',read('print.js'))
section("const bar = document.createElement('div'); bar.id = 'cardui';",'// zoom: the wheel',read('control.js'))
change('  document.head.appendChild(css); }','  document.head.appendChild(css);\n  const custom=document.createElement("style");custom.textContent=`'+read('screen.css')+'`;document.head.appendChild(custom); }')
change('TOP = .13*CW, BAND = .36*CW','TOP = .148*CW, BAND = .264*CW')
section('let AREA = Math.max(FX','const CH = TOP','const AREA = 1.052*CW;')
change('const V0 = CFG.view || [YAW, PITCH];',"const V0 = WIN.w/WIN.h < .82 ? [-21,17] : CFG.view || [YAW, PITCH];")
change('cam.updateProjectionMatrix();','cam.setViewOffset(W,Hh,0,EMBED?0:Math.min(30,Hh*.054),W,Hh); cam.updateProjectionMatrix();')
change('cardPts(1), .9)', 'cardPts(1), margin())')
change('const VIEWS = {', '''const margin=()=>EMBED?.93:Math.min(.93,Math.max(.67,1-(WIN.h<540?90:116)/WIN.h),ASP()<.73?.925:.97);
const VIEWS = {''')
change("[...figPts(top), ...cardPts(1)], .92)", "[[XC,YC,top], ...cardPts(1)], margin())")
change("const DMIN = () => CW*.9/TAN()*.5", "const DMIN = () => 94/TAN()*.5")
change('if (!EMBED && !FRAMED) addEventListener(\'wheel\', e => {', "if (!EMBED && !FRAMED) addEventListener('wheel', e => { if(BK.busy){e.preventDefault();return;}")
change('const k = 300 / (window.__VW ? __VW() : svg.getBoundingClientRect().width);','const k = 500 / Math.min(900,(window.__VW ? __VW() : svg.getBoundingClientRect().width));')
change('if (!BK.busy){ const v = BK.mode === \'live\' ? VIEWS.show() : VIEWS.print(); CAM.dist = v.dist; }','''if (!BK.busy){ const v = BK.mode === 'live' ? VIEWS.show() : VIEWS.print(); focus=0;cardUI();CAM.tgt = [...v.tgt];CAM.dist = v.dist;setCam(v.yaw,v.pitch); }''')
change('BK.t = q.has(\'t\') ? +q.get(\'t\') : live ? 0 : 1;', '''BK.t = q.has('t') ? +q.get('t') : live ? 0 : 1;
  if(q.has('t')&&!live){
    const other=VIEWS.live(),k=1-BK.t;
    v.yaw+=(other.yaw-v.yaw)*k; v.pitch+=(other.pitch-v.pitch)*k;
    v.dist*=Math.pow(other.dist/v.dist,k);
    v.tgt=v.tgt.map((val,i)=>val+(other.tgt[i]-val)*k);
  }''')
# Extra zoom detail makes a continuously changing turbulence filter too expensive on mobile.
change('function bakeNoise(svg){','function bakeNoise(svg){ if(window.OPENHOUSE)return;')
change('new THREE.AmbientLight(\'#fffaf0\', .62)',"new THREE.AmbientLight('#fffdfb', .71)")
change("new THREE.DirectionalLight('#fff4e4', .5)","new THREE.DirectionalLight('#fffcf9', .41)")
change('qc: [bb.x + bb.width/2, bb.y + bb.height/2]','qc: [Qp(XC,YC,0)[0], bb.y + bb.height/2]')
change('const R = new THREE.WebGLRenderer({ canvas: cv, antialias: true, alpha: true });', read('flat-renderer.js')+'\nconst R = makeRenderer(cv);')
change('const DMIN = () => 94/TAN()*.5','const DMIN = () => 146/TAN()*.5')
change('window.__OH = { raise, fold, flat, setArch, BK, CAM, VIEWS, GL, flyTo };','window.__OH = { raise, fold, flat, setArch, BK, CAM, VIEWS, GL, flyTo, changeLight };')
out = options.output
with out.open("x", encoding="utf-8") as target:
    target.write(page)
print(out)
