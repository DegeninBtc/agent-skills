#!/usr/bin/env node
'use strict';
// Deterministic rendering of a self-contained windhouse-3d-tour HTML. Node 18+.
const fs = require('node:fs');
const path = require('node:path');
const { pathToFileURL } = require('node:url');
const { parseArgs } = require('node:util');
const { spawn, spawnSync } = require('node:child_process');
const { once } = require('node:events');
const usage = 'node render.cjs <tour.html> (--qa <目录> | --video <成片.mp4>) [--audio <配乐>] [--fps 30] [--width 1920] [--height 1080]';

function cli() {
  const options = { help: {type:'boolean', short:'h'} };
  for (const key of ['qa','video','audio','fps','width','height']) options[key] = { type:'string' };
  const { values:o, positionals } = parseArgs({ allowPositionals:true, options });
  if (o.help) {
    console.log(usage + '\nQA 输出无字幕的俯视、片头及各站首中尾画面。视频默认静音。用 CHROME_PATH 指定 Chrome 或 Chromium。');
    return;
  }
  if (positionals.length !== 1 || !!o.qa === !!o.video || (o.qa && o.audio)) throw Error(usage);
  o.html = path.resolve(positionals[0]);
  for (const key of ['audio','qa','video']) if (o[key]) o[key] = path.resolve(o[key]);
  for (const file of [o.html,o.audio].filter(Boolean)) {
    if (!fs.statSync(file).isFile()) throw Error('需要文件：' + file);
  }
  o.width = Number(o.width ?? (o.qa ? 1280 : 1920));
  o.height = Number(o.height ?? (o.qa ? 720 : 1080));
  o.fps = Number(o.fps ?? 30);
  if (![o.width,o.height].every(n=>Number.isInteger(n) && n > 0 && (!o.video || n%2 === 0))) {
    throw Error('宽高必须为正整数，视频宽高需为偶数');
  }
  if (!Number.isFinite(o.fps) || o.fps <= 0) throw Error('帧率必须为正数');
  if (o.video) {
    if (path.extname(o.video).toLowerCase() !== '.mp4' || [o.html,o.audio].includes(o.video)) throw Error('请指定独立的 .mp4 输出文件');
    if (spawnSync('ffmpeg', ['-version'], {stdio:'ignore'}).status !== 0) throw Error('视频导出需要 PATH 中可运行的 FFmpeg');
  }
  fs.mkdirSync(o.qa || path.dirname(o.video), {recursive:true});
  return o;
}

async function launch() {
  let chromium;
  for (const name of ['playwright','playwright-core']) {
    try { chromium = require(require.resolve(name, {paths:[process.cwd(), __dirname]})).chromium; break; }
    catch (e) { if (e.code !== 'MODULE_NOT_FOUND') throw e; }
  }
  if (!chromium) throw Error('当前工作目录未找到 Playwright。可在独立项目目录运行 npm install --no-save playwright-core 并使用已安装的 Chrome');
  const candidates = [
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    '/Applications/Chromium.app/Contents/MacOS/Chromium',
    '/usr/bin/google-chrome','/usr/bin/chromium','/usr/bin/chromium-browser','/snap/bin/chromium',
    ...['PROGRAMFILES','PROGRAMFILES(X86)','LOCALAPPDATA'].filter(k=>process.env[k])
      .map(k=>path.join(process.env[k],'Google','Chrome','Application','chrome.exe'))
  ];
  const executablePath = process.env.CHROME_PATH || candidates.find(f=>fs.existsSync(f));
  const args = ['--enable-unsafe-swiftshader'];
  if (process.platform === 'darwin' && process.arch === 'arm64') args.push('--use-angle=metal');
  try { return await chromium.launch({ headless:true, executablePath, args }); }
  catch(e) { throw Error('浏览器启动失败，请检查 CHROME_PATH 或安装 Playwright Chromium。' + e.message.split('\n')[0]); }
}

