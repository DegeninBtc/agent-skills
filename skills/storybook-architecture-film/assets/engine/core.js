const $ = id=>document.getElementById(id), T=THREE, PI=Math.PI, TAU=2*PI;
const {cos,sin,abs,max,min,sqrt,pow}=Math, clamp=(x,a=0,b=1)=>max(a,min(x,b)), lerp=(a,b,t)=>a+(b-a)*t;
const vec=(x=0,y=0,z=0)=>new T.Vector3(x,y,z), stage=$('plate');
let renderer;
try{renderer=new T.WebGLRenderer({preserveDrawingBuffer:!!$('film'),alpha:true,antialias:true,powerPreference:'high-performance'})}
catch(e){if($('film'))throw e;document.body.classList.add('static');$('still').hidden=false;return}
const canvas=renderer.domElement;
stage.appendChild(canvas); canvas.className='model'; canvas.setAttribute('aria-label','三维建筑绘本，可拖动旋转');
const scene=new T.Scene(),camera=new T.OrthographicCamera(-12,12,9,-9,.1,130);
const group=(parent,x=0,y=0,z=0)=>{const o=new T.Group();o.position.set(x,y,z);parent.add(o);return o};
const book=group(scene);
const parts=[];
function part(name,x=0,y=0,z=0,cut='both'){
 const node=group(book); node.name=name;
 parts.push({node,offset:vec(x,y,z),cut}); return node;
}
const generic=new T.MeshBasicMaterial(), lnDefault=new T.LineBasicMaterial(), cache=new Map();
function cached(key,make){if(!cache.has(key))cache.set(key,make());return cache.get(key)}
function mesh(p,geo,color,kind=0,ink=true,glow=0){
 const o=new T.Mesh(geo,generic);o.userData={color,kind,ink,glow};p.add(o);return o;
}
function box(p,x,y,z,w,h,d,color,kind=0,ink=true,glow=0){
 const o=mesh(p,cached('box',()=>new T.BoxGeometry()),color,kind,ink,glow);
 o.position.set(x,y,z);o.scale.set(w,h,d);return o;
}
function cyl(p,x,y,z,rt,rb,h,c,n=16,k=0,ink=true,l=0){
 const r=max(rt,rb,.0001),a=rt/r,b=rb/r;
 const o=mesh(p,cached('cy'+[a,b,n].join('_'),()=>new T.CylinderGeometry(a,b,1,n)),c,k,ink,l);
 o.position.set(x,y,z);o.scale.set(r,h,r);return o;
}
function orb(p,x,y,z,w,h,d,c,ink=false,l=0,n=9){
 const o=mesh(p,cached('orb'+n,()=>new T.SphereGeometry(1,n,max(4,Math.floor(n*.67)))),c,0,ink,l);
 o.position.set(x,y,z);o.scale.set(w,h,d);return o;
}
function rod(p,a,b,r,c,ink=false){
 const A=vec(...a),B=vec(...b),D=B.clone().sub(A),m=A.addScaledVector(D,.5);
 const o=cyl(p,m.x,m.y,m.z,r,r,max(.0001,D.length()),c,7,0,ink);
 o.quaternion.setFromUnitVectors(vec(0,1,0),D.normalize()); return o;
}
function line(p,pts,c='#554944',opacity=.65){
 const o=new T.Line(new T.BufferGeometry().setFromPoints(pts.map(a=>vec(...a))),lnDefault);
 o.userData={color:c,opacity};p.add(o);return o;
}
const rgb=c=>cached('rgb'+c,()=>{let a=new T.Color(c).convertLinearToSRGB();return [a.r,a.g,a.b]});
function paperNoise(){
 const n=512,data=new Uint8Array(n*n*4);
 let s=464721;
 const rng=()=>((s=Math.imul(1664525,s)+1013904223>>>0)/4294967295);
 const rand=Float32Array.from({length:n*n},rng);
 function noise(x,y,cell){let a=Math.floor(x/cell)*cell,b=Math.floor(y/cell)*cell,u=(x-a)/cell,v=(y-b)/cell;
    const r=(i,j)=>rand[((b+j*cell)&511)*n+((a+i*cell)&511)];
    u=u*u*(3-2*u);v=v*v*(3-2*v);return lerp(lerp(r(0,0),r(1,0),u),lerp(r(0,1),r(1,1),u),v)}
 for(let j=0,i=0;j<n;j++)for(let k=0;k<n;k++,i+=4){
   data[i]=255*(.38*noise(k,j,64)+.24*noise(k,j,32)+.18*noise(k,j,16)+.12*noise(k,j,8)+.08*noise(k,j,4));
   data[i+1]=255*(.4*noise(k,j,8)+.36*noise(k,j,4)+.24*noise(k,j,2));data[i+2]=rand[i/4]*255;data[i+3]=255;
 }
 let t=new T.DataTexture(data,n,n);t.wrapS=t.wrapT=T.RepeatWrapping;t.minFilter=T.LinearMipMapLinearFilter;t.magFilter=T.LinearFilter;t.generateMipmaps=true;t.needsUpdate=true;return t;
}
const lightCam=new T.OrthographicCamera(-13,13,15,-11,1,75);
lightCam.position.set(-17,34,21);lightCam.lookAt(0,3,0);lightCam.updateMatrixWorld();
const shadow=new T.WebGLRenderTarget(2048,2048);shadow.depthTexture=new T.DepthTexture(2048,2048,T.UnsignedIntType);
const u={noise:{value:paperNoise()},dark:{value:0},lamp:{value:1},pencil:{value:0},dusk:{value:0},clock:{value:0},solar:{value:.3},shadowMapArt:{value:shadow.depthTexture},
 lightProj:{value:new T.Matrix4().multiplyMatrices(lightCam.projectionMatrix,lightCam.matrixWorldInverse)},strength:{value:1},dpi:{value:1}};
