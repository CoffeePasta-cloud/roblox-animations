// Make a prefiltered environment (.env) by photographing a short's own set: node scripts/make-env.mjs shorts/<name> x,y,z assets/env/<name>.env [scene video time]
import fs from 'fs'; import path from 'path';
import { open } from './page.mjs';
const [dir, pos, out, t] = process.argv.slice(2), { page, close, script, timeline, rig, face } = await open(dir);
script.pbr = { ...(script.pbr || {}), env: null, hemi: 1, dim: null }; script.draft = true;   // the first light comes from a plain sky light, then the picture replaces it
await page.evaluate(([s, tl, r, f]) => window.setup(s, tl, r, f), [script, timeline, rig, face]);
const b = Buffer.from(await page.evaluate(([p, u]) => window.makeEnv(p, u), [pos.split(',').map(Number), Number(t || 0)]), 'base64');
fs.mkdirSync(path.dirname(out), { recursive: true }); fs.writeFileSync(out, b); console.log(out, b.length); await close();
