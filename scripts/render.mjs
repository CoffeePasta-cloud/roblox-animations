// Render a short: node scripts/render.mjs shorts/<name> [--seconds N] [--still t1,t2,...] [--draft] [--from FRAME]
// Needs build/timeline.json + build/voice.wav from scripts/tts.py.
import http from 'http';
import fs from 'fs';
import path from 'path';
import { spawn } from 'child_process';
import { createRequire } from 'module';
const require = createRequire(import.meta.url);
let chromium;
try { ({ chromium } = require('playwright')); } catch { ({ chromium } = require('/usr/local/lib/node_modules_global/playwright')); }

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const args = process.argv.slice(2);
const dir = path.resolve(args[0] || 'shorts/test');
const opt = (k) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : undefined; };
const script = JSON.parse(fs.readFileSync(path.join(dir, 'script.json'), 'utf8'));
const timeline = JSON.parse(fs.readFileSync(path.join(dir, 'build/timeline.json'), 'utf8'));
const fps = script.fps || 30;
const seconds = Math.min(Number(opt('--seconds') || timeline.duration), timeline.duration);
const stills = opt('--still')?.split(',').map(Number);
if (args.includes('--draft')) script.draft = true; // no SSAO/MSAA: ~3x faster previews
if (script.cullWindows) { // "cullWindows": true: props and characters whose "show" window lies outside the part being rendered are not even loaded (many sets, one per shot)
  const r = stills ? [Math.min(...stills), Math.max(...stills)] : [Number(opt('--from') || 0) / fps, opt('--to') ? Number(opt('--to')) / fps : seconds];
  const near = (w) => !w || typeof w[0] !== 'number' || (stills ? stills.some(t => t >= w[0] && t < w[1]) : w[1] > r[0] - 0.1 && w[0] < r[1] + 0.1);
  if (!args.some(a => ['--contacts', '--check', '--check-view'].includes(a))) {
    script.props = script.props.filter(p => near(p.show)); script.characters = Object.fromEntries(Object.entries(script.characters).filter(([, c]) => near(c.show)));
    for (const k of ['actions', 'moves']) script[k] = script[k].filter(a => script.characters[a.char]);
  }
}

const MIME = { '.js': 'text/javascript', '.html': 'text/html', '.woff2': 'font/woff2', '.glb': 'model/gltf-binary', '.png': 'image/png', '.jpg': 'image/jpeg', '.json': 'application/json' };
const server = http.createServer((req, res) => {
  const p = path.join(ROOT, decodeURIComponent(req.url.split('?')[0]));
  if (!p.startsWith(ROOT) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'Content-Type': MIME[path.extname(p)] || 'application/octet-stream' });
  fs.createReadStream(p).pipe(res);
}).listen(0);
const port = server.address().port;

const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const rig = script.rig || '/assets/RobloxRig.glb', face = script.face || '/assets/faces/neutral.png'; // default: dot eyes, flat '_' mouth (the smile is /assets/face.png)
let page;
const boot = async () => { // (re)load the page and set the scene up
  if (page) await page.close().catch(() => {});
  page = await browser.newPage({ viewport: { width: 400, height: 600 } });
  page.on('console', m => (process.env.PAGE_LOG || m.type() === 'error') && !m.text().includes('404') && console.error('[page]', m.text()));
  page.on('pageerror', e => console.error('[page]', e.message));
  await page.goto(`http://localhost:${port}/src/index.html`);
  await page.waitForFunction(() => window.engineReady);
  await page.evaluate(([s, t, r, f]) => window.setup(s, t, r, f), [script, timeline, rig, face]);
};
await boot();

const frame = async (t) => Buffer.from((await page.evaluate((t) => window.renderAt(t), t)).split(',')[1], 'base64');
const build = path.join(dir, 'build');

