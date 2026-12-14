const pink='#e39883',pink2='#f4b69a',peach='#f7c7a8',red='#c47768',ivory='#fff0cf',bone='#efd8b7',snow='#fff6dd',ash='#c2a084',sepia='#775144',gold='#e6ac44',shine='#ffdb79',bronze='#b77936',navy='#486394',slate='#5475a0',denim='#758fba',tile='#39527b',jade='#45948e',sea='#63a79f',petrol='#286571',glass='#527584',deep='#3d4a5e';
const pair=[-1,1];
function polygon(p,pts,z,depth,c,k=0,i=true,g=0){
 const s=new T.Shape(pts.map(([x,y])=>new T.Vector2(x,y)));s.closePath();
 const o=mesh(p,new T.ExtrudeGeometry(s,{depth,bevelEnabled:false,steps:1}),c,k,i,g);o.position.z=z;return o;
}
function star(p,x,y,z,r,c=shine,n=5){
 let a=group(p,x,y,z);polygon(a,Array.from({length:n*2},(_,i)=>{const b=i*PI/n;return [sin(b)*r*(i%2?.39:1),cos(b)*r*(i%2?.39:1)]}),-.009,.018,c,0,.5,.55);return a;
}
function radial(p,n,r,y,fn,start=0){
 for(let i=0;i<n;i++){let a=TAU*i/n+start;const j=group(p,r*sin(a),y,r*cos(a));j.rotation.y=a;fn(j,i,a)}
}
function disc(p,x,y,z,r,h,c,glow=0,n=20,ink=true){
 const o=cyl(p,x,y,z,r,r,h,c,n,0,ink,glow);o.rotation.x=PI/2;return o;
}
function hoop(p,x,y,z,r,d,c,flat=false){
 const ring=mesh(p,cached('R'+[r,d],()=>new T.TorusGeometry(r,d,5,26)),c,0,false);ring.position.set(x,y,z);if(flat)ring.rotation.x=PI/2;return ring;
}
function baluster(p,x,y,z,r,h,c=ivory){
 cyl(p,x,y+h*.5,z,r*.74,r,h,c,8,0,false);cyl(p,x,y+.07*h,z,r*1.15,r*1.4,.14*h,bone,8,0,false);
 cyl(p,x,y+.92*h,z,r*1.52,r*1.1,.16*h,snow,8,0,false);
}
function rail(p,x,y,z,w,h=.28){
 const n=Math.ceil(w/.14);
 for(let i=0;i<=n;i++){const u=x-w*.5+i*w/n;
  if(i%6===0||i===n){box(p,u,y+h*.5,z,.095,h,.11,ivory,0,.32);box(p,u,y+h+.03,z,.125,.065,.145,snow,0,.39)}
  else baluster(p,u,y,z,.034,h);
 }
 box(p,x,y+h-.017,z,w+.04,.05,.092,snow,0,.49);
 box(p,x,y,z,w+.06,.045,.12,bone,0,.35);
}
function arch(p,x,y,z,w,h,d,c,ink,glow=0){
 const r=w*.5;
 const geo=cached('arch'+[w,h,d],()=>{
 const shape=new T.Shape();shape.moveTo(-r,0);shape.lineTo(-r,h-r);shape.absarc(0,h-r,r,PI,0,true);shape.lineTo(r,0);shape.closePath();
 return new T.ExtrudeGeometry(shape,{depth:d,bevelEnabled:false,curveSegments:6})});
 const o=mesh(p,geo,c,0,ink,glow);o.position.set(x,y,z);return o;
}
function pane(p,x,y,z,w,h,style=1,glow=1,c=glass){
 let a=group(p,x,y,z),b=w*.5;
 arch(a,0,-.028,-.017,w*1.39,h+w*.207,.052,ivory,.49);
 arch(a,0,-.001,.034,w*1.13,h+.071*w,.02,sepia,false);
 arch(a,0,.017,.053,w,h-.014,.015,c,.33,glow);
 if(style>0){
   box(a,0,h*.49,.075,.032*w+.008,h*.95,.02,gold,0,false);
   box(a,0,h-b,.073,w,.025*w+.012,.016,bone,0,false);
   if(style>1){box(a,0,h*.39,.073,w,.03,.024,bone,0,false);
    for(const s of pair){
     line(a,[[s*.92*b,h-b,.076],[s*b*.25,h-.04,.076],[0,h-b,.076]],ivory,.95);
     baluster(a,s*b*1.28,0,.05,w*.10,h-b,ivory);
    }
   }
 }
 box(a,0,-.021,.039,w*1.58,.047,.123,bone,0,.40);
 if(style>1)box(a,0,h+.116*w,.06,.24*w,.32*w,.084,snow,0,.4);
}
function cornice(p,x,y,z,w,d,f=1){
 box(p,x,y-.055*f,z,w+.04*f,.09*f,d+.04*f,ash,0,.37);
 box(p,x,y+.013*f,z,w+.11*f,.098*f,d+.11*f,ivory,0,.53);
 box(p,x,y+.087*f,z,w+.145*f,.046*f,d+.145*f,snow,0,.4);
}
function oct(p,y,r,h,c,k=0,ink=true,n=8){const o=cyl(p,0,y,0,r,r,h,c,n,k,ink);o.rotation.y=PI/n;return o}
function belt(p,y,r,h=.105,c=ivory,n=20){
 const a=cyl(p,0,y,0,r,r*.977,h,c,n,0,.52);a.rotation.y=PI/n;
}
function fin(p,x,y,z,h=.54,flag=false){
 let j=group(p,x,y,z);j.scale.setScalar(h);
 cyl(j,0,.41,0,.016,.038,.84,bronze,7,0,false);
 for(const [yy,r] of [[.08,.131],[.32,.093],[.68,.071]])orb(j,0,yy,0,r,r*1.17,r,gold,false,.32,8);
 cyl(j,0,.88,0,0,.073,.33,shine,7,0,.38,.18);
 if(flag){polygon(j,[[.016,.86],[.35,.8],[.66,.87],[.49,.716],[.68,.593],[.36,.55],[.016,.6]],0,.018,gold,0,.48,.17)}
}
// Curved metal and slate roofs are made of horizontal frustums with hand-ruled ribs.
function roof(p,y,r,h,profile,colors,n=16,ribs=8,k=5){
 const a=group(p,0,y,0);
 for(let i=1;i<profile.length;i++){
  let [y0,w0]=profile[i-1],[y1,w1]=profile[i];
  cyl(a,0,(y0+y1)*h*.5,0,w1*r,w0*r,(y1-y0)*h,colors[(i-1)%colors.length],n,k,i===1?.45:false);
 }
 for(let i=0;i<ribs;i++){const b=i*TAU/ribs;
  line(a,profile.map(([yy,w])=>[sin(b)*w*r*1.012,yy*h,cos(b)*w*r*1.012]),k===5?'#263e62':'#34565a',.78);
 }
 return a;
}
function cone(p,y,r,h,c=slate,ornate=0){
 const profile=[[0,1],[.042,.981],[.095,.875],[.29,.655],[.65,.286],[1,.024]];
 const a=roof(p,y,r,h,profile,[tile,denim,c,c,c],20,10);
 belt(a,.013,r*1.011,.06,bone);
 for(const [yy,w] of [[.095,.875],[.29,.655],[.65,.286]])hoop(a,0,yy*h,0,w*r,.013,ornate?gold:denim,true);
 if(ornate){
  for(let i=0;i<12;i++)for(const s of pair){
   const path=[];
   for(let j=0;j<=20;j++){
    const t=.095+j*.040;
    let [v,b]=profile.find((q,l)=>l>0&&q[0]>=t),[u,d]=profile[profile.findIndex(q=>q[0]===v)-1],rad=r*lerp(d,b,(t-u)/(v-u))*1.009;
    const phi=i*TAU/12+s*t*3.5;
    path.push([sin(phi)*rad,t*h,cos(phi)*rad]);
   }
   line(a,path,'#e7deb9',.62);
  }
 }
 fin(a,0,h-.035,0,max(.28,r*.91));
}
function dome(p,y,r,h,c=jade){
 const profile=[[0,1],[.07,1.02],[.14,.9],[.25,.8],[.56,.71],[.72,.61],[.89,.42],[1,.25]];
 const a=roof(p,y,r,h,profile,[petrol,sea,c,c,c,sea,sea],16,8,4);
 belt(a,0,r*1.045,.066,gold,16);
 radial(a,8,0,0,j=>{
  for(let i=1;i<profile.length;i++){
    const [v,b]=profile[i],[u,d]=profile[i-1];
    rod(j,[0,u*h,d*r*1.005],[0,v*h,b*r*1.005],.012,gold);
  }
 });
}
function lantern(p,y,r,h,n=8){
 const a=group(p,0,y,0);
 oct(a,h/2,r,h,peach,0,.56,n);belt(a,.043,r*1.19,.087,ivory,n);belt(a,h-.036,r*1.13,.092,snow,n);
 radial(a,n,r*cos(PI/n),.12*h,j=>pane(j,0,.015,.005,r*.348,h*.61,0,.94,deep));
}
function mansard(p,x,z,y,w,d,h,wt,dt,c=slate){
 let k=group(p,x,y,z);
 const points=[[-1,1],[1,1],[1,-1],[-1,-1]],pts=[],idx=[];
 for(const [a,b] of points)pts.push(a*w/2,0,b*d/2);
 for(const [a,b] of points)pts.push(a*wt/2,h,b*dt/2);
 for(let i=0;i<4;i++){const t=(i+1)%4;idx.push(i,t,i+4,t,t+4,i+4)}
 idx.push(4,5,6,6,7,4,1,0,2,2,0,3);
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pts,3));g.setIndex(idx);
 const geo=g.toNonIndexed();geo.computeVertexNormals();mesh(k,geo,c,5,true);
 for(const [a,b] of points)rod(k,[a*w/2,0,b*d/2],[a*wt/2,h,b*dt/2],.024,denim);
 box(k,0,h,0,wt+.05,.046,dt+.05,tile,0,.55);return k;
}
function dormer(p,x,y,z,w=.43){
 const a=group(p,x,y,z);
 box(a,0,.18,-.12,w,.39,.35,pink2,3,.45);
 polygon(a,[[-w*.66,.34],[0,.37+w*.52],[w*.66,.34]],-.3,.37,bone,0,.48);
 pane(a,0,.045,.067,w*.53,.36,1,1,deep);
 for(const s of pair)rod(a,[0,.37+w*.52,.09],[s*w*.66,.34,.09],.033,snow,true);
 fin(a,0,.34+w*.52,.05,.22);
}
function drum(p,x,z,y,r,h,tint=pink){
 let a=group(p,x,y,z);
 cyl(a,0,h*.5,0,r*.974,r,h,tint,20,3,.56);
 cyl(a,0,.18,0,r*1.033,r*1.105,.36,bone,20,3,.53);
 for(const [frac,rad,th] of [[.143,1.057,.075],[.46,1.024,.084],[.745,1.01,.066],[.825,1.14,.123],[.969,1.097,.084]])belt(a,h*frac,r*rad,th,ivory);
 cyl(a,0,h*.901,0,r*1.038,r*1.05,h*.142,pink2,20,3,.42);
 radial(a,16,r*1.016,h*.77,j=>box(j,0,0,0,r*.174,.19,.116,bone,0,.36));
 radial(a,8,r*.975,h*.494,j=>pane(j,0,.033,.008,r*.268,h*.17,0,.76,deep));
 radial(a,12,r*1.021,h*.849,j=>arch(j,0,0,-.002,r*.141,h*.092,.024,sepia,false,.76),PI/12);
 return a;
}
