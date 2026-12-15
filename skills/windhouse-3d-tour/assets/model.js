const T=THREE,$=id=>document.getElementById(id),canvas=$('world');
const [W,D]=cfg.size, H=cfg.ceiling, diag=Math.hypot(W,D), collisions=cfg.blocks
let seed=cfg.seed;function rng(){seed=(Math.imul(1664525,seed)+1013904223)>>>0;return seed/4294967296}
const scene=new T.Scene(), main=new T.Group(), shell=new T.Group(), ceiling=new T.Group(), deco=new T.Group();
scene.add(main,shell,ceiling,deco)
function group(p,x=0,y=0,z=0,a=0){let g=new T.Group();g.position.set(x,y,z);g.rotation.y=a;(p||main).add(g);return g}
const colorMap={wood:'#b77746',oak:'#dca66c',walnut:'#704431',brass:'#be8846',cream:'#fff0cc',sage:'#82987e',terra:'#b65537',light:'#ffde8d',fire:'#ff8d30',plaster:'#ffefcf',panel:'#91a388',caramel:'#925636',bread:'#f7ca7e',teak:'#995936',sky:'#93cfdb'}
Object.assign(colorMap,cfg.palette)
const meshMat=new T.MeshBasicMaterial(),geos=new Map()
function cached(key,b){if(!geos.has(key))geos.set(key,b());return geos.get(key)}
function put(p,x,y,z,geo,m,sx=1,sy=1,sz=1){
 const v=new T.Mesh(geo,meshMat);v.position.set(x,y,z);v.scale.set(sx,sy,sz);v.userData.paint=m;(p||main).add(v);return v
}
function box(p,x,y,z,w,h,d,m,r=0){
 let geo=cached('b',()=>new T.BoxGeometry());
 if(r>.09&&Math.min(w,h,d)>.25){
  r=Math.min(r,w*.498,h*.498,d*.498)
  geo=cached([w,h,d,r].join(','),()=>{
   const n=r>2.6?5:3,g=new T.BoxGeometry(w,h,d,n,n,n),v=g.attributes.position,norm=g.attributes.normal;
   for(let i=0;i<v.count;i++){
    let a=new T.Vector3().fromBufferAttribute(v,i),b=new T.Vector3(),f=new T.Vector3();
    for(let [k,s] of [['x',w],['y',h],['z',d]]){
     b[k]=Math.sign(a[k])*(s*.5-r);
     f[k]=Math.sign(a[k])*Math.max(0,(Math.abs(a[k])/s-.5/n)*2*n/(n-1))
    }
    f.normalize();b.addScaledVector(f,r);v.setXYZ(i,b.x,b.y,b.z);norm.setXYZ(i,f.x,f.y,f.z)
   }return g
  });return put(p,x,y,z,geo,m)
 }
 return put(p,x,y,z,geo,m,w,h,d)
}
function cyl(p,x,y,z,t,b,h,m,n=16){
 let r=Math.max(.001,t,b),a=t/r,c=b/r;return put(p,x,y,z,cached('c'+[a,c,n],()=>new T.CylinderGeometry(a,c,1,n)),m,r,h,r)
}
function ball(p,x,y,z,a,b,c,m){let n=Math.max(a,b,c)>7?16:10;return put(p,x,y,z,cached('s'+n,()=>new T.SphereGeometry(1,n,n/2+1)),m,a,b,c)}
function rod(p,a,b,r,m){let d=new T.Vector3(...b).sub(new T.Vector3(...a)),g=cyl(p,(a[0]+b[0])/2,(a[1]+b[1])/2,(a[2]+b[2])/2,r,r,d.length(),m,8);g.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),d.normalize());return g}
function torus(p,x,y,z,r,t,m){let g=put(p,x,y,z,cached('t'+[r,t],()=>new T.TorusGeometry(r,t,6,r<5?16:28)),m);g.rotation.x=Math.PI/2;return g}
function plant(p,x,y,z,h){
 const g=group(p,x,y,z,rng()*6.2),b=h*.28,r=h*.144,m=['#ab583f','#d7844d','#fbdbab','#628c7c'][Math.floor(rng()*4)]
 cyl(g,0,b/2,0,r,r*.7,b,m);cyl(g,0,b*.9,0,r*1.09,r*1.06,b*.17,m);cyl(g,0,b+.02,0,r*.92,r*.92,.18,'#593d27')
 for(let i=0;i<(h<25?9:16);i++){
  let a=i*2.4,t=i/16,L=h*(.18+rng()*.08),e=h*(.12+t*.20)*(.52+rng()*.48),dy=h*(.8-t*.48);
  let q=group(g,0,0,0,a);rod(q,[0,b*.7,0],[e*.8,dy,0],Math.max(.16,h*.008),'#56692e')
  let leaf=ball(q,e,dy,0,L*.23,L*.72,L*.33,['#365e3d','#759536','#89aa43','#4c7937','#abc04d'][i%5]);leaf.rotation.z=-.54-t*1.42;leaf.rotation.y=rng()*.65;
 }
 return g
}
function books(p,x,y,z,w,h,d){
 let g=group(p,x,y,z),u=-w/2;
 while(u<w/2-1.5){
 let a=Math.min(w/2-u,h*(.14+rng()*.23)),b=h*(.62+.36*rng()),q=d*(.83+.17*rng()),c=['#bf6539','#748e88','#92453b','#d2a658','#39545c','#628362','#bc8150','#e7cba4'][Math.floor(rng()*8)];
 box(g,u+a/2,y*0+b/2,0,a*.98,b,q,c);
 if(rng()>.28)box(g,u+a/2,b*.72,q/2,a*.85,b*.045,.2,'#f6d799');u+=a+.12
 }return g
}
function mug(p,x,y,z,c='cream'){
 let g=group(p,x,y,z,rng()*1.5-.75);cyl(g,0,2.7,0,2.9,2.35,5.4,c);cyl(g,0,5.42,0,2.46,2.5,.035,'#582e1e');torus(g,0,5.4,0,2.72,.24,c);torus(g,3.02,3,0,1.66,.52,c).rotation.x=0;return g
}
const V=(x,y,z)=>new T.Vector3(x,y,z)
function bake(parts,volume){
 parts.updateMatrixWorld(true);let nv=0,ni=0;
 parts.traverse(m=>{if(m.isMesh){nv+=m.geometry.attributes.position.count;ni+=m.geometry.index?.count||m.geometry.attributes.position.count}})
 let ps=new Float32Array(nv*3),ns=new Float32Array(nv*3),cs=new Float32Array(nv*4),ind=new Uint32Array(ni),n=0,k=0;
 const normal=new T.Matrix3(),v=V(),col=new T.Color(),bounds=new T.Box3();
 parts.traverse(m=>{
  if(!m.isMesh)return
  let geo=m.geometry,p=geo.attributes.position,no=geo.attributes.normal,mat=m.userData.paint||'cream',code=colorMap[mat]||mat;
  let kind=m.userData.mode??(['wood','walnut','oak','teak','caramel'].includes(mat)?1:mat==='brass'?2:mat==='light'?3:mat==='fire'?4:mat==='plaster'?5:0);
  col.set(code).convertLinearToSRGB();let jitter=1+(rng()-.5)*.042;normal.getNormalMatrix(m.matrixWorld);
  bounds.makeEmpty()
  for(let i=0;i<p.count;i++){
   let j=n+i;v.fromBufferAttribute(p,i).applyMatrix4(m.matrixWorld);v.toArray(ps,j*3);bounds.expandByPoint(v);
   v.fromBufferAttribute(no,i).applyNormalMatrix(normal).toArray(ns,j*3);
   cs[j*4]=col.r*jitter;cs[j*4+1]=col.g*jitter;cs[j*4+2]=col.b*jitter;cs[j*4+3]=kind
  }
  if(volume&&kind!==3&&kind!==4)occlude(bounds);
  if(geo.index)for(let i=0;i<geo.index.count;i++)ind[k++]=n+geo.index.array[i];else for(let i=0;i<p.count;i++)ind[k++]=n+i;
  n+=p.count;
 })
 let g=new T.BufferGeometry();for(let [id,data,size] of [['position',ps,3],['normal',ns,3],['tone',cs,4]])g.setAttribute(id,new T.BufferAttribute(data,size))
 g.setIndex(new T.BufferAttribute(ind,1));parts.clear();let mesh=new T.Mesh(g,paintMat);parts.add(mesh);return mesh
}
const pitch=Math.max(4,Math.ceil(Math.max(W,D)/350)),vx=Math.ceil(W/pitch)+2,vy=Math.ceil((H+8)/pitch)+2,vz=Math.ceil(D/pitch)+2,vol=new Uint8Array(vx*vy*vz);
function occlude({min:a,max:b}){
 let f=Math.floor,X=f(a.x/pitch),Y=Math.max(0,f((a.y+6)/pitch)),Z=f(a.z/pitch),A=f(b.x/pitch),B=Math.min(vy-1,f((b.y+6)/pitch)),C=f(b.z/pitch);
 if(A-X+C-Z+B-Y<3||X<0||A>=vx||Z<0||C>=vz)return;
 for(let z=Z;z<=C;z++)for(let y=Y;y<=B;y++){
  let i=(z*vy+y)*vx;vol.fill(255,i+X,i+A+1)
 }
}
