// Three small scenes revealed by lifting the façade. Dimensions are in castle space.
{
  const PI=Math.PI, TAU=2*PI, C=Math.cos, S=Math.sin;
  const cream='#fff0c8', white='#fff8e5', bone='#e6be8c', gilt='#dda142', bright='#ffe197',
        bronze='#9e622f', sepia='#59353a', rose='#aa3750', plush='#782d43', walnut='#855139',
        oak='#b58154', pine='#306962', sea='#509c94', blue='#3e658b', sky='#9cd5d4', night='#21365d';
  const xyz=(obj,x,y,z)=>{obj.position.set(x,y,z);return obj};
  const bead=(p,x,y,z,r,c=bright,g=0)=>orb(p,x,y,z,r,r,r,c,false,g,7);
  function poly(p,pts,z,c,d=.012,edge=false,lum=0){
    const path=new THREE.Shape(pts.map(([x,y])=>new THREE.Vector2(x,y)));
    path.closePath();
    return xyz(mesh(p,new THREE.ExtrudeGeometry(path,{depth:d,bevelEnabled:false,steps:1}),c,0,edge,lum),0,0,z);
  }
  function ground(p,pts,y,c,d=.012,edge=false){
    const f=poly(p,pts.map(([x,z])=>[x,-z]),0,c,d,edge);
    f.rotation.x=-PI/2; f.position.y=y; return f;
  }
  const rays=(x,y,n,r,s,offset=0)=>Array.from({length:2*n},(_,i)=>[x+(i%2?s:r)*S(i*PI/n+offset),y+(i%2?s:r)*C(i*PI/n+offset)]);
  function ring(p,x,y,z,r,t,color,tilt=0,yaw=0){
    const m=xyz(mesh(p,new THREE.TorusGeometry(r,t,5,32),color,0,false),x,y,z);
    m.rotation.set(tilt,yaw,0); return m;
  }
  function arch(p,x,y,z,w,h,c,d=.025,glow=0){
    const r=w/2,t=y+h-r;
    return poly(p,[[x-r,y],[x+r,y],...Array.from({length:15},(_,i)=>[x+r*C(PI*i/14),t+r*S(PI*i/14)])],z,c,d,false,glow);
  }
  function glass(p,x,y,z,w,h,tint){
    const r=w/2, a=y+h-r;
    arch(p,x,y-.036,z,w+.14,h+.13,cream);
    arch(p,x,y-.008,z+.026,w+.068,h+.065,gilt);
    arch(p,x,y,z+.054,w,h,night);
    arch(p,x,y+.035,z+.08,w-.054,h-.064,tint,.018,.35);
    const f=z+.107;
    for(const side of [-1,1]){
      const X=x+side*r*.39;
      box(p,X,(a+y)/2,f,.024,a-y,.02,night,0,false);
      for(let k=0;k<3;k++){
        const Y=y+.04+(k+.5)*(a-y-.06)/3, H=(a-y-.06)/6;
        poly(p,[[X,Y-H],[X+r*.31,Y],[X,Y+H],[X-r*.31,Y]],f+.012,
             k===1?bright:side===1?'#ed9977':sea,.008,false,.5);
      }
    }
    box(p,x,a,f,w,.038,.026,night,0,false);
    box(p,x,a+.006,f+.019,w-.02,.014,.01,bright,0,false);
    poly(p,rays(x,a+r*.38,8,r*.55,r*.24),f+.012,bright,.014,false,.7);
    bead(p,x,a+r*.38,f+.027,.041,rose,.15);
    box(p,x,y-.02,z+.073,w+.21,.062,.18,bone,0,false);
    box(p,x,y+.019,z+.08,w+.24,.028,.2,cream,0,false);
  }
  function shell(p,x,y0,y1,z0,z1,wall,trim){
    const height=y1-y0;
    box(p,0,y0+height/2,z0+.046,2*x,height,.092,wall,1,true);
    for(const sign of [-1,1]){
      box(p,sign*(x-.05),y0+height/2,z0+.5,.10,height,1,wall,1,true);
      for(const [yy,t,c] of [[y0+.17,.085,trim],[y1-.06,.096,trim],[y1-.134,.036,gilt]]){
        box(p,sign*(x-.08),yy,z0+.51,.15,t,1.018,c,0,false);
      }
      box(p,sign*(x-.064),y0+height/2,z0+1.006,.109,height,.046,cream,0,false);
    }
    for(const [yy,t,c] of [[y0+.17,.085,trim],[y1-.058,.112,trim],[y1-.143,.041,gilt]]){
      box(p,0,yy,z0+.118,2*x-.18,t,.104,c,0,false);
    }
    box(p,0,y0+.058,z1-.054,2*x,.116,.105,trim,0,true);
    box(p,0,y0+.116,z1-.054,2*x,.018,.108,gilt,0,false);
    box(p,0,y0+.021,z1-.053,2*x,.018,.106,bronze,0,false);
  }
  function column(p,x,z,y,h,r){
    cyl(p,x,y+h*.48,z,r*.72,r,h*.76,cream,12,0,true);
    for(let j=0;j<10;j++){
      const a=TAU*j/10;
      line(p,[[x+r*.994*S(a),y+h*.135,z+r*.994*C(a)],[x+r*.743*S(a),y+h*.844,z+r*.743*C(a)]],bronze,.49);
    }
    for(const [a,b,t,u,c] of [[0,.072,1.48,1.48,bone],[.072,.024,1.25,1.38,gilt],[.096,.034,1,1.29,cream],[.826,.025,.93,.87,gilt],[.851,.062,1.42,.9,bone],[.913,.03,1.48,1.31,gilt],[.943,.057,1.55,1.55,cream]]){
      cyl(p,x,y+h*(a+b/2),z,r*t,r*u,h*b,c,10,0,false);
    }
  }

  // Marble ballroom, sunrise glass and a sweeping staircase to the gallery.
  shell(hall,2.22,.02,2.65,-1.68,1.64,'#efa895',cream);
  box(hall,0,.073,-.075,4.42,.106,3.218,bone,3,true);
  for(let j=0;j<8;j++)for(let i=0;i<11;i++)
    box(hall,(i-5)*.397,.132,(j-3.5)*.389-.031,.396,.012,.388,(i+j)%2?'#6e8992':white,0,false);
  for(let k=0;k<3;k++){
    const r=[.80,.739,.69][k];
    cyl(hall,.25,.142+.006*k,.43,r,r,.007,[gilt,cream,blue][k],40,0,false);
  }
  ground(hall,rays(.25,.43,12,.66,.24),.16,bright,.006);
  ground(hall,rays(.25,.43,6,.443,.175,.263),.168,'#e78d59',.006);
  cyl(hall,.25,.177,.43,.142,.142,.009,cream,24,0,false);
  for(const side of [-1,1]) {
    const x=1.955*side;
    column(hall,x,1.19,.139,2.51,.123);
    column(hall,x,-1.32,.139,2.51,.12);
    box(hall,x,2.584,.10,.466,.128,2.955,cream,0,true);
    box(hall,x,2.508,.10,.44,.028,2.93,gilt,0,false);
  }
  glass(hall,-.98,.49,-1.58,.66,1.67,'#83b9cd');
  glass(hall,.295,.384,-1.58,1.08,1.985,sky);
  glass(hall,1.393,.49,-1.58,.636,1.67,'#83b9cd');
  for(const x of [-.377,.99])column(hall,x,-1.39,.14,2.49,.069);
  // Annular stone treads, carpet and curved brass balustrade.
  {
    const cx=-.83,cz=-.032,n=24,start=.32,end=-PI-.145,angle=i=>start+(end-start)*i/n,alt=i=>i===n?2.77:.14+i*2.483/(n-1);
    const at=(a,r)=>[cx+r*S(a),cz+r*C(a)];
    const rim=(i,r,y)=>{const [x,z]=at(angle(i),r);return [x,y,z]};
    const sector=(i,l,h)=>[at(angle(i),l),at(angle(i),h),at(angle(i+1),h),at(angle(i+1),l)];
    for(let i=0;i<n;i++){
      const top=alt(i+1),floor=i===n-1?salon:hall,bottom=i===n-1?2.65:Math.max(.14,top-.185);
      ground(floor,sector(i,.572,1.23),bottom,cream,top-bottom,true);
      ground(floor,sector(i,.677,1.127),top+.002,rose,.012);
      rod(floor,rim(i,.676,top+.009),rim(i,1.128,top+.009),.012,gilt);
      rod(floor,rim(i,.691,top-.038),rim(i,1.115,top-.038),.052,plush);
      for(const r of [.584,1.211]){
        const y=alt(i+1),p=rim(i,r,y),q=rim(i,r,y+.332),endPt=rim(i+1,r,Math.min(alt(n),alt(i+2))+.332);
        const width=i%3===0?.023:.016;
        if(y<2.65)rod(hall,p,rim(i,r,Math.min(q[1],2.65)),width,bronze);
        if(q[1]>2.65)rod(salon,rim(i,r,Math.max(y,2.65)),q,width,bronze);
        if(q[1]<2.65 && endPt[1]>2.65){
          const fraction=(2.65-q[1])/(endPt[1]-q[1]);
          rod(hall,q,rim(i+fraction-.16,r,2.624),.023,gilt);
          rod(salon,rim(i+fraction+.16,r,2.676),endPt,.023,gilt);
        }else rod(q[1]>2.65?salon:hall,q,endPt,.023,gilt);
        if(i%3===0)bead(q[1]>2.65?salon:hall,...q,.037,bright);
      }
    }
    for(const r of [.584,1.211]) {
      const [x,z]=at(start,r);
      cyl(hall,x,.381,z,.048,.064,.48,bone,8,0,false);
      bead(hall,x,.665,z,.073,bright,.36);
    }
  }
  // Seven branches of cut glass.
  {
    const L=group(hall,.295,2.64,.23);
    cyl(L,0,-.045,0,.216,.085,.083,gilt,12,0,false);
    rod(L,[0,-.064,0],[0,-.881,0],.019,bronze);
    orb(L,0,-.48,0,.104,.188,.104,bright,false,.75,9);
    cyl(L,0,-.754,0,.219,.081,.118,gilt,12,0,false);
    ring(L,0,-.655,0,.406,.021,gilt,PI/2);
    for(let i=0;i<7;i++){
      const a=i*TAU/7,x=C(a),z=S(a);
      rod(L,[x*.059,-.27,z*.059],[x*.387,-.651,z*.387],.011,bright);
      rod(L,[x*.124,-.75,z*.124],[x*.472,-.634,z*.472],.024,gilt);
      cyl(L,x*.472,-.602,z*.472,.069,.037,.068,bright,8,0,false);
      cyl(L,x*.472,-.52,z*.472,.026,.031,.123,cream,8,0,false);
      orb(L,x*.472,-.419,z*.472,.039,.075,.039,'#ffdc7f',false,1.3,6);
      orb(L,x*.35,-.766,z*.35,.043,.113,.043,'#bce6ec',false,.56,6);
    }
    orb(L,0,-.892,0,.081,.159,.081,white,false,1,8);
  }

  // Reading room. The notch is the upper landing of the staircase below.
  shell(salon,2.22,2.65,4.85,-1.62,1.55,plush,oak);
  box(salon,0,2.71,.505,4.433,.12,1.879,walnut,2,true);
  box(salon,.787,2.71,-1.022,2.848,.12,1.178,walnut,2,true);
  for(let i=0;i<8;i++) {
    const x=-2.096+i*.207;
    rod(salon,[x,2.77,-.425],[x,3.115,-.425],.018,bronze);
    if(i%2===0)bead(salon,x,3.11,-.425,.03,bright);
  }
  rod(salon,[-2.113,3.12,-.425],[-.642,3.12,-.425],.03,gilt);
  glass(salon,.05,3.18,-1.518,.905,1.423,'#9fd3be');
  const books=['#33635c','#db9c59','#853654','#839aa8','#c64b42','#617a87','#dfc390','#528177'];
  for(const s of [-1,1]){
    const X=1.343*s,base= s===-1?3.25:2.78,H=4.639-base,rows=s===-1?4:5;
    box(salon,X,base+H/2,-1.465,1.285,H,.082,sepia,2,false);
    for(let j=0;j<=rows;j++){
      const y=base+j*H/rows;
      box(salon,X,y,-1.33,1.295,.045,.38,j===rows?gilt:oak,2,false);
      if(j===rows)break;
      for(let i=0;i<12;i++) {
        const h=(H/rows-.058)*(.675+.32*((i*11+j*7)%13)/12);
        const x=X-.523+i*.095;
        const c=books[(j*3+i*5+(i+j)%3+(s+1))%books.length];
        box(salon,x,y+.024+h/2,-1.291,.089,h,.228,c,0,false);
        if((i+2*j)%3!==0)box(salon,x,y+.017+h*.8,-1.174,.079,.023,.008,bright,0,false);
      }
    }
    for(const side of [-1,1]){
      box(salon,X+side*.611,base+H*.5,-1.30,.076,H,.35,walnut,2,true);
      box(salon,X+side*.611,base+H*.5,-1.117,.028,H,.022,gilt,0,false);
    }
    box(salon,X,4.696,-1.334,1.388,.081,.461,walnut,2,true);
    column(salon,s*2.045,1.22,2.772,2.078,.089);
  }
  // Woven rug, carved writing table and velvet wing chair.
  for(let i=0;i<3;i++)box(salon,.098,2.777+i*.009,.393,2.97-i*.135,.011,1.78-i*.122,[plush,bright,rose][i],0,false);
  for(const side of [-1,1])for(let i=0;i<17;i++){
    const x=-1.26+i*.17;
    line(salon,[[x,2.78,.393+.884*side],[x+.015,2.78,.393+.951*side]],cream,.85);
  }
  for(let i=0;i<9;i++)ground(salon,rays(-1.02+i*.279,1.029,4,.093,.033),2.803,bright,.009);
  {
    const chair=group(salon,-.284,2.8,-.342);chair.rotation.y=.357;
    for(const sx of [-1,1])for(const sz of [-1,1]){
      rod(chair,[sx*.234,0,sz*.174],[sx*.2,.28,sz*.146],.032,walnut);
    }
    box(chair,0,.304,0,.537,.137,.481,pine,1,true);
    arch(chair,0,.296,-.257,.641,.838,gilt,.075);
    arch(chair,0,.304,-.172,.54,.759,pine,.064);
    for(let i=0;i<3;i++)for(let j=0;j<2;j++)bead(chair,(j-.5)*.188,.57+.15*i,-.1,.018,bright);
    for(const s of [-1,1]){
      box(chair,s*.25,.516,-.005,.089,.08,.505,pine,0,true);
      rod(chair,[s*.25,.327,.171],[s*.25,.5,.171],.025,bronze);
    }
    bead(chair,0,1.143,-.217,.053,bright);
  }
  {
    const desk=group(salon,.162,2.803,.31);
    for(const side of [-1,1]){
      for(const z of [-.248,.248]) {
        cyl(desk,side*.652,.245,z,.057,.028,.49,walnut,8,2,false);
        bead(desk,side*.652,.065,z,.048,gilt);
      }
      box(desk,side*.397,.425,0,.733,.18,.56,walnut,2,true);
      box(desk,side*.397,.425,.289,.651,.129,.025,oak,2,false);
      bead(desk,side*.397,.425,.319,.037,bright);
    }
    box(desk,0,.563,0,1.665,.101,.747,walnut,2,true);
    box(desk,0,.57,.378,1.661,.025,.011,gilt,0,false);
    box(desk,0,.619,0,1.021,.011,.598,pine,0,false);
    for(const s of [-1,1]){
      box(desk,s*.153,.661,.025,.306,.046,.396,white,0,true).rotation.z=-s*.137;
      for(let k=0;k<4;k++)line(desk,[[s*.054,.701,k*.062-.061],[s*.247,.676,k*.062-.061]],sepia,.61);
    }
    cyl(desk,.488,.679,.108,.049,.074,.125,night,8,0,true);
    rod(desk,[.488,.688,.108],[.722,1.132,.08],.012,bright);
    orb(desk,.661,1.017,.09,.057,.175,.028,cream,false,0,7).rotation.z=-.467;
    cyl(desk,-.623,.773,.039,.03,.047,.302,gilt,8,0,false);
    cyl(desk,-.623,.641,.039,.105,.115,.043,bronze,12,0,false);
    cyl(desk,-.623,1.012,.039,.068,.171,.237,bright,10,0,true,.8);
    bead(desk,-.623,1.151,.039,.041,gilt);
  }
  // Cartographer's globe and a pile of folios.
  {
    const g=group(salon,1.481,2.773,.273);
    cyl(g,0,.051,0,.192,.251,.093,oak,12,2,true);
    cyl(g,0,.213,0,.066,.089,.294,gilt,10,0,false);
    orb(g,0,.716,0,.34,.34,.34,blue,false,.08,15);
    for(const [a,b,r] of [[.43,.37,.118],[-.47,.12,.144],[-.26,-.414,.087],[1.298,-.234,.112]]){
      const q=group(g,0,.716,0);q.rotation.order='YXZ';q.rotation.y=a;q.rotation.x=-b;
      orb(q,0,0,.305,r,r*.91,.051,'#9dbc8b',false,0,8);
    }
    ring(g,0,.716,0,.395,.026,gilt,0,.56);
    ring(g,0,.716,0,.345,.011,bright,1.83);
    bead(g,0,1.139,0,.05,gilt);
    for(let k=0;k<4;k++){
      const f=group(salon,-1.52,2.815+k*.091,.47); f.rotation.y=.18*k-.26;
      box(f,0,0,0,.571,.088,.403,[rose,pine,blue,walnut][k],0,true);
      box(f,0,.001,.009,.526,.053,.396,cream,0,false);
    }
  }

  // The uppermost chamber is a blue and gilt clockwork observatory.
  shell(loft,1.65,4.85,6.45,-1.38,1.22,night,blue);
  box(loft,0,4.909,-.106,3.282,.118,2.54,oak,2,true);
  box(loft,0,6.40,-.079,3.297,.086,2.592,night,0,true);
  box(loft,0,6.412,1.215,3.288,.03,.008,gilt,0,false);
  for(const sign of [-1,1]){
    column(loft,sign*1.504,.91,4.97,1.387,.075);
  }
  for(let i=0;i<37;i++){
    const x=-1.41+2.806*((i*19)%37)/37,y=5.14+1.1*((i*23)%41)/41;
    const r=i%5===0?.071:.025;
    poly(loft,rays(x,y,4,r,r*.266),-1.269,bright,.01,false,.69);
  }
  const constell=[[-1.325,5.697],[-1.123,6.114],[-.776,5.98],[-.426,6.156],[-.25,5.834],[.02,5.746],[.376,6.143],[.768,6.063],[1.049,5.711],[1.367,5.901]];
  line(loft,constell.map(([x,y])=>[x,y,-1.246]),'#fff7d3',.82);
  for(const [x,y] of constell)bead(loft,x,y,-1.248,.032,cream,.89);
  // Orbiting planets around the brass sun.
  {
    const g=group(loft,-.676,4.97,.019);
    cyl(g,0,.055,0,.293,.354,.105,walnut,14,2,true);
    cyl(g,0,.12,0,.254,.291,.034,gilt,14,0,false);
    cyl(g,0,.323,0,.073,.131,.374,bronze,12,0,true);
    rod(g,[0,.465,0],[0,1.156,0],.029,gilt);
    bead(g,0,.83,0,.191,'#f3b143',.77);
    ring(g,0,.819,0,.531,.019,bright,.253,.43);
    ring(g,0,.825,0,.455,.016,gilt,-.435,-.626);
    ring(g,0,.82,0,.574,.014,gilt,PI/2);
    for(const [a,h,r,c] of [[.47,.917,.112,sea],[2.39,.735,.091,'#df8063'],[-1.564,.618,.077,cream],[3.69,.971,.065,sky]]){
      const x=.527*C(a),z=.527*S(a);
      rod(g,[0,.81,0],[x,h,z],.013,bright);
      bead(g,x,h,z,r,c,.1);
    }
  }
  {
    const g=group(loft,.628,4.979,.246);
    for(let i=0;i<3;i++){
      let a=TAU*i/3-.19;
      rod(g,[.411*S(a),0,.411*C(a)],[0,.728,0],.039,walnut);
      rod(g,[.238*S(a),.31,.238*C(a)],[0,.323,0],.013,gilt);
    }
    bead(g,0,.723,0,.136,gilt);
    const tube=group(g,0,.808,0);
    tube.rotation.order='YXZ'; tube.rotation.y=.986;tube.rotation.x=1.074;
    cyl(tube,0,0,0,.135,.081,.858,gilt,14,0,true);
    cyl(tube,0,.401,0,.155,.152,.173,blue,14,0,true);
    cyl(tube,0,.51,0,.177,.177,.057,bright,14,0,true);
    cyl(tube,0,.547,0,.132,.132,.018,sky,14,0,false,.48);
    cyl(tube,0,-.457,0,.082,.052,.182,sepia,12,0,true);
    cyl(tube,0,-.558,0,.079,.079,.062,bronze,12,0,true);
  }
}
