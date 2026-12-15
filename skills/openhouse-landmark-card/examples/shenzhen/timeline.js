(()=>{
const W=1080,H=1920,frame=document.createElement('canvas');frame.width=W;frame.height=H;
const g=frame.getContext('2d',{alpha:false,willReadFrequently:true});
const {BK,GL,CAM,changeLight}=__OH;
const m=(a,b,v)=>a+(b-a)*v,lim=x=>Math.min(1,Math.max(0,x));
const ramp=(t,a,b)=>lim((t-a)/(b-a)),ease=x=>x*x*(3-2*x);
const e=(t,a,b)=>ease(ramp(t,a,b)), pulse=(t,a,b,c,d)=>e(t,a,b)*(1-e(t,c,d));
const fwd=(x)=>1-(1-x)**3;
const slide=(a,b,t)=>a.map((n,i)=>m(n,b[i],t));
let seed=19;
const r=()=>((seed=seed*16807%2147483647)/2147483647);
const sky=Array.from({length:118},()=>[r()*W,r()*H,.7+1.9*r(),r()*6.28]);
function background(night){
 const c=document.createElement('canvas'); c.width=W;c.height=H;
 const a=c.getContext('2d',{willReadFrequently:true});
 const grad=a.createRadialGradient(659,770,90,615,780,1340);
 const stops=night?['#235571','#133650','#091d34','#061528']:['#fff9e9','#e9efe4','#c9ded6','#a6c8c1'];
 [0,.48,.81,1].forEach((s,i)=>grad.addColorStop(s,stops[i]));
 a.fillStyle=grad;a.fillRect(0,0,W,H);
 const img=a.getImageData(0,0,W,H);
 for(let j=0;j<img.data.length;j+=4){
   const b=(r()+r()-1)*(night?6:10);
   img.data[j]+=b;img.data[j+1]+=b;img.data[j+2]+=b;
 }
 a.putImageData(img,0,0);return c;
}
const daylight=background(false),dusk=background(true);
function pose(t){
 // camera keyframes in degrees and metres. Last two values are image offset and amount folded.
 const print0=[-9,67,1750,15,0,0,-105,1],print1=[-1.5,80,1575,15,0,0,-66,1],flat=[0,82,1435,15,0,0,0,1],
 stand=[-21,17,1915,0,0,176,0,0],hero=[17,12,1495,0,0,187,0,0];
 if(t<2.8)return slide(print0,print1,fwd(t/2.8));
 if(t<5)return slide(print1,flat,e(t,2.8,5));
 if(t<8){
   let v=e(t,5,8),k=slide(flat,stand,v);
   k[2]+=148*Math.sin(Math.PI*v);k[6]+=159*Math.sin(Math.PI*v);
   return k;
 }
 if(t<10)return slide(stand,hero,e(t,8,10.26));
 if(t<17.5){
   const a=e(t,10.94,14.95),b=e(t,10,17.6);
   return [m(-13,42,b),m(18,10,a),m(624,462,a)-48*Math.sin(b*3.14),0,0,m(41,344,a),0,0];
 }
 const turn=[42,10,462,0,0,344,0,0],blue=[-6,13,1510,0,0,181,0,0];
 if(t<20.5){
   const v=e(t,17.5,20.5),k=slide(turn,blue,v);
   k[0]=42+297*e(t,17.5,23);
   k[1]+=8*Math.sin(v*Math.PI);k[2]+=90*Math.sin(v*Math.PI);
   return k;
 }
 if(t<23){
   let k=slide(blue,stand,e(t,20.5,23));k[0]=42+297*e(t,17.5,23);return k;
 }
 const end=[0,80,1540,15,0,0,-78,1];
 if(t<26.85){
   let v=e(t,23,26.85),k=slide(stand,end,v);
   k[1]+=2*Math.sin(Math.PI*v);k[2]+=143*Math.sin(Math.PI*v);k[6]+=154*Math.sin(Math.PI*v);
   return k;
 }
 return slide(end,[2,75,1580,15,0,0,-80,1],e(t,26.85,30.6));
}
async function drawTower(night){
 const svg=window.cardScene({...ui.st,night},PALS.mint);
 if(svg.includes('NaN')||svg.includes('Infinity'))throw Error('non-finite geometry');
 const str='<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920">'+svg+'</svg>';
 const im=new Image(), url=URL.createObjectURL(new Blob([str],{type:'image/svg+xml'}));
 try{im.src=url;await im.decode();return im;}finally{URL.revokeObjectURL(url)}
}
function flash(x,y,size,color,alpha=1){
 g.save();g.translate(x,y);g.scale(size,size);g.globalAlpha*=alpha;g.fillStyle=color;
 g.fill(new Path2D('M0 -1Q.06 -.11 .83 0 Q.06 .11 0 1 Q-.06 .11 -.83 0Q-.06 -.11 0 -1'));g.restore();
}
function label(text,x,y,f,color,space=0,align='center'){
 g.font=f;g.fillStyle=color;g.textAlign=align;g.textBaseline='middle';g.letterSpacing=space+'px';g.fillText(text,x,y);g.letterSpacing='0px';
}
function rule(x,y,x1,y1,col,w=1.7){
 g.beginPath();g.moveTo(x,y);g.lineTo(x1,y1);g.strokeStyle=col;g.lineWidth=w;g.stroke();
}
const song='"Songti SC",STSong,serif';
function titles(t){
 const close=t>23, col=close?'#ffe4ad':'#12474a',sub=close?'#c4d9d4':'#397671',accent=close?'#f1ad6f':'#c94c31';
 const opacity=close?e(t,26.1,27.5):(1-e(t,2.65,3.94));
 if(opacity>0){
   g.save();g.globalAlpha=opacity;
   const w=close?e(t,25.8,27.6):fwd(ramp(t,0,.86));
   g.translate(0,close?(1-w)*34:22*(1-w)-38*e(t,2.68,3.93));
   const l=259*(.2+.8*w);
   rule(500-l,104,492,104,sub);rule(588,104,580+l,104,sub);
   flash(540,104,28,col);flash(501,104,10,accent);flash(579,104,10,accent);
   if(!close){
     label('Vibe Coding',415,237,'italic bold 113px Georgia,serif',col,-3);
     const s=.86+.14*fwd(ramp(t,.71,1.52));
     g.save();g.translate(873,231);g.scale(s,s);g.rotate(-.044);
     g.fillStyle=accent;g.beginPath();g.roundRect(-108,-60,216,120,11);g.fill();
     g.strokeStyle='#fff3d1';g.lineWidth=2;g.beginPath();g.roundRect(-101,-53,202,106,7);g.stroke();
     label('大赏',2,2,'bold 86px '+song,'#fff7dc',3);g.restore();
   }else{
     label('深圳 · 春笋',546,228,'bold 104px '+song,col,10);
   }
   g.restore();
 }
 if(t<4.3||t>24.8){
  g.save();g.globalAlpha=close?e(t,26.53,27.7):pulse(t,.15,1,2.67,3.73);
  label(close?'VIBE CODING  /  大赏':'深圳湾   ·   春笋',540,1788,close?'bold 34px Georgia, '+song:'bold 42px '+song,col,6);
  g.restore();
 }
 if(t>14.08&&t<18.4){
   g.save();g.globalAlpha=pulse(t,14.08,14.93,17.46,18.35);
   const color=mix('#214e4e','#fbdfa8',e(t,15.94,16.25));
   label('392.5 m',540,111,'italic 75px Georgia,serif',color,1);
   rule(277,109,361,109,color);rule(719,109,803,109,color);
   g.restore();
 }
}
const card=document.getElementById('cardgl');
window.photo=async t=>{
 const [yaw,pitch,dist,x,y,z,offset,bend]=pose(t);
 const night=e(t,15.25,16.98);
 if((night>.5)!==!!ui.st.night)changeLight();
 window.yOffset=offset;setCam(yaw,pitch);CAM.tgt=[x,y,z];CAM.dist=dist;BK.t=bend;BK.mode=bend===0?'live':'print';
 g.globalAlpha=1;g.drawImage(daylight,0,0);
 if(night>0){g.globalAlpha=night;g.drawImage(dusk,0,0);
  for(const [x1,y1,s1,k] of sky){
    g.globalAlpha=night*(.42+Math.sin(k+t*1.8)*.21);
    g.fillStyle='#ffeecf';g.beginPath();g.arc(x1,y1,s1,0,Math.PI*2);g.fill();
    if(s1>2.47)flash(x1,y1,7+4*Math.sin(t*2+k),'#fffadd');
  }
 }
 g.globalAlpha=1;
 if(t<13.57||t>=17.55){
   GL.sync();
   g.save();g.shadowColor='rgba(8,32,37,.28)';g.shadowOffsetX=-10;g.shadowOffsetY=24;g.shadowBlur=34;
   g.drawImage(card,0,0);g.restore();
 }
 if(night<1){g.drawImage(await drawTower(false),0,0)}
 if(night>0){
   g.globalAlpha=night;g.drawImage(await drawTower(true),0,0);g.globalAlpha=1;
 }
 if(t>15&&t<18.2){
   let [x1,y1]=P(0,0,398.5);
   const k=pulse(t,15.1,16.27,16.27,17.81);
   const halo=g.createRadialGradient(x1,y1,0,x1,y1,161);halo.addColorStop(0,'#fff7c5');halo.addColorStop(.23,'#ffce6966');halo.addColorStop(1,'#ffba3e00');
   g.globalAlpha=k;g.fillStyle=halo;g.fillRect(x1-162,y1-162,324,324);flash(x1,y1,87*k,'#fffbe8');g.globalAlpha=1;
 }
 titles(t);return frame.toDataURL('image/jpeg',.97)
};
})();
