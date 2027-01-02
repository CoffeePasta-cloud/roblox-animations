// Roblox R6 shorts engine (Babylon.js). Builds the scene from script.json + timeline.json and
// renders any time t deterministically: window.renderAt(t) -> JPEG data URL.
import { toPBR, pbrLights, setShadow, tightShadow } from './pbr.js';
const B = window.BABYLON;
let W = 1080, H = 1920;   // script "size": [1920, 1080] for a wide (long-form) video
const { Vector3, Color3, Color4, Quaternion } = B;

// ---------- Noob palette (Roblox BrickColors) ----------
export const NOOB = { head: '#F5CD30', arms: '#F5CD30', torso: '#0D69AC', legs: '#A4BD47' };

// ---------- Minimal GLB reader (positions only; rig is pre-converted from FBX) ----------
async function glbChunks(url) {
  const buf = await (await fetch(url)).arrayBuffer(), dv = new DataView(buf);
  let off = 12, json, bin;
  while (off < buf.byteLength) {
    const len = dv.getUint32(off, true), type = dv.getUint32(off + 4, true);
    if (type === 0x4E4F534A) json = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, off + 8, len)));
    else bin = buf.slice(off + 8, off + 8 + len);
    off += 8 + len;
  }
  const acc = (i) => {
    const a = json.accessors[i], v = json.bufferViews[a.bufferView];
    const n = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4 }[a.type] * a.count;
    const T = a.componentType === 5126 ? Float32Array : a.componentType === 5125 ? Uint32Array : a.componentType === 5121 ? Uint8Array : Uint16Array;
    return new T(bin, (v.byteOffset || 0) + (a.byteOffset || 0), n);
  };
  return { json, bin, acc };
}

// Accessory (hat, scarf, ...) from a textured GLB: every mesh primitive, baked with its node transform.
const ACC_CACHE = {};
async function loadAccessory(url) {
  if (ACC_CACHE[url]) return ACC_CACHE[url];
  const { json, bin, acc } = await glbChunks(url), prims = [];
  for (const node of json.nodes || []) {
    if (node.mesh === undefined) continue;
    const m = B.Matrix.Compose(new Vector3(...(node.scale || [1, 1, 1])), new Quaternion(...(node.rotation || [0, 0, 0, 1])), new Vector3(...(node.translation || [0, 0, 0])));
    for (const pr of json.meshes[node.mesh].primitives) {
      const P = Float32Array.from(acc(pr.attributes.POSITION)), N = pr.attributes.NORMAL !== undefined ? Float32Array.from(acc(pr.attributes.NORMAL)) : null;
      for (let i = 0; i < P.length; i += 3) {
        const v = Vector3.TransformCoordinates(new Vector3(P[i], P[i + 1], P[i + 2]), m); P[i] = v.x; P[i + 1] = v.y; P[i + 2] = v.z;
        if (N) { const n = Vector3.TransformNormal(new Vector3(N[i], N[i + 1], N[i + 2]), m).normalize(); N[i] = n.x; N[i + 1] = n.y; N[i + 2] = n.z; }
      }
      const mat = json.materials?.[pr.material] || {}, pbr = mat.pbrMetallicRoughness || {};
      let img = null;
      const imgUrl = (tx) => { const im = json.images[json.textures[tx.index].source]; if (im.uri) return im.uri; // shared texture files are named by uri (tools/meshkit.py)
        const bv = json.bufferViews[im.bufferView]; return URL.createObjectURL(new Blob([new Uint8Array(bin, bv.byteOffset || 0, bv.byteLength)], { type: im.mimeType })); };
      if (pbr.baseColorTexture) img = imgUrl(pbr.baseColorTexture);
      prims.push({ P, N, UV: pr.attributes.TEXCOORD_0 !== undefined ? Float32Array.from(acc(pr.attributes.TEXCOORD_0)) : null,
        I: pr.indices !== undefined ? Uint32Array.from(acc(pr.indices)) : null, img, color: pbr.baseColorFactor, blend: mat.alphaMode === 'BLEND', doubleSided: !!mat.doubleSided,
        C: pr.attributes.COLOR_0 !== undefined ? Float32Array.from(acc(pr.attributes.COLOR_0)) : null, normal: mat.normalTexture ? imgUrl(mat.normalTexture) : null, bump: mat.normalTexture?.scale ?? 1,
        emissive: mat.emissiveFactor || null, x: mat.extras || null });
    }
  }
  const mn = [1e9, 1e9, 1e9], mx = [-1e9, -1e9, -1e9];
  for (const p of prims) for (let i = 0; i < p.P.length; i++) { mn[i % 3] = Math.min(mn[i % 3], p.P[i]); mx[i % 3] = Math.max(mx[i % 3], p.P[i]); }
  return (ACC_CACHE[url] = { prims, min: mn, max: mx });
}
// Built-in accessories. joint: root (torso) / neck (head) / lsh / rsh / lhip / rhip. Positions are in character studs.
// fit: centre x/z on the joint, put the model's top at "top" (y) and offset by "offset".
// material for a meshkit GLB primitive (materials with extras): textures shared by url; extras: { spec, power, flat (own light, 0-1), unlit, glow }
const KIT_TEX = {}, KIT_MAT = {};
const kitTex = (url) => KIT_TEX[url] ??= (() => { const t = new B.Texture(url, scene, false, false); t.anisotropicFilteringLevel = 8; return t; })();
function kitMaterial(pr, charFlat = null) {
  const x = pr.x, key = JSON.stringify([pr.img, pr.color, pr.normal, pr.bump, pr.emissive, x, pr.blend, pr.doubleSided, !!pr.C, charFlat]);
  if (KIT_MAT[key]) return KIT_MAT[key];
  const mt = KIT_MAT[key] = new B.StandardMaterial('kit' + Object.keys(KIT_MAT).length, scene), col = new Color3(...(pr.color || [1, 1, 1]).slice(0, 3).map(v => S_.pbr ? v : v ** 1.15)), fl = S_.pbr ? 0 : x.flat ?? charFlat ?? 0;   // pbr: real light only, no painted-on self-light
  mt.kitName = x.name;
  mt.diffuseColor = col.scale(1 - fl); if (fl) mt.emissiveColor = col.scale(fl * 0.75);
  if (pr.img) { mt.diffuseTexture = kitTex(pr.img); } // the own light is multiplied by the texture too
  if (pr.normal) { const n = kitTex(pr.normal).clone(); n.level = pr.bump; mt.bumpTexture = n; mt.invertNormalMapX = false; }
  const sp = x.spec ?? 0.04; mt.specularColor = new Color3(sp, sp, sp); mt.specularPower = x.power ?? 24;
  if (pr.emissive) mt.emissiveColor = new Color3(...pr.emissive);
  if (x.unlit) { mt.disableLighting = true; mt.diffuseColor = Color3.Black(); mt.emissiveColor = col.scale(x.level ?? 1); }
  if (pr.blend) { mt.alpha = (pr.color || [1, 1, 1, 1])[3]; mt.needDepthPrePass = !!x.prepass; if (pr.img) { mt.diffuseTexture.hasAlpha = true; mt.useAlphaFromDiffuseTexture = true; } if (x.add) mt.alphaMode = B.Engine.ALPHA_ADD; }
  if (typeof x.glow === 'number') mt.glowK = x.glow;   // "glow": 0-1 = how strong this material's halo is
  mt.noGlow = !x.glow && !x.unlit;   // soft self-light ("flat") is not a lamp: no halo round white clothes and fur
  mt.backFaceCulling = !pr.doubleSided; if (pr.doubleSided) mt.twoSidedLighting = true;
  return mt;
}
function kitMesh(name, pr, P, N, scene, upd) {
  const mm = new B.Mesh(name, scene), vd = new B.VertexData(); vd.positions = P; vd.normals = N; const ix = Array.from(pr.I || Array(P.length / 3).keys()); for (let i = 0; i < ix.length; i += 3) { const q = ix[i + 1]; ix[i + 1] = ix[i + 2]; ix[i + 2] = q; } vd.indices = ix; /* Babylon culls the other way round from glTF */ if (pr.UV) vd.uvs = pr.UV;
  if (pr.C) vd.colors = S_.pbr ? pr.C.map((v, i) => i % 4 === 3 ? v : v ** 2.2) : pr.C; vd.applyToMesh(mm, upd); mm.hasVertexAlpha = !!(pr.C && pr.blend); return mm;
}
const ACCESSORIES = {
  redCap: { file: '/assets/accessories/red_cap.glb', joint: 'neck', top: 5.52, offset: [0, 0, -0.25], rotY: Math.PI },
  coolHair: { file: '/assets/accessories/cool_hair.glb', joint: 'neck', top: 5.51, offset: [0, 0, -0.025], scale: 1.1, rotY: Math.PI },   // black spiky hair (the brother): 1.1x round the head centre, lowered 0.08, 0.025 forward of the original fit
  shortHair: { file: '/assets/accessories/short_neat_hair.glb', joint: 'neck', top: 5.34, offset: [0, 0, -0.03], rotY: Math.PI },
  topHat: { file: '/assets/accessories/top_hat.glb', joint: 'neck', top: 6.05, offset: [0, 0, -0.05], rotY: 0 },
  bunHair: { file: '/assets/accessories/bun_hair.glb', joint: 'neck', top: 5.9, offset: [0, 0, -0.15], rotY: 0 },
  longHair: { file: '/assets/accessories/long_brown_hair.glb', joint: 'neck', top: 5.55, offset: [0, 0, -0.25], rotY: Math.PI },
  blondeHair: { file: '/assets/accessories/blonde_hair.glb', joint: 'neck', top: 5.55, offset: [0, 0, -0.2], rotY: Math.PI },     // long blonde (female characters)
  blackHair: { file: '/assets/accessories/black_hair.glb', joint: 'neck', top: 5.55, offset: [0, 0, -0.2], rotY: Math.PI },       // the long blonde hair recoloured black (the sister)
  blondeHair2: { file: '/assets/accessories/blonde_hair2.glb', joint: 'neck', top: 5.55, offset: [-0.14, 0, -0.12], scale: 1.14, rotY: 0 },
  glasses: { file: '/assets/accessories/glasses.glb', joint: 'neck', top: 4.85, offset: [0, 0, 0.3], rotY: Math.PI , faceWear: true },
  roundGlasses: { file: '/assets/accessories/round_glasses.glb', joint: 'neck', top: 4.9, offset: [0, 0, 0.35], rotY: Math.PI , faceWear: true },
  dadHair: { file: '/assets/accessories/dad_hair.glb', joint: 'neck', top: 5.54, offset: [0, 0, 0.03], rotY: Math.PI },        // from assets/clothing/src/dad.obj (Handle2)
  dadGlasses: { file: '/assets/accessories/dad_glasses.glb', joint: 'neck', top: 4.9, offset: [0, 0, 0.15], rotY: Math.PI, faceWear: true }, // (Handle1)
  phoneHandR: { file: '/assets/accessories/phone_hand.glb', joint: 'rsh', top: 2.02, offset: [-1.5, 0, 0.3] }, // upright in the right fist alone, screen to the face (sitScroll)
  phoneHand: { file: '/assets/accessories/phone_hand.glb', joint: 'rsh', top: 2.02, offset: [-0.9, 0, 0.3] }, // the phone held upright between both fists, screen to the face, with sitPhone
  phone: { file: '/assets/accessories/phone.glb', joint: 'rsh', top: 2.35, offset: [-1.5, 0, 0.12] }, // a smartphone in the right fist, extending past it (screen up when the arm points ahead: sitPhone); give it "show"
  thumbsUpHand: { file: '/assets/accessories/thumbs_up_hand.glb', joint: 'rsh', top: 2.6, offset: [-1.5, 0, 0.53] }, // user's thumbs-up fist over the end of the right arm (thumb forward at rest, up when the arm points ahead); give it "show": [t0, t1] and "color"
  grandpaHair: { file: '/assets/accessories/grandpa_hair.glb', joint: 'neck', top: 5.109, offset: [0.003, 0, -0.187], rotY: Math.PI }, // the user's grandpa: white hair round the back and sides (assets/clothing/src/grandpa.obj, group handle)
  mediumHair: { file: '/assets/accessories/medium_hair.glb', joint: 'neck', top: 5.55, offset: [0, 0, -0.112], rotY: Math.PI },     // black, to the shoulder blades, open round the face: longHair shortened by tools/make_medium_hair.py
  mediumHairBed: { file: '/assets/accessories/medium_hair_bed.glb', joint: 'neck', top: 5.55, offset: [0, 0, -0.112], rotY: Math.PI },     // without the lock over her left shoulder (lying on that arm)
  youngHair: { file: '/assets/accessories/young_hair.glb', normal: '/assets/accessories/young_hair_n.png', joint: 'neck', top: 5.765, offset: [0.0438, 0, -0.0365], rotY: Math.PI / 2 }, // young grandpa: the user's black hair (src/young_hair.obj, tinted with its Kd), placed as in the export
  scarf: { file: '/assets/accessories/scarf.glb', joint: 'root', top: 4.5, offset: [0, 0, 0], scale: 1, rotY: Math.PI + 51 * Math.PI / 180 , faceWear: true },   // R faces forward, turned 51° so the long end sits on the noob's left
};

async function readGLB(url) {
  const buf = await (await fetch(url)).arrayBuffer();
  const dv = new DataView(buf);
  let off = 12, json, bin;
  while (off < buf.byteLength) {
    const len = dv.getUint32(off, true), type = dv.getUint32(off + 4, true);
    if (type === 0x4E4F534A) json = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, off + 8, len)));
    else bin = buf.slice(off + 8, off + 8 + len);
    off += 8 + len;
  }
  const prim = json.meshes[0].primitives[0];
  const acc = (i) => {
    const a = json.accessors[i], v = json.bufferViews[a.bufferView];
    const n = { SCALAR: 1, VEC2: 2, VEC3: 3 }[a.type] * a.count;
    const T = a.componentType === 5126 ? Float32Array : a.componentType === 5125 ? Uint32Array : Uint16Array;
    return new T(bin, (v.byteOffset || 0) + (a.byteOffset || 0), n);
  };
  const p = acc(prim.attributes.POSITION);
  const idx = prim.indices !== undefined ? acc(prim.indices) : null;
  if (!idx) return Float32Array.from(p);
  const out = new Float32Array(idx.length * 3);
  idx.forEach((k, j) => out.set(p.subarray(k * 3, k * 3 + 3), j * 3));
  return out; // non-indexed triangle soup
}

// ---------- Geometry helpers ----------
// Per-corner normals averaged over neighbouring faces within creaseDeg -> smooth curved surfaces.
function smoothNormals(pos, creaseDeg = 50) {
  const nTri = pos.length / 9, fn = new Float32Array(nTri * 3), map = new Map();
  const key = (i) => `${pos[i].toFixed(3)},${pos[i + 1].toFixed(3)},${pos[i + 2].toFixed(3)}`;
  for (let t = 0; t < nTri; t++) {
    const o = t * 9;
    const a = Vector3.FromArray(pos, o), b = Vector3.FromArray(pos, o + 3), c = Vector3.FromArray(pos, o + 6);
    const n = Vector3.Cross(b.subtract(a), c.subtract(a)); // area-weighted
    fn.set([n.x, n.y, n.z], t * 3);
    for (let k = 0; k < 3; k++) { const kk = key(o + k * 3); if (!map.has(kk)) map.set(kk, []); map.get(kk).push(t); }
  }
  const cos = Math.cos(creaseDeg * Math.PI / 180), out = new Float32Array(pos.length);
  const unit = (t) => Vector3.FromArray(fn, t * 3).normalize();
  for (let t = 0; t < nTri; t++) {
    const me = unit(t);
    for (let k = 0; k < 3; k++) {
      const s = new Vector3();
      for (const u of map.get(key(t * 9 + k * 3))) if (Vector3.Dot(unit(u), me) >= cos) s.addInPlace(Vector3.FromArray(fn, u * 3));
      s.normalize(); out.set([s.x, s.y, s.z], t * 9 + k * 3);
    }
  }
  return out;
}

// Rounded box (true round edges + smooth normals) centred at c with half-extents h.
function roundedBox(c, h, r = 0.12, seg = 5) {
  const P = [], N = [], I = [], F = []; // F: per vertex [face slot (-x,+x,-y,+y,-z,+z), u 0..1, v 0..1] for clothing atlases
  const coords = (a) => { const l = []; for (let k = 0; k <= seg; k++) l.push(-a + r * k / seg); for (let k = 0; k <= seg; k++) l.push(a - r + r * k / seg); return l; };
  const core = h.map(v => v - r);
  for (const [ax, u, v] of [[0, 1, 2], [1, 2, 0], [2, 0, 1]]) for (const sgn of [-1, 1]) {
    const slot = ax * 2 + (sgn > 0 ? 1 : 0);
    const U = coords(h[u]), V = coords(h[v]), base = P.length / 3;
    for (const vv of V) for (const uu of U) {
      const p = []; p[ax] = sgn * h[ax]; p[u] = uu; p[v] = vv;
      const cl = p.map((x, i) => Math.max(-core[i], Math.min(core[i], x)));
      let d = p.map((x, i) => x - cl[i]); const len = Math.hypot(...d); d = d.map(x => x / len);
      P.push(...cl.map((x, i) => c[i] + x + d[i] * r)); N.push(...d); F.push(slot, (uu + h[u]) / (2 * h[u]), (vv + h[v]) / (2 * h[v]));
    }
    const nu = U.length;
    for (let j = 0; j < V.length - 1; j++) for (let i = 0; i < nu - 1; i++) {
      const a = base + j * nu + i, b = a + 1, cc = a + nu, dd = cc + 1;
      if (sgn > 0) I.push(a, b, dd, a, dd, cc); else I.push(a, dd, b, a, cc, dd);
    }
  }
  return { positions: P, normals: N, indices: I, F };
}

// ---------- Split the rig into R6 parts ----------
// The supplied rig is one unskinned mesh (head + merged body) in studs, facing +Z.
let RIG = null;
async function loadRig(url) {
  const pos = await readGLB(url);
  const n = pos.length / 3, par = new Int32Array(n).map((_, i) => i), seen = new Map();
  const find = (x) => { while (par[x] !== x) x = par[x] = par[par[x]]; return x; };
  const unite = (a, b) => { a = find(a); b = find(b); if (a !== b) par[a] = b; };
  for (let i = 0; i < n; i++) {
    const k = `${pos[i * 3].toFixed(3)},${pos[i * 3 + 1].toFixed(3)},${pos[i * 3 + 2].toFixed(3)}`;
    if (seen.has(k)) unite(i, seen.get(k)); else seen.set(k, i);
    if (i % 3) unite(i, i - (i % 3));
  }
  const minY = new Map();
  for (let i = 0; i < n; i++) { const r = find(i); minY.set(r, Math.min(minY.get(r) ?? 1e9, pos[i * 3 + 1])); }
  const tris = { head: [], torso: [], larm: [], rarm: [], lleg: [], rleg: [] };
  for (let i = 0; i < n; i += 3) {
    const cx = (pos[i * 3] + pos[i * 3 + 3] + pos[i * 3 + 6]) / 3, cy = (pos[i * 3 + 1] + pos[i * 3 + 4] + pos[i * 3 + 7]) / 3;
    const part = minY.get(find(i)) > 3.5 ? 'head' : cx > 1 ? 'larm' : cx < -1 ? 'rarm' : cy < 2 ? (cx > 0 ? 'lleg' : 'rleg') : 'torso';
    tris[part].push(...pos.subarray(i * 3, i * 3 + 9));
  }
  const parts = {};
  for (const [k, arr] of Object.entries(tris)) {
    const p = Float32Array.from(arr), mn = [1e9, 1e9, 1e9], mx = [-1e9, -1e9, -1e9];
    for (let i = 0; i < p.length; i++) { mn[i % 3] = Math.min(mn[i % 3], p[i]); mx[i % 3] = Math.max(mx[i % 3], p[i]); }
    parts[k] = { pos: p, min: mn, max: mx };
  }
  // Head: the rig's own mesh with smoothed normals. Body parts: the rig's block sizes rebuilt as rounded boxes.
  parts.head.normals = smoothNormals(parts.head.pos, 55);
  RIG = parts;
}

function meshFromSoup(name, pos, normals, scene, uvs) {
  const m = new B.Mesh(name, scene), vd = new B.VertexData();
  vd.positions = pos; vd.normals = normals; vd.indices = [...Array(pos.length / 3).keys()];
  if (uvs) vd.uvs = uvs;
  vd.applyToMesh(m); return m;
}

// Roblox WedgePart: a triangular prism, full height at -z, sloping to zero height at +z
// "shape": "curtain": a sheer curtain in a slow breeze. size [width, height, 0]; "pos" = its top corner on the fixed side; "along" / "out": world
// directions [x, z] of its width and of the breeze. "folds", "fold" (depth), "sway" (how far the free edge drifts, studs), "wave" (how deep the waves are),
// "rate" (waves per second), "hang" (1.4: only the hem moves much; 1: all of it), "push": { by, a: [a0, a1], v: [v0, v1] } leads the cloth out through an open window (a: 0 fixed side - 1 free edge, v: 0 top - 1 hem).
// Its shading follows the folds and ignores the lights (light shines through it).
function curtainMesh(name, p, scene) {
  const nx = 90, ny = 44, idx = []; for (let i = 0; i < nx; i++) for (let j = 0; j < ny; j++) { const q = i * (ny + 1) + j; idx.push(q, q + 1, q + ny + 1, q + 1, q + ny + 2, q + ny + 1); }
  const n = (nx + 1) * (ny + 1), pos = new Float32Array(n * 3), nor = new Float32Array(n * 3), col = new Float32Array(n * 4).fill(1), m = new B.Mesh(name, scene), vd = new B.VertexData();
  vd.positions = pos; vd.indices = idx; vd.normals = nor; vd.colors = col; vd.applyToMesh(m, true);
  const mt = new B.StandardMaterial(name + 'M', scene); mt.emissiveColor = Color3.White(); mt.diffuseColor = Color3.Black(); mt.specularColor = Color3.Black(); mt.disableLighting = true; mt.backFaceCulling = false; mt.alpha = p.alpha ?? 0.9;
  m.material = mt; m.hasVertexAlpha = false; m.useVertexColors = true; m.alwaysSelectAsActiveMesh = true; return { m, nx, ny, idx, pos, nor, col, base: Color3.FromHexString(p.color || '#FFFFFF'), shade: Color3.FromHexString(p.shade || '#B9AFA6') };
}
function animateCurtain(p, t) {
  const c = p.cloth, { nx, ny, pos, nor, col } = c, [w, h] = p.size, A = p.along, O = p.out, F = p.folds ?? 7, fd = p.fold ?? 0.16, R = 2 * PI * (p.rate ?? 0.3), sway = p.sway ?? 0.9, wv = p.wave ?? 0.3, P = p.push;
  const ss = (x, [a, b]) => { const u = Math.min(1, Math.max(0, (x - a) / (b - a))); return u * u * (3 - 2 * u); };
  for (let i = 0; i <= nx; i++) for (let j = 0; j <= ny; j++) {
    const a = i / nx, v = j / ny, k = 3 * (i * (ny + 1) + j), hang = v ** (p.hang ?? 1.4) * (0.25 + 0.75 * a);
    const al = a * w + sway * hang * (0.55 + 0.45 * S(R * t - 1.6 * v)) + 0.05 * S(2 * PI * F * a + 1.2);
    const dp = fd * (1 - 0.35 * v) * S(2 * PI * F * a + 0.9 * v * S(R * 0.8 * t + 3 * a)) + wv * hang * (S(R * t - 4.2 * v - 2.4 * a) + 0.45 * S(1.7 * R * t - 7.5 * v - 4.5 * a + 1)) + (P ? P.by * ss(a, P.a) * ss(v, P.v) : 0);
    pos[k] = p.pos[0] + A[0] * al + O[0] * dp; pos[k + 1] = p.pos[1] - h * v + 0.28 * hang * v * (0.6 + 0.4 * S(R * t - 1.6 * v + 0.8)); pos[k + 2] = p.pos[2] + A[1] * al + O[1] * dp;
  }
  B.VertexData.ComputeNormals(pos, c.idx, nor);
  const L = [A[0] * 0.75 + O[0] * 0.6, 0.28, A[1] * 0.75 + O[1] * 0.6];
  for (let q = 0; q < pos.length / 3; q++) { let d = nor[3 * q] * L[0] + nor[3 * q + 1] * L[1] + nor[3 * q + 2] * L[2]; const n0 = nor[3 * q] * O[0] + nor[3 * q + 2] * O[1]; if (n0 < 0) d = -d;
    const u = Math.min(1, Math.max(0, 0.45 + 0.6 * d)), g = Color3.Lerp(c.shade, c.base, u); col[4 * q] = g.r; col[4 * q + 1] = g.g; col[4 * q + 2] = g.b; }
  c.m.updateVerticesData('position', pos); c.m.updateVerticesData('normal', nor); c.m.updateVerticesData('color', col); c.m.refreshBoundingInfo();
}
// "shape": "paper": a thin sheet (size [w, _, d], "image" on its +y side, laid out like on a box's top) with a soft bend:
// "curl": [both long edges up, the -x end up, one corner up] in studs
function paperMesh(name, size, curl, scene) {
  const box = B.MeshBuilder.CreateBox('tmp', { width: 1, height: 1, depth: 1, faceUV: [0, 1, 2, 3, 4, 5].map(() => new B.Vector4(0, 0, 1, 1)) }, scene);
  const P = box.getVerticesData('position'), N = box.getVerticesData('normal'), U = box.getVerticesData('uv'), top = {}; box.dispose();
  for (let v = 0; v < P.length / 3; v++) if (N[3 * v + 1] > 0.9) top[(P[3 * v] > 0 ? 1 : 0) + ',' + (P[3 * v + 2] > 0 ? 1 : 0)] = [U[2 * v], U[2 * v + 1]];
  const nx = 28, nz = 22, pos = [], uv = [], idx = [], nor = [], at = (a, b, k) => (1 - a) * ((1 - b) * top['0,0'][k] + b * top['0,1'][k]) + a * ((1 - b) * top['1,0'][k] + b * top['1,1'][k]);
  for (let i = 0; i <= nx; i++) for (let j = 0; j <= nz; j++) {
    const a = i / nx, b = j / nz, e = 2 * b - 1, c = Math.max(0, (1 - a) + b - 1.25) / 0.75;
    pos.push((a - 0.5) * size[0], curl[0] * e * e + curl[1] * (1 - a) ** 2.2 + curl[2] * c * c, (b - 0.5) * size[2]); uv.push(at(a, b, 0), at(a, b, 1));
  }
  for (let i = 0; i < nx; i++) for (let j = 0; j < nz; j++) { const q = i * (nz + 1) + j; idx.push(q, q + nz + 1, q + 1, q + 1, q + nz + 1, q + nz + 2); }
  B.VertexData.ComputeNormals(pos, idx, nor); if (nor[1] < 0) for (let k = 0; k < nor.length; k++) nor[k] = -nor[k];
  const vd = new B.VertexData(); vd.positions = pos; vd.indices = idx; vd.normals = nor; vd.uvs = uv;
  const m = new B.Mesh(name, scene); vd.applyToMesh(m); return m;
}
function wedgeMesh(name, size, scene) {
  const [x, y, z] = size.map(v => v / 2);
  const v = [[-x, -y, z], [x, -y, z], [-x, -y, -z], [x, -y, -z], [-x, y, -z], [x, y, -z]];
  const faces = [[0, 2, 3], [0, 3, 1], [2, 4, 5], [2, 5, 3], [0, 1, 5], [0, 5, 4], [0, 4, 2], [1, 3, 5]];
  const pos = [], idx = [];
  for (const f of faces) for (const w of [f, [f[0], f[2], f[1]]]) { for (const k of w) { pos.push(...v[k]); idx.push(idx.length); } }
  const m = new B.Mesh(name, scene), vd = new B.VertexData(), nrm = [];
  B.VertexData.ComputeNormals(pos, idx, nrm); vd.positions = pos; vd.indices = idx; vd.normals = nrm; vd.applyToMesh(m);
  return m;
}

// ---------- Character ----------
const PIVOT = { root: [0, 3, 0], neck: [0, 4, 0], lsh: [1.5, 3.65, 0], rsh: [-1.5, 3.65, 0], lhip: [0.5, 2, 0], rhip: [-0.5, 2, 0] };
const FACE_SCALE = 0.9; // face decal size relative to the head front
const PART_OF = { lsh: 'larm', rsh: 'rarm', lhip: 'lleg', rhip: 'rleg' };
// Female torso (Roblox woman torso, measured from the user's female OBJ exports): narrower, shallower waist a quarter of the
// way up, full hips and chest. Built as a loft of rounded-rectangle sections; same F (face slot, u, v) as roundedBox so
// clothing atlases map onto it the same way. Sections: [y, half width, half depth] in a 2x2x1 torso.
const FEMALE_SECTIONS = [[-1, 0.94, 0.45], [-0.94, 1, 0.49], [-0.25, 0.7, 0.34], [0.49, 1, 0.5], [0.94, 1, 0.5], [1, 0.94, 0.44]];
function femaleTorso(c, h) {
  const sx = h[0] / 1, sy = h[1] / 1, sz = h[2] / 0.5, K = 4, rr = 0.1;
  const ring = ([y, w, d]) => { // rounded rectangle, counter-clockwise seen from +y
    const pts = [], cw = w - rr, cd = d - rr;
    for (const [qx, qz, a0] of [[1, 1, 0], [-1, 1, Math.PI / 2], [-1, -1, Math.PI], [1, -1, 1.5 * Math.PI]])
      for (let k = 0; k <= K; k++) { const a = a0 + (k / K) * Math.PI / 2; pts.push([(qx * cw + rr * Math.cos(a)) * sx + c[0], y * sy + c[1], (qz * cd + rr * Math.sin(a)) * sz + c[2]]); }
    return pts;
  };
  const R = FEMALE_SECTIONS.map(ring), n = R[0].length, P = [];
  const tri = (a, b, d) => P.push(...a, ...b, ...d);
  for (let s = 0; s < R.length - 1; s++) for (let i = 0; i < n; i++) {
    const j = (i + 1) % n, a = R[s][i], b = R[s][j], cc = R[s + 1][i], dd = R[s + 1][j];
    tri(a, dd, b); tri(a, cc, dd);
  }
  const top = [c[0], c[1] + sy, c[2]], bot = [c[0], c[1] - sy, c[2]], L = R.length - 1;
  for (let i = 0; i < n; i++) { const j = (i + 1) % n; tri(R[L][i], top, R[L][j]); tri(R[0][i], R[0][j], bot); }
  const pos = Float32Array.from(P), N = smoothNormals(pos, 50), F = [];
  for (let t = 0; t < pos.length; t += 9) { // face slot from the triangle's normal; u, v from the position over the torso bounds
    const e1 = [0, 1, 2].map(k => pos[t + 3 + k] - pos[t + k]), e2 = [0, 1, 2].map(k => pos[t + 6 + k] - pos[t + k]);
    const fn = [e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0]];
    const ax = [0, 1, 2].reduce((m, k) => Math.abs(fn[k]) > Math.abs(fn[m]) ? k : m, 0), slot = ax * 2 + (fn[ax] > 0 ? 1 : 0);
    const [u, v] = [[1, 2], [2, 0], [0, 1]][ax];
    for (let k = 0; k < 3; k++) { const p = [pos[t + k * 3], pos[t + k * 3 + 1], pos[t + k * 3 + 2]]; F.push(slot, (p[u] - c[u] + h[u]) / (2 * h[u]), (p[v] - c[v] + h[v]) / (2 * h[v])); }
  }
  return { positions: pos, normals: N, indices: [...Array(pos.length / 3).keys()], F };
}
// outfits that are a woman's clothes give the character the female torso unless "body" says otherwise
const FEMALE_OUTFITS = new Set(['femaleStudent', 'teacher', 'mom']);
// Clothing: atlases baked from Roblox character OBJ exports by tools/clothing-bake.py (864x720, a 144 px row per part,
// a 144 px slot per face with an 8 px edge-repeat gutter, 64 px per stud; transparent where the OBJ texture was skin, so the character keeps its own skin colours).
// Per character: "outfit": "maleStudent" | "femaleStudent" | "teacher" | "mom" | "/path/atlas.png".
export const OUTFITS = { maleStudent: '/assets/clothing/male_student.png', femaleStudent: '/assets/clothing/f_student.png', teacher: '/assets/clothing/teacher.png', mom: '/assets/clothing/mom.png', dad: '/assets/clothing/dad.png', grandpa: '/assets/clothing/grandpa.png' };
const OUTFIT_IMG = {}, OUTFIT_ROW = { torso: 0, larm: 1, rarm: 2, lleg: 3, rleg: 4 };
// the main character wears the male student uniform unless its "outfit" says otherwise (false = none)
function outfitOf(id, cfg) { const main = S_.mainCharacter ?? Object.keys(S_.characters || {})[0]; return cfg.outfit !== undefined ? cfg.outfit : id === main ? 'maleStudent' : null; }
async function loadOutfit(url) {
  if (OUTFIT_IMG[url]) return;
  const im = new Image(); im.src = url; await im.decode(); OUTFIT_IMG[url] = im;
}

// a face picture cut in two along the emptiest row between the eyes and the mouth: [eyes, mouth] textures (made once in setup)
const LAYERS = new Map();
async function cutFace(tex, url) {
  const im = new Image(); im.src = url; await im.decode(); const w = im.width, h = im.height, c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(im, 0, 0);
  const D = g.getImageData(0, 0, w, h).data, row = []; for (let y = 0; y < h; y++) { let a = 0; for (let x = 0; x < w; x++) a += D[(y * w + x) * 4 + 3]; row.push(a); }
  const y0 = Math.round(h * 0.42), y1 = Math.round(h * 0.72); let lo = Infinity; for (let y = y0; y < y1; y++) lo = Math.min(lo, row[y]); let best = [0, y0], run = 0;   // the middle of the longest stretch of emptiest rows
  for (let y = y0; y <= y1; y++) { if (y < y1 && row[y] <= lo + 255) run++; else { if (run > best[0]) best = [run, y - run / 2]; run = 0; } }
  const cut = Math.round(best[1]);
  LAYERS.set(tex, [[0, cut], [cut, h]].map(([a, b], k) => { const dt = new B.DynamicTexture('faceLayer' + LAYERS.size + k, { width: w, height: h }, scene, true), x = dt.getContext(); x.clearRect(0, 0, w, h); x.drawImage(im, 0, a, w, b - a, 0, a, w, b - a); dt.update(true); dt.hasAlpha = true; dt.wrapU = dt.wrapV = B.Texture.CLAMP_ADDRESSMODE; dt.anisotropicFilteringLevel = 8; return dt; }));
  LAYERS.get(tex).cut = cut;
}
// faces whose pupils can move (tools/eye_rig.py, assets/faces/rig/rig.json): redraws the eyes layer = the face with empty eyes + the pupils, moved, seen only inside the eye openings
const PUPILS = new Map(); let pupilCv = null;
async function loadPupils(tex, name, half) {
  const L = LAYERS.get(tex); if (!L) return; const im = await Promise.all(['base', 'pupil', 'open'].map(async (k) => { const i = new Image(); i.src = `/assets/faces/rig/${name}_${k}.png`; await i.decode(); return i; }));
  PUPILS.set(L[0], { im, half, cut: L.cut, at: '' });
}
function movePupils(eyes, px, py) {   // px: + = the character's left, py: + = up; 1 = half an eye wide
  const P = PUPILS.get(eyes); if (!P) return; const [base, pup, open] = P.im, w = base.width, h = base.height, dx = Math.round(px * P.half * 4) / 4, dy = Math.round(-py * P.half * 4) / 4, k = dx + ',' + dy; if (k === P.at) return; P.at = k;
  if (!pupilCv) pupilCv = document.createElement('canvas'); pupilCv.width = w; pupilCv.height = h; const g = pupilCv.getContext('2d'); g.drawImage(pup, dx, dy); g.globalCompositeOperation = 'destination-in'; g.drawImage(open, 0, 0);
  const x = eyes.getContext(); x.clearRect(0, 0, w, h); x.drawImage(base, 0, 0, w, P.cut, 0, 0, w, P.cut); x.drawImage(pupilCv, 0, 0); eyes.update(true);
}
const faceLayers = (tex) => LAYERS.get(tex) || [tex, tex];

