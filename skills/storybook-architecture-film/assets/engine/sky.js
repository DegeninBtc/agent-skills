// Thin, translucent gouache trails on the night paper. Positions use absolute
// time, so the same illustration can also be rendered as a still.
function createSky(stage) {
  const sheet = document.createElement('canvas');
  sheet.className = 'sky';
  sheet.setAttribute('aria-hidden', 'true');
  sheet.style.cssText = 'position:absolute;inset:0;pointer-events:none;z-index:0;width:100%;height:100%';
  stage.appendChild(sheet);
  const ctx = sheet.getContext('2d');
  if (!ctx) return () => {};
  let seed = 194707;
  const random = () => (seed = (1664525 * seed + 1013904223) >>> 0) / 4294967296;
  const clamp = v => Math.max(0, Math.min(1, v));
  const ease = v => (v = clamp(v), v * v * (3 - 2 * v));
  const stars = Array.from({length:320}, (_,i) => ({
    x: random(), y: random(), a: .33 + random() * .56, p: random() * Math.PI * 2,
    size: i % 16 ? .32 + random() * .71 : 1.7 + random() * 1.7,
    ink: ['#ffedb6','#faf2db','#ccd6ff','#ffe3b1'][i%4]
  }));
  const gold = ['#f7c170','#ffecb1','#fff2cd','#ebb07c'];
  const rose = ['#ea99ad','#ffd4ad','#ffd9c6','#f3b8c9'];
  const iris = ['#9baff7','#dedaff','#d3b4f1','#a5d3ef'];
  const filmMode = !!document.getElementById('film');
  const cues = filmMode ? [
    [ 1,.445,.254,.181, 0,3.82,gold,rose,63],
    [-1,.480,.345,.159,-.79,3.57,iris,gold,51],
    [ 1,.608,.368,.118,-1.96,3.26,rose,iris,40],
    [-1,.345,.224,.124,-2.57,3.08,gold,rose,54],
    [ 1,.372,.318,.156,-3.94,3.67,iris,gold,60],
    [-1,.557,.263,.176,-4.19,3.56,gold,rose,64],
    [-1,.405,.372,.102,-4.67,2.62,rose,gold,36]
  ] : [
    // side, offset, height, spread, phase, duration, outer and inner wash
    [ 1, .382,.234,.141,2.00,4.15,gold,rose,44],
    [-1, .387,.384,.111,1.35,4.32,iris,gold,36],
    [ 1, .476,.405,.090,5.70,3.36,iris,rose,30],
    [-1, .316,.293,.092,4.20,3.68,rose,gold,32]
  ];
  const blooms = (settings.fireworks ? cues : []).map(([side, dx, dy, r, phase, life, edge, core, n]) => {
    const strokes = Array.from({length:n+13}, (_,i) => {
      const inner = i >= n, length = inner ? .24 + random() * .28 : .67 + random() * .35;
      const a = (i + random() * .68) * 2 * Math.PI / (inner ? 13 : n);
      return {
        x: Math.cos(a)*length, y: Math.sin(a)*length,
        drag: .33 + random() * .39, strength: .48 + random() * .50,
        p: random() * Math.PI * 2, width: .71 + random() * .8,
        color: (inner ? core : edge)[Math.floor(random()*4)],
        star: !inner && i % 11 === 3, broken: i % 3 === 0,
        end: .69 + .31 * random()
      };
    });
    return {side,dx,dy,r,phase,life,strokes,lead:edge[1]};
  });
  function fleck(x,y,r) {
    if (r < 1.45) {
      ctx.beginPath(); ctx.arc(x,y,r,0,Math.PI*2);ctx.fill();return;
    }
    ctx.beginPath();
    ctx.moveTo(x,y-r*1.37);
    ctx.quadraticCurveTo(x+r*.10,y-r*.12,x+r,y);
    ctx.quadraticCurveTo(x+r*.12,y+r*.08,x,y+r*1.37);
    ctx.quadraticCurveTo(x-r*.12,y+r*.14,x-r,y);
    ctx.quadraticCurveTo(x-r*.10,y-r*.12,x,y-r*1.37);
    ctx.fill();
  }
  function willow(x,y,r,b,t) {
    const age = filmMode ? t+b.phase : ((t + b.phase) % 6.8 + 6.8) % 6.8;
    if (age<0 || age > b.life) return;
    const u = (age - .62)/(b.life - .62);
    const weight = Math.max(.63, Math.min(1.85, r/79));
    // An ascending single brushstroke sheds flecks before it opens.
    if (age < .81) {
      ctx.fillStyle = ctx.strokeStyle = b.lead;
      const p = age / .62;
      for (let i=0; i<18; ++i) {
        const d = p - i*.026;
        if (d < 0 || d > 1) continue;
        const k = 1 - d;
        const sx = x - b.side * r * (.24*k + Math.sin(d*6)*.015);
        const sy = y + r * (1.48*k*k + .45*k);
        ctx.globalAlpha = (1-i/18)*.78*ease(d*5);
        if (i === 0) fleck(sx, sy, 2.65*weight);
        else fleck(sx + Math.sin(i*63.72)*.86, sy, .83*weight);
      }
    }
    if (u < 0) return;
    const progress = 1 - Math.pow(1-u,3.75);
    const prior = Math.max(0,u - (.058 + .24 * Math.sin(u*Math.PI)));
    const start = 1 - Math.pow(1-prior,3.75);
    for (const s of b.strokes) {
      if (u >= s.end) continue;
      const fall = r*s.drag;
      const tipX = x + r*s.x*progress;
      const tipY = y + r*s.y*progress + fall*u*u;
      const baseX = x + r*s.x*start;
      const baseY = y + r*s.y*start + fall*prior*prior;
      const alpha = Math.min(1,s.strength*1.35) * ease((s.end-u)*3.7) * ease(u*17);
      const mx = (baseX+tipX)/2 + .62*Math.sin(s.p) + .023*r*s.x;
      const my = (baseY+tipY)/2 - fall*(u-prior)*.33;
      ctx.fillStyle = ctx.strokeStyle = s.color;
      ctx.lineWidth = weight*s.width;
      ctx.globalAlpha = alpha*(s.broken ? .31 : .85);
      ctx.beginPath();ctx.moveTo(baseX,baseY);ctx.quadraticCurveTo(mx,my,tipX,tipY);ctx.stroke();
      ctx.globalAlpha = alpha * (.86 + .13*Math.sin(s.p + u*13));
      fleck(tipX,tipY,weight*(s.star ? 2.8 : .65 + s.width*.52));
      for (let i = 1; i <= (s.broken ? 6 : 3); i++) {
        const f = i * (s.broken ? .145 : .133);
        const g = 1-f;
        ctx.globalAlpha = alpha * g * .88;
        fleck(g*g*tipX + 2*g*f*mx + f*f*baseX + Math.sin(s.p*3+i)*.8,
              g*g*tipY + 2*g*f*my + f*f*baseY + Math.sin(s.p+i)*.72, weight*.72);
      }
    }
    ctx.fillStyle = '#fff0bc';ctx.globalAlpha = .95*ease(1-4*u);fleck(x,y,4*weight);
  }
  let lastW = 0, lastH = 0, lastX = 0, lastT = -1, lastAlpha = -1;
  return function paintSky(w,h,cx,night,time,reducedMotion) {
    const a = Math.round(ease((night-.18)/.79)*1000)/1000;
    if (lastAlpha !== a) {sheet.style.opacity = a;lastAlpha = a;}
    if (!a || w < 1 || h < 1) return;
    const t = reducedMotion ? 0 : time;
    const resize = w !== lastW || h !== lastH;
    if (!resize && Math.abs(cx - lastX)<.5 && Math.abs(t - lastT)<.025) return;
    if (resize) {
      const dpr = Math.min(window.devicePixelRatio || 1, 2, 2800/Math.max(w,h));
      sheet.width = Math.round(w*dpr);sheet.height = Math.round(h*dpr);
      ctx.setTransform(sheet.width/w,0,0,sheet.height/h,0,0);
      ctx.lineCap = 'round';
      lastW = w;lastH = h;
    }
    lastX = cx;lastT = t;
    ctx.clearRect(0,0,w,h);
    const count = Math.min(stars.length,Math.ceil(w*h/6500));
    for (let i=0;i<count;++i) {
      const s = stars[i];
      ctx.globalAlpha = s.a * (.79+.20*Math.sin(s.p+t*.95)) * (1 - ease((s.y-.63)*3.8));
      ctx.fillStyle = s.ink;
      fleck(s.x*w,s.y*h,s.size);
    }
    const scale = Math.min(h,w*.84);
    for (const b of blooms) {
      const room = b.side > 0 ? w-cx : cx;
      const r = Math.min(b.r*scale,room*.29);
      if (r<13) continue;
      const x = cx + b.side * Math.min(room-r-8,scale*b.dx);
      let y = Math.max(b.dy*h, r+8);
      if (!filmMode && b.side<0 && x-r<360) y = Math.max(y,Math.min(212,h*.34)+.87*r);
      if (w<600) y = Math.max(y,h*.26+r*.78);
      willow(x,y,r,b,t);
    }
    ctx.globalAlpha = 1;
  };
}
