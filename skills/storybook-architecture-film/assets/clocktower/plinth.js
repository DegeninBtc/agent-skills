// A water gallery under the lifted castle. The underground level is imagined.
{
 const p=foot;
 box(p,0,.085,0,4.596,.15,3.736,'#376981',3);
 box(p,0,.941,-1.728,4.618,1.688,.237,'#354060',3);
 box(p,0,.191,.008,4.39,.059,3.612,'#549496',6,true,.32);
 box(p,0,1.797,0,4.77,.166,3.805,bone,3);
 for(const s of pair){
   box(p,s*3.331,.918,-.104,2.31,1.746,4.308,'#b2958a',3);
   for(const h of [.327,1.547])box(p,s*3.331,h,-.104,2.404,.146,4.408,bone,3);
   for(const i of [-1,0,1])pane(p,s*3.315+i*.655,.648,2.057,.23,.531,0,.867,deep);
   for(let i=0;i<3;i++)baluster(p,s*2.064,.126,-1.267+i*1.474,.142,1.596,bone);
 }
 for(let i=-3;i<=3;i++)arch(p,i*.53,.206,-1.596,.36,1.28,.091,'#5a6b8b',true,.674);
 for(let j=0;j<12;j++){
  const x=(j%2?-1:1)*(1.063+sin(j*16)*.651),z=-.754+cos(j*7)*.706,h=.52+.31*sin(j*4.5);
  let k=group(p,x,.21,z);k.rotation.z=sin(j*2.64)*.35;
  let c=['#9ecbd9','#bf96dc','#d4f4d1'][j%3];
  cyl(k,0,h/2,0,.119,.109,h,c,5,0,true,.63);
  cyl(k,0,h+.11,0,0,.119,.22,c,5,0,true,.76);
 }
 for(let i=-5;i<=5;i++)line(p,[[i*.34-.218,.239,1.5],[i*.34,.239,1.41],[i*.34+.177,.239,1.38]],ivory,.75);
 const boat=group(p,-.11,.324,.711);boat.rotation.y=-.29;
 orb(boat,0,0,0,.773,.144,.308,'#b76c44',true,.13,12);
 orb(boat,0,.066,0,.751,.122,.27,snow,true,.46,12);
 for(const s of pair){
  rod(boat,[s*.48,0,0],[s*.48,.611,0],.023,bronze);
  orb(boat,s*.48,.616,0,.053,.079,.058,shine,true,1.3);
 }
 orb(boat,0,.52,0,.595,.156,.371,jade,true,.068,12);
 fin(boat,0,.649,0,.229);
}