if (opt('--parts')) {
  for (const t of opt('--parts').split(',').map(Number)) console.log(t, JSON.stringify(await page.evaluate((t) => window.debugParts(t), t)));
} else if (opt('--debug')) {
  for (const t of opt('--debug').split(',').map(Number)) console.log(t, JSON.stringify(await page.evaluate((t) => window.debugFrame(t), t)));
} else if (args.includes('--check-view')) {
  const rows = await page.evaluate((f) => window.checkView(f), fps);
  for (const a of await page.evaluate(() => window.autoFrameLog())) console.log(`[auto-frame] shot ${a.shot} @${a.t}s ${a.was} -> ${a.now} ${a.ok ? 'fixed' : a.left + '/9 sample frames still bad'}`);
  const of = path.join(build, 'view-check.json'); fs.writeFileSync(of, JSON.stringify(rows));
  console.log(`[check-view] ${rows.filter(r => r.issues.length).length}/${rows.length} frames with issues -> ${of}`);
  for (const r of await page.evaluate(() => window.shownLog())) {
    const sec = r.clear / fps, ok = sec >= 0.8 || r.clear >= r.frames * 0.4;
    console.log(`[shown] L${r.line} ${r.id}: clear ${sec.toFixed(1)}s of ${(r.frames / fps).toFixed(1)}s ${ok ? 'OK' : 'NOT CLEAR ' + JSON.stringify(r.why)}`);
  }
} else if (args.includes('--contacts')) { // body parts going into props (depth in studs)
  const rows = await page.evaluate((s) => window.checkContacts(1 / s), Number(opt('--rate') || 15));
  for (const r of rows) console.log(`${r.t0.toFixed(2)}-${r.t1.toFixed(2)}s  max ${r.depth.toFixed(3)} last ${r.last.toFixed(3)}  ${r.what}`);
  console.log(`[contacts] ${rows.length} overlap(s) deeper than 0.05`);
} else if (args.includes('--check')) {
  const issues = await page.evaluate(() => window.checkScene());
  for (const r of issues) console.log(`${r.t0.toFixed(1)}-${r.t1.toFixed(1)}s  ${r.what}`);
  console.log(`[check] ${issues.length} issue(s)`);
} else if (stills) {
  for (const t of stills) { const f = path.join(build, `still_${t}.jpg`); fs.writeFileSync(f, await frame(t)); console.log(f); }
} else {
  // --from F: render frames F.. into <name>.part.mp4 (video only), to redo the end of a broken render
  // --to F (with --from): stop before frame F and write <name>.part<from>.mp4, so chunks can render in parallel and be joined (scripts/render-parallel.sh)
  const from = Number(opt('--from') || 0), to = opt('--to') ? Number(opt('--to')) : null;
  const outFile = path.join(dir, `${path.basename(dir)}${from || to ? '.part' + (to ? from : '') : ''}.mp4`);
  const part = from || to != null;
  const audio = part ? [] : ['-i', path.join(build, 'voice.wav')];
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-',
    ...audio, '-map', '0:v', ...(part ? [] : ['-map', '1:a']), '-t', String(((to ?? Math.round(seconds * fps)) - from) / fps),
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-r', String(fps),
    ...(part ? [] : ['-c:a', 'aac', '-b:a', '192k', '-ar', '48000']), '-movflags', '+faststart', outFile], { stdio: ['pipe', 'inherit', 'inherit'] });
  const n = Math.min(to ?? Infinity, Math.round(seconds * fps));
  const t0 = Date.now(), sizes = [];
  for (let i = from; i < n; i++) {
    let buf = await frame(i / fps);
    // the software GPU can lose its context on a long run, and every frame after is black: a frame far smaller than the recent ones means reload and redraw
    const med = sizes.length >= 10 ? [...sizes].sort((a, b) => a - b)[sizes.length >> 1] : 0;
    if (med && buf.length < med * 0.3) {
      console.error(`\n[render] frame ${i} looks blank (${buf.length} vs ${med} bytes): reloading`);
      await boot(); buf = await frame(i / fps);
    }
    sizes.push(buf.length); if (sizes.length > 30) sizes.shift();
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (i % fps === 0) process.stdout.write(`\r[render] ${i}/${n} frames (${((Date.now() - t0) / 1000).toFixed(0)}s)`);
  }
  ff.stdin.end();
  await new Promise(r => ff.on('close', r));
  console.log(`\n[render] ${outFile}`);
}
await browser.close(); server.close();