class Character {
  constructor(id, cfg, scene, faceTex, shadow) {
    this.id = id; this.cfg = cfg;
    const colors = { ...NOOB, ...(cfg.colors || {}) };
    const mat = (hex) => {
      const m = new B.StandardMaterial(id + hex, scene);
      const base = Color3.FromHexString(hex), flat = S_.pbr ? 0 : S_.charFlat ?? (LIGHTING[S_.lighting || 'skit'] || {}).charFlat ?? 0.55; // flatter, Roblox-like shading: less light response, more own colour, so skin reads the same in sun and shade
      m.diffuseColor = base.scale(1 - flat); m.emissiveColor = base.scale(flat * 0.75);
      const sp = S_.lightingOverrides?.specular ?? (LIGHTING[S_.lighting || 'skit'] || {}).specular ?? 0.15; m.specularColor = new Color3(sp, sp, sp); m.specularPower = 24;
      m.backFaceCulling = false;
      return m;
    };
    this.root = new B.TransformNode(id, scene);
    const joint = (name, parent, pv, ppv) => {
      const j = new B.TransformNode(id + name, scene); j.parent = parent;
      j.position = new Vector3(pv[0] - ppv[0], pv[1] - ppv[1], pv[2] - ppv[2]);
      j.rotationQuaternion = Quaternion.Identity(); return j;
    };
    const of = outfitOf(id, cfg), outfitUrl = of ? (OUTFITS[of] || of) : null, outfitImg = outfitUrl && OUTFIT_IMG[outfitUrl];
    let outfitMat = null;
    if (outfitImg) { // one texture per character: the character's skin colour (colors.skin, else the head colour) with the clothing drawn over it
      // bare skin wherever the clothes don't cover; the atlas texture is read as sRGB (linearised once more than a plain
      // colour), so the fill is pre-brightened to come out the same colour as the head
      const sk0 = Color3.FromHexString(colors.skin || colors.head), skin = S_.pbr ? sk0.toHexString() : new Color3(...[sk0.r, sk0.g, sk0.b].map(v => Math.pow(v, 1 / 2.2))).toHexString();
      const draw = (name) => {
        const dt = new B.DynamicTexture(id + name, { width: outfitImg.width, height: outfitImg.height }, scene, true), cx = dt.getContext();   // atlases may be 864x720 or a whole multiple of it
        cx.fillStyle = skin; cx.fillRect(0, 0, outfitImg.width, outfitImg.height); cx.drawImage(outfitImg, 0, 0); dt.update(false);
        dt.wrapU = dt.wrapV = B.Texture.CLAMP_ADDRESSMODE; dt.anisotropicFilteringLevel = 8; return dt;
      };
      const flat = S_.pbr ? 0 : S_.charFlat ?? (LIGHTING[S_.lighting || 'skit'] || {}).charFlat ?? 0.55; // same flat Roblox shading as plain parts
      outfitMat = mat('#FFFFFF'); outfitMat.diffuseTexture = draw('outfitD'); outfitMat.diffuseColor = new Color3(1 - flat, 1 - flat, 1 - flat);
      const et = draw('outfitE'); et.level = flat * 0.75; outfitMat.emissiveTexture = et; outfitMat.emissiveColor = Color3.Black();
    }
    const box = (part, color, j, pv) => {
      const p = RIG[part], h = [0, 1, 2].map(i => (p.max[i] - p.min[i]) / 2), c = [0, 1, 2].map(i => (p.max[i] + p.min[i]) / 2 - pv[i]);
      const female = part === 'torso' && (cfg.body ? cfg.body === 'female' : FEMALE_OUTFITS.has(of));
      const g = female ? femaleTorso(c, h) : roundedBox(c, h, 0.13), m = new B.Mesh(id + part, scene), vd = new B.VertexData();
      vd.positions = g.positions; vd.normals = g.normals; vd.indices = g.indices;
      if (outfitMat) { // face slot + (u, v) on the face -> atlas pixel; edge texels clamped so no neighbour bleeds in
        const uvs = [], AX = [[1, 2], [1, 2], [2, 0], [2, 0], [0, 1], [0, 1]], row = OUTFIT_ROW[part];
        for (let i = 0; i < g.F.length; i += 3) {
          const slot = g.F[i], [u, v] = AX[slot], wu = 2 * h[u] * 64, hv = 2 * h[v] * 64;
          const pu = Math.min(Math.max(g.F[i + 1], 0.5 / wu), 1 - 0.5 / wu) * wu, pv2 = Math.min(Math.max(g.F[i + 2], 0.5 / hv), 1 - 0.5 / hv) * hv;
          uvs.push((slot * 144 + 8 + pu) / 864, (row * 144 + 8 + pv2) / 720); // canvas uploaded without flipping: v grows downward like the atlas
        }
        vd.uvs = uvs;
      }
      vd.applyToMesh(m);
      m.material = outfitMat || mat(color); m.parent = j; m.receiveShadows = true; shadow.addShadowCaster(m); return m;
    };
    this.j = { root: joint('root', this.root, PIVOT.root, [0, 0, 0]) };
    box('torso', colors.torso, this.j.root, PIVOT.root);
    this.j.neck = joint('neck', this.j.root, PIVOT.neck, PIVOT.root);
    const head = meshFromSoup(id + 'head', RIG.head.pos, RIG.head.normals, scene);
    head.position = new Vector3(...PIVOT.neck.map(v => -v)); head.parent = this.j.neck;
    head.material = mat(colors.head); head.receiveShadows = false; shadow.addShadowCaster(head); // a hat must not shade its own face dark
    // face decal: front-facing head triangles with planar UVs
    const hp = RIG.head.pos, hn = RIG.head.normals, mn = RIG.head.min, mx = RIG.head.max, fp = [], fnm = [], fu = [];
    for (let i = 0; i < hp.length; i += 9) {
      if ((hn[i + 2] + hn[i + 5] + hn[i + 8]) / 3 < 0.05) continue;
      for (let k = 0; k < 9; k += 3) {
        fp.push(hp[i + k], hp[i + k + 1], hp[i + k + 2]); fnm.push(hn[i + k], hn[i + k + 1], hn[i + k + 2]);
        fu.push(0.5 + ((hp[i + k] - mn[0]) / (mx[0] - mn[0]) - 0.5) / FACE_SCALE, 0.5 + ((hp[i + k + 1] - mn[1]) / (mx[1] - mn[1]) - 0.5 - (cfg.faceY || 0)) / FACE_SCALE); // faceY: raise the face (fraction of head height), e.g. above a scarf
      }
    }
    const face = meshFromSoup(id + 'face', Float32Array.from(fp), Float32Array.from(fnm), scene, fu);
    const fm = new B.StandardMaterial(id + 'faceMat', scene);
    fm.diffuseTexture = faceTex; fm.useAlphaFromDiffuseTexture = true;
    fm.specularColor = new Color3(0.1, 0.1, 0.1); fm.zOffset = -2; fm.backFaceCulling = false;
    face.material = fm; face.parent = this.j.neck; face.position = head.position.clone(); this.faceMesh = face;
    if (ACTIONS.some(a => a.char === id && a.keys?.some(k => k.eyeX || k.eyeY || k.mouthX || k.mouthY || k.pupilX || k.pupilY))) { // eyes and mouth on two layers of their own, which can slide over the head
      const m2 = fm.clone(id + 'mouthMat'), low = face.clone(id + 'mouth'); low.material = m2; this.mouthMat = m2; this.mouthMesh = low;
      for (const q of [face, low]) { q.scaling.set(1.006, 1, 1.006); q.position.y = head.position.y; }
    }
    this.faceDefault = (cfg.face && FACES[cfg.face]) || faceTex; fm.diffuseTexture = this.faceDefault; this.faceMat = fm;   // cfg.face: this character's own default face (assets/faces/<name>.png)
    for (const k of ['lsh', 'rsh', 'lhip', 'rhip']) {
      this.j[k] = joint(k, this.j.root, PIVOT[k], PIVOT.root);
      box(PART_OF[k], k.endsWith('sh') ? colors.arms : colors.legs, this.j[k], PIVOT[k]);
    }
    // wrist button: small glowing disc on the front of the left wrist; colour can change over time
    const btn = cfg.button ?? S_.buttons;
    if (btn) {
      const b = typeof btn === 'object' ? btn : {};
      this.btnMat = new B.StandardMaterial(id + 'btn', scene);
      this.btnMat.specularColor = new Color3(0.5, 0.5, 0.5);
      const disc = B.MeshBuilder.CreateCylinder(id + 'btnMesh', { diameter: 0.42, height: 0.14, tessellation: 24 }, scene);
      disc.rotation.x = PI / 2; disc.parent = this.j.lsh; disc.position = new Vector3(0.02, 2.45 - PIVOT.lsh[1], 0.55);
      disc.material = this.btnMat; this.btnMesh = disc;
      const ring = B.MeshBuilder.CreateCylinder(id + 'btnRing', { diameter: 0.56, height: 0.08, tessellation: 24 }, scene);
      ring.rotation.x = PI / 2; ring.parent = this.j.lsh; ring.position = new Vector3(0.02, 2.45 - PIVOT.lsh[1], 0.52);
      const rm = new B.StandardMaterial(id + 'btnRingMat', scene); rm.diffuseColor = Color3.FromHexString('#2B2B30'); ring.material = rm;
      this.btnKeys = [{ t: -1e9, color: b.color || '#E3171B' }, ...(b.changes || []).map(c => ({ t: parseT(c.t), color: c.color }))].sort((a, b) => a.t - b.t);
    }
    // "pencil": { hand: "r"|"l", show: [t0, t1], rotX, rotZ, surface, length }: a pencil held at the end of the fist,
    // standing upright (rotX ≈ arm pitch - lean), its tip kept on the paper at world height "surface" (else it hangs
    // its length below the hand)
    this.pencils = [];
    for (const pc of [].concat(cfg.pencil || [])) {
      const jn = this.j[pc.hand === 'l' ? 'lsh' : 'rsh'], g = new B.TransformNode(id + 'pencil', scene); g.parent = jn;
      g.position = new Vector3(...(pc.pos || [0, -1.78, 0.0])); g.rotation.x = pc.rotX ?? 1.0; g.rotation.z = pc.rotZ ?? 0;
      const inner = new B.TransformNode(id + 'pencilIn', scene); inner.parent = g;
      const pm = (c) => { const m = new B.StandardMaterial(id + 'pcm' + c, scene); m.diffuseColor = Color3.FromHexString(c); m.specularColor = new Color3(0.1, 0.1, 0.1); return m; };
      const L = pc.length ?? 1.5, add = (mesh, y, c) => { mesh.parent = inner; mesh.position.y = y; mesh.material = pm(c); shadow.addShadowCaster(mesh); };
      // built with the lead tip at y = 0 (the inner node's origin)
      if (pc.pen) {   // a ballpoint pen: metal tip, dark grip, coloured barrel and cap end ("color", default blue)
        const pcol = pc.color || '#2457C5', dark = Color3.FromHexString(pcol).scale(0.55).toHexString();
        add(B.MeshBuilder.CreateCylinder(id + 'pnt', { diameterTop: 0.05, diameterBottom: 0.0, height: 0.08, tessellation: 10 }, scene), 0.04, '#C9CCD2');
        add(B.MeshBuilder.CreateCylinder(id + 'png', { diameterTop: 0.11, diameterBottom: 0.05, height: 0.25, tessellation: 12 }, scene), 0.205, dark);
        add(B.MeshBuilder.CreateCylinder(id + 'pnb', { diameter: 0.11, height: L, tessellation: 12 }, scene), 0.33 + L / 2, pcol);
        add(B.MeshBuilder.CreateCylinder(id + 'pnc', { diameterTop: 0.08, diameterBottom: 0.12, height: 0.14, tessellation: 12 }, scene), 0.4 + L, dark);
        add(B.MeshBuilder.CreateBox(id + 'pnk', { width: 0.03, height: 0.45, depth: 0.04 }, scene), 0.15 + L, dark); inner.getChildren().at(-1).position.x = 0.07;
        this.pencils.push({ g, inner, L, surface: pc.surface, lean: pc.lean ?? 0, hold: (pc.hold || []).map(r => r.map(parseT)), show: pc.show ? (Array.isArray(pc.show[0]) ? pc.show : [pc.show]).map(r => r.map(parseT)) : null }); continue;
      }
      add(B.MeshBuilder.CreateCylinder(id + 'pcl', { diameterTop: 0.03, diameterBottom: 0.0, height: 0.05, tessellation: 6 }, scene), 0.025, '#333333');  // lead
      add(B.MeshBuilder.CreateCylinder(id + 'pcw', { diameterTop: 0.13, diameterBottom: 0.03, height: 0.2, tessellation: 6 }, scene), 0.15, '#F3D5A8');   // sharpened wood
      add(B.MeshBuilder.CreateCylinder(id + 'pcb', { diameter: 0.13, height: L, tessellation: 6 }, scene), 0.25 + L / 2, '#F2C230');                     // hexagonal yellow body
      add(B.MeshBuilder.CreateCylinder(id + 'pcf', { diameter: 0.14, height: 0.07, tessellation: 12 }, scene), 0.23 + L, '#C8C8C8');                     // ferrule
      add(B.MeshBuilder.CreateCylinder(id + 'pce', { diameter: 0.135, height: 0.16, tessellation: 12 }, scene), 0.33 + L, '#F49AB4');                    // eraser
      this.pencils.push({ g, inner, L, surface: pc.surface, lean: pc.lean ?? 0, hold: (pc.hold || []).map(r => r.map(parseT)), show: pc.show ? (Array.isArray(pc.show[0]) ? pc.show : [pc.show]).map(r => r.map(parseT)) : null });
    }
    // accessories: names from ACCESSORIES or { file, joint, top, offset, scale, rotY }
    for (const [ai, a0] of this.accList().entries()) {
      const a = typeof a0 === 'string' ? ACCESSORIES[a0] : { ...(ACCESSORIES[a0.preset] || {}), ...a0 }, A = ACC_CACHE[a?.file];
      if (!A) continue;
      const sc = a.scale ?? 1, cx = (A.min[0] + A.max[0]) / 2, cz = (A.min[2] + A.max[2]) / 2, pv = PIVOT[a.joint || 'root'], o = a.offset || [0, 0, 0];
      const ry = a.rotY || 0, cs = Math.cos(ry), sn = Math.sin(ry);
      const sq = a.at ? new Quaternion(...(a.q || [0, 0, 0, 1])) : null;   // socket form: the model's own origin at "at" (joint-local studs), turned by "q" (tools/grip.py solves both for a pose)
      A.prims.forEach((pr, k) => {
        const P = new Float32Array(pr.P.length);
        if (sq) for (let i = 0; i < P.length; i += 3) { const v = rotV([pr.P[i] * sc, pr.P[i + 1] * sc, pr.P[i + 2] * sc], sq); P[i] = v.x + a.at[0]; P[i + 1] = v.y + a.at[1]; P[i + 2] = v.z + a.at[2]; }
        else for (let i = 0; i < P.length; i += 3) {
          const x = (pr.P[i] - cx) * sc * (a.mirrorX ? -1 : 1), y = (pr.P[i + 1] - A.max[1]) * sc, z = (pr.P[i + 2] - cz) * sc;
          P[i] = cs * x + sn * z + o[0] - pv[0]; P[i + 1] = y + (a.top ?? pv[1]) + o[1] - pv[1]; P[i + 2] = -sn * x + cs * z + o[2] - pv[2];
        }
        let Nn = pr.N; if (Nn && sq) { Nn = new Float32Array(pr.N); for (let i = 0; i < Nn.length; i += 3) { const v = rotV([pr.N[i], pr.N[i + 1], pr.N[i + 2]], sq); Nn[i] = v.x; Nn[i + 1] = v.y; Nn[i + 2] = v.z; } }
        else if (Nn && (ry || a.mirrorX)) { Nn = new Float32Array(pr.N); for (let i = 0; i < Nn.length; i += 3) { const x = pr.N[i] * (a.mirrorX ? -1 : 1), z = pr.N[i + 2]; Nn[i] = cs * x + sn * z; Nn[i + 2] = -sn * x + cs * z; } }
        if (pr.x) { // a meshkit part: its own materials
          const m = kitMesh(id + 'acc' + ai + (k ? '.' + k : ''), pr, P, Nn, scene, !!a.wind); m.material = kitMaterial(pr, S_.charFlat ?? 0.3); m.parent = this.j[a.joint || 'root']; m.receiveShadows = !pr.x.unlit && a.joint !== 'neck';
          if (a.pulse) (this.pulses ??= []).push({ m, c: a.pulse.about || [0, 0, 0], keys: a.pulse.keys.map(k => [parseT(k[0]), ...k.slice(1)]) });
          if (a.wind && (!a.windMats || a.windMats.includes(pr.x.name))) (this.windy ??= []).push({ m, P0: Float32Array.from(P), ...a.wind });
          m.metadata = { faceWear: !!a.faceWear, show: a.show ? (Array.isArray(a.show[0]) ? a.show : [a.show]).map(r => r.map(parseT)) : null }; if (!pr.blend && !pr.x.noShadow) shadow.addShadowCaster(m); if (pr.x.unlit && !pr.x.glow && GLOW) GLOW.addExcludedMesh(m); return;
        }
        const m = new B.Mesh(id + 'acc' + ai + (k ? '.' + k : ''), scene), vd = new B.VertexData();
        vd.positions = P; if (Nn) vd.normals = Nn; if (pr.UV) vd.uvs = pr.UV; vd.indices = pr.I || [...Array(P.length / 3).keys()];
        if (!Nn) { const nn = []; B.VertexData.ComputeNormals(P, vd.indices, nn); vd.normals = nn; }
        vd.applyToMesh(m, !!a.wind);
        if (a.wind) (this.windy ??= []).push({ m, P0: Float32Array.from(P), ...a.wind });
        const mt = new B.StandardMaterial(id + 'accMat' + k, scene);
        if (pr.img || a.texture) { const tx = new B.Texture(a.texture || pr.img, scene, false, a.flipV ?? false); tx.hasAlpha = !!a.alpha; mt.diffuseTexture = tx; mt.useAlphaFromDiffuseTexture = !!a.alpha; } // opaque unless the accessory sets alpha: true
        else if (pr.color) mt.diffuseColor = new Color3(...pr.color.slice(0, 3));
        if (a.color) mt.diffuseColor = Color3.FromHexString(a.color);
        if (a.normal) mt.bumpTexture = new B.Texture(a.normal, scene, false, false);
        mt.specularColor = new Color3(0.08, 0.08, 0.08); mt.backFaceCulling = !pr.doubleSided; // OBJ accessories are rewound outward by tools/obj-to-glb.py, so culling hides only inner faces
        m.material = mt; m.parent = this.j[a.joint || 'root']; m.receiveShadows = true; m.metadata = { faceWear: !!a.faceWear, show: a.show ? (Array.isArray(a.show[0]) ? a.show : [a.show]).map(r => r.map(parseT)) : null }; shadow.addShadowCaster(m);
      });
    }
    if (cfg.scale) this.root.scaling.setAll(cfg.scale);
    if (cfg.headScale) this.j.neck.scaling.setAll(cfg.headScale); // kid look: small body (scale) with a near-normal head; grows up from the neck
  }
  accList() {
    const main = S_.mainCharacter ?? Object.keys(S_.characters || {})[0];
    return this.cfg.accessories ?? (this.id === main ? ['scarf'] : []);
  }
  // accessory "wind": { amp (studs at the tips, 0.12), rate (0.9 waves/s), from (joint-local y where the hair starts to move, 0.35), len (studs down to full amp, 2.4), push: [x, z] steady lean, t: [t0, t1] }
  setWind(t, ts = t) {   // t: the wind's own clock, ts: scene time
    for (const q of this.pulses || []) { // accessory "pulse": { about: [x, y, z] (joint-local), keys: [[t, sx, sy, sz], ...] }: squash and stretch (a scarf that puffs out)
      const k = q.keys; let i = 0; while (i + 1 < k.length && k[i + 1][0] <= t) i++; const a = k[i], b = k[i + 1] || a, u = b === a ? 0 : quadIO(Math.min(1, Math.max(0, (t - a[0]) / (b[0] - a[0]))));
      const sc = [1, 2, 3].map(n => a[n] + (b[n] - a[n]) * u); q.m.scaling.set(...sc); q.m.position.set(...q.c.map((v, n) => v * (1 - sc[n])));
    }
    for (const w of this.windy || []) {
      if (w.cape) { if (this.root.isEnabled() && w.m.isEnabled()) this.flyCape(w, t, ts); continue; }
      if (!this.root.isEnabled() || !w.m.isEnabled() || (w.t && (t < parseT(w.t[0]) || t >= parseT(w.t[1])))) continue;
      const bl = (w.bulge || []).find(b => t >= parseT(b.t[0]) && t < parseT(b.t[1]));   // wind "bulge": [{ t: [t0, t1], a: [angle from, to] (rad round the neck, 0 = front), y: [from, to], r, amp }]: something moving about under the cloth
      const bu = bl ? (t - parseT(bl.t[0])) / (parseT(bl.t[1]) - parseT(bl.t[0])) : 0, ba = bl ? bl.a[0] + (bl.a[1] - bl.a[0]) * bu : 0, by = bl ? bl.y[0] + (bl.y[1] - bl.y[0]) * bu : 0, bA = bl ? bl.amp * Math.sin(PI * Math.min(1, bu * 1.0)) ** 0.5 * (1 + 0.25 * S(t * 19)) : 0;
      const P0 = w.P0, P = w.buf ??= new Float32Array(P0.length), A = w.amp ?? 0.12, f = (w.rate ?? 0.9) * 2 * PI, y0 = w.from ?? 0.35, L = w.len ?? 2.4, [px, pz] = w.push || [0, 0];
      for (let i = 0; i < P0.length; i += 3) {
        const x = P0[i], y = P0[i + 1], z = P0[i + 2], d = Math.min(1.3, Math.max(0, (y0 - y) / L)), k = d * d * (3 - 1.2 * d) / 1.8, ph = f * t - y * -1.5 + x * 0.9;
        P[i] = x + k * (px + A * (S(ph) + 0.35 * S(2.1 * ph + z * 2))); P[i + 1] = y + k * A * 0.25 * S(ph + 1); P[i + 2] = z + k * (pz + A * 0.6 * S(ph * 0.8 + 2 + x));
        if (bl) { const an = Math.atan2(x, z), h = Math.hypot(x, z) || 1; let da = an - ba; da = Math.atan2(S(da), Math.cos(da)); const g = bA * Math.exp(-((da * h) ** 2 + (y - by) ** 2) / (bl.r ?? 0.35) ** 2); P[i] += x / h * g; P[i + 2] += z / h * g; P[i + 1] += g * 0.25; }
      }
      // "drape": [y0, y1] (neck-local): hair hanging below y0 stops turning with the head, below y1 it lies on the torso, pushed out of it (front stays front, back stays back)
      if (w.drape) {
        const nk = this.j.neck, Q = nk.rotationQuaternion || Quaternion.FromEulerVector(nk.rotation), Qi = Quaternion.Inverse(Q), v = new Vector3(), r = new Vector3(), D = w.out ?? 0.56, [d0, d1] = w.drape;
        for (let i = 0; i < P.length; i += 3) {
          const y = P0[i + 1]; if (y >= d0) continue; let u = Math.min(1, (d0 - y) / (d0 - d1)); u = u * u * (3 - 2 * u);
          v.set(P[i], P[i + 1], P[i + 2]); v.rotateByQuaternionToRef(Q, r); r.scaleInPlace(1 - u).addInPlaceFromFloats(P[i] * u, P[i + 1] * u, P[i + 2] * u);
          if (r.y < 0.06 && Math.abs(r.x) < 1.95) { const s = P0[i + 2] >= 0 ? 1 : -1, e = Math.min(1, (0.06 - r.y) / 0.12), lim = D + Math.max(0, Math.abs(P0[i + 2]) - 0.66) * 0.6; if (r.z * s < lim) r.z += (lim * s - r.z) * e; }
          r.rotateByQuaternionToRef(Qi, v); P[i] = v.x; P[i + 1] = v.y; P[i + 2] = v.z;
        }
      }
      w.m.updateVerticesData(B.VertexBuffer.PositionKind, P);
    }
  }
  setPencil(t) {
    for (const p of this.pencils) {
      const on = !p.show || p.show.some(r => t >= r[0] && t < r[1]); p.g.setEnabled(on); if (!on) continue;
      const sc = this.cfg.scale || 1, chain = []; for (let q = p.g; q; q = q.parent) chain.unshift(q); chain.forEach(q => q.computeWorldMatrix(true));
      // always upright in the world, whatever the arm does: undo the arm's world rotation
      const pq = new Quaternion(); p.g.parent.getWorldMatrix().decompose(undefined, pq);
      // "lean" (rad): the tip comes forward, the top back toward the writer, about the character's right axis
      const ry = this.root.rotation.y, W = p.lean ? Quaternion.RotationAxis(new Vector3(Math.cos(ry), 0, -Math.sin(ry)), p.lean) : Quaternion.Identity();
      p.g.rotationQuaternion = Quaternion.Inverse(pq).multiply(W); p.g.computeWorldMatrix(true);
      const hy = p.g.getAbsolutePosition().y;   // the end of the fist
      const held = p.hold.some(r => t >= r[0] && t < r[1]);   // "hold": time ranges where it is just carried (tip a little below the fist)
      const drop = p.surface !== undefined && !held ? (hy - p.surface) / sc : 0.3;   // tip down to the paper, in the pencil's own units
      p.inner.position.y = -Math.max(0.1, Math.min(p.L, drop / Math.cos(p.lean)));
    }
  }
  // wind "cape": [[scene t, lift (rad away from the back, 0 = hanging), flap (rad), side (rad)], ...]: a sheet hung from its top edge (joint-local y "top", back at z "back")
  // bends out behind the character like cloth in a stream of air; "rate" waves per second, "len" its length
  flyCape(w, t, ts) {
    const K = w.cape; let i = 0; while (i + 1 < K.length && K[i + 1][0] <= ts) i++; const a = K[i], b = K[i + 1] || a, u = b === a ? 0 : quadIO(Math.min(1, Math.max(0, (ts - a[0]) / (b[0] - a[0]))));
    const [lift, flap, side] = [1, 2, 3].map(k => (a[k] || 0) + ((b[k] || 0) - (a[k] || 0)) * u), P0 = w.P0, P = w.buf ??= new Float32Array(P0.length), L = w.len, R = 2 * PI * (w.rate ?? 1.1), n = 14;
    const cv = [[0, 0]], sd = [0]; let an = 0; // the centre line, integrated from the top: angle from straight down grows over the first third, waves run down it
    for (let k = 1; k <= n; k++) { const v = k / n; an = lift * Math.min(1, v * 3.2) ** 0.8 * (1 - 0.18 * v) + flap * v ** 0.8 * S(R * t - 5.2 * v); const q = cv[k - 1]; cv.push([q[0] + S(an) * L / n, q[1] + Math.cos(an) * L / n]); sd.push(sd[k - 1] + S(side * v + 0.4 * flap * v * S(R * 0.8 * t - 3.6 * v + 1)) * L / n); }
    for (let i = 0; i < P0.length; i += 3) {
      const x = P0[i], y = P0[i + 1], z = P0[i + 2], f = Math.min(n - 1e-4, Math.max(0, (w.top - y) / L * n)), k = Math.floor(f), g = f - k, v = f / n;
      const o = cv[k][0] + (cv[k + 1][0] - cv[k][0]) * g, d = cv[k][1] + (cv[k + 1][1] - cv[k][1]) * g, h = (cv[k + 1][0] - cv[k][0]) / (L / n), q = (cv[k + 1][1] - cv[k][1]) / (L / n), th = w.back - z;   // th: how far this vertex sticks out behind the sheet's base plane
      const rip = flap * 0.55 * v * S(R * 1.25 * t - 4.4 * v + x * 2.1);
      P[i] = x + sd[k] + (sd[k + 1] - sd[k]) * g; P[i + 1] = w.top - d + h * (th + rip); P[i + 2] = w.back - o - q * (th + rip);
    }
    const nn = w.nb ??= new Float32Array(P.length); if (!w.ix) { w.ix = w.m.getIndices(); const N0 = w.m.getVerticesData('normal'); B.VertexData.ComputeNormals(P0, w.ix, nn); let d = 0; for (let i = 0; i < nn.length; i++) d += nn[i] * N0[i]; w.sg = d < 0 ? -1 : 1; }
    B.VertexData.ComputeNormals(P, w.ix, nn); if (w.sg < 0) for (let i = 0; i < nn.length; i++) nn[i] = -nn[i]; w.m.updateVerticesData(B.VertexBuffer.PositionKind, P); w.m.updateVerticesData(B.VertexBuffer.NormalKind, nn);
  }
  setFace(t) { // expression faces: actions with "face": "<name>" swap the face decal while active
    let tex = this.faceDefault, set = false;
    for (const a of ACTIONS) if (a.char === this.id && a.face && t >= a.start && t < a.end && FACES[a.face]) { tex = FACES[a.face]; set = true; }
    // talking: the open-mouth face (script/character "talkFace", default assets/faces/talk.png) unless an action sets the face;
    // characters with their own default face ("face") only with their own "talkFace"
    const tf = this.cfg.talkFace ? FACES['__talk_' + this.id] : !this.cfg.face && FACES.__talk;
    if (!set && tf && TL.lines.some(ln => ln.char === this.id && t >= ln.start && t < ln.end + 0.1)) tex = tf;
    if (this.mouthMat) { const [e, m] = faceLayers(tex); if (this.faceMat.diffuseTexture !== e) { this.faceMat.diffuseTexture = e; this.mouthMat.diffuseTexture = m; } return; }
    if (this.faceMat.diffuseTexture !== tex) this.faceMat.diffuseTexture = tex;
  }
  setButton(t) {
    if (!this.btnMat) return;
    let c = this.btnKeys[0].color; for (const k of this.btnKeys) if (k.t <= t) c = k.color;
    if (c !== this._btnC) {
      const col = Color3.FromHexString(c), red = col.r > col.g * 1.6 && col.r > 0.4;
      this.btnMat.diffuseColor = col; this.btnMat.emissiveColor = red ? col.scale(0.55) : Color3.Black(); this._btnC = c;
    }
  }
  apply(p, x, y, z, yaw) {
    const J = this.j, ax = (axis, a) => Quaternion.RotationAxis(axis, a);
    const qx = (a) => ax(B.Axis.X, a), qy = (a) => ax(B.Axis.Y, a), qz = (a) => ax(B.Axis.Z, a);
    this.root.position.set(x, y, z); this.root.rotation.y = yaw;
    J.root.position.y = PIVOT.root[1] + p.rootY;
    J.root.rotationQuaternion = qx(p.lean).multiply(qy(p.twist)).multiply(qz(p.tilt));
    if (this.mouthMat) { const y0 = -PIVOT.neck[1], H = RIG.head.max[1] - RIG.head.min[1]; this.faceMesh.rotation.y = p.eyeX || 0; this.faceMesh.position.y = y0 + H * (p.eyeY || 0); this.mouthMesh.rotation.y = p.mouthX || 0; this.mouthMesh.position.y = y0 + H * (p.mouthY || 0); }
    J.neck.rotationQuaternion = qy(p.headYaw).multiply(qx(p.headPitch)).multiply(qz(p.headRoll));
    // limbs: pitch (forward > 0) then roll outward (> 0)
    J.lsh.position.set(PIVOT.lsh[0] - PIVOT.root[0] + (p.lArmX || 0), PIVOT.lsh[1] - PIVOT.root[1] + (p.lArmY || 0), PIVOT.lsh[2] - PIVOT.root[2] + (p.lArmZ || 0));
    J.lsh.rotationQuaternion = qz(p.lArmR).multiply(qx(-p.lArmP)).multiply(qy(-(p.lArmT || 0)));   // T: twist about the arm's own length
    J.rsh.position.set(PIVOT.rsh[0] - PIVOT.root[0] + (p.rArmX || 0), PIVOT.rsh[1] - PIVOT.root[1] + (p.rArmY || 0), PIVOT.rsh[2] - PIVOT.root[2] + (p.rArmZ || 0)); // X/Y/Z: shoulder moved (studs), e.g. to bring the arm across the face
    J.rsh.rotationQuaternion = qz(-p.rArmR).multiply(qx(-p.rArmP)).multiply(qy(p.rArmT || 0));
    J.lhip.rotationQuaternion = qz(p.lLegR).multiply(qx(-p.lLegP));
    J.rhip.rotationQuaternion = qz(-p.rLegR).multiply(qx(-p.rLegP));
    // legs also move (walk: a lifted leg rises and comes forward, then goes back down to its socket)
    const hb = this.hipBase || (this.hipBase = { l: J.lhip.position.clone(), r: J.rhip.position.clone() });
    J.lhip.position.set(hb.l.x, hb.l.y + (p.lLegY || 0), hb.l.z + (p.lLegZ || 0));
    J.rhip.position.set(hb.r.x, hb.r.y + (p.rLegY || 0), hb.r.z + (p.rLegZ || 0));
    // "plant" (0..1): the body twists, leans and tilts at the waist; the legs keep standing as if it didn't
    J.root.position.x = J.root.position.z = 0;
    if (p.plant > 0) {
      const R = Quaternion.Slerp(Quaternion.Identity(), J.root.rotationQuaternion, p.plant), inv = R.conjugate(), w = new Vector3(0, PIVOT.lhip[1] - PIVOT.root[1], 0);
      J.root.position.addInPlace(w.subtract(w.applyRotationQuaternion(R)));
      for (const h of [J.lhip, J.rhip]) { h.position = w.add(h.position.subtract(w).applyRotationQuaternion(inv)); h.rotationQuaternion = inv.multiply(h.rotationQuaternion); }
    }
  }
}

// ---------- Animation presets ----------
const KEYS = ['rootY', 'lean', 'twist', 'tilt', 'headPitch', 'headYaw', 'headRoll', 'lArmP', 'lArmR', 'rArmP', 'rArmR', 'lLegP', 'lLegR', 'rLegP', 'rLegR', 'lLegY', 'lLegZ', 'rLegY', 'rLegZ', 'lArmT', 'rArmT', 'rArmX', 'rArmY', 'rArmZ', 'lArmX', 'lArmY', 'lArmZ', 'plant', 'eyeX', 'eyeY', 'mouthX', 'mouthY', 'pupilX', 'pupilY'];   // eyeX / mouthX: the eyes and the mouth slide round the head (rad, + = the character's left), eyeY / mouthY: up (fraction of the head's height)
const pose = (o = {}) => Object.fromEntries(KEYS.map(k => [k, o[k] || 0]));
const S = Math.sin, PI = Math.PI;

