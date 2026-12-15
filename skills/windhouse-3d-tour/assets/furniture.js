// Local dimensions in drawing units (60 per metre). Front is +Z.
// w,d,h size the body; tabletop props and fittings sit above that surface.
function furnish(item){
  const {kind,x,z,w,d,h,yaw=0,color}=item;
  const root=group(null,x,0,z,yaw*Math.PI/180);
  const sides=[-1,1], pi=Math.PI;
  const wood='wood', oak='oak', dark='walnut', gold='brass', milk='#fff1d4';
  const leaf='#497461', blue='#385969', red='#b95735', honey='#de9f4a';
  function size(a,b,c){root.scale.set(w/a,h/b,d/c)}
  function feet(a,b,c,r=1.7){
    for(const i of sides)for(const j of sides)cyl(root,i*a,b/2,j*c,r*1.18,r*.72,b,dark,8);
  }
  function stack(p,x,y,z,n){
    for(let j=0;j<n;j++){
      const g=group(p,x,y+j*2.6,z,j*.17-.13);
      box(g,0,1.3,0,14,2.5,10,[blue,red,honey,leaf][j%4]);
      box(g,.45,1.3,.29,13.3,1.75,9.7,milk);
    }
  }
  function posy(p,x,y,z){
    const g=group(p,x,y,z);
    ball(g,0,4,0,4.4,4.3,4.4,leaf);
    cyl(g,0,8,0,2.1,2.8,4,leaf);torus(g,0,10,0,2.1,.37,gold);
    for(let j=0;j<5;j++){
      const a=2.4*j, b=j===4?0:5, u=b*Math.sin(a), v=b*Math.cos(a), t=16+1.55*j;
      rod(g,[0,8,0],[u,t,v],.28,'#678436');
      ball(g,u*.75,t-3.3,v*.65,1.9,.8,1.33,'#79974c').rotation.z=Math.sin(a);
      ball(g,u,t,v,2.46,2.9,2.41,[red,milk,honey,'#d96a4a','#f9d069'][j]);
      ball(g,u,t+1.7,v+1.25,.91,.85,.87,'#ffc44f');
    }
  }
  function front(u,y,v,a,b,c){
    box(root,u,y,v,a,b,1.95,c,.6);
    box(root,u,y,v+1.02,a-4,b-4,.4,c);
    for(const s of sides){
      box(root,u+s*(a/2-1.9),y,v+1.2,.83,b-3,.63,oak);
      box(root,u,y+s*(b/2-1.9),v+1.2,a-3,.83,.63,oak);
    }
  }
  function pad(u,y,v,a,b,c,m,tilt){
    const g=group(root,u,y,v);
    g.rotation.z=tilt;g.rotation.x=-.16;
    box(g,0,0,0,a,b,c,m,c*.45);
    ball(g,0,0,c/2,.83,.82,.48,'#e4c699');
  }
  function tap(u,y,v){
    cyl(root,u,y+5,v,1,1.3,10,gold);
    rod(root,[u,y+10,v],[u,y+10,v+8],.96,gold);
    cyl(root,u,y+9,v+8,.94,1.18,2.62,gold);
    for(const i of sides)cyl(root,u+i*5,y+1.4,v,1.82,1.53,2.8,gold);
  }
  switch(kind){
    case 'sofa': {
      size(138,52,57);
      const c=color||'#eed8b2';
      feet(59,8,20,2.43);
      box(root,0,7,0,134,4,52,dark,1.8);
      box(root,0,14,0,137,12,55,c,4);
      box(root,0,33,-21,135,36,14,c,5).rotation.x=-.075;
      for(const i of sides){
        box(root,61*i,26,0,16,27,56,c,6);
        box(root,26.5*i,23,5,52.6,10,45,c,4.7);
        box(root,26.5*i,39,-10,52.6,25,13,c,6).rotation.x=-.18;
        pad(i*40,37,2,20,20,10,i>0?leaf:red,i*.27);
      }
      pad(-23,34,6,23,14,10,honey,-.16);
      box(root,22,28.7,12,18,1.5,32,blue,.68);
      box(root,22,19.5,27.9,18,19,1.2,blue,.49);
      for(const y of [12,14])box(root,22,y,28.52,18,.7,.14,milk);
      for(let j=-5;j<=5;j++)box(root,22+j*1.63,8.7,27.8,.79,2.9,.7,milk);
      break;
    }
    case 'bed': {
      size(106,65,129);
      const c=color||'#859b79';
      feet(47,10,57,2.7);
      box(root,0,12,0,105,13,129,wood,2.8);
      box(root,0,37,-61,105,54,6,dark,2.4);
      box(root,0,43,-57,97,36,3,oak,1.4);
      box(root,0,43,-55.35,92,31,1.3,wood,.59);
      box(root,0,22,3,103,14,120,'#e4cda8',6);
      box(root,0,29,10,104,12,106,milk,5.9);
      for(const s of sides){
        box(root,s*23,37,-43,44,14,22,milk,6.6).rotation.x=.37;
        pad(s*13,41,-29,24,15,9,s===1?c:honey,s*.11);
      }
      box(root,0,35,-12,103,6,14,'#f6e2be',2.82);
      box(root,0,35,37,106,3.25,30,c,1.4);
      for(const i of sides)box(root,52*i,26,37,1.98,20,30,c,.86);
      for(let j=-6;j<=6;j++){
        box(root,8*j,36.72,37,j%3?.48:1.43,.23,29.5,'#ddd9b0');
        box(root,8*j,36.94,51,4.8,.27,2.8,'#f2dfae');
      }
      for(let j=-2;j<=2;j++){
        box(root,0,36.84,37+6*j,105,.2,j%2?.46:1.13,'#fff1cd');
        for(const i of sides)box(root,52.98*i,26,37+6*j,.22,20,1,'#ede4bd');
      }
      break;
    }
    case 'chair': {
      size(30,52,33);
      for(const i of sides){
        for(const j of sides)rod(root,[i*12.8,0,j*13],[i*11.3,25,j*10.8],1.54,dark);
        rod(root,[i*11.2,24,-10.8],[i*12.3,49,-15],1.52,wood);
        rod(root,[i*12,12,-11],[i*12,12,11],.98,wood);
      }
      box(root,0,24,1.7,30,4,29,wood,1.6);
      box(root,0,27.1,1.7,28.8,4.4,27,color||'#9aab82',2.1);
      box(root,0,47,-14.14,29,10,4.47,wood,2).rotation.x=-.12;
      for(let i=-1;i<=1;i++)rod(root,[5*i,25,-11],[5*i,44,-14],1,oak);
      break;
    }
    case 'table':
    case 'desk': {
      const desk=kind==='desk', depth=desk?43:56, width=desk?90:106;
      size(width,45,depth);
      feet(width/2-6,43,depth/2-6,2.22);
      box(root,0,39,0,width-9,7,depth-9,dark,.6);
      box(root,0,43.2,0,width,3.6,depth,color||oak,1.3);
      if(desk){
        for(const i of sides){
          box(root,i*18,38,17.7,35.5,6,1.5,wood,.4);
          ball(root,i*18,38,19,1.3,1.2,1.5,gold);
        }
        const g=group(root,-3,45,4,.13);
        box(g,0,.65,0,26,1.3,18,red,.57);
        for(const i of sides){
          box(g,i*6.21,1.44,0,12.13,.56,17.3,milk);
          for(let j=-2;j<=2;j++)box(g,i*6.12,1.78,j*2.24,8.3,.13,.25,'#998865');
        }
        rod(g,[2,2.2,-6],[9,2.2,6],.43,dark);
        mug(root,24,45,8,leaf);stack(root,-31,45,-10,4);
        cyl(root,32,45.86,-11,6,6.4,1.72,dark);
        rod(root,[32,46,-11],[34,63,-11],.85,gold);
        rod(root,[34,63,-11],[25,69,-11],.85,gold);
        cyl(root,24,67,-11,3.07,7.43,6,leaf);
        ball(root,24,64,-11,4,2.43,4,'light');
      }else if(h<34){
        stack(root,-28,45,-5,2);mug(root,19,45,7,leaf);
        plant(root,30,45,-11,22);
      }else{
        box(root,0,45.18,0,17,.35,55.7,leaf);
        posy(root,0,45.36,0);
        for(const i of sides)for(const j of sides){
          const g=group(root,i*28,45.1,j*15,j>0?0:pi);
          box(g,0,.25,0,31,.4,19,'#edc68c');
          cyl(g,0,1,0,8,6.5,1.15,milk,22);torus(g,0,1.56,0,7.4,.28,blue);
          rod(g,[-11,1,-5],[-11,1,6],.62,gold);
          mug(g,11,.5,-5,blue);
        }
      }
      break;
    }
    case 'island': {
      size(137,56,62);
      const c=color||'#718d77';
      box(root,0,4,0,124,8,49,dark);
      box(root,0,29,-1,130,47,54,c,1);
      for(let i=0;i<4;i++){
        const u=31*(i-1.5);
        front(u,24,26,30,33,c);front(u,45,26,30,8,c);
        ball(root,u,45,27.6,1.4,1.24,1.51,gold);
        ball(root,u+(i%2? -10:10),35,27.6,1.4,1.24,1.51,gold);
      }
      box(root,0,54,0,137,4,62,oak,1.4);
      const g=group(root,-37,56,6,-.24);
      box(g,0,.63,0,32,1.26,23,wood,.6);
      ball(g,0,4.1,0,12.4,5,7,'#c97936');
      for(let i=-1;i<=1;i++)ball(g,i*4.8,8.73-.37*i*i,0,.83,.5,3.14,'#efbf78').rotation.y=.42;
      posy(root,-9,56,-9);
      cyl(root,34,58.7,4,12,7,5.4,blue,22);
      torus(root,34,61.4,4,11.7,.4,gold);
      for(let j=0;j<7;j++)ball(root,34+(j<6?7:0)*Math.sin(j*pi/3),62.2+(j<6?0:4),4+(j<6?7:0)*Math.cos(j*pi/3),3.55,3.64,3.55,[red,honey,'#9ca945'][j%3]);
      mug(root,8,56,10,milk);
      break;
    }
    case 'cabinet': {
      size(91,130,34);
      const c=color||wood;
      box(root,0,64,0,87,124,28,dark,1.3);
      box(root,0,3.5,0,90,7,33,c,.71);
      box(root,0,127,0,91,6,34,c,.76);
      const n=Math.max(1,Math.round(w/43)),a=84/n;
      for(let j=0;j<n;j++){
        const u=a*(j-(n-1)*.5);
        front(u,74,14.43,a-1.1,99,c);front(u,15.6,14.43,a-1.1,16,c);
        const k=u+(j%2?-1:1)*(a/2-4.7);
        rod(root,[k,55,16],[k,68,16],1.07,gold);
        ball(root,u,16,15.8,1.2,1.4,1.6,gold);
      }
      break;
    }
    case 'shelf': {
      size(94,141,28);
      const c=color||wood;
      box(root,0,70,-12.82,91,139,2.2,dark);
      for(const i of sides)box(root,44.7*i,70,0,3.5,140,26,c);
      for(let j=0;j<7;j++){
        box(root,0,2+j*22.9,0,93,3,28,c,.5);
        if(j===6)break;
        const y=3.5+j*22.9;
        if(j===0){
          for(const i of sides){
            front(i*21,13,11,41,18,wood);ball(root,i*5,13,12.6,1.13,1.11,1.32,gold);
          }
        }else{
          const s=j%2?1:-1;
          books(root,s*15,y,1.5,52,19,16);
          if(j===2)plant(root,29,y,1,19);
          else if(j===3){
            cyl(root,-27,y+9,3,8.3,8.3,3.4,gold,24).rotation.x=pi/2;
            cyl(root,-27,y+9,4.89,7.5,7.5,.5,milk,24).rotation.x=pi/2;
            rod(root,[-27,y+9,5.23],[-23,y+13,5.23],.48,dark);
            rod(root,[-27,y+9,5.23],[-31,y+10,5.23],.57,dark);
          }else stack(root,-s*27,y,3,4);
        }
      }
      break;
    }
    case 'rug': {
      size(166,1,110);
      box(root,0,.32,0,158,.63,110,color||blue);
      for(const s of sides){
        for(const [k,a,c] of [[3,.92,honey],[7,5.3,red],[11,.91,milk]]){
          box(root,(79-k)*s,.66,0,a,.12,110-2*k+a,c);
          box(root,0,.66,(55-k)*s,158-2*k-a,.12,a,c);
        }
        for(let j=-10;j<=10;j++){
          box(root,j*6,.74,s*48,2.5,.1,2.5,milk).rotation.y=pi/4;
          box(root,s*81,.24,j*5,4,.32,1.8,'#ecd0a6');
        }
      }
      for(let i=-2;i<=2;i++)for(let j=-1;j<=1;j++){
        if(j===0&&i===0)continue;
        box(root,26*i,.70,25*j,11,.12,11,(i+j)%2?red:leaf).rotation.y=pi/4;
        box(root,26*i,.81,25*j,5,.1,5,honey).rotation.y=pi/4;
      }
      for(let j=0;j<3;j++)box(root,0,.7+.12*j,0,21-7*j,.1,21-7*j,[honey,red,milk][j]).rotation.y=pi/4;
      break;
    }
    case 'lamp': {
      size(28,103,28);
      cyl(root,0,1.5,0,9.3,10,3,dark,24);
      cyl(root,0,4,0,4,7.5,2,gold);
      cyl(root,0,47,0,1,1.35,85,gold);
      ball(root,0,78,0,3.72,5,3.72,color||leaf);
      cyl(root,0,91,0,7.5,13.6,18,'light',20);
      torus(root,0,82,0,13.6,.4,color||dark);
      torus(root,0,100,0,7.53,.4,color||dark);
      ball(root,0,101.4,0,1.47,1.61,1.47,gold);
      break;
    }
    case 'pendant': {
      size(32,178,32);
      cyl(root,0,176,0,4,3,4,dark);
      cyl(root,0,157,0,.63,.63,35,dark);
      cyl(root,0,137,0,2.5,3.7,7,gold);
      cyl(root,0,130,0,4,8.3,9,color||leaf);
      cyl(root,0,123,0,8.2,15.55,5.38,color||leaf,24);
      torus(root,0,120.43,0,15.5,.5,gold);
      cyl(root,0,120.22,0,14.8,14.7,.33,'light',24);
      ball(root,0,118,0,4.82,4.9,4.82,'light');
      break;
    }
    case 'hearth': {
      size(103,107,40);
      const c=color||'#57766b';
      box(root,0,54,-14,95,100,11,dark);
      box(root,0,3,0,102,6,40,'#ab8060',1.34);
      box(root,0,59,0,94,75,28,c);
      box(root,0,19,-3,94,26,27,c);
      box(root,0,27,13.6,60,41,1.6,'#352c29');
      cyl(root,0,47,13.64,30,30,1.69,'#352c29',36).rotation.x=pi/2;
      for(let j=0;j<13;j++){
        const a=pi*(j+.5)/13;
        box(root,35.6*Math.cos(a),47+35.6*Math.sin(a),15.3,11.1,7.53,4, j%3===1?oak:'#d6b591',.44).rotation.z=a;
      }
      for(const i of sides)for(let j=0;j<4;j++)box(root,i*35.6,11+j*10.1,15.3,11.1,9.66,4,'#d6b591',.47);
      box(root,0,96,-2,97,7,31,dark);
      box(root,0,103,-1,103,8,38,wood,1);
      for(let j=-3;j<=3;j++){
        const a=11+11*rng();
        ball(root,6*j,13+a*.42,16.41,4.81,a*.69,1.53,'fire').rotation.z=.31*Math.sin(j*2);
        ball(root,6*j,12+a*.2,17.38,3,a*.39,1.58,'light');
        box(root,6*j,12,19.3,.71,10,.84,'#302622');
      }
      for(const y of [9,14])box(root,0,y,19.5,49,1.22,.78,'#302622');
      stack(root,29,107,1,3);posy(root,-29,107,-1);
      break;
    }
    case 'tub': {
      size(100,39,48);
      const c=color||'#f7eddc';
      feet(37,8,14,2.2);
      box(root,0,19,0,98,29,46,c,12.4);
      box(root,0,33,0,100,5,48,c,2.45);
      box(root,0,35.4,0,90,1.1,37,'#96c4be',.51);
      for(let j=0;j<10;j++)ball(root,22+14*rng(),36,11*rng()-6,1.51+rng(),.9,1.64,'#e1ede3');
      box(root,-22,37.39,0,15,2.1,47,oak,.7);mug(root,-22,38.5,4,blue);
      tap(33,35.5,-21);
      break;
    }
    case 'vanity': {
      size(79,54,35);
      const c=color||'#849888';
      feet(34,13,12);
      box(root,0,29,0,75,39,30,c,.9);
      for(const i of sides){
        front(i*18.1,29,15,35.1,34,c);ball(root,i*5,31,16.5,1.37,1.36,1.49,gold);
      }
      box(root,0,50,0,79,4.2,35,milk,1.6);
      box(root,0,52.9,2,41,2.2,22,'#f9f7ef',1.09);
      box(root,0,54.1,2,36,.42,17,'#b8d0c3',.21);
      cyl(root,0,54.4,2,1,1,.28,gold);
      tap(0,52,-12);
      box(root,0,88,-15,47,55,4.1,wood,1.83);
      box(root,0,88,-12.8,42,50,1,'#9cbabf',.49);
      for(let i=0;i<2;i++)box(root,-5,96+i*5,-12.24,26,1.32,.19,'#d7e6d9').rotation.z=.85;
      plant(root,-30,52.1,3,21);
      cyl(root,29,56,2,2.85,2.68,8,'terra');
      cyl(root,29,61,2,1,1,2,gold);
      break;
    }
    case 'toilet': {
      size(27,43,42);
      const c=color||'#fbf5e9';
      box(root,0,24,-15,24,36,11,c,3.6);
      box(root,0,41.1,-15,26,2.8,12,c,1.38);
      cyl(root,0,42.69,-15,2.32,2.32,.44,gold);
      cyl(root,0,9,3,8.4,9.2,18,c);
      ball(root,0,18,5,12.6,8.8,15.8,c);
      ball(root,0,25.2,5,13,1.7,16,'#96aea1');
      ball(root,0,27,5,13,1.64,16,c);
      break;
    }
    case 'plant': {
      size(37,55,37);
      const g=plant(root,0,0,0,55);
      if(color)for(const child of g.children.slice(0,2))child.userData.paint=color;
      break;
    }
    case 'tree': {
      size(88,154,88);
      cyl(root,0,12,0,28,22,24,'terra',28);torus(root,0,23,0,27.5,1.85,oak);
      cyl(root,0,24,0,26,26,.56,'#634329',24);
      for(let i=0;i<10;i++)ball(root,17*Math.cos(i*2.4),25,17*Math.sin(i*2.4),7.2,4,6.8,i%2?'#82984b':'#687c3b');
      const branch=[[0,23,0],[5,52,-2],[-4,87,4],[2,121,0]];
      for(let j=1;j<branch.length;j++)rod(root,branch[j-1],branch[j],7-j*1.3,dark);
      for(let j=0;j<13;j++){
        const a=j*2.4,r=j===12?0:30-j*.81,y=74+j*5.51;
        const u=Math.cos(a)*r,v=Math.sin(a)*r;
        const b=[u*.78,y-13,v*.82];
        rod(root,branch[j<7?1:2],b,2.78,wood);rod(root,b,[u,y,v],1.71,wood);
        const crown=group(root,u,y,v,-a);
        ball(crown,0,0,0,12.6,10,11.25,color||['#426943','#577636','#728b3f'][j%3]);
        for(let i=0;i<9;i++){
          const p=group(crown,0,0,0,2.4*i+j);
          ball(p,9.48,9.5-2*i,0,4.57,1.51,3.13,['#a6b849','#70943d','#588647'][i%3]).rotation.z=.65-.2*i;
        }
        if(j%3===1)ball(crown,10,-6.1,5,2.4,2.5,2.4,honey);
      }
      break;
    }
    default: throw new Error('Unknown furniture kind: '+kind);
  }
  return root;
}
