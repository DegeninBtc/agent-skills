// Fixed-time photography of the original scene, 30p. All distances in model units.
const W=1920,H=1080,S=settings.supersample,film=$('film'),ctx=film.getContext('2d',{alpha:false});
const paintSky=createSky(stage),skyLayer=document.querySelector('.sky');
u.dpi.value=S;renderer.setPixelRatio(S);renderer.setSize(W,H,false);
const layer=()=>{const m=document.createElement('canvas');m.width=W;m.height=H;return m};
const paper=layer();
const ease=t=>clamp(t)**2*(3-2*clamp(t)),ramp=(a,b,t)=>ease((t-a)/(b-a)),smoother=(a,b,t)=>{let x=clamp((t-a)/(b-a));return x*x*x*(x*(x*6-15)+10)};
const mixColor=(a,b,v)=>'rgb('+a.map((k,i)=>Math.round(lerp(k,b[i],v))).join()+')';
let seed=852;
const rand=()=>((seed=(Math.imul(1664525,seed)+1013904223)>>>0)/4294967296);
const dust=Array.from({length:85},()=>[rand()*W,rand()*H,rand(),rand()*TAU]);
{
 const p=paper.getContext('2d'),d=p.createImageData(W,H),colors=d.data;
 for(let j=0;j<colors.length;j+=4){
  let v=rand()+rand()-1;
  colors[j]=colors[j+1]=colors[j+2]=v>0?255:35;colors[j+3]=Math.round(abs(v)*8);
 }p.putImageData(d,0,0);
 for(let i=0;i<7500;i++){
   const x=rand()*W,y=rand()*H; p.lineWidth=.54+rand();
   p.strokeStyle='rgba(124,92,45,'+(.035*rand())+')';p.beginPath();p.moveTo(x,y);p.lineTo(x+rand()*8-4,y+rand()*3-1.5);p.stroke();
 }
}
function brush(x,y,r,rY,color,falloff=1){
 ctx.save();ctx.translate(x,y);ctx.scale(r,rY);
 const g=ctx.createRadialGradient(0,0,0,0,0,1);
 g.addColorStop(0,color);g.addColorStop(1,'rgba(255,235,195,0)');
 ctx.fillStyle=g;ctx.globalAlpha*=falloff;ctx.fillRect(-1,-1,2,2);ctx.restore()
}
function spark(x,y,r,c,sw=.65){
 ctx.save();ctx.translate(x,y);ctx.scale(sw,1);ctx.fillStyle=c;ctx.beginPath();
 ctx.moveTo(0,-r);for(let i=0;i<4;i++){ctx.bezierCurveTo(.095*r,-.163*r,.163*r,-.095*r,r,0);ctx.rotate(PI/2)}
 ctx.closePath();ctx.fill();ctx.restore()
}
function backdrop(t,dayEnd,night,center){
 const light=[255,249,231],ink=[15,25,55],peach=[252,196,161];
 const top=night>0?mixColor(peach,ink,night):mixColor([246,235,207],peach,dayEnd);
 const mid=night>0?mixColor([255,222,181],[31,44,83],night):mixColor(light,[255,222,181],dayEnd);
 const end=night>0?mixColor([249,193,158],[25,31,63],night):mixColor([251,242,218],[249,193,158],dayEnd);
 const BG=ctx.createLinearGradient(0,0,0,H);BG.addColorStop(0,top);BG.addColorStop(.61,mid);BG.addColorStop(1,end);
 ctx.fillStyle=BG;ctx.fillRect(0,0,W,H);
 brush(710,423,1140,870,'rgba(255,255,255,.37)',1-night);
 brush(1180,665,955,635,'rgba(255,245,160,.85)',dayEnd*(1-night));
 if(night>.01){
   brush(center,685,991,701,'rgba(90,107,200,.25)',night);
   brush(330,325,406,470,'rgba(151,102,176,.135)',night);
   paintSky(W,H,center,night,t-23.382,false);ctx.globalAlpha=ramp(.12,.84,night);ctx.drawImage(skyLayer,0,0,W,H);ctx.globalAlpha=1;
 }
 ctx.globalAlpha=.88-.36*night;ctx.drawImage(paper,0,0);ctx.globalAlpha=1;
 for(const [x,y,v,a] of dust){
   const k=x+sin(a+t*.45)*9,l=(y+H-t*(2+v*1.5))%H;
   const m=(1+sin(a+t*1.56))*.5;
   ctx.globalAlpha=(.038+.22*m)*v*(1+night*.68);
   if(v>.92)spark(k,l,4+3*m,night>.44?'#fff0bb':'#bf8a35');
   else{ctx.fillStyle=night>.44?'#f9e6a2':'#bc913c';ctx.beginPath();ctx.arc(k,l,.68+v,0,TAU);ctx.fill()}
 }
 ctx.globalAlpha=1;
}
function title(t){
 const alpha=(1-ramp(2.82,4.20,t));
 if(alpha<=0)return;
 const x=374-68*ramp(2.1,4.35,t),y=475-11*ramp(0,3.24,t);
 ctx.save();ctx.translate(x,y);ctx.globalAlpha=alpha;ctx.textAlign='center';ctx.textBaseline='alphabetic';
 const auburn='#97602d',dark='#503931',accent='#b88838';
 function lettering(chars,base,gap,style,color){
  ctx.fillStyle=color;ctx.font=style;
  ctx.save();
  const words=Array.from(chars),w=words.map(a=>ctx.measureText(a).width);
  let pos=-(w.reduce((s,v)=>s+v,0)+gap*(w.length-1))/2;
  ctx.scale(Math.min(1,(base<0?207:570)/Math.max(1,-2*pos)),1);
  for(let i=0;i<words.length;i++){ctx.fillText(words[i],pos+w[i]/2,base);pos+=w[i]+gap}
  ctx.restore();
 }
 lettering(settings.location,-74,10,'500 27px "PingFang SC",sans-serif',auburn);
 const z=.66+.34*smoother(0,1.4,t);
 ctx.strokeStyle=accent;ctx.lineWidth=1.35;
 for(const side of pair){
  ctx.beginPath();ctx.moveTo(side*121,-85);ctx.lineTo(side*(119+84*z),-85);ctx.stroke();
  spark(side*(127+84*z),-85,7.7,accent,.83);
 }
 lettering(settings.title,34,4.5,'bold 77px "Songti SC", "STSong",serif',dark);
 ctx.fillStyle='#775643';ctx.font='italic 36px Baskerville, Georgia, serif';ctx.fillText(settings.subtitle,0,101,570);
 const tip=161;
 ctx.strokeStyle='#bb8c40';ctx.lineWidth=1.32;
 for(let j=0;j<2;j++){
  let s=j?1:-1;
  ctx.beginPath();ctx.moveTo(12*s,tip);ctx.bezierCurveTo(28*s,tip-15,48*s,tip+7,84*s,tip);ctx.bezierCurveTo(52*s,tip+2,29*s,tip-6,23*s,tip+3);ctx.stroke();
  ctx.beginPath();ctx.arc(94*s,tip,1.93,0,TAU);ctx.fillStyle=accent;ctx.fill();
 }
 spark(0,tip,14+1.8*cos(3*t),accent,.71);
 ctx.restore();
}
function roll(t){
 // Integral of a smoothly accelerated then decelerated turntable.
 const T=8.20,a=1.87,b=1.3,m=T-.5*(a+b),w=clamp(t,0,T);
 const inside=(x)=>x*x*x-.5*x*x*x*x;
 if(w<a)return a*inside(w/a)/m;
 if(w>T-b)return 1-b*inside((T-w)/b)/m;
 return (w-a*.5)/m;
}
const project=(node,xyz)=>{
 const v=vec(...xyz).applyMatrix4(node.matrixWorld).project(camera);return [(1+v.x)*W*.5,(1-v.y)*H*.5]
};
const details=guide.rooms, assemblies=guide.parts;
function callouts(t,items,a,b) {
 if(t<a||t>b)return;
 ctx.save();ctx.lineJoin='round';ctx.lineCap='round';
 for(let j=0;j<items.length;j++){
  const [node,pos,s,y,caption]=items[j];
  const [x0,y0]=project(node,pos),r=ramp(a+j*.097,a+.52+j*.097,t)*(1-ramp(b-.51,b,t));
  if(!r)continue;
  const x1=s<0?365:W-365,x2=x1+s*69;
  ctx.textAlign=s>0?'left':'right';ctx.textBaseline='middle';ctx.font='600 32px "Songti SC",serif';
  ctx.globalAlpha=r;
  const outline=()=>{ctx.beginPath();ctx.moveTo(x0,y0);ctx.lineTo(x1,y);ctx.lineTo(x2,y)};
  ctx.strokeStyle='rgba(255,247,222,.95)';ctx.lineWidth=3.3;outline();ctx.stroke();
  ctx.strokeStyle='#9a6d3e';ctx.lineWidth=1.63;
  ctx.setLineDash([6,6]);ctx.beginPath();ctx.moveTo(x0,y0);ctx.lineTo(x1,y);ctx.stroke();ctx.setLineDash([]);
  ctx.beginPath();ctx.moveTo(x1,y);ctx.lineTo(x2,y);ctx.stroke();
  ctx.beginPath();ctx.arc(x0,y0,6.65*r,0,TAU);ctx.fillStyle='#fffbeb';ctx.fill();ctx.stroke();
  ctx.beginPath();ctx.arc(x0,y0,3.24*r,0,TAU);ctx.fillStyle='#b17b38';ctx.fill();
  const tsX=x2+s*(19+16*(1-r));
  ctx.fillStyle='#584131';ctx.fillText(caption,tsX,y+1,225);
 }
 ctx.restore()
}
function pose(x,pix,cy,yaw,pitch){
 camera.left=-x/pix;camera.right=(W-x)/pix;
 camera.top=H*.5/pix+cy;camera.bottom=-H*.5/pix+cy;
 camera.position.set(52*sin(yaw)*cos(pitch),52*sin(pitch),52*cos(yaw)*cos(pitch));
 camera.lookAt(0,0,0);camera.updateProjectionMatrix();camera.updateMatrixWorld();
}
function configure(t,inside,rise){
 for(const {node,offset,cut} of parts){
  const extra=guide.stagger?.get(node) ?? 0;
  const e=smoother(14.36+extra,16.74+extra,t)*(1-smoother(19.795-extra,21.956-extra,t));
  node.visible=cut==='both'||(cut==='out'?!inside:inside);
  if(node===foot){node.visible=rise>.0001;node.scale.y=max(.001,rise)}
  node.position.copy(offset).multiplyScalar(e);
  if(node!==foot&&node!==garden)node.position.y+=settings.lift*rise;
 }
}
function shoot(t,inside,rise){
 configure(t,inside,rise);
 renderer.render(scene,camera);
 ctx.drawImage(canvas,0,0,W,H)
}
function reveal(t,amt,rise,center,scale){
 if(amt<=.0001||amt>=.9999){shoot(t,amt>.5,rise);return}
 shoot(t,false,rise);
 const left=center-amt*scale*settings.revealHalfWidth,right=center+amt*scale*settings.revealHalfWidth;
 ctx.save();ctx.beginPath();ctx.rect(left,0,right-left,H);ctx.clip();
 shoot(t,true,rise);ctx.restore();
 const glow=sin(amt*PI);
 for(const x of [left,right]){

  ctx.globalAlpha=glow;const a=ctx.createLinearGradient(x,0,x,H);
  a.addColorStop(0,'#f3d48c00');a.addColorStop(.17,'#fff8b7ee');a.addColorStop(.8,'#fff9df');a.addColorStop(1,'#ffe4aa00');
  ctx.strokeStyle=a;ctx.shadowColor='#ffd770';ctx.shadowBlur=13;ctx.lineWidth=2.0;
  ctx.beginPath();ctx.moveTo(x,0);ctx.lineTo(x,H);ctx.stroke();
  for(let i=0;i<19;i++){
   const y=55+((i*238+sin(i*5)*20+t*63)%958);
   const size=2.7+8.4*pow(.5+.5*sin(7*t+i*4.5),3);
   spark(x+sin(i*13+t*2)*21,y,size,'#fff6c4');
  }ctx.shadowBlur=0;
 }ctx.globalAlpha=1;
}
// Keep two fixed light maps, one for each stable assembly.
configure(0,false,0);bakeShadow();
const cutMap=new T.WebGLRenderTarget(3072,3072);cutMap.depthTexture=new T.DepthTexture(3072,3072,T.UnsignedIntType);
configure(10,true,1);scene.overrideMaterial=sunDepth;renderer.setRenderTarget(cutMap);renderer.render(scene,lightCam);renderer.setRenderTarget(null);scene.overrideMaterial=null;
ctx.imageSmoothingEnabled=true;ctx.imageSmoothingQuality='high';
window.drawFrame=function(t){
 // One unbroken orbit, then a measured slide across the rooms and a spreading roofline.
 const enter=smoother(6.79,9.625,t),leave=smoother(12.748,14.989,t);
 const focus=enter*(1-leave),rise=smoother(7.77,8.923,t)*(1-smoother(13.43,14.448,t));
 const opened=ramp(7.975,8.96,t)*(1-ramp(13.303,14.24,t));
 const e=smoother(14.18,16.56,t)*(1-smoother(19.975,22.136,t));
 const drift=ramp(8,14.38,t),hero=smoother(21.25,28.96,t);
 const spinYaw=.43+(TAU+.13-.43)*roll(t);
 let yaw=spinYaw-.239*drift+.436*smoother(12.77,16.95,t)+.068*ramp(16.2,20.05,t)-.845*hero;
 const pitch=lerp(.359+.075*sin(PI*roll(t))-.032*smoother(5.12,7.61,t),.149+.026*cos(drift*PI),focus)-.012*e-.051*hero;
 const center=960+282*(1-smoother(1.43,5.39,t));
 const cy=lerp(4.177-.53*sin(PI*roll(t))+.243*ramp(6.3,7.44,t),4.118+.405*drift,focus)+4.76*e+.49*hero;
 const pix=lerp(1/lerp(1/(49.05+1.53*smoother(2.3,7.59,t)),1/34.17,e),99.8+8.2*drift,focus)+2.08*hero;
 const sunset=ramp(20.923,22.898,t),night=ramp(22.807,24.888,t);
 backdrop(t,sunset,night,center);
 pose(center,pix,cy,yaw,pitch);
 u.clock.value=t;u.dark.value=night;u.dusk.value=sunset*(1-night);u.solar.value=-.57+.77*ramp(0,15,t)+.8*sunset;
 u.pencil.value=0;u.lamp.value=1+.016*sin(t*4.5)+.016*sin(t*2.5);
 u.strength.value=(1-ramp(0,.25,e))*(1-sin(PI*rise)**2)*(1-sin(PI*opened)**2);
 u.shadowMapArt.value=rise>.5?cutMap.depthTexture:shadow.depthTexture;
 reveal(t,opened,rise,center,pix);
 title(t);
 callouts(t,details,9.19,13.15);
 callouts(t,assemblies,16.44,19.974);
 if(guide.glint&&(t<2.96||t>22.3)){
  const [x,y]=project(...guide.glint);
  const k=max(0,1-abs(t-1.09)/.78,1-abs(t-24.01)/.9,1-abs(t-28)/1.11);
  brush(x,y,46,46,'rgba(255,214,101,.76)',night*.72+k*.26);
  if(k>0){ctx.globalAlpha=sqrt(k);spark(x,y,32*k,'#fff9cf');ctx.globalAlpha=1}
 }
};