// Executed inside the tab. Read pixels synchronously in the same JS task as Tour.render.
function installCapture({width,height,fps}) {
  const tour = window.Tour, src = document.getElementById('world');
  if (!tour || !src || typeof tour.render !== 'function' || typeof tour.overview !== 'function') {
    throw Error('HTML 缺少 #world 或 window.Tour 录制接口');
  }
  const {count,seconds,intro,duration} = tour;
  if (!(Number.isInteger(count) && count > 0 && count === tour.stops?.length &&
        [seconds,intro,duration].every(Number.isFinite) && seconds > 0 && intro >= 0 &&
        Math.abs(duration - intro - count * seconds) < .001)) throw Error('Tour 时间轴与站点数不一致');
  const make = () => {
    const el = document.createElement('canvas');
    el.width=width; el.height=height;
    return el.getContext('2d',{alpha:false});
  };
  const c=make(), previous=make(), sat=x=>Math.max(0,Math.min(1,x));
  const unit=Math.min(width,height)/1080, w=width/unit, h=height/unit;
  const jpeg = () => c.canvas.toDataURL('image/jpeg',.96).split(',')[1];
  const serif='"Songti SC","Noto Serif CJK SC","SimSun",serif';
  const sans='"PingFang SC","Noto Sans CJK SC","Microsoft YaHei",sans-serif';
  function caption(index, local) {
    const stop=tour.stops[index], k=Math.min(1, seconds/4);
    const a=sat((local/k-.22)/.56)*sat(((seconds-local)/k-.14)/.58);
    if (!a) return;
    c.save();
    c.scale(unit,unit);
    c.globalAlpha=a;
    const edge=w*.055, span=w-2*edge;
    c.font='32px '+sans; c.letterSpacing='1.2px';
    const lines=[];
    let line='';
    for (const ch of String(stop.text || '')) {
      if (ch==='\n' || (line && c.measureText(line+ch).width>span)) {
        lines.push(line);line='';
      }
      if (ch!=='\n') line+=ch;
    }
    if (line) lines.push(line);
    const labelY=h-95-Math.max(0,lines.length-1)*45;
    const grad=c.createLinearGradient(0,h,0,labelY-225);
    grad.addColorStop(0,'rgba(21,19,13,.79)');
    grad.addColorStop(.53,'rgba(21,18,13,.42)');
    grad.addColorStop(1,'rgba(18,18,11,0)');
    c.fillStyle=grad; c.fillRect(0,labelY-225,w,h-labelY+225);
    c.translate(edge,labelY+(1-a)*9);
    c.shadowColor='#1f150c';c.shadowBlur=unit*6;
    c.fillStyle='#fff8e7';lines.forEach((str,j)=>c.fillText(str,0,45*j));
    c.fillStyle='#ffe099';c.font='italic 32px Georgia,serif';
    const num=String(index+1).padStart(2,'0');
    c.fillText(num,0,-66);
    const offset=c.measureText(num).width+22;
    c.fillRect(offset,-77,52,2);
    const showTitle=w>=1450 && tour.title;
    c.fillStyle='#fff6e1';c.font='600 52px '+serif;c.letterSpacing='4px';
    c.fillText(stop.name,offset+76,-62,span*(showTitle ? .69 : 1)-offset-76);
    if (showTitle) {
      c.textAlign='right';c.fillStyle='#f1ddb8';c.font='600 27px '+serif;
      c.fillText(tour.title,span,-62,span*.27);
    }
    c.restore();
  }
  window.captureFrame=({time,video})=>{
    if (time===null) tour.overview();
    else tour.render(time);
    c.drawImage(src,0,0,width,height);
    if (!video || time<intro) return jpeg();
    const i=Math.min(count-1,Math.floor((time-intro+1e-8)/seconds));
    const local=time-intro-i*seconds, blend=Math.min(.53,seconds*.22);
    if (i>0 && local<blend) {
      const t=sat(local/blend);
      c.globalAlpha=1-t*t*(3-2*t);
      c.drawImage(previous.canvas,0,0); c.globalAlpha=1;
    }
    if (local+1/fps>=seconds-1e-8) previous.drawImage(src,0,0,width,height);
    caption(i,local);
    const fade=Math.min(1.1,seconds*.28);
    if (time>duration-fade) {
      c.globalAlpha=sat((time+1/fps-duration+fade)/fade);
      c.fillStyle='#1a191b';c.fillRect(0,0,width,height);c.globalAlpha=1;
    }
    return jpeg();
  };
  return {title:tour.title, count,seconds,intro,duration,stops:tour.stops.map(s=>s.name)};
}

