// Roblox R6 shorts engine: builds the scene from script.json + timeline.json and
// renders any time t deterministically (window.renderAt(t) -> JPEG data URL).
import * as THREE from 'three';
import { FBXLoader } from 'three/addons/loaders/FBXLoader.js';

const W = 1080, H = 1920;

// ---------- Noob palette (Roblox BrickColors) ----------
export const NOOB = {
  head: '#F5CD30',   // Bright yellow
  arms: '#F5CD30',
  torso: '#0D69AC',  // Bright blue
  legs: '#A4BD47',   // Br. yellowish green
};

// ---------- Default "Smile" face texture ----------
function faceTexture() {
  const c = document.createElement('canvas'); c.width = c.height = 512;
  const g = c.getContext('2d');
  g.fillStyle = '#000';
  // eyes: vertical ovals
  for (const x of [212, 300]) {
    g.beginPath(); g.ellipse(x, 205, 17, 36, 0, 0, Math.PI * 2); g.fill();
  }
  // smile: thick arc with rounded caps
  g.strokeStyle = '#000'; g.lineWidth = 15; g.lineCap = 'round';
  g.beginPath(); g.arc(256, 210, 92, Math.PI * 0.22, Math.PI * 0.78); g.stroke();
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  return t;
}

// ---------- Baseplate stud texture ----------
function studTexture(color) {
  const c = document.createElement('canvas'); c.width = c.height = 128;
  const g = c.getContext('2d');
  g.fillStyle = color; g.fillRect(0, 0, 128, 128);
  g.strokeStyle = 'rgba(0,0,0,0.10)'; g.lineWidth = 2; g.strokeRect(1, 1, 126, 126);
  const grd = g.createRadialGradient(58, 58, 4, 64, 64, 30);
  grd.addColorStop(0, 'rgba(255,255,255,0.20)'); grd.addColorStop(1, 'rgba(0,0,0,0.10)');
  g.fillStyle = grd; g.beginPath(); g.arc(64, 64, 28, 0, Math.PI * 2); g.fill();
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  return t;
}

// ---------- Split the FBX into R6 parts ----------
// The supplied rig is one unskinned mesh (head + merged body), studs units, facing +Z.
let RIG = null;
async function loadRig(url) {
  const obj = await new FBXLoader().loadAsync(url);
  obj.updateMatrixWorld(true);
  const mesh = obj.getObjectByProperty('isMesh', true);
  const geo = mesh.geometry.clone().applyMatrix4(mesh.matrixWorld).toNonIndexed();
  const pos = geo.attributes.position, nrm = geo.attributes.normal;
  const buckets = { head: [], torso: [], larm: [], rarm: [], lleg: [], rleg: [] };
  // Connected components: the head is its own piece; the body is split by position.
  const n = pos.count, par = new Int32Array(n).map((_, i) => i), seen = new Map();
  const find = (x) => { while (par[x] !== x) x = par[x] = par[par[x]]; return x; };
  const unite = (a, b) => { a = find(a); b = find(b); if (a !== b) par[a] = b; };
  for (let i = 0; i < n; i++) {
    const k = `${pos.getX(i).toFixed(3)},${pos.getY(i).toFixed(3)},${pos.getZ(i).toFixed(3)}`;
    if (seen.has(k)) unite(i, seen.get(k)); else seen.set(k, i);
    if (i % 3) unite(i, i - (i % 3));
  }
  const minY = new Map();
  for (let i = 0; i < n; i++) { const r = find(i); minY.set(r, Math.min(minY.get(r) ?? 1e9, pos.getY(i))); }
  const v = new THREE.Vector3();
  for (let i = 0; i < n; i += 3) {
    v.set(0, 0, 0);
    for (let k = 0; k < 3; k++) v.x += pos.getX(i + k) / 3, v.y += pos.getY(i + k) / 3, v.z += pos.getZ(i + k) / 3;
    let part;
    if (minY.get(find(i)) > 3.5) part = 'head';
    else if (v.x > 1.0) part = 'larm';
    else if (v.x < -1.0) part = 'rarm';
    else if (v.y < 2.0) part = v.x > 0 ? 'lleg' : 'rleg';
    else part = 'torso';
    buckets[part].push(i);
  }
  const parts = {};
  for (const [name, tris] of Object.entries(buckets)) {
    const p = new Float32Array(tris.length * 9), n = new Float32Array(tris.length * 9);
    tris.forEach((i, j) => {
      for (let k = 0; k < 3; k++) {
        p.set([pos.getX(i + k), pos.getY(i + k), pos.getZ(i + k)], j * 9 + k * 3);
        n.set([nrm.getX(i + k), nrm.getY(i + k), nrm.getZ(i + k)], j * 9 + k * 3);
      }
    });
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(p, 3));
    g.setAttribute('normal', new THREE.BufferAttribute(n, 3));
    g.computeBoundingBox();
    parts[name] = g;
  }
  // Face decal: front-facing head triangles with planar UVs.
  const hg = parts.head, hb = hg.boundingBox, hp = hg.attributes.position, hn = hg.attributes.normal;
  const fp = [], fu = [], fnm = [];
  for (let i = 0; i < hp.count; i += 3) {
    const nz = (hn.getZ(i) + hn.getZ(i + 1) + hn.getZ(i + 2)) / 3;
    if (nz < 0.05) continue;
    for (let k = 0; k < 3; k++) {
      const x = hp.getX(i + k), y = hp.getY(i + k), z = hp.getZ(i + k);
      fp.push(x, y, z); fnm.push(hn.getX(i + k), hn.getY(i + k), hn.getZ(i + k));
      fu.push((x - hb.min.x) / (hb.max.x - hb.min.x), (y - hb.min.y) / (hb.max.y - hb.min.y));
    }
  }
  const face = new THREE.BufferGeometry();
  face.setAttribute('position', new THREE.Float32BufferAttribute(fp, 3));
  face.setAttribute('normal', new THREE.Float32BufferAttribute(fnm, 3));
  face.setAttribute('uv', new THREE.Float32BufferAttribute(fu, 2));
  parts.face = face;
  RIG = parts;
}

