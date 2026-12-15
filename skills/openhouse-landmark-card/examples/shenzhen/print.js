// The artwork printed underneath the figure. Use a 1000-unit design grid on the physical card.
function faceCanvas(){
  const c=document.createElement('canvas');c.width=PXW;c.height=PXH;
  const ctx=c.getContext('2d'), scale=PXW/1000, height=PXH/scale;
  ctx.scale(scale,scale);
  const night=ui.st.night;
  const ink=night?'#f5e9bd':CFG.ink, rule=night?'#d9b779':CFG.accent;
  const cinnabar=night?'#ffaf69':'#cc4d36', paper=night?'#102e42':CFG.paper;
  const serif='"Songti SC","STSong","SimSun","Noto Serif CJK SC",serif';
  const roman='Georgia,"Times New Roman",serif', sans='"PingFang SC","Microsoft YaHei",sans-serif';
  seed=598;
  const gradient=(y0,y1,stops)=>{
    const g=ctx.createLinearGradient(0,y0,0,y1);
    stops.forEach(([x,c])=>g.addColorStop(x,c));return g;
  };
  function draw(d,col,w=0,alpha=1){
    const p=typeof d==='string'?new Path2D(d):d;
    ctx.globalAlpha=alpha;
    if(w){ctx.strokeStyle=col;ctx.lineWidth=w;ctx.stroke(p)}
    else {ctx.fillStyle=col;ctx.fill(p)}
    ctx.globalAlpha=1;
  }
  function rect(x,y,w,h,col,alpha=1){ctx.globalAlpha=alpha;ctx.fillStyle=col;ctx.fillRect(x,y,w,h);ctx.globalAlpha=1}
  function disk(x,y,r,col,w=0,alpha=1){
    const p=new Path2D();p.arc(x,y,r,0,Math.PI*2);draw(p,col,w,alpha);
  }
  function type(txt,x,y,font,col,spacing=0,align='left'){
    ctx.save();ctx.font=font;ctx.textAlign=align;ctx.textBaseline='middle';ctx.fillStyle=col;
    if(spacing && 'letterSpacing' in ctx)ctx.letterSpacing=spacing+'px';
    if(txt===CFG.text) ctx.fillText(txt,x,y,298);
    else ctx.fillText(txt,x,y);ctx.restore();
  }
  rect(0,0,1000,height,paper);
  // Frame and fine corner registration diamonds
  for(const [inset,w] of [[26,3],[36,1.15]]){
    const p=new Path2D();p.roundRect(inset,inset,1000-inset*2,height-2*inset,14);
    draw(p,rule,w);
  }
  for(const x of [36,964])for(const y of [36,height-36]){
    ctx.save();ctx.translate(x,y);ctx.rotate(Math.PI/4);
    rect(-7.5,-7.5,15,15,rule);rect(-3,-3,6,6,paper);ctx.restore();
  }
  // A folded page with a tiny roof in the colophon.
  ctx.lineJoin='round';ctx.lineCap='round';
  draw('M69 96L97 107 125 96M69 88L97 99 125 88M83 92V78L97 66 111 78V92M97 99V84',rule,3.5);
  type(CFG.series,149,89,'bold 32px '+serif,ink,5);
  type('SHENZHEN',510,89,'bold 26px '+roman,rule,5,'center');
  draw('M660 87H769',rule,1.4);disk(767,87,3.3,rule);
  type('Nº  '+String(CFG.no).padStart(2,'0'),929,86,'italic bold 36px '+roman,rule,1,'right');
  // Painted view of the bay. Spot colour, strong silhouettes and faint halftone like a travel print.
  const top=144, end=1196;
  const arch=new Path2D('M65 1196V454 Q65 144 375 144H625Q935 144 935 454V1196Z');
  ctx.save();ctx.clip(arch);
  const sky=gradient(top,930,night?[[0,'#081833'],[.48,'#1a4666'],[.83,'#53759c'],[1,'#db9177']]:
    [[0,'#70b9bd'],[.32,'#a2d6cf'],[.69,'#e3ebcd'],[1,'#f7deac']]);
  rect(55,top,890,1060,sky);
  if(night)for(let i=0;i<125;i++)disk(65+rnd()*870,145+620*rnd(),.6+rnd()*1.8,'#fff3cb',0,.3+.7*rnd());
  seed=199;
  // Sun or moon and an engraved double halo
  const sx=663,sy=441,sr=153;
  disk(sx,sy,sr+23,night?'#f9e0a4':'#fff1ba',1.8,.92);
  disk(sx,sy,sr+12,night?'#f9e0a4':'#fff1ba',1.2,.77);
  disk(sx,sy,sr,gradient(sy-sr,sy+sr,night?[[0,'#fff6ca'],[1,'#f3ba70']]:[[0,'#f36745'],[.62,'#ff9962'],[1,'#ffc373']]));
  for(let i=0;i<17;i++){
    const y=sy+12+i*8, dx=Math.sqrt(sr*sr-(y-sy)**2);
    rect(sx-dx,y,2*dx,1+i*.1,'#fff0c9',.34);
  }
  // Cloud banks cut from long horizontal shapes.
  function cloud(x,y,k){
    ctx.save();ctx.translate(x,y);ctx.scale(k,k);
    const color=night?'#93c3cd':'#fff9e5';
    draw('M0 0H388Q383 -10 358 -10H309C308 -22 280 -30 258 -24C252 -47 233 -55 208 -52C202 -84 129 -93 111 -46C78 -53 52 -37 49 -22Q23 -22 0 0Z',color,0,night?.23:.93);
    draw('M32 10H209M126 20H303M330 10H430',color,3.3,night?.25:.9);
    ctx.restore();
  }
  cloud(-32,492,1.04);cloud(766,423,.64);cloud(603,628,1.05);cloud(218,621,.4);cloud(-104,711,.86);
  // Three swifts, drawn with swept wings
  for(const [x,y,k,a] of [[254,332,1.03,-.19],[315,385,.67,.14],[360,304,.55,-.19],[772,726,.71,-.17],[834,691,.54,.16]]){
    ctx.save();ctx.translate(x,y);ctx.rotate(a);ctx.scale(k,k);
    draw('M-40 -9Q-15 -10 0 2Q11 -16 43 -20Q14 -10 2 12L-4 10Q-6 0 -40 -9Z',night?'#e5e9d7':'#18434d');ctx.restore();
  }
  const mountain=(points,color,fuzz)=>{
    const p=new Path2D();p.moveTo(46,995);
    for(let i=1;i<points.length;i++){
      const [x0,y0]=points[i-1], [x1,y1]=points[i];
      for(let x=x0;x<x1;x+=3){
        const t=(x-x0)/(x1-x0);
        p.lineTo(x,y0+(y1-y0)*t+fuzz*(Math.sin(x*.1)*2+Math.sin(x*.25)+rnd()*3));
      }
    }
    p.lineTo(951,995);p.closePath();draw(p,color);
  };
  mountain([[45,768],[104,743],[139,760],[188,727],[204,731],[267,780],[313,769],[412,806],[475,801],[540,830],[700,753],[761,787],[850,740],[867,749],[964,697]],night?'#665f7e':'#abc4ac',1.7);
  mountain([[45,788],[132,824],[245,779],[307,808],[329,797],[449,865],[504,840],[545,845],[674,805],[717,828],[804,811],[849,838],[972,778]],night?'#344967':'#78aaa0',1.2);
  // Low skyline and the layered waterfront, leaving both sides of the tower open.
  for(let layer=0;layer<2;layer++){
    let x=50;
    while(x<952){
      const w=11+rnd()*29, h=(20+rnd()**2*125)*(1-layer*.34), y=948-h;
      const side=layer?(night?'#132d48':'#34777a'):(night?'#254865':'#609999');
      const front=layer?(night?'#26405b':'#6fa6a0'):(night?'#44607a':'#90bcb1');
      rect(x,y,w,h+18,side);rect(x+w*.28,y,w*.72,h,front);
      if(h>67){rect(x+w*.11,y-6,w*.76,7,side);if(rnd()>.6)rect(x+w*.3,y-16,1.8,13,side)}
      for(let v=y+6;v<947;v+=7){
        const dark=rnd()>.51; if(night&&dark)continue;
        rect(x+w*.35,v,w*.52,1.5+(night?1:0),night?'#ffd397':'#e9edcd',night?.66:.49);
      }
      x+=w+2+rnd()*9;
    }
  }
  // Arcing roof of the waterfront sports centre.
  draw('M649 949Q757 852 925 933L930 951Z',night?'#2a4b62':'#458889');
  draw('M644 950Q771 861 927 937Q762 898 695 952Z',night?'#ffcc8a':'#fff5d9');
  for(let x=695;x<907;x+=12)draw('M'+x+' 946l16 -23',night?'#d3be9d':'#d2e0bb',2,.66);
  rect(60,952,880,252,gradient(952,end,night?[[0,'#37607a'],[1,'#0f263f']]:[[0,'#73b6af'],[1,'#2d8189']]));
  rect(62,954,880,4,night?'#e0a760':'#ebe6be');
  for(let i=0;i<325;i++){
    const x=49+rnd()*895,y=963+(rnd()**1.5)*233;
    const gold=Math.abs(x-sx)<(18+(y-962)*.6)*rnd()+20;
    rect(x,y,3+rnd()*(gold?29:50),.9+rnd()*2.5,gold?'#ffd189':rnd()>.3?'#e2f3df':'#155970',gold?.82:rnd()*.55);
  }
  function sail(x,y,k){
    ctx.save();ctx.translate(x,y);ctx.scale(k,k);
    draw('M-33 -4L33 -4L24 4H-20Z',night?'#efa466':'#143f4c');
    draw('M-4 -70L-4 -10L-28 -10Q-11 -31 -4 -70',night?'#d98a57':'#e7593a');
    draw('M0 -79Q20 -43 24 -10H0Z','#fcf7da');
    draw('M-40 11H31M0 17H22','#ffefce',2);ctx.restore();
  }
  sail(180,1050,.93);sail(852,1031,.71);sail(788,988,.32);
  ctx.restore();draw(arch,rule,1.65);
  // Title, vermilion seal, caption and circular cancellation mark.
  type(CFG.title,69,1319,'bold 113px '+serif,ink,7);
  const seal=new Path2D();seal.roundRect(329,1267,48,91,6);draw(seal,cinnabar);
  type('深',353,1292,'bold 36px '+serif,paper,0,'center');type('圳',353,1334,'bold 36px '+serif,paper,0,'center');
  rect(407,1264,1.7,101,rule,.72);
  type(CFG.place,439,1291,'600 39px '+serif,ink,3);
  type(CFG.text,439,1348,'italic 28px '+roman,rule,.15);
  ctx.save();ctx.translate(846,1313);ctx.rotate(-.17);
  disk(0,0,84,rule,3);disk(0,0,76,rule,1.6);
  const letter='SHENZHEN BAY';
  for(let j=0;j<letter.length;j++){
    ctx.save();ctx.rotate((j-(letter.length-1)/2)*.225);type(letter[j],0,-61,'bold 17px '+sans,rule,0,'center');ctx.restore();
  }
  draw('M-56 13H56M-33 22H33M-47 3H-28V-13H-20V3H-11Q-13 -20 0 -47Q13 -20 11 3H20V-20H29V3H47',rule,2.7);
  type('392.5 m',0,46,'bold 22px '+roman,rule,.5,'center');
  ctx.restore();
  // Printed ink granulation and paper fibres kept in physical card space.
  for(let i=0;i<51000;i++){
    const x=rnd()*1000,y=rnd()*height, d=rnd()*.96+.28;
    rect(x,y,d,d*(1+rnd()),rnd()>.49?'#fff8de':'#173a42',.028+.09*rnd());
  }
  return c;
}
