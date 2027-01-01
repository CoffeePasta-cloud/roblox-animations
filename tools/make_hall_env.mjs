// assets/env/dark_hall.env: the prefiltered environment (specular mips + diffuse harmonics) of the dark corridor, for image-based light.
// Paints a small HDR panorama (cold windows on one wall, black far ends, dull floor and ceiling) and lets Babylon prefilter and pack it. Run: node tools/make_hall_env.mjs
import http from 'http'; import fs from 'fs'; import path from 'path'; import { createRequire } from 'module';
const require = createRequire(import.meta.url); let chromium; try { ({ chromium } = require('playwright')); } catch { ({ chromium } = require('/usr/local/lib/node_modules_global/playwright')); }
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..'), W = 512, H = 256, px = Buffer.alloc(W * H * 4);
const ss = (a, b, x) => { const u = Math.min(1, Math.max(0, (x - a) / (b - a))); return u * u * (3 - 2 * u); };
for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) {
  const th = (i + .5) / W * 2 * Math.PI, ph = (j + .5) / H * Math.PI, d = [Math.sin(ph) * Math.cos(th), Math.cos(ph), Math.sin(ph) * Math.sin(th)];   // seen from head height in the middle of the corridor (11 wide, 13 tall, 80 long)
  const hx = (d[0] > 0 ? 5.5 : -5.5) / d[0], hy = (d[1] > 0 ? 8.5 : -4.5) / d[1], hz = (d[2] > 0 ? 40 : -40) / d[2], t = Math.min(hx, hy, hz), p = d.map(v => v * t), fade = Math.exp(-Math.abs(p[2]) / 24);
  let c;
  if (t === hz) c = [.002, .003, .006];
  else if (t === hy) c = d[1] > 0 ? [.020, .024, .034] : [.055, .060, .078];
  else { c = [.045, .055, .075]; if (p[1] < 0) c = [.022, .018, .018];
    if (d[0] > 0) { const z = ((p[2] % 12) + 12) % 12, w = ss(3.9, 4.2, z) * (1 - ss(7.8, 8.1, z)) * ss(0, .3, p[1]) * (1 - ss(5.9, 6.2, p[1])); c = c.map((v, k) => v + w * [1.9, 2.7, 4.6][k]); } else { const z = ((p[2] % 12) + 12) % 12, w = ss(3.5, 4.5, z) * (1 - ss(7.5, 8.5, z)) * ss(-3.5, -3, p[1]) * (1 - ss(-.5, 1, p[1])); c = c.map((v, k) => v + w * [.10, .14, .24][k]); } }
  c = c.map(v => v * (.25 + .75 * fade)); const m = Math.max(...c), e = Math.ceil(Math.log2(m + 1e-9)), s = 255.9 / 2 ** e; px.set([...c.map(v => Math.max(0, Math.floor(v * s))), e + 128], (j * W + i) * 4);
}
const hdr = Buffer.concat([Buffer.from(`#?RADIANCE\nFORMAT=32-bit_rle_rgbe\n\n-Y ${H} +X ${W}\n`), px]);
const srv = http.createServer((q, r) => { if (q.url === '/h.hdr') return r.end(hdr); if (q.url === '/b.js') return fs.createReadStream(path.join(ROOT, 'node_modules/babylonjs/babylon.js')).pipe(r); r.setHeader('Content-Type', 'text/html'); r.end('<script src="/b.js"></script>'); }).listen(0);
const br = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), pg = await br.newPage(); pg.on('console', m => console.log('[page]', m.text()));
await pg.goto(`http://localhost:${srv.address().port}/`);
const b64 = await pg.evaluate(async () => { const B = BABYLON, c = document.createElement('canvas'), en = new B.Engine(c, false), sc = new B.Scene(en); sc.useRightHandedSystem = true; new B.FreeCamera('c', B.Vector3.Zero(), sc);
  const t = await new Promise((ok, no) => { const x = new B.HDRCubeTexture('/h.hdr', sc, 128, false, true, false, true, () => ok(x), (m) => no(new Error(m))); });
  const buf = new Uint8Array(await B.EnvironmentTextureTools.CreateEnvTextureAsync(t)); let s = ''; for (let i = 0; i < buf.length; i += 8192) s += String.fromCharCode(...buf.subarray(i, i + 8192)); return btoa(s); });
fs.writeFileSync(path.join(ROOT, 'assets/env/dark_hall.env'), Buffer.from(b64, 'base64')); console.log('wrote assets/env/dark_hall.env', Buffer.from(b64, 'base64').length, 'bytes'); await br.close(); srv.close();