// ---------- Character ----------
// Joint pivots (studs, rig space, character faces +Z; its left is +X).
const PIVOT = {
  root: [0, 3, 0], neck: [0, 4, 0],
  lsh: [1.5, 3.65, 0], rsh: [-1.5, 3.65, 0],
  lhip: [0.5, 2, 0], rhip: [-0.5, 2, 0],
};

class Character {
  constructor(id, cfg, faceTex) {
    this.id = id; this.cfg = cfg;
    const colors = { ...NOOB, ...(cfg.colors || {}) };
    const mat = (c) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.75, metalness: 0 });
    this.group = new THREE.Group();
    const joint = (parent, name, pivot, parentPivot) => {
      const j = new THREE.Group();
      j.position.set(pivot[0] - parentPivot[0], pivot[1] - parentPivot[1], pivot[2] - parentPivot[2]);
      parent.add(j); return j;
    };
    const attach = (j, geo, color, pivot) => {
      const m = new THREE.Mesh(geo, mat(color));
      m.position.set(-pivot[0], -pivot[1], -pivot[2]);
      m.castShadow = m.receiveShadow = true; j.add(m); return m;
    };
    const zero = [0, 0, 0];
    this.j = {};
    this.j.root = joint(this.group, 'root', PIVOT.root, zero);
    attach(this.j.root, RIG.torso, colors.torso, PIVOT.root);
    this.j.neck = joint(this.j.root, 'neck', PIVOT.neck, PIVOT.root);
    attach(this.j.neck, RIG.head, colors.head, PIVOT.neck);
    const face = new THREE.Mesh(RIG.face, new THREE.MeshStandardMaterial({
      map: faceTex, transparent: true, roughness: 0.8, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2,
    }));
    face.position.set(-PIVOT.neck[0], -PIVOT.neck[1], -PIVOT.neck[2]);
    this.j.neck.add(face);
    for (const [k, geo, col] of [['lsh', RIG.larm, colors.arms], ['rsh', RIG.rarm, colors.arms],
                                 ['lhip', RIG.lleg, colors.legs], ['rhip', RIG.rleg, colors.legs]]) {
      this.j[k] = joint(this.j.root, k, PIVOT[k], PIVOT.root);
      attach(this.j[k], geo, col, PIVOT[k]);
    }
    if (cfg.scale) this.group.scale.setScalar(cfg.scale);
  }
  apply(p, x, z, yaw) {
    const J = this.j;
    this.group.position.set(x, 0, z);
    this.group.rotation.y = yaw;
    J.root.position.set(0, PIVOT.root[1] + p.rootY, 0);
    J.root.rotation.set(p.lean, p.twist, p.tilt);
    J.neck.rotation.set(p.headPitch, p.headYaw, p.headRoll, 'YXZ');
    // arms/legs: pitch>0 = forward, roll>0 = outward
    J.lsh.rotation.set(-p.lArmP, 0, p.lArmR, 'ZXY');
    J.rsh.rotation.set(-p.rArmP, 0, -p.rArmR, 'ZXY');
    J.lhip.rotation.set(-p.lLegP, 0, p.lLegR, 'ZXY');
    J.rhip.rotation.set(-p.rLegP, 0, -p.rLegR, 'ZXY');
  }
}