const uniforms=`
uniform float dark,lamp,dusk,pencil,clock,strength,dpi,solar;
uniform sampler2D noise,shadowMapArt;
uniform mat4 lightProj;`;
const vertex=`
attribute vec3 wash;
attribute vec2 detail;
varying vec3 q,N,pig;
varying vec2 type;
void main(){
 vec4 pt=modelMatrix*vec4(position,1.);
 q=pt.xyz; N=mat3(modelMatrix)*normal; pig=wash;type=detail;
 gl_Position=projectionMatrix*viewMatrix*pt;
}`;
const pigment=new T.ShaderMaterial({uniforms:u,side:T.DoubleSide,vertexShader:vertex,fragmentShader:uniforms+`
varying vec3 q,N,pig;
varying vec2 type;
float rule(float d,float t){float w=max(.006,fwidth(d));return 1.-smoothstep(t-w*.49,t+w*.49,abs(fract(d+.5)-.5));}
float shade(vec3 p,vec3 n){
 vec3 uv=(lightProj*vec4(p+n*.013,1.)).xyz*.5+.5;
 float s=0.;
 for (int i=0;i<4;i++){
  vec2 d=vec2(mod(float(i),2.)-.5,floor(float(i)/2.)-.5);
  s+=step(texture2D(shadowMapArt,uv.xy+d*.00081).r,uv.z-.00037);
 }
 return s*.25*strength;
}
void main(){
 vec3 n=normalize(N); if(!gl_FrontFacing)n=-n;
 float kind=type.x,light=type.y;
 vec2 a=vec2(q.x+q.z*.67,q.y+q.z*.39-q.x*.18);
 vec3 fb=texture2D(noise,a*.173).rgb;
 vec2 xy=gl_FragCoord.xy/dpi;
 vec3 grain=texture2D(noise,xy*.00214).rgb;
 float speck=(grain.b-.5)*.069+(grain.g-.5)*.05;
 float f=(fb.r-.5)*.24+(fb.g-.5)*.092+speck;
 float hit=dot(n,normalize(vec3(-.56+.36*solar,.91-.27*abs(solar),.54)));
 float S=shade(q,n);
 float facing=clamp(.55+hit*.62,0.,1.);
 float lit=facing*(1.-.53*S);
 vec3 c=pig;
 vec2 uv=abs(n.y)>.72?q.xz:vec2(abs(n.x)>.71?q.z:q.x,q.y);
 if(kind>.5 && kind<1.5){
   f+=.15*(fb.r-.5)+.06*(fb.g-.5);
 }else if(kind>1.5&&kind<2.5){
   f+=sin(uv.y*100.+fb.r*10.)*.032;
 }else if(kind>2.5&&kind<3.5){
   vec2 tile=(uv+(fb.rg-.5)*.017)*vec2(2.75,6.45);
   tile.x+=mod(floor(tile.y),2.)*.5;
   float mortar=max(rule(tile.x,.024),rule(tile.y,.045));
   float stains=texture2D(noise,floor(tile)*.071).b;
   f+=.082*(stains-.5)+mortar*(.065+.055*fb.g);
   f-=rule(tile.y+.075,.028)*.055;
 }else if(kind>3.5&&kind<4.5){
   f+=.065*sin(uv.x*14.+fb.r*2.);
 }else if(kind>4.5&&kind<5.5){
   vec2 sl=uv*vec2(5.4,6.7);sl.x+=floor(sl.y)*.5;
   float curb=sl.y-.63*pow(fract(sl.x)-.5,2.);
   f+=.10*rule(curb,.055)-.065*rule(curb+.14,.04);
   f+=(texture2D(noise,floor(sl)*.025).b-.5)*.077;
 }else if(kind>5.5){
   vec2 r=q.xz*vec2(.059,.52)+vec2(clock*.012,clock*.015);
   float gleam=texture2D(noise,r).r;
   f+=.16*(gleam-.5)+.09*smoothstep(.69,.75,gleam);
 }
 vec3 cool=vec3(.755,.805,.89);
 c=mix(c*cool+vec3(.012,.008,.018),c*vec3(1.035,1.012,.984)+vec3(.02,.012,.009),lit);
 c+=vec3(f)+.045*(1.-c);
 c+=vec3(.044,.012,-.038)*abs(solar)*lit;
 if(kind>5.5)c=mix(c,pig*1.021+f*.27,.38);
 c=mix(c,c*vec3(1.06,.869,.775)+vec3(.048,.008,.029),dusk*.89);
 float y=clamp(q.y*.12+.14,0.,1.);
 vec3 indigo=c*mix(vec3(.31,.385,.585),vec3(.48,.505,.799),y)+vec3(.012,.025,.081);
 indigo+=vec3(.166,.028,.078)*max(0.,sin(q.y*1.65+.6))*smoothstep(.25,.78,pig.r)*(.5+.5*hit);
 indigo+=vec3(.061,.112,.16)*y*lit;
 float gilt=smoothstep(.80,.94,pig.r)*smoothstep(.24,.44,pig.g-pig.b);
 indigo+=vec3(.42,.32,.15)*gilt;
 if(type.y>.5)indigo+=vec3(.045,.029,.012);

 float lanterns=0.;
 if(${settings.bridgeLights ? "true" : "false"} && q.y<1.42 && q.z>2.16){
  vec2 bridge=vec2(abs(q.x)-.835,abs(q.z-6.477)-1.33);
  vec2 street=vec2(abs(q.x)-1.01,q.z-3.44);
  float d=min(length(bridge),length(street));
  lanterns=.55*exp(-3.5*d*d);
  if(kind>5.5)lanterns+=.21*exp(-1.34*d*d)*smoothstep(.39,.67,fb.g);
 }
 indigo+=vec3(.956,.559,.21)*lanterns*lamp;
 c=mix(c,indigo,dark);
 float g=clamp(light*(.87*dark+.66*dusk)*lamp,0.,1.);
 c=mix(c,vec3(1.,.778,.337)+vec3(.03,.185,.30)*min(1.,light*.56),g);
 float L=dot(pig,vec3(.25,.6,.15));
 vec2 uvh=xy+(grain.rg-.5)*2.;
 float h1=rule((uvh.x-uvh.y*.8)/4.1,.079);
 float h2=rule((uvh.x+uvh.y*1.20)/4.55,.081);
 float graphite=(1.-L)*.49+.39*(1.-lit);
 vec3 sketch=vec3(1.,.977,.912)-graphite*vec3(.85,.858,.79)+f*.60;
 sketch-=graphite*(h1*.46+h2*.30*smoothstep(.32,.74,graphite));
 sketch=mix(sketch,sketch*vec3(.40,.44,.57),dark*(1.-g));
 gl_FragColor=vec4(mix(c,sketch,pencil),1.);
}`});
const ink=new T.ShaderMaterial({uniforms:u,transparent:true,depthWrite:false,
vertexShader:`attribute vec4 pen;varying vec4 col;
void main(){col=pen;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);gl_Position.z-=.00013*gl_Position.w;}`,
fragmentShader:uniforms+`varying vec4 col;void main(){
 vec2 st=gl_FragCoord.xy/dpi;
 vec3 tooth=texture2D(noise,st*.002).rgb;
 float alpha=col.a*(.65+tooth.g*.55+tooth.b*.24)*mix(1.,1.23,pencil)*(1.-.28*dark);
 vec3 draw=mix(col.rgb,vec3(.19,.168,.158),pencil*.7);
 gl_FragColor=vec4(draw*(1.-dark*.39),alpha);
}`});
// Collapse all static shapes within each independently movable assembly into two draw calls.
function bind(assembly){
 assembly.updateMatrixWorld(true);
 let count=0,ic=0,ec=0;const objs=[];
 assembly.traverse(o=>{
  if(!o.isMesh&&!o.isLine)return;const geo=o.geometry;
  objs.push(o);if(o.isMesh){count+=geo.attributes.position.count;ic+=geo.index?geo.index.count:geo.attributes.position.count;
   if(o.userData.ink){if(!geo.userData.edges)geo.userData.edges=new T.EdgesGeometry(geo,28).attributes.position;ec+=geo.userData.edges.count;}
  }else ec+=2*(geo.attributes.position.count-1);
 });
 const pos=new Float32Array(count*3),norm=new Float32Array(count*3),wash=new Float32Array(count*3),detail=new Float32Array(count*2),idx=new Uint32Array(ic),
  pt=new Float32Array(ec*3),pen=new Float32Array(ec*4);
 let j=0,k=0,l=0;const v=vec(),nm=new T.Matrix3(),brown=rgb('#553d35');
 for(const o of objs){
  let geo=o.geometry,{color,kind,glow,ink:isInk,opacity}=o.userData,m=o.matrixWorld,c=rgb(color);
  const p=geo.attributes.position;
  if(o.isMesh){
   if(!geo.attributes.normal)geo.computeVertexNormals();nm.getNormalMatrix(m);const n=geo.attributes.normal;
   if(geo.index){for(const ix of geo.index.array)idx[k++]=j+ix}else for(let i=0;i<p.count;i++)idx[k++]=j+i;
   for(let i=0;i<p.count;i++,j++){
    v.fromBufferAttribute(p,i).applyMatrix4(m).toArray(pos,j*3);
    v.fromBufferAttribute(n,i).applyNormalMatrix(nm).toArray(norm,j*3);
    wash.set(c,j*3);detail[j*2]=kind;detail[j*2+1]=glow;
   }
  }
  if(isInk||o.isLine){
   const q=o.isLine?p:geo.userData.edges,cc=o.isLine?c:brown,alpha=o.isLine?opacity:(typeof isInk==='number'?isInk:.69);
   const n=o.isLine?(q.count-1)*2:q.count;
   for(let i=0;i<n;i++,l++){
    v.fromBufferAttribute(q,o.isLine?Math.floor((i+1)/2):i).applyMatrix4(m).toArray(pt,l*3);
    pen.set(cc,l*4);pen[l*4+3]=alpha;
   }
  }
 }
 assembly.clear();
 if (!count && !ec) return;
 const g=new T.BufferGeometry();const attr=(b,name,array,size)=>b.setAttribute(name,new T.BufferAttribute(array,size));
 attr(g,'position',pos,3);attr(g,'normal',norm,3);attr(g,'wash',wash,3);attr(g,'detail',detail,2);
 g.setIndex(new T.BufferAttribute(idx,1));
 const fill=new T.Mesh(g,pigment);assembly.add(fill);
 const lgeo=new T.BufferGeometry();attr(lgeo,'position',pt,3);attr(lgeo,'pen',pen,4);
 const stroke=new T.LineSegments(lgeo,ink);stroke.layers.set(1);stroke.renderOrder=2;assembly.add(stroke);
}
camera.layers.enable(1);
