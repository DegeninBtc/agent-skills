// Compact controls stay clear of both the printed caption and the standing model.
const bar = document.createElement('div'); bar.id='cardui';
bar.innerHTML='<div id="tools"><button id="light"></button><button id="detail"></button><button id="home" aria-label="复位" title="复位"></button></div><button id="cardbtn"></button>';
document.body.appendChild(bar);
const cbtn=document.getElementById('cardbtn'), lightbtn=document.getElementById('light'), detail=document.getElementById('detail'), home=document.getElementById('home');
const glyph=(d)=>'<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="'+d+'"/></svg>';
const marks={
  open:'M2 14l10 5 10-5M2 18l10 5 10-5M6 13l6 3 6-3M12 12V2M8 6l4-4 4 4',
  close:'M2 14l10 5 10-5M2 18l10 5 10-5M12 1v12M8 9l4 4 4-4',
  next:'M16 16l5 5M18 10.5a7.5 7.5 0 1 1-15 0 7.5 7.5 0 1 1 15 0ZM7.5 10.5h6M10.5 7.5v6',
  reset:'M3 10a9 9 0 1 1 2 8M3 4v6h6',
  moon:'M20.8 14A9.2 9.2 0 0 1 10 3.2 9.3 9.3 0 1 0 20.8 14ZM17 2v6M14 5h6',
  sun:'M17 12a5 5 0 1 1-10 0 5 5 0 1 1 10 0ZM12 1v2M12 21v2M1 12h2M21 12h2M4 4l1.5 1.5M18.5 18.5L20 20M4 20l1.5-1.5M18.5 5.5L20 4'
};
let focus=0;
function cardUI(){
  const live=BK.mode==='live', print=BK.mode==='print', active=live||print;
  html.classList.toggle('night',ui.st.night);
  html.dataset.mode=BK.mode;
  bar.querySelector('#tools').hidden=!live;
  cbtn.innerHTML=glyph(live||BK.mode==='folding'?marks.close:marks.open)+(live?'收起':print?'展开立体卡':BK.mode==='raising'?'正在展开':'正在收起');
  cbtn.disabled=!active;
  lightbtn.innerHTML=glyph(ui.st.night?marks.sun:marks.moon)+(ui.st.night?'日景':'夜景');
  detail.innerHTML=glyph(marks.next)+['塔冠','入口','全景'][focus];
  home.innerHTML=glyph(marks.reset);
}
function jump(which){
  if(BK.busy)return;
  focus=which;
  const live=BK.mode==='live';
  const z=which===1?342:54;
  const view=which ? {yaw:which===1?24:6,pitch:which===1?10:12,tgt:[0,0,z],
    dist:Math.max(which===1?148:151,(which===1?88:201)/ASP())/(2*TAN())} : live?VIEWS.show():VIEWS.print();
  flyTo(view,.84);
  cardUI();
}
function changeLight(){
  if(BK.busy)return;
  ui.st.night=!ui.st.night;
  cardUI();GL.retexture();ui.render();
}
cbtn.onclick=()=>{focus=0;if(BK.mode==='print')raise();else fold()};
detail.onclick=()=>jump((focus+1)%3);home.onclick=()=>jump(0);
lightbtn.onclick=changeLight;
addEventListener('keydown',e=>{
  if(BK.busy||EMBED||e.metaKey||e.ctrlKey||e.altKey||e.repeat) return;
  if(e.key==='Escape')jump(0);
  if(e.code==='KeyN')changeLight();
  if(e.code==='Space' && !e.target.closest('button')){e.preventDefault();cbtn.click();}
});
fig.addEventListener('dblclick',e=>{e.stopImmediatePropagation();jump(0)},true);
const identity=document.createElement('div');
identity.id='caption';
identity.innerHTML='<span>深圳湾</span><div>春笋<small>中国华润大厦</small></div>';
bar.before(identity);
const gesture=document.createElement('div');
gesture.id='gesture';gesture.innerHTML='拖动旋转<span></span>滚轮缩放';
bar.after(gesture);