// ---------- Animation presets ----------
const KEYS = ['rootY', 'lean', 'twist', 'tilt', 'headPitch', 'headYaw', 'headRoll',
  'lArmP', 'lArmR', 'rArmP', 'rArmR', 'lLegP', 'lLegR', 'rLegP', 'rLegR'];
const pose = (o = {}) => Object.fromEntries(KEYS.map(k => [k, o[k] || 0]));
const S = Math.sin, PI = Math.PI;

export const ANIMS = {
  idle: (t) => pose({ rootY: 0.03 * S(t * 2.2), lArmR: 0.05 + 0.03 * S(t * 2.2), rArmR: 0.05 + 0.03 * S(t * 2.2), headPitch: 0.03 * S(t * 1.1) }),
  wave: (t) => pose({ rArmP: 0.2, rArmR: 2.45 + 0.3 * S(t * 11), headRoll: 0.12, headYaw: -0.1, lArmR: 0.08 }),
  point: (t) => pose({ rArmP: 1.45 + 0.03 * S(t * 3), rArmR: 0.45, lean: 0.05, headPitch: -0.05 }),
  walk: (t) => { const s = S(t * 9); return pose({ rootY: 0.08 * Math.abs(S(t * 9)), lArmP: -0.7 * s, rArmP: 0.7 * s, lLegP: 0.7 * s, rLegP: -0.7 * s }); },
  run: (t) => { const s = S(t * 14); return pose({ rootY: 0.18 * Math.abs(S(t * 14)), lean: 0.2, lArmP: -1.2 * s, rArmP: 1.2 * s, lLegP: 1.0 * s, rLegP: -1.0 * s }); },
  jump: (t, d) => { const u = Math.min(1, t / Math.max(0.3, d)); const h = 4 * u * (1 - u); return pose({ rootY: 2.2 * h, lArmR: 2.6 * h, rArmR: 2.6 * h, lLegP: 0.4 * h, rLegP: -0.3 * h }); },
  shrug: (t) => pose({ lArmP: 0.5, rArmP: 0.5, lArmR: 0.45, rArmR: 0.45, rootY: 0.05 * Math.abs(S(t * 3)), headRoll: 0.18, headPitch: -0.05 }),
  cheer: (t) => pose({ lArmR: 2.8 + 0.2 * S(t * 12), rArmR: 2.8 - 0.2 * S(t * 12), rootY: 0.25 * Math.abs(S(t * 6)), headPitch: -0.15 }),
  dance: (t) => { const s = S(t * 7); return pose({ rootY: 0.1 * Math.abs(s), tilt: 0.12 * s, lArmR: 1.6 + 0.6 * s, rArmR: 1.6 - 0.6 * s, lLegR: 0.15 * Math.max(0, s), rLegR: 0.15 * Math.max(0, -s), headRoll: -0.12 * s }); },
  think: (t) => pose({ rArmP: 1.9, rArmR: -0.55, headRoll: 0.15, headYaw: 0.2, headPitch: -0.1 + 0.03 * S(t * 2) }),
  facepalm: (t) => pose({ rArmP: 2.35, rArmR: -0.6, headPitch: 0.35, lean: 0.12, headYaw: 0.05 * S(t * 3) }),
  scared: (t) => pose({ lArmP: 1.2, rArmP: 1.2, lArmR: -0.2, rArmR: -0.2, lean: -0.15, rootY: 0.02 * S(t * 40), headPitch: -0.1 }),
  laugh: (t) => pose({ lean: -0.15 + 0.08 * S(t * 16), headPitch: -0.3 + 0.1 * S(t * 16), lArmP: 0.3, rArmP: 0.3, rootY: 0.04 * S(t * 16) }),
  sit: () => pose({ rootY: -1.0, lLegP: PI / 2, rLegP: PI / 2, lArmP: 0.6, rArmP: 0.6 }),
  fall: (t, d) => { const u = Math.min(1, t / 0.35); return pose({ lean: -PI / 2 * u, rootY: -2.3 * u, lArmR: 1.2 * u, rArmR: 1.2 * u }); },
};

