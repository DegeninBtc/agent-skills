const FAR=Math.max(3100,diag*1.5)
const renderer=new T.WebGLRenderer({canvas,antialias:true,alpha:false,preserveDrawingBuffer:true,powerPreference:'high-performance'})
const camera=new T.PerspectiveCamera(65,1,1.6,FAR),ortho=new T.OrthographicCamera(-800,800,630,-630,1,5400)
camera.rotation.order='YXZ';
const aoTex=new T.Data3DTexture(vol,vx,vy,vz)
aoTex.format=T.RedFormat;aoTex.type=T.UnsignedByteType;aoTex.generateMipmaps=true;aoTex.minFilter=T.LinearMipmapLinearFilter;aoTex.magFilter=T.LinearFilter;
const panic=new T.TextureLoader().load(HILLS,undefined,undefined,()=>showFailure('无法载入窗外景观'))
panic.wrapS=T.MirroredRepeatWrapping;panic.magFilter=T.LinearFilter
const paper=new Uint8Array(512*512);for(let i=0;i<paper.length;i++)paper[i]=rng()*255
const noiseTex=new T.DataTexture(paper,512,512,T.RedFormat)
noiseTex.magFilter=T.LinearFilter;noiseTex.minFilter=T.LinearMipMapLinearFilter;noiseTex.generateMipmaps=true;noiseTex.wrapS=noiseTex.wrapT=T.RepeatWrapping;noiseTex.needsUpdate=true
const lamps=cfg.lights.map(a=>new T.Vector4(...a))
while(lamps.length<20)lamps.push(new T.Vector4(0,0,0,0))
const uni={rise:{value:1},uAO:{value:aoTex},noiseTex:{value:noiseTex},skyTex:{value:panic},night:{value:0},dusk:{value:0},pencil:{value:0},time:{value:0},lamps:{value:lamps},cut:{value:0},uShadow:{value:null},sc:{value:new T.Matrix4()},nShadow:{value:null},nc:{value:new T.Matrix4()},uPlan:{value:0}}
const vertexShader=`
 attribute vec4 tone; uniform float rise,cut;
 varying vec3 N,P; varying vec4 C;
 void main(){
 vec4 p=modelMatrix*vec4(position,1.);P=p.xyz;
 N=mat3(modelMatrix)*normal;C=tone;
 p.y*=rise*(1.-.64*cut);gl_Position=projectionMatrix*viewMatrix*p;
 }
`
const common=`
 uniform sampler2D noiseTex;uniform float night,dusk,time,pencil,uPlan;
 float tx(vec2 st){return texture2D(noiseTex,(st+.5)/512.).r;}
 float wash(vec2 st){return (tx(st)*.5+tx(st*2.21)*.25+tx(st*4.6)*.16+tx(st*9.)*.09)-.5;}
 float grain(){return fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))-.5;}
 vec3 finish(vec3 col){
 float g=grain();vec2 at=gl_FragCoord.xy;
 float l=dot(col,vec3(.24,.62,.14));
 float hatch=step(.68,fract((at.x+at.y+g*2.)*.176))*smoothstep(.68,.33,l)+step(.67,fract((at.x-at.y+g*2.)*.16))*smoothstep(.4,.13,l);
 vec3 pencilC=mix(vec3(.18,.165,.16),vec3(.997,.962,.866),smoothstep(-.08,.95,l))-.115*hatch;
 return mix(col,pencilC,pencil)+g*(.023+.055*pencil);
 }
`
const fragmentShader=`
 precision highp sampler3D;
 varying vec3 N,P;varying vec4 C;
 uniform sampler3D uAO;uniform float cut;
 uniform sampler2D uShadow, nShadow;
 uniform mat4 sc,nc;
 uniform vec4 lamps[20];
 ${common}
 float occlusion(vec3 n,float s,float lod){
  vec3 coord=(P+n*s+vec3(0.,6.,0.))/vec3(${vx*pitch}.,${vy*pitch}.,${vz*pitch}.);
  return textureLod(uAO,coord,lod).r;
 }
 float shadow(sampler2D sh,mat4 m,vec3 n){
  vec3 u=(m*vec4(P+n*1.34,1.)).xyz*.5+.5;
  float s=0.;
  for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++){
   float z=texture2D(sh,u.xy+vec2(float(i),float(j))*.00037).r;
   s+=smoothstep(-.00025,.0002,z-u.z+.0002);
  }
  return s/9.;
 }
 void main(){

 vec3 n=normalize(N);
 vec3 v=normalize(cameraPosition-P);
 vec3 albedo=C.rgb;
 float kind=C.a;
 vec3 an=abs(n);
 vec2 st=(an.y>.59?P.xz:an.x>.62?P.zy:P.xy);
 float w=wash(st*.15),b=wash(st*.035);
 float g=grain();
 albedo+=w*.034+b*.027;
 if(abs(kind-1.)<.2||kind>5.9){
  vec2 f=kind>5.9?st:an.y>.68?st.yx:st;
  float wav=f.x+.63*wash(f*.032)+.17*wash(f*.27);
  float c=wash(vec2(wav*.75,f.y*.042))*.2+.02*sin(wav*3.+w*2.)+wash(vec2(wav*2.,f.y*.06))*.08;
  albedo+=vec3(.63,.84,.86)*c;
 }else if(kind>4.8)albedo+=w*.035;
 float ao=clamp(1.-.21*occlusion(n,5.,.5)-.36*occlusion(n,9.,1.7)-.31*occlusion(n,20.,2.85)-.20*occlusion(n,41.,4.1),.42,1.);
 float north=step(P.z,${cfg.north.toFixed(3)});
 vec3 L=normalize(vec3(.46,.53,mix(1.,-1.,north)));
 float nl=max(0.,dot(n,L));
 float s=0.;
 if(nl>0.&&night<.999)s=north>.5?shadow(nShadow,nc,n):shadow(uShadow,sc,n);
 s*=smoothstep(0.,.22,nl)*(.77+.38*nl);
 float ws=wash((P.xz-vec2(.86,1.91)*P.y)*.089);
 float dap=smoothstep(-.23,.07,ws)*.75+.25;
 s*=mix(dap,1.,.22);
 float skyLight=.52+.38*n.y+.12*n.z+.09*n.x;
 vec3 warm=vec3(0.);
 float gloss=0.;
 for(int i=0;i<20;i++){
  vec3 ray=lamps[i].xyz-P;
  float inv=inversesqrt(1.+dot(ray,ray));
  float intensity=lamps[i].w;
  float d=clamp(1.-1./(inv*189.),0.,1.);
  float eff=d*d*(.29+.83*max(0.,dot(n,ray*inv)))*intensity;
  warm+=eff*vec3(1.,.73,.43);
  if(kind>1.9&&kind<2.1)gloss+=pow(max(dot(reflect(-v,n),ray*inv),.0),19.)*d;
 }
 vec3 tint=mix(vec3(.695,.728,.773),vec3(.965,.95,.914),skyLight);
 vec3 day=albedo*tint*mix(vec3(1.06,1.015,.955),vec3(.84,.72,.7),dusk);
 day+=(.15+.30*albedo)*s*mix(vec3(1.,.84,.54),vec3(1.45,.76,.32),dusk);
 day+=warm*(.29+.4*dusk)*(.25+albedo*.86);
 vec3 moon=albedo*(vec3(.31,.348,.52)*(.75+.4*skyLight)+warm*1.24)+warm*.18;
 vec3 col=mix(day,moon,night);
 col+=vec3(.027,.004,-.016)*(.8-night);
 col+=(col-vec3(dot(col,vec3(.299,.587,.114))))*.10;
 col+=.04*(1.-night)*smoothstep(.02,.8,skyLight);
 col*=mix(vec3(.69,.6,.55),vec3(1.),ao)*ao;
 float rim=1.-abs(dot(n,v));
 col+=.043*smoothstep(.7,1.,rim)*(.42+nl)*albedo;
 if(kind>1.9&&kind<2.1)col+=.29*gloss+.135*rim;
 if(kind>2.9&&kind<3.1)col=vec3(1.,.89,.61)+vec3(.23,.13,.135)*n.y+vec3(.03,.022,.11)*s;
 if(kind>3.9&&kind<4.1)col=C.rgb+vec3(.4,.22,.052)*(.72+.3*sin(time*6.+P.x*.6+P.y*.3));
 float far=length(cameraPosition-P);
 col=mix(col,mix(vec3(1.,.89,.71),vec3(.29,.3,.46),night),min(.13,.00019*far)*(1.-uPlan));
 gl_FragColor=vec4(finish(col),1.);
 }`