const COVER = { P: 2.67, R: 1.05 };   // both hands over the mouth (sneeze "cover": "hands")
const OH_NO = { lArmP: 2.75, rArmP: 2.75, lArmR: 0.5, rArmR: 0.5, lLegP: PI / 2, rLegP: PI / 2, headPitch: -0.08, lean: -0.04 };   // both hands on the head
const SMACK = { lo: 0.2, hi: 1.25, rR: -0.3, lP: 0.72, lR: -0.55 };   // slipperSmack: right arm pitch range and roll, left arm pitch and roll
const PEEK_FACE = (t) => ({ tilt: 0.45, lLegR: -0.62, rLegR: 0.45, rootY: 0.16, rArmP: -0.3, rArmR: 1.55, lArmR: 0.1, headYaw: -1.2, headRoll: -0.15, headPitch: 0.03 + 0.015 * S(t * 1.7) });
const KEYS_ANIM = (t, d, a) => { // "keys": [{ t (s into the action), ease, any pose value }], a value not given stays as in the key before
  const ks = a._K ??= a.keys.reduce((l, k) => { l.push({ ...(l.at(-1) || pose()), ...k }); return l; }, []);
  let i = 0; while (i + 1 < ks.length && ks[i + 1].t <= t) i++;
  const p = ks[i], q = ks[i + 1] || p, u = q === p ? 0 : (EASE[q.ease] || quadIO)(Math.min(1, Math.max(0, (t - p.t) / Math.max(1e-3, q.t - p.t))));
  const o = Object.fromEntries(KEYS.map(k => [k, p[k] + (q[k] - p[k]) * u]));
  const br = a.breathe ?? 1; o.rootY += 0.02 * br * (1 - o.plant) * S(t * 2.4); o.headPitch += 0.015 * br * S(t * 1.6); o.lArmP += 0.015 * br * S(t * 2.1); o.rArmP += 0.015 * br * S(t * 2.1 + 0.4); return o;
};
export const ANIMS = {
  keys: KEYS_ANIM,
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
  // seated, both arms raised out to the sides (hopping up onto a chair; add "armDrag" on the character for the swing)
  sitArmsOut: (t, d, a = {}) => pose({ rootY: -1.0, lLegP: PI / 2, rLegP: PI / 2, lArmR: a.lUp ? 0.15 : 0.85, rArmR: 0.85, lArmP: a.lUp ? 2.9 : 0.25, rArmP: 0.25, headPitch: -0.08 }),   // "lUp": left hand held up high (carrying something past a table edge)
  // seated, hands on the table, leaning over toward a paper beside him: "look" yaw (+ = his left), "down" head pitch, "tilt"
  // body lean to the side, "lift" rise (studs), all easing in from "liftAt" (s into the action) over 0.45 s
  sitPeek: (t, d, a = {}) => { const k = quadIO(Math.min(1, Math.max(0, (t - (a.liftAt ?? 0)) / 0.45)));
    return pose({ rootY: -1.0 + (a.lift || 0) * k, lLegP: PI / 2, rLegP: PI / 2, lArmP: 1.05, rArmP: 1.05, lArmR: 0.08, rArmR: 0.08,
      lean: 0.1 + 0.16 * k, tilt: (a.tilt || 0) * k, headYaw: (a.look || 0) * k + 0.02 * S(t * 1.3), headPitch: (a.down || 0) * k + 0.02 * S(t * 1.7) }); },
  // seated, frozen by what he just saw: upright, hands on the table, a faint tremble
  sitStunned: (t) => pose({ rootY: -1.0, lLegP: PI / 2, rLegP: PI / 2, lArmP: 1.05, rArmP: 1.05, lArmR: 0.08, rArmR: 0.08, lean: -0.04,
    headPitch: -0.03 + 0.008 * S(t * 31), headRoll: 0.006 * S(t * 27) }),
  // seated, turns to look at someone beside him and tilts his head (eased back in-out over "in" s): "look" yaw (+ = his
  // left), "tilt" head roll, "twist" body turn; hands stay on the table. "back" (rad) leans him back from "backAt" s, eased back in-out
  sitTurnTilt: (t, d, a = {}) => { const k = backIO(Math.min(1, Math.max(0, t / (a.in ?? 0.6))));
    return pose({ rootY: -1.0, lLegP: PI / 2, rLegP: PI / 2, lArmP: 1.05, rArmP: 1.15, lArmR: 0.08, rArmR: -0.2, lean: 0.12 - 0.06 * k - (a.back || 0) * backIO(Math.min(1, Math.max(0, (t - (a.backAt ?? 0)) / (a.backIn ?? 0.6)))),
      twist: (a.twist ?? 0.15) * k, headYaw: (a.look ?? 0.8) * k + 0.02 * S(t * 1.3), headRoll: (a.tilt ?? 0.3) * k, headPitch: 0.15 * (1 - k) + 0.02 * S(t * 1.7) }); },
  // seated, reaches his left arm out sideways to wave a hand in front of the person next to him: "armP" pitch, "armR"
  // roll out (rad), "tilt" body lean toward them, "look" head yaw, "wave" amplitude, "rate" waves/s; eases in over 0.35 s
  sitReachWave: (t, d, a = {}) => { const k = quadIO(Math.min(1, t / 0.35)), ph = (t * (a.rate ?? 2.6)) % 1, tri = ph < 0.5 ? 2 * ph : 2 - 2 * ph,
      w = (a.wave ?? 0.28) * (2 * easeIO(tri) - 1);   // up and down, easing into each turn
    return pose({ rootY: -1.0, lLegP: PI / 2, rLegP: PI / 2, rArmP: 1.15, rArmR: -0.2, lean: 0.08,
      lArmP: (a.armP ?? 0.5) * k + 0.12 * w * k, lArmR: (a.armR ?? 1.45) * k + w * k, tilt: (a.tilt ?? -0.25) * k, twist: (a.twist ?? 0) * k,
      headYaw: (a.look ?? 0.8) * k, headRoll: 0.1 * k }); },
  // seated, lifts something in his left hand up over the table (0-0.3 s, to "raise"), then lowers it onto the table
  // (0.3-0.65 s, to "down"), all after "delay" s (holding "from"); pair with a carried prop whose "place" window matches the lowering
  sitPlaceL: (t0, d, a = {}) => { const t = t0 - (a.delay || 0), up = quadIO(Math.min(1, Math.max(0, t / 0.3))), dn = easeIO(Math.min(1, Math.max(0, (t - 0.3) / 0.35)));
    return pose({ rootY: -1.0, lLegP: PI / 2, rLegP: PI / 2, rArmP: 1.05, rArmR: 0.08, lean: 0.1 + 0.06 * dn, lArmR: 0.08 - 0.12 * up,
      lArmP: ((a.from ?? 0.5) + ((a.raise ?? 1.75) - (a.from ?? 0.5)) * up) * (1 - dn) + (a.down ?? 1.15) * dn, headPitch: 0.1 + 0.15 * dn, headYaw: 0.08 * up }); },
  // seated, both hands flat on the table in front, leaning in; "look": head yaw (rad, + = his left) to look at someone
  sitHandsOnTable: (t, d, a = {}) => pose({ rootY: -1.0 + (a.lift || 0) * quadIO(Math.min(1, Math.max(0, (t - (a.liftAt ?? 0)) / 0.3))), lLegP: PI / 2, rLegP: PI / 2, lArmP: a.armP ?? 1.05, rArmP: a.armP ?? 1.05, lArmR: 0.08, rArmR: 0.08,
    lean: 0.1, headYaw: (a.look || 0) * Math.min(1, t / 0.35) + 0.02 * S(t * 1.3), headPitch: 0.02 * S(t * 1.7) - (a.lookUp || 0) * quadIO(Math.min(1, Math.max(0, (t - (a.liftAt ?? 0)) / 0.3))), headRoll: (a.look ? 0.06 * Math.sign(a.look) : 0) * Math.min(1, t / 0.35) }),
  fall: (t) => { const u = Math.min(1, t / 0.35); return pose({ lean: -PI / 2 * u, rootY: -2.3 * u, lArmR: 1.2 * u, rArmR: 1.2 * u }); },
  // story poses
  press: (t) => pose({ lArmP: 1.0, lArmR: -0.35, rArmP: 1.15, rArmR: -0.75, headPitch: 0.3 + 0.05 * S(t * 20) }),      // right hand presses left wrist
  showWrist: (t) => pose({ lArmP: 1.35, lArmR: -0.2, headPitch: 0.25, headYaw: 0.15 }),                                 // looks at own wrist
  guard: (t) => pose({ lArmP: 0.9, lArmR: -0.55, rArmP: 0.8, rArmR: -0.7, lean: 0.05 }),                                 // covers wrist
  holdL: (t) => pose({ lArmP: 0.55, lArmR: 0.35 }),                                                                     // hand out to own left
  holdR: (t) => pose({ rArmP: 0.55, rArmR: 0.35 }),                                                                     // hand out to own right
  reachDown: (t) => pose({ rArmP: 2.0, rArmR: 0.1, lean: 0.35, headPitch: 0.4 }),
  flail: (t) => pose({ lArmR: 2.4 + 0.5 * S(t * 18), rArmR: 2.4 - 0.5 * S(t * 18 + 1), lLegP: 0.5 * S(t * 14), rLegP: -0.5 * S(t * 14), headPitch: -0.3 }),
  sad: (t) => pose({ headPitch: 0.45, lean: 0.08, lArmR: 0.02, rArmR: 0.02, rootY: -0.05 }),
  angry: (t) => pose({ lArmP: 0.35, rArmP: 0.35, lArmR: -0.25, rArmR: -0.25, lean: 0.12, rootY: 0.03 * S(t * 25) }),
  brag: (t) => pose({ lArmP: 1.4, lArmR: 0.2, headPitch: -0.2, headRoll: 0.1, rootY: 0.04 * Math.abs(S(t * 4)) }),
  swim: (t) => { const s = S(t * 6); return pose({ lArmP: 2.6 + 0.6 * s, rArmP: 2.6 - 0.6 * s, lean: 1.2, headPitch: -1.05, rootY: -2.2, lLegP: 0.3 * s, rLegP: -0.3 * s }); },
  // "armP"/"armR": the writing arm's pitch / roll (reach further onto the page)
  write: (t, d, a = {}) => pose({ rootY: -1.0, lLegP: PI / 2, rLegP: PI / 2, lean: 0.16, headPitch: 0.3 + 0.03 * S(t * 1.7), headYaw: 0.06 * S(t * 0.9), // sitting at a desk, writing
    rArmP: (a.armP ?? 1.2) + (a.still ? 0 : 0.04 * S(t * 9)), rArmR: (a.armR ?? -0.28) + (a.still ? 0 : 0.13 * S(t * 7.5)), twist: a.still ? 0 : 0.03 * S(t * 7.5), lArmP: 1.05, lArmR: -0.38 }),   // the writing hand rocks left and right
  sitConfused: (t) => pose({ rootY: -1.0, lLegP: PI / 2, rLegP: PI / 2, lean: 0.05, headPitch: -0.12, headRoll: 0.16 + 0.03 * S(t * 2.2), headYaw: 0.05 * S(t * 1.3), // stuck: scratches his head
    lArmP: 2.6 + 0.12 * S(t * 16), lArmR: 0.45 + 0.1 * S(t * 16 + 1), rArmP: 1.0, rArmR: -0.38 }),
  // lying on the back (head toward the character's -z, i.e. behind it), head lifted onto a pillow, slow breathing.
  // The back rests 2.5 studs above the character's y: set y = surface - 0.5 (e.g. a bed top at 2.58 -> y 2.08).
  sitLook: (t) => pose({ rootY: -1.0, lLegP: PI / 2, rLegP: PI / 2, lArmP: 0.6, rArmP: 0.6, headYaw: 0.38, headPitch: -0.04 + 0.02 * S(t * 1.7), headRoll: 0.04 }),   // sitting, head turned to its left-front
  sitWave: (t) => pose({ rootY: -1.0, lLegP: PI / 2, rLegP: PI / 2, rArmP: 0.6, lArmP: 0.25, lArmR: 2.35 + 0.28 * S(t * 8), headYaw: 0.38, headRoll: 0.08 - 0.03 * S(t * 8) }), // waves with the left arm
  // side step (moving toward its right or left while facing ahead): legs part and close, slight bob
  sidestep: (t) => { const c = S(t * 7); return pose({ lLegR: 0.22 * Math.max(0, c), rLegR: 0.22 * Math.max(0, -c), rootY: 0.03 * Math.abs(c), lArmR: 0.08, rArmR: 0.08, tilt: 0.03 * c }); },
  // standing behind a door that opens to its right-front, right hand reaching forward to the door's free edge
  holdEdge: (t) => pose({ rArmP: -0.18, rArmR: 1.45, lArmR: 0.05, headPitch: 0.03 }),
  // ... and leaning to its right to peek out past that edge (hips tilt, legs kept upright, left foot lifting)
  peekHold: (t) => pose({ tilt: 0.45, lLegR: -0.62, rLegR: 0.45, rootY: 0.16, rArmP: -0.3, rArmR: 1.55, lArmR: 0.1, headRoll: -0.22, headPitch: 0.04 + 0.015 * S(t * 1.7) }),
  // the peek, face out: as peekHold, head turned to its right (toward what it peeks at); Nod adds nods, Thumb lets go of the
  // edge and holds the right arm out past it, thumb up (pair with the "thumbsUpHand" accessory)
  peekFace: (t) => pose(PEEK_FACE(t)),
  peekNod: (t) => pose({ ...PEEK_FACE(t), headPitch: 0.02 + 0.07 * Math.max(0, S(t * 7)), headRoll: -0.04 }),
  peekThumb: (t) => { const u = easeOutBack(Math.min(1, Math.max(0, (t - 0.4) / 0.2))); // raised high (fade in over 0.4 s), then swings down into the thumbs up in 0.2 s (ease-out back)
    return pose({ ...PEEK_FACE(t), rArmP: -0.6 + 0.35 * u, rArmR: 2.9 - 1.0 * u, rArmT: -PI / 2, headRoll: -0.12 }); }, // ends pointing at what it peeks at (to its right), fist toward it
  // sitting, a hand at the mouth, coughing (a jolt forward every ~0.6 s; the legs stay level on the seat), head down
  sitCough: (t) => { const c = Math.pow(Math.max(0, S(t * 10.5)), 3) * (S(t * 3.5) > -0.3 ? 1 : 0); const ln = 0.06 + 0.16 * c; return pose({ rootY: -1.0, lLegP: PI / 2 + ln, rLegP: PI / 2 + ln, lArmP: 0.6, rArmP: 2.2 + 0.1 * c, rArmR: -0.62, lean: ln, headPitch: 0.22 + 0.18 * c, headRoll: 0.05 }); },
  // sitting, the middle of the right arm held level across the mouth (coughing into the elbow), two coughs in 0.5 s
  sitCough2: (t) => { const c = Math.pow(Math.max(0, S(t * 2 * PI * 4)), 3) * (t < 0.5 ? 1 : 0), ln = 0.04 + 0.14 * c;
    return pose({ rootY: -1.0, lLegP: PI / 2 + ln, rLegP: PI / 2 + ln, lArmP: 0.6, rArmP: 0.05, rArmR: -PI / 2, rArmX: 0.85, rArmY: 0.72, rArmZ: 1.05, lean: ln, headPitch: 0.1 + 0.12 * c }); },
  // sitting, head turned to its right
  sitLookR: (t) => pose({ rootY: -1.0, lLegP: PI / 2, rLegP: PI / 2, lArmP: 0.6, rArmP: 0.6, headYaw: -1.1, headPitch: -0.05 + 0.02 * S(t * 1.7) }),
  armFwdR: (t) => pose({ rArmP: 0.0, rArmR: -0.35, lArmR: 0.05 }),
  // sitting, both hands clamped on its head ("oh no!"), trembling
  sitOhNo: (t) => pose({ ...OH_NO, rootY: -1.0 + 0.012 * S(t * 47), headRoll: 0.03 * S(t * 31) }),
  // ... and flinging itself onto its back in 0.12 s (the hands stay on its head), then lying there trembling. y = surface top - 0.5.
  dodgeBack: (t) => { const u = easeOutBack(Math.min(1, t / 0.12)), a = 1.42 * u;
    return pose({ ...OH_NO, lean: -a, rootY: -2 + Math.cos(a) + 0.03 + 0.012 * S(t * 47) * Math.min(1, t * 4), lLegP: PI / 2 - a + 0.25 * Math.max(0, S(Math.min(t, 0.5) * 6.3)), rLegP: PI / 2 - a + 0.3 * Math.max(0, S(Math.min(t, 0.5) * 6.3)), headPitch: 0.25 * u }); },
  // walking in side-on (stepping toward its right), torso and head turned right toward what it walks in to
  enterSide: (t) => { const c = S(t * 11); return pose({ lLegR: 0.3 * Math.max(0, c), rLegR: 0.3 * Math.max(0, -c), rootY: 0.04 * Math.abs(c), twist: -0.55, headYaw: -0.6, lArmR: 0.12, rArmR: 0.12, rArmP: 0.15, tilt: 0.03 * c }); },
  // standing, a little startled (leans back, arms out a touch)
  gasp: (t) => pose({ lean: -0.07, lArmR: 0.1, rArmR: 0.1, lArmP: 0.3, rArmP: 0.3, headPitch: -0.06, rootY: 0.02 }),
  // standing, smacking a slipper held in the right fist (like a hammer, pointing ahead) into the left palm (about 2.6 smacks a second), head tilted, sweet smile
  slipperSmack: (t) => { const ph = (t * 2.6) % 1, up = ph < 0.62 ? easeQuad(ph / 0.62) : ph < 0.78 ? 1 - Math.pow((ph - 0.62) / 0.16, 2) : 0;
    const hit = ph >= 0.78 ? Math.exp(-(ph - 0.78) * 25) : 0;
    return pose({ rArmP: SMACK.lo + (SMACK.hi - SMACK.lo) * up, rArmR: SMACK.rR, lArmP: SMACK.lP - 0.08 * hit, lArmR: SMACK.lR, headRoll: 0.26 + 0.03 * S(t * 5.2), headPitch: -0.04 + 0.03 * hit, headYaw: 0.06, lean: 0.03, rootY: 0.01 * hit }); },   // right arm held in at the side (clear of a door frame before gripping the door)
  holdHi: (t) => pose({ rArmP: -0.18, rArmR: 1.45, lArmR: 0.05, headPitch: 0.03 + 0.12 * Math.max(0, S(t * 7)) }), // holding the door: a nodding hello
  peekHoldHi: (t) => pose({ tilt: 0.45, lLegR: -0.62, rLegR: 0.45, rootY: 0.16, rArmP: -0.3, rArmR: 1.55, lArmR: 0.1, headRoll: -0.22 + 0.1 * Math.max(0, S(t * 7)), headPitch: 0.04 - 0.1 * Math.max(0, S(t * 7)) }), // and a head-bob hello
  // sitting -> lying on the back over 0.9 s: the torso tips back about the hips' resting line (rootY keeps the lowest point of the
  // legs/seat on the same surface the whole way), the legs stay level, the arms come down to the sides. y = surface top - 0.5.
  lieBack: (t) => {
    const u = ez(t / 0.9), a = 1.42 * u, br = 0.012 * S(t * 1.6) * u;
    return pose({ lean: -a, rootY: -2 + Math.cos(a) + 0.03 + br, lLegP: PI / 2 - a, rLegP: PI / 2 - a, lArmP: 0.6 - 0.5 * u, rArmP: 0.6 - 0.55 * u, lArmR: 0.1 * u, rArmR: 0.1 * u, headPitch: 0.22 * u });
  },
  lie: (t) => pose({ lean: -PI / 2 + 0.06, rootY: -2.0 + 0.015 * S(t * 1.6), headPitch: 0.28, lArmR: 0.12, rArmR: 0.12, lArmP: 0.05 + 0.02 * S(t * 1.6), rArmP: 0.05 }),
  // seated, dozing off: the head sinks forward over most of each "per" s, then jerks back up; "tilt": head falling to one side
  sitDoze: (t, d, a = {}) => { const per = a.per ?? 1.6, u = (t % per) / per, k = u < 0.8 ? easeQuad(u / 0.8) : 1 - easeOutBack((u - 0.8) / 0.2);
    return pose({ rootY: -1.0 + 0.015 * S(t * 2), lLegP: PI / 2, rLegP: PI / 2, lArmP: 0.55, rArmP: 0.55, lArmR: 0.05, rArmR: 0.05, headPitch: (a.down ?? 0.42) * k, headRoll: (a.tilt ?? 0.22) * k }); },
  // seated, pulling a funny face: both hands up beside the head waggling like antlers, head rocking ("still": hands stay down, only the head rocks)
  sitGoof: (t, d, a = {}) => { const s = S(t * (a.rate ?? 13)), h = S(t * (a.rate ?? 13) / 2); return pose({ rootY: -1.0 + 0.03 * Math.abs(s), lLegP: PI / 2, rLegP: PI / 2,
    ...(a.still ? { lArmP: 0.6, rArmP: 0.6 } : { lArmP: 2.85 + 0.2 * s, rArmP: 2.85 - 0.2 * s, lArmR: 0.06, rArmR: 0.06 }), headRoll: 0.2 * h, headYaw: 0.1 * h, headPitch: -0.04 }); },
  // basketball: run-up jump and one-handed slam. "slam" (s into the action): the right arm comes down; hangs on the rim until the end
  // never symmetrical: the body leans and turns into the shot, the left arm sweeps out, one knee tucked, the other leg trailing out to the side
  dunk: (t, d, a = {}) => { const sl = a.slam ?? 0.5, up = quadIO(Math.min(1, t / (sl * 0.6))), dn = Math.min(1, Math.max(0, (t - sl) / 0.09)), w = quadIO(Math.min(1, t / sl)), m = 1 - 0.6 * dn;
    return pose({ rArmP: 0.6 + 2.45 * up - 0.75 * dn, rArmR: 0.14 * up, lArmP: 0.2 * up - 0.5 * w * m, lArmR: (0.55 + 0.75 * w) * up * m + 0.2 * dn, lLegP: (0.5 + 0.45 * w) * up - 0.65 * dn, lLegR: 0.1 * up, lLegY: 0.3 * w * m, rLegP: -0.35 * up - 0.35 * w * m, rLegR: 0.3 * w * m,
      lean: -0.12 * up + 0.24 * dn, tilt: ((a.tilt ?? 0.2) * up + 0.07 * w) * m, twist: (a.twist ?? -0.3) * (up - 0.55 * w) * m, headPitch: (a.head ?? -0.3) * up + 0.2 * dn, headYaw: (a.look ?? 0) * up, headRoll: (a.roll ?? 0) * (0.35 + 0.65 * w) * up }); },
  // cheering off balance: one arm punching higher than the other, the body and head tipping ("side": 1 | -1)
  cheerTilt: (t, d, a = {}) => { const s = a.side ?? 1, k = S(t * 6), h = 2.95 + 0.2 * S(t * 12), l = 1.7 + 0.35 * S(t * 9); const o = s > 0 ? { rArmP: h, rArmR: 0.15, lArmR: l, lArmP: 0.4 } : { lArmP: h, lArmR: 0.15, rArmR: l, rArmP: 0.4 };
    return pose({ ...o, tilt: s * (0.13 + 0.06 * k), twist: s * 0.22, headRoll: s * (0.16 + 0.07 * k), headPitch: -0.12, rootY: 0.22 * Math.abs(k), [s > 0 ? 'lLegR' : 'rLegR']: 0.22 * Math.abs(k), [s > 0 ? 'lLegP' : 'rLegP']: 0.35 * Math.abs(k) }); },
  // asleep on a chair: the head has tipped over to one side and stays there, only a slow breath
  sitAsleep: (t, d, a = {}) => pose({ rootY: -1.0 + 0.008 * S(t * 1.8), lLegP: PI / 2, rLegP: PI / 2, lArmP: 0.55, rArmP: 0.55, lArmR: 0.05, rArmR: 0.05, headPitch: a.down ?? 0.16, headRoll: a.tilt ?? 0.42 }),
  // seated, smug: chin up, head cocked and turned to the camera ("look"), leaning back a little
  sitSmug: (t, d, a = {}) => { const u = easeOutBack(Math.min(1, Math.max(0, t - (a.at ?? 0)) / 0.4)); return pose({ rootY: -1.0, twist: (a.twist ?? 0) * u, lLegP: PI / 2, rLegP: PI / 2, lArmP: 0.75, rArmP: 0.5, lArmR: -0.1, rArmR: 0.25, headYaw: (a.look ?? 0) * u, headRoll: (a.tilt ?? -0.2) * u + 0.02 * S(t * 2), headPitch: 0.06 * u + 0.015 * S(t * 2.6) }); },
  // sitting sideways on a window ledge (y = ledge top - 2), reading a book in the left hand; right leg stretched along the ledge, the left one drawn up:
  // an R6 leg has no knee, so the whole leg stands on the ledge and its top end is the knee. From "at" s he looks up from the book, over at "look"; from "smile" s his head tips further (pair with a happy face)
  sillRead: (t, d, a = {}) => { const u = quadIO(Math.min(1, Math.max(0, (t - (a.at ?? 1)) / 0.38))), sm = quadIO(Math.min(1, Math.max(0, (t - (a.smile ?? 99)) / 0.25))), kp = a.knee ?? 1.0;
    return pose({ rootY: 0.03 + 0.008 * S(t * 2), rLegP: PI / 2, rLegY: 0.5, rLegZ: 0.4, lLegP: kp, lLegY: 2 * Math.cos(kp) + 0.5 * Math.sin(kp), lLegZ: 0.5 + 0.5 * Math.cos(kp),
      lArmP: (a.armP ?? 1.62) - 0.12 * u + 0.015 * S(t * 2), lArmR: a.armR ?? -0.12, rArmP: a.restP ?? 0.75, rArmR: a.restR ?? -0.12, rArmY: 0.1,
      headPitch: 0.3 * (1 - u) + 0.02 * u + 0.05 * sm + 0.02 * S(t * 1.7), headYaw: 0.16 * (1 - u) + (a.look ?? -0.9) * u, headRoll: (a.tilt ?? 0.14) * u + 0.16 * sm }); },
  // holding a picture frame up in front with both hands on its sides (pair with a prop carried by "root"); "p": how high the arms are
  holdFrame: (t, d, a = {}) => pose({ lArmP: a.p ?? 1.05, rArmP: a.p ?? 1.05, lArmR: a.r ?? 0, rArmR: a.r ?? 0, lArmX: a.x ?? 0, rArmX: -(a.x ?? 0), headPitch: a.head ?? -0.1, headYaw: a.look ?? 0, headRoll: 0.05 * S(t * 2.2), rootY: 0.02 * S(t * 3.4) }),
  // a cool head tilt at the camera (for a wink): tilts at "at" with a small overshoot
  winkTilt: (t, d, a = {}) => { const u = easeOutBack(Math.min(1, Math.max(0, (t - (a.at ?? 0.3)) / 0.28))); return pose({ headRoll: -0.07 + (a.tilt ?? 0.36) * u, headYaw: 0.1 * u, headPitch: 0.05 * u, lArmR: 0.08, rArmR: 0.08, twist: 0.06 * u, rootY: 0.012 * S(t * 2.4) }); },
  // the handsome pose: a hand at the chin, the other arm relaxed, head a little tilted; and running a hand through the hair
  chinPose: (t) => pose({ rArmP: 1.95, rArmR: -0.5, lArmP: 0.12, lArmR: 0.12, headRoll: 0.09, headYaw: 0.06, headPitch: -0.03 + 0.015 * S(t * 2), rootY: 0.01 * S(t * 2) }),
  hairFlick: (t) => { const u = quadIO(Math.min(1, t / 0.45)), v = quadIO(Math.min(1, Math.max(0, (t - 0.45) / 0.4))); return pose({ rArmP: 2.5 * u - 0.5 * v, rArmR: 0.15 + 0.75 * v, headRoll: -0.16 * u + 0.3 * v, headPitch: 0.08 * u - 0.16 * v, headYaw: 0.12 * u - 0.2 * v, lArmR: 0.1 }); },
  // seated, holding a paper up beside the face in the right hand
  sitShowPaper: (t) => pose({ rootY: -1.0, lLegP: PI / 2, rLegP: PI / 2, rArmP: 1.75 + 0.03 * S(t * 3), rArmR: 0.2, lArmP: 1.5, lArmR: -0.2, headRoll: 0.1 + 0.03 * S(t * 2.4), headYaw: -0.08, headPitch: -0.04 }),
  sitSlump: (t) => pose({ rootY: -1.0, lLegP: PI / 2, rLegP: PI / 2, lArmP: 0.4, rArmP: 0.4, headPitch: 0.4, lean: 0.15 }),
  // skit gestures seen in the reference videos (continuous, so a held gesture still lives)
  talk: (t) => { const s = S(t * 5.5), c = S(t * 3.1); return pose({ rArmP: 0.75 + 0.3 * s, rArmR: 0.25 + 0.12 * c, lArmP: 0.35 + 0.15 * c, lArmR: 0.12, headRoll: 0.06 * s, headYaw: 0.08 * c, rootY: 0.02 * Math.abs(s) }); },
  hips: (t) => pose({ lArmP: 0.25, rArmP: 0.25, lArmR: 0.75, rArmR: 0.75, headRoll: 0.1 + 0.03 * S(t * 2), lean: -0.04 }),            // hands on hips
  crossArms: (t) => pose({ lArmP: 1.25, rArmP: 1.3, lArmR: -0.75, rArmR: -0.8, headPitch: -0.08, headRoll: 0.05 * S(t * 1.5) }),
  hug: (t) => pose({ lArmP: 1.35, rArmP: 1.35, lArmR: -0.45, rArmR: -0.45, lean: 0.12, headRoll: 0.12 }),
  cry: (t) => pose({ lArmP: 2.1, rArmP: 2.1, lArmR: -0.55, rArmR: -0.55, headPitch: 0.3, lean: 0.12, rootY: 0.03 * S(t * 18) }),     // hands to face, shaking
  holdOut: (t) => pose({ lArmP: 1.25, rArmP: 1.25, lArmR: -0.12, rArmR: -0.12, lean: 0.05, rootY: 0.015 * S(t * 3) }),                // offering roses, a gift
  nod: (t) => pose({ headPitch: 0.18 * Math.max(0, S(t * 9)) }),
  headShake: (t) => pose({ headYaw: 0.35 * S(t * 11), headPitch: 0.05 }),
  thumbsUp: (t) => pose({ rArmP: 1.4, rArmR: 0.1, headRoll: 0.1, headPitch: -0.05, rootY: 0.02 * S(t * 4) }),
  waveBig: (t) => pose({ rArmP: 0.1, rArmR: 2.6 + 0.45 * S(t * 7.5), headRoll: 0.12 * S(t * 7.5), lArmR: 0.1, rootY: 0.03 * Math.abs(S(t * 7.5)) }), // arm swings ~1.2 per s
  game: (t) => pose({ rootY: -1.0, lLegP: PI / 2, rLegP: PI / 2, lArmP: 1.15 + 0.04 * S(t * 13), rArmP: 1.15 + 0.04 * S(t * 11 + 1), lArmR: -0.3, rArmR: -0.3, headPitch: 0.15, lean: 0.08 }), // sitting with a controller
  stomp: (t) => { const s = S(t * 8); return pose({ lLegP: 0.4 * Math.max(0, s), rLegP: 0.4 * Math.max(0, -s), lArmP: 0.3, rArmP: 0.3, lArmR: -0.3, rArmR: -0.3, lean: 0.1, rootY: 0.04 * Math.abs(s) }); },
  // sneeze: "inhales" (count) breaths in, each one tilting the head and body back a bit more (eased quad in-out over
  // "inhaleLen" s, with a tremble while holding), then at "at" (s into the action) the sneeze snaps forward (0.07 s),
  // holds "hold" s and settles back over 0.6 s. "sit": seated legs. "power" scales the whole thing (dad: big).
  sneeze: (t, d, a = {}) => {
    const n = a.inhales || 2, at = a.at ?? 1.4, il = a.inhaleLen ?? 0.45, pw = a.power ?? 1, sp = a.snap ?? pw, hold = a.hold ?? 0.3;
    let k = 0; for (let i = 0; i < n; i++) k += quadIO(Math.min(1, Math.max(0, (t - i * at / n) / il))) / n;
    const pre = t < at ? 1 : 0, trem = 0.012 * S(t * 37) * k;
    const snap = t < at ? 0 : t < at + 0.07 ? (t - at) / 0.07 : t < at + 0.07 + hold ? 1 : Math.max(0, 1 - quadIO((t - at - 0.07 - hold) / 0.6));
    const back = pre ? k : k * (1 - Math.min(1, (t - at) / 0.07));
    const base = a.sit ? 0.6 : 0.1, armUp = (a.armP ?? 0.35) * k * pre;
    const ln = -0.18 * pw * back + 0.3 * sp * snap;   // seated: the legs take the opposite of the lean, so they stay flat on the seat
    const q = pose({ ...(a.sit ? { lLegP: PI / 2 + ln, rLegP: PI / 2 + ln } : {}), rootY: (a.sit ? -1.0 : 0) + 0.06 * back * pw,
      headPitch: -0.55 * pw * back + trem + 0.5 * sp * snap, lean: ln,
      lArmP: base + armUp + 0.35 * snap, rArmP: base + armUp + 0.35 * snap,
      lArmR: 0.06 + 0.1 * back, rArmR: 0.06 + 0.1 * back });
    // "holdR": { P, R }: the right arm keeps this pose all through (holding a phone), only jolting with the sneeze
    if (a.holdR) { q.rArmP = a.holdR.P + 0.15 * snap; q.rArmR = a.holdR.R; }
    // "cover": "hands" (both hands over the mouth), "lhand" (left hand only) or "arm" (the right forearm across the mouth, sneezing into the elbow):
    // comes up 0.35 s before the sneeze, stays through it, goes down as the body settles
    if (a.cover) {
      const c0 = at - 0.35, c1 = at + 0.07 + hold + 0.25, cw = Math.min(quadIO(Math.min(1, Math.max(0, (t - c0) / 0.25))), 1 - quadIO(Math.min(1, Math.max(0, (t - c1) / 0.4))));
      const C = a.cover === 'arm' ? { rArmP: 0.05, rArmR: -PI / 2, rArmX: 0.85, rArmY: 0.72, rArmZ: 1.05, lArmP: base }
        : a.cover === 'lhand' ? { lArmP: COVER.P, lArmR: COVER.R + 0.25, lArmX: -0.6 }   // left hand only (the right one holds something)
        : { lArmP: COVER.P, rArmP: COVER.P, lArmR: COVER.R, rArmR: COVER.R };
      for (const k in C) q[k] = lerp(q[k], C[k], cw);
      q.headPitch -= 0.25 * sp * snap * cw;   // the head stays in the hands instead of dropping out of them
    }
    return q;
  },
  // sitting, looking down at a phone held in both hands in front of the chest (thumb scrolling); pair with the "phone" accessory
  sitScroll: (t) => pose({ rootY: -1.0, lLegP: PI / 2, rLegP: PI / 2, rArmP: 1.3, rArmR: -0.25, rArmT: 0.03 * S(t * 6), lArmP: 0.75, lArmR: -0.1, lean: 0.06,
    headPitch: 0.42 + 0.03 * S(t * 1.3), headYaw: 0.04 * S(t * 0.7), headRoll: 0.04 }),   // sitting, phone up in the right hand, screen to her face (with the "phoneHandR" accessory)
  sitPhone: (t) => pose({ rootY: -1.0, lLegP: PI / 2, rLegP: PI / 2, rArmP: 1.3, rArmR: 0.0, rArmX: 0.9, rArmZ: 0.2, lArmP: 1.3, lArmR: 0.0, lArmX: -0.9, lArmZ: 0.2, lean: 0.06,
    rArmT: 0.03 * S(t * 6), headPitch: 0.4 + 0.03 * S(t * 1.3), headYaw: 0.04 * S(t * 0.7), headRoll: 0.04 }),   // both fists together in front of the chest (shoulders moved in), phone upright between them, screen to the face
  shocked: (t) => pose({ lArmP: 0.6, rArmP: 0.6, lArmR: 0.5, rArmR: 0.5, lean: -0.12, headPitch: -0.15, rootY: 0.02 * S(t * 30) }),
};

