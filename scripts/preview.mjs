// Live light panel for a short (src/preview.html): play or scrub it in real time and turn exposure, key, fill, torch...
//   node scripts/preview.mjs shorts/<name>                 serves it; open the printed address in a browser
//   node scripts/preview.mjs shorts/<name> --bundle DIR    writes a self-contained copy to DIR (only the files the scene loads, relative paths)
import http from 'http'; import fs from 'fs'; import path from 'path'; import { createRequire } from 'module';
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..'), args = process.argv.slice(2), short = '/' + path.relative(ROOT, path.resolve(args[0] || 'shorts/dark-hall')), out = args.includes('--bundle') ? path.resolve(args[args.indexOf('--bundle') + 1]) : null;
const MIME = { '.js': 'text/javascript', '.html': 'text/html', '.woff2': 'font/woff2', '.ttf': 'font/ttf', '.glb': 'model/gltf-binary', '.png': 'image/png', '.jpg': 'image/jpeg', '.json': 'application/json' }, used = new Set();
const server = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]), p = path.join(ROOT, u === '/' ? 'src/preview.html' : u); if (!p.startsWith(ROOT + path.sep) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { r.writeHead(404); return r.end(); }
  used.add(path.relative(ROOT, p)); r.writeHead(200, { 'Content-Type': MIME[path.extname(p)] || 'application/octet-stream' }); fs.createReadStream(p).pipe(r);
}).listen(out ? 0 : Number(process.env.PORT || 8123), '127.0.0.1');
await new Promise(r => server.once('listening', r)); const url = `http://localhost:${server.address().port}/?short=${encodeURIComponent(short)}`;
if (!out) console.log('light panel:', url);
else {
  const require = createRequire(import.meta.url); let chromium; try { ({ chromium } = require('playwright')); } catch { ({ chromium } = require('/usr/local/lib/node_modules_global/playwright')); }
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), pg = await b.newPage(); pg.on('pageerror', e => console.error('[page]', e.message)); await pg.goto(url); await pg.waitForFunction(() => window.previewReady, null, { timeout: 180000 }); await pg.waitForTimeout(3000); await b.close();
  const rel = (s, f) => s.replace(/(['"`(])\/src\//g, f.endsWith('.js') ? '$1./' : '$1./src/').replace(/(['"`(])\/node_modules\//g, '$1./lib/').replace(/(['"`(])\/(assets|shorts)\//g, '$1./$2/');
  let n = 0, size = 0; for (const f of used) {
    const to = f === 'src/preview.html' ? 'index.html' : f.replace(/^node_modules\//, 'lib/'), d = path.join(out, to); let data = fs.readFileSync(path.join(ROOT, f)); fs.mkdirSync(path.dirname(d), { recursive: true });
    if (/^src\//.test(f) || f.startsWith(short.slice(1)) && f.endsWith('.json')) data = rel(data.toString(), f).replace('<html lang="en">', `<html lang="en" data-short=".${short}">`);
    fs.writeFileSync(d, data); n++; size += data.length;
  }
  console.log(`[preview] ${n} files, ${(size / 1e6).toFixed(1)} MB -> ${out}`); server.close();
}