const paintMat=new T.ShaderMaterial({uniforms:uni,vertexShader,fragmentShader})
const sky=new T.Mesh(new T.SphereGeometry(FAR*.9,52,26),new T.ShaderMaterial({uniforms:uni,side:T.BackSide,depthWrite:false,vertexShader:`varying vec3 ray;void main(){ray=position; gl_Position=projectionMatrix*viewMatrix*vec4(position+cameraPosition,1.);}`,fragmentShader:`
 varying vec3 ray;uniform sampler2D skyTex;
 ${common}
 // The panorama spans exactly two mirrored pairs per revolution. Use the
 // tangent to the unit circle for mip selection instead of differencing atan
 // across its branch cut. A full turn now preserves both color and slope.
 void main(){
 vec3 r=normalize(ray);
 float az=atan(r.x,r.z);
 float u=.48+.63661977236758134*az-.02831*sin(2.*az);
 vec2 uv=vec2(u,asin(clamp(r.y,-1.,1.))*1.20+.535);
 vec2 jac=vec2(r.z,-r.x)*(.63661977236758134-.05662*cos(2.*az))/max(dot(r.xz,r.xz),.000001);
 vec2 du=vec2(dot(jac,dFdx(r.xz)),dFdx(uv.y));
 vec2 dv=vec2(dot(jac,dFdy(r.xz)),dFdy(uv.y));
 vec3 l=textureGrad(skyTex,uv,du,dv).rgb;
 l=mix(l,vec3(.53,.74,.84),smoothstep(.96,1.65,uv.y));
 vec3 d=mix(l*vec3(1.11,.73,.68),vec3(1.,.7,.41),.4*exp(-abs(uv.y-.6)*4.));
 vec3 nightSky=l*vec3(.26,.31,.46)+vec3(.01,.025,.097);
 nightSky+=smoothstep(.957,1.,tx((r.xz+vec2(r.y,.71*r.y))*349.))*.93*step(.58,uv.y);
 vec3 col=mix(mix(l*1.07+.045,d,dusk),nightSky,night);
 gl_FragColor=vec4(finish(col),1.);}`}))