// Time anchors: any time in script.json may be a number or "L<i>" (start of dialogue line i), "L<i>.end",
// "L<i>@word" (start of the first word in line i that begins with "word"), each with an optional +/- offset.
function parseT(v) {
  if (typeof v !== 'string') return v;
  const bm = v.match(/^B(\d+(?:\.\d+)?)([+-][\d.]+)?$/i); // "B12" = beat 12 of the music (fractions allowed: "B12.5")
  if (bm) { const bt = TL.beats || [], f = +bm[1], k = Math.floor(f); if (!bt.length) throw new Error('no beats: add "music"'); const per = bt.length > 1 ? (bt[bt.length - 1] - bt[0]) / (bt.length - 1) : 0.5; const a = bt[k] ?? bt[bt.length - 1] + (k - bt.length + 1) * per; return a + (f - k) * per + (bm[2] ? parseFloat(bm[2]) : 0); }
  const m = v.match(/^L(\d+)(?:\.(end)|@([\w']+))?([+-][\d.]+)?$/i);
  if (!m) throw new Error('bad time anchor ' + v);
  const ln = TL.lines[+m[1]]; if (!ln) throw new Error('no dialogue line ' + m[1]);
  let t = ln.start;
  if (m[2]) t = ln.end;
  if (m[3]) { const w = ln.words.find(x => x.w.toLowerCase().replace(/[^\w']/g, '').startsWith(m[3].toLowerCase())); if (!w) throw new Error(`no word ${m[3]} in line ${m[1]}`); t = w.start; }
  return t + (m[4] ? parseFloat(m[4]) : 0);
}
const lerp = (a, b, w) => a + (b - a) * w;
const smooth = (x) => x <= 0 ? 0 : x >= 1 ? 1 : x * x * (3 - 2 * x);
const easeIO = (x) => x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;

const easeQuad = (x) => x < 0.5 ? 2 * x * x : 1 - Math.pow(-2 * x + 2, 2) / 2;
const easeBounce = (x) => { const n = 7.5625, d = 2.75; // ease-out bounce: lands, then two small rebounds below the target (never past it)
  if (x < 1 / d) return n * x * x; if (x < 2 / d) return n * (x -= 1.5 / d) * x + 0.75; if (x < 2.5 / d) return n * (x -= 2.25 / d) * x + 0.9375; return n * (x -= 2.625 / d) * x + 0.984375; };
const easeOutBack = (x) => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };
const easeInOutBack = (x) => { const c2 = 1.70158 * 1.525; return x < 0.5 ? (Math.pow(2 * x, 2) * ((c2 + 1) * 2 * x - c2)) / 2 : (Math.pow(2 * x - 2, 2) * ((c2 + 1) * (x * 2 - 2) + c2) + 2) / 2; };
const easeInBack = (x) => { const c1 = 1.70158; return (c1 + 1) * x * x * x - c1 * x * x; };
// script "ease": "quad" makes ease-in-out quad the default for moves, prop keys, action blends and camera moves
const ez = (x) => (S_?.ease === 'quad' ? easeQuad : easeIO)(Math.min(1, Math.max(0, x)));
const blend = (x) => S_?.ease === 'quad' ? easeQuad(Math.min(1, Math.max(0, x))) : smooth(x);
// easing (skill rules): characters move and turn quad in-out; the camera eases back in-out (a small pull back before it goes, a small settle past the end)
const quadIO = (x) => x < 0.5 ? 2 * x * x : 1 - Math.pow(-2 * x + 2, 2) / 2;
const BACK = 1.2; // gentler than the textbook 1.70158: about 6% overshoot
const elasticOut = (x) => x <= 0 ? 0 : x >= 1 ? 1 : Math.pow(2, -10 * x) * Math.sin((x * 10 - 0.75) * (2 * Math.PI) / 3) + 1;
const backIO = (x) => { const c = BACK * 1.525; return x <= 0 ? 0 : x >= 1 ? 1 : x < 0.5 ? (Math.pow(2 * x, 2) * ((c + 1) * 2 * x - c)) / 2 : (Math.pow(2 * x - 2, 2) * ((c + 1) * (x * 2 - 2) + c) + 2) / 2; };
// bouncy: launches fast, overshoots ~20%, dips back ~3%, settles (a hop up onto something)
const bouncy = (x) => 1 - (1 - x) * Math.exp(-3.5 * x) * Math.cos(3 * PI * x);
const EASE = { bouncy, outBack: easeOutBack, inBack: easeInBack, inOutBack: easeInOutBack, bounce: easeBounce, quad: quadIO, back: backIO, io: easeIO, linear: (x) => x, in: (x) => x * x, out: (x) => 1 - (1 - x) * (1 - x), step: (x) => x < 1 ? 0 : 1 };
function samplePath(keys, t, fields, def = easeIO) {
  if (t <= keys[0].t) return keys[0];
  for (let i = 0; i < keys.length - 1; i++) {
    const a = keys[i], b = keys[i + 1];
    if (t <= b.t) {
      const w = (b.ease === 'io' ? def : EASE[b.ease] || EASE[S_?.ease] || def)((t - a.t) / Math.max(1e-6, b.t - a.t)), out = { t };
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
// Both styles sit inside the YouTube Shorts safe area (clear of the top bar, the bottom
// title/channel overlay and the right-side buttons).
// gneef (default): lowercase word as spoken, white ExtraBold, thin dark outline + soft shadow, 68% height,
//                  ~86px at 1080 wide (measured from Gneef's shorts).
// bold: big uppercase Montserrat Black with thick outline and pop-in, 62% height.
const CAPTION_STYLES = {
  gneef: { y: 0.68, size: 86, weight: 800, maxW: 860, stroke: 5, upper: false, pop: [0.94, 1.0, 0.08], tilt: 0, shadow: { blur: 10, y: 3, color: 'rgba(0,0,0,0.75)' }, strip: /[.,;:!?"“”]+$|^["“”]+/g },
  bold: { y: 0.62, size: 118, weight: 900, maxW: 820, stroke: 18, upper: true, pop: [0.75, 1.1, 0.14], tilt: 0.02, shadow: { blur: 0, y: 8, color: 'rgba(0,0,0,0.55)' }, strip: /[.,;:]+$/g },
};
// wide: for 16:9 videos, smaller and near the bottom
CAPTION_STYLES.wide = { ...CAPTION_STYLES.gneef, y: 0.885, size: 66, maxW: 1200 };
let SUB = CAPTION_STYLES.gneef;
// "overlays": [{ image, start, end, keys: [{ t, x, y (frame units, centre), w (fraction of the width), rot, alpha, ease }] }]: pictures drawn over the finished frame (title card, wipes)
const OVER_IMG = {};
function drawOverlays(g, t) {
  for (const o of S_.overlays || []) {
    if (t < parseT(o.start) || t >= parseT(o.end)) continue; const im = OVER_IMG[o.image]; if (!im) continue;
    const ks = o._k ??= o.keys.reduce((l, k) => { l.push({ rot: 0, alpha: 1, ...(l.at(-1) || {}), ...k, t: parseT(k.t) }); return l; }, []);
    const q = samplePath(ks, t, ['x', 'y', 'w', 'rot', 'alpha'], quadIO), w = q.w * W, h = w * im.height / im.width;
    g.save(); g.globalAlpha = Math.min(1, Math.max(0, q.alpha)); g.translate(q.x * W, q.y * H); g.rotate(q.rot); g.drawImage(im, -w / 2, -h / 2, w, h); g.restore();
  }
}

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
  let text = aw.word.w.replace(SUB.strip, '');
  if (SUB.upper) text = text.toUpperCase();
  if (!text) return;
  let size = SUB.size;
  g.font = `${SUB.weight} ${size}px Montserrat`;
  const w = g.measureText(text).width;
  if (w > SUB.maxW) { size *= SUB.maxW / w; g.font = `${SUB.weight} ${size}px Montserrat`; }
  const [p0, p1, pd] = SUB.pop, u = Math.min(1, (t - aw.word.start) / pd);
  const sc = u < 0.6 ? lerp(p0, p1, u / 0.6) : lerp(p1, 1.0, (u - 0.6) / 0.4);
  g.save();
  g.translate(W / 2, H * SUB.y); g.scale(sc, sc); if (SUB.tilt) g.rotate(aw.idx % 2 ? SUB.tilt : -SUB.tilt);
  g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round';
  g.shadowColor = SUB.shadow.color; g.shadowBlur = SUB.shadow.blur; g.shadowOffsetY = SUB.shadow.y;
  g.lineWidth = SUB.stroke * 2 * size / SUB.size; g.strokeStyle = 'rgba(0,0,0,0.85)'; g.strokeText(text, 0, 0);
  g.shadowColor = 'transparent'; g.fillStyle = color; g.fillText(text, 0, 0);
  g.restore();
}

// ---------- Skit text: title at the top for the whole video, speaker label, watermark ----------
// Measured: the title ("Parent reaction when you gets rejected") sits centred at ~8-12% height in 1-2 lines of plain white
// text about 3.5% of the frame height, with a soft dark shadow and no outline; it never changes. A speaker label
// ("Mom:", "Grandpa:", "Mom & Dad:") sits left-aligned at ~8% x, ~19% y, a little bigger, for that character's part.
// A small channel watermark sits bottom-right at ~94% height. There are no spoken captions.
function drawSkitText(g, t) {
  const sh = (fn) => { g.shadowColor = 'rgba(0,0,0,0.55)'; g.shadowBlur = 8; g.shadowOffsetY = 2; fn(); g.shadowColor = 'transparent'; };
  g.save(); g.textBaseline = 'middle'; g.fillStyle = '#FFFFFF';
  if (S_.title) {
    g.textAlign = 'center'; const tz = S_.titleSize ?? 46; g.font = `800 ${tz}px Montserrat`;
    const words = S_.title.split(' '), rows = []; let cur = '';
    for (const w of words) { const n = cur ? cur + ' ' + w : w; if (g.measureText(n).width > 640 * tz / 46 && cur) { rows.push(cur); cur = w; } else cur = n; }
    rows.push(cur); if (S_.title.includes('\n')) rows.splice(0, rows.length, ...S_.title.split('\n'));   // your own line breaks
    rows.forEach((r, k) => sh(() => g.fillText(r, W / 2, H * 0.085 + k * tz * 1.217)));
  }
  for (const l of LABELS) if (t >= l.start && t < l.end) { g.textAlign = 'left'; g.font = '800 54px Montserrat'; sh(() => g.fillText(l.text, W * 0.075, H * 0.19)); }
  if (S_.watermark) { g.textAlign = 'right'; g.font = '800 26px Montserrat'; g.globalAlpha = 0.85; sh(() => g.fillText(S_.watermark, W * 0.95, H * 0.94)); }
  g.restore();
}
let LABELS = [];

// ---------- Shots: the YourNoobDude-style skit look ----------
// Measured frame by frame (optical flow at 60 fps, scene detection, beat tracking) on three Roblox skit shorts
// ("Parent reaction when you gets rejected", "Dad and Mom backstory", "When you meet your bro after 10 years"):
// - shots 0.35-2.3 s, median ~1.0 s (0.75 / 1.0 / 1.25 s per video); with music the cuts land on the beat (~104 BPM),
//   a shot lasting 1-4 beats, most often 2;
// - the camera is LOCKED OFF inside a shot: image zoom within +-5% and pan under 0.05 frame/s on most shots, no shake;
//   life comes from the characters, not the camera;
// - camera low (chest height), looking slightly up so the ceiling and its lights show, wide lens (~55-62 deg vertical),
//   close to the subject: waist-up and head-and-shoulders shots dominate, near frontal (within ~25 deg);
// - transitions: "zoom" (the outgoing shot crash-zooms in 1.2-1.6x over its last ~0.2 s, accelerating; the next shot
//   starts ~1.2x in and eases back out over ~0.25 s), "white" (fade to white ~0.17 s while zooming in, then from white
//   ~0.17 s, used on a change of place or time), plain cuts for the rest. Extreme close-up "reaction" punch-ins on faces.
const SHOT_TYPES = {
  wide:   { dist: 10,  h: 2.4, ty: 3.4, fov: 60, ang: 14 },                      // full body, room and ceiling
  medium: { dist: 5.0, h: 3.2, ty: 3.9, fov: 58, ang: 12 },                      // waist up, looking a little up
  close:  { dist: 3.5, h: 3.9, ty: 4.35, fov: 55, ang: 10 },                     // head and shoulders
  face:   { dist: 2.2, h: 4.35, ty: 4.5, fov: 50, ang: 4 },                      // extreme close-up reaction
  low:    { dist: 7.5, h: 1.3, ty: 3.6, fov: 62, ang: 16 },                      // full body from the floor, ceiling lights in frame
  high:   { dist: 8,   h: 8.5, ty: 2.8, fov: 55, ang: 20 },
  side:   { dist: 5.5, h: 3.4, ty: 3.9, fov: 56, ang: 55 },
  dutch:  { dist: 5.0, h: 3.4, ty: 3.9, fov: 56, ang: 16, roll: 0.12 },
  wrist:  { dist: 3.8, h: 3.3, ty: 2.45, lx: 1.5, lz: 0.5, fov: 24, ang: 38, sideFix: 1 },   // close-up of the left-wrist button
  two:    { dist: 7, h: 3.2, ty: 3.6, fov: 58, ang: 6, lx: -1.8 },               // focus + someone on its right, waist up
  ots:    { dist: 4.2, h: 4.4, ty: 4.2, fov: 55, ang: 160, lx: 0 },               // over the shoulder: from behind the focus toward whoever it faces
  establish: { dist: 34, h: 16, ty: 3, fov: 50, ang: 30 },
  top:    { dist: 0.01, h: 22, ty: 0, fov: 50, ang: 0 },
};
const WHOLE_BODY = new Set(['wide', 'low', 'high', 'establish', 'top']), UPPER_BODY = new Set(['medium', 'two', 'side', 'dutch']);
const AUTO_CYCLE = ['medium', 'close', 'medium', 'wide', 'close', 'face', 'medium', 'low', 'close', 'two'];
const TRANS_LEN = { zoom: [0.2, 0.25], white: [0.17, 0.17], whip: [0.14, 0.14] }; // whip ("in": "whip"): ~0.14 s each side of the cut; // [end of the outgoing shot, start of the incoming one]
// motion transitions (skill: every cut gets one): one continuous camera move across the cut, eased back in-out over
// the whole window (a small wind-up before, a small overshoot after). left/right = whip pan, up/down = whip tilt,
// zoomIn/zoomOut = zoom through the cut. Pans also roll the camera toward the side it turns to.
const MOVE_TRANS = { left: { yaw: 1 }, right: { yaw: -1 }, up: { pitch: 1 }, down: { pitch: -1 }, zoomIn: { zoom: 1 }, zoomOut: { zoom: -1 } };
const TRANS_ALIAS = { zoom: 'zoomIn', whipLeft: 'left', whipRight: 'right', whipUp: 'up', whipDown: 'down' };
const TR = { len: 0.5, yaw: 1.1, pitch: 0.8, zoom: 1.7, roll: 0.16 }; // window (s), total swing (rad), zoom at the cut, peak roll (rad)
const AUTO_TRANS = ['left', 'zoomIn', 'down', 'right', 'zoomOut', 'up'];
function transAt(sh, nx, t) { // { yaw, pitch, zoom (log), roll } offsets for the camera at t, from this shot's incoming and the next shot's transition
  const o = { yaw: 0, pitch: 0, zoom: 0, roll: 0 };
  const add = (s, c, half, side) => {
    const m = MOVE_TRANS[TRANS_ALIAS[s.in] || s.in]; if (!m) return;
    const h = Math.max(1e-3, half), x = Math.min(1, Math.max(0, (t - (c - h)) / (2 * h)));
    if (side < 0 ? x <= 0 : x >= 1) return;
    const off = side < 0 ? backIO(x) : backIO(x) - 1, k = s.inAmount ?? 1;  // outgoing 0 -> +0.5, incoming -0.5 -> 0
    if (m.yaw) { o.yaw += m.yaw * TR.yaw * k * off; o.roll += m.yaw * TR.roll * k * Math.sin(PI * x); }
    if (m.pitch) o.pitch += m.pitch * TR.pitch * k * off;
    if (m.zoom) o.zoom += m.zoom * Math.log(TR.zoom) * 2 * k * off;
  };
  if (nx) add(nx, nx.start, Math.min((nx.inLen ?? TR.len) / 2, 0.45 * (nx.start - sh.start)), -1);
  add(sh, sh.start, Math.min((sh.inLen ?? TR.len) / 2, 0.45 * ((sh.end ?? 1e9) - sh.start)), 1);
  return o;
}
const rand = (i) => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

// where a focus is at time t: a character id (live position), a prop id, or an [x, y, z] point
function focusPos(f, t) {
  if (Array.isArray(f)) return { x: f[0], y: f[1] ?? 0, z: f[2], yaw: f[3] ?? 0 };
  if (chars[f]) return charPos(f, t);
  const pr = PROPS.find(p => p.id === f); if (pr) { const q = propState(pr, t); return { x: q.pos[0], y: q.pos[1] - pr.size[1] / 2, z: q.pos[2], yaw: pr.faceYaw ?? 0 }; }
  return charPos(Object.keys(chars)[0], t);
}
function shotCam(shot, i) {
  let ty = { ...(SHOT_TYPES[shot.type || 'medium'] || SHOT_TYPES.medium), ...(shot.tweak || {}) };
  const fpr = typeof shot.focus === 'string' && !chars[shot.focus] && PROPS.find(p => p.id === shot.focus);
  if (fpr && !shot.tweak) { // frame a prop by its own size, not a character's
    const big = Math.max(...fpr.size), k = { close: 0.9, face: 0.8, medium: 1.2, side: 1.2, low: 1.1, wide: 1.6, high: 1.5 }[shot.type] ?? 1.2;
    ty = { ...ty, dist: Math.max(fpr.glow ? 14 : 4, big * k), /* fire and light effects need their surroundings to read */ ty: fpr.size[1] * 0.5, h: fpr.size[1] * 0.5 + big * 0.5 + (shot.type === 'high' ? big * 1.5 : shot.type === 'low' ? -big * 0.4 : 0) };
  }
  const fp = focusPos(shot.focus ?? Object.keys(chars)[0], shot.start + 0.05);
  const yaw = (shot.yaw ?? fp.yaw);
  const side = shot.side ?? ty.sideFix ?? (rand(i) < 0.5 ? -1 : 1);
  const ang = yaw + side * (ty.ang * PI / 180) * (shot.angMul ?? (0.7 + 0.6 * rand(i + 7)));
  const lx = ty.lx || 0, lz = ty.lz || 0;
  const tx = fp.x + Math.cos(yaw) * lx + Math.sin(yaw) * lz, tz = fp.z - Math.sin(yaw) * lx + Math.cos(yaw) * lz;
  const dy = shot.dy || 0, dm = shot.distMul || 1;
  const at = (d) => [tx + Math.sin(ang) * d * dm, fp.y + ty.h + dy, tz + Math.cos(ang) * d * dm];
  // locked off by default (the reference never moves the camera inside a shot); "move": "push" / "pull" for a slow
  // drift, "crash" for a hold then a punch-in on the face over the last 0.35 s; "push": n is a push of that size
  const move = shot.move ?? (shot.push ? 'push' : 'static'), amt = shot.push ?? { push: 0.1, pull: 0.1, crash: 0.35, static: 0 }[move] ?? 0;
  const tgt = [tx, fp.y + ty.ty + dy, tz];
  const d0 = move === 'pull' ? ty.dist * (1 - amt) : ty.dist, d1 = move === 'pull' ? ty.dist : ty.dist * (1 - (move === 'crash' ? 0 : amt));
  return {
    from: { pos: shot.pos || at(d0), target: shot.target || tgt, fov: shot.fov || ty.fov, roll: (ty.roll || 0) * side },
    to: { pos: shot.endPos || shot.pos || at(d1), target: shot.endTarget || shot.target || tgt, fov: shot.endFov || shot.fov || ty.fov, roll: (ty.roll || 0) * side },
    crash: move === 'crash' ? amt : 0,
    track: shot.track ?? (chars[shot.focus] ? shot.focus : null), base: fp,
  };
}

function planShots(script, tl) {
  if (script.shots) { const shots = script.shots.map((s, i) => { const q = { ...s, start: parseT(s.start) }; return { ...q, ...shotCam(q, i) }; }); if (script.autoTransitions) autoTransitions(shots, script); return shots; }
  const minLen = script.shotMin ?? 0.6, maxLen = script.shotMax ?? 1.6;
  const cuts = [0], lineOf = [0];
  if (tl.beats?.length && script.beatCuts !== false) { // music: cut on the beat, 1-4 beats a shot (mostly 2), and on every line start
    const pat = script.beatPattern || [2, 2, 1, 3, 2, 2, 4, 1, 2, 3];
    const starts = tl.lines.map(l => l.start);
    let k = 0, b = 0;
    while (true) {
      b += pat[k++ % pat.length]; const t = tl.beats[b]; if (t === undefined || t > tl.duration - 0.4) break;
      const ls = starts.find(x => x > cuts[cuts.length - 1] + 0.35 && x < t - 0.35); // a line starting before this beat gets its own cut
      if (ls !== undefined) { cuts.push(tl.beats.reduce((a, x) => Math.abs(x - ls) < Math.abs(a - ls) ? x : a)); lineOf.push(Math.max(0, starts.filter(x => x <= ls + 0.01).length - 1)); }
      if (t - cuts[cuts.length - 1] >= 0.3) { cuts.push(t); let li = 0; starts.forEach((x, i) => { if (x <= t + 0.05) li = i; }); lineOf.push(li); }
    }
  } else for (const [li, ln] of tl.lines.entries()) {
    for (let i = 0; i < ln.words.length; i++) {
      const ws = ln.words[i].start, last = cuts[cuts.length - 1];
      const sentenceStart = i === 0 || /[.!?]$/.test(ln.words[i - 1].w);
      if ((sentenceStart && ws - last >= minLen) || ws - last >= maxLen || (i === 0 && script.dialogue?.[li]?.cut && ws - last >= 0.35)) { cuts.push(ws); lineOf.push(li); }
    }
  }
  if (!tl.beats?.length) for (let t = cuts[cuts.length - 1] + maxLen; t < tl.duration - minLen; t += maxLen) { cuts.push(t); lineOf.push(Math.max(0, tl.lines.length - 1)); }
  const focusAt = (t) => {
    let li = -1; tl.lines.forEach((l, k) => { if (l.start <= t + 0.1) li = k; }); const ln = tl.lines[li];
    const fs = (script.focusAt || []).filter(x => parseT(x.t) <= t + 0.05).pop(); // music skits: "focusAt": [{t, focus}]
    const f = fs?.focus ?? script.dialogue?.[li]?.focus ?? ln?.char;
    return (chars[f] || Array.isArray(f) || PROPS.some(p => p.id === f)) ? f : (script.focus || Object.keys(chars)[0]);
  };
  // per-line "shot": a type or a list of types used for that line's cuts in order; extra fields via "shotOpts"
  const used = {};
  const shots = cuts.map((t, i) => {
    const li = lineOf[i], d = script.dialogue?.[li] || {}, k = used[li] = (used[li] ?? -1) + 1;
    const list = d.shot ? [].concat(d.shot) : null;
    const type = list ? list[Math.min(k, list.length - 1)] : AUTO_CYCLE[i % AUTO_CYCLE.length];
    const fl = d.focusList ? d.focusList[Math.min(k, d.focusList.length - 1)] : null;
    const so = Array.isArray(d.shotOpts) ? d.shotOpts[k] || {} : d.shotOpts || {}; // one set for all the line's shots, or one per shot
    const s = { start: t, type, focus: fl ?? focusAt(t + 0.05), ...so };
    if (k === 0 && d.transition) s.in = d.transition;
    return { ...s, ...shotCam(s, i) };
  });
  autoTransitions(shots, script);
  return shots;
}
// as in the reference: a zoom transition into every extreme close-up and on about one cut in four, a white flash when
// the story changes place (focus jumps > 60 studs; sets sit 110 apart). "transitions": false = plain cuts only.
function autoTransitions(shots, script) {
  if (script.transitions === false) return;
  let k = 0; // skill: every cut gets a motion transition (pan / tilt / zoom, both ways), cycled
  shots.forEach((s, i) => {
    if (s.in || i === 0) return;
    if (s.type === 'wrist' || shots[i - 1].type === 'wrist') return;
    s.in = s.type === 'face' ? 'zoomIn' : AUTO_TRANS[k++ % AUTO_TRANS.length];
  });
}

// ---------- Lighting presets ----------
// cinematic: warm golden key, cool dim fill, rim light, warm grade, vignette, bloom, shallow depth of field.
// day: the earlier neutral bright look.
export const LIGHTING = {
  // skit (default): measured from the reference skits. Bright, soft, near-neutral interiors (mean brightness ~0.6),
  // soft short shadows, glowing ceiling lights that bloom, slightly lifted blacks, a little desaturated, a mild
  // background blur. Put a "glow" ceiling-light prop in each room: the low camera sees the ceiling in most shots.
  skit: {
    sky: ['#9CC3EA', '#E8F1FA'], ground: '#8C9A7A', fog: [60, 220],
    ambient: 0.55, ambientSky: '#F2EFE8', ambientGround: '#C9BCAA',
    key: 0.95, keyColor: '#FFF4E4', keyDir: [-0.5, -1, -0.3],
    fill: 0.35, fillColor: '#E6ECFA', fillDir: [0.6, -0.25, -1],
    rim: 0.3, rimColor: '#FFFFFF', rimDir: [0.4, -0.4, 1],
    shadowDarkness: 0.4, ao: 0.45,
    exposure: 1.05, contrast: 1.2,
    grade: { globalSaturation: -20, shadowsHue: 220, shadowsDensity: 8, highlightsHue: 45, highlightsDensity: 5 },
    vignette: 1.2, bloom: { threshold: 0.9, weight: 0.2 }, grain: 3, glow: 0.35,
    dof: { fStop: 8, focalLength: 50 },
    specular: 0.1, charFlat: 0.35,
  },
  // gneef: measured from 3 Gneef shorts. Low-key night look: mean brightness ~0.17, about half the frame near black,
  // high saturation. Deep blue-violet ambient + fog, cool moonlight, a warm practical light pooling on the
  // characters, a coloured rim, glowing props with strong bloom, floating glowing motes.
  gneef: {
    sky: ['#07081C', '#24275A'], ground: '#232846', fog: [14, 75],
    ambient: 0.35, ambientSky: '#5A5FE0', ambientGround: '#1A1030',
    key: 0.55, keyColor: '#8E9BFF', keyDir: [-0.6, -1, -0.35],
    fill: 0.0, fillColor: '#6070FF', fillDir: [0.6, -0.25, -1],
    rim: 1.3, rimColor: '#C27BFF', rimDir: [0.5, -0.4, 1],
    practical: [{ offset: [2.2, 6.5, 3.2], color: '#FFD2A1', intensity: 0.9, range: 12 },
                { offset: [-3.5, 2.5, -2.5], color: '#3FD8FF', intensity: 0.7, range: 9 }],
    particles: { count: 70, color: '#B58CFF', area: [24, 9, 24], size: 0.06 },
    shadowDarkness: 0.5, ao: 0.6,
    exposure: 1.3, contrast: 1.35,
    grade: { globalSaturation: -15, shadowsHue: 245, shadowsDensity: 30, shadowsSaturation: 10, highlightsHue: 50, highlightsDensity: 5 },
    vignette: 3.0, bloom: { threshold: 0.7, weight: 0.4 }, grain: 8, glow: 0.9,
    dof: { fStop: 1.8, focalLength: 50 },
    specular: 0.12,
  },
  cinematic: {
    sky: ['#6FA0D8', '#FBE1BC'], ground: '#4E8F35', fog: [40, 170],
    ambient: 0.55, ambientSky: '#B9CCF0', ambientGround: '#9E8670',
    key: 1.7, keyColor: '#FFD6A3', keyDir: [-1, -0.75, 0.05],
    fill: 0.7, fillColor: '#A9BDE6', fillDir: [0.6, -0.25, -1],
    rim: 1.1, rimColor: '#FFE6C4', rimDir: [0.6, -0.3, 1],
    shadowDarkness: 0.5, ao: 0.5,
    exposure: 1.05, contrast: 1.25,
    grade: { globalSaturation: -5, globalHue: 35, globalDensity: 8, shadowsHue: 225, shadowsDensity: 30, shadowsSaturation: 5, highlightsHue: 40, highlightsDensity: 20, highlightsSaturation: -10 },
    vignette: 2.2, bloom: { threshold: 0.75, weight: 0.25 }, grain: 6,
    dof: { fStop: 2.0, focalLength: 50 },
    specular: 0.08,
  },
  day: {
    sky: ['#4FA8F0', '#CDEBFF'], ground: '#5BA33A', fog: [60, 220],
    ambient: 0.6, ambientSky: '#EAF4FF', ambientGround: '#6B7F55',
    key: 1.1, keyColor: '#FFF4E2', keyDir: [-14, -20, -6],
    fill: 0.25, fillColor: '#FFFFFF', fillDir: [0.4, -0.3, -1],
    rim: 0, rimColor: '#FFFFFF', rimDir: [0, -1, 1],
    shadowDarkness: 0.5, ao: 0.5, exposure: 1.15, contrast: 1.2, specular: 0.22,
  },
};

// ---------- Scene ----------
let BLUR_CANVAS = null;
let HEMI, RIM, LBASE, LCUR = null, SUN, GLOW = null, PROPS = [], MOTES = [], SHOTS, PIPE, engine, scene, camera, glCanvas, out2d, outCanvas, chars = {}, S_, TL;

function studTexture(hex) {
  const t = new B.DynamicTexture('studs', { width: 128, height: 128 }, scene, true);
  const g = t.getContext();
  g.fillStyle = hex; g.fillRect(0, 0, 128, 128);
  g.strokeStyle = 'rgba(0,0,0,0.10)'; g.lineWidth = 2; g.strokeRect(1, 1, 126, 126);
  const grd = g.createRadialGradient(58, 58, 4, 64, 64, 30);
  grd.addColorStop(0, 'rgba(255,255,255,0.20)'); grd.addColorStop(1, 'rgba(0,0,0,0.10)');
  g.fillStyle = grd; g.beginPath(); g.arc(64, 64, 28, 0, Math.PI * 2); g.fill();
  t.update(); t.wrapU = t.wrapV = B.Texture.WRAP_ADDRESSMODE; t.anisotropicFilteringLevel = 8;
  return t;
}

export async function setup(script, timeline, rigUrl, faceUrl) {
  S_ = script; TL = timeline; if (script.size) [W, H] = script.size;
  await loadRig(rigUrl);
  if (script.star?.img) { const im = new Image(); im.src = script.star.img; await im.decode(); STAR_IMG = im; }
  for (const o of script.overlays || []) { const im = new Image(); im.src = o.image; await im.decode(); OVER_IMG[o.image] = im; }
  await document.fonts.load('900 100px Montserrat'); await document.fonts.load('60px "Patrick Hand"'); await document.fonts.load('800 100px Montserrat');

  glCanvas = document.createElement('canvas'); glCanvas.width = W; glCanvas.height = H;
  glCanvas.style.width = W + 'px'; glCanvas.style.height = H + 'px';
  document.body.appendChild(glCanvas);
  engine = new B.Engine(glCanvas, !script.draft, { preserveDrawingBuffer: true, stencil: true, antialias: !script.draft }, false);
  engine.setHardwareScalingLevel(1); engine.setSize(W, H); if (script.glScale) engine.setHardwareScalingLevel(1 / script.glScale);
  scene = new B.Scene(engine);
  scene.useRightHandedSystem = true;

  const L = { ...LIGHTING[script.lighting || 'skit'], ...(script.lightingOverrides || {}) };
  const env = { ground: L.ground, sky: L.sky, fog: true, ...(script.environment || {}) };
  const skyTop = Color3.FromHexString(env.sky[0]), skyBot = Color3.FromHexString(env.sky[1]);
  scene.clearColor = Color4.FromColor3(skyBot);
  // sky dome with vertex-colour gradient
  const sky = B.MeshBuilder.CreateSphere('sky', { diameter: 800, segments: 24, sideOrientation: B.Mesh.DOUBLESIDE }, scene);
  const paintSky = ([top, bot]) => { // the dome's gradient and the fog; also per shot: a shot's "light": { "sky": [top, horizon] }
    const a = Color3.FromHexString(top), b = Color3.FromHexString(bot), sp = sky.getVerticesData('position'), col = [];
    for (let i = 0; i < sp.length; i += 3) { const h = Math.min(1, Math.max(0, sp[i + 1] / 400 * 1.6)); const c = Color3.Lerp(b, a, h); col.push(c.r, c.g, c.b, 1); }
    sky.setVerticesData('color', col); scene.clearColor = Color4.FromColor3(b); scene.fogColor = b;
  };
  // "skyImage": a painted panorama (tools/make_sky.py) in "environment" or in a shot's "light", on a dome of its own in front of the plain one;
  // u = once round, left to right from inside, -z in the middle; v = elevation 80 deg (top) to -10 deg. The horizon colour stays "sky"[1] (fog).
  const pano = {};
  for (const url of new Set([env.skyImage, ...(script.shots || []).map(s => s.light?.skyImage)].filter(Boolean))) {
    const nu = 96, nv = 40, P = [], U = [], I = [], m = new B.Mesh('sky', scene), vd = new B.VertexData(), mt = new B.StandardMaterial('skyPano', scene);
    for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) {
      const u = i / nu, el = (80 - 90 * j / nv) * Math.PI / 180, az = (u - 0.5) * 2 * Math.PI; P.push(390 * Math.cos(el) * Math.sin(az), 390 * Math.sin(el), -390 * Math.cos(el) * Math.cos(az)); U.push(u, j / nv);
    }
    for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const q = j * (nu + 1) + i; I.push(q, q + 1, q + nu + 1, q + 1, q + nu + 2, q + nu + 1); }
    vd.positions = P; vd.uvs = U; vd.indices = I; vd.normals = P.map(v => -v / 390); vd.applyToMesh(m);
    const tx = new B.Texture(url, scene, false, false, B.Texture.TRILINEAR_SAMPLINGMODE); tx.wrapV = B.Texture.CLAMP_ADDRESSMODE;
    mt.disableLighting = true; mt.diffuseColor = mt.specularColor = Color3.Black(); mt.emissiveColor = Color3.Black(); tx.level = env.skyLevel ?? 1.25; mt.emissiveTexture = tx; mt.fogEnabled = false; mt.backFaceCulling = false; m.material = mt; m.infiniteDistance = true; m.setEnabled(false); pano[url] = m;
  }
  const showPano = (url) => { for (const k in pano) pano[k].setEnabled(k === url); };
  paintSky(env.sky); showPano(env.skyImage); SKY = { paint: (l) => { paintSky(l?.sky || env.sky); showPano(l?.skyImage || env.skyImage); } };
  const skyMat = new B.StandardMaterial('skyMat', scene);
  skyMat.disableLighting = true; skyMat.emissiveColor = Color3.White(); skyMat.fogEnabled = false; skyMat.backFaceCulling = false;
  sky.material = skyMat; sky.infiniteDistance = true;
  if (env.fog) { scene.fogMode = B.Scene.FOGMODE_LINEAR; scene.fogStart = L.fog[0]; scene.fogEnd = L.fog[1]; scene.fogColor = skyBot; }

  // ambient: sky colour from above, warm bounce from below
  LBASE = L; LCUR = null;
  const hemi = HEMI = new B.HemisphericLight('hemi', new Vector3(0, 1, 0), scene);
  hemi.intensity = L.ambient; hemi.diffuse = Color3.FromHexString(L.ambientSky); hemi.groundColor = Color3.FromHexString(L.ambientGround);
  hemi.specular = Color3.Black();
  // key: the shadow-casting sun
  const kd = new Vector3(...L.keyDir).normalize();
  const sun = new B.DirectionalLight('sun', kd, scene);
  sun.position = kd.scale(-25); sun.intensity = L.key; sun.diffuse = Color3.FromHexString(L.keyColor);
  sun.specular = Color3.FromHexString(L.keyColor).scale(0.6);
  const OFF = script.off || [], shadow = new B.ShadowGenerator(OFF.includes('shadow') ? 1024 : 2048, sun);
  shadow.usePercentageCloserFiltering = true; shadow.filteringQuality = OFF.includes('shadow') ? B.ShadowGenerator.QUALITY_LOW : B.ShadowGenerator.QUALITY_HIGH;
  shadow.bias = 0.001; shadow.normalBias = 0.02; shadow.darkness = L.shadowDarkness;
  // the shadow map covers a 60-stud box around the camera target (the world can be large)
  sun.autoUpdateExtends = false; sun.autoCalcShadowZBounds = false;
  Object.assign(sun, { orthoLeft: -30, orthoRight: 30, orthoTop: 30, orthoBottom: -30, shadowMinZ: 1, shadowMaxZ: 160 });
  SUN = sun;
  // fill from the camera side, rim from behind for bright edges
  const fill = new B.DirectionalLight('fill', new Vector3(...L.fillDir).normalize(), scene);
  fill.intensity = L.fill; fill.diffuse = Color3.FromHexString(L.fillColor); FILL = fill; FILL_BASE = { i: L.fill, c: fill.diffuse.clone() }; fill.specular = Color3.Black();
  const rim = new B.DirectionalLight('rim', new Vector3(...L.rimDir).normalize(), scene); RIM = rim;
  rim.intensity = L.rim; rim.diffuse = Color3.FromHexString(L.rimColor); rim.specular = Color3.FromHexString(L.rimColor);
  // practical lights: preset ones sit relative to the first character; script "lights" are absolute
  const c0 = Object.values(script.characters || {})[0]?.position || [0, 0, 0];
  const mkPoint = (pos, l, i) => {
    const pl = l.dir ? new B.SpotLight('practical' + i, new Vector3(...pos), new Vector3(...l.dir).normalize(), l.angle ?? 0.9, l.exponent ?? 12, scene) : new B.PointLight('practical' + i, new Vector3(...pos), scene);   // "dir": a spot light; "parent": a prop's id, the light then moves with it
    if (l.parent) LIGHT_KIDS.push([pl, l.parent]);
    pl.diffuse = Color3.FromHexString(l.color); pl.specular = pl.diffuse.scale(0.5); pl.intensity = l.intensity; pl.range = l.range || 12;
    if (l.show || l.flicker || l.keys) LAMPS.push({ pl, show: l.show ? (Array.isArray(l.show[0]) ? l.show : [l.show]).map(r => r.map(parseT)) : null, base: l.intensity, flicker: l.flicker || 0, ph: LAMPS.length * 2.3, keys: l.keys?.map(k => [parseT(k[0]), k[1]]) });   // "show": [t0, t1] (or a list), "flicker": 0-1 (fire), "keys": [[t, intensity], ...]
  };
  (L.practical || []).forEach((l, i) => mkPoint(l.offset.map((v, k) => v + (c0[k] || 0)), l, i));
  (script.lights || []).forEach((l, i) => mkPoint(l.pos, l, 'x' + i));
  GLOW = null; if (L.glow && !OFF.includes('glow')) { const gl = GLOW = new B.GlowLayer('glow', scene, { mainTextureSamples: 2 }); gl.intensity = L.glow; gl.addExcludedMesh(sky); for (const k in pano) gl.addExcludedMesh(pano[k]);
    gl.customEmissiveColorSelector = (mesh, sub, mat, out) => { const e = mat?.emissiveColor; if (mat?.noGlow || !e) out.set(0, 0, 0, 1); else { const k = mat.glowK ?? 1; out.set(e.r * k, e.g * k, e.b * k, mat.alpha); } };   // vertex-coloured models have a white base: their self-light is not a lamp
    }
  MOTES = [];
  if (L.particles?.count) {
    const pc = L.particles, mm = new B.StandardMaterial('mote', scene);
    mm.emissiveColor = Color3.FromHexString(pc.color); mm.disableLighting = true; mm.fogEnabled = false;
    const base = B.MeshBuilder.CreateSphere('mote', { diameter: pc.size * 2, segments: 6 }, scene); base.material = mm;
    for (let i = 0; i < pc.count; i++) {
      const inst = i ? base.createInstance('mote' + i) : base;
      MOTES.push({ m: inst, x: (rand(i * 3) - 0.5) * pc.area[0] + c0[0], y: 0.5 + rand(i * 3 + 1) * pc.area[1], z: (rand(i * 3 + 2) - 0.5) * pc.area[2] + c0[2], ph: rand(i + 99) * 6.28 });
    }
  }

  const ground = B.MeshBuilder.CreateGround('ground', { width: 512, height: 512 }, scene);
  const gm = new B.StandardMaterial('groundMat', scene);
  gm.diffuseColor = Color3.FromHexString(env.ground); // plain, no stud texture
  gm.specularColor = new Color3(1, 1, 1).scale(0.5 * (S_.propSpecular ?? 0.1));
  ground.material = gm; ground.receiveShadows = true; ground.position.y = env.groundY ?? 0;   // "environment": { "groundY": -0.15 } drops it under sets whose own floor top is at 0 (else the two flicker)

  // props: box (default), wedge (Roblox WedgePart: tall at the back -z, slope down to the front +z), cylinder or sphere; optional id, show [t0, t1], keys [{t, pos, rotY, ease}],
  // fall {t, spin}, glow colour, alpha (glass), noShadow
  PROPS = [];
  const matCache = {};
  for (const [i, p0] of (script.props || []).entries()) {
    const p = { ...p0, size: p0.size || [1, 1, 1] };
    // anti z-fighting: every box grows by a tiny, different amount, so faces two props share are never exactly coplanar
    const eps = 0.003 * (1 + (i * 7) % 5), gs = p.size.map(v => v + eps);
    const sh = p.shape || 'box';
    let m;
    if (p.model) { // "model": GLB url (built like an accessory), origin and axes as in the file, times "scale"
      const A = await loadAccessory(p.model), sc = p.scale ?? 1;
      m = new B.TransformNode('prop' + i, scene); m.metadata = { file: p.model.split('/').pop() };
      A.prims.forEach((pr, k) => {
        if (pr.x) { // meshkit model: shared materials, vertex colours, "instances": [[x, y, z, rotY, scale], ...]
          const mm = kitMesh('prop' + i + '.' + k, pr, pr.P.map(v => v * sc), pr.N, scene, false); mm.material = kitMaterial(pr); mm.parent = m; mm.receiveShadows = !pr.x.unlit;
          if (p.instances) { const f = new Float32Array(p.instances.length * 16); p.instances.forEach((q, n) => B.Matrix.Compose(new Vector3(q[4] ?? 1, q[5] ?? q[4] ?? 1, q[4] ?? 1), Quaternion.RotationAxis(B.Axis.Y, q[3] || 0), new Vector3(q[0], q[1], q[2])).copyToArray(f, n * 16)); mm.thinInstanceSetBuffer('matrix', f, 16, true); mm.alwaysSelectAsActiveMesh = true; }
          if (!p.noShadow && !pr.blend && !pr.x.noShadow) shadow.addShadowCaster(mm); if (GLOW && ((pr.x.unlit && !pr.x.glow) || pr.blend && !pr.x.glow)) GLOW.addExcludedMesh(mm); return;
        }
        const mm = new B.Mesh('prop' + i + '.' + k, scene), vd = new B.VertexData(), P = pr.P.map(v => v * sc);
        vd.positions = P; const ix = Array.from(pr.I || Array(P.length / 3).keys()); for (let i = 0; i < ix.length; i += 3) { const q = ix[i + 1]; ix[i + 1] = ix[i + 2]; ix[i + 2] = q; } vd.indices = ix; /* Babylon culls the other way round from glTF */ if (pr.UV) vd.uvs = pr.UV;
        if (pr.N) vd.normals = pr.N; else { const nn = []; B.VertexData.ComputeNormals(P, vd.indices, nn); vd.normals = nn; }
        vd.applyToMesh(mm);
        const mt = new B.StandardMaterial('propModel' + i + '.' + k, scene);
        if (pr.img) { mt.diffuseTexture = new B.Texture(pr.img, scene, false, false); mt.diffuseTexture.anisotropicFilteringLevel = 8; }
        else if (pr.color) mt.diffuseColor = new Color3(...pr.color.slice(0, 3));
        if (p.glow) { mt.emissiveTexture = mt.diffuseTexture; mt.emissiveColor = pr.img ? Color3.Black() : mt.diffuseColor.clone(); mt.disableLighting = true; }   // "glow": true on a model: it shines in its own colours (tree lights, a star)
        const sp = p.specular ?? 0.06; mt.specularColor = new Color3(sp, sp, sp); mt.specularPower = 24; mt.backFaceCulling = !pr.doubleSided;
        mm.material = mt; mm.parent = m; mm.receiveShadows = true; if (!p.noShadow) shadow.addShadowCaster(mm);
      });
    } else if (p.decal) { // "decal": RGBA texture url on a plane of size [w, h] facing +z (turn it with rotY); "normal": optional normal map
      m = B.MeshBuilder.CreatePlane('prop' + i, { width: p.size[0], height: p.size[1], sideOrientation: B.Mesh.FRONTSIDE }, scene);
      const mt = new B.StandardMaterial('propDecal' + i, scene), tx = new B.Texture(p.decal, scene, false, true, B.Texture.TRILINEAR_SAMPLINGMODE);
      tx.hasAlpha = true; tx.anisotropicFilteringLevel = 8; mt.diffuseTexture = tx; mt.useAlphaFromDiffuseTexture = true;
      if (p.unlit && !p.billboard) tx.uScale = -1;   // pictures and letters that don't turn to the camera came out mirrored
      if (p.normal) { mt.bumpTexture = new B.Texture(p.normal, scene, false, true); mt.bumpTexture.level = p.bump ?? 1; }
      mt.specularColor = new Color3(0.03, 0.03, 0.03); mt.zOffset = p.zOffset ?? -2; m.material = mt; m.receiveShadows = true;
      if (p.unlit) { mt.emissiveTexture = tx; mt.disableLighting = true; mt.diffuseColor = Color3.Black(); m.receiveShadows = false; if (GLOW) GLOW.addExcludedMesh(m); }   // "unlit": true: drawn at its own colours (hearts, sparkles, a TV picture)
      if (p.add) { mt.alphaMode = B.Engine.ALPHA_ADD; mt.disableDepthWrite = true; mt.fogEnabled = false; }   // "add": light added to the picture (a lamp's flare); "fade": [[t, 0..n], ...] its strength, "grow": [[t, size], ...]
      if (p.billboard) m.billboardMode = B.Mesh.BILLBOARDMODE_ALL;   // "billboard": true: always faces the camera
    }
    if (p.model || p.decal) {
      if (p.rotZ) m.rotation.z = p.rotZ; if (p.rotX) m.rotation.x = p.rotX;
      const keys = p.keys ? [{ t: -1e9, pos: p.pos, rotY: p.rotY || 0, rotX: p.rotX || 0, rotZ: p.rotZ || 0 }, ...p.keys.map(k => ({ ...k, t: parseT(k.t) }))] : null;
      if (keys) for (let k = 1; k < keys.length; k++) { if (keys[k].scl) keys[0].scl ??= [1, 1, 1]; } if (keys) for (let k = 1; k < keys.length; k++) for (const f of ['pos', 'rotY', 'rotX', 'rotZ', 'scl']) keys[k][f] ??= keys[k - 1][f];
      PROPS.push({ ...p, m, keys, rotKeys: !!keys, noCollide: true, shows: Array.isArray(p.show?.[0]) ? p.show.map(w => w.map(parseT)) : null, show: p.show && !Array.isArray(p.show[0]) ? p.show.map(parseT) : null, fall: null });
      continue;
    }
    if (sh === 'curtain') {
      const c = curtainMesh('prop' + i, p, scene); c.m.setEnabled(false); if (GLOW) GLOW.addExcludedMesh(c.m);
      PROPS.push({ ...p, m: c.m, cloth: c, noCollide: true, show: p.show ? p.show.map(parseT) : null, keys: null, fall: null }); continue;
    }
    m = sh === 'cylinder' ? B.MeshBuilder.CreateCylinder('prop' + i, { diameter: p.size[0], height: p.size[1], tessellation: 28 }, scene)
      : sh === 'sphere' ? B.MeshBuilder.CreateSphere('prop' + i, { diameterX: p.size[0], diameterY: p.size[1], diameterZ: p.size[2], segments: p.image ? 32 : 16 }, scene)
      : sh === 'paper' ? paperMesh('prop' + i, p.size, p.curl || [0.1, 0.05, 0.1], scene)
      : sh === 'wedge' ? wedgeMesh('prop' + i, gs, scene)
      : B.MeshBuilder.CreateBox('prop' + i, { width: gs[0], height: gs[1], depth: gs[2], ...(p.image ? { faceUV: [0, 1, 2, 3, 4, 5].map(k => k === 4 ? new B.Vector4(0, 0, 1, 1) : new B.Vector4(0.002, 0.002, 0.004, 0.004)) } : {}) }, scene);
    // "image": a PNG drawn on the box's top face (+y): paper, book pages, screens; the other faces take its corner pixel
    const mk = [p.color, p.glow, p.alpha, p.flat, p.image, sh === 'paper'].join('|');
    let pm = matCache[mk];
    if (!pm) {
      pm = matCache[mk] = new B.StandardMaterial('propMat' + i, scene); pm.diffuseColor = Color3.FromHexString(p.color || '#A3A2A5');
      const psp = S_.propSpecular ?? 0.1; pm.specularColor = new Color3(psp, psp, psp);   // script "propSpecular": 0 = matte props (no plastic shine)
      if (p.glow) { pm.emissiveColor = Color3.FromHexString(p.glow); pm.disableLighting = true; pm.diffuseColor = Color3.Black(); }
      if (p.flat) { pm.emissiveColor = Color3.FromHexString(p.color || '#A3A2A5'); pm.disableLighting = true; pm.diffuseColor = Color3.Black(); } // evenly lit, no bloom (ceilings)
      if (p.alpha !== undefined) { pm.alpha = p.alpha; pm.specularColor = new Color3(0.9, 0.9, 0.9); pm.specularPower = 64; }
      if (p.image) { const tx = new B.Texture(p.image, scene, false, false); tx.anisotropicFilteringLevel = 8; pm.diffuseTexture = tx; pm.diffuseColor = Color3.White(); pm.specularColor = new Color3(0.04, 0.04, 0.04); }
      if (sh === 'paper') { pm.backFaceCulling = false; pm.twoSidedLighting = true; }
    }
    m.material = pm; m.receiveShadows = !p.glow && !p.flat; if (p.flat && GLOW) GLOW.addExcludedMesh(m);
    if (!p.glow && !p.noShadow && p.alpha === undefined) shadow.addShadowCaster(m);
    if (p.rotZ) m.rotation.z = p.rotZ; if (p.rotX) m.rotation.x = p.rotX;
    const ball = sh === 'sphere' && !!p.image;   // a textured ball: its keys may turn it on every axis (it rolls)
    const keys = p.keys ? [{ t: -1e9, pos: p.pos, rotY: p.rotY || 0, rotX: p.rotX || 0, rotZ: p.rotZ || 0 }, ...p.keys.map(k => ({ ...k, t: parseT(k.t) }))] : null;
    if (keys) for (let k = 1; k < keys.length; k++) for (const f of ['pos', 'rotY', 'rotX', 'rotZ']) keys[k][f] ??= keys[k - 1][f];
    PROPS.push({ ...p, m, keys, rotKeys: ball && !!keys, show: p.show ? p.show.map(parseT) : null, fall: p.fall ? { ...p.fall, t: parseT(p.fall.t) } : null });
  }
  // "water": true props: an animated wave surface on top (crests lighter, glossy), the box below darkened as depth;
  // characters and "wake": true props floating in it get expanding ripple rings
  WATERS = [];
  for (const p of PROPS.filter(q => q.water)) {
    const top = p.pos[1] + p.size[1] / 2 + 0.02, n = Math.min(160, Math.max(24, Math.round(Math.max(p.size[0], p.size[2]) * 1.2)));
    const g = B.MeshBuilder.CreateGround('water' + PROPS.indexOf(p), { width: p.size[0], height: p.size[2], subdivisions: n, updatable: true }, scene);
    g.position.set(p.pos[0], top, p.pos[2]); g.rotation.y = p.rotY || 0;
    const wm = new B.StandardMaterial('waterMat' + PROPS.indexOf(p), scene), base = Color3.FromHexString(p.color || '#2C7FB8');
    wm.diffuseColor = Color3.White(); wm.specularColor = new Color3(0.55, 0.55, 0.5); wm.specularPower = 120; wm.alpha = p.alpha ?? 0.9; wm.backFaceCulling = false;
    g.material = wm; g.receiveShadows = true; g.hasVertexAlpha = false; g.useVertexColors = true;
    p.m.material = p.m.material.clone('waterDeep' + PROPS.indexOf(p)); p.m.material.diffuseColor = base.scale(0.45); p.m.material.alpha = 1; p.pos = [p.pos[0], p.pos[1] - 0.22, p.pos[2]];
    const P0 = Float32Array.from(g.getVerticesData(B.VertexBuffer.PositionKind)), cols = new Float32Array(P0.length / 3 * 4);
    WATERS.push({ p, g, P0, cols, top, base, light: Color3.Lerp(base, Color3.White(), 0.55), rings: [] });
  }
  RIPPLE_INIT = () => { for (const w of WATERS) {
    const srcs = [...Object.keys(chars).map(id => ({ char: id })), ...PROPS.filter(q => q.wake).map(q => ({ prop: q }))];
    const rm = new B.StandardMaterial('ringMat', scene); rm.emissiveColor = new Color3(0.95, 0.98, 1); rm.disableLighting = true; rm.alpha = 0.6;
    for (const src of srcs) for (let k = 0; k < 3; k++) {
      const r = B.MeshBuilder.CreateTorus('ripple', { diameter: 2, thickness: 0.09, tessellation: 40 }, scene);
      r.material = rm.clone('ringMat'); r.setEnabled(false); r.isPickable = false; w.rings.push({ ...src, k, m: r });
    }
  } };
  FLOORS = PROPS.filter(p => p.floor && !p.keys && !p.fall);
  // "parent": another prop's id; pos/rot are then relative to it (build a car from parts and move only the body)
  for (const p of PROPS) if (p.parent) {
    const par = PROPS.find(q => q.id === p.parent); if (!par) throw new Error('no parent prop ' + p.parent);
    p.m.parent = par.m; p.m.position.set(...p.pos); p.m.rotation.y = p.rotY || 0; p._placed = true; p.child = true;
  }

  for (const [pl, id] of LIGHT_KIDS) pl.parent = PROPS.find(q => q.id === id).m;

  const faceTex = new B.Texture(faceUrl, scene, false, true, B.Texture.TRILINEAR_SAMPLINGMODE);
  await new Promise(r => faceTex.isReady() ? r() : faceTex.onLoadObservable.addOnce(r));
  faceTex.hasAlpha = true; faceTex.wrapU = faceTex.wrapV = B.Texture.CLAMP_ADDRESSMODE; faceTex.anisotropicFilteringLevel = 8;
  ACTIONS = (script.actions || []).map(a => ({ ...a, start: parseT(a.start), end: parseT(a.end) }));
  const main = script.mainCharacter ?? Object.keys(script.characters || {})[0], files = new Set();
  for (const [id, cfg] of Object.entries(script.characters || {}))
    for (const a of cfg.accessories ?? (id === main ? ['scarf'] : [])) { const f = typeof a === 'string' ? ACCESSORIES[a]?.file : (a.file || ACCESSORIES[a.preset]?.file); if (f) files.add(f); }
  for (const f of files) { try { await loadAccessory(f); } catch (e) { console.error('accessory ' + f + ': ' + e.message); } }
  { const tasks = [['__talk', script.talkFace === false ? null : (script.talkFace || '/assets/faces/talk.png')],
      ...Object.entries(script.characters || {}).filter(([, c]) => c.talkFace).map(([id, c]) => ['__talk_' + id, c.talkFace])];
    for (const [name, url] of tasks) { if (!url || !(await fetch(url, { method: 'HEAD' })).ok) continue;
      const tx = new B.Texture(url, scene, false, true, B.Texture.TRILINEAR_SAMPLINGMODE); await new Promise(r => tx.isReady() ? r() : tx.onLoadObservable.addOnce(r));
      tx.hasAlpha = true; tx.wrapU = tx.wrapV = B.Texture.CLAMP_ADDRESSMODE; tx.anisotropicFilteringLevel = 8; FACES[name] = tx; } }
  for (const name of new Set([...ACTIONS.filter(a => a.face).map(a => a.face), ...Object.values(script.characters || {}).map(c => c.face).filter(Boolean)])) { // assets/faces/<name>.png, else the default face
    const url = (script.faces || {})[name] || `/assets/faces/${name}.png`;
    if (!(await fetch(url, { method: 'HEAD' })).ok) continue;
    const tx = new B.Texture(url, scene, false, true, B.Texture.TRILINEAR_SAMPLINGMODE);
    await new Promise(r => tx.isReady() ? r() : tx.onLoadObservable.addOnce(r));
    tx.hasAlpha = true; tx.wrapU = tx.wrapV = B.Texture.CLAMP_ADDRESSMODE; tx.anisotropicFilteringLevel = 8; FACES[name] = tx;
  }
  for (const [id, cfg] of Object.entries(script.characters || {})) if (outfitOf(id, cfg)) { const u = OUTFITS[outfitOf(id, cfg)] || outfitOf(id, cfg); try { await loadOutfit(u); } catch (e) { console.error('outfit ' + u + ': ' + e.message); } }
  if (ACTIONS.some(a => a.keys?.some(k => k.eyeX || k.eyeY || k.mouthX || k.mouthY || k.pupilX || k.pupilY))) { await cutFace(faceTex, faceUrl); for (const n in FACES) if (!n.startsWith('__') && !LAYERS.has(FACES[n])) await cutFace(FACES[n], (script.faces || {})[n] || `/assets/faces/${n}.png`);
    if (ACTIONS.some(a => a.keys?.some(k => k.pupilX || k.pupilY))) { const rig = await (await fetch('/assets/faces/rig/rig.json')).json(); for (const n in rig) if (FACES[n]) await loadPupils(FACES[n], n, rig[n].half); } }
  for (const [id, cfg] of Object.entries(script.characters || {})) chars[id] = new Character(id, cfg, scene, faceTex, shadow);
  RIPPLE_INIT();

  camera = new B.FreeCamera('cam', new Vector3(0, 4.5, 9), scene);
  camera.minZ = 0.3; camera.maxZ = 1000; // near plane 0.3 keeps depth precise enough for the anti z-fighting offsets camera.fovMode = B.Camera.FOVMODE_VERTICAL_FIXED;

  // post: MSAA, ACES, colour grade, bloom, vignette, depth of field, grain; SSAO for contact shading
  const pipe = new B.DefaultRenderingPipeline('pipe', true, scene, [camera]);
  pipe.samples = script.draft ? 1 : 4; pipe.fxaaEnabled = !(script.off || []).includes('fxaa');
  pipe.imageProcessingEnabled = true;
  const ip = pipe.imageProcessing;
  ip.toneMappingEnabled = true; ip.toneMappingType = B.ImageProcessingConfiguration.TONEMAPPING_ACES;
  ip.exposure = L.exposure; ip.contrast = L.contrast;
  if (L.grade) {
    ip.colorCurvesEnabled = true;
    const cc = new B.ColorCurves();
    Object.assign(cc, L.grade);
    ip.colorCurves = cc;
  }
  if (L.vignette) {
    ip.vignetteEnabled = true; ip.vignetteWeight = L.vignette; ip.vignetteStretch = 0.4;
    ip.vignetteColor = new Color4(0, 0, 0, 0); ip.vignetteCameraFov = 0.6;
  }
  if (L.bloom && !(script.off || []).includes('bloom')) { pipe.bloomEnabled = true; pipe.bloomThreshold = L.bloom.threshold; pipe.bloomWeight = L.bloom.weight; pipe.bloomKernel = 64; pipe.bloomScale = 0.5; }
  if (L.grain) { pipe.grainEnabled = true; pipe.grain.intensity = L.grain; pipe.grain.animated = false; }
  if ((L.dof || (script.shots || []).some(s => s.dof)) && !script.draft) {
    pipe.depthOfFieldEnabled = true; pipe.depthOfFieldBlurLevel = B.DepthOfFieldEffectBlurLevel.Medium;
    pipe.depthOfFieldBlurLevel = B.DepthOfFieldEffectBlurLevel.High; const D0 = L.dof || { fStop: 64, focalLength: 50 }; DOF_BASE = D0;
    pipe.depthOfField.fStop = D0.fStop; pipe.depthOfField.focalLength = D0.focalLength;
  }
  PIPE = pipe;
  if (!script.draft && B.SSAO2RenderingPipeline.IsSupported) {
    const ssao = new B.SSAO2RenderingPipeline('ssao', scene, { ssaoRatio: 0.5, blurRatio: script.pbr ? 0.5 : 1 }, [camera]);
    ssao.radius = 1.2; ssao.totalStrength = L.ao; ssao.samples = 16; ssao.expensiveBlur = true; ssao.maxZ = 60; if (script.pbr) { ssao.samples = 10; ssao.bilateralSamples = 8; }   // the packed maps already hold the small hollows
  }

  ACTIONS = (script.actions || []).map(a => ({ ...a, start: parseT(a.start), end: parseT(a.end) }));
  buildMoves();
  for (const m of scene.materials) m.maxSimultaneousLights = 8;
  SHADOW = shadow;
  SUB = CAPTION_STYLES[script.captionStyle || 'gneef'];
  LABELS = (script.labels || []).map(l => ({ ...l, start: parseT(l.start), end: parseT(l.end) }));
  SHOTS = (script.camera && !script.shots) ? null : planShots(script, timeline);
  SPACE = null;
  { const sp = SHOTS?.find(x => x.space)?.space; // load the space picture now, so it's there on any frame
    if (sp) { const m = B.MeshBuilder.CreatePlane('spaceBg', { width: 1, height: 1 }, scene), mt = new B.StandardMaterial('spaceMat', scene);
      mt.diffuseTexture = new B.Texture(sp.image, scene); mt.emissiveTexture = mt.diffuseTexture; mt.disableLighting = true; mt.fogEnabled = false;
      mt.backFaceCulling = false; m.material = mt; if (GLOW) GLOW.addExcludedMesh(m); m.setEnabled(false); SPACE = { m, url: sp.image };
      await new Promise(r => mt.diffuseTexture.isReady() ? r() : mt.diffuseTexture.onLoadObservable.addOnce(r)); } }
  if (SHOTS && script.autoFrame !== false) autoFrame();
  outCanvas = document.createElement('canvas'); outCanvas.width = W; outCanvas.height = H;
  out2d = outCanvas.getContext('2d');
  makeBits(script.bits, shadow);   // crumbs, glass, sparks and smoke
  if (script.pbr) { // real materials under an image-based light (src/pbr.js)
    for (const u of new Set([script.pbr.env, ...(script.shots || []).map(s => s.light?.pbr?.env)].filter(Boolean))) { ENVS[u] = B.CubeTexture.CreateFromPrefilteredData(u, scene); ENVS[u].rotationY = script.pbr.envRotation || 0; }
    await toPBR(scene, script.pbr, chars); pbrLights(scene, script.pbr, { sun, hemi, fill, rim, shadow, pipe });
    DIM = { env: scene.environmentIntensity, key: sun.intensity, sky: [...Object.values(pano).map(m => m.material.emissiveTexture).map(x => [x, x.level])], fog: scene.fogColor.clone(), vig: pipe.imageProcessing.vignetteWeight, lamp: scene.materials.filter(m => m.disableLighting && m.kitName?.startsWith('lamp')).map(m => [m, m.emissiveColor.clone()]) };
    for (const p of PROPS) if (!p.keys && !p.bake && !p.fall && !p.parent && !p.id && !p.fade && !p.dent) { p.m.position.set(...p.pos); p.m.rotation.y = p.rotY || 0; p._placed = true; for (const m of p.m.getChildMeshes(false)) { m.computeWorldMatrix(true); m.freezeWorldMatrix(); } }   // the set never moves: no matrix work
    const cast = shadow.getShadowMap().renderList; shadow.getShadowMap().renderList = cast.filter(m => !/^(street_backdrop|street_ground)/.test(m.parent?.metadata?.file || ''));   // only what can throw a shadow into the picture
    shadow.getShadowMap().getCustomRenderList = (layer, list) => { // and of those, only the ones inside the shadow box of this frame
      const c = LAST_CAM?.target, d = sun.direction; if (!c || !list) return list;
      return list.filter(m => { const b = m.getBoundingInfo().boundingSphere, q = b.centerWorld, x = q.x - c[0], y = q.y - c[1], z = q.z - c[2], a = (x * d.x + y * d.y + z * d.z) / d.lengthSquared(), off = Math.hypot(x - a * d.x, y - a * d.y, z - a * d.z); return m.hasThinInstances || m.name.startsWith('bits') || off - b.radiusWorld < sun.orthoRight * 1.45; });
    };
  }
  await scene.whenReadyAsync();
}

function propState(p, t) {
  let pos = p.pos, rotY = p.rotY || 0, rx = 0, rz = 0;
  if (p.keys) { const s = samplePath(p.keys, t, ['pos', 'rotY', 'rotX', 'rotZ', 'scl']); pos = s.pos; if (s.scl && !p.pop) p.m.scaling.set(...s.scl);   // key "scl": [x, y, z] stretches a model prop
    rotY = s.rotY; if (p.rotKeys) { rx = s.rotX - (p.rotX || 0); rz = s.rotZ - (p.rotZ || 0); } }
  if (p.fall && t > p.fall.t) {
    const d = t - p.fall.t, g = p.fall.g ?? 30, sp = p.fall.spin ?? 1.5;
    pos = [pos[0] + (p.fall.dx || 0) * d, pos[1] - 0.5 * g * d * d, pos[2] + (p.fall.dz || 0) * d]; rx = sp * d; rz = sp * 0.6 * d;
  }
  return { pos, rotY, rx, rz };
}
// "carry": { char, joint ("lsh"|"rsh"), grip: [joint-local point], phases: [{ from, at: [offset, joint frame], pitch, yaw,
// off: [offset in the hand's pitched frame], local: [offset in the prop's frame] }], release } - the prop is fixed to the hand
// (switch phases only at a cut), and from "release" stays exactly where the hand left it. Never moved or turned on its own.
function handFrame(c) {
  const j = chars[c.char].j[c.joint || 'lsh'], chain = []; for (let q = j; q; q = q.parent) chain.unshift(q);
  chain.forEach(q => q.computeWorldMatrix(true));
  const wm = j.getWorldMatrix(), qj = new Quaternion(); wm.decompose(undefined, qj);
  return { qj, grip: Vector3.TransformCoordinates(new Vector3(...(c.grip || [0, -1.7, 0])), wm) };
}
const rotV = (v, r) => (v instanceof Vector3 ? v : new Vector3(...(v || [0, 0, 0]))).rotateByQuaternionToRef(r, new Vector3());
function carriedPose(p, t) {
  const c = p.carry; let ph = c.phases[0]; for (const f of c.phases) if (t >= parseT(f.from)) ph = f;
  const { qj, grip } = handFrame(c);
  let q, pos;
  if (ph._L) { q = qj.multiply(ph._L.q); pos = grip.add(rotV(ph._L.off, qj)); }   // "rest" phase: solved so it lands on its rest pose at release
  else {
    const qf = qj.multiply(Quaternion.RotationAxis(B.Axis.X, ph.pitch || 0));
    q = qf.multiply(Quaternion.RotationAxis(B.Axis.Y, ph.yaw || 0)).multiply(Quaternion.RotationAxis(B.Axis.Z, ph.roll || 0));
    pos = grip.add(rotV(ph.at, qj)).add(rotV(ph.off, qf));
  }
  return { pos: pos.add(rotV(p.carryLocal, q)), q };
}
// "throw": { t0, t1, from: [x, y, z], h, spin: [x, y, z] (rad turned in flight), pivot: [x, y, z], bounce } - tossed from
// "from" at t0 in an arc (peak h above the straight line), turning rigidly about "pivot" (give every part of a multi-part
// prop the same throw), landing on its own pos / rotation at t1 with a small bounce
function placeThrown(p, t) {
  const th = p.throw, t0 = parseT(th.t0), t1 = parseT(th.t1), u = Math.min(1, Math.max(0, (t - t0) / (t1 - t0)));
  const pv = new Vector3(...(th.pivot || p.pos)), fr = new Vector3(...th.from);
  const c = Vector3.Lerp(fr, pv, u); c.y += 4 * (th.h ?? 2) * u * (1 - u);
  const db = t - t1; if (db > 0 && db < 0.4) c.y += (th.bounce ?? 0.12) * Math.abs(Math.sin(db / 0.4 * 2 * PI)) * (1 - db / 0.4);   // two small hops as it lands
  const sp = th.spin || [0, 0, 0], ur = smooth(Math.min(1, u / 0.8)) * 0.5 + Math.min(1, u / 0.8) * 0.5;   // spin done just before touchdown: lands flat
  const R = Quaternion.FromEulerAngles(sp[0] * (ur - 1), sp[1] * (ur - 1), sp[2] * (ur - 1));
  const rest = Quaternion.FromEulerAngles(p.rotX || 0, p.rotY || 0, p.rotZ || 0);
  const off = new Vector3(...p.pos).subtract(new Vector3(...(th.pivot || p.pos))).rotateByQuaternionToRef(R, new Vector3());
  p.m.position.copyFrom(c.add(off)); p.m.rotationQuaternion = R.multiply(rest);
}
function placeCarried(p, t) {
  const c = p.carry, rel = c.release !== undefined ? parseT(c.release) : Infinity;
  for (const ph of c.phases) if (ph.rest && !ph._L) { // phase "rest": [x, y, z], "yaw": fixed to the hand so that at "release" it sits exactly there, flat
    charState(c.char, rel); const { qj, grip } = handFrame(c), qi = Quaternion.Inverse(qj);
    ph._L = { q: qi.multiply(Quaternion.RotationAxis(B.Axis.Y, ph.yaw || 0)), off: rotV(new Vector3(...ph.rest).subtract(grip), qi) };
    charState(c.char, t);
  }
  let r;
  if (t >= rel) { // frozen where the hand let go
    if (!p._rel) { charState(c.char, rel); p._rel = carriedPose(p, rel); charState(c.char, t); }
    r = p._rel;
  } else r = carriedPose(p, t);
  p.m.position.copyFrom(r.pos); p.m.rotationQuaternion = r.q;
}
// "bake": { t0, fps, v: [x, y, z, qx, qy, qz, qw, ...] }: a recorded motion (a physics simulation, one row of 7 per frame); holds its first / last row outside it
function placeBaked(p, t) {
  const b = p.bake, n = b.v.length / 7, f = Math.min(n - 1, Math.max(0, (t - parseT(b.t0)) * b.fps)), i = Math.min(n - 1, Math.floor(f + 1e-4)), j = Math.min(n - 1, i + 1), u = Math.max(0, f - i), v = b.v;
  p.m.position.set(...[0, 1, 2].map(k => lerp(v[i * 7 + k], v[j * 7 + k], u)));
  const q = (r) => new Quaternion(v[r * 7 + 3], v[r * 7 + 4], v[r * 7 + 5], v[r * 7 + 6]); p.m.rotationQuaternion = Quaternion.Slerp(q(i), q(j), u);
}
function headAt(id, t) { // world position of a character's head at t (leaves the pose at t)
  charState(id, t); const n = chars[id].j.neck, chain = []; for (let q = n; q; q = q.parent) chain.unshift(q);
  chain.forEach(q => q.computeWorldMatrix(true)); return n.getAbsolutePosition().clone();
}
function charPos(id, t) {
  const cfg = chars[id].cfg;
  let x = cfg.position?.[0] || 0, y = cfg.position?.[1] || 0, z = cfg.position?.[2] || 0, yaw = cfg.rotationY || 0;
  const path = MOVES[id];
  if (path?.length) {
    const s = samplePath(path, t, ['pos'], quadIO); x = s.pos[0]; y = s.pos[1]; z = s.pos[2];
  }
  if (YAWS[id]) yaw = samplePath(YAWS[id], t, ['yaw'], quadIO).yaw;
  return { x, y: y + floorLift(x, y, z), z, yaw };
}
// moves: [{char, t, pos: [x, z] or [x, y, z], yaw, ease: io|linear|in|out|step}]
let MOVES = {};
function buildMoves() {
  MOVES = {}; YAWS = {}; for (const k in WALK_D) delete WALK_D[k];
  for (const id in chars) {
    const cfg = chars[id].cfg;
    let last = [cfg.position?.[0] || 0, cfg.position?.[1] || 0, cfg.position?.[2] || 0], lastYaw = cfg.rotationY || 0;
    const ms = (S_.moves || []).filter(m => m.char === id).map(m => ({ ...m, t: parseT(m.t) })).sort((a, b) => a.t - b.t);
    if (!ms.length) continue;
    MOVES[id] = [{ t: -1e9, pos: last, yaw: lastYaw }, ...ms.map(m => {
      const pos = m.pos ? (m.pos.length === 3 ? m.pos : [m.pos[0], last[1], m.pos[1]]) : last;
      last = pos; lastYaw = m.yaw ?? lastYaw;
      return { t: m.t, pos, yaw: lastYaw, ease: m.ease };
    })];
    // turning, as in the reference: a character walking somewhere first turns to face the way it goes (a quick eased
    // turn, ~0.35 s, the shorter way round), walks, then turns to its "yaw" at the end; a standing turn takes ~0.4 s and
    // ends at the move's time. "turn": seconds per move to change it; "faceDir": false keeps the old slow blend.
    const keys = [{ t: -1e9, yaw: cfg.rotationY || 0 }], P = MOVES[id], wrap = (a, ref) => ref + Math.atan2(Math.sin(a - ref), Math.cos(a - ref));
    let cur = cfg.rotationY || 0;
    for (let k = 1; k < P.length; k++) {
      const a = P[k - 1], b = P[k], m = ms[k - 1], T = m.turn ?? 0.35, t0 = Math.max(a.t, b.t - 30);
      const dx = b.pos[0] - a.pos[0], dz = b.pos[2] - a.pos[2], far = a.t > -1e8 && Math.hypot(dx, dz) > 0.6 && b.ease !== 'step';
      if (b.ease === 'step') { cur = m.yaw ?? cur; keys.push({ t: b.t - 1e-3, yaw: keys[keys.length - 1].yaw }, { t: b.t, yaw: cur, ease: 'step' }); continue; }
      if (m.faceDir === false) { cur = m.yaw ?? cur; keys.push({ t: b.t, yaw: cur }); continue; }
      if (far) {
        const dir = wrap(Math.atan2(dx, dz), cur), d = Math.min(T, (b.t - t0) * 0.4);
        keys.push({ t: t0, yaw: cur }, { t: t0 + d, yaw: dir }); cur = dir;
        if (m.yaw !== undefined) { const end = wrap(m.yaw, cur); keys.push({ t: b.t, yaw: cur }, { t: b.t + (m.turn ?? 0.4), yaw: end }); cur = end; }
      } else if (m.yaw !== undefined) { const end = wrap(m.yaw, cur), d = Math.min(m.turn ?? 0.4, b.t - t0); keys.push({ t: b.t - d, yaw: cur }, { t: b.t, yaw: end }); cur = end; }
    }
    keys.sort((p, q) => p.t - q.t); YAWS[id] = keys;
  }
}
let YAWS = {};
// "floor": true props (roads, porches, room floors): characters standing on one are lifted onto its top
let FLOORS = [];
function floorLift(x, y, z) {
  let lift = 0;
  for (const f of FLOORS) {
    if (f.size[1] < 0.15) continue; // rugs and mats: walk over them at the same height
    const top = f.pos[1] + f.size[1] / 2;
    if (Math.abs(x - f.pos[0]) <= f.size[0] / 2 && Math.abs(z - f.pos[2]) <= f.size[2] / 2 && top > y && top - y < 0.7) lift = Math.max(lift, top - y);
  }
  return lift;
}
// Roblox-style walk with the feet planted: the cycle advances with the distance walked (not time), so a slow walk
// takes slow steps and the feet don't slide. Legs swing ±0.55 rad, arms ±0.4 opposite; the leg that swings forward
// is lifted (0.32 up, 0.18 forward at mid-swing) and set back down; the body stays at the same height.
const WALK_AMP = 0.55;
// character "walk": { phase (turns, its own first step), bob, hips, roll, heel }: a fuller walk. The limbs swing in quad in-out from one end to the other, the body dips as the feet are apart and rises over
// the standing leg, hips and shoulders turn against each other, the weight goes over the standing foot, the head stays level
const quadSwing = (ph) => { const u = ((ph / PI + 0.5) % 2 + 2) % 2; return u < 1 ? 2 * quadIO(u) - 1 : 1 - 2 * quadIO(u - 1); };   // like sin(ph), its halves eased in and out
function fullWalk(ph, v, w) {
  const s = quadSwing(ph), c = quadSwing(ph + PI / 2), A = SWING(v) * (w.stride ?? 1.05), arm = (w.arm ?? 0.55) + 0.4 * RUN(v), lUp = Math.max(0, c), rUp = Math.max(0, -c), b = Math.abs(s);
  return pose({ lArmP: 0.06 - arm * s, rArmP: 0.06 + arm * s, lArmR: 0.07 + 0.05 * Math.max(0, s), rArmR: 0.07 + 0.05 * Math.max(0, -s), lLegP: A * s, rLegP: -A * s, lLegY: 0.30 * lUp, lLegZ: 0.16 * lUp, rLegY: 0.30 * rUp, rLegZ: 0.16 * rUp,
    lean: w.lean ?? 0.07, rootY: -(w.bob ?? 0.09) * b * b, twist: (w.hips ?? 0.11) * s, tilt: (w.roll ?? 0.045) * c, headYaw: -(w.hips ?? 0.11) * s * 0.9, headRoll: -(w.roll ?? 0.045) * c * 0.8, headPitch: -0.03 + 0.03 * b });
}
function strideWalk(ph, v) {
  const s = S(ph), c = Math.cos(ph), k = RUN(v), A = SWING(v), arm = 0.4 + 0.6 * k;
  const lUp = Math.max(0, c), rUp = Math.max(0, -c); // a leg is lifted while it swings forward
  return pose({ lArmP: -arm * s, rArmP: arm * s, lLegP: A * s, rLegP: -A * s, lean: 0.16 * k, rootY: 0.14 * k * Math.abs(c),
    lLegY: 0.32 * lUp, lLegZ: 0.18 * lUp, rLegY: 0.32 * rUp, rLegZ: 0.18 * rUp,   // the body stays level at a walk (no bob)
    lArmR: 0.04, rArmR: 0.04, twist: 0.04 * s });
}
const WALK_D = {};
// One gait for every speed: the phase is the distance walked over the stride, so it never jumps when a character speeds
// up, slows down or stops. Above ~6 studs/s the same steps grow into a run (longer swing, lean, bounce). The strength
// follows the speed smoothed over 0.2 s, so the legs come together softly at a stop; a teleport starts a new stretch.
const RUN = (v) => { const x = Math.min(1, Math.max(0, (v - 6) / 6)); return x * x * (3 - 2 * x); };
const SWING = (v) => WALK_AMP + 0.35 * RUN(v);
function gait(id, t) {
  let G = WALK_D[id];
  if (!G) {
    const N = 120, n = Math.ceil(((TL?.duration || 30) + 2) * N), sc = chars[id].cfg.scale || 1, d = new Float32Array(n + 1), seg = new Int32Array(n + 1);
    let prev = charPos(id, -1);
    for (let i = 1; i <= n; i++) { const q = charPos(id, -1 + i / N), dd = Math.hypot(q.x - prev.x, q.z - prev.z), cut = dd >= 0.5; d[i] = cut ? 0 : dd; seg[i] = seg[i - 1] + (cut ? 1 : 0); prev = q; }
    let v = d.map(x => x * N);
    for (let pass = 0; pass < 2; pass++) { const o = new Float32Array(n + 1); for (let i = 0; i <= n; i++) { let a = 0, c = 0; for (let k = -12; k <= 12; k++) { const j = i + k; if (j >= 0 && j <= n && seg[j] === seg[i]) { a += v[j]; c++; } } o[i] = a / c; } v = o; }
    const ph = new Float32Array(n + 1); for (let i = 1; i <= n; i++) ph[i] = ph[i - 1] + PI * d[i] / (4 * sc * Math.sin(SWING(v[i]) * (chars[id].cfg.walk ? chars[id].cfg.walk.stride ?? 1.05 : 1)));
    G = WALK_D[id] = { v, ph, N };
  }
  const f = Math.max(0, Math.min(G.v.length - 1.001, (t + 1) * G.N)), i = Math.floor(f), u = f - i;
  return { v: lerp(G.v[i], G.v[i + 1], u), ph: lerp(G.ph[i], G.ph[i + 1], u) };
}
// "armDrag": n on a character: the arms lag its vertical motion like a damped spring (they drop as he shoots up and
// fly out as he stops), on top of whatever pose the arms are in
function armDragAt(id, t) {
  const g = chars[id].cfg.armDrag; if (!g) return 0;
  const h = 1 / 120, y = (u) => charPos(id, u).y, om = 15, ze = 0.32;
  let x = 0, v = 0;
  for (let u = t - 1.2; u < t; u += h) { const a = (y(u + h) - 2 * y(u) + y(u - h)) / (h * h); const acc = -om * om * x - 2 * ze * om * v - 2.0 * g * Math.max(-80, Math.min(80, a)); v += acc * h; x += v * h; }
  return Math.max(-0.9, Math.min(1.3, x));
}
function charState(id, t, tm = t) {   // t: the pose's time, tm: the place's time
  const c = chars[id], cfg = c.cfg;
  const { x, y, z, yaw } = charPos(id, tm);
  const p = ANIMS.idle(t);
  { // walk cycle whenever the character moves (no "walk" action needed), stride matched to speed; blends in and out
    const { v, ph } = gait(id, t), hasLeg = ACTIONS.some(a => a.char === id && (a.anim === 'walk' || a.anim === 'run' || a.anim === 'sit' || a.anim === 'sitLook' || a.anim === 'sitWave' || a.anim === 'lieBack' || a.anim === 'lie' || a.anim === 'swim') && t >= a.start && t < a.end);
    if (v > 0.3 && !hasLeg && cfg.autoWalk !== false) {
      const w = Math.min(1, (v - 0.3) / 1.2);
      const q = cfg.walk ? fullWalk(ph + 2 * PI * (cfg.walk.phase ?? 0), v, cfg.walk) : strideWalk(ph, v);
      for (const k of KEYS) p[k] = lerp(p[k], q[k], w);
    }
    if (YAWS[id]) { // the head leads a turn by ~0.1 s
      const y0 = charPos(id, t).yaw, y1 = samplePath(YAWS[id], t + 0.1, ['yaw'], quadIO).yaw; p.headYaw += Math.max(-0.6, Math.min(0.6, y1 - y0));
    }
  }
  for (const a of ACTIONS) {
    if (a.char !== id || !ANIMS[a.anim]) continue;
    const fade = Math.max(a.fade ?? 0.3, 1e-3), qc = (x) => quadIO(Math.min(1, Math.max(0, x))), w = Math.min(qc((t - a.start) / Math.max(a.fadeIn ?? fade, 1e-3)), qc((a.end - t) / Math.max(a.fadeOut ?? fade, 1e-3)));   // fadeIn / fadeOut override fade
    if (w <= 0) continue;
    const q = ANIMS[a.anim]((t - a.start) * (a.speed || 1), a.end - a.start, a);   // speed: play the animation faster (2 = twice)
    for (const k of a.only || KEYS) p[k] = lerp(p[k], q[k], w);   // "only": [pose values this action drives], e.g. the arms while the legs walk
  }
  if (cfg.bob !== false) for (const ln of TL.lines) if (ln.char === id) for (const wd of ln.words) { // head bob per spoken word
    const u = (t - wd.start) / Math.max(0.12, wd.end - wd.start);
    if (u >= 0 && u <= 1) { p.headPitch += 0.07 * S(u * PI); p.headRoll += 0.03 * S(u * PI) * (wd.w.length % 2 ? 1 : -1); }
  }
  if (cfg.armDrag) { const dx = armDragAt(id, t); p.lArmR += dx; p.rArmR += dx; }
  c.apply(p, x, y, z, yaw);
  c.setButton(t); c.setFace(t); if (c.mouthMat) movePupils(c.faceMat.diffuseTexture ?? c.faceMat.albedoTexture, p.pupilX || 0, p.pupilY || 0); c.setPencil(t);
}
let ACTIONS = [], FILL = null, FILL_BASE = null, WATERS = [], RIPPLE_INIT = () => {};
const FACES = {};

function animateWater(w, t) {
  const { g, P0, cols, base, light } = w, P = new Float32Array(P0.length), ox = w.p.pos[0], oz = w.p.pos[2];
  for (let i = 0, c = 0; i < P0.length; i += 3, c += 4) {
    const x = P0[i] + ox, z = P0[i + 2] + oz;
    const h = 0.07 * S(x * 0.55 + t * 1.6) + 0.05 * S(z * 0.7 - t * 1.25 + x * 0.2) + 0.025 * S((x + z) * 1.7 + t * 2.6);
    P[i] = P0[i]; P[i + 1] = h; P[i + 2] = P0[i + 2];
    const u = Math.min(1, Math.max(0, (h + 0.08) / 0.2)), col = Color3.Lerp(base, light, u * u * 0.8);
    cols[c] = col.r; cols[c + 1] = col.g; cols[c + 2] = col.b; cols[c + 3] = 1;
  }
  g.updateVerticesData(B.VertexBuffer.PositionKind, P); g.setVerticesData(B.VertexBuffer.ColorKind, cols, true);
  const nrm = []; B.VertexData.ComputeNormals(P, g.getIndices(), nrm); g.updateVerticesData(B.VertexBuffer.NormalKind, nrm);
  const hs = [w.p.size[0] / 2, w.p.size[2] / 2];
  for (const r of w.rings) {
    let x, y, z, on = false;
    if (r.char) { const q = charPos(r.char, t); x = q.x; y = q.y; z = q.z; on = chars[r.char].root.isEnabled(); }
    else { if (r.prop.show && (t < r.prop.show[0] || t >= r.prop.show[1])) { r.m.setEnabled(false); continue; } const q = propState(r.prop, t).pos; x = q[0]; y = q[1]; z = q[2]; on = true; }
    on = on && Math.abs(x - ox) < hs[0] && Math.abs(z - oz) < hs[1] && Math.abs(y - w.top) < 1.6;
    r.m.setEnabled(on); if (!on) continue;
    const age = ((t * 0.7 + r.k / 3) % 1), R = (r.prop ? 1.6 : 0.9) + 2.6 * age;
    r.m.position.set(x, w.top + 0.06, z); r.m.scaling.set(R, 1, R); r.m.material.alpha = 0.7 * (1 - age) * Math.min(1, age * 5);
  }
}
// "bits": [{ kind: "shard" | "box" | "puff", color(s), list: [[t0, x, y, z, vx, vy, vz, size, spin, life, seed], ...], g, floor, bounce, drag, glass, glow, stretch }]: hundreds of loose crumbs, glass
// splinters or sparks as one instanced mesh, each flying on its own worked-out path (thrown, slowed by air, bouncing on "floor"), the same for any t
// "puff": soft smoke pictures that face the camera, grow from size to size * grow, drift and fade out over life; "rise", "alpha", "image"
let BITS = [];
function makeBits(list, shadow) {
  BITS = (list || []).map((b, i) => {
    const puff = b.kind === 'puff', n = b.list.length; let m;
    if (b.kind === 'shard') { m = new B.Mesh('bits' + i, scene); const vd = new B.VertexData(), q = [[-0.5, 0, -0.35], [0.6, 0, -0.1], [-0.1, 0, 0.55]], h = 0.05, P = [], I = [], N = [];
      const tri = (a, c, d) => { const u = [0, 1, 2].map(k => c[k] - a[k]), v = [0, 1, 2].map(k => d[k] - a[k]), nn = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]], l = Math.hypot(...nn) || 1; for (const e of [a, c, d]) { I.push(P.length / 3); P.push(...e); N.push(...nn.map(w => w / l)); } };
      const up = q.map(e => [e[0], h, e[2]]), dn = q.map(e => [e[0], -h, e[2]]); tri(up[0], up[2], up[1]); tri(dn[0], dn[1], dn[2]); for (let k = 0; k < 3; k++) { const j = (k + 1) % 3; tri(dn[k], up[j], dn[j]); tri(dn[k], up[k], up[j]); }
      vd.positions = P; vd.indices = I; vd.normals = N; vd.applyToMesh(m); }
    else m = puff ? B.MeshBuilder.CreatePlane('bits' + i, { size: 1, sideOrientation: B.Mesh.DOUBLESIDE }, scene) : B.MeshBuilder.CreateBox('bits' + i, { size: 1 }, scene);
    const mt = new B.StandardMaterial('bits' + i, scene); mt.backFaceCulling = false;
    if (puff) { mt.diffuseTexture = new B.Texture(b.image || '/assets/fx/puff.png', scene); mt.diffuseTexture.hasAlpha = true; mt.opacityTexture = mt.diffuseTexture; mt.emissiveColor = Color3.White(); mt.diffuseColor = Color3.Black(); mt.specularColor = Color3.Black(); mt.disableLighting = true; mt.disableDepthWrite = true; if (b.add) mt.alphaMode = B.Engine.ALPHA_ADD; if (GLOW) GLOW.addExcludedMesh(m); }
    else { const sp = b.glass ? 0.9 : 0.05; mt.specularColor = new Color3(sp, sp, sp); mt.specularPower = 60; mt.diffuseColor = Color3.White(); if (b.glass) { mt.alpha = b.alpha ?? 0.6; mt.emissiveColor = new Color3(0.25, 0.32, 0.34); } if (b.glow) { mt.emissiveColor = Color3.White(); mt.disableLighting = true; } else if (GLOW) GLOW.addExcludedMesh(m); }
    m.material = mt; m.alwaysSelectAsActiveMesh = true; m.isPickable = false; if (!puff && !b.glow && !b.glass) { m.receiveShadows = true; if (b.shadow !== false) shadow.addShadowCaster(m); }
    const F = new Float32Array(n * 16), C = new Float32Array(n * 4), cols = [].concat(b.colors || b.color || '#FFFFFF').map(c => Color3.FromHexString(c));
    for (let k = 0; k < n; k++) { const c0 = cols[Math.floor(rand(k * 7 + i) * cols.length)], c = S_.pbr && !puff && !b.glow ? c0.toLinearSpace() : c0; C.set([c.r, c.g, c.b, 1], k * 4); }
    m.thinInstanceSetBuffer('matrix', F, 16, false); m.thinInstanceSetBuffer('color', C, 4, false); if (puff) m.hasVertexAlpha = true; return { ...b, puff, n, m, F, C };
  });
}
function animateBits(b, t) {
  const { F, C } = b, g = b.g ?? 32, fl = b.floor ?? 0, res = b.bounce ?? 0.28, dr = b.drag ?? 0, s = new Vector3(), p = new Vector3(), q = new Quaternion(), M = new B.Matrix(); let any = false;
  for (let k = 0; k < b.n; k++) {
    const [t0, x, y, z, vx, vy, vz, size, spin = 0, life = 99, seed = k] = b.list[k], d = t - t0;
    if (d < 0 || d >= life) { F.fill(0, k * 16, k * 16 + 16); continue; } any = true;
    const e = dr ? (1 - Math.exp(-dr * d)) / dr : d;
    if (b.puff) {
      const u = d / life, sc = size * (1 + ((b.grow ?? 3) - 1) * (1 - (1 - u) ** 2.2)); s.set(sc, sc, sc); p.set(x + vx * e, y + vy * e + (b.rise ?? 0) * d, z + vz * e);
      Quaternion.RotationAxisToRef(B.Axis.Z, seed * 1.7 + spin * d, q); if (b.view) b.view.multiplyToRef(q, q); B.Matrix.ComposeToRef(s, q, p, M); M.copyToArray(F, k * 16);
      C[k * 4 + 3] = (b.alpha ?? 0.7) * Math.min(1, u * (b.inRate ?? 12)) * (1 - u) ** 1.3; continue;
    }
    let py = y + vy * d - g * d * d / 2, tt = d, hx = 1, sl = d; // on the ground: two bounces worked out one after the other, then it lies still
    const hit = (Y, V) => (V + Math.sqrt(Math.max(0, V * V + 2 * g * (Y - fl)))) / g; let th = hit(y, vy), V = (g * th - vy) * res, a = th, rest = false, slide = th;
    if (d > th) { for (let r = 0; r < 3; r++) { const fly = 2 * V / g; if (d < a + fly) { const w = d - a; py = fl + V * w - g * w * w / 2; break; } a += fly; V *= res; if (r === 2) { rest = true; py = fl; } } slide = th + (Math.min(d, a) - th) * 0.45; }
    const el = dr ? (1 - Math.exp(-dr * slide)) / dr : slide, sp = (rest ? a : d) * spin * (d > th ? 0.999 : 1), sh = Math.max(0, 1 - Math.max(0, d - life + 0.4) / 0.4);
    const ay = b.stretch ?? 1; s.set(size * ay * sh, size * (b.flat ?? 1) * sh, size * sh); p.set(x + vx * el, py + size * 0.06, z + vz * el);
    if (b.stretch) { const f = new Vector3(vx, vy - g * d, vz).normalize(); Quaternion.FromUnitVectorsToRef(B.Axis.X, f, q); }
    else if (rest) Quaternion.RotationYawPitchRollToRef(seed * 2.1, 0, 0, q); else Quaternion.RotationYawPitchRollToRef(seed * 2.1 + sp, sp * 1.3, sp * 0.7 + seed, q);
    B.Matrix.ComposeToRef(s, q, p, M); M.copyToArray(F, k * 16);
  }
  b.m.setEnabled(any); if (any) { b.m.thinInstanceBufferUpdated('matrix'); if (b.puff) b.m.thinInstanceBufferUpdated('color'); }
}
// model prop "dent": [{ c: [x, y, z], r, dir: [x, y, z], amp, crumple, t0, t1 }] (prop's own axes, scene time): the sheet metal round c is pushed in along dir, creased at random; needs a finely cut mesh
function animateDent(p, t) {
  for (const m of p.m.getChildMeshes(false)) {
    const D = m._dent ??= (() => { const P0 = Float32Array.from(m.getVerticesData('position')), N0 = Float32Array.from(m.getVerticesData('normal')); let hit = false;
      for (let i = 0; i < P0.length && !hit; i += 3) hit = p.dent.some(d => Math.hypot(P0[i] - d.c[0], P0[i + 1] - d.c[1], P0[i + 2] - d.c[2]) < d.r);
      if (hit) { const q = new B.VertexData(); q.positions = P0; q.normals = N0; q.indices = m.getIndices(); q.uvs = m.getVerticesData('uv'); q.colors = m.getVerticesData('color'); q.applyToMesh(m, true); } return { P0, N0, hit, P: Float32Array.from(P0), N: Float32Array.from(N0), k: -1 }; })();
    if (!D.hit) continue;
    const ks = p.dent.map(d => easeOutK(Math.min(1, Math.max(0, (t - d.t0) / Math.max(1e-6, d.t1 - d.t0))))), key = ks.join(); if (key === D.k) continue; D.k = key;
    const { P0, P, N0, N } = D, hsh = (x, y, z) => { const v = S(x * 12.9898 + y * 78.233 + z * 37.719) * 43758.5453; return v - Math.floor(v); };
    const moved = new Uint8Array(P0.length / 3);
    for (let i = 0; i < P0.length; i += 3) {
      let x = P0[i], y = P0[i + 1], z = P0[i + 2];
      p.dent.forEach((d, j) => { const dd = Math.hypot(P0[i] - d.c[0], P0[i + 1] - d.c[1], P0[i + 2] - d.c[2]) / d.r; if (dd >= 1 || !ks[j]) return; const f = (1 - dd * dd) ** 1.6 * ks[j], h = d.cell ?? 0.55;
        const q = [P0[i], P0[i + 1], P0[i + 2]].map(v => Math.round(v / h * 2) / 2), c = (d.crumple ?? 0.35) * Math.min(1, f * 2.2) * ks[j], r1 = hsh(...q) - 0.5, r2 = hsh(q[1], q[2], q[0]) - 0.5, r3 = hsh(q[2], q[0], q[1]) - 0.5;
        x += d.dir[0] * d.amp * f + c * r1; y += d.dir[1] * d.amp * f + c * r2; z += d.dir[2] * d.amp * f + c * r3; if (f > 0.02) moved[i / 3] = 1; });
      P[i] = x; P[i + 1] = y; P[i + 2] = z;
    }
    const nn = []; B.VertexData.ComputeNormals(P, m.getIndices(), nn); let sg = 1; { let s0 = 0; for (let i = 0; i < nn.length; i++) s0 += nn[i] * N0[i]; sg = s0 < 0 ? -1 : 1; }
    for (let i = 0; i < nn.length; i++) N[i] = moved[(i / 3) | 0] ? nn[i] * sg : N0[i];
    m.updateVerticesData('position', P); m.updateVerticesData('normal', N);
  }
}
const easeOutK = (x) => 1 - (1 - x) ** 2.4;
// "slowmo": [{ start, end, rates: [[t (video s), rate], ...] }]: between start and end the scene (characters, props) runs at "rate"
// times normal speed, eased linearly between the listed times; the camera, music, text and effects keep real time.
// At "end" the scene jumps back to real time, so put it on a cut. Actions, moves and props inside are timed in scene time.
// "timeMap": [[video t, scene t, wind t], ...] (sorted; two rows with the same video t = a jump on a cut): the scene's clock for the whole video, joined by
// straight lines. Everything in the scene (moves, actions, prop keys, show, bakes, bits, puffs) is then timed in scene time; camera, shakes, text in video time.
function timeRow(t) {
  const M = S_.timeMap; let a = 0, b = M.length - 1; if (t <= M[0][0]) return M[0]; if (t >= M[b][0]) { const q = M[b], d = t - q[0]; return [t, q[1] + d, q[2] + d]; }
  while (b - a > 1) { const m = (a + b) >> 1; if (M[m][0] <= t) a = m; else b = m; }
  const p = M[a], q = M[b], u = (t - p[0]) / Math.max(1e-9, q[0] - p[0]); return [t, p[1] + (q[1] - p[1]) * u, p[2] + (q[2] - p[2]) * u];
}
function sceneTime(t) {
  if (S_.timeMap) return timeRow(t)[1];
  for (const m of S_.slowmo || []) {
    const a = parseT(m.start), b = parseT(m.end); if (t < a || t >= b) continue;
    const R = m.rates.map(([x, r]) => [parseT(x), r]); let s = a, x0 = a, r0 = R[0][1];
    for (const [x, r] of [...R, [b, R[R.length - 1][1]]]) {
      if (x <= x0) { r0 = r; continue; }
      const x1 = Math.min(x, t), r1 = r0 + (r - r0) * (x1 - x0) / (x - x0); s += (x1 - x0) * (r0 + r1) / 2;
      if (x >= t) return s;
      x0 = x; r0 = r;
    }
    return s;
  }
  return t;
}
let HIDEP = null;   // shot "hideProps": [prop ids] not drawn in this shot
let LAMPS = [], LIGHT_KIDS = [], DIM = null; const ENVS = {};
const keyed = (k, t) => { let i = 0; while (i + 1 < k.length && k[i + 1][0] <= t) i++; const a = k[i], b = k[i + 1] || a; return a[1] + (b[1] - a[1]) * (b === a ? 0 : Math.min(1, Math.max(0, (t - a[0]) / Math.max(1e-9, b[0] - a[0])))); };
// "charFps": 12: the characters (pose, place, cape, held things) move in steps, 12 drawings a second of video time counted from the start of each shot, while
// the camera and everything else stay smooth. Shot "smoothMove": true keeps their place smooth and steps only the pose. Prop "charStep": [t0, t1]: a loose prop steps with them (a dribbled ball)
function stepVideo(tv) { const f = S_.charFps; if (!f) return tv; const a = SHOTS ? SHOTS[shotIndex(tv)].start : 0; return a + Math.floor((tv - a) * f + 1e-4) / f; }
function poseAt(tv) {
  let t = sceneTime(tv); const tc = S_.charFps ? sceneTime(stepVideo(tv)) : t, tm = S_.charFps && SHOTS?.[shotIndex(tv)].smoothMove ? t : tc;
  for (const l of LAMPS) {
    const on = !l.show || l.show.some(r => t >= r[0] && t < r[1]); l.pl.setEnabled(on); if (!on) continue;
    let v = l.base; if (l.keys) { const k = l.keys; let i = 0; while (i + 1 < k.length && k[i + 1][0] <= t) i++; const a = k[i], b = k[i + 1] || a; v = a[1] + (b[1] - a[1]) * (b === a ? 0 : Math.min(1, Math.max(0, (t - a[0]) / (b[0] - a[0])))); }
    l.pl.intensity = v * (1 + l.flicker * (0.5 * S(t * 9.1 + l.ph) + 0.3 * S(t * 17.3 + l.ph * 2) + 0.2 * S(t * 31 + l.ph * 3)));
  }
  for (const id in chars) charState(id, tc, tm);
  for (const id in chars) for (const m of chars[id].root.getChildMeshes(false)) { const sw = m.metadata?.show; if (sw) m.setEnabled(sw.some(r => tc >= r[0] && tc < r[1])); } // accessories with "show": [t0, t1]
  const tReal = t;
  for (const p of PROPS) {
    const t = p.charStep && tc >= p.charStep[0] && tc < p.charStep[1] ? tc : tReal;
    const vis = HIDEP?.includes(p.id) ? false : p.shows ? p.shows.some(w => t >= w[0] && t < w[1]) : !p.show || (t >= p.show[0] && t < p.show[1]);
    p.m.setEnabled(vis);
    if (p.cloth) { if (vis) animateCurtain(p, t); continue; }
    if (vis && p.fade) { const q = keyed(p.fade, t); p.m.material.emissiveTexture.level = q; p.m.visibility = Math.min(1, q * 4); } if (vis && p.grow) p.m.scaling.setAll(keyed(p.grow, t));
    if (vis && p.carry) { placeCarried(p, t); continue; }
    if (vis && p.throw) { placeThrown(p, t); continue; }
    if (vis && p.pop && p.show) { const w = p.pop === true ? 0.18 : p.pop, k = Math.min(1, (t - p.show[0]) / w), q = Math.min(1, (p.show[1] - t) / w); p.m.scaling.setAll(Math.max(0.001, easeOutBack(Math.max(0, k)) * quadIO(Math.max(0, q)))); }   // "pop": grows in and shrinks out (s) over its "show" span
    if (vis && p.bake) { placeBaked(p, t); continue; }
    if (vis && (p.keys || p.fall)) { const q = propState(p, t); p.m.position.set(...q.pos); p.m.rotation.set(q.rx + (p.rotX || 0), q.rotY, q.rz + (p.rotZ || 0)); }
    else if (vis && !p._placed && !p.child) { p.m.position.set(...p.pos); p.m.rotation.y = p.rotY || 0; p._placed = true; }
  }
  for (const w of WATERS) animateWater(w, t);
  for (const b of BITS) if (!b.puff) animateBits(b, t); for (const p of PROPS) if (p.dent && p.m.isEnabled()) animateDent(p, t);
  for (const o of MOTES) o.m.position.set(o.x + 0.4 * S(t * 0.5 + o.ph), o.y + 0.3 * S(t * 0.7 + o.ph * 2) + 0.15 * t, o.z + 0.4 * S(t * 0.4 + o.ph * 3));
  t = tv;   // the camera runs in real time
  let cam;
  if (SHOTS) {
    let i = shotIndex(t);
    const sh = SHOTS[i], end = SHOTS[i + 1]?.start ?? TL.duration;
    const u = Math.min(1, Math.max(0, (t - sh.start) / Math.max(0.01, end - sh.start)));
    let w = sh.moveEase === 'linear' && !sh.moveT ? u : S_?.ease === 'quad' ? blend(u) : backIO(u);
    if (sh.moveT) { const [m0, m1] = sh.moveT.map(parseT); w = (EASE[sh.moveEase] || blend)(Math.min(1, Math.max(0, (t - m0) / Math.max(0.01, m1 - m0)))); } // the move happens only in moveT, with its own ease
    cam = { pos: sh.from.pos.map((v, k) => lerp(v, sh.to.pos[k], w)), target: sh.from.target.map((v, k) => lerp(v, sh.to.target[k], w)), fov: lerp(sh.from.fov, sh.to.fov ?? sh.from.fov, w), roll: sh.from.roll, shake: sh.shake };
    // image zoom (as a narrower lens): crash moves, and zoom / white transitions on both sides of a cut
    let z = 1; const nx = SHOTS[i + 1], left = end - t, dt = t - sh.start;
    if (sh.crash && left < 0.35) z *= 1 + sh.crash * Math.pow(1 - left / 0.35, 2);
    if (nx?.in === 'zoom' && left < TRANS_LEN.zoom[0]) z *= 1 + 0.4 * Math.pow(1 - left / TRANS_LEN.zoom[0], 2.2);   // accelerating punch-in
    if (nx?.in === 'white' && left < TRANS_LEN.white[0]) z *= 1 + 0.25 * Math.pow(1 - left / TRANS_LEN.white[0], 2);
    if (sh.in === 'zoom' && dt < TRANS_LEN.zoom[1]) z *= 1 + 0.2 * Math.pow(1 - dt / TRANS_LEN.zoom[1], 2);          // lands zoomed in, eases out
    if (sh.in === 'white' && dt < TRANS_LEN.white[1]) z *= 1 + 0.08 * (1 - dt / TRANS_LEN.white[1]);
    if (sh.orbit) { // slow orbit round the target (degrees over the shot), still looking at it
      const a = sh.orbit * PI / 180 * (sh.orbitEase === 'linear' ? u : w), dx = cam.pos[0] - cam.target[0], dz = cam.pos[2] - cam.target[2];
      cam.pos = [cam.target[0] + dx * Math.cos(a) - dz * Math.sin(a), cam.pos[1], cam.target[2] + dx * Math.sin(a) + dz * Math.cos(a)];
    }
    if (sh.keys) { const q = samplePath(sh._k ??= sh.keys.reduce((l, k) => { l.push({ roll: 0, ...(l.at(-1) || { pos: sh.pos, target: sh.target, fov: sh.fov }), ease: undefined, ...k, t: parseT(k.t) }); return l; }, []), t, ['pos', 'target', 'fov', 'roll'], quadIO); cam = { ...cam, ...q }; }   // shot "keys": [{ t (video s), pos, target, fov, roll, ease }]: a camera path inside the shot
    if (sh.selfie && chars[sh.selfie]) { // "selfie": "<id>": pos and target are places in that character's own space (rest pose, studs; faces +z); the camera turns, walks and dips with its body, like a phone on its outstretched arm
      const J = chars[sh.selfie].j.root; for (let n = J, q = []; n || q.length; ) { if (n) { q.unshift(n); n = n.parent; if (!n) { q.forEach(k => k.computeWorldMatrix(true)); break; } } }
      const Mw = J.getWorldMatrix(), at = (v) => { const q = Vector3.TransformCoordinates(new Vector3(v[0] - PIVOT.root[0], v[1] - PIVOT.root[1], v[2] - PIVOT.root[2]), Mw); return [q.x, q.y, q.z]; };
      const up = Vector3.TransformNormal(new Vector3(0, 1, 0), Mw); cam.pos = at(cam.pos); cam.target = at(cam.target);
      const f = cam.target.map((v, k) => v - cam.pos[k]), l = Math.hypot(f[0], f[2]) || 1, rt = [-f[2] / l, 0, f[0] / l]; cam.roll = (cam.roll || 0) + (sh.selfieRoll ?? 0.7) * Math.asin(Math.max(-1, Math.min(1, up.x * rt[0] + up.z * rt[2])));
    }
    cam.handheld = sh.handheld; cam.sway = sh.sway;
    if (sh.rollTo) cam.roll = (cam.roll || 0) + sh.rollTo * PI / 180 * u; // slow roll of the image over the shot (degrees by its end)
    if (sh.intro) { // "intro": { back, up, dur }: the camera starts further back (and up) and settles into place, elastic out
      const k = elasticOut(Math.min(1, (t - sh.start) / (sh.intro.dur ?? 1.1))), d = cam.target.map((v, q) => v - cam.pos[q]), dl = Math.hypot(...d) || 1;
      cam.pos = cam.pos.map((v, q) => v - d[q] / dl * (sh.intro.back ?? 1.5) * (1 - k) + (q === 1 ? (sh.intro.up ?? 0) * (1 - k) : 0));
    }
    if (sh.aim) { // "aim": [dx, dy, dz]: the camera keeps looking at the focus character (head + offset), centred in frame
      const fa = typeof sh.focus === 'string' ? sh.focus : null; if (fa && chars[fa]) { const h = headAt(fa, t); cam.target = [h.x + sh.aim[0], h.y + sh.aim[1], h.z + sh.aim[2]]; }
    }
    { // motion transitions across the cut
      sh.end = end; const o = transAt(sh, nx, t);
      if (o.yaw || o.pitch) {
        const d = cam.target.map((v, k) => v - cam.pos[k]), dl = Math.hypot(...d) || 1;
        let f = d.map(v => v / dl);
        if (o.yaw) { const c = Math.cos(o.yaw), s2 = Math.sin(o.yaw); f = [f[0] * c + f[2] * s2, f[1], -f[0] * s2 + f[2] * c]; }
        if (o.pitch) { const hz = Math.hypot(f[0], f[2]) || 1, el = Math.atan2(f[1], hz) + o.pitch; f = [f[0] / hz * Math.cos(el), Math.sin(el), f[2] / hz * Math.cos(el)]; }
        cam.target = cam.pos.map((v, k) => v + f[k] * dl);
      }
      if (o.zoom) z *= Math.exp(o.zoom);
      if (o.roll) cam.roll = (cam.roll || 0) + o.roll;
    }
    // whip: the camera turns away at the end of the outgoing shot and turns in from the far side at the start of the next one,
    // one ease-in-out quad over both ("in": "whip", "whipDir": "right" | "left" | "up" | "down" = which way the camera turns)
    const wE = (s, u) => (EASE[s.whipEase] || easeQuad)(Math.min(1, Math.max(0, u))), whipAt = (s, u) => { const A = s.whipAngle ?? 1.0; return A * (wE(s, u) - 0.5); }; // -A/2 .. A/2, 0 at the cut
    let wa = 0, wdir = null, wv = 0; const wspeed = (s, u, L) => (s.whipAngle ?? 1.0) * Math.abs(wE(s, Math.min(1, u + 0.01)) - wE(s, Math.max(0, u - 0.01))) / (Math.min(1, u + 0.01) - Math.max(0, u - 0.01)) / (2 * L); // rad/s
    if (nx?.in === 'whip' && left < (nx.whipLen ?? TRANS_LEN.whip[0])) { const L = nx.whipLen ?? TRANS_LEN.whip[0], u = 0.5 - left / (2 * L); wa = whipAt(nx, u) + (nx.whipAngle ?? 1.0) / 2; wdir = nx.whipDir; wv = wspeed(nx, u, L); }
    if (sh.in === 'whip' && dt < (sh.whipLen ?? TRANS_LEN.whip[1])) { const L = sh.whipLen ?? TRANS_LEN.whip[1], u = 0.5 + dt / (2 * L); wa = whipAt(sh, u) - (sh.whipAngle ?? 1.0) / 2; wdir = sh.whipDir; wv = wspeed(sh, u, L); }
    if (wdir) cam.whip = { a: wa, dir: wdir, v: wv, side: sh.in === 'whip' && dt < (sh.whipLen ?? TRANS_LEN.whip[1]) ? 'in' : 'out' };
    if (z !== 1) cam.fov = 2 * Math.atan(Math.tan(cam.fov * PI / 360) / z) * 180 / PI;
    if (sh.track && !sh.pos) { // keep a moving focus character in frame
      const now = charPos(sh.track, t), d = [now.x - sh.base.x, now.y - sh.base.y, now.z - sh.base.z];
      cam.pos = cam.pos.map((v, k) => v + d[k]); cam.target = cam.target.map((v, k) => v + d[k]);
    }
    const fid = sh.follow ?? (typeof sh.focus === 'string' ? sh.focus : null);
    if (sh.pos && fid && chars[fid] && sh.follow !== false) { // skill: a placed camera on a character follows their body (head) movement
      const ref = sh.followRef !== undefined ? parseT(sh.followRef) : sh.start;
      const a = headAt(fid, ref), b = headAt(fid, t), d = [b.x - a.x, b.y - a.y, b.z - a.z], fp = sh.followPos ?? 0.5, ft = sh.followAmt ?? 1;
      cam.target = cam.target.map((v, k) => v + d[k] * ft); cam.pos = cam.pos.map((v, k) => v + d[k] * fp);
    }
    if (sh.type === 'wrist' && !sh.pos && chars[sh.track]?.btnMesh) { // follow the button itself, looking at its face
      const d = chars[sh.track].btnMesh, chain = []; for (let n = d; n; n = n.parent) chain.unshift(n);
      chain.forEach(n => n.computeWorldMatrix(true));
      const wm = d.getWorldMatrix(), bp = d.getAbsolutePosition();
      const nrm = Vector3.TransformNormal(new Vector3(0, 1, 0), wm).normalize(), sideV = Vector3.TransformNormal(new Vector3(1, 0, 0), wm).normalize();
      const dist = (sh.wDist ?? 4.2) * (chars[sh.track].cfg.scale || 1) * (1 - 0.1 * w);
      const cp = bp.add(nrm.scale(dist)).add(sideV.scale(sh.wSide ?? 0.9)).add(new Vector3(0, sh.wUp ?? 0.9, 0));
      cam.pos = [cp.x, cp.y, cp.z]; cam.target = [bp.x, bp.y, bp.z]; cam.fov = 26; cam.roll = 0;
    }
  } else cam = samplePath(S_.camera || [{ t: 0, pos: [0, 4.5, 9], target: [0, 3.3, 0], fov: 40 }], t, ['pos', 'target', 'fov', 'shake'], backIO);
  { // handheld: the camera is still but breathes, a slow small drift and roll like a held phone (skill: on by default, "handheld": 0 turns it off)
    const hh = cam.handheld ?? S_.handheld ?? 1;
    if (hh) {
      const d = cam.target.map((v, k) => v - cam.pos[k]), dl = Math.hypot(...d) || 1, f = d.map(v => v / dl);
      const r = [f[2], 0, -f[0]], rl = Math.hypot(...r) || 1, rt = r.map(v => v / rl);
      const up = [f[1] * rt[2] - f[2] * rt[1], f[2] * rt[0] - f[0] * rt[2], f[0] * rt[1] - f[1] * rt[0]];
      const n = (a, b, c, p) => a * S(t * 0.73 + p) + b * S(t * 1.31 + 2 * p) + c * S(t * 2.17 + 3 * p) + 0.12 * S(t * 5.3 + 4 * p) + 0.07 * S(t * 8.9 + 5 * p);
      const yawJ = 0.024 * hh * n(0.6, 0.3, 0.1, 0.4), pitJ = 0.018 * hh * n(0.55, 0.35, 0.1, 1.7);
      const bob = 0.09 * hh * n(0.5, 0.35, 0.15, 2.9);
      cam = { ...cam, pos: cam.pos.map((v, k) => v + up[k] * bob), target: cam.target.map((v, k) => v + rt[k] * dl * yawJ + up[k] * dl * pitJ), roll: (cam.roll || 0) + 0.02 * hh * n(0.6, 0.3, 0.1, 5.1) };
    }
  }
  { // "sway": slow, layered sway of position, aim and roll in studs (~0.05; shot or script), on top of handheld of position, aim and roll (like a phone held by hand); shot "handheld" or script "handheld" = size in studs (~0.05)
    const a = cam.sway ?? S_.sway;
    if (a) {
      const n = (k) => 0.55 * S(t * 1.13 + k * 1.7) + 0.3 * S(t * 2.31 + k * 2.9) + 0.15 * S(t * 4.57 + k * 4.1);
      cam = { ...cam, pos: cam.pos.map((v, k) => v + a * (k === 1 ? 0.7 : 1) * n(k)), target: cam.target.map((v, k) => v + a * 1.8 * n(k + 3)), roll: (cam.roll || 0) + a * 0.09 * n(6) };
    }
  }
  if (S_.shakes) { // "shakes": [{ t, amp, len }]: screen-shake hits (camera aim + roll jolt, dying away over len s); amp ~0.02-0.12
    let ox = 0, oy = 0, rl = 0;
    for (const k of S_.shakes) {
      const u = t - parseT(k.t), L = k.len ?? 0.5; if (u < 0 || u > L) continue;
      const e = k.amp * Math.pow(1 - u / L, 2), f = k.freq ?? 26;
      ox += e * S(u * f * 6.28 + 1.3); oy += e * 0.8 * S(u * f * 5.1 + 0.4); rl += e * 0.35 * S(u * f * 4.3 + 2.1);
    }
    if (ox || oy) {
      const d = cam.target.map((v, k) => v - cam.pos[k]), dl = Math.hypot(...d) || 1, f = d.map(v => v / dl), r = [f[2], 0, -f[0]], rlen = Math.hypot(...r) || 1;
      cam = { ...cam, target: cam.target.map((v, k) => v + dl * (ox * r[k] / rlen + (k === 1 ? oy : 0))), roll: (cam.roll || 0) + rl };
    }
  }
  if (cam.whip?.a) { // turn the aim about the camera: yaw for left/right, pitch for up/down
    const d = cam.target.map((v, k) => v - cam.pos[k]), a = cam.whip.a, dir = cam.whip.dir || 'right';
    if (dir === 'right' || dir === 'left') { const r = dir === 'right' ? a : -a, c = Math.cos(r), s = Math.sin(r); cam.target = [cam.pos[0] + c * d[0] + s * d[2], cam.target[1], cam.pos[2] - s * d[0] + c * d[2]]; }
    else { const hl = Math.hypot(d[0], d[2]), l = Math.hypot(hl, d[1]), p0 = Math.atan2(d[1], hl), p = Math.max(-1.45, Math.min(1.45, p0 + (dir === 'up' ? a : -a)));
      cam.target = [cam.pos[0] + d[0] / hl * Math.cos(p) * l, cam.pos[1] + Math.sin(p) * l, cam.pos[2] + d[2] / hl * Math.cos(p) * l]; }
  }
  camera.position.set(...cam.pos);
  { // hide characters standing between the camera and what the shot looks at
    const P = cam.pos, Tg = cam.target, dv = Tg.map((v, k) => v - P[k]), dl = Math.hypot(...dv) || 1, u = dv.map(v => v / dl);
    const cur = SHOTS ? SHOTS[shotIndex(t)] : null;
    const keepSet = new Set([cur?.track, cur?.focus, ...(cur?.require || [])].filter(x => typeof x === 'string'));
    for (const id in chars) {
      const c = chars[id], q = charPos(id, t), sc = c.cfg.scale || 1;
      let block = false;
      for (const hy of [1.2, 2.8, 4.6]) { // legs, torso, head
        const w = [q.x - P[0], q.y + hy * sc - P[1], q.z - P[2]], s = w[0] * u[0] + w[1] * u[1] + w[2] * u[2];
        const perp = Math.hypot(...w.map((v, k) => v - s * u[k]));
        if (s > -0.8 && s < dl - 1.0 && perp < 1.7 * sc) block = true;
      }
      const sw = c.cfg.show; if (sw && !(Array.isArray(sw[0]) ? sw : [sw]).some(w => t >= parseT(w[0]) && t < parseT(w[1]))) { c.root.setEnabled(false); continue; }   // character "show": [t0, t1] or a list
      c.root.setEnabled(!cur?.hide?.includes(id) && (cur?.noHide || keepSet.has(id) || !block));   /* shot "hide": [ids]: not in this shot */ if (c.windy || c.pulses) { const q = stepVideo(t); c.setWind(S_.timeMap ? timeRow(q)[2] : q, S_.timeMap ? timeRow(q)[1] : q); };
    }
  }
  camera.fov = (cam.fov || 40) * PI / 180;
  camera.setTarget(new Vector3(...cam.target));
  camera._cachedRotationZ = NaN;   // Babylon turns the up vector only when the roll changes: two locked shots in a row would keep the first one's
  if (cam.roll) camera.rotation.z += cam.roll;
  if (BITS.length) { const ts = S_.timeMap ? timeRow(tv)[1] : sceneTime(tv), vq = Quaternion.FromRotationMatrix(camera.getWorldMatrix().getRotationMatrix()); for (const b of BITS) if (b.puff) { b.view = vq; animateBits(b, ts); } }
  if (cam.shake) camera.rotation.z += 0.01 * cam.shake * S(t * 37);
  return cam;
}

// shot "space": { image, from, to (s into the shot), dist (studs from the camera, behind the subject) }: the background
// fades into a picture (space), a big plane facing the camera behind the subject, so the subject and the table stay
// "mathFloat": { from, lines: [...] }: white math floating across the screen (the "calculating" meme look)
let SPACE = null;
function curShot(t) { if (!SHOTS) return null; let i = 0; while (i + 1 < SHOTS.length && SHOTS[i + 1].start <= t) i++; return SHOTS[i]; }
function spaceBg(t) {
  const sh = curShot(t), sp = sh?.space;
  if (!sp) { if (SPACE) { SPACE.m.setEnabled(false); if (SPACE.fade) { for (const q of SPACE.fade) q.m.visibility = 1; SPACE.fade = null; SPACE.shot = null; } } return; }
  if (!SPACE || SPACE.url !== sp.image) {
    const m = B.MeshBuilder.CreatePlane('spaceBg', { width: 1, height: 1 }, scene), mt = new B.StandardMaterial('spaceMat', scene);
    mt.diffuseTexture = new B.Texture(sp.image, scene); mt.emissiveTexture = mt.diffuseTexture; mt.disableLighting = true; mt.fogEnabled = false;
    mt.backFaceCulling = false; m.material = mt; if (GLOW) GLOW.addExcludedMesh(m); SPACE = { m, url: sp.image };
  }
  const P = new Vector3(...sh.from.pos), T = new Vector3(...sh.from.target), f = T.subtract(P).normalize(), d = sp.dist ?? 6;
  const m = SPACE.m; m.setEnabled(true); m.position = P.add(f.scale(d));
  m.lookAt(P.add(f.scale(2 * d))); // plane faces the camera
  const fovMax = Math.max(sh.from.fov, sh.to.fov ?? sh.from.fov) * PI / 180, hh = 2 * d * Math.tan(fovMax / 2) * 1.6;
  m.scaling.set(hh * 1.5, hh, 1);
  const u = t - sh.start, a = Math.min(1, Math.max(0, (u - (sp.from ?? 0)) / Math.max(0.01, (sp.to ?? 2) - (sp.from ?? 0))));
  m.material.alpha = smooth(a); m.visibility = 1;
  // the room behind the subject fades out with it (props deeper than "behind" studs from the camera)
  if (SPACE.shot !== sh) { SPACE.shot = sh; SPACE.fade = PROPS.filter(q => { if (q.m.parent) q.m.parent.computeWorldMatrix(true); q.m.computeWorldMatrix(true); const c = q.m.getAbsolutePosition(); return Vector3.Dot(c.subtract(P), f) > (sp.behind ?? d - 1); }); }
  for (const q of SPACE.fade) q.m.visibility = 1 - smooth(a);
}
const MATH_LINES = ['x² + 5x + 6 = 0', 'x = (−b ± √(b² − 4ac)) / 2a', '(a + b)² = a² + 2ab + b²', 'sin²θ + cos²θ = 1', '∫ x dx = x²/2 + C',
  'e^(iπ) + 1 = 0', 'A = πr²', 'Σ n = n(n + 1)/2', "f'(x) = 2x + 3", 'log₂ 8 = 3', 'y = mx + c', '√(x² + y²)', 'Δ = b² − 4ac', 'x⁴ − 5x² + 4 = 0',
  '(x + 1)(x − 1) = x² − 1', 'a/b ÷ c/d = ad/bc', 'lim x→0 sin x / x = 1', 'c² = a² + b²'];
function floatMath(g, t) {
  const sh = curShot(t), mf = sh?.mathFloat; if (!mf) return;
  const lines = mf.lines || MATH_LINES, u = t - sh.start - (mf.from ?? 0); if (u < 0) return;
  const n = mf.count ?? 14, fade = Math.min(1, u / (mf.fadeIn ?? 1.2));
  g.save(); g.textBaseline = 'middle'; g.fillStyle = '#FFFFFF';
  for (let i = 0; i < n; i++) {
    const r1 = rand(i * 5 + 1), r2 = rand(i * 5 + 2), r3 = rand(i * 5 + 3), r4 = rand(i * 5 + 4);
    const size = 44 + 46 * r1, dir = i % 2 ? 1 : -1, sp = (80 + 120 * r2) * dir;                     // px/s, half drift left, half right
    const y = H * (0.08 + 0.84 * ((i + r3 * 0.7) / n)), txt = lines[i % lines.length];
    g.font = `${Math.round(size)}px "Patrick Hand", "DejaVu Sans", serif`;
    const w = g.measureText(txt).width, span = W + w + 200, x0 = r4 * span;
    const x = ((x0 + sp * u) % span + span) % span - w - 100;
    g.globalAlpha = fade * (0.55 + 0.4 * r2); g.save(); g.translate(x + w / 2, y + 18 * S(t * 0.8 + i)); g.rotate((r1 - 0.5) * 0.25);
    g.shadowColor = 'rgba(120,160,255,0.8)'; g.shadowBlur = 14; g.fillText(txt, -w / 2, 0); g.restore();
  }
  g.restore();
}
let FORCE_SHOT = null;   // set while a dissolve draws the other side of its cut
const shotIndex = (t) => { if (FORCE_SHOT !== null) return FORCE_SHOT; let i = 0; while (SHOTS && i + 1 < SHOTS.length && SHOTS[i + 1].start <= t) i++; return i; };
// motion blur across motion transitions: S_.transitionBlur = { win (s each side of the cut), samples, shutter (s) }
function blurAt(t) {
  for (const b of S_.blurs || []) if (t >= b.start && t < b.end) return b;   // "blurs": [{ start, end, samples, shutter }]: real motion blur (sub-frames averaged) over a stretch of the video
  const tb = S_.transitionBlur; if (!tb || !SHOTS) return null;
  for (const s of SHOTS) if (s.start > 0 && MOVE_TRANS[TRANS_ALIAS[s.in] || s.in] && Math.abs(t - s.start) <= (tb.win ?? 0.15)) return tb;
  return null;
}
let LAST_CAM = null, SKY = null, SHADOW = null;
function draw3d(t) {
  HIDEP = SHOTS ? SHOTS[shotIndex(t)].hideProps : null;
  const cam = poseAt(t); LAST_CAM = cam;
  if (SHOTS && SHOTS.some(s => s.light)) { // per-shot "light": overrides that hold from that shot on (sun, ambient, exposure) - a different room after a cut
    let lo = null; for (const s of SHOTS.slice(0, shotIndex(t) + 1)) if (s.light) lo = s.light;
    if (lo !== LCUR) {
      LCUR = lo; const L = { ...LBASE, ...(lo || {}) };
      HEMI.intensity = L.ambient; HEMI.diffuse = Color3.FromHexString(L.ambientSky); HEMI.groundColor = Color3.FromHexString(L.ambientGround);
      SUN.direction = new Vector3(...L.keyDir).normalize(); SUN.intensity = L.key; SUN.diffuse = Color3.FromHexString(L.keyColor); SUN.specular = SUN.diffuse.scale(0.6);
      FILL_BASE = { i: L.fill, c: Color3.FromHexString(L.fillColor) }; FILL.intensity = L.fill; FILL.diffuse = FILL_BASE.c.clone();
      RIM.direction = new Vector3(...L.rimDir).normalize(); RIM.intensity = L.rim;
      if (S_.pbr) SUN.specular = SUN.diffuse.clone(); if (PIPE && !S_.pbr) { PIPE.imageProcessing.exposure = L.exposure; if (L.bloom) { PIPE.bloomThreshold = L.bloom.threshold; PIPE.bloomWeight = L.bloom.weight; } }
      if (GLOW && L.glow) GLOW.intensity = L.glow;
      if (S_.pbr && lo?.pbr && DIM) { // a place's own "pbr": { env, envIntensity, key, exposure, bloom } inside its "light"
        const q = { ...S_.pbr, ...lo.pbr }; if (q.env) scene.environmentTexture = ENVS[q.env]; DIM.env = q.envIntensity ?? 1; DIM.key = q.key ?? 2.5; if (PIPE) { PIPE.imageProcessing.exposure = q.exposure ?? 1; if (q.contrast) PIPE.imageProcessing.contrast = q.contrast; if (L.bloom) { PIPE.bloomThreshold = L.bloom.threshold; PIPE.bloomWeight = L.bloom.weight; } }
        for (const [l, v] of [[HEMI, q.hemi], [RIM, q.rim]]) { l.intensity = v || 0; l.setEnabled(!!v); }
      }
      SKY.paint(lo);
    }
  }
  spaceBg(t);
  if (SUN) { const R = SHOTS?.[shotIndex(t)]?.shadowBox ?? S_.shadowBox ?? 30; if (SUN.orthoRight !== R) Object.assign(SUN, { orthoLeft: -R, orthoRight: R, orthoTop: R, orthoBottom: -R, shadowMaxZ: Math.max(160, 80 + 2.5 * R) }); }   // shot "shadowBox": half-size (studs) of the area with shadows
  if (SUN) SUN.position = new Vector3(...cam.target).subtract(SUN.direction.scale(80));
  if (SUN && S_.pbr) tightShadow(SUN, cam.target, SUN.orthoRight);
  if (DIM) { // the world goes dark while the lamps burn brighter: pbr "dim": [[video t, 0..1], ...]
    const k = S_.pbr.dim ? keyed(S_.pbr.dim, t) : 0;
    scene.environmentIntensity = DIM.env * (1 - 0.66 * k); SUN.intensity = DIM.key * (1 - 0.84 * k); scene.fogColor = Color3.Lerp(DIM.fog, new Color3(0.05, 0.07, 0.13), k); for (const [x, l] of DIM.sky) x.level = l * (1 - 0.84 * k);
    if (PIPE) PIPE.imageProcessing.vignetteWeight = DIM.vig + 1.6 * k; for (const [m, c] of DIM.lamp) m.emissiveColor = c.scale(1 + 2.5 * k);
  }
  if (FILL && S_.cameraFill !== false && !(S_.pbr && !S_.pbr.fill)) { // fill from the camera: faces toward the lens never sit in deep shadow; stronger and warmer when the shot looks into the sun
    const fwd = new Vector3(...cam.target).subtract(camera.position).normalize();
    FILL.direction = fwd.add(new Vector3(0, -0.12, 0)).normalize();
    const back = Math.max(0, -Vector3.Dot(SUN.direction.normalize(), fwd));
    FILL.intensity = FILL_BASE.i * (0.85 + 2.2 * back);
    FILL.diffuse = Color3.Lerp(FILL_BASE.c, Color3.FromHexString('#FFE6CC'), 0.6 * back);
  }
  if (PIPE?.depthOfFieldEnabled) { // per-shot "dof": { fStop, focalLength, focus }: focus on the target, a near foreground blurs
    const sd = SHOTS?.[shotIndex(t)]?.dof, D = sd ? { ...DOF_BASE, ...sd } : DOF_BASE;
    PIPE.depthOfField.fStop = D.fStop; PIPE.depthOfField.focalLength = D.focalLength;
    PIPE.depthOfField.focusDistance = (sd?.focus ?? Vector3.Distance(camera.position, new Vector3(...cam.target))) * 1000;   // "focus": studs from the lens
  }
  scene.render();
}
// "impact": { start, end, fps: 24, grow: [t0, t1], fade: [t0, t1], len: [px0, px1], dir: "right", focus: [fx, fy], solid: 0, edge: 40, dark: 24, line: 1.5, band: 6, slide: 14 }: an impact frame. The image turns
// two-tone: black outlines (edges) and dark marks (faces), everything else white; every black mark is dragged into a streak
// along "dir" (away from the hit), growing from len[0] to len[1] px over "grow", then the streaks fade to pure white over
// "fade". Drawn on its own clock ("fps", e.g. 24) with a fresh hand-drawn jitter each drawing.
// "star": { start, end, img, at: [x, y] (frame units), size (fraction of the width), spin (turns) }: the screen goes black and the
// image grows and shrinks (quad in-out) while turning, centred on "at" (e.g. over a character's face)
let STAR_IMG = null;
function drawStar(t) {
  const St = S_.star; if (!St || !STAR_IMG) return;
  const a = parseT(St.start), b = parseT(St.end); if (t < a || t >= b) return;
  const u = (t - a) / (b - a), k = u < 0.5 ? quadIO(u * 2) : quadIO((1 - u) * 2), sz = (St.size ?? 0.5) * W * k;
  out2d.fillStyle = '#000'; out2d.fillRect(0, 0, W, H);
  if (sz < 1) return;
  out2d.save(); out2d.translate((St.at?.[0] ?? 0.5) * W, (St.at?.[1] ?? 0.4) * H); out2d.rotate((St.spin ?? 0.5) * 2 * PI * quadIO(u));
  out2d.drawImage(STAR_IMG, -sz / 2, -sz / 2, sz, sz); out2d.restore();
}
// "sparks": { black: [t0, t1] (screen black), items: [{ start, dur, x, y (frame units), size (fraction of the width), grow }] }:
// small white 4-point stars with long thin points, each one shown for "dur" and growing a little
function drawSparks(t) {
  const Sp = S_.sparks; if (!Sp) return;
  const [a, b] = Sp.black || [0, 0]; if (t < a || t >= b) return;
  out2d.fillStyle = '#000'; out2d.fillRect(0, 0, W, H); out2d.fillStyle = '#fff';
  for (const it of Sp.items || []) {
    const u = (t - it.start) / it.dur; if (u < 0 || u >= 1) continue;
    const R = (it.size ?? 0.06) * W * (1 + (it.grow ?? 0.35) * u), r = R * (it.waist ?? 0.09);
    out2d.save(); out2d.translate(it.x * W, it.y * H); out2d.rotate(it.rot ?? 0); out2d.beginPath();
    for (let k = 0; k < 8; k++) { const ang = k * PI / 4 - PI / 2, rr = k % 2 ? r : R; const px = Math.cos(ang) * rr, py = Math.sin(ang) * rr; k ? out2d.lineTo(px, py) : out2d.moveTo(px, py); }
    out2d.closePath(); out2d.fill(); out2d.restore();
  }
}
const impactOf = (t) => { // "impact" can be a list: each one restarts the effect (e.g. at a hard cut)
  const L = Array.isArray(S_.impact) ? S_.impact : S_.impact ? [S_.impact] : [];
  for (const I of L) { const a = parseT(I.start), b = parseT(I.end); if (t >= a && t < b) return I; } return null; };
function impactT(t) { const I = impactOf(t); if (!I) return t; const a = parseT(I.start), f = I.fps ?? 24; return a + Math.floor((t - a) * f + 1e-6) / f; }
function drawImpact(t) {
  const I = impactOf(t); if (!I) return;
  const ti = impactT(t), step = Math.round((ti - parseT(I.start)) * (I.fps ?? 24));
  const g = I.grow || [parseT(I.start), parseT(I.end)], fd = I.fade || [parseT(I.end), parseT(I.end)], ln = I.len || [24, 700];
  const ug = Math.min(1, Math.max(0, (ti - parseT(g[0])) / Math.max(1e-3, parseT(g[1]) - parseT(g[0]))));
  const uf = Math.min(1, Math.max(0, (ti - parseT(fd[0])) / Math.max(1e-3, parseT(fd[1]) - parseT(fd[0]))));
  if (step < (I.blink ?? 0)) { out2d.fillStyle = step % 2 ? '#000' : '#fff'; out2d.fillRect(0, 0, W, H); return; }   // "blink": first drawings flash white / black
  const id = out2d.getImageData(0, 0, W, H), px = id.data, N = W * H, Lm = new Float32Array(N);
  for (let i = 0; i < N; i++) Lm[i] = 0.299 * px[4 * i] + 0.587 * px[4 * i + 1] + 0.114 * px[4 * i + 2];
  const M = new Uint8Array(N), eT = I.edge ?? 40, dT = I.dark ?? 24;
  for (let y = 1; y < H - 1; y++) for (let x = 1; x < W - 1; x++) {
    const i = y * W + x;
    const gx = Lm[i - W + 1] + 2 * Lm[i + 1] + Lm[i + W + 1] - Lm[i - W - 1] - 2 * Lm[i - 1] - Lm[i + W - 1];
    const gy = Lm[i + W - 1] + 2 * Lm[i + W] + Lm[i + W + 1] - Lm[i - W - 1] - 2 * Lm[i - W] - Lm[i - W + 1];
    if (Math.abs(gx) + Math.abs(gy) > eT * 4 || Lm[i] < dT) M[i] = 1;
  }
  const r = Math.max(1, Math.round(W / 540 * (I.line ?? 1.5)));   // bolder lines: grow every mark by r px
  if (r > 0) { const M2 = new Uint8Array(N); for (let y = r; y < H - r; y++) for (let x = r; x < W - r; x++) { if (!M[y * W + x]) continue;
    for (let dy = -r; dy <= r; dy++) for (let dx = -r; dx <= r; dx++) M2[(y + dy) * W + x + dx] = 1; } M.set(M2); }
  const rnd = (k) => { const v = Math.sin(k * 12.9898 + step * 78.233) * 43758.5453; return v - Math.floor(v); };
  const L0 = ln[0] + (ln[1] - ln[0]) * ug * ug, keep = 1 - uf;   // fading: fewer, shorter streaks
  // Streaks run along rays from "focus" (a point in frame units, e.g. [-0.6, 0.45]: off screen at the left), so every line points
  // at it. Done in polar space: a row is one ray (angle), a column is the distance from the focus; then mapped back to the screen.
  // Without "focus" the rows are the screen rows ("dir": "right" or "left").
  // "focusAt": [{ t, focus }]: from time t the lines aim at that point instead (e.g. a character's head on one shot)
  let fo = I.focus; for (const f of I.focusAt || []) if (ti >= parseT(f.t) - 1e-6) fo = f.focus;
  const radial = Array.isArray(fo);
  let NR, NC, Mp, fx = 0, fy = 0, a0 = 0, da = 1, r0 = 0;
  if (radial) {
    fx = fo[0] * W; fy = fo[1] * H;
    const cs = [[0, 0], [W, 0], [0, H], [W, H]], ang = cs.map(([x, y]) => Math.atan2(y - fy, x - fx)), dist = cs.map(([x, y]) => Math.hypot(x - fx, y - fy));
    const inside = fx >= 0 && fx <= W && fy >= 0 && fy <= H;   // focus on screen: rays all round it
    a0 = inside ? -PI : Math.min(...ang); const a1 = inside ? PI : Math.max(...ang);
    r0 = inside ? 0 : fx < 0 && fy >= 0 && fy <= H ? -fx : Math.min(...dist); const r1 = Math.max(...dist);
    da = 1 / Math.hypot(W / 2 - fx, H / 2 - fy);   // one ray per pixel at the frame centre
    NR = Math.ceil((a1 - a0) / da) + 1; NC = Math.ceil(r1 - r0) + 1; Mp = new Uint8Array(NR * NC);
    for (let j = 0; j < NR; j++) { const c = Math.cos(a0 + j * da), sn = Math.sin(a0 + j * da);
      for (let k = 0; k < NC; k++) { const x = Math.round(fx + (r0 + k) * c), y = Math.round(fy + (r0 + k) * sn);
        if (x >= 0 && x < W && y >= 0 && y < H && M[y * W + x]) Mp[j * NC + k] = 1; } }
  } else {
    NR = H; NC = W; Mp = M;
    if ((I.dir ?? 'right') !== 'right') { Mp = new Uint8Array(N); for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) Mp[y * W + x] = M[y * W + W - 1 - x]; }
  }
  const Op = new Uint8Array(NR * NC);
  // interlaced: bands of "band" rows alternate; a drawing uses only every other band, the next drawing uses the gap bands and replaces
  // the old lines. The first "solid" drawings use every band (no gaps). Each drawing slides its streaks outward ("slide" px per drawing,
  // plus jitter), so they move instead of stretching.
  // Lines: each drawing lays out its own bands (rows) of lines 3-7 px thick with uneven gaps of 1-4 px between them, so the next
  // drawing's lines fall in the old gaps; the first "solid" drawings have no gaps. Each line slides outward ("move", or "slide").
  const slide = I.slide ?? 14, solid = step < (I.blink ?? 0) + (I.solid ?? 0), mvE = I.moveEase ?? 2;   // "solid" drawings come after the blink
  const lines = []; { let y = Math.floor(rnd(991) * 4), li = 0;
    while (y < NR) { const th = I.thick ?? [3, 7], gq = I.gap ?? [1, 4];   // line thickness and gap ranges (px)
      const h = th[0] + Math.floor(rnd(li * 7 + 1) * (th[1] - th[0] + 1)), gp = solid ? 0 : gq[0] + Math.floor(rnd(li * 7 + 2) * (gq[1] - gq[0] + 1));
      lines.push({ y0: y, h, li, gb: 0, ga: gp }); y += h + gp; li++; }
    for (let k = 1; k < lines.length; k++) lines[k].gb = lines[k - 1].ga; }
  for (const Ln of lines) {
    const bi = Ln.li;
    if (uf > 0 && rnd(bi * 3 + 7) > keep) continue;
    const rowL = Math.min(I.maxLen ?? 1e9, L0 * (0.25 + 1.5 * rnd(bi * 11 + 3)) * (0.4 + 0.6 * keep));   // "maxLen": longest line (px)
    const sh = Array.isArray(I.move)   // "move": [px0, px1]: the lines travel outward from where they start, very slow then faster (u^moveEase over "grow")
      ? Math.round((I.move[0] + (I.move[1] - I.move[0]) * Math.pow(I.moveT ? Math.min(1, Math.max(0, (ti - parseT(I.moveT[0])) / Math.max(1e-3, parseT(I.moveT[1]) - parseT(I.moveT[0])))) : ug, mvE)) * (0.7 + 0.6 * rnd(bi + 31)) + 3 * rnd(bi * 5 + 1))
      : Math.round(((step % 3) + 1) * slide * (0.6 + 0.8 * rnd(bi + 31)) + 12 * rnd(bi * 5 + 1));
    // a few lines sit 1-2 px off and tilt -2..2 degrees, never further than half the smaller gap beside them, so lines never touch
    const room = solid ? 0 : Math.floor((Math.min(Ln.gb || 9, Ln.ga || 9) - 1) / 2);
    const wob = room > 0 && rnd(bi * 13 + 5) < 0.35, tn = wob ? Math.tan((rnd(bi * 17) * 4 - 2) * PI / 180) : 0;
    const off0 = wob ? (rnd(bi * 19) < 0.5 ? -1 : 1) * (1 + Math.floor(rnd(bi * 23) * 2)) : 0;
    // "pulse": every other drawing the lines are this much shorter (short, long, short...); "shrink": { from, dur, spread }: the
    // lines get shorter and shorter till they're gone, the ones nearest the impact point first (spread: s of delay across the frame)
    const pul = I.pulse && (step - (I.blink ?? 0)) % 2 ? I.pulse : 1, shr = I.shrink;
    const env = (q) => shr ? 1 - Math.min(1, Math.max(0, (ti - parseT(shr.from) - (shr.spread ?? 0) * q / NC) / (shr.dur ?? 0.5))) : 1;
    const streak = rowL * pul;
    for (let y = Ln.y0; y < Math.min(NR, Ln.y0 + Ln.h); y++) {
      const off = y * NC; let q = 0;
      while (q < NC) {
        if (!Mp[off + q]) { q++; continue; }
        const r0 = q; while (q < NC && Mp[off + q]) q++;
        // "extra": [a, b] px: every line gets its own additional length on top of the streak (fixed per line, so it doesn't flicker)
        const ex = I.extra ? I.extra[0] + (I.extra[1] - I.extra[0]) * rnd(bi * 37 + Math.floor(r0 / 6) * 53) : 0;
        const ml = q - r0, e = env(r0), sk = streak + ex * pul, tot = Math.floor((ml + sk) * e * e);   // whole line (mark + streak) shrinks with e^2
        if (tot < 2) continue;
        for (let k = 0; k < tot; k++) {
          if (k >= ml) { const thin = (k - ml) / Math.max(1, sk); if (rnd(bi * 7 + (k >> 3)) <= thin * thin) continue; }
          const q2 = r0 + k + sh;
          const yy = y + (wob ? Math.max(-room, Math.min(room, Math.round(off0 + tn * k))) : 0);
          if (q2 < NC && yy >= 0 && yy < NR) Op[yy * NC + q2] = 1;
        }
      }
    }
  }
  const out = new Uint8Array(N);
  if (radial) {
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
      const j = Math.round((Math.atan2(y - fy, x - fx) - a0) / da), k = Math.round(Math.hypot(x - fx, y - fy) - r0);
      if (j >= 0 && j < NR && k >= 0 && k < NC && Op[j * NC + k]) out[y * W + x] = 1;
    }
  } else if ((I.dir ?? 'right') !== 'right') { for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) out[y * W + x] = Op[y * W + W - 1 - x]; }
  else out.set(Op);
  for (let i = 0; i < N; i++) { const v = out[i] ? 0 : 255; px[4 * i] = px[4 * i + 1] = px[4 * i + 2] = v; px[4 * i + 3] = 255; }
  out2d.putImageData(id, 0, 0);
}
// Flashback looks, drawn on the finished 3D frame (under the title):
// "ripples": [{ t, len, amp (px) }]: the picture wobbles like water round t (the "going into a memory" effect), strongest at t
// "filters": [{ start, end, css, fade, haze }]: a canvas filter over the picture, e.g. "sepia(0.3)"; "haze" (0-1): a soft cream glow round the edges
// "flashes": [{ t, in, hold, out, color }]: a full-screen flash peaking at t (a camera flash, or a dreamy fade to white); "in": 0 = white at once, "hold" (s) = stays full that long
function drawMemory(t) {
  const copy = () => { if (!BLUR_CANVAS) { BLUR_CANVAS = document.createElement('canvas'); BLUR_CANVAS.width = W; BLUR_CANVAS.height = H; }
    const bc = BLUR_CANVAS.getContext('2d'); bc.clearRect(0, 0, W, H); bc.drawImage(outCanvas, 0, 0); return BLUR_CANVAS; };
  for (const r of S_.ripples || []) {
    const u = 1 - Math.abs(t - parseT(r.t)) / (r.len ?? 0.5); if (u <= 0) continue;
    const a = (r.amp ?? 60) * smooth(u), src = copy(), st = 4;
    for (let y = 0; y < H; y += st) { const o = a * S(y / H * 2 * PI * 4 + t * 14), k = 1 + 2 * a / W; out2d.drawImage(src, 0, y, W, st, W / 2 - W * k / 2 + o, y, W * k, st); }
  }
  for (const f of S_.filters || []) {
    const a = parseT(f.start), b = parseT(f.end); if (t < a || t >= b) continue;
    const src = copy(); out2d.save(); out2d.filter = f.css || 'none'; out2d.drawImage(src, 0, 0); out2d.restore();
    if (f.haze) { const g = out2d.createRadialGradient(W / 2, H / 2, H * 0.28, W / 2, H / 2, H * 0.62); g.addColorStop(0, 'rgba(255,240,214,0)'); g.addColorStop(1, `rgba(255,240,214,${f.haze})`); out2d.fillStyle = g; out2d.fillRect(0, 0, W, H); }
  }
  for (const f of S_.flashes || []) {
    const d = t - parseT(f.t), k = d < 0 ? (f.in === 0 ? 0 : 1 + d / (f.in ?? 0.2)) : Math.min(1, 1 - (d - (f.hold ?? 0)) / (f.out ?? 0.3)); if (k <= 0) continue;
    out2d.globalAlpha = smooth(k); out2d.fillStyle = f.color || '#FFFDF6'; out2d.fillRect(0, 0, W, H); out2d.globalAlpha = 1;
  }
}
// ---------- flashbacks ----------
const layer = (n) => { const L = (layer.c ??= {}); if (!L[n]) { L[n] = document.createElement('canvas'); L[n].width = W; L[n].height = H; } return L[n]; };
// shot "in": "memory" (length "inLen", 0.8 s): a dissolve through the cut with a watery ripple and a warm glow, both sides still moving
function drawDissolve(t) {
  if (!SHOTS) return false;
  const i = SHOTS.findIndex((s, k) => k > 0 && s.in === 'memory' && Math.abs(t - s.start) < (s.inLen ?? 0.8) / 2); if (i < 0) return false;
  const s = SHOTS[i], L = s.inLen ?? 0.8, u = (t - (s.start - L / 2)) / L, a = quadIO(u), bump = Math.sin(PI * u);
  const A = layer('disA'), g = A.getContext('2d');
  FORCE_SHOT = i - 1; draw3d(t); g.clearRect(0, 0, W, H); g.drawImage(glCanvas, 0, 0, W, H); if (SHOTS[i - 1].memory) memoryLook(g, t, SHOTS[i - 1].memory, 1);
  FORCE_SHOT = i; draw3d(t); const Bc = layer('disB'), h = Bc.getContext('2d'); h.clearRect(0, 0, W, H); h.drawImage(glCanvas, 0, 0, W, H); if (s.memory) memoryLook(h, t, s.memory, 1);
  FORCE_SHOT = null;
  h.globalAlpha = 1 - a; h.drawImage(A, 0, 0); h.globalAlpha = 1;
  const amp = (s.ripple ?? 26) * bump, st = 4;                        // ripple: rows slide sideways on a travelling wave
  for (let y = 0; y < H; y += st) { const dx = amp * Math.sin(y / 95 + t * 13) + amp * 0.4 * Math.sin(y / 41 - t * 9), z = 1 + 2 * amp / W; out2d.drawImage(Bc, 0, y, W, st, W / 2 - W * z / 2 + dx, y, W * z, st); }
  out2d.save(); out2d.globalCompositeOperation = 'screen'; out2d.fillStyle = `rgba(255,236,205,${0.55 * bump * bump})`; out2d.fillRect(0, 0, W, H); out2d.restore();
  return true;
}
// shot "memory": true | { sepia 0.22, glow 0.34, haze 0.55, grain 0.05 }: the soft, warm look of a memory (a blurred glow, cream haze closing in on the edges, drifting dust)
function memoryLook(g, t, o, k) {
  o = o === true ? {} : o; const c = g.canvas, T = layer('memT'), q = T.getContext('2d');
  q.filter = `sepia(${(o.sepia ?? 0.22) * k}) saturate(${1 + 0.12 * k}) brightness(${1 + 0.05 * k}) contrast(${1 - 0.05 * k})`; q.clearRect(0, 0, W, H); q.drawImage(c, 0, 0); q.filter = 'none';
  g.clearRect(0, 0, W, H); g.drawImage(T, 0, 0);
  const S1 = layer('memS'), r = S1.getContext('2d'); r.clearRect(0, 0, W, H); r.filter = 'blur(6px) brightness(0.95)'; r.drawImage(T, 0, 0, W / 4, H / 4); r.filter = 'none';   // glow: a small blurred copy, screened back
  g.save(); g.globalCompositeOperation = 'screen'; g.globalAlpha = (o.glow ?? 0.34) * k; g.imageSmoothingQuality = 'high'; g.drawImage(S1, 0, 0, W / 4, H / 4, 0, 0, W, H); g.restore();
  g.save(); g.translate(W / 2, H * 0.48); g.scale(1, H / W * 0.92);
  const v = g.createRadialGradient(0, 0, W * 0.40, 0, 0, W * 0.74); v.addColorStop(0, 'rgba(255,240,214,0)'); v.addColorStop(1, `rgba(255,238,210,${(o.haze ?? 0.55) * k})`); g.fillStyle = v; g.fillRect(-W, -W, 2 * W, 2 * W); g.restore();
  g.save(); for (let i = 0; i < (o.dust ?? 26); i++) { // soft specks of dust floating in the light
    const sp = 0.012 + 0.02 * rand(i + 50), x = ((rand(i) + t * sp * (rand(i + 9) < 0.5 ? -1 : 1)) % 1 + 1) % 1, y = ((rand(i + 20) - t * sp * 0.8) % 1 + 1) % 1, R = 3 + 7 * rand(i + 70);
    const al = 0.30 * k * (0.5 + 0.5 * Math.sin(t * (1 + rand(i + 33)) + i)); g.fillStyle = `rgba(255,248,226,${al})`; g.beginPath(); g.arc(x * W, y * H, R, 0, 2 * PI); g.fill(); }
  g.restore();
}
// "emotes": [{ char, text ("?", "!") or icon: "heart", start, end, at: [dx, dy, dz] (studs from the head centre), size (px), color, spread }]: a mark that pops up by a head and follows it
function drawEmotes(g, t) {
  for (const [i, e] of (S_.emotes || []).entries()) {
    const a = parseT(e.start), b = parseT(e.end); if (t < a || t >= b || !chars[e.char]) continue;
    const c = chars[e.char], n = c.j.neck, chain = []; for (let q = n; q; q = q.parent) chain.unshift(q); chain.forEach(q => q.computeWorldMatrix(true));
    const sc = c.cfg.scale || 1, o = e.at || [0.9, 1.6, 0], u = t - a, vm = camera.getViewMatrix().m, r = o[0] * sc, w = n.getAbsolutePosition().add(new Vector3(vm[0] * r, vm[4] * r + o[1] * sc + (e.rise || 0) * u, vm[8] * r));   // at: [toward the right of the screen, up]
    const s = Vector3.Project(w, B.Matrix.Identity(), scene.getTransformMatrix(), camera.viewport.toGlobal(W, H)); if (s.z < 0 || s.z > 1) continue;
    const k = easeOutBack(Math.min(1, u / 0.28)) * Math.min(1, (b - t) / 0.12), R = e.size ?? 170;
    g.save(); g.translate(s.x, s.y); g.rotate((e.rot ?? 0.14) + 0.10 * Math.sin(t * 5 + i)); g.scale(k, k); g.lineJoin = 'round'; g.shadowColor = 'rgba(0,0,0,0.35)'; g.shadowBlur = 14; g.shadowOffsetY = 5;
    if (e.icon === 'heart') { const h = R / 32; g.beginPath(); for (let j = 0; j <= 60; j++) { const q = j / 60 * 2 * PI; g.lineTo(16 * Math.sin(q) ** 3 * h, -(13 * Math.cos(q) - 5 * Math.cos(2 * q) - 2 * Math.cos(3 * q) - Math.cos(4 * q)) * h); } g.closePath();
      g.fillStyle = e.color || '#F2386A'; g.strokeStyle = '#FFFFFF'; g.lineWidth = R * 0.09; g.stroke(); g.shadowColor = 'transparent'; g.fill(); }
    else { g.font = `900 ${R}px Montserrat`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.strokeStyle = '#1B1B20'; g.lineWidth = R * 0.16; g.strokeText(e.text, 0, 0); g.shadowColor = 'transparent'; g.fillStyle = e.color || '#FFFFFF'; g.fillText(e.text, 0, 0); }
    g.restore();
  }
}
// "echoScreen": [{ start, every: 0.42, count: 5, dur: 1.0, grow: 1.7, alpha: 0.6, at: [0.5, 0.42] }]: the "echo screen". On every echo of a word a see-through copy
// of the picture (captions too) starts at the same size over the screen, grows from "at" (frame units, e.g. the speaker's face) and fades away.
// Several copies overlap. Match "every" to the echo's delay in the sound; "decay": each copy starts that much fainter than the one before.
function drawEchoScreen(t) {
  for (const e of S_.echoScreen ? [].concat(S_.echoScreen) : []) {
    const a = parseT(e.start), ev = e.every ?? 0.42, n = e.count ?? 5, d = e.dur ?? 1.0, [fx, fy] = e.at || [0.5, 0.42]; if (t < a || t >= a + (n - 1) * ev + d) continue;
    const c = layer('echo'), q = c.getContext('2d'); q.clearRect(0, 0, W, H); q.drawImage(outCanvas, 0, 0);
    for (let k = 0; k < n; k++) { // the oldest (biggest, faintest) first
      const u = (t - a - k * ev) / d; if (u < 0 || u >= 1) continue;
      const z = 1 + ((e.grow ?? 1.7) - 1) * (1 - (1 - u) * (1 - u)), al = (e.alpha ?? 0.6) * Math.pow(e.decay ?? 0.88, k) * (1 - u) * Math.min(1, u * d / 0.05);
      out2d.globalAlpha = al; out2d.drawImage(c, fx * W * (1 - z), fy * H * (1 - z), W * z, H * z);
    }
    out2d.globalAlpha = 1;
  }
}
export function renderAt(t) {
  t = impactT(t);
  const tb = blurAt(t), n = tb ? Math.min(S_.draft ? 6 : 99, tb.samples ?? 8) : 1, sh = tb ? (tb.shutter ?? 1 / 30) : 0;
  out2d.clearRect(0, 0, W, H);
  if (drawDissolve(t)) { drawEmotes(out2d, t); drawSkitText(out2d, t); return outCanvas.toDataURL('image/jpeg', 0.93); }
  out2d.imageSmoothingQuality = 'high';   // a draft drawn smaller (--glscale) is scaled up smoothly
  for (let k = 0; k < n; k++) { // running average of sub-frames over the shutter
    let u = n > 1 ? t + sh * (k / (n - 1) - 0.5) : t; if (tb?.start !== undefined) u = Math.min(tb.end - 1e-4, Math.max(tb.start + 1e-4, u));   // never a sub-frame from the other side of a cut
    draw3d(u);
    out2d.globalAlpha = 1 / (k + 1); out2d.drawImage(glCanvas, 0, 0, W, H);
  }
  out2d.globalAlpha = 1;
  const cam = LAST_CAM;

  if (cam?.whip && S_.motionBlur !== false && (!S_.motionBlurOn || S_.motionBlurOn === cam.whip.side)) { // motionBlurOn: 'in' = only as the camera lands in the new shot // camera motion blur: a turning camera smears the image along the turn
    const fps = S_.fps || 30, fpx = (H / 2) / Math.tan(cam.fov * PI / 360), len = Math.min(260, cam.whip.v / fps * fpx * (S_.motionBlur ?? 1)), hz = cam.whip.dir === 'right' || cam.whip.dir === 'left';
    if (len > 2) {
      if (!BLUR_CANVAS) { BLUR_CANVAS = document.createElement('canvas'); BLUR_CANVAS.width = W; BLUR_CANVAS.height = H; }
      const bc = BLUR_CANVAS.getContext('2d'); bc.clearRect(0, 0, W, H); bc.drawImage(outCanvas, 0, 0);
      const n = Math.min(64, Math.max(4, Math.ceil(len / 4)));
      for (let k = 1; k < n; k++) { const o = (k / (n - 1) - 0.5) * len; out2d.globalAlpha = 1 / (k + 1); out2d.drawImage(BLUR_CANVAS, hz ? o : 0, hz ? 0 : o); }
      out2d.globalAlpha = 1;
    }
  }
  if (SHOTS) { // white flash transition
    let i = 0; while (i + 1 < SHOTS.length && SHOTS[i + 1].start <= t) i++;
    const sh = SHOTS[i], nx = SHOTS[i + 1], [a, b] = TRANS_LEN.white; let wh = 0;
    if (nx?.in === 'white' && nx.start - t < a) wh = smooth(1 - (nx.start - t) / a);
    if (sh.in === 'white' && t - sh.start < b) wh = Math.max(wh, 1 - smooth((t - sh.start) / b));
    if (wh > 0) { out2d.fillStyle = `rgba(250,250,250,${wh * 0.95})`; out2d.fillRect(0, 0, W, H); }
  }
  drawMemory(t);
  if (curShot(t)?.memory) memoryLook(out2d, t, curShot(t).memory, 1);
  floatMath(out2d, t);
  drawEmotes(out2d, t);
  drawOverlays(out2d, t);
  drawSkitText(out2d, t);
  const aw = activeWord(TL.lines, t);
  if (S_.captions !== false) drawSubtitle(out2d, aw, t, aw ? (S_.characters?.[aw.char]?.subtitleColor || '#FFFFFF') : '#fff');
  drawEchoScreen(t);
  drawImpact(t);   // last: the title and captions turn two-tone too (white text would vanish on the white)
  drawStar(t);
  drawSparks(t);
  return outCanvas.toDataURL('image/jpeg', 0.93);
}

// Staging check: characters standing in each other or inside props, sampled over the whole timeline.
// Returns [{t0, t1, what}] intervals. Run: node scripts/render.mjs shorts/<name> --check
// Body parts going into props: every body part (and accessory) of every character against every prop, as oriented boxes,
// sampled over the whole video. Returns the overlaps deeper than tol: [{what, t0, t1, depth}] (depth = max overlap in studs).
export function checkContacts(step = 1 / 15, tol = 0.05) {
  const obb = (m) => {
    const bb = m.getBoundingInfo().boundingBox, W = m.getWorldMatrix(), e = bb.extendSize;
    const ax = [new Vector3(1, 0, 0), new Vector3(0, 1, 0), new Vector3(0, 0, 1)].map(v => Vector3.TransformNormal(v, W));
    return { c: Vector3.TransformCoordinates(bb.center, W), h: [ax[0].length() * e.x, ax[1].length() * e.y, ax[2].length() * e.z], u: ax.map(v => v.normalize()) };
  };
  const depth = (A, Bx) => {
    const L = [...A.u, ...Bx.u]; for (const a of A.u) for (const b of Bx.u) { const c = Vector3.Cross(a, b); if (c.length() > 1e-3) L.push(c.normalize()); }
    const d = Bx.c.subtract(A.c); let min = Infinity;
    for (const l of L) {
      const o = A.h.reduce((s, h, i) => s + h * Math.abs(Vector3.Dot(A.u[i], l)), 0) + Bx.h.reduce((s, h, i) => s + h * Math.abs(Vector3.Dot(Bx.u[i], l)), 0) - Math.abs(Vector3.Dot(d, l));
      if (o <= 0) return 0; if (o < min) min = o;
    }
    return min;
  };
  const found = new Map(), label = (p) => p.id || `prop ${PROPS.indexOf(p)} [${p.size.map(v => +v.toFixed(2)).join('x')} @ ${p.pos.map(v => +v.toFixed(2)).join(',')}]`;
  for (let t = 0; t <= TL.duration + 1e-6; t += step) {
    poseAt(t); updateWorld();
    const props = PROPS.filter(p => p.m.isEnabled() && !p.water && !p.decal && !p.noContact);   // "noContact": loose bits meant to touch (letters, petals)
    const LIMBS = ['head', 'torso', 'larm', 'rarm', 'lleg', 'rleg'], note = (k, dp) => { let r = found.get(k); if (r && t - r.t1 > 2.5 * step) { found.set(k + ` (${found.size})`, r); found.delete(k); r = null; } if (r) { r.t1 = t; r.depth = Math.max(r.depth, dp); r.last = dp; } else found.set(k, { t0: t, t1: t, depth: dp, last: dp }); };
    const limbs = Object.entries(chars).filter(([, c]) => c.root.isEnabled()).map(([id, c]) => c.root.getChildMeshes(false).filter(m => LIMBS.includes(m.name.slice(id.length))).map(m => [m.name, obb(m)]));   // one character's limbs in another's
    limbs.forEach((P, i) => limbs.slice(i + 1).forEach(Q => P.forEach(([n, A]) => Q.forEach(([k, C]) => { const dp = depth(A, C); if (dp > tol) note(`${n} in ${k}`, dp); }))));
    for (const b of S_.contactBoxes || []) { const C = { c: new Vector3(...b.pos), h: b.size.map(v => v / 2), u: [new Vector3(1, 0, 0), new Vector3(0, 1, 0), new Vector3(0, 0, 1)] }; limbs.forEach(P => P.forEach(([n, A]) => { const dp = depth(A, C); if (dp > tol) note(`${n} in ${b.id}`, dp); })); }   // "contactBoxes": [{ id, size, pos }]: solid places inside a model that is one big mesh
    for (const id in chars) {
      const c = chars[id]; if (!c.root.isEnabled()) continue;
      for (const m of c.root.getChildMeshes(false)) {
        if (!m.getTotalVertices() || !m.isEnabled() || m === c.faceMesh || m.name.includes('btn')) continue;
        const A = obb(m), part = m.name.slice(id.length);
        for (const p of props) {
          if (p.cloth) continue;
          for (const pm of (p.model ? p.m.getChildMeshes(false) : [p.m])) {
            if (!m.getBoundingInfo().boundingBox.intersectsMinMax(pm.getBoundingInfo().boundingBox.minimumWorld, pm.getBoundingInfo().boundingBox.maximumWorld)) continue;
            const dp = depth(A, obb(pm)); if (dp <= tol) continue;
            const k = `${id}.${part} in ${label(p)}`, r = found.get(k);
            if (r) { r.t1 = t; r.depth = Math.max(r.depth, dp); r.last = dp; } else found.set(k, { t0: t, t1: t, depth: dp, last: dp });
          }
        }
      }
    }
  }
  return [...found.entries()].map(([k, r]) => ({ what: k, t0: +r.t0.toFixed(2), t1: +r.t1.toFixed(2), depth: +r.depth.toFixed(3), last: +r.last.toFixed(3) }));
}
// world bounding boxes of every body part at time t (for checking poses against props): {"noob.lleg": [min, max], ...}
export function debugParts(t) {
  poseAt(t); updateWorld(); const out = {};
  for (const id in chars) for (const m of chars[id].root.getChildMeshes(false)) if (m.getTotalVertices()) {
    const bb = m.getBoundingInfo().boundingBox; out[m.name] = [bb.minimumWorld.asArray().map(v => +v.toFixed(2)), bb.maximumWorld.asArray().map(v => +v.toFixed(2)), Vector3.TransformNormal(new Vector3(0, -1, 0), m.getWorldMatrix()).normalize().asArray().map(v => +v.toFixed(2))];   // min, max, the part's 'down' direction
  }
  return out;
}
export function checkScene(step = 0.1) {
  const ids = Object.keys(chars), found = new Map();
  const add = (k, t) => { const r = found.get(k); if (r && t - r.t1 <= step * 1.5) r.t1 = t; else if (!r) found.set(k, { t0: t, t1: t }); else found.set(k + '#' + t, { t0: t, t1: t }); };
  const solid = PROPS.filter(p => !p.glow && !p.child && p.alpha === undefined && !p.noCollide && !p.floor);
  for (let t = 0; t <= TL.duration; t += step) {
    const P = {}; for (const id of ids) P[id] = charPos(id, t);
    for (let i = 0; i < ids.length; i++) for (let j = i + 1; j < ids.length; j++) {
      const a = P[ids[i]], b = P[ids[j]];
      if (Math.abs(a.y - b.y) > 3) continue;
      const r = 1.05 * ((chars[ids[i]].cfg.scale || 1) + (chars[ids[j]].cfg.scale || 1));
      if (Math.hypot(a.x - b.x, a.z - b.z) < r) add(`${ids[i]} overlaps ${ids[j]}`, t);
    }
    for (const id of ids) {
      const c = P[id], sc = chars[id].cfg.scale || 1;
      for (const p of solid) {
        if (p.show && (t < p.show[0] || t >= p.show[1])) continue;
        const q = (p.keys || p.fall) ? propState(p, t).pos : p.pos, hs = p.size.map(v => v / 2);
        const rot = Math.abs(Math.sin(p.rotY || 0)) > 0.7; const hx = rot ? hs[2] : hs[0], hz = rot ? hs[0] : hs[2];
        const top = q[1] + hs[1], bot = q[1] - hs[1];
        if (top <= c.y + 0.06 || bot >= c.y + 5 * sc) continue; // floor under the feet, or above the head
        const dx = Math.max(0, Math.abs(c.x - q[0]) - hx), dz = Math.max(0, Math.abs(c.z - q[2]) - hz);
        if (Math.hypot(dx, dz) < 0.75 * sc) add(`${id} inside prop ${p.id || ''}[${p.size.join('x')} @ ${q.map(v => v.toFixed(1)).join(',')}]${top < c.y + 1 ? ' (feet sunk ' + (top - c.y).toFixed(2) + ')' : ''}`, t);
      }
    }
  }
  return [...found.entries()].map(([k, r]) => ({ what: k.split('#')[0], t0: +r.t0.toFixed(1), t1: +r.t1.toFixed(1) }));
}

// View check, every frame: is the shot's subject (focus character's face, the wrist button, or the focus prop/point)
// inside the frame, not blocked by anything, and is the focus character's face turned toward the camera?
// Also reports, per frame, the screen position of each visible character's torso and head (for colour checks on the video).
// world matrices in parent-before-child order (without a render, Babylon's cached parent matrices go stale)
function updateWorld() {
  const depth = (n) => { let d = 0; for (let x = n.parent; x; x = x.parent) d++; return d; };
  const all = [...scene.transformNodes, ...scene.meshes].sort((a, b) => depth(a) - depth(b));
  for (const n of all) { n.computeWorldMatrix(true); if (n.refreshBoundingInfo && n.getTotalVertices?.() > 0 && !n.skeleton) n.getBoundingInfo().update(n.getWorldMatrix()); }
}
const ownerOf = (m) => { for (let x = m; x; x = x.parent) for (const id in chars) if (chars[id].root === x) return id; return null; };
const VP = new B.Viewport(0, 0, 1, 1);
const project = (v) => { const p = Vector3.Project(v, B.Matrix.Identity(), scene.getTransformMatrix(), VP); return [p.x, p.y, p.z]; };
const pickable = (m) => m.isEnabled() && m.isVisible && m.isPickable && m.name !== 'sky' && !m.name.startsWith('mote') && (m.material?.alpha ?? 1) > 0.5 && m.getTotalVertices() > 0;
// pose the scene at t and list what is wrong with the view: subject out of frame, blocked, face turned away, camera inside a prop
// all meshes of a prop group (a prop and the props parented to it) and their world bounding box
function propGroup(pr) {
  const ms = [pr.m, ...pr.m.getChildMeshes(false)];
  let mn = new Vector3(1e9, 1e9, 1e9), mx = new Vector3(-1e9, -1e9, -1e9);
  for (const m of ms) { const bb = m.getBoundingInfo().boundingBox; mn = Vector3.Minimize(mn, bb.minimumWorld); mx = Vector3.Maximize(mx, bb.maximumWorld); }
  return { ms, mn, mx };
}
// Is a character or prop clearly visible from the camera right now? whole: the full body (else the head only).
// Returns a list of problems (empty = clearly visible).
const isWater = (m) => m.name.startsWith('water') || PROPS.some(p => p.water && p.m === m);
// too far into the fog to read clearly: past a third of the way from where the fog starts to where it's full
let MIN_BODY = 0.2; // smallest whole body, as a share of frame height; lower while a shot must also hold something big
const fogged = (v) => scene.fogMode === B.Scene.FOGMODE_LINEAR && Vector3.Distance(v, camera.position) > scene.fogStart + 0.33 * (scene.fogEnd - scene.fogStart);
function viewProblems(id, whole = true) {
  const cp = camera.position, out = [];
  const inFrame = (v, m = 0.02) => { const [x, y, z] = project(v); return z > 0 && z < 1 && x > m && x < 1 - m && y > m && y < 1 - m; };
  const hitBy = (pt) => { const d = pt.subtract(cp), L = d.length(), h = scene.pickWithRay(new B.Ray(cp, d.normalize(), L - 0.08), pickable); return h?.hit ? h.pickedMesh : null; };
  const c = chars[id];
  if (c) {
    if (!c.root.isEnabled()) return ['hidden'];
    const part = (n) => scene.getMeshByName(id + n), hb = c.faceMesh.parent && part('head').getBoundingInfo().boundingBox;
    const nm = c.j.neck.getWorldMatrix(), sideV = Vector3.TransformNormal(new Vector3(1, 0, 0), nm).normalize(), sc = c.cfg.scale || 1;
    let topY = hb.maximumWorld.y; for (const m of c.root.getChildMeshes(false)) if (m.name.startsWith(id + 'acc') && !m.metadata?.faceWear && m.parent === c.j.neck) topY = Math.max(topY, m.getBoundingInfo().boundingBox.maximumWorld.y);
    const hc = hb.centerWorld;
    const pts = [['head', hc], ['head top', new Vector3(hc.x, topY, hc.z)], ['chin', new Vector3(hc.x, hb.minimumWorld.y, hc.z)],
      ['head side', hc.add(sideV.scale(0.6 * sc))], ['head side', hc.add(sideV.scale(-0.6 * sc))]];
    if (whole === 'upper') { const m = part('torso'); if (m) pts.push(['torso', m.getBoundingInfo().boundingBox.centerWorld]); }
    else if (whole) for (const n of ['torso', 'larm', 'rarm', 'lleg', 'rleg']) { const m = part(n); if (m) pts.push([n, m.getBoundingInfo().boundingBox.centerWorld]); }
    if (whole === true) { const lb = part('lleg')?.getBoundingInfo().boundingBox; if (lb) pts.push(['feet', new Vector3(lb.centerWorld.x, lb.minimumWorld.y, lb.centerWorld.z)]); }
    if (fogged(hc)) out.push(`${id} lost in fog`);
    const off = [...new Set(pts.filter(([, v]) => !inFrame(v)).map(([n]) => n))];
    if (off.length) out.push(`${id} cut off (${off.join(', ')})`);
    { // big enough to read: the whole body at least a fifth of the frame height, a head at least a tenth
      const ps = pts.filter(([n]) => whole === true ? (n === 'head top' || n === 'feet') : (n === 'head top' || n === 'chin')).map(([, v]) => project(v));
      const hgt = ps.length === 2 ? Math.hypot((ps[0][0] - ps[1][0]) * 9 / 16, ps[0][1] - ps[1][1]) : 1; // screen length, so a body seen from above counts too
      if (hgt < (whole === true ? MIN_BODY : 0.1)) out.push(`${id} too small (${(hgt * 100).toFixed(0)}% of frame height)`);
    }
    for (const [n, v] of pts) {
      if (n === 'head top' || n === 'feet' || n === 'chin' || !inFrame(v)) continue;
      const m = hitBy(n === 'head' || n === 'head side' ? v.add(cp.subtract(v).normalizeToNew().scale(0.7 * (c.cfg.scale || 1))) : v); if (!m) continue;
      const o = ownerOf(m);
      if (o === id && !((n === 'head' || n === 'head side') && /(l|r)arm$/.test(m.name))) continue; // own body is fine, except an arm over the head
      if ((n === 'lleg' || n === 'rleg' || isWater(m)) && !o) continue;
      if (!o && PROPS.some(p => p.glow && p.m === m)) continue; // fire, splash and light effects don't hide anyone // legs behind a table or bench, or anything under water, are fine
      out.push(`${id} ${n} blocked by ${o ? o + ' ' + m.name.slice(o.length) : (PROPS.find(p => p.m === m)?.id || m.name)}`);
    }
    return out;
  }
  const pr = id && PROPS.find(p => p.id === id);
  if (!pr) return [];
  if (fogged(propGroup(pr).mn.add(propGroup(pr).mx).scale(0.5))) return [`${id} lost in fog`];
  if (!pr.m.isEnabled()) return [`${id} not shown`];
  const { ms, mn, mx } = propGroup(pr), ctr = mn.add(mx).scale(0.5), pts = [ctr];
  for (const sx of [-1, 1]) for (const sy of [-1, 1]) for (const sz of [-1, 1]) pts.push(ctr.add(new Vector3(sx * (mx.x - mn.x), sy * (mx.y - mn.y), sz * (mx.z - mn.z)).scale(0.3)));
  const pj = pts.map(v => project(v)), inside = pj.filter(([x, y, z]) => z > 0 && z < 1 && x > 0.02 && x < 0.98 && y > 0.02 && y < 0.98).length;
  if (inside < (Math.max(...pr.size) > 10 ? 5 : 7)) { out.push(`${id} out of frame`); return out; } // a big thing (bus, river, house fire) may run off the edges
  const xs = pj.map(p => p[0]), ys = pj.map(p => p[1]), w = Math.max(...xs) - Math.min(...xs), h = Math.max(...ys) - Math.min(...ys);
  if (h < 0.09 && w < 0.16) out.push(`${id} too small (${(h * 100).toFixed(0)}% of frame height)`);
  const grown = new B.BoundingBox(mn.subtract(new Vector3(0.6, 0.6, 0.6)), mx.add(new Vector3(0.6, 0.6, 0.6))); // parts touching it (bus windows, the roof a flame sits in) are part of it
  let blocked = 0; for (const v of pts) { const m = hitBy(v); if (m && !ms.includes(m) && !isWater(m) && !(!ownerOf(m) && B.BoundingBox.Intersects(grown, m.getBoundingInfo().boundingBox))) blocked++; } // under the water line is fine }
  if (blocked > 3) out.push(`${id} blocked (${blocked}/9 points)`);
  return out;
}
// pose the scene at t and list what is wrong with the view: the focus not clearly visible, the wrist button hidden, camera inside a prop
function frameIssues(t) {
  poseAt(t); scene.updateTransformMatrix(true); updateWorld();
  let i = 0; while (i + 1 < SHOTS.length && SHOTS[i + 1].start <= t) i++;
  const sh = SHOTS[i], cp = camera.position.clone(), issues = [];
  const nx = SHOTS[i + 1]; if ((sh.in && t - sh.start < 0.25) || (nx?.in && nx.start - t < 0.2)) return { i, sh, cp, issues }; // mid-transition
  MIN_BODY = sh.type === 'establish' || (sh.require || []).some(id => { const p = PROPS.find(q => q.id === id); return p && Math.max(...p.size) > 6; }) ? 0.12 : 0.2;
  const under = (m, j) => { for (let x = m; x; x = x.parent) if (x === j) return true; return false; };
  for (const p of PROPS) if (!p.glow && p.alpha === undefined && p.m.isEnabled() && p.m.getBoundingInfo && p.m.getBoundingInfo().boundingBox.intersectsPoint(cp)) { issues.push(`camera inside ${p.id || p.m.name}`); break; }
  if (sh.type === 'wrist' && chars[sh.track]?.btnMesh) {
    const bm = chars[sh.track].btnMesh, bp = bm.getAbsolutePosition(), [x, y, z] = project(bp);
    if (!chars[sh.track].root.isEnabled()) issues.push('button owner hidden');
    if (z < 0 || z > 1 || x < 0.08 || x > 0.92 || y < 0.06 || y > 0.9) issues.push('button out of frame');
    else { const pt = bp.add(cp.subtract(bp).normalize().scale(0.1)), d = pt.subtract(cp), hit = scene.pickWithRay(new B.Ray(cp, d.normalizeToNew(), d.length() - 0.05), pickable);
      if (hit?.hit && !under(hit.pickedMesh, chars[sh.track].j.lsh)) issues.push(`button blocked by ${ownerOf(hit.pickedMesh) || hit.pickedMesh.name}`); }
    const nrm = Vector3.TransformNormal(new Vector3(0, 1, 0), bm.getWorldMatrix()).normalize();
    if (Vector3.Dot(nrm, cp.subtract(bp).normalize()) < 0.2) issues.push('button faces away');
  } else if (typeof sh.focus === 'string' && (chars[sh.focus] || PROPS.some(p => p.id === sh.focus))) {
    const whole = WHOLE_BODY.has(sh.type) ? true : UPPER_BODY.has(sh.type) ? 'upper' : false, big = sh.type === 'top' || sh.type === 'establish';
    issues.push(...(big ? viewProblems(sh.focus, true).filter(s => !/cut off|(arm|leg) blocked/.test(s)) : viewProblems(sh.focus, whole)));
  } else if (sh.focus !== undefined) {
    const fp = focusPos(sh.focus, t), [x, y, z] = project(new Vector3(fp.x, fp.y + 1, fp.z));
    if (z < 0 || z > 1 || x < 0 || x > 1 || y < 0 || y > 1) issues.push('focus point out of frame');
  }
  for (const id of sh.require || []) issues.push(...viewProblems(id, true).filter(x => !/not shown$/.test(x)).map(x => 'needs ' + x)); // an item not there yet (a splash before the hit) can't be asked for
  return { i, sh, cp, issues };
}

// Auto framing: score every shot on a few sample frames; when the subject is not clearly seen, try other sides, angles,
// distances, heights (and for wrist shots, other offsets), then other shot types, and keep the best. Off with "autoFrame": false.
const ALT_TYPES = ['medium', 'close', 'wide', 'low', 'side', 'face'];
function assignShows() { // each thing a line mentions ("show") is required in one of the line's shots: the one it's the focus of, else the longest one it is present in
  const lineOf = (t) => { let li = -1; TL.lines.forEach((l, k) => { if (l.start <= t + 0.05) li = k; }); return li; };
  const present = (id, t) => { const pr = PROPS.find(p => p.id === id); return !pr?.show || (t >= pr.show[0] && t < pr.show[1]); };
  (S_.dialogue || []).forEach((d, li) => {
    const idx = SHOTS.map((s, i) => i).filter(i => lineOf(SHOTS[i].start + 0.01) === li);
    for (const id of d.show || []) {
      if (idx.some(i => SHOTS[i].focus === id)) continue;
      let best = null, bestLen = 0;
      for (const i of idx) {
        if (SHOTS[i].type === 'wrist') continue;
        const a = SHOTS[i].start, b = SHOTS[i + 1]?.start ?? TL.duration, n = [0.1, 0.3, 0.5, 0.7, 0.9].filter(u => present(id, a + u * (b - a))).length;
        const len = (b - a) * n / 5 / (1 + 2 * (SHOTS[i].require?.length || 0)) * (SHOTS[i].pos ? 10 : 1); // spread items over the line's shots; a hand-placed camera was placed for them
        if (n >= 1 && len > bestLen) { best = i; bestLen = len; }
      }
      if (best !== null) (SHOTS[best].require ??= []).push(id);
    }
  });
}
function autoFrame() {
  AUTOFRAME_LOG = [];
  assignShows();
  for (let i = 0; i < SHOTS.length; i++) {
    const orig = SHOTS[i], end = SHOTS[i + 1]?.start ?? TL.duration;
    if (orig.pos || orig.fixed || ((orig.type === 'establish' || orig.type === 'top') && !orig.require?.length)) continue;
    const ts = [0.03, 0.15, 0.27, 0.39, 0.5, 0.62, 0.74, 0.86, 0.97].map(u => orig.start + u * (end - orig.start - 0.034));
    const score = (shot) => { SHOTS[i] = shot; let n = 0; for (const t of ts) { const k = frameIssues(t).issues.length; n += k ? 100 + k : 0; } return n; }; // bad frames first, then how many problems
    let best = orig, bestS = score(orig);
    if (!bestS) { SHOTS[i] = orig; continue; }
    const base = { start: orig.start, type: orig.type, focus: orig.focus, tweak: orig.tweak, push: orig.push, move: orig.move, in: orig.in, track: orig.track, shake: orig.shake, handheld: orig.handheld, require: orig.require };
    const make = (o) => { const s = { ...base, ...o }; return { ...s, ...shotCam(s, i) }; };
    const cands = [];
    if (orig.type === 'wrist') {
      for (const wSide of [0.9, -0.9, 0, 1.8, -1.8]) for (const wUp of [0.9, 2.2, -0.4]) for (const wDist of [4.2, 3.0]) cands.push(make({ wSide, wUp, wDist }));
      for (const type of ['close', 'medium']) cands.push(make({ type }));
    } else {
      const types = [orig.type, ...(orig.type === 'two' ? ['medium'] : []), ...ALT_TYPES.filter(t => t !== orig.type)];
      for (const type of types) for (const side of [-1, 1]) for (const angMul of [1, 0.4, 1.6, 0]) for (const distMul of [1, 0.75, 1.35]) for (const dy of [0, -1.2, 1.2]) {
        cands.push(make({ type, side, angMul, distMul, dy }));
      }
      if (orig.require?.length || !chars[orig.focus]) { // frame the focus and the required things together: aim between them, from around the circle, pulled back
        const t0 = orig.start + 0.3 * (end - orig.start), ids = [orig.focus, ...(orig.require || [])].filter(x => typeof x === 'string' && (chars[x] || PROPS.some(p => p.id === x)));
        const pts = ids.map(id => { if (chars[id]) { const q = charPos(id, t0); return [q.x, q.y + 2.5, q.z]; } const g = propGroup(PROPS.find(p => p.id === id)); const c = g.mn.add(g.mx).scale(0.5); return [c.x, c.y, c.z]; });
        if (pts.length) {
          const mid = [0, 1, 2].map(k => pts.reduce((a, p) => a + p[k], 0) / pts.length);
          const spread = Math.max(4, ...pts.map(p => Math.hypot(p[0] - mid[0], p[1] - mid[1], p[2] - mid[2]) * 2));
          const sizes = ids.map(id => chars[id] ? 6 : Math.max(...PROPS.find(p => p.id === id).size));
          const span = Math.max(spread, ...sizes);
          for (let a = 0; a < 12; a++) for (const dm of [1.6, 2.3, 3.2]) for (const hm of [0.15, 0.45]) {
            const ang = a * PI / 6, d = span * dm, pos = [mid[0] + Math.sin(ang) * d, mid[1] + d * hm, mid[2] + Math.cos(ang) * d];
            cands.push({ ...base, type: 'wide', pos, target: mid, fov: 42, from: { pos, target: mid, fov: 42, roll: 0 }, to: { pos: [pos[0] + (mid[0] - pos[0]) * 0.06, pos[1] + (mid[1] - pos[1]) * 0.06, pos[2] + (mid[2] - pos[2]) * 0.06], target: mid, fov: 42, roll: 0 }, track: null, base: { x: 0, y: 0, z: 0 } });
          }
        }
      }
    }
    for (const c of cands) { const sc = score(c); if (sc < bestS) { best = c; bestS = sc; if (!sc) break; } }
    SHOTS[i] = best;
    AUTOFRAME_LOG.push({ shot: i, t: +orig.start.toFixed(2), was: orig.type, now: best.type + (best.focus !== orig.focus ? ' on ' + best.focus : ''), ok: bestS === 0, left: Math.round(bestS / 100) });
  }
}
let AUTOFRAME_LOG = [], SHOWN = {}, DOF_BASE = null;
// things each line mentions (dialogue "show": [ids]): how many of the line's frames show them clearly
export const shownLog = () => Object.values(SHOWN);
export const autoFrameLog = () => AUTOFRAME_LOG;
export function debugFrame(t) {
  const r = frameIssues(t), c = chars[r.sh.focus];
  if (r.sh.require?.length) return { issues: r.issues, shot: r.i, type: r.sh.type, cam: camera.position.asArray(), tgt: camera.getTarget().asArray(), pos: r.sh.pos, req: r.sh.require.map(id => { const pr = PROPS.find(p => p.id === id); if (!pr) return id; const g = propGroup(pr); return { id, en: pr.m.isEnabled(), n: g.ms.length, mn: g.mn.asArray(), mx: g.mx.asArray(), pj: project(g.mn.add(g.mx).scale(0.5)) }; }) };
  if (r.sh.type === 'wrist') { const bm = chars[r.sh.track].btnMesh, bp = bm.getAbsolutePosition(), cp = camera.position, d = bp.subtract(cp); const hs = scene.multiPickWithRay(new B.Ray(cp, d.normalizeToNew(), d.length() + 0.2), pickable).map(h => h.pickedMesh.name + '@' + h.distance.toFixed(2)); return { issues: r.issues, track: r.sh.track, bp: bp.asArray().map(v => +v.toFixed(2)), cam: cp.asArray().map(v => +v.toFixed(2)), proj: project(bp).map(v => +v.toFixed(2)), dist: d.length().toFixed(2), hits: hs, enabledMe: chars.me.root.isEnabled() }; }
  if (!c) return r.issues;
  const fc = c.faceMesh.getBoundingInfo().boundingBox.centerWorld.clone(), fwd = Vector3.TransformNormal(new Vector3(0, 0, 1), c.j.neck.getWorldMatrix()).normalize();
  const hp = c.j.neck.getAbsolutePosition(), cp = camera.position; const tp = fc.add(fwd.scale(0.35)), dd = tp.subtract(cp), hh = scene.pickWithRay(new B.Ray(cp, dd.normalizeToNew(), dd.length() - 0.05), pickable); r.hit = hh?.hit ? hh.pickedMesh.name + '@' + hh.distance.toFixed(2) + '/' + dd.length().toFixed(2) : 'none';
  const upv = Vector3.TransformNormal(new Vector3(0, 1, 0), c.j.neck.getWorldMatrix()).normalize(); return { up: upv.asArray().map(v => +v.toFixed(2)), camUp: Vector3.TransformNormal(new Vector3(0, 1, 0), camera.getWorldMatrix()).normalize().asArray().map(v => +v.toFixed(2)), issues: r.issues, hit: r.hit, shot: r.i, type: r.sh.type, fc: fc.asArray().map(v => +v.toFixed(2)), neck: hp.asArray().map(v => +v.toFixed(2)), fwd: fwd.asArray().map(v => +v.toFixed(2)), cam: cp.asArray().map(v => +v.toFixed(2)), proj: project(fc).map(v => +v.toFixed(2)), root: c.root.position.asArray() };
}

export function checkView(fps = 30) {
  SHOWN = {};
  const out = [], n = Math.round(TL.duration * fps);
  const owner = ownerOf, proj = project;
  for (let f = 0; f < n; f++) {
    const t = f / fps, { i, sh, cp, issues } = frameIssues(t);
    let li = -1; TL.lines.forEach((l, k) => { if (l.start <= t + 0.05) li = k; });
    const r = { f, t: +t.toFixed(3), shot: i, type: sh.type, focus: Array.isArray(sh.focus) ? 'point' : sh.focus, line: li, issues };
    for (const id of S_.dialogue?.[li]?.show || []) { const k = li + ':' + id; SHOWN[k] ??= { line: li, id, frames: 0, clear: 0, why: {} }; SHOWN[k].frames++;
      const pb = viewProblems(id, true); if (!pb.length) SHOWN[k].clear++; else for (const w of pb) { const ww = w.replace(/\(.*\)/, '').trim(); SHOWN[k].why[ww] = (SHOWN[k].why[ww] || 0) + 1; } }
    r.vis = {};
    for (const id in chars) { const ch = chars[id]; if (!ch.root.isEnabled()) continue;
      const hd = ch.faceMesh.getBoundingInfo().boundingBox.centerWorld, ts = ch.j.root.getAbsolutePosition().add(new Vector3(0, 0.0, 0));
      const torso = Vector3.TransformCoordinates(new Vector3(0, 0, 0.45), ch.j.root.getWorldMatrix());
      const pr = [proj(torso), proj(hd)];
      if (pr.some(p => p[2] < 0 || p[2] > 1 || p[0] < 0 || p[0] > 1 || p[1] < 0 || p[1] > 1)) continue;
      const vis = [torso, hd].map(pt => { const d = pt.subtract(cp), L = d.length(), h = scene.pickWithRay(new B.Ray(cp, d.normalize(), L + 0.6), pickable); return h?.hit && owner(h.pickedMesh) === id ? h.pickedMesh.name : null; });
      r.vis[id] = pr.map((p, k) => vis[k] ? [+p[0].toFixed(4), +p[1].toFixed(4), vis[k]] : null);
    }
    out.push(r);
  }
  return out;
}

// ---------- live view (src/live.html) and environment maker (scripts/make-env.mjs) ----------
/** draw one frame straight to the WebGL canvas (no captions, no sub-frames) */
export const liveFrame = (t) => draw3d(t);
/** the handles a debug panel turns */
export const lightRig = () => ({ engine, scene, sun: SUN, hemi: HEMI, fill: FILL, rim: RIM, shadow: SHADOW, pipe: PIPE, base: DIM, cfg: S_.pbr, duration: TL.duration, canvas: glCanvas });
/** photographs the set from one point all round (people hidden), blurs it for every roughness, returns a prefiltered .env file (base64) */
export async function makeEnv(pos, t = 0, size = 256, sky = 2.4) {   // sky: a brightness, or { horizon, top, level } (linear colours) for a night or a closed room
  const lo = sky.horizon || [1.0, 0.97, 0.92], hi = sky.top || [0.42, 0.62, 0.95], lv = sky.level ?? sky;
  draw3d(t); for (const id in chars) chars[id].root.setEnabled(false);
  // the painted sky has no real brightness: a sky many times brighter than the street stands in for it while the picture is taken
  for (const m of scene.meshes) if (m.name === 'sky') m.setEnabled(false);
  const dome = B.MeshBuilder.CreateSphere('envsky', { diameter: 380, segments: 24, sideOrientation: B.Mesh.DOUBLESIDE }, scene), dv = dome.getVerticesData('position'), dc = [], dm = new B.PBRMaterial('envsky', scene); dm.unlit = true; dm.backFaceCulling = false; dome.material = dm; dome.hasVertexAlpha = false;
  for (let i = 0; i < dv.length; i += 3) { const h = Math.max(0, dv[i + 1] / 190) ** 0.55, c = lo.map((v, k) => (v + (hi[k] - v) * h) * lv); dc.push(...c, 1); }
  dome.setVerticesData('color', dc);
  const probe = new B.ReflectionProbe('env', size, scene, true, true, true); probe.position = new Vector3(...pos); probe.renderList.push(...scene.meshes.filter(m => m.isEnabled() && !m.name.startsWith('bits')));
  probe.refreshRate = B.RenderTargetTexture.REFRESHRATE_RENDER_ONEVERYFRAME; const rt = probe.cubeTexture; scene.customRenderTargets.push(rt); for (let k = 0; k < 200 && !rt.isReadyForRendering(); k++) await new Promise(r => setTimeout(r, 50));
  scene.render(); scene.render(); console.log('probe rendered'); probe.refreshRate = B.RenderTargetTexture.REFRESHRATE_RENDER_ONCE;
  const lit = await rt.readPixels(4, 0), six = await Promise.all([0, 1, 2, 3, 4, 5].map(k => rt.readPixels(k, 0))); console.log('probe brightness, +x -x +y -y +z -z:', six.map(a => (a.reduce((n, v, i) => n + (i % 4 < 3 ? v : 0), 0) / a.length * 4 / 3).toFixed(3)).join(' '), lit.constructor.name);
  const f = new B.HDRFiltering(engine); f.quality = 1024; await f.prefilter(probe.cubeTexture); console.log('prefiltered');
  const buf = new Uint8Array(await B.EnvironmentTextureTools.CreateEnvTextureAsync(probe.cubeTexture)); let o = ''; for (let i = 0; i < buf.length; i += 8192) o += String.fromCharCode(...buf.subarray(i, i + 8192));
  return btoa(o);
}
