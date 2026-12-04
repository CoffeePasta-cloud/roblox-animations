// One command: voice (Chatterbox) -> word timings -> Babylon.js render -> mp4.
// node scripts/make.mjs shorts/<name> [--seconds N] [--still t1,t2] [--draft]
import { spawnSync } from 'child_process';
import path from 'path';
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const [dir, ...rest] = process.argv.slice(2);
if (!dir) { console.error('usage: node scripts/make.mjs shorts/<name> [--seconds N] [--still t1,t2] [--draft]'); process.exit(1); }
const run = (cmd, args) => { const r = spawnSync(cmd, args, { stdio: 'inherit', cwd: ROOT }); if (r.status) process.exit(r.status); };
run(path.join(ROOT, '.venv/bin/python'), ['scripts/tts.py', path.join(dir, 'script.json')]);
run('node', ['scripts/render.mjs', dir, ...rest]);
