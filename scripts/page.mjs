// A page with the engine loaded, served from the repository: { page, close, script, timeline, rig, face, port }
import http from 'http'; import fs from 'fs'; import path from 'path'; import { createRequire } from 'module';
const require = createRequire(import.meta.url); let chromium; try { ({ chromium } = require('playwright')); } catch { ({ chromium } = require('/usr/local/lib/node_modules_global/playwright')); }
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const MIME = { '.js': 'text/javascript', '.html': 'text/html', '.woff2': 'font/woff2', '.glb': 'model/gltf-binary', '.png': 'image/png', '.jpg': 'image/jpeg', '.json': 'application/json' };
export const serve = (port = 0) => http.createServer((req, res) => {
  const p = path.join(ROOT, decodeURIComponent(req.url.split('?')[0]));
  if (!p.startsWith(ROOT + path.sep) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'Content-Type': MIME[path.extname(p)] || 'application/octet-stream' }); fs.createReadStream(p).pipe(res);
}).listen(port, '127.0.0.1');
export async function open(dir, html = '/src/index.html') {
  const server = serve(); await new Promise(r => server.once('listening', r)); const port = server.address().port;
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), page = await browser.newPage({ viewport: { width: 1280, height: 720 } });
  page.on('console', m => (process.env.PAGE_LOG || m.type() === 'error') && !m.text().includes('404') && console.error('[page]', m.text())); page.on('pageerror', e => console.error('[page]', e.message));
  await page.goto(`http://127.0.0.1:${port}${html}`); await page.waitForFunction(() => window.engineReady);
  const script = JSON.parse(fs.readFileSync(path.join(dir, 'script.json'), 'utf8')), timeline = JSON.parse(fs.readFileSync(path.join(dir, 'build/timeline.json'), 'utf8'));
  return { page, port, script, timeline, rig: script.rig || '/assets/RobloxRig.glb', face: script.face || '/assets/faces/neutral.png', close: async () => { await browser.close(); server.close(); } };
}