sky.renderOrder=-1;sky.frustumCulled=false;scene.add(sky)
function makeShadow(side){
 const R=Math.max(220,Math.hypot(diag,H)*.53)
 let cam=new T.OrthographicCamera(-R,R,.78*R,-.78*R,5,5*R),ctr=V(W/2,H/2,D/2)
 cam.position.copy(ctr).addScaledVector(V(.46,.53,side),R*1.6);cam.lookAt(ctr);cam.updateMatrixWorld(true)
 let tex=new T.WebGLRenderTarget(3072,2048);tex.depthTexture=new T.DepthTexture(3072,2048,T.UnsignedIntType)
 uni[side===1?'uShadow':'nShadow'].value=tex.depthTexture;uni[side===1?'sc':'nc'].value.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse)
 sky.visible=false;scene.overrideMaterial=meshMat;renderer.setRenderTarget(tex);renderer.render(scene,cam);renderer.setRenderTarget(null);scene.overrideMaterial=null;sky.visible=true;
}
function assemble(){
 buildArchitecture(cfg)
 cfg.items.forEach(furnish)
 if(typeof decorate==='function')decorate(cfg)
 const interior=bake(main,true),walls=bake(shell,true),top=bake(ceiling,true)
 walls.material=paintMat.clone();walls.material.uniforms={...uni,cut:{value:0}}
 aoTex.needsUpdate=true;makeShadow(1);makeShadow(-1);
 let pos=[];for(let i=0;i<850;i++)pos.push(W*rng(),H*rng(),D*rng())
 let g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos,3));
 let dust=new T.Points(g,new T.ShaderMaterial({uniforms:uni,transparent:true,depthWrite:false,vertexShader:`
 uniform float time;varying float a;
 void main(){
 vec3 p=position;
 p.x+=sin(time*.28+position.z)*6.;p.y+=cos(time*.37+position.x)*4.;
 vec4 w=viewMatrix*vec4(p,1.);gl_Position=projectionMatrix*w;
 gl_PointSize=clamp(540./-w.z,1.,5.);a=(.5+.5*sin(time*1.51+p.z))*.55*smoothstep(440.,90.,-w.z);
 }`,fragmentShader:`varying float a;void main(){gl_FragColor=vec4(1.,.93,.63,a*smoothstep(.5,.18,length(gl_PointCoord-.5)));}`}))
 deco.add(dust);deco.frustumCulled=false;
 console.info('triangles', ...[interior,walls,top].map(m=>m.geometry.index.count/3))
}
const screenRT=new T.WebGLRenderTarget(1,1,{samples:4,depthTexture:new T.DepthTexture(1,1,T.UnsignedIntType)})
const pass=new T.Scene(),passCam=new T.OrthographicCamera(-1,1,1,-1,0,1)
const post=new T.ShaderMaterial({depthTest:false,depthWrite:false,uniforms:{
 image:{value:screenRT.texture},z:{value:screenRT.depthTexture},size:{value:new T.Vector2()},night:uni.night,pencil:uni.pencil,plan:uni.uPlan
},vertexShader:`varying vec2 p;void main(){p=uv;gl_Position=vec4(position.xy,0.,1.);}`,
fragmentShader:`
 varying vec2 p;uniform sampler2D image,z;uniform vec2 size;uniform float plan,night,pencil;
 float D(vec2 q){float f=texture2D(z,q).r;return plan>.5?f:1.6/(${FAR.toFixed(3)}-${(FAR-1.6).toFixed(3)}*f);}
 void main(){
 vec2 dx=vec2(1./size.x,0),dy=vec2(0,1./size.y);
 vec3 col=texture2D(image,p).rgb;
 float d=D(p);float diff=max(abs(2.*d-D(p+dx)-D(p-dx)),abs(2.*d-D(p+dy)-D(p-dy)))/max(d,.00001);
 float ink=smoothstep(.032,.18,diff);
 float lightness=dot(col,vec3(.3,.55,.15));
 float alpha=ink*(.19+.08*lightness+.37*pencil)*mix(1.,.8,plan);
 col=mix(col,vec3(.20,.114,.062),alpha);
 vec3 shine=vec3(0.);
 for(int i=0;i<12;i++){
 float t=float(i)*2.4;
 vec3 a=texture2D(image,p+vec2(cos(t),sin(t))*(1.+float(i)*1.75)/size).rgb;
 shine+=max(vec3(0.),a-.68)*smoothstep(.72,.98,a.r);
 }
 col+=shine*(.029+.036*night)*(1.-pencil);
 float vignette=dot(p-.5,p-.5);
 col*=1.-vignette*(.22+night*.25)*(1.-plan);
 gl_FragColor=vec4(col,1.);
 }`})
pass.add(new T.Mesh(new T.PlaneGeometry(2,2),post))
function draw(cam,target=null){
 const w=canvas.width,h=canvas.height;
 if(screenRT.width!==w||screenRT.height!==h){screenRT.setSize(w,h);post.uniforms.size.value.set(w,h)}
 renderer.setRenderTarget(screenRT);renderer.render(scene,cam);renderer.setRenderTarget(target);renderer.render(pass,passCam)
}
