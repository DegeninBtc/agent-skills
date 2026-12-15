let introTime=-1,introPaused=false
function openHouse(){
 if(!sheet.image||!panic.image){notify('正在载入图纸');return}
 manual=false;setStyle(false)
 seek(0);jump(0,true);if(!INTRO)return
 introTime=0;introPaused=false
 body.classList.add('opening')
 $('stopOpening').textContent='暂停'
}
function leaveOpening(skip=false){
 if(introTime<0)return
 introTime=-1;introPaused=false;body.classList.remove('opening');clearIntro()
 if(skip&&Number.isFinite(song.duration))seek(INTRO)
 uni.time.value=0;lightAt(0,0,true);poseAt(0,0)
 if(mode==='auto'&&soundChoice!==false&&song.paused)playMusic(true)
}
function toggleOpening(){
 introPaused=!introPaused
 $('stopOpening').textContent=introPaused?'继续':'暂停'
 if(introPaused)song.pause()
 else if(soundChoice!==false)playMusic(true)
}
$('stopOpening').onclick=toggleOpening
$('skip').onclick=()=>{leaveOpening(true);$('skip').blur()}
const labels=cfg.stops.map(s=>s.pin)
let room=cfg.start,elapsed=0,mode='ready',overview=false,manual=false,lightValue=0,targetLight=0,sketch=0,angle=0,elevation=1.432,zoom=1,fov=65,tipId,switchId,switched=false,soundChoice=null,started=false,insideMenu=false
function spaceTitle({x,z}){
 return cfg.rooms.find(({rect:[a,b,c,d]})=>x>=a&&x<=c&&z>=b&&z<=d)?.name||stations[room][0]
}
const keys=new Set(),body=document.body, song=$('song'),isTouch=matchMedia('(pointer: coarse)').matches
const hasAudio=!!song.getAttribute('src')
if(!hasAudio){$('music').hidden=true;song.removeAttribute('src');soundChoice=false}
function seek(t){if(hasAudio)song.currentTime=song.duration>0?t%song.duration:t}
song.volume=.46;song.preload='auto'
const playIcon='<svg viewBox="0 0 24 24"><path d="M6 3l15 9-15 9z"/></svg>',pauseIcon='<svg viewBox="0 0 24 24"><path d="M5 3h4v18H5zm10 0h4v18h-4z"/></svg>'
const playLabel=(s,play=false)=>$('play').innerHTML=(play?pauseIcon:playIcon)+s
let pinNodes=[],bars=[]
stations.forEach(([name],i)=>{
 let btn=document.createElement('button');btn.innerHTML='<span>'+String(i+1).padStart(2,'0')+'</span>';btn.appendChild(document.createTextNode(name));btn.onclick=()=>jump(i);$('pins').appendChild(btn);pinNodes.push(btn);
 let b=document.createElement('button');b.setAttribute('aria-label',name);b.innerHTML='<i></i>';b.onclick=()=>jump(i);$('track').appendChild(b);bars.push(b)
})
function notify(s){clearTimeout(tipId);$('tip').textContent=s;$('tip').style.opacity=1;tipId=setTimeout(()=>$('tip').style.opacity=0,1750)}
function restore(){
 clearTimeout(switchId);$('curtain').style.opacity=0;switched=false
}
function menus(which=''){
 for(let [id,key] of [['guide','help'],['styleMenu','skyBtn']]){$(id).hidden=which!==id;$(key).classList.toggle('active',which===id)}
}
function describe(){
 body.classList.toggle('auto',mode==='auto')
 let playing=mode==='auto',first=mode==='ready',free=mode==='free';
 $('name').textContent=overview?'全屋俯瞰':stations[room][0]
 $('kicker').textContent=first?cfg.subtitle+'  ·  三维漫游':free?'自由漫步':String(room+1).padStart(2,'0')+'  /  '+N
 $('desc').textContent=overview?'点房间进入，拖动画面旋转户型。':first?(isTouch?'拖动环顾四周，左侧摇杆行走。':'拖动环顾四周，按 WASD 或方向键行走。'):free?'打开「户型」可跳到其他房间。':stations[room][1]
 if(overview)playLabel('返回室内')
 else if(playing)playLabel('暂停导览',true)
 else if(first)playLabel('开始漫游')
 else if(mode==='done')playLabel('再走一遍')
 else if(mode==='free'||mode==='visit')playLabel('从这里导览')
 else playLabel('继续漫游')
}
function barsUpdate(){
 for(let i=0;i<N;i++)bars[i].style.setProperty('--pct',mode==='ready'?'0%':(i<room?100:i>room?0:Math.max(7,100*elapsed/SECONDS))+'%')
}
function size(){
 let w=innerWidth,h=innerHeight
 renderer.setPixelRatio(Math.min(devicePixelRatio,1.7,Math.sqrt(2500000/(w*h))))
 renderer.setSize(w,h,false);camera.aspect=w/h
 camera.fov=fov+Math.max(0,(1.23-camera.aspect)*23);camera.updateProjectionMatrix()
 if(overview)placePlan()
}
function placePlan(){
 const orbitR=diag+900;ortho.far=orbitR*2
 const w=innerWidth,h=innerHeight
 const span=(Math.abs(Math.cos(angle))*W+Math.abs(Math.sin(angle))*D+88)
 const length=((Math.abs(Math.cos(angle))*D+Math.abs(Math.sin(angle))*W+60)*Math.sin(elevation)+H*Math.cos(elevation))
 const pad=h<500?64:w<680?230:167
 const scale=Math.min((w-34)/span,Math.max(h*.58,h-pad)/length)*zoom
 let dx=w/scale/2,dy=h/scale/2
 ortho.left=-dx;ortho.right=dx;ortho.top=dy;ortho.bottom=-dy
 ortho.position.set(W/2+orbitR*Math.sin(angle)*Math.cos(elevation),H*.34+orbitR*Math.sin(elevation),D/2+orbitR*Math.cos(angle)*Math.cos(elevation))
 ortho.lookAt(W/2,H*.34,D/2);ortho.updateProjectionMatrix();ortho.updateMatrixWorld(true)
 labels.forEach(([x,z],i)=>{
  let q=V(x,60,z).project(ortho)
  pinNodes[i].style.left=(q.x*.5+.5)*w+'px';pinNodes[i].style.top=(.5-.5*q.y)*h+'px'
 })
}
function plan(flag){
 if(flag&&mode==='auto'){mode='pause';restore()}
 overview=flag;menus();$('pins').hidden=!flag;body.classList.toggle('over',flag);$('planBtn').classList.toggle('active',flag)
 sky.visible=ceiling.visible=deco.visible=!flag;
 uni.uPlan.value=flag?1:0;shell.children[0].material.uniforms.cut.value=flag?1:0
 renderer.setClearColor(0xfbf6eb,1)
 if(flag){angle=0;elevation=1.432;zoom=1;placePlan()}
 describe()
}
function lightAt(i,t,immediate=false){
 if(manual)return
 targetLight=guideLight(i,t);$('hours').value=Math.round(100*targetLight)
 if(immediate)lightValue=targetLight
}
function poseAt(i,dt){setPose(tourPose(i,dt/SECONDS));lightAt(i,dt/SECONDS)}
function jump(i,run=false){
 restore();menus()
 if(overview)plan(false)
 room=(i+N)%N;elapsed=0;mode=run?'auto':'visit';fov=65;size()
 lightAt(room,0,true);poseAt(room,0);describe();barsUpdate()
 if(run&&soundChoice!==false)playMusic(true)
}
function playMusic(on){
 if(!hasAudio)return
 if(on){song.play().then(()=>$('music').classList.add('active')).catch(()=>notify('请点音符开启配乐'))}
 else{song.pause();$('music').classList.remove('active')}
}
function start(){
 if(overview){plan(false);return}
 menus()
 if(mode==='auto'){mode='pause';restore();describe();song.pause();return}
 if(mode==='ready'||mode==='done'){openHouse();return}
 if(mode==='free'||mode==='visit'){seek(INTRO+room*SECONDS);jump(room,true);return}
 mode='auto';if(soundChoice!==false)playMusic(true);describe()
}
function home(){
 manual=false;sketch=0;setStyle(false);jump(cfg.start);mode='ready';describe();barsUpdate()
}
function setStyle(pen){
 sketch=pen?1:0;$('pen').classList.toggle('active',pen);$('water').classList.toggle('active',!pen)
}
$('brand').onclick=home;$('prev').onclick=()=>jump(room-1,mode==='auto');$('next').onclick=()=>jump(room+1,mode==='auto');$('play').onclick=start
$('planBtn').onclick=()=>plan(!overview)
$('skyBtn').onclick=()=>menus($('styleMenu').hidden?'styleMenu':'')
$('help').onclick=()=>menus($('guide').hidden?'guide':'')
$('music').onclick=()=>{soundChoice=song.paused;playMusic(soundChoice)}
$('full').onclick=()=>{if(document.fullscreenElement)document.exitFullscreen();else document.documentElement.requestFullscreen().catch(()=>notify('浏览器未开启全屏权限'))}
if(!document.fullscreenEnabled)$('full').hidden=true
$('hours').oninput=()=>{manual=true;targetLight=+$('hours').value/100}
for(let btn of document.querySelectorAll('[data-hour]'))btn.onclick=()=>{$('hours').value=btn.dataset.hour;$('hours').oninput()}
$('water').onclick=()=>setStyle(false);$('pen').onclick=()=>setStyle(true)
function identify({x,z}){
 let best=Infinity,k=0
 labels.forEach(([u,v],i)=>{const d=Math.hypot(x-u,z-v);if(d<best){best=d;k=i}})
 return k
}
function freeLook(moving=false){
 if(overview)return
 if(mode!=='free'){restore();mode='free';elapsed=0;describe();barsUpdate()}
 if(moving){let i=identify(camera.position);if(room!==i){room=i;describe();barsUpdate()}
 const local=spaceTitle(camera.position);if($('name').textContent!==local)$('name').textContent=local}
}
let drag=null,jx=0,jy=0
canvas.onpointerdown=e=>{
 if(e.button!==0||drag)return
 menus();canvas.setPointerCapture(e.pointerId);drag={id:e.pointerId,x:e.clientX,y:e.clientY}
}
canvas.onpointermove=e=>{
 if(!drag||drag.id!==e.pointerId)return
 let x=e.clientX-drag.x,y=e.clientY-drag.y;drag.x=e.clientX;drag.y=e.clientY
 if(overview){
  angle-=x*.005;elevation=T.MathUtils.clamp(elevation+y*.004,.49,1.563);placePlan()
 }else if(x||y){
  freeLook();let speed=2.8/Math.max(540,innerHeight)
  camera.rotation.y+=x*speed;camera.rotation.x=T.MathUtils.clamp(camera.rotation.x+y*speed,-1.36,1.36)
 }
}
canvas.onlostpointercapture=()=>drag=null
canvas.onwheel=e=>{
 e.preventDefault()
 if(overview){zoom=T.MathUtils.clamp(zoom*Math.exp(-e.deltaY*.001),.67,2.1);placePlan()}
 else{freeLook();fov=T.MathUtils.clamp(fov+e.deltaY*.034,38,80);size()}
}
function stick(e){
 let s=$('walk').getBoundingClientRect(),x=e.clientX-s.left-s.width/2,y=e.clientY-s.top-s.height/2,a=Math.max(27,Math.hypot(x,y))
 jx=x/a;jy=y/a;$('walk').firstChild.style.transform='translate('+jx*25+'px,'+jy*25+'px)'
}
$('walk').onpointerdown=e=>{$('walk').setPointerCapture(e.pointerId);stick(e)}
$('walk').onpointermove=e=>{if($('walk').hasPointerCapture(e.pointerId))stick(e)}
$('walk').onlostpointercapture=()=>{jx=jy=0;$('walk').firstChild.style.transform='none'}
window.addEventListener('keydown',e=>{
 let k=e.key.toLowerCase()
 if(introTime>=0){
  if(k==='escape'||k==='enter'){e.preventDefault();leaveOpening(true)}
  else if(k===' '){e.preventDefault();if(!e.repeat)toggleOpening()}
  return
 }
 if(k==='escape'){menus();body.classList.remove('clean');if(overview)plan(false);return}
 if(e.ctrlKey||e.metaKey||e.altKey)return
 if(e.target.tagName==='INPUT'&&k.startsWith('arrow'))return
 if(k===' '&&e.target.tagName==='BUTTON'&&e.target.matches(':focus-visible')&&!['play','prev','next'].includes(e.target.id))return
 if([' ','m','h','r'].includes(k)){
  e.preventDefault();if(e.repeat)return
  if(k===' ')start()
  if(k==='m')plan(!overview)
  if(k==='r')home()
  if(k==='h'){menus();body.classList.toggle('clean')}
 }
 if(['w','a','s','d','arrowup','arrowdown','arrowleft','arrowright','shift'].includes(k)){keys.add(k);e.preventDefault()}
})
window.addEventListener('keyup',e=>keys.delete(e.key.toLowerCase()))
window.addEventListener('blur',()=>{keys.clear();jx=jy=0;drag=null})
function allowed(x,z){
 for(let [x1,z1,x2,z2] of collisions)if(x>x1-6.6&&x<x2+6.6&&z>z1-6.6&&z<z2+6.6)return false
 return cfg.rooms.some(({rect:[a,b,c,d]})=>x>=a&&x<=c&&z>=b&&z<=d)
}
function walk(dt){
 if(overview)return
 let x=(keys.has('d')||keys.has('arrowright')?1:0)-(keys.has('a')||keys.has('arrowleft')?1:0)+jx
 let z=(keys.has('s')||keys.has('arrowdown')?1:0)-(keys.has('w')||keys.has('arrowup')?1:0)+jy
 if(!x&&!z)return
 freeLook(true)
 let step=(keys.has('shift')?161:85)*dt/Math.max(1,Math.hypot(x,z))
 let p=camera.position,a=camera.rotation.y,dx=(x*Math.cos(a)+z*Math.sin(a))*step,dz=(z*Math.cos(a)-x*Math.sin(a))*step
 if(allowed(p.x+dx,p.z))p.x+=dx
 if(allowed(p.x,p.z+dz))p.z+=dz
 p.y+=(92-p.y)*(1-Math.exp(-3.7*dt))
}
let last=performance.now()
function loop(now){
 if(exportMode){requestAnimationFrame(loop);return}
 let dt=Math.min(.07,Math.max(0,(now-last)/1000));last=now
 if(!document.hidden){
  if(introTime>=0){
   if(!introPaused)introTime+=dt
   if(introTime<INTRO){
    opening(introTime*6/INTRO)
    requestAnimationFrame(loop);return
   }
   leaveOpening()
  }
  walk(dt)
  if(mode==='auto'){
   elapsed=Math.min(elapsed+dt,SECONDS)
   if(elapsed>=SECONDS&&room===N-1){mode='done';describe();if(!song.paused)playMusic(false)}
   else if(elapsed>=SECONDS){room++;elapsed=0;lightAt(room,0,true);describe()}
   poseAt(room,elapsed)
   $('curtain').style.opacity=.88*(room===N-1?0:saturate((elapsed-SECONDS+.26)/.26))+.88*(room===0?0:saturate(1-elapsed/.3))
   barsUpdate()
  }
  uni.time.value+=dt
  lightValue+=(targetLight-lightValue)*(1-Math.exp(-4.8*dt));setTime(lightValue)
  uni.pencil.value+=(sketch-uni.pencil.value)*(1-Math.exp(-8*dt))
  draw(overview?ortho:camera)
 }
 requestAnimationFrame(loop)
}
let exportMode=false
window.Tour={
 title:cfg.title,subtitle:cfg.subtitle,count:N,seconds:SECONDS,intro:INTRO,
 duration:INTRO+N*SECONDS,stops:cfg.stops,
 overview(){exportMode=true;clearIntro();uni.time.value=0;uni.pencil.value=0;setTime(0)
  plan(true);draw(ortho)},
 render(t){exportMode=true
  if(t<INTRO){opening(t*6/INTRO);return}
  clearIntro();uni.pencil.value=0
  const u=Math.max(0,Math.min(N-.000001,(t-INTRO)/SECONDS)),i=Math.floor(u)
  setPose(tourPose(i,u-i));setTime(guideLight(i,u-i));uni.time.value=t-INTRO;draw(camera)},
 resume(){clearIntro();exportMode=false;home()}
}
assemble();home();window.addEventListener('resize',size)
function begin(){if(started)return;started=true;last=performance.now();loop(last);window.ready=true;$('mask').style.opacity=0}
const textureReady=()=>{if(panic.image?.complete&&(!CAD||sheet.image?.complete))begin();else requestAnimationFrame(textureReady)}
textureReady()