async function qa(o,info,grab) {
  const frames = { '00-overview': null };
  if (info.intro) [0,.33,.62,.91].forEach((part,k)=>frames['00-intro-'+k]=part*info.intro);
  for (let i=0;i<info.count;i++) {
    const base=info.intro+i*info.seconds;
    const id=String(i+1).padStart(Math.max(2,String(info.count).length),'0');
    frames[id+'-a']=base;
    frames[id+'-b']=base+info.seconds/2;
    frames[id+'-c']=base+info.seconds-Math.min(1/o.fps,info.seconds/4);
  }
  for (const [name,t] of Object.entries(frames)) {
    fs.writeFileSync(path.join(o.qa,name+'.jpg'),await grab(t,false));
  }
  fs.writeFileSync(path.join(o.qa,'frames.json'),JSON.stringify({...info,frames},null,2)+'\n');
  console.log('已导出 '+Object.keys(frames).length+' 张检查图：'+o.qa);
}

async function video(o,info,grab) {
  const n=Math.max(1,Math.round(info.duration*o.fps)), duration=n/o.fps;
  const args=['-nostdin','-loglevel','error','-y','-f','image2pipe','-framerate',String(o.fps),'-vcodec','mjpeg','-i','pipe:0'];
  if (o.audio) {
    const fade=Math.min(1.2,duration/4);
    args.push('-stream_loop','-1','-i',o.audio,'-map','0:v:0','-map','1:a:0','-af','afade=t=out:st='+(duration-fade)+':d='+fade,'-c:a','aac','-b:a','160k');
  } else args.push('-an');
  const tmp=path.join(path.dirname(o.video),'.windhouse-'+process.pid+'-'+Date.now()+'.mp4');
  args.push('-t',String(duration),'-map_metadata','-1','-vf','scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p',
    '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-preset','fast','-crf','19','-movflags','+faststart',tmp);
  const child=spawn('ffmpeg',args,{stdio:['pipe','ignore','inherit']});
  let pipeError;
  child.stdin.on('error',e=>{pipeError=e});
  child.on('error',e=>{pipeError=e});
  const finished=new Promise(resolve=>child.once('close',resolve));
  try {
    for (let k=0;k<n;k++) {
      const bytes=await grab(k/o.fps,true);
      if (pipeError || child.stdin.destroyed) throw pipeError||Error('FFmpeg 提前退出');
      if (!child.stdin.write(bytes)) await once(child.stdin,'drain');
      if ((k+1)%Math.max(1,Math.round(o.fps*5))===0) console.log((k+1)+' / '+n+' 帧');
    }
    child.stdin.end();
    if (await finished !== 0 || pipeError) throw pipeError||Error('FFmpeg 编码失败');
    fs.renameSync(tmp,o.video);
    console.log(o.video+' · '+n+' 帧 · '+duration.toFixed(3)+' 秒');
  } finally {
    if (child.exitCode===null && !child.signalCode) child.kill();
    await finished;
    fs.rmSync(tmp,{force:true});
  }
}

async function main() {
  const o=cli(); if (!o) return;
  const browser=await launch();
  try {
    const page=await browser.newPage({viewport:{width:o.width,height:o.height},deviceScaleFactor:1,offline:true});
    let error;
    page.on('pageerror',e=>{error=e});
    page.on('console',msg=>{if (msg.type()==='error') error=Error(msg.text().slice(0,400))});
    await page.goto(pathToFileURL(o.html).href);
    try { await page.waitForFunction(()=>window.ready===true,null,{timeout:30000}); }
    catch { throw error||Error('等待 window.ready 超时。请检查离线资源、WebGL 2 和浏览器控制台'); }
    if (error) throw error;
    const info=await page.evaluate(installCapture,{width:o.width,height:o.height,fps:o.fps});
    const grab=async(time,video)=>{
      const data=await page.evaluate(args=>window.captureFrame(args),{time,video});
      if (error) throw error;
      if (!data) throw Error('未能读取 '+time+' 秒的帧');
      return Buffer.from(data,'base64');
    };
    if (o.qa) await qa(o,info,grab); else await video(o,info,grab);
  } finally { await browser.close(); }
}
main().catch(e=>{console.error('导出失败：'+e.message);process.exitCode=1});
