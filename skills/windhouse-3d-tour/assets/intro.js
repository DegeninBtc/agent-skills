// Floor plan and live objects share the drawing's pixel coordinates in XZ.
// Without a supplied sheet, draw an aligned architectural tracing.
function planDrawing(){
 const c=document.createElement('canvas'),ctx=c.getContext('2d')
 const k=1920/Math.max(W,D)
 c.width=Math.round(W*k);c.height=Math.round(D*k)
 ctx.scale(k,k);ctx.fillStyle='white';ctx.fillRect(0,0,W,D)
 ctx.strokeStyle='#777';ctx.lineWidth=.9;ctx.fillStyle='#f9f9f9'
 for(const o of cfg.items){
  ctx.save();ctx.translate(o.x,o.z);ctx.rotate(-o.yaw*Math.PI/180)
  if(['plant','tree','lamp','pendant'].includes(o.kind)){
   ctx.beginPath();ctx.arc(0,0,Math.min(o.w,o.d)/2,0,Math.PI*2);ctx.stroke()
  }else{
   ctx.strokeRect(-o.w/2,-o.d/2,o.w,o.d)
   if(['bed','chair','sofa'].includes(o.kind))ctx.strokeRect(-o.w*.46,-o.d*.45,o.w*.92,o.d*.2)
  }ctx.restore()
 }
 for(const {type,line:[x,z,u,v],thickness:t} of cfg.walls){
  if(type==='opening')continue
  ctx.save();ctx.translate(x,z);if(x===u)ctx.rotate(Math.PI/2)
  const width=Math.hypot(u-x,v-z)
  if(type==='door'||type==='entry'){
   ctx.beginPath();ctx.moveTo(0,0);ctx.lineTo(0,width);ctx.stroke()
   ctx.setLineDash([2,3]);ctx.beginPath();ctx.arc(0,0,width,0,Math.PI*.5);ctx.stroke()
  }else if(type==='wall'){
   ctx.fillStyle='#686868';ctx.fillRect(0,-t/2,width,t)
  }else{
   ctx.strokeRect(0,-t/2,width,t);ctx.beginPath();ctx.moveTo(0,0);ctx.lineTo(width,0);ctx.stroke()
  }ctx.restore()
 }
 return new T.CanvasTexture(c)
}
const sheet=CAD?new T.TextureLoader().load(CAD,undefined,undefined,()=>showFailure('无法读取户型底图')):planDrawing()
const bookCam=new T.PerspectiveCamera(65,1,1.6,3100)
bookCam.rotation.order='YXZ'
const introOut=new T.WebGLRenderTarget(1,1,{depthBuffer:false})
const inkStage=new T.Scene()
const titleArt=document.createElement('canvas')
titleArt.width=480;titleArt.height=1216
{
 let c=titleArt.getContext('2d')
 c.textAlign='center';c.textBaseline='middle'
 c.strokeStyle='#5d684c';c.lineWidth=4;c.lineCap='round'
 c.beginPath();c.moveTo(221,220);c.quadraticCurveTo(231,145,326,107);c.stroke()
 for(let [x,y,a,k,m] of [[244,173,-1.99,1,'#788459'],[266,149,-1.31,.95,'#8a9b61'],[291,128,-.31,.96,'#527456'],[257,159,.38,.87,'#b8a64d'],[232,192,.27,.78,'#859459']]){
  c.save();c.translate(x,y);c.rotate(a);c.scale(k,k);c.fillStyle=m;c.beginPath();c.moveTo(0,0);c.quadraticCurveTo(22,-24,61,2);c.quadraticCurveTo(24,23,0,0);c.fill();c.restore()
 }
 c.fillStyle='#2c4235';c.font='600 150px "Kaiti SC","STKaiti","Songti SC",serif'
 const heading=Array.from(cfg.title),hh=Math.min(165,650/heading.length)
 c.font='600 '+Math.floor(hh*.92)+'px "Kaiti SC","STKaiti","Songti SC",serif'
 heading.forEach((a,i)=>c.fillText(a,258,572+(i-(heading.length-1)*.5)*hh))
 c.font='500 37px "Songti SC",serif';c.fillStyle='#7b684f'
 const detail=Array.from(cfg.subtitle),sh=Math.min(57,316/detail.length)
 c.font='500 '+Math.floor(sh*.74)+'px "Songti SC",serif'
 detail.forEach((a,i)=>c.fillText(a,110,590+i*sh))
 c.strokeStyle='#ac6643';c.lineWidth=3;c.beginPath();c.moveTo(110,300);c.lineTo(110,533);c.stroke()
 c.translate(261,995);c.rotate(-.06);c.fillStyle='#ad5037';c.beginPath();c.roundRect(-43,-43,86,86,9);c.fill()
 c.strokeStyle='#ffefcf';c.lineWidth=4;c.beginPath();c.moveTo(-28,-2);c.lineTo(0,-27);c.lineTo(28,-2);c.moveTo(-19,-7);c.lineTo(-19,23);c.lineTo(19,23);c.lineTo(19,-7);c.moveTo(-5,22);c.lineTo(-5,8);c.lineTo(5,8);c.lineTo(5,22);c.stroke()
}
const labelTex=new T.CanvasTexture(titleArt)
const ink=new T.ShaderMaterial({depthTest:false,depthWrite:false,uniforms:{
 art:{value:introOut.texture},planImg:{value:sheet},title:{value:labelTex},ztex:{value:screenRT.depthTexture},
 tex:{value:noiseTex},sec:{value:0},extent:{value:new T.Vector4()},asp:{value:1}
},vertexShader:`varying vec2 p;void main(){p=uv;gl_Position=vec4(position.xy,0.,1.);}`,
fragmentShader:`
 varying vec2 p;uniform sampler2D art,planImg,title,ztex,tex;
 uniform vec4 extent;uniform float sec,asp;
 float ns(vec2 uv){return texture2D(tex,(uv+.5)/512.).r-.5;}
 float watercolor(vec2 uv){return .51*ns(uv)+.26*ns(uv*2.14)+.16*ns(uv*4.34)+.10*ns(uv*9.11)+.05*ns(uv*17.6);}
 void main(){
 vec2 xy=extent.xy+vec2(p.x-.5,.5-p.y)*extent.zw;
 vec2 cc=vec2(xy.x/${W.toFixed(3)},1.-xy.y/${D.toFixed(3)});
 float isPaper=step(.9999999,texture2D(ztex,p).r);
 vec3 col=texture2D(art,p).rgb;
 vec3 base=vec3(.985,.964,.895);
 float grain=ns(gl_FragCoord.xy*.85);
 vec2 q=vec2((p.x-.5)*asp,p.y-.5);
 base+=watercolor(q*8.)*.034+grain*.038-.026*dot(q,q);
 vec2 grid=abs(fract(xy/48.+.5)-.5);
 base-=.03*(1.-smoothstep(.002,.018,min(grid.x,grid.y)))*(1.-smoothstep(1.3,3.1,sec));
 float l=texture2D(planImg,cc).r;
 float inPage=step(0.,min(min(cc.x,cc.y),min(1.-cc.x,1.-cc.y)));
 vec3 cad=mix(base,vec3(.166,.208,.18),min(1.,(1.-l)*1.35)*inPage);
 float wi=watercolor(xy/88.)+.33*watercolor(xy/21.);
 float d=length((xy-vec2(${(W*.47).toFixed(3)},${(D*.54).toFixed(3)}))*vec2(.90,1.04))*${(1640/diag).toFixed(6)} + 146.*wi;
 float edge=(sec-.6)*506.-d;
 float dye=smoothstep(-56.,66.,edge);
 float under=smoothstep(-154.,-40.,edge);
 float cut=smoothstep(2.22,2.53,sec);
 float bright=(1.-smoothstep(4.84,5.17,sec));
 vec3 paper=base*(1.-.056*smoothstep(1.8,3.9,sec)*smoothstep(.2,.93,length(q)));
 vec3 colored=mix(col,paper,isPaper*bright);
 vec3 sepia=mix(cad,colored,under*.72);
 sepia=mix(sepia,vec3(dot(sepia,vec3(.26,.65,.09)))*vec3(1.06,1.,.91),.72*under);
 vec3 v=mix(sepia,colored,max(dye,cut));
 float spark=exp(-abs(edge)*.091)*(1.-isPaper)*(.16+.72*watercolor(xy*.2))*(1.-cut);
 v+=vec3(1.,.69,.21)*spark;
 v+=vec3(.085,.052,.014)*exp(-abs(edge+11.)*.009)*(1.-cut)*(1.-isPaper);
 vec2 t=(q-vec2(-.668,.01))/vec2(.252,.638)+.5;
 vec4 a=texture2D(title,t);
 float titleAlpha=(1.-smoothstep(2.,2.85,sec))*smoothstep(1.45,1.61,asp);
 v=mix(v,a.rgb,a.a*titleAlpha);
 gl_FragColor=vec4(v,1.);
 }`})
