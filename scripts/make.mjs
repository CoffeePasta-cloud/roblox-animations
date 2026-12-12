// One command: voice (Chatterbox) -> word timings -> music beats + mix -> Babylon.js render -> mp4.
// node scripts/make.mjs shorts/<name> [--seconds N] [--still t1,t2] [--draft]
import { spawnSync } from 'child_process';
import path from 'path';
import fs from 'fs';
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const [dir, ...rest] = process.argv.slice(2);
if (!dir) { console.error('usage: node scripts/make.mjs shorts/<name> [--seconds N] [--still t1,t2] [--draft]'); process.exit(1); }
const run = (cmd, args) => { const r = spawnSync(cmd, args, { stdio: 'inherit', cwd: ROOT }); if (r.status) process.exit(r.status); };
const script = JSON.parse(fs.readFileSync(path.join(dir, 'script.json'), 'utf8'));
const voiced = (script.dialogue || []).some(d => d.text && !d.silent);
const py = path.join(ROOT, '.venv/bin/python');
if (voiced) run(py, ['scripts/tts.py', path.join(dir, 'script.json')]);   // voice lines (skip for music-only skits)
if (script.music) run(py, ['scripts/music.py', path.join(dir, 'script.json')]); // beats + mix the song under the voice
if (!voiced && !script.music) { console.error('script.json needs voiced "dialogue" or "music"'); process.exit(1); }
run('node', ['scripts/render.mjs', dir, ...rest]);