const lerp = (a, b, w) => a + (b - a) * w;
const smooth = (x) => x <= 0 ? 0 : x >= 1 ? 1 : x * x * (3 - 2 * x);
const easeIO = (x) => x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;

function samplePath(keys, t, fields) {
  if (!keys.length) return null;
  if (t <= keys[0].t) return keys[0];
  for (let i = 0; i < keys.length - 1; i++) {
    const a = keys[i], b = keys[i + 1];
    if (t <= b.t) {
      const w = easeIO((t - a.t) / Math.max(1e-6, b.t - a.t));
      const out = { t };
      for (const f of fields) {
        if (Array.isArray(a[f])) out[f] = a[f].map((v, k) => lerp(v, (b[f] ?? a[f])[k], w));
        else if (a[f] !== undefined) out[f] = lerp(a[f], b[f] ?? a[f], w);
      }
      return out;
    }
  }
  return keys[keys.length - 1];
}

// ---------- Subtitles: one word at a time ----------
// YouTube Shorts safe area: keep clear of the top ~12%, the bottom ~22% (title/channel UI)
// and the right ~140px (like/comment buttons). Center the word at 62% height.
const SUB = { y: H * 0.62, size: 118, maxW: 820, stroke: 18 };

function activeWord(lines, t) {
  for (const ln of lines) {
    const ws = ln.words;
    for (let i = 0; i < ws.length; i++) {
      const next = ws[i + 1];
      const hold = next ? Math.min(next.start, ws[i].end + 0.6) : ws[i].end + 0.35;
      if (t >= ws[i].start && t < hold) return { word: ws[i], char: ln.char, idx: i };
    }
  }
  return null;
}

function drawSubtitle(g, aw, t, color) {
  if (!aw) return;
  const text = aw.word.w.replace(/[.,;:]+$/, '').toUpperCase();
  let size = SUB.size;
  g.font = `900 ${size}px Montserrat`;
  const w = g.measureText(text).width;
  if (w > SUB.maxW) { size *= SUB.maxW / w; g.font = `900 ${size}px Montserrat`; }
  // pop-in: 0.75 -> 1.1 -> 1.0 over 0.14s
  const u = Math.min(1, (t - aw.word.start) / 0.14);
  const sc = u < 0.6 ? lerp(0.75, 1.1, u / 0.6) : lerp(1.1, 1.0, (u - 0.6) / 0.4);
  g.save();
  g.translate(W / 2, SUB.y); g.scale(sc, sc); g.rotate(aw.idx % 2 ? 0.02 : -0.02);
  g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round';
  g.shadowColor = 'rgba(0,0,0,0.55)'; g.shadowOffsetY = 8; g.shadowBlur = 0;
  g.lineWidth = SUB.stroke * 2 * size / SUB.size; g.strokeStyle = '#000'; g.strokeText(text, 0, 0);
  g.shadowColor = 'transparent';
  g.fillStyle = color; g.fillText(text, 0, 0);
  g.restore();
}

// ---------- Scene ----------
let renderer, scene, camera, out2d, outCanvas, chars = {}, S_, TL;