inkStage.add(new T.Mesh(new T.PlaneGeometry(2,2),ink))
const ease=(a,b,t)=>{let x=saturate((t-a)/(b-a));return x*x*(3-2*x)}
function clearIntro(){
 uni.rise.value=1;ceiling.visible=deco.visible=sky.visible=true
 uni.uPlan.value=0;shell.children[0].material.uniforms.cut.value=0
}
// Start in drawing coordinates. The perspective camera approaches the actual
// first station from above before pitching up, so no other room is assumed.
function opening(t){
 const aspect=canvas.width/canvas.height,entry=stations[0][2],dir=V(...entry.slice(3)).sub(V(...entry)).normalize()
 const eye=V(...entry),wide=ease(1.45,1.61,aspect)
 const flat=Math.max(D*1.067,W*(1.072+.30*wide)/aspect)*(1.066-.066*ease(0,2.3,t))
 const x=W*.5-.111*flat*wide*(1-ease(2.32,3.3,t)),z=D*.5
 const tilt=ease(2.37,4.68,t)
 const e=Math.PI*.5-.69*tilt, a=Math.atan2(dir.x,-dir.z)*ease(2.51,4.98,t)
 const aim=V(Math.sin(a)*Math.cos(e),-Math.sin(e),-Math.cos(a)*Math.cos(e))
 const fov=Math.max(.08,camera.fov*ease(2.5,5,t))
 const glide=ease(3.4,5.21,t), down=ease(4.02,5.68,t)
 const h=flat*(1+.09*tilt), range=h*.5/Math.tan(fov*Math.PI/360)
 let cam=bookCam
 if(t<=2.5){
  cam=ortho;cam.left=-flat*aspect/2;cam.right=-cam.left;cam.top=flat/2;cam.bottom=-flat/2
  cam.near=1;cam.far=diag*2+2200;cam.position.set(x,diag+950,z)
 }else{
  cam.position.set(x,H*.25*tilt,z)
  cam.position.addScaledVector(aim,-range)
  const landing=eye.clone();landing.y+=((1-down)*Math.min(diag*.39,420))
  cam.position.lerp(landing,glide)
  cam.aspect=aspect;cam.fov=fov;cam.far=Math.max(FAR,range+diag+H);cam.near=Math.max(1.6,(1-glide)*(range-diag-H))
 }
 const up=ease(5.15,6,t)
 cam.rotation.set(-e+(Math.asin(dir.y)+e)*up,-a,0,'YXZ')
 cam.updateProjectionMatrix()
 uni.uPlan.value=1-ease(4.55,5.2,t);uni.rise.value=.12+.88*ease(2.19,3.76,t)
 uni.time.value=(t-6)*INTRO/6;uni.pencil.value=0;setTime(guideLight(0,0))
 sky.visible=t>4.8;deco.visible=t>5
 ceiling.visible=t>4.8&&cam.position.y<H-8
 shell.children[0].material.uniforms.cut.value=1-ease(3.66,4.62,t)
 if(t>5.18){draw(cam);return}
 if(introOut.width!==canvas.width||introOut.height!==canvas.height)introOut.setSize(canvas.width,canvas.height)
 draw(cam,introOut)
 ink.uniforms.sec.value=t;ink.uniforms.asp.value=aspect
 ink.uniforms.extent.value.set(x,z,flat*aspect,flat)
 renderer.setRenderTarget(null);renderer.render(inkStage,passCam)
}
