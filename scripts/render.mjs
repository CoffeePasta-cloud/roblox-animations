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

const MIME = { '.js': 'text/javascript', '.html': 'text/html', '.woff2': 'font/woff2', '.glb': 'model/gltf-binary', '.png': 'image/png', '.json': 'application/json' };
const server = http.createServer((req, res) => {
  const p = path.join(ROOT, decodeURIComponent(req.url.split('?')[0]));
  if (!p.startsWith(ROOT) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'Content-Type': MIME[path.extname(p)] || 'application/octet-stream' });
  fs.createReadStream(p).pipe(res);
}).listen(0);
const port = server.address().port;

const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const rig = script.rig || '/assets/RobloxRig.glb', face = script.face || '/assets/face.png';
// auto framing is slow on big sets: keep its result per version of script + timeline + engine, and reuse it
import crypto from 'crypto';
const afKey = crypto.createHash('sha1').update(fs.readFileSync(path.join(dir, 'script.json'))).update(fs.readFileSync(path.join(dir, 'build/timeline.json')))
  .update(fs.readFileSync(path.join(ROOT, 'src/engine.js'))).digest('hex').slice(0, 12);
// --reuse-frames: keep the last auto framing even though the script changed (small staging edits that don't move shots)
const afLast = path.join(dir, 'build', 'autoframe-last.json');
const afFile = afLast; // per shot: the engine reuses a cached shot only if its plan is unchanged
if (fs.existsSync(afFile)) { const c = JSON.parse(fs.readFileSync(afFile, 'utf8')); script._shotsCache = c.shots; script._autoLogCache = c.log; }
let page;
const boot = async () => { // (re)load the page and set the scene up
  if (page) await page.close().catch(() => {});
  page = await browser.newPage({ viewport: { width: 400, height: 600 } });
  page.on('console', m => m.type() === 'error' && !m.text().includes('404') && console.error('[page]', m.text()));
  page.on('pageerror', e => console.error('[page]', e.message));
  await page.goto(`http://localhost:${port}/src/index.html`);
  await page.waitForFunction(() => window.engineReady);
  await page.evaluate(([s, t, r, f]) => window.setup(s, t, r, f), [script, timeline, rig, face]);
  { const shots = await page.evaluate(() => window.shotsDump()); if (shots) { const log = await page.evaluate(() => window.autoFrameLog()); fs.writeFileSync(afFile, JSON.stringify({ shots, log })); script._shotsCache = shots; script._autoLogCache = log; } }
};
await boot();

const frame = async (t) => Buffer.from((await page.evaluate((t) => window.renderAt(t), t)).split(',')[1], 'base64');
const build = path.join(dir, 'build');


// script "music": {file, gain (dB), length (s), fadeStart, fadeLength}: a background track under the voice, cut and faded out
function musicArgs() { return script.music ? ['-i', path.resolve(dir, script.music.file)] : []; }
function musicMap(voiceIdx) {
  const M = script.music; if (!M) return ['-map', `${voiceIdx}:a`];
  const len = M.length ?? 59, fst = M.fadeStart ?? len - 9, fl = M.fadeLength ?? 8;
  const f = `[${voiceIdx + 1}:a]atrim=0:${len},asetpts=PTS-STARTPTS,volume=${M.gain ?? -19}dB,afade=t=out:st=${fst}:d=${fl},aformat=sample_rates=48000:channel_layouts=stereo[m];` +
            `[${voiceIdx}:a]aformat=sample_rates=48000:channel_layouts=stereo[v];[v][m]amix=inputs=2:duration=first:normalize=0[a]`;
  return ['-filter_complex', f, '-map', '[a]'];
}

if (opt('--debug')) {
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
} else if (args.includes('--check')) {
  const issues = await page.evaluate(() => window.checkScene());
  for (const r of issues) console.log(`${r.t0.toFixed(1)}-${r.t1.toFixed(1)}s  ${r.what}`);
  console.log(`[check] ${issues.length} issue(s)`);
} else if (opt('--orbit')) {
  // --orbit t:char-or-x,y,z[:dist:height:targetY]: 8 stills circling a character at time t (inspect a prop or pose from every side)
  const [t, id, dist = 6, h = 1.5, ty = 3] = opt('--orbit').split(':');
  for (let k = 0; k < 8; k++) {
    await page.evaluate((o) => window.setOrbit(o), { id, yaw: k * 45, dist: +dist, h: +h, ty: +ty });
    const f = path.join(build, `orbit_${t}_${k * 45}.jpg`); fs.writeFileSync(f, await frame(+t)); console.log(f);
  }
} else if (stills) {
  for (const t of stills) { const f = path.join(build, `still_${t}.jpg`); fs.writeFileSync(f, await frame(t)); console.log(f); }
} else {
  // --from F: render frames F.. into <name>.part.mp4 (video only), to redo the end of a broken render
  const from = Number(opt('--from') || 0);
  const outFile = path.join(dir, `${path.basename(dir)}${from ? '.part' : ''}.mp4`);
  const audio = from ? [] : ['-i', path.join(build, 'voice.wav'), ...musicArgs()];
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-',
    ...audio, '-map', '0:v', ...(from ? [] : musicMap(1)), '-t', String(seconds - from / fps),
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-r', String(fps),
    ...(from ? [] : ['-c:a', 'aac', '-b:a', '192k', '-ar', '48000']), '-movflags', '+faststart', outFile], { stdio: ['pipe', 'inherit', 'inherit'] });
  const n = Math.round(seconds * fps);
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
