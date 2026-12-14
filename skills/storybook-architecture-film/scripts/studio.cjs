#!/usr/bin/env node
'use strict';
// Studio runs local project code. Only build projects you trust.
const fs = require('node:fs');
const path = require('node:path');
const { parseArgs } = require('node:util');
const { pathToFileURL } = require('node:url');
const { once } = require('node:events');
const { spawn, execFileSync } = require('node:child_process');
const { Script } = require('node:vm');
const { values: opt, positionals: [command, root, ...extra] } = parseArgs({
  allowPositionals: true,
  options: { browser: {type:'string'}, audio: {type:'string'}, help:{type:'boolean'} }
});
const help = `node studio.cjs init <new-folder>      Copy the editable clocktower project
npm ci --ignore-scripts --prefix <folder>
node studio.cjs build <folder>         Build out/storybook.html, offline
node studio.cjs proof <folder>         Check the viewer and save film stills
node studio.cjs render <folder> --audio <music-file>
node studio.cjs verify <folder>        Check out/showcase.mp4 and make contact sheet
Use --browser <Chrome/Chromium executable> or CHROME_PATH for proof/render.
A render lasts 30 seconds at 1920x1080, 30 fps. Supply a track at least 30s long.`;
if (opt.help) { console.log(help);process.exit(0) }
if (!root || extra.length || !['init','build','proof','render','verify'].includes(command)) {
  console.error(help); process.exit(2);
}
const project=path.resolve(root);
const assets=path.resolve(__dirname,'../assets');
const out=path.join(project,'out');
const movie=path.join(out,'showcase.mp4');
const read=(...p)=>fs.readFileSync(path.join(...p),'utf8');
const engine=f=>read(assets,'engine',f);
const local=f=>read(project,f);
const safeJSON=o=>JSON.stringify(o).replaceAll('<','\\u003c');
const run=(bin,args)=>execFileSync(bin,args,{encoding:'utf8',stdio:['ignore','pipe','inherit']});
const probe=f=>JSON.parse(run('ffprobe',['-v','error','-of','json','-show_streams','-show_format',f]));

