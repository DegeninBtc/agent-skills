// The gate court, recessed arch and clock.
{
 const a=group(facade,0,0,2.798);
 box(a,0,.038,-.568,2.6,.071,1.27,bone,3,.47);
 for(const s of pair){
  box(a,s*1.125,.77,-.527,.518,1.544,1.15,pink,3);
  box(a,s*.896,.62,-.47,.158,1.24,1.083,ivory,3);
  box(a,s*.89,.16,.061,.21,.287,.23,bone,3);
  box(a,s*.89,1.23,.073,.256,.145,.248,snow);
  baluster(a,s*.958,.225,.139,.085,1.03,snow);
  box(a,s*.842,.599,-.769,.049,1.18,.455,'#865244',2);
  for(let j=0;j<3;j++)box(a,s*.815,.197+j*.42,-.768,.028,.055,.46,gold,0,false);
 }
 const arc=(th,r)=>[cos(th)*r,1.2+sin(th)*r];
 const path=[[-1.32,1.28],[-1.32,2.66],[1.32,2.66],[1.32,1.28]];
 for(let i=0;i<=20;i++)path.push(arc(i*PI/20,.84));
 polygon(a,path,-1.095,1.146,pink,3,.46);
 for(let j=0;j<15;j++){
  const t=j*PI/15,t1=(j+1)*PI/15,r=j===7?1.12:1.021;
  polygon(a,[arc(t,.815),arc(t1,.815),arc(t1,r),arc(t,r)],.055,j===7?.148:.088,j%3?snow:bone,0,.54);
 }
 for(const r of [.772,.802,1.048])line(a,Array.from({length:37},(_,i)=>[...arc(i*PI/36,r),.147]),sepia,.78);
 arch(a,0,.03,-1.06,1.75,2.02,.045,'#513c40',.65,.37);
 for(let i=-2;i<=2;i++)arch(a,i*.295,.123,-1,.207,1.31-abs(i)*.14,.044,'#8f624e',false,.56);
 rod(a,[0,1.935,-.23],[0,1.63,-.23],.022,bronze);
 orb(a,0,1.597,-.23,.117,.167,.117,shine,true,1.7);
 cornice(a,0,2.315,-.5,2.78,1.235);
 rail(a,0,2.42,.15,2.84,.317);
 // An enamel escutcheon over the doorway.
 polygon(a,[[-.206,2.572],[.206,2.572],[.157,2.296],[0,2.17],[-.157,2.296]],.19,.053,gold,0,.75);
 star(a,0,2.415,.265,.138,snow,6);
 const j=group(crown,0,2.58,1.935);
 box(j,0,1.03,0,2.66,2.1,.59,pink2,3);
 cornice(j,0,.773,0,2.731,.68,.73);
 for(let i=-2;i<=2;i++)pane(j,i*.445,.169,.298,.253,.527,1,.8,glass);
 for(const s of pair){
   box(j,s*1.238,1.118,.31,.143,2.35,.175,ivory,3,.63);
   box(j,s*1.238,2.30,.31,.249,.132,.245,snow);
   fin(j,s*1.238,2.33,.31,.536);
   pane(j,s*.83,.978,.29,.28,.844,2,1);
 }
 mansard(j,0,-.218,2.089,2.9,1.395,1.17,1.58,.46,navy);
 rail(j,0,3.269,.036,1.53,.18);
 for(const s of pair)fin(j,s*.796,3.269,.032,.57);
 arch(j,0,.765,.295,1.235,1.673,.164,ivory,.65);
 arch(j,0,.88,.461,.994,1.366,.034,deep,.47);
 for(const s of pair)pane(j,s*.215,.927,.491,.31,.98,1,.92,glass);
 disc(j,0,2.02,.52,.15,.056,sea,.92);star(j,0,2.022,.562,.124,ivory,6);
 for(const s of pair){
  baluster(j,s*.602,.819,.5,.073,1.414,ivory);
  rod(j,[s*.853,2.052,.457],[s*.303,2.88,.457],.054,ivory,true);
 }
 polygon(j,[[-.84,2.097],[-.469,2.63],[0,3.105],[.469,2.63],[.84,2.097]],.276,.158,peach,3);
 const clk=group(j,0,2.608,.46);
 disc(clk,0,0,0,.465,.15,ivory);disc(clk,0,0,.098,.411,.084,gold);disc(clk,0,0,.146,.343,.034,snow,.82,32);
 hoop(clk,0,0,.17,.318,.014,sepia);
 for(let i=0;i<12;i++){
   const t=i*PI/6;
   rod(clk,[sin(t)*.241,cos(t)*.241,.176],[sin(t)*.298,cos(t)*.298,.176],.014,sepia);
 }
 rod(clk,[0,0,.188],[.201,.127,.188],.022,sepia);
 rod(clk,[0,0,.189],[-.152,.095,.189],.024,sepia);
 disc(clk,0,0,.19,.045,.038,bronze,0,9,false);
 for(const s of pair)fin(clk,s*.339,.296,0,.39);
 fin(clk,0,.419,0,.604);
 for(const s of pair){
   const roofGate=drum(s<0?entryL:entryR,s*1.593,2.363,.008,.638,2.975,s<0?pink:pink2);
   cone(roofGate,2.982,.771,1.733,slate,1);
 }
}
// Principal apartments with a secondary elevation on the garden side.
box(base,0,.044,0,4.72,.11,3.66,bone,3);
box(keep,0,2.438,-.044,4.494,4.79,3.43,pink2,3);
// Façade revealed when the gate assembly moves away.
for(const s of pair){
 const side=group(keep,s*2.251,0,0);side.rotation.y=s*PI/2;
 for(const y of [.60,2.935]){
   for(let j=-1;j<=1;j++)pane(side,j*.92,y,0,.426,1.17,2);
   pane(keep,s*1.422,y,1.681,.497,1.364,2);
 }
 box(keep,s*2.014,2.39,1.689,.111,4.689,.12,ivory,3);
}
arch(keep,0,.091,1.68,1.706,2.095,.055,ivory,.7);
arch(keep,0,.091,1.741,1.498,2.007,.055,'#624746',.62,.36);
for(let i=-2;i<=2;i++)arch(keep,i*.253,.126,1.806,.214,1.672-abs(i)*.128,.035,'#946551',false,.37);
pane(keep,0,2.93,1.682,.794,1.431,2);
for(const y of [.352,2.597,4.76])cornice(keep,0,y,-.04,4.575,3.491);
{
 const a=group(keep,0,0,-1.816);a.rotation.y=PI;
 box(a,0,2.39,.373,3.47,4.78,.891,pink,3);
 for(const h of [.286,2.375,4.674])cornice(a,0,h,.38,3.55,.972);
 for(const s of pair)for(const x of [.62,1.47]){
  const j=group(a,s*x,0,.876);
  box(j,0,2.417,0,.16,4.734,.145,peach,3);
  for(const y of [0,2.54])baluster(j,0,y,.094,.076,2.122);
  box(j,0,4.85,0,.29,.295,.317,bone);
  fin(j,0,4.977,0,.59);
 }
 for(const i of [-1,0,1]){
  pane(a,i*1.02,.373,.829,.663,1.531,2,1);
  pane(a,i*1.02,2.852,.829,.58,1.382,2,1);
 }
 box(a,0,2.444,.943,3.423,.137,.638,bone);
 rail(a,0,2.546,1.195,3.33,.39);
 mansard(a,0,.352,4.832,3.86,1.23,1.154,2.46,.438,slate);
 for(const i of [-1,0,1])dormer(a,i*.963,4.882,.894,.449);
}
{
 const a=group(upper,0,4.866,-.024);
 box(a,0,.736,0,3.772,1.509,3.065,peach,3);
 cornice(a,0,1.531,0,3.835,3.122);
 for(const s of pair){
  if(s>0)for(let j=-2;j<=2;j++)pane(a,j*.656,.351,1.542,.295,.764,1);
  const f=group(a,s*1.907,0,0);f.rotation.y=s*PI/2;
  for(let j=-1;j<=1;j++)pane(f,j*.84,.317,.009,.413,.831,2);
  rail(f,0,1.649,0,3.19,.327);
 }
 for(let i=-7;i<=7;i++)box(a,i*.247,1.387,1.57,.11,.185,.108,bone,0,.4);
 rail(a,0,1.653,1.594,3.84,.243);
 rail(a,0,1.653,-1.598,3.84,.244);
 mansard(a,-.37,.263,1.64,2.153,2.12,1.066,1.136,.78,navy);
 dormer(a,-.39,1.709,1.24,.668);
}
// Wings: a belvedere and a French roof on opposite sides.
for(const s of pair){
 const wing=part(s<0?'西翼':'东翼',s<0?-8.15:5.15,1.28,-.71);
 const top=part(s<0?'西翼屋盖':'东翼屋盖',s<0?-8.15:5.15,3.52,-.71);
 const a=group(wing,s*3.052,0,-.133),b=group(top,s*3.052,0,-.133);
 box(a,0,1.841,0,1.934,3.682,3.776,s>0?pink2:pink,3);
 box(a,0,.192,0,2.062,.391,3.894,bone,3);
 for(const y of [.394,1.874,3.68])cornice(a,0,y,0,1.963,3.836);
 for(let i=0;i<4;i++){
  const f=group(a,0,0,0);f.rotation.y=i*PI/2;
  const d=i%2?.972:1.894,w=i%2?3.769:1.934,n=i%2?4:2;
  for(let j=0;j<n;j++){
   const x=(j-(n-1)*.5)*w/n;
   pane(f,x,.441,d,.533,1.159,2,.927,j%2?glass:deep);
   pane(f,x,2.192,d,.448,1.05,2,1);
   for(const k of pair)box(f,x+.174*k,3.485,d,.092,.141,.112,ivory,0,false);
  }
  for(let j=0;j<=n;j++){
   let x=(j-n*.5)*w/n;
   baluster(f,x,.25,d+.145,.084,1.556);
   box(f,x,.211,d+.145,.197,.271,.17,snow,3,.46);
   if(j===0||j===n){
     box(f,x,2.816,d+.04,.166,1.71,.172,peach,3);
     for(let y=2.18;y<=3.39;y+=.315)box(f,x,y,d+.105,.184,.137,.104,bone,0,.27);
   }
  }
  box(f,0,1.843,d+.114,w+.187,.113,.403,bone);
  rail(f,0,1.91,d+.265,w+.143,.246);
 }
 mansard(b,0,0,3.786,2.193,4.037,.924,1.216,2.821,slate);
 for(const i of pair){
   const j=group(b);j.rotation.y=i*PI/2;
   for(const k of [-1,0,1])dormer(j,k*1.037,3.818,1.014);
   dormer(b,i*.473,3.812,1.906);
 }
 // Narrow chimneys and a chain of carved pots along the parapet.
 for(const i of pair){
  box(b,i*.802,4.413,1.478,.191,1.34,.246,pink2,3);
  box(b,i*.802,5.065,1.478,.266,.12,.303,ivory);
  fin(b,i*.802,5.1,1.478,.368);
 }
 const t=group(b,0,4.24,s<0?.268:-.965);
 if(s>0){
  oct(t,.777,.817,1.554,pink,3);
  belt(t,.47,.854,.108,bone,8);belt(t,1.4,.879,.114,ivory,8);
  radial(t,8,.759,.65,j=>pane(j,0,0,0,.245,.586,1));
  oct(t,1.752,.719,.594,peach,3);
  radial(t,8,.673,1.752,j=>{disc(j,0,0,.013,.161,.061,ivory);disc(j,0,0,.054,.111,.038,deep,.855)});
  belt(t,2.067,.843,.109,bone,8);dome(t,2.131,.832,.792);
  lantern(t,2.913,.269,.494);dome(t,3.385,.286,.301,sea);fin(t,0,3.663,0,.615);
 }else{
  box(t,0,.347,0,1.61,.701,1.81,pink2,3);
  cornice(t,0,.675,0,1.661,1.854);
  mansard(t,0,0,.77,1.902,2.062,1.935,.823,.902,navy);
  for(let i=0;i<4;i++){
    const j=group(t);j.rotation.y=i*PI/2;
    dormer(j,0,.84,.9,.48);rail(j,0,2.724,.446,.845,.211);
    fin(j,.41,2.725,.442,.56);star(j,0,1.837,.744,.114,gold);
  }
  fin(t,0,2.725,0,.89);
 }
 const out=drum(wing,s*4.014,-1.86,0,.638,3.25);
 cone(out,3.25,.782,1.959,slate);
 const oriel=group(b,-s*.872,3.22,1.274);
 cyl(oriel,0,.2,0,.292,.067,.4,bone,14,3);
 lantern(oriel,.39,.314,.857);cone(oriel,1.234,.387,1.143,navy);
}
// Slender watch turrets on the shoulders of the staircase.
for(const s of pair){
 const little=group(upper,s*1.769,5.253,s<0?.68:-1.041);
 cyl(little,0,.27,0,.313,.079,.54,bone,12,0,true);
 cyl(little,0,.938,0,.294,.294,.82,pink,12,3);
 belt(little,.52,.319,.107);belt(little,1.363,.359,.083);
 lantern(little,1.368,.304,.604);
 cone(little,1.979,.386,s<0?1.214:.943,s<0?slate:jade);
}
// Disparate summit silhouettes: fluted ivory tower, enamel lattice spire, jade cupola.
{
 const a=group(peak,1.054,6.484,-.434);
 oct(a,.609,.776,1.222,pink,3);
 belt(a,.09,.856,.147,bone,8);belt(a,1.192,.905,.138,ivory,8);
 oct(a,1.771,.736,1.066,ivory,3);
 belt(a,2.24,.799,.131,ivory,8);
 oct(a,3.159,.587,1.801,bone,0,.54);
 radial(a,8,.545,0,j=>{
  box(j,0,1.724,.138,.323,.689,.048,peach,3,.38);
  arch(j,0,2.49,-.006,.258,1.304,.037,peach,.49);
  arch(j,0,2.534,.039,.163,1.17,.013,ash,.35,.294);
  baluster(j,.213,2.301,.008,.056,1.66);
  box(j,.198,1.778,.124,.077,.897,.13,snow,0,false);
 });
 belt(a,2.403,.652,.066,snow,8);belt(a,3.961,.676,.137,ivory,8);
 radial(a,16,.636,4.086,j=>box(j,0,0,0,.091,.248,.15,ivory,0,.49));
 belt(a,4.214,.796,.133,bone,8);belt(a,4.313,.834,.077,snow,8);
 lantern(a,4.353,.652,.643);
 radial(a,8,.718,4.332,j=>rail(j,0,0,0,.579,.202));
 dome(a,4.978,.677,.57);
 radial(a,4,.567,4.946,j=>{cone(j,0,.101,.52,jade);},PI/4);
 lantern(a,5.496,.273,.574);
 roof(a,6.034,.324,1.308,[[0,1],[.1,.762],[1,.022]],[jade,petrol],12,6,4);
 fin(a,0,7.275,0,.479);
 // The peony and its two streams of stars are independent pieces.
 const f=group(jewel,1.054,13.988,-.434);
 rod(f,[0,-.39,0],[0,.237,0],.025,bronze);
 for(const [n,r,h,v] of [[8,.196,.05,.139],[7,.125,.127,.158],[5,.064,.185,.139]]){
  radial(f,n,r,h,(j,i)=>{const petal=orb(j,0,0,0,.088,v,.053,i%2?gold:shine,false,.383,8);petal.rotation.x=.793;
     line(j,[[-.058,-.047,-.027],[0,-.114,-.071],[.06,.003,.011],[0,.106,.089],[-.064,.065,.055]],bronze,.71)});
 }
 star(f,0,.092,.209,.095,snow);
 for(const s of pair){
  let points=[];for(let i=0;i<14;i++){let q=i/13;points.push([s*(.072+.568*q),-.023-q*q*(s===1?.812:.512),.01+.086*q])}
  line(f,points,bronze,.97);for(const i of [4,8,13])star(f,...points[i],i===13?.101:.065,gold);
 }
}
{
 const a=group(turret,-.85,6.327,-.725);
 oct(a,1.098,.607,2.193,pink,3,.53,20);
 belt(a,.21,.685,.123);belt(a,1.2,.634,.101);belt(a,2.16,.651,.137);
 radial(a,8,.589,1.429,j=>pane(j,0,0,0,.165,.491,0));
 cyl(a,0,2.488,0,.758,.61,.51,pink2,20,3);
 for(const h of [2.337,2.642,2.811])belt(a,h,h<2.55?.71:.805,.092,h===2.642?gold:ivory);
 radial(a,18,.731,2.549,j=>box(j,0,0,0,.089,.168,.116,bone,0,.38));
 cone(a,2.842,.835,2.686,navy,1);
 star(a,0,6.028,.021,.177,shine,8);
 const b=group(westSpire,-3.485,4.418,-1.436);
 oct(b,2.052,.489,4.168,pink,3);
 for(const y of [.31,2.1,3.946])belt(b,y,.542,.13,ivory,8);
 radial(b,8,.454,.04,j=>{
   box(j,.17,2.079,.017,.062,3.76,.075,peach,3,.39);
   pane(j,0,2.436,0,.154,.881,0);pane(j,0,1.028,0,.134,.512,0)
 });
 lantern(b,4.09,.536,.69);dome(b,4.747,.583,.624);
 lantern(b,5.352,.314,.719);
 roof(b,6.012,.361,.607,[[0,.88],[.214,1],[.46,.986],[.8,.641],[1,.178]],[petrol,jade,sea,jade],16,8,4);
 fin(b,0,6.591,0,1.066,true);
}
