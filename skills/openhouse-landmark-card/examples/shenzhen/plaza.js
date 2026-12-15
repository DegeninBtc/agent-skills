// Miniature garden at the foot of the tower. The site is a vignette, not a survey.
function makePlaza(night, towerSVG) {
  const d = Math.PI/180, a = Math.atan2(CAM_V[1], CAM_V[0]);
  const u = Math.cos(a), v = Math.sin(a), right = [v,-u,0];
  const s = P(0,0,0), e = P(10*v,-10*u,0);
  const k = Math.max(.48, Math.min(3.5, Math.hypot(e[0]-s[0], e[1]-s[1])/10));
  const c = (day,dark) => night ? dark : day;
  const rim = c('#193f43','#061e35'), pale = c('#fff9e2','#c4dcda');
  const stone = c('#f2e9ce','#477489'), side = c('#998f72','#18314a');
  const sea = c('#53bbb8','#197d9e'), ray = c('#d3ffeb','#85f4fb');
  const green = c('#78ac65','#165654'), darkGreen = c('#326f5c','#092d40');
  const z = 4.2;
  const loc = (r,t,h=z)=>[r*Math.cos(d*t),r*Math.sin(d*t),h];
  const arc = (r,t0=0,t1=360,h=z,n=Math.ceil(Math.abs(t1-t0)/5))=>
    Array.from({length:n+1},(_,i)=>loc(r,t0+(t1-t0)*i/n,h));
  const fan = (r1,r2,t0,t1,h=z)=>[...arc(r1,t0,t1,h),...arc(r2,t1,t0,h)];
  const path = (data,fill,stroke='',w=.5,alpha=1)=>
    '<path d="'+data+'" fill="'+fill+'"'+(stroke?' stroke="'+stroke+'" stroke-linejoin="round" stroke-linecap="round" style="stroke-width:'+(w*k).toFixed(2)+'px"':'')+(alpha===1?'':' opacity="'+alpha+'"')+'/>';
  const pen=(lines,color,width,alpha=1)=>path(lines,'none',color,width,alpha);
  const outline=(pts,fill,stroke=rim,width=.45)=>path(pd(pts),fill,stroke,width);
  const stroke=(pts,color,width,alpha)=>pen(pd(pts,false),color,width,alpha);
  const disk=(r,h,fill,border,w)=>outline(arc(r,0,360,h),fill,border,w);
  const lifted=(r,lo,hi,tint,slab,width)=>{
    const edge=sp(hull([...arc(r,0,360,lo),...arc(r,0,360,hi)].map(p=>P(...p))));
    return path(edge,slab,rim,width)+disk(r,hi,tint,rim,width*.72);
  };
  // A few instanced ink drawings for the crowns of the trees. The trunks, canopies and
  // ground shadows are separately anchored to the plaza so they stay put as it folds.
  const palettes = night ? [
    ['#092e3d','#115358','#54967b'], ['#122f47','#206860','#8fb473'],
    ['#142f46','#295764','#679692'], ['#4b3552','#a14c69','#ff9d8a']
  ] : [
    ['#194f47','#3c8861','#91c96c'], ['#30664b','#78ac54','#ccdc70'],
    ['#1a5251','#38836d','#8ebf83'], ['#93464b','#ed746d','#ffc19a']
  ];
  let defs='<linearGradient id="szBase">'+
    '<stop stop-color="'+rim+'"/><stop offset=".35" stop-color="'+side+'"/>'+
    '<stop offset=".82" stop-color="'+c('#e8dabc','#6993a3')+'"/><stop offset="1" stop-color="'+rim+'"/></linearGradient>';
  palettes.forEach(([shade,body,light],i)=>{
    defs+='<g id="szTree'+i+'" stroke-linejoin="round">'+
      '<path d="M-.92 .15Q-1.12-.2-.77-.48Q-.78-.78-.39-.8Q-.19-1.12.18-.95Q.55-1.03.68-.67Q1.04-.57.92-.24Q1.13 .13.85 .36Q.84 .65.45 .65Q.09 .89-.19 .69Q-.49 .83-.72 .55Q-1.08 .52-.92 .15Z" fill="'+shade+'" stroke="'+rim+'" style="stroke-width:.112"/>'+
      '<path d="M-.78-.31Q-.8-.68-.42-.74Q-.26-1.04.15-.9Q.51-1.02.64-.59Q1-.55.87-.17Q.99 .16.77 .32Q.54 .6.33 .26Q.01 .55-.15 .25Q-.41 .38-.49 .1Q-.9 .18-.78-.31Z" fill="'+body+'"/>'+
      '<path d="M-.29-.58Q-.07-1 .22-.81Q.54-.9.61-.54Q.99-.39.72-.1L.49-.23Q.29 .04.14-.31Q-.24-.21-.09-.51Z M-.51-.06l.14-.18 .13 .17Z M.4 .12l.16-.11 .06 .12Z" fill="'+light+'"/>'+
      '<path d="M-.68 .42l.17-.11 .14 .08 M.12 .56l.13-.12 .17 .06 M-.28-.14l.15-.09" fill="none" stroke="'+rim+'" style="stroke-width:.063"/></g>';
  });
  const floorShape=pd(arc(97));
  defs+='<clipPath id="szGround"><path d="'+floorShape+'"/></clipPath>';
  let base='<defs>'+defs+'</defs>';
  // A duplex limestone plinth with a dark reveal below the light upper edge.
  const contact=arc(99.5,0,360,0).map(([x,y])=>[x+1.3*u-2*v,y+1.3*v+2*u,0]);
  base+=path(pd(contact),'#21364b','',0,.22);
  base+=lifted(99,0,2.7,stone,'url(#szBase)',.96);
  base+=lifted(97.5,2.7,z,stone,'url(#szBase)',.58);
  base+=disk(94.8,z,c('#dfd6c1','#294e68'),side,.46);
  base+=disk(92.6,z,stone,pale,.65);
  let tiles='',glints='',hedges='',rings='';
  for(let i=0;i<64;i++){
    const t=18+i*360/64;
    tiles+=pd([loc(i%4?72:53,t),loc(94.8,t)],false);
    if(i%2===0)tiles+=pd([loc(51,t+2.8),loc(72,t+2.8)],false);
    if(i%16===0) for(const j of [-5,5])
      rings+=pd([loc(51,t+j),loc(93,t+j)],false);
  }
  for(const r of [52,71,73.5,91])tiles+=pd(arc(r));
  base+=pen(tiles,side,.28,.68)+pen(rings,pale,1.3);
  const lawn=(r1,r2,t0,t1)=>{
    base+=outline(fan(r1,r2,t0,t1),darkGreen,rim,.48);
    base+=outline(fan(r1+.8,r2-.9,t0+.7,t1-.7),green,'');
    hedges+=pd(fan(r2-3.1,r2-.7,t0+1,t1-1));
  };
  const pool=(r1,r2,t0,t1)=>{
    base+=outline(fan(r1,r2,t0,t1),c('#246a73','#0a3449'),rim,.58);
    base+=outline(fan(r1+.9,r2-2,t0+1,t1-1),sea,'');
    base+=stroke(arc(r2-.7,t0,t1),pale,.72);
    for(let j=0;j<14;j++){
      const t=t0+2+((j*13.7)%(t1-t0-7)),r=r1+2+((j*2.1)%(r2-r1-6));
      glints+=pd([loc(r,t),loc(r,t+(j%4)+1.35)],false);
    }
  };
  for(const t of [18,198]){
    pool(53,70,t+11,t+53);
    lawn(53,70,t+59,t+79);
    lawn(75,89,t+27,t+80);
  }
  for(const t of [108,288]){
    lawn(75,89,t+9,t+59);
    lawn(53,70,t+10,t+23);
    if(t===288)pool(54,83,t+61,t+80);
    else {lawn(54,70,t+30,t+57);lawn(61,89,t+63,t+80);}
  }
  base+=path(hedges,darkGreen,'',0,.7)+pen(glints,ray,.68,.87);
  for(let i=0;i<4;i++){
    base+=lifted(50-i*2.1,z+i*.45,z+(i+1)*.45,c('#fff3d9','#638899'),side,.34);
  }
  // Light arrives from screen right. Keep the entire projected tower shadow on the model.
  const shadeHull=[];
  for(const [r,offset] of [[34.5,0],[36,45],[23,109],[0,135]]){
    for(const [x,y] of arc(r,0,360,0,28))
      shadeHull.push(P(x+offset*(.38*u-v),y+offset*(.38*v+u),offset===0?6:z));
  }
  base+='<g clip-path="url(#szGround)">'+path(sp(hull(shadeHull)),c('#254763','#071736'),'',0,night?.31:.25)+'</g>';
  base+=path(pd(arc(35.5,0,360,6)),rim,'',0,.51);
  const props=[];
  const add=(p,svg)=>props.push({depth:p[0]*u+p[1]*v,svg});
  let shadows='';
  const translate=(p,r,h)=>p.map((b,i)=>b+r*right[i]+(i===2?h:0));
  const tree=(r,t,type,size)=>{
    const root=loc(r,t), h=size*(type===2?2.48:1.85), mid=translate(root,0,h);
    const [x,y]=P(...mid), width=size*(type===2?.74:1.08);
    const m=P(...translate(mid,width,0)),n=P(...mid.map((b,i)=>b-CAM_U[i]*size));
    const transform=[m[0]-x,m[1]-y,n[0]-x,n[1]-y,x,y].map(b=>b.toFixed(3)).join(' ');
    const trunk=pd([root,mid],false)+pd([translate(root,-.42*size,h*.55),translate(root,0,h*.31),translate(root,size*.35,h*.59)],false);
    shadows+=pd(arc(size,0,360,z,10).map(([X,Y])=>[root[0]+X-3*v,root[1]+Y+3*u,z]));
    add(root,pen(trunk,rim,.99)+stroke([translate(root,.23,0),translate(root,.23,h*.6)],side,.38)+
      '<use href="#szTree'+type+'" transform="matrix('+transform+')"/>');
  };
  for(const t of [18,198]){
    [0,2,1,3,3,0,1].forEach((type,j)=>tree(82+(j%3-1)*3,t+35+j*6.6,type,[5,4,5.3,3.6,4,5.6,4.7][j]));
    [0,1,2].forEach((type,j)=>tree(61+2*(j%2),t+62+6*j,type,4.7-j*.4));
  }
  for(const t of [108,288]){
    [2,0,1,0,2,3,1].forEach((type,j)=>tree(81+(j%2)*3,t+13+j*6.7,type,[4.4,5.1,3.8,6.2,4.7,4,3.6][j]));
    tree(61,t+13,1,4.2); tree(63,t+20,0,4.6);
  }
  tree(61,146,3,4.7); tree(64,156,0,5.4); tree(74,181,2,4.5);
  // A low faceted glass pavilion on the garden side.
  const roof=13.5;
  let pavilion='';
  for(let i=0;i<7;i++){
    const t=315+4*i;
    for(const R of [55,69]){
      if((R-62)*Math.cos(t*d+2*d-a)<0)continue;
      const p=loc(R,t),q=loc(R,t+4),m=loc(R,t,roof),n=loc(R,t+4,roof);
      pavilion+=outline([p,q,n,m],night?(i%3?'#ffbd63':'#c06841'):(i%2?'#447c84':'#63999f'),rim,.55);
      pavilion+=stroke([p,m],pale,.66);
    }
  }
  for(const t of [315,343]){
    if((t-329)*Math.sin(a-t*d)>0)pavilion+=outline([loc(55,t),loc(69,t),loc(69,t,roof),loc(55,t,roof)],c('#356679','#d18a4b'));
  }
  pavilion+=outline(fan(53,71,314,344,roof),c('#e7e4cc','#7d9a9d'),rim,.8);
  pavilion+=outline(fan(57,67,317,341,roof),c('#a8cec2','#476981'),side,.51);
  for(let i=0;i<7;i++)pavilion+=stroke([loc(54,317+i*4,roof),loc(70,317+i*4,roof)],pale,.72);
  add(loc(62,329),pavilion);
  for(const t of [18,108,198,288]){
    for(const angle of [t-7,t+7]){
      const p=loc(76,angle),q=translate(p,0,5.6);
      const lamp=[translate(q,-1,0),translate(q,0,1.2),translate(q,1,0),translate(q,0,-1.2)];
      add(p,stroke([p,q],rim,.72)+outline(lamp,c('#ffdaa4','#fff6ad'),c('#666552','#ffbc58'),night?1.5:.5));
    }
    for(let i=0;i<3;i++){
      const p=loc([56,58,82][i],t+[-3,-1,2][i]),torso=translate(p,0,1.2);
      const legs=pd([translate(p,-.46,0),torso,translate(p,.41,0)],false);
      add(p,pen(legs,rim,.56)+stroke([torso,translate(p,0,2.18)],i===1?'#eb6047':i?'#fff4d3':rim,1.23)+
        stroke([translate(p,0,2.6),translate(p,0,2.86)],rim,.79));
    }
  }
  base+=path(shadows,rim,'',0,.27);
  add([0,0,6],towerSVG);
  return base+props.sort((x,y)=>x.depth-y.depth).map(item=>item.svg).join('');
}