function settings(){
  const s=JSON.parse(local('settings.json'));
  for(const k of ['title','location','subtitle']) {
    if(typeof s[k]!=='string'||!s[k].trim())throw Error('Expected text in settings.'+k);
  }
  for(const [key,lo,hi] of [['lift',0,10],['supersample',1,2],['revealHalfWidth',.1,20]]) {
    if(!Number.isFinite(s[key])||s[key]<lo||s[key]>hi)throw Error('Check settings.'+key);
  }
  for(const k of ['fireworks','bridgeLights'])if(typeof s[k]!=='boolean')throw Error('Expected a boolean for '+k);
  return s;
}
function build(film=false){
  const three=path.join(project,'node_modules/three');
  if(!fs.existsSync(path.join(three,'build/three.min.js')))throw Error('Install project dependencies first. See --help.');
  const lib='/*\n'+read(three,'LICENSE')+'\n*/\n'+read(three,'build/three.min.js');
  const scene=[
    "(()=>{\n'use strict';", 'const settings='+safeJSON(settings())+';',
    engine('core.js'), engine('forms.js'),
    ...['parts.js','architecture.js','garden.js','interior.js','plinth.js','guide.js'].map(local),
    engine('bake.js'), engine('sky.js'), 'const guide=buildGuide();',
    film?local('movie.js'):engine('viewer.js'), '})();'
  ].join('\n');
  new Script(scene,{filename:'assembled-scene.js'});
  const shell=film
   ? '<!doctype html><meta charset="utf-8"><style>body{margin:0;overflow:hidden}#plate{position:fixed;opacity:0}</style><div id="plate"></div><canvas id="film" width="1920" height="1080"></canvas><!--SCENE-->'
   : engine('viewer.html');
  if(shell.split('<!--SCENE-->').length!==2)throw Error('Missing scene insertion point');
  const bundle=(lib+'\n;\n'+scene).replace(/<\/script/ig,'<\\/script');
  const html=shell.replace('<!--SCENE-->',()=>'<script>'+bundle+'</script>');
  const file=path.join(out,film?'.stage.html':'storybook.html');
  fs.mkdirSync(out,{recursive:true});fs.writeFileSync(file,html);
  return file;
}
function chromePath(chromium) {
  if(opt.browser||process.env.CHROME_PATH)return path.resolve(opt.browser||process.env.CHROME_PATH);
  const candidates=[
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    '/Applications/Chromium.app/Contents/MacOS/Chromium',
    '/usr/bin/google-chrome','/usr/bin/chromium','/usr/bin/chromium-browser',
    ...[process.env.PROGRAMFILES,process.env.LOCALAPPDATA].filter(Boolean)
     .map(dir=>path.join(dir,'Google/Chrome/Application/chrome.exe')),
    chromium.executablePath()
  ];
  const file=candidates.find(f=>fs.existsSync(f));
  if(!file) throw Error('Set CHROME_PATH or --browser to an installed Chrome/Chromium executable.');
  return file;
}
async function withScene(fn) {
  const {chromium}=require(path.join(project,'node_modules/playwright-core'));
  const b=await chromium.launch({executablePath:chromePath(chromium),args:['--enable-webgl','--disable-renderer-backgrounding']});
  try {
    const page=await b.newPage({viewport:{width:1920,height:1080},deviceScaleFactor:1,reducedMotion:'reduce'});
    const errors=[];
    page.on('pageerror',err=>errors.push(err.message));
    page.on('console',m=>{if(m.type()==='error')errors.push(m.text())});
    page.on('request',r=>{if(/^https?:/i.test(r.url()))errors.push('Unexpected network request '+r.url())});
    await page.context().setOffline(true);
    function check(){if(errors.length)throw Error(errors.join('\n'))}
    const open=async film=>{
      const html=build(film);
      await page.goto(pathToFileURL(html).href);
      check();
      if(!await page.locator('canvas.model').count()) throw Error('WebGL initialization failed. Check the browser and graphics acceleration.');
      if(film)await page.evaluate(async()=>{await document.fonts.ready;for(let i=0;i<15;i++)window.drawFrame(0)});
      check();
    };
    const capture=async n=>{
      const encoded=await page.evaluate(f=>{
        window.drawFrame(f/30);
        return document.querySelector('#film').toDataURL('image/png').split(',')[1];
      },n);
      check();return Buffer.from(encoded,'base64');
    };
    await fn(page,open,capture);check();
  } finally {
    await b.close();
    fs.rmSync(path.join(out,'.stage.html'),{force:true});
  }
}
async function proof(page,open,capture){
  const dir=path.join(out,'proof');fs.mkdirSync(dir,{recursive:true});
  await open(false);
  await page.setViewportSize({width:1280,height:800});
  const snap=async name=>{await page.waitForTimeout(330);await page.screenshot({path:path.join(dir,name+'.png')})};
  await snap('day');
  for(const [id,name] of [['cut','cut'],['explode','exploded'],['nightBtn','dark'],['stylePencil','pen']]){
    await page.locator('#'+id).click({timeout:4000});
    await page.waitForFunction(k=>+document.querySelector('canvas.model').dataset[k]>.99,name,{timeout:5000});
    await snap(name);
    await page.locator(id==='stylePencil'?'#styleWatercolor':'#'+id).click({timeout:4000});
  }
  await page.setViewportSize({width:390,height:844});await snap('phone');
  await page.setViewportSize({width:1920,height:1080});await open(true);
  for(const n of [0,141,252,340,456,541,682,866]){
    fs.writeFileSync(path.join(dir,'frame-'+String(n).padStart(3,'0')+'.png'),await capture(n));
  }
  console.log(dir);
}
function verify(file) {
  const {streams,format}=probe(file);
  const v=streams.find(s=>s.codec_type==='video'),a=streams.find(s=>s.codec_type==='audio');
  const ok=v?.width===1920 && v.height===1080 && v.codec_name==='h264' && v.pix_fmt==='yuv420p'
      && v.avg_frame_rate==='30/1' && +v.nb_frames===900 && a?.codec_name==='aac' && +a.channels===2
      && +a.sample_rate===48000 && Math.abs(+a.duration-30)<.01 && Math.abs(+format.duration-30)<.01;
  if(!ok)throw Error('Unexpected resolution, codec, duration or stream count. Inspect the file with ffprobe.');
  const pts=run('ffprobe',['-v','error','-select_streams','v:0','-show_entries','packet=pts_time','-of','csv=p=0',file])
    .trim().split(/\s+/).map(Number).sort((x,y)=>x-y);
  if(pts.length!==900||pts.some((t,i)=>!Number.isFinite(t)||Math.abs(t-i/30)>.00001))throw Error('Frame timestamp check failed');
  const grid=path.join(out,'contact.jpg');
  run('ffmpeg',['-loglevel','error','-xerror','-y','-i',file,'-vf',
    "select='eq(n,30)+eq(n,142)+eq(n,340)+eq(n,541)+eq(n,682)+eq(n,866)',scale=640:360,tile=2x3",
    '-frames:v','1','-q:v','2','-update','1',grid]);
  console.log('900 frames / 30 s / 1080p30 / stereo AAC. Inspect '+grid);
}
async function render(page,open,capture) {
  if(!opt.audio)throw Error('Supply --audio <WAV or another audio file> for the film.');
  const audio=path.resolve(opt.audio),info=probe(audio);
  const sound=info.streams.find(s=>s.codec_type==='audio');
  if(!sound||!(Number(sound.duration??info.format.duration)>=29.999))throw Error('Need an audio stream of at least 30 seconds');
  if(fs.existsSync(movie))throw Error('Move the existing showcase.mp4 before creating another version.');
  run('ffmpeg',['-version']);
  await open(true);
  const tmp=path.join(out,'.render-'+process.pid+'.mp4');
  const filter='scale=in_range=pc:out_range=tv:out_color_matrix=bt709:flags=lanczos,format=yuv420p';
  const args=['-v','error','-n','-f','image2pipe','-vcodec','png','-framerate','30','-i','pipe:0',
   '-i',audio,'-map','0:v:0','-map','1:a:0','-map_metadata','-1','-vf',filter,'-c:v','libx264','-crf','16',
   '-preset','medium','-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709','-g','60',
   '-c:a','aac','-b:a','256k','-ar','48000','-ac','2','-af','asetpts=PTS-STARTPTS,afade=t=out:st=29.65:d=0.35',
   '-metadata','title='+settings().title,'-movflags','+faststart','-t','30',tmp];
  const enc=spawn('ffmpeg',args,{stdio:['pipe','ignore','inherit']});
  const closed=once(enc,'close');
  let failure;
  enc.stdin.on('error',e=>{failure=e});
  try{
    for(let i=0;i<900;i++){
      const frame=await capture(i);
      if(failure||enc.exitCode!==null)throw failure||Error('Encoder stopped early');
      if(!enc.stdin.write(frame))await once(enc.stdin,'drain');
      if((i+1)%90===0)console.log((i+1)+'/900');
    }
    enc.stdin.end();const [code]=await closed;
    if(code!==0)throw Error('FFmpeg failed with status '+code);
    verify(tmp);fs.renameSync(tmp,movie);console.log(movie);
  } finally {
    if(enc.exitCode===null){enc.kill();await closed}
    fs.rmSync(tmp,{force:true});
  }
}
async function main(){
  switch(command){
    case 'init':
      if(fs.existsSync(project))throw Error('Choose a new project directory.');
      fs.cpSync(path.join(assets,'clocktower'),project,{recursive:true,errorOnExist:true});
      console.log('Editable project: '+project);return;
    case 'build': console.log(build());return;
    case 'verify': verify(movie);return;
    case 'proof': return withScene(proof);
    case 'render': return withScene(render);
  }
}
main().catch(e=>{console.error(e.message);process.exitCode=1});
