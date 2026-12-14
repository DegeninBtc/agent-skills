// Viewer closure. All strings supplied by the model are plain text.
for (const id of ['title', 'location', 'subtitle']) $(id).textContent = settings[id] || '';
document.title = settings.title || '建筑绘本';
canvas.setAttribute('aria-label', document.title + '三维绘本，可拖动旋转');
const paintSky = createSky(stage);
const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
const mark = (id, active) => $(id).setAttribute('aria-pressed', String(active));
const home = {yaw:.446, pitch:.378, zoom:1, dx:0, dy:0, explode:0, cut:0, hour:14, pen:0, focus:0};
const state = {...home}, target = {...home};
const tours = [[7.5,.265,.226,1.5,-1.72], [12,-.41,.19,1.73,5.79],
               [16.5,.085,.133,1.2,-.139], [20.5,-.53,.318,1,0]];
let W = innerWidth, H = innerHeight, spin = false, exploded = false, story = -1;
let lastShadow = '', raf = 0, dirty = true;
function wake() {
  dirty = true;
  if (!raf) raf = requestAnimationFrame(frame);
}
function menu(open) {
  $('list').hidden = !open;
  $('pickBtn').setAttribute('aria-expanded', String(open));
}
function selectStory(i) {
  story = i;
  document.querySelectorAll('[data-story]').forEach(b => {
    b.setAttribute('aria-pressed', String(+b.dataset.story === i));
  });
}
function setHour(hour) {
  target.hour = hour;
  $('sun').value = hour;
  const m = Math.round(hour*60)%1440;
  $('clock').textContent = [Math.floor(m/60),m%60].map(n => String(n).padStart(2,'0')).join(':');
  const night = hour < 6 || hour >= 18.75;
  $('nightBtn').textContent = night ? '白天' : '夜晚';
  mark('nightBtn', night);
  wake();
}
function setSpin(on) {
  spin = on;
  mark('spin',on);
  wake();
}
function chooseView(cut, separate, i = -1) {
  menu(false);
  selectStory(i);
  setSpin(false);
  exploded = separate;
  mark('cut',cut);
  mark('explode',separate);
  $('slider').hidden = !separate;
  $('hint').hidden = separate || cut || i >= 0;
  $('parts').value = separate ? 100 : 0;
  $('partsV').textContent = $('parts').value + '%';
  let shot = [target.hour, home.yaw, home.pitch, 1, 0];
  if (cut) shot = [target.hour,.123,.173,1,0];
  if (separate) shot = [target.hour,.362,.318,1,0];
  const [hour,yaw,pitch,zoom,focus] = tours[i] || shot;
  setHour(hour);
  Object.assign(target,{pitch,zoom,focus,dx:0,dy:0,cut:+cut,explode:+separate});
  target.yaw = state.yaw + Math.atan2(sin(yaw-state.yaw),cos(yaw-state.yaw));
}
function pencil(on) {
  target.pen = +on;
  mark('stylePencil',on);
  mark('styleWatercolor',!on);
  wake();
}
$('reset').onclick = () => {
  pencil(false);
  setHour(home.hour);
  chooseView(false,false);
};
$('spin').onclick = () => setSpin(!spin);
$('cut').onclick = () => chooseView(!target.cut,false);
$('explode').onclick = () => chooseView(false,!exploded);
$('parts').oninput = e => {
  target.explode = Number(e.target.value)*.01;
  $('partsV').textContent = e.target.value + '%';
  wake();
};
$('nightBtn').onclick = () => {
  selectStory(-1);
  setHour(target.hour<6 || target.hour>=18.75 ? 14 : 20.5);
};
$('sun').oninput = e => { selectStory(-1); setHour(Number(e.target.value)); };
$('stylePencil').onclick = () => pencil(true);
$('styleWatercolor').onclick = () => pencil(false);
$('pickBtn').onclick = () => menu($('list').hidden);
document.querySelectorAll('[data-story]').forEach(b => {
  const i = Number(b.dataset.story);
  b.onclick = () => chooseView(i===2,false,i);
});
document.addEventListener('pointerdown', e => {
  if (!$('pick').contains(e.target)) menu(false);
});
$('full').hidden = !document.fullscreenEnabled;
$('full').onclick = async () => {
  menu(false);
  try {
    if (document.fullscreenElement) await document.exitFullscreen();
    else await document.documentElement.requestFullscreen();
  } catch { $('full').hidden = true; }
};
document.addEventListener('fullscreenchange', () => {
  $('full').textContent = document.fullscreenElement ? '退出全屏' : '全屏';
});
document.addEventListener('keydown', e => {
  if (e.key==='Escape') menu(false);
  if (e.target.tagName==='INPUT' || e.metaKey || e.ctrlKey || e.altKey) return;
  if (e.key==='ArrowLeft' || e.key==='ArrowRight') {
    const d = e.key==='ArrowLeft' ? -1 : 1;
    const i = story<0 ? (d===1 ? 0 : 3) : (story+d+4)%4;
    chooseView(i===2,false,i);
  }
  if (e.key==='0') $('reset').click();
});
const pointers = new Map();
function pinch() {
  const [a,b] = pointers.values();
  return {x:(a.x+b.x)/2, y:(a.y+b.y)/2, d:Math.hypot(a.x-b.x,a.y-b.y)};
}
function pan(dx,dy) {
  target.dx = clamp(target.dx+dx,-W*.85,W*.85);
  target.dy = clamp(target.dy+dy,-H*.85,H*.85);
}
function zoomAround(factor,x,y) {
  const value = clamp(target.zoom*factor,.5,4.8), scale = 1-value/target.zoom;
  pan((x-centerX)*scale,(y-centerY)*scale);
  target.zoom = value;
}
canvas.oncontextmenu = e => e.preventDefault();
canvas.onpointerdown = e => {
  canvas.setPointerCapture(e.pointerId);
  pointers.set(e.pointerId,{x:e.clientX,y:e.clientY});
  setSpin(false);
  target.yaw = state.yaw;
  target.pitch = state.pitch;
};
canvas.onpointermove = e => {
  const p = pointers.get(e.pointerId);
  if (!p) return;
  const before = pointers.size===2 ? pinch() : null;
  const x = e.clientX-p.x, y = e.clientY-p.y;
  p.x = e.clientX; p.y = e.clientY;
  if (before) {
    const after = pinch();
    zoomAround(after.d/max(1,before.d),before.x,before.y);
    pan(after.x-before.x,after.y-before.y);
  } else if (e.buttons===2 || e.shiftKey || e.buttons===4) pan(x,y);
  else {
    target.yaw -= x*.008;
    target.pitch = clamp(target.pitch+y*.006,.025,1.46);
  }
  wake();
};
canvas.onpointercancel = canvas.onlostpointercapture = canvas.onpointerup = e => {
  pointers.delete(e.pointerId);
  wake();
};
canvas.addEventListener('wheel',e => {
  e.preventDefault();
  zoomAround(Math.exp(-e.deltaY*(e.ctrlKey ? .008 : .00145)),e.clientX,e.clientY);
  wake();
},{passive:false});
let centerX = W/2, centerY = H/2, pix = 1;
function resize() {
  W = innerWidth; H = innerHeight;
  const dpr = clamp(min(max(devicePixelRatio,1.75),sqrt(4650000/(W*H))),1,2.25);
  u.dpi.value = dpr;
  renderer.setPixelRatio(dpr);
  renderer.setSize(W,H,false);
  $('hud').setAttribute('viewBox','0 0 '+W+' '+H);
  wake();
}
window.addEventListener('resize',resize);
function framing(t) {
  const e = t.explode, c = t.cut;
  const top = W<740 ? 82 : H<520 ? 25 : 53;
  const bottom = H<540 ? 70 : 90;
  const usable = max(70,H-top-bottom-(exploded ? 43 : 0));
  const units = lerp(lerp(19.16,11.12,c),27.97,e);
  const scope = lerp(lerp(22.22,11.12,c),W<670 ? 31.35 : 27.7,e);
  pix = min(usable/units,W/(scope+1.12))*t.zoom;
  centerX = W*.5 + (W>820 ? min(55,W*.04)*(1-e) : 0) + t.dx;
  centerY = top + usable*.5 + t.dy;
  const h = lerp(lerp(4.01,4.81,c),9.14,e);
  const aim = vec(0,(h+t.focus)/cos(t.pitch*.72),0);
  camera.left = -centerX/pix;
  camera.right = (W-centerX)/pix;
  camera.top = centerY/pix;
  camera.bottom = -(H-centerY)/pix;
  camera.position.set(52*sin(t.yaw)*cos(t.pitch),52*sin(t.pitch),52*cos(t.yaw)*cos(t.pitch)).add(aim);
  camera.lookAt(aim);
  camera.updateProjectionMatrix();
  camera.updateMatrixWorld();
}
// Use film anchor coordinates, scaled to the available space above the controls.
function makeLabels(items) {
  function add(tag,parent) {
    const el = document.createElementNS('http://www.w3.org/2000/svg',tag);
    parent.appendChild(el);
    return el;
  }
  const container = add('g',$('hud'));
  const rows = items.map(([node,pos,s,y,str]) => {
    const path = add('path',container), dot = add('circle',container), text = add('text',container);
    dot.setAttribute('r','2.6');
    text.setAttribute('text-anchor',s>0 ? 'end' : 'start');
    text.textContent = str;
    return {node,pos:vec(...pos),s,f:clamp(y/1080),path,dot,text};
  });
  return function draw(amount) {
    container.style.display = amount<.32 ? 'none' : '';
    if (amount<.32) return;
    container.style.opacity = clamp((amount-.32)*2.65);
    const high = W<820 ? 86 : min(145,H*.22);
    const low = H - (exploded ? 132 : 90);
    const margin = max(12,W*.5-pix*18);
    for (const {node,pos,s,f,path,dot,text} of rows) {
      const a = pos.clone().applyMatrix4(node.matrixWorld).project(camera);
      const x = (a.x+1)*.5*W, y = (1-a.y)*.5*H;
      const yy = lerp(high,low,f), xx = s>0 ? W-margin : margin;
      const start = xx-s*(text.getComputedTextLength()+5);
      path.setAttribute('d','M'+x+' '+y+' L'+lerp(start,x,.32)+' '+yy+' H'+start);
      dot.setAttribute('cx',x); dot.setAttribute('cy',y);
      text.setAttribute('x',xx); text.setAttribute('y',yy+4);
    }
  };
}
const showLabels = makeLabels(guide.parts);
function smooth(a,b,x) {
  const t = clamp((x-a)/(b-a));
  return t*t*(3-2*t);
}
let prev = 0, lastDraw = -100, time = 0;
function frame(now) {
  raf = 0;
  const dt = prev ? clamp((now-prev)/1000,0,.18) : .032;
  prev = now;
  time += dt;
  let moving = false;
  if (spin) { target.yaw += dt*.263; state.yaw += dt*.263; }
  for (const k of Object.keys(target)) {
    const delta = target[k]-state[k];
    if (abs(delta)>.00045 && !reduced) {
      state[k] += delta*(1-Math.exp(-dt*(pointers.size ? 29 : k==='yaw' ? 6.4 : 8.15)));
      moving = true;
    } else state[k] = target[k];
  }
  const t = state, e = t.explode, c = t.cut, hr = t.hour;
  const night = 1-smooth(4.72,7.03,hr)+smooth(17.99,19.71,hr);
  const evening = max(0,1-abs(hr-17.947)/1.74,1-abs(hr-6.3)/1.465);
  if (!moving && !dirty && !spin && !reduced && now-lastDraw<(night>.1 ? 41 : 125)) {
    raf = requestAnimationFrame(frame);
    return;
  }
  lastDraw = now;
  dirty = false;
  u.solar.value = clamp((hr-12)/5.8,-1,1);
  u.dark.value = night;
  u.dusk.value = evening;
  u.pencil.value = t.pen;
  u.clock.value = time;
  u.lamp.value = reduced ? 1 : 1+.024*sin(time*3)+.016*cos(time*8.7);
  document.body.classList.toggle('night',night>.5);
  stage.style.backgroundColor = 'rgba(245,163,108,'+(evening*.196)+')';
  u.strength.value = (1-smooth(0,.28,e))*(1-sin(c*PI)**2);
  for (const {node,offset,cut} of parts) {
    node.visible = cut==='both' || (cut==='in' ? c>=.45 : c<.45);
    node.position.copy(offset).multiplyScalar(e);
    if (node===foot) {
      node.visible = c>.001;
      node.scale.y = max(.001,c);
    } else if (node!==garden) node.position.y += (settings.lift ?? 1.866)*c;
  }
  const stamp = c===0 ? 'day' : c===1 ? 'cut' : '';
  if (stamp && stamp!==lastShadow && e===0) {
    bakeShadow();
    lastShadow = stamp;
  }
  framing(t);
  renderer.render(scene,camera);
  showLabels(e);
  paintSky(W,H,centerX,night,time,reduced);
  Object.assign(canvas.dataset,{cut:c.toFixed(3),exploded:e.toFixed(3),dark:night.toFixed(3),pen:t.pen.toFixed(3)});
  if (!reduced || moving || spin) raf = requestAnimationFrame(frame);
}
resize();
$('reset').click();
