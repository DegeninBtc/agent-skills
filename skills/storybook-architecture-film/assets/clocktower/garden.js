// The moat, terrace, boat, parterres, and tiny figures are one static layer.
{
  const g=garden, pi=Math.PI, tau=pi*2, {sin,cos,abs,pow,sqrt}=Math;
  let state=0xb0da23;
  const random=()=>((state=(Math.imul(1664525,state)+1013904223)>>>0)/4294967296);
  const range=(a,b)=>a+(b-a)*random(), pick=a=>a[Math.floor(random()*a.length)];
  const stone='#e4c7a2', cap='#f5dfbc', rust='#b38d78', bronze='#5d5251', gilt='#edba59';
  const swatch=['#a6b86f','#8fab77','#aabe83','#97af83','#9bb981','#b5c884'];
  const petals=['#ed8589','#efa380','#f2c064','#fff1c2','#ce5a6a','#ffc3ac'];
  const rock=['#d2b89f','#c6b6a0','#d6c5af','#bcae9a','#decbab','#b5a492'];
  const ellipse=(x,y,z,rx,rz,n=32,start=0,end=tau)=>Array.from({length:n+1},(_,i)=>[x+rx*cos(start+(end-start)*i/n),y,z+rz*sin(start+(end-start)*i/n)]);
  const loop=a=>[...a,a[0]];
  function sheet(P,pts,tri,c,k=0,ink=false){
    const geo=new THREE.BufferGeometry();
    geo.setAttribute('position',new THREE.Float32BufferAttribute(pts.flat(),3));
    geo.setIndex(tri);
    geo.computeVertexNormals();
    return mesh(P,geo,c,k,ink);
  }
  // Rings run clockwise in plan. Each pair forms a ribbon, outer or lower first.
  function strip(P,out,inside,c,k=0){
    const n=out.length, tri=[];
    for(let i=0;i<n;i++){
      let j=(i+1)%n;
      tri.push(i,n+i,j,j,n+i,n+j);
    }
    return sheet(P,[...out,...inside],tri,c,k);
  }
  function fill(P,ctr,out,c,k=0){
    const tri=[];
    for(let i=0;i<out.length;i++)tri.push(out.length,(i+1)%out.length,i);
    return sheet(P,[...out,ctr],tri,c,k);
  }
  function patch(P,x,y,z,rx,rz,c,angle=0,n=13){
    let edge=[];
    for(let i=0;i<n;i++){
      let a=tau*i/n, d=range(.9,1.08), u=rx*cos(a)*d,v=rz*sin(a)*d;
      edge.push([x+u*cos(angle)-v*sin(angle),y,z+v*cos(angle)+u*sin(angle)]);
    }
    return fill(P,[x,y,z],edge,c,1);
  }
  const ico=[new THREE.IcosahedronGeometry(1,0),new THREE.IcosahedronGeometry(1,1)];
  function tuft(P,x,y,z,rx,ry,rz,c,ink=false,detail=0,k=1){
    let t=mesh(P,ico[detail],c,k,ink);
    t.position.set(x,y,z);t.scale.set(rx,ry,rz);t.rotation.set(range(-.17,.17),range(0,pi),range(-.16,.16));return t;
  }
  function wake(P,x,z,rx,rz,len=1,clr='#f8f4d9'){
    const a=range(-.25,.18);
    for(let i=0;i<2;i++) line(P,ellipse(x,-.627+random()*.003,z,rx,rz,13,a+pi*i,a+pi*(i+len)),clr,.83);
  }
  box(g,0,-.83,0,16,.38,16,'#99d4d2',6,true);
  const N=117, coast=[];
  for(let i=0;i<N;i++){
    let a=tau*i/N, d=1+.013*sin(4*a)+.008*cos(9*a)+.008*sin(15*a)+range(-.009,.009), x=6.87*d*cos(a),z=6.65*d*sin(a);
    if(z>3)z-=1.55*Math.exp(-x*x/2.65);
    coast.push([x,z]);
  }
  const ring=(s,y,j=0)=>coast.map(([x,z])=>{let f=s+range(-j,j);return [x*f,y,z*f]});
  const root=ring(1.028,-.73,.008), shelf=ring(1.005,-.27,.006), earth=ring(1.002,-.096), rim=ring(.999,-.055),bank=ring(.994,0);
  strip(g,root,shelf,'#bca990',3);
  strip(g,shelf,earth,'#d9bea0',3);
  strip(g,earth,rim,'#e8d6ae',3);
  strip(g,rim,bank,'#c5ca8a',1);
  fill(g,[0,0,0],bank,'#c9cf93',1);
  line(g,loop(rim),'#756a4b',.65);
  line(g,loop(earth),'#927254',.5);
  line(g,loop(shelf),'#927254',.38);
  for(let i=0;i<N;i++){
    let [x,z]=coast[i],f=range(1.014,1.04);
    if(abs(x)<.87&&z>4)continue;
    line(g,[rim[i],shelf[i],[x*f,-.61,z*f]],'#7f6d59',.42);
    if(i%2===0){
      const [x2,z2]=coast[(i+1)%N];
      line(g,[[x*1.013,-.417,z*1.013],[x2*1.013,-.417,z2*1.013]],'#8d7a66',.5);
    }
    for(let j=0;j<2;j++){
      let r=j===0?range(.15,.34):range(.056,.19),s=j===0?range(1.017,1.049):range(1.044,1.12);
      let X=x*s+range(-.1,.1), Z=z*s+range(-.1,.1),h=range(.6,1.24)*r;
      if(abs(X)<1.12&&Z>4.6)continue;
      const boulder=tuft(g,X,-.583,Z,r,h,r*range(.63,1.1),pick(rock),j===0&&random()<.39,0,3);
      boulder.rotation.z=range(-1,1);
      if(j===0||random()<.35)wake(g,X,Z,r*1.34,r*1.25,range(.38,.74));
    }
  }
  // Short brush marks catch the light on open water.
  for(let i=0;i<230;i++){
    let x=range(-7.61,7.61),z=range(-7.77,7.77);
    if(x*x+z*z<52)continue;
    let r=range(.044,.28), w=range(.015,.033), y=-.625;
    line(g,[[x-r,y,z],[x-r*.4,y,z+w],[x+r*.5,y,z+w*1.1],[x+r,y,z-w*.4]],pick(['#68b1b0','#fcf6d9','#fff9eb','#e9f6d9']),range(.4,.86));
  }
  const path=(dx,y,dz,n=144)=>{
    const sp=v=>Math.sign(v)*Math.pow(abs(v),.31);
    return Array.from({length:n},(_,i)=>{const a=tau*i/n;return [(5.4+dx)*sp(cos(a)),y,(3.5+dz)*sp(sin(a))]});
  };
  const curbs=[path(.285,.013,.285),path(.22,.015,.22),path(-.22,.015,-.22),path(-.285,.013,-.285)];
  strip(g,curbs[0],curbs[1],cap,3);
  strip(g,curbs[1],curbs[2],'#e6c9a6',3);
  strip(g,curbs[2],curbs[3],cap,3);
  for(let i=0;i<4;i++)line(g,loop(curbs[i]),i===0||i===3?'#866943':'#b28864',.55);
  for(let i=0;i<144;i+=2)line(g,[curbs[0][i],curbs[3][i]],'#a98c6a',.43);
  for(let i=0;i<108;i++){
    const a=range(0,tau),x=6.27*cos(a),z=5.94*sin(a);
    if(abs(x)<1.9&&z>0)continue;
    patch(g,x,range(.001,.005),z,range(.13,.43),range(.055,.32),pick(['#b6c787','#d8d69a','#bfd08e','#c1ca84']),a);
  }
  function lamp(P,x,y,z,h=.77){
    const t=group(P,x,y,z);
    t.scale.setScalar(h/.77);
    cyl(t,0,.041,0,.067,.094,.082,bronze,8,0,false);
    cyl(t,0,.138,0,.035,.054,.124,bronze,8,0,false);
    cyl(t,0,.35,0,.017,.026,.34,bronze,7,0,false);
    cyl(t,0,.49,0,.035,.035,.042,gilt,7,0,false);
    cyl(t,0,.55,0,.083,.034,.054,bronze,6,0,true);
    cyl(t,0,.642,0,.083,.065,.146,'#ffe2a0',6,0,true,1.2);
    cyl(t,0,.751,0,.026,.11,.076,bronze,6,0,true);
    orb(t,0,.807,0,.028,.04,.028,gilt,false,.08,6);
  }
  // Polychrome stone causeway, opening into a single vaulted arch.
  box(g,0,.007,4.075,1.83,.054,2.39,'#edd3ae',3,false);
  box(g,0,-.018,6.485,1.83,.105,2.83,'#efceab',3,true);
  const span=1.025, mid=6.522;
  for(let s of [-1,1]){
    const side=group(g);
    // Moulded voussoirs built as short stone wedges around the arch.
    const a=mid-span,b=mid+span;
    box(side,0,-.396,mid+s*1.21,1.78,.67,.39,'#cfac8c',3,true);
    for(let i=0;i<13;i++){
      let t=pi*i/13, v=pi*(i+1)/13, key=i===6;
      let p=(ang,r,h,x)=>[s*x,-.714+h*sin(ang),mid+r*cos(ang)];
      const p0=p(t,span,.591,.908),p1=p(v,span,.591,.908);
      const q0=p(t,span+.11,.697,.912),q1=p(v,span+.11,.697,.912);
      const face=(arr,c)=>{
        let idx=s<0?[0,1,2,0,2,3]:[0,2,1,0,3,2];
        sheet(side,arr,idx,c,3);
      };
      face([p0,q0,q1,p1],key?'#f9d69e':i%2?'#e4be98':'#f1d7b4');
      face([q0,[s*.905,-.041,q0[2]],[s*.905,-.041,q1[2]],q1],'#d6b393');
      line(side,[p0,q0,q1,p1,p0],'#815f53',.74);
      if(s===1)sheet(side,[p0,p1,[-.908,p1[1],p1[2]],[-.908,p0[1],p0[2]]],[0,2,1,0,3,2],'#ab8878',3);
    }
    box(g,s*.824,.05,5.39,.154,.054,5.02,cap,3,true);
    box(g,s*.705,.037,5.39,.032,.012,5.02,'#c28e7c',0,false);
    box(g,s*.835,.106,6.487,.132,.13,2.84,'#d7b496',3,true);
    box(g,s*.835,.30,6.487,.134,.067,2.84,cap,3,true);
    for(let i=0;i<=4;i++){
      let z=5.147+i*.665;
      box(g,s*.835,.206,z,.196,.34,.20,stone,3,true);
      box(g,s*.835,.394,z,.237,.058,.234,cap,3,true);
      if(i===0||i===4)lamp(g,s*.835,.419,z,.735);
      else orb(g,s*.835,.48,z,.067,.076,.067,'#e9bd82',true,0,7);
      if(i===4)continue;
      for(let j=1;j<5;j++)cyl(g,s*.835,.215,z+j*.136,.031,.043,.146,'#f5debb',7,0,false);
    }
    for(let j=0;j<2;j++){
      let z=j===0?mid-1.212:mid+1.212;
      cyl(g,s*.88,-.346,z,.124,.186,.62,'#d5b092',9,3,true);
      cyl(g,s*.88,-.089,z,.157,.146,.107,cap,9,3,true);
      wake(g,s*.88,z,.25,.237,.91);
    }
  }
  for(let i=0;i<19;i++){
    let z=2.932+.26*i;
    line(g,[[-.684,.041,z],[.684,.041,z]],'#b7977e',.53);
    for(let j=0;j<2;j++){
      let x=(i%2===0?-.456:-.223)+j*.56;
      line(g,[[x,.041,z],[x,.041,z+.26]],'#b7977e',.45);
    }
  }
  // A compass rose inset into the threshold.
  cyl(g,0,.043,3.91,.454,.454,.016,'#ce9071',32,0,false);
  cyl(g,0,.054,3.91,.408,.408,.012,'#f5e3b5',32,0,false);
  const compass=[];
  for(let i=0;i<16;i++){let a=i*tau/16,r=i%2===0?(i%4===0?.36:.277):.127;compass.push([r*cos(a),.065,3.91+r*sin(a)])}
  fill(g,[0,.065,3.91],compass,'#a56c62',0);
  line(g,loop(compass),'#955c51',.71);
  cyl(g,0,.071,3.91,.088,.088,.016,gilt,12,0,false);
  function roses(P,x,y,z,r=.25,n=12){
    tuft(P,x,y+.31*r,z,r,.58*r,r*.79,pick(swatch),false,1);
    const bright=pick(petals);
    for(let j=0;j<n;j++){
      const v=j/n,a=2.39996323*j,rr=r*sqrt(v);
      let X=x+rr*cos(a),Z=z+rr*.8*sin(a),Y=y+r*(.26+.56*sqrt(1-v)),d=range(.035,.072);
      tuft(P,X,Y,Z,d,d*.92,d,j%3===0?pick(petals):bright);
    }
  }
  function cypress(P,x,z,h=1.5){
    const q=group(P,x,.01,z);q.scale.setScalar(h/1.52);
    patch(q,0,.001,0,.28,.216,'#92aa6b');
    cyl(q,0,.24,0,.045,.069,.48,'#93704f',7,2,false);
    const shaft=tuft(q,0,.804,0,.205,.662,.19,pick(['#668e71','#7c9767','#7a9b74']),false,1);
    shaft.rotation.set(0,range(0,pi),0);
    for(let i=0;i<6;i++){
      const a=i*2.4,j=.127*(1-i*.093);
      let b=tuft(q,cos(a)*j,.572+i*.129,sin(a)*j,j*1.06,.304,j*1.06,pick(['#88a569','#a2b26c','#7b9a62','#8eb275']),false,1);
      b.rotation.z=-.119*cos(a);
    }
    line(q,[[-.044,.182,0],[-.122,.227,0],[-.218,.501,0],[-.179,.901,0],[-.061,1.284,0],[0,1.49,0],[.077,1.31,0],[.21,.725,0],[.234,.514,0],[.157,.292,0],[.063,.196,0]],'#485741',.53);
  }
  function tree(P,x,z,h=1.4,bloom=false){
    const q=group(P,x,.011,z);q.scale.setScalar(h/1.53);
    patch(q,0,0,0,.498,.348,'#a4b577');
    cyl(q,0,.38,0,.063,.079,.74,'#866449',8,2,true);
    const set=bloom?['#d77c7b','#e99a94','#f8bcad','#fcb5bb','#ffdaaf']:['#829e76','#91b37a','#b9c37e','#a5bc74','#a9c087'];
    for(let j=0;j<5;j++){
      const a=j*2.4;
      rod(q,[0,.36+.045*j,0],[.303*cos(a),.904,.33*sin(a)],.022,'#865d42');
    }
    if(bloom){
      // Branching magnolia, small clusters of pink petals in place of a solid crown.
      for(let m=0;m<9;m++){
        const a=m*2.39996,s=.31+.178*sin(1.87*m),u=s*cos(a),v=s*sin(a),H=1.24+.26*sin(.72*m);
        const P=[.68*u,.772+.094*sin(a),.68*v];
        rod(q,[0,.42,0],P,.037,'#7e513d',true);
        rod(q,P,[u,H,v],.025,'#845340',true);
        for(let n=0;n<9;n++){
          const b=a+n*2.39996,L=.174*sqrt(n/9),X=u+cos(b)*L,Z=v+sin(b)*L,Y=H-.113+.175*sin(n*3.87);
          if(n%3===0)rod(q,P,[X,Y,Z],.012,'#8a5b3a',false);
          tuft(q,X,Y,Z,.102,.095,.084,set[(n+m)%5],false,0);
          tuft(q,X+.035,Y+.064,Z+.036,.057,.051,.063,n%2?'#fff4d9':'#ffd8cf',false,0);
          if(n%2===0)line(q,[[X-.074,Y,Z+.081],[X-.053,Y+.061,Z+.08],[X+.037,Y+.112,Z+.05]],'#a35654',.67);
        }
      }
      return;
    }
    tuft(q,0,.99,0,.49,.461,.47,set[0],false,1);
    for(let i=0;i<18;i++){
      let a=i*2.399963, t=i/18,r=range(.224,.391)*sqrt(1-t*t),x=r*cos(a),z=r*sin(a),y=.849+t*.5;
      let k=range(.16,.262);
      tuft(q,x,y,z,k,k*range(.87,1.137),k,pick(set),false,1);
      if(i%2===0){
        let p=[];
        for(let j=0;j<6;j++){
          let b=a-1.19+2.38*j/5;
          p.push([x+k*cos(b),y+k*range(-.16,.26),z+k*sin(b)]);
        }
        line(q,p,bloom?'#a05951':'#4d693b',.47);
      }
    }
  }
  // Two low scrolling boxwood beds, their flower colours mirrored across the walk.
  function parterre(s){
    const c=group(g,2.492*s,.012,4.693);
    const ringAt=(r,y)=>Array.from({length:56},(_,i)=>{
      const a=tau*i/56, d=1-.129*cos(2*a)+.13*cos(4*a);
      return [1.193*r*d*cos(a),y,.539*r*d*sin(a)];
    });
    const outer=ringAt(1.045,.063), inner=ringAt(.94,.063);
    strip(c,ringAt(1.048,0),outer,'#c19072',3);
    strip(c,outer,inner,cap,3);
    fill(c,[0,.056,0],inner,'#b08b6d',2);
    line(c,loop(outer),'#82624c',.68);
    for(let i=0;i<56;i++){
      const a=tau*i/56,d=.924*(1-.129*cos(2*a)+.13*cos(4*a)),x=1.193*d*cos(a),z=.54*d*sin(a);
      tuft(c,x,.118,z,.125,.103,.116,i%3===0?'#8ea75b':'#849e64');
      if(i%2===0)tuft(c,x,.212,z,.049,.05,.048,i%4===0?'#eb8a83':'#f8c092');
    }
    for(let sign of [-1,1]){
      for(let i=0;i<16;i++){
        const a=i*.309,d=.327*(1-i*.047);
        tuft(c,sign*(.57+d*cos(a)),.161,d*sin(a),.082,.139,.082,i<8?'#a8bc6a':'#8ca562');
      }
      roses(c,0,.072,.334*sign,.173,8);
    }
    cyl(c,0,.126,0,.173,.248,.176,'#f0cfa6',10,3,true);
    cyl(c,0,.244,0,.098,.102,.122,'#f2ccae',10,3,false);
    cyl(c,0,.358,0,.229,.087,.164,'#e8b694',12,3,true);
    cyl(c,0,.45,0,.251,.248,.05,cap,12,3,true);
    roses(c,0,.474,0,.282,15);
  }
  function fountain(x,z){
    const t=group(g,x,.022,z);
    cyl(t,0,.025,0,.544,.586,.076,stone,12,3,true);
    cyl(t,0,.086,0,.506,.516,.12,'#d5ac8b',12,3,true);
    cyl(t,0,.163,0,.543,.532,.073,cap,12,3,true);
    cyl(t,0,.205,0,.474,.477,.018,'#90c8c9',24,6,false);
    cyl(t,0,.291,0,.069,.122,.17,stone,12,3,true);
    cyl(t,0,.396,0,.242,.081,.095,'#e3b489',12,3,true);
    cyl(t,0,.455,0,.261,.236,.039,cap,12,3,true);
    cyl(t,0,.481,0,.218,.219,.017,'#a7e1dd',12,6,false);
    cyl(t,0,.566,0,.039,.063,.165,'#be895c',8,0,true);
    orb(t,0,.658,0,.071,.082,.071,gilt,false,.11);
    for(let i=0;i<8;i++){
      let a=i*pi/4,p=[];
      for(let j=0;j<9;j++){
        let k=j/8;
        p.push([.41*k*cos(a),.71+.439*k-.909*k*k,.41*k*sin(a)]);
      }
      line(t,p,'#f6ffff',.93);
      line(t,ellipse(.41*cos(a),.224,.41*sin(a),.064,.056,9),'#f7fbef',.8);
    }
  }
  for(let s of [-1,1]){
    parterre(s);
    for(let i=0;i<7;i++)roses(g,s*(1.324+i*.395),.012,3.978,.166,5);
    tree(g,s*4.49,3.774,1.96,true);
    tree(g,s*5.89,1.84,1.68);
    tree(g,s*5.826,-2.113,1.32,true);
    tree(g,s*4.394,-4.116,1.706);
    tree(g,s*2.532,-5.209,1.632,true);
    tree(g,s*1.011,-5.66,1.53);
    for(let [x,z,h] of [[1.148,4.208,.969],[3.753,4.448,1.194],[5.255,3.04,1.234],[5.987,1.089,1.193],[5.97,-1.08,1.392],[5.327,-3.171,1.49],[3.66,-4.418,1.41],[.559,-4.217,1.182]])cypress(g,x*s,z,h);
    for(let [x,z,r] of [[1.28,4.817,.235],[1.72,5.132,.208],[2.14,5.401,.208],[3.279,5.185,.271],[3.938,4.569,.307],[4.57,4.19,.244],[4.94,3.68,.23],[5.48,3.31,.271],[5.89,2.71,.328],[6.19,2.13,.246],[6.33,1.492,.271],[6.39,-1.264,.24],[6.228,-1.833,.34],[5.852,-2.651,.28],[5.481,-3.086,.231],[4.73,-3.99,.289],[3.31,-4.67,.283],[3.01,-5.1,.278],[1.576,-5.555,.309],[.542,-5.797,.216]])roses(g,x*s,.017,z,r,8);
    fountain(s*6.149,0);
    lamp(g,1.011*s,.032,3.441,.843);
    lamp(g,4.21*s,.018,3.609,.861);
    lamp(g,s*5.765,.016,-1.446,.786);
    lamp(g,s*3.182,.013,-3.861,.866);
  }
  // Grass tufts and loose flowering stems break up the retaining edge.
  for(let i=0;i<148;i++){
    const [u,v]=coast[Math.floor(random()*N)],r=range(.924,.986),x=u*r,z=v*r;
    if(abs(x)<1.11&&z>0)continue;
    let height=range(.039,.146),p=[];
    for(let j=0;j<3;j++)p.push([x+.02*j,.014,z],[x+.08*(j-1),height*range(.45,1.12),z+range(-.06,.06)]);
    line(g,p,pick(['#698049','#788847','#a4a75c']),.75);
    if(i%4===0)tuft(g,p[3][0],p[3][1],p[3][2],.036,.042,.036,pick(petals));
  }
  function guest(P,x,y,z,h,coat,turn,hat=false){
    const p=group(P,x,y,z); p.rotation.y=turn;p.scale.setScalar(h/.42);
    let hair=pick(['#513c3c','#683f2a','#362e2d','#976841']);
    for(let s of [-1,1]){
      rod(p,[.025*s,.149,0],[.03*s,.022,.032*s],.018,'#434956');
      orb(p,.03*s,.024,s*.03-.012,.022,.018,.038,'#574745',false,0,6);
      rod(p,[.052*s,.231,0],[.075*s,.147,-.032*s],.017,coat);
      orb(p,.075*s,.15,-.032*s,.018,.022,.021,'#f2b584',false,0,6);
    }
    cyl(p,0,.208,0,.061,.068,.162,coat,8,0,false);
    orb(p,0,.333,0,.062,.071,.059,'#f1bc8d',false,0,7);
    orb(p,0,.366,.012,.067,.057,.063,hair,false,0,7);
    if(hat){
      cyl(p,0,.385,0,.093,.096,.017,'#eabb6e',10,0,false);
      cyl(p,0,.413,0,.045,.062,.045,'#f6cb7f',9,0,false);
    }
  }
  guest(g,.221,.042,6.591,.402,'#bc4f55',.17,true);
  guest(g,.008,.042,6.453,.287,'#496c87',.043);
  guest(g,-.345,.042,5.689,.389,'#557e75',pi+.43);
  guest(g,-1.818,.018,3.494,.432,'#b95440',pi*.49);
  guest(g,3.241,.019,3.452,.415,'#e59c4e',pi*.48,true);
  guest(g,3.012,.019,3.479,.374,'#7c5f75',pi*.54);
  guest(g,5.367,.019,1.03,.378,'#617e89',pi);
  guest(g,-5.334,.019,-1.63,.407,'#bd6559',.31);
  // A moored walnut skiff. The sheer line curves up at the stem and stern.
  {
    const p=group(g,3.577,-.639,6.786);
    p.rotation.y=.326;
    const hull=(sx,sy,sz)=>Array.from({length:24},(_,j)=>{
      let a=j*pi/12,xx=cos(a);
      return [sx*xx,sy+.068*xx*xx,sz*sin(a)*(1-.157*xx)];
    });
    let keel=hull(.571,-.101,.131),side=hull(.685,.113,.23),rim=hull(.718,.153,.253),inside=hull(.676,.156,.219),seat=hull(.591,.051,.171);
    strip(p,keel,side,'#9d5943',2);
    strip(p,side,rim,'#d79051',2);
    strip(p,rim,inside,cap,2);
    strip(p,inside,seat,'#935039',2);
    fill(p,[0,.043,0],seat,'#a66b46',2);
    for(let edge of [side,rim,inside])line(p,loop(edge),'#61443a',.89);
    for(let x of [-.391,0,.342])box(p,x,.14+x*x*.14,0,.117,.039,.404-.53*x*x,'#d09058',2,true);
    for(let s of [-1,1]){
      rod(p,[.26,.186,.044*s],[-.393,.028,.444*s],.017,'#7b5033');
      let o=box(p,-.454,.018,.477*s,.245,.028,.073,'#bb7544',2,true);o.rotation.y=s*.543;
      line(p,ellipse(.001,.014,0,.865,.304,18,s>0?.27:3.31,s>0?2.753:5.924),'#fffcea',.86);
    }
    line(p,[[.67,.201,0],[.81,.048,.009],[.917,.02,.038],[1.07,.007,-.012]],'#816845',.81);
  }
  function swan(x,z,rot,s){
    let p=group(g,x,-.63,z);p.rotation.y=rot;p.scale.setScalar(s);
    orb(p,0,.071,0,.179,.091,.093,'#fff6dc',false,0,8);
    for(let a of [-1,1]){
      let wing=orb(p,-.028,.124,.054*a,.129,.064,.058,'#fffae6',false,0,7);
      wing.rotation.z=-.312;
      line(p,[[-.157,.188,.06*a],[-.054,.165,.103*a],[.049,.118,.093*a]],'#b79880',.69);
    }
    const neck=new THREE.CatmullRomCurve3([[.107,.108,0],[.172,.171,0],[.149,.299,0],[.21,.359,0]].map(v=>new THREE.Vector3(...v)));
    mesh(p,new THREE.TubeGeometry(neck,9,.028,6,false),'#fff9e8',0,false);
    orb(p,.219,.354,0,.059,.042,.044,'#fff8ea',false,0,7);
    rod(p,[.254,.344,0],[.322,.321,0],.017,'#d67736');
    for(let k of [-1,1])orb(p,.241,.362,.038*k,.009,.009,.009,'#3c302c',false,0,5);
    wake(g,x,z,.317*s,.249*s,.864);wake(g,x,z,.376*s,.327*s,.51);
  }
  swan(-2.878,6.932,-.31,1);
  swan(-3.64,6.727,-.37,.847);
  swan(6.318,4.142,.913,.846);
  swan(6.811,4.684,.843,.704);
}
