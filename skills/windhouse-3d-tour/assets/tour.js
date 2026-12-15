const N=cfg.stops.length, SECONDS=cfg.seconds, INTRO=cfg.intro
const stations=cfg.stops.map(s=>[s.name,s.text,s.from,s.to])
const saturate=t=>Math.max(0,Math.min(1,t))
function tourPose(i,t){
 const {from,to}=cfg.stops[i]
 const u=t*(.5+.5*t*(3-2*t))
 return from.map((a,k)=>a+(to[k]-a)*u)
}
function setTime(t){
 uni.dusk.value=saturate(1-Math.abs(1-t))
 uni.night.value=saturate(t-1)
}
function setPose(pose){
 camera.position.set(...pose.slice(0,3));camera.lookAt(...pose.slice(3,6))
}
function guideLight(i,t){
 const [a,b]=cfg.stops[i].light
 return a+(b-a)*t
}
