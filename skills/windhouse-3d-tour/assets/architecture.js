// All coordinates use 60 scene units per metre. Adjacent rooms meet at wall axes.
function buildArchitecture(cfg) {
  const H = cfg.ceiling || 178
  const pick = a => a[Math.floor(rng() * a.length)]
  const oak = ['#ca8753','#d99760','#d79a6b','#dba16c','#c78959','#cf8f59']
  const clay = ['#e5d5bb','#ddc8a9','#e3ceb0','#eadabf']
  const glaze = ['#a8bfb2','#b3c5b7','#bcd0c1','#c2d3c7']
  const sides = [-1, 1]

  function floorAndCeiling(room) {
    const [x0,z0,x1,z1] = room.rect
    const w = x1-x0, d = z1-z0
    const cx = (x0+x1)/2, cz = (z0+z1)/2
    const wet = room.floor === 'bath', timber = !wet && room.floor !== 'tile'
    const pitch = timber ? 12 : wet ? 16 : 22
    const nx = Math.max(1, Math.round(w/pitch))
    const nz = Math.max(1, Math.round(d/pitch))
    const dx = w/nx
    box(main,cx,-4.45,cz,w,7.9,d,timber?'walnut':'#ad9d83')
    for (let i=0; i<nx; ++i) {
      let z = z0
      for (let j=0; z<z1-.001; ++j) {
        let len = timber ? (j ? 93+rng()*65 : 29+(i*43)%119) : d/nz
        if (z1-z < len+(timber ? 20 : .01)) len = z1-z
        const gap = Math.min(timber ? .105 : .23, dx*.15, len*.15)
        const tone = pick(timber ? oak : wet ? glaze : clay)
        const board = box(main,x0+(i+.5)*dx,-.28,z+len*.5,dx-gap,.56,len-gap,tone)
        board.userData.mode = timber ? 6 : 0
        z += len
      }
    }
    box(ceiling,cx,H+3,cz,w,6,d,'#fff2d9')
    // Short spans get simple plaster, larger spaces a small set of exposed joists.
    if (timber && Math.min(w,d)>168 && H>146) {
      const alongX = w<d
      const count = Math.floor(Math.max(w,d)/175)
      const span = Math.min(w,d)-4
      const frame = group(ceiling,cx,H,cz,alongX?0:Math.PI/2)
      for (let i=1; i<=count; ++i) {
        const at = (i/(count+1)-.5)*Math.max(w,d)
        box(frame,0,-5,at,span,10,10,'wood',.55)
        box(frame,0,-10.4,at,span,1.4,11,'teak',.32)
      }
    }
  }

  function solid(g,L,t) {
    box(g,0,H*.5,0,L,H,t,'plaster')
    box(g,0,4,0,L,8,t+2,'teak')
    box(g,0,8.5,0,L,1.3,t+2.55,'oak')
    box(g,0,H-4.65,0,L,9.3,t+2.8,'wood')
    box(g,0,H-10,0,L,1.8,t+3.6,'walnut')
    const bays = Math.max(1,Math.ceil(L/166))
    if (L>88) for(let j=1;j<bays;j++) {
      box(g,L*(j/bays-.5),H*.5,0,5.8,H-12,t+1.1,'wood')
    }
  }

  function portal(g,L,t,entry) {
    const lintel = Math.min(H*.85,145), frame = Math.min(3.4,L*.07)
    box(g,0,(H+lintel)*.5,0,L,H-lintel,t,'plaster')
    box(g,0,H-4.65,0,L,9.3,t+2.8,'wood')
    box(g,0,lintel,0,L,5.7,t+2.4,'teak')
    box(g,0,lintel+3.2,0,L,1.6,t+3.1,'oak')
    for (const a of sides) {
      const u = a*(L-frame)*.5
      box(g,u,lintel*.5,0,frame,lintel,t+2.7,'wood')
      box(g,u,lintel-5,0,frame+.95,6,t+3.8,'teak',.38)
      box(g,u,5.5,0,frame+.85,11,t+3.3,'walnut',.38)
    }
    box(g,0,.39,0,L,.78,t,'oak')
    if (!entry) return
    const w=L-2*frame, depth=Math.min(t*.65,5), face=depth*.5
    box(g,0,lintel*.5,0,w,lintel,depth,'walnut')
    for (let a of sides) {
      const u = w*.22*a
      for(let [y,h] of [[.24,.35],[.705,.455]]) {
        box(g,u,lintel*y,face+.45,w*.405,h*lintel,1.3,'oak',.35)
        box(g,u,lintel*y,face+1.11,w*.355,h*lintel-3.1,1.1,'teak',.34)
        box(g,u,lintel*y,face+1.74,w*.305,h*lintel-6,.85,'sage',.31)
      }
    }
    box(g,0,lintel*.448,face+.8,w*.30,4.2,1.85,'brass',.4)
    box(g,0,lintel*.448,face+1.85,w*.25,1.2,.65,'walnut')
    const pull=Math.min(w*.36,w*.5-1)
    box(g,pull,lintel*.44,face+2.7,3.1,12,1.2,'brass',.42)
    ball(g,pull,lintel*.45,face+4.6,2.3,2.3,2.5,'brass')
    ball(g,0,lintel*.69,face+.3,1.6,1.6,1,'brass')
  }

  function drapes(g,L,t,b,top) {
    const z = t/2+4.6
    const panels = Math.max(2,Math.floor(L/210)+1)
    const width = Math.min(14,L*.12)
    const tie = b+(top-b)*.335, bar = top+4.3
    rod(g,[-L/2,bar,z],[L/2,bar,z],.86,'brass')
    for (const a of sides) ball(g,a*(L/2-1),bar,z,1.8,1.8,1.8,'brass')
    for(let i=0;i<panels;i++) {
      const mid=(i/(panels-1)-.5)*(L-width*2-4)
      for(let j=-3;j<=3;j++) {
        const u=j*width/3.4, fz=z+1.25*Math.cos(j*2.6)
        const tone=j%2?'#efd7ad':'#fff0d1'
        // Two tapered runs of rounded linen meet behind the tieback.
        for(const [x1,y1,x2,y2] of [[u,bar-1.3,u*.59,tie],[u*.59,tie,u*.94,b+1.8]]) {
          const piece=box(g,mid+(x1+x2)*.5,(y1+y2)*.5,fz,width*.337,y1-y2+.3,3.65,tone,1.55)
          piece.rotation.z=Math.atan2(x2-x1,y1-y2)
        }
        if (j%2===0) {
          const ring=torus(g,mid+u,bar,z,1.78,.32,'brass')
          ring.rotation.z=Math.PI/2
        }
      }
      box(g,mid,tie,z,width*1.47,4.3,7.5,'caramel',1.3)
      ball(g,mid+1.5,tie,z+4.1,1.32,1.32,1.07,'brass')
    }
  }

  function windowBay(g,L,t,high) {
    const b=high ? H*.39 : Math.min(9,H*.08)
    const top=H-Math.min(16,H*.11)
    const h=top-b
    box(g,0,b/2,0,L,b,t,'plaster')
    box(g,0,b,0,L,3,t+4,'wood',.48)
    box(g,0,(H+top)*.5,0,L,H-top,t,'teak')
    box(g,0,top-.45,0,L,2.6,t+2.6,'oak')
    const n=Math.max(1,Math.round(L/66)), post=Math.min(L*.13,4)
    for (let i=0;i<=n;i++) {
      const u=(i/n-.5)*(L-post)
      box(g,u,b+h/2,0,post,h,t*.68,'teak')
      box(g,u,b+h/2,0,post*.52,h,t*.85,'wood')
      if(i && L/n>48) box(g,u-(L-post)/(2*n),b+h/2,0,1.27,h,2.2,'wood')
    }
    for(const frac of high?[.76]:[.18,.805])
      box(g,0,b+frac*h,0,L,2.34,4.45,'teak')
    if(!high && L>=88) drapes(g,L,t,b,top)
  }

  for (const room of cfg.rooms) floorAndCeiling(room)
  for (const wall of cfg.walls) {
    const [x1,z1,x2,z2]=wall.line
    const L=Math.hypot(x2-x1,z2-z1), t=wall.thickness??10
    if(wall.type==='opening')continue
    if (!(L>0 && t>0) || (x1!==x2 && z1!==z2)) throw new Error('Invalid wall '+wall.line)
    // Local +Z faces the room regardless of endpoint order.
    const g=group(shell,(x1+x2)/2,0,(z1+z2)/2,(x1===x2?Math.PI/2:0)+(wall.side===-1?Math.PI:0))
    switch(wall.type??'wall') {
      case 'wall': solid(g,L,t);break
      case 'door': case 'entry': portal(g,L,t,wall.type==='entry');break
      case 'window': case 'high': windowBay(g,L,t,wall.type==='high');break
      default: throw new Error('Unknown wall type '+wall.type)
    }
  }
}
