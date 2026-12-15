#!/usr/bin/env node
// Render the example's 30-second timeline offline at 1080 x 1920 and 24 fps.
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { pathToFileURL } = require('node:url');
const { parseArgs } = require('node:util');
const { chromium } = require('playwright');

const { values: options, positionals } = parseArgs({
  allowPositionals: true,
  options: { chrome: { type: 'string' }, sample: { type: 'boolean' } },
});

function patch(source, oldText, newText) {
  if (source.split(oldText).length !== 2) {
    throw new Error('The example HTML does not match this renderer. Rebuild it with build.py.');
  }
  return source.replace(oldText, newText);
}

async function render() {
  if (positionals.length !== 2) {
    throw new Error('Usage: node render.cjs CARD.html FRAMES [--chrome PATH] [--sample]');
  }
  const [input, destination] = positionals;
  fs.mkdirSync(destination, { recursive: true });
  const working = fs.mkdtempSync(path.join(os.tmpdir(), 'openhouse-film-'));
  let browser;
  try {
    let html = fs.readFileSync(input, 'utf8');
    html = patch(html, 'cam.setViewOffset(W,Hh,0,EMBED?0:Math.min(30,Hh*.054),W,Hh)',
      'cam.setViewOffset(W,Hh,0,window.yOffset || 0,W,Hh)');
    html = patch(html, 'R.shadowMap.enabled = true', 'R.shadowMap.enabled = false');
    html = patch(html, 'const R = makeRenderer(cv);',
      'const R = new THREE.WebGLRenderer({ canvas: cv, antialias: true, alpha: true, preserveDrawingBuffer: true });');

    const studio = path.join(working, 'studio.html');
    fs.writeFileSync(studio, html);
    browser = await chromium.launch({
      executablePath: options.chrome,
      headless: true,
      args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'],
    });
    const page = await browser.newPage({
      viewport: { width: 1080, height: 1920 },
      deviceScaleFactor: 1,
      offline: true,
    });
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    await page.goto(pathToFileURL(studio).href + '?embed=1');
    await page.waitForFunction(() => window.__CARDREADY, null, { timeout: 15000 });
    await page.addScriptTag({ path: path.join(__dirname, 'timeline.js') });

    const frames = options.sample
      ? [0, 120, 155, 235, 276, 365, 394, 488, 590, 719]
      : Array.from({ length: 720 }, (_, index) => index);
    for (const frame of frames) {
      const jpegUrl = await page.evaluate(frameNumber => window.photo(frameNumber / 24), frame);
      const issue = errors.shift();
      if (issue) throw new Error(issue);
      const filename = String(frame).padStart(4, '0') + '.jpg';
      fs.writeFileSync(path.join(destination, filename), Buffer.from(jpegUrl.split(',')[1], 'base64'));
      if (options.sample || frame % 48 === 0 || frame === 719) {
        console.log(filename);
      }
    }
  } finally {
    if (browser) await browser.close();
    fs.rmSync(working, { recursive: true, force: true });
  }
}

render().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