export async function setup(script, timeline, rigUrl) {
  S_ = script; TL = timeline;
  await loadRig(rigUrl);
  await document.fonts.load('900 100px Montserrat');

  renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(1); renderer.setSize(W, H);
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05;

  outCanvas = document.createElement('canvas'); outCanvas.width = W; outCanvas.height = H;
  out2d = outCanvas.getContext('2d');
  document.body.appendChild(outCanvas);

  const env = { ground: '#5BA33A', sky: ['#4FA8F0', '#CDEBFF'], fog: true, ...(script.environment || {}) };
  scene = new THREE.Scene();
  // sky gradient dome
  const skyMat = new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false,
    uniforms: { top: { value: new THREE.Color(env.sky[0]) }, bot: { value: new THREE.Color(env.sky[1]) } },
    vertexShader: 'varying vec3 vp; void main(){ vp = normalize(position); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0);}',
    fragmentShader: 'uniform vec3 top; uniform vec3 bot; varying vec3 vp; void main(){ float h = clamp(vp.y*1.6,0.0,1.0); gl_FragColor = vec4(mix(bot, top, h),1.0);\n#include <colorspace_fragment>\n}',
  });
  scene.add(new THREE.Mesh(new THREE.SphereGeometry(400, 32, 16), skyMat));
  if (env.fog) scene.fog = new THREE.Fog(env.sky[1], 60, 220);

  const tex = studTexture(env.ground); tex.repeat.set(256, 256);
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(512, 512),
    new THREE.MeshStandardMaterial({ map: tex, roughness: 0.9 }));
  ground.rotation.x = -PI / 2; ground.receiveShadow = true; scene.add(ground);

  scene.add(new THREE.HemisphereLight('#dff1ff', '#5a7a3a', 1.1));
  const sun = new THREE.DirectionalLight('#fff6e6', 2.3);
  sun.position.set(12, 25, 14); sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, { left: -20, right: 20, top: 20, bottom: -20, near: 1, far: 80 });
  sun.shadow.bias = -0.0005; sun.shadow.normalBias = 0.02;
  scene.add(sun);

  // props: simple Roblox parts
  for (const p of script.props || []) {
    const m = new THREE.Mesh(new THREE.BoxGeometry(...p.size),
      new THREE.MeshStandardMaterial({ color: p.color || '#A3A2A5', roughness: 0.8 }));
    m.position.set(...p.pos); if (p.rotY) m.rotation.y = p.rotY;
    m.castShadow = m.receiveShadow = true; scene.add(m);
  }

  const ft = faceTexture();
  for (const [id, cfg] of Object.entries(script.characters || {})) {
    const c = new Character(id, cfg, ft); chars[id] = c; scene.add(c.group);
  }
  camera = new THREE.PerspectiveCamera(40, W / H, 0.1, 1000);
}

function charState(id, t) {
  const c = chars[id], cfg = c.cfg;
  // position path: [{t, pos:[x,z], yaw}] or static position
  let x = cfg.position?.[0] || 0, z = cfg.position?.[2] || 0, yaw = cfg.rotationY || 0;
  const path = (S_.moves || []).filter(m => m.char === id).sort((a, b) => a.t - b.t);
  if (path.length) {
    const s = samplePath([{ t: -1e9, pos: [x, z], yaw }, ...path.map(m => ({ t: m.t, pos: m.pos ?? undefined, yaw: m.yaw }))]
      .map((k, i, arr) => ({ t: k.t, pos: k.pos ?? arr.slice(0, i).reverse().find(q => q.pos)?.pos, yaw: k.yaw ?? arr.slice(0, i).reverse().find(q => q.yaw !== undefined)?.yaw ?? yaw })), t, ['pos', 'yaw']);
    x = s.pos[0]; z = s.pos[1]; yaw = s.yaw;
  }
  // pose layers
  let p = ANIMS.idle(t);
  for (const a of S_.actions || []) {
    if (a.char !== id) continue;
    const fade = a.fade ?? 0.2;
    const w = Math.min(smooth((t - a.start) / fade), smooth((a.end - t) / fade));
    if (w <= 0) continue;
    const f = ANIMS[a.anim]; if (!f) continue;
    const q = f(t - a.start, a.end - a.start);
    for (const k of KEYS) p[k] = lerp(p[k], q[k], w);
  }
  // talking: small head bob per word
  for (const ln of TL.lines) {
    if (ln.char !== id) continue;
    for (const wd of ln.words) {
      const u = (t - wd.start) / Math.max(0.12, wd.end - wd.start);
      if (u >= 0 && u <= 1) { p.headPitch += 0.07 * S(u * PI); p.headRoll += 0.03 * S(u * PI) * (wd.w.length % 2 ? 1 : -1); }
    }
  }
  c.apply(p, x, z, yaw);
}

export function renderAt(t) {
  for (const id in chars) charState(id, t);
  const cam = samplePath(S_.camera || [{ t: 0, pos: [0, 4.5, 9], target: [0, 3.3, 0], fov: 40 }], t, ['pos', 'target', 'fov']);
  camera.position.set(...cam.pos);
  camera.fov = cam.fov || 40; camera.updateProjectionMatrix();
  camera.lookAt(new THREE.Vector3(...cam.target));
  if (cam.shake) camera.rotation.z += 0.01 * cam.shake * S(t * 37);
  renderer.render(scene, camera);
  out2d.drawImage(renderer.domElement, 0, 0);
  const aw = activeWord(TL.lines, t);
  const color = aw ? (S_.characters?.[aw.char]?.subtitleColor || '#FFFFFF') : '#fff';
  drawSubtitle(out2d, aw, t, color);
  return outCanvas.toDataURL('image/jpeg', 0.93);
}
