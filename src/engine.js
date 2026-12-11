// Roblox R6 shorts engine (Babylon.js). Builds the scene from script.json + timeline.json and
// renders any time t deterministically: window.renderAt(t) -> JPEG data URL.
const B = window.BABYLON;
const W = 1080, H = 1920;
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
      if (pbr.baseColorTexture) {
        const im = json.images[json.textures[pbr.baseColorTexture.index].source], bv = json.bufferViews[im.bufferView];
        img = URL.createObjectURL(new Blob([new Uint8Array(bin, bv.byteOffset || 0, bv.byteLength)], { type: im.mimeType }));
      }
      prims.push({ P, N, UV: pr.attributes.TEXCOORD_0 !== undefined ? Float32Array.from(acc(pr.attributes.TEXCOORD_0)) : null,
        I: pr.indices !== undefined ? Uint32Array.from(acc(pr.indices)) : null, img, color: pbr.baseColorFactor, blend: mat.alphaMode === 'BLEND', doubleSided: !!mat.doubleSided });
    }
  }
  const mn = [1e9, 1e9, 1e9], mx = [-1e9, -1e9, -1e9];
  for (const p of prims) for (let i = 0; i < p.P.length; i++) { mn[i % 3] = Math.min(mn[i % 3], p.P[i]); mx[i % 3] = Math.max(mx[i % 3], p.P[i]); }
  return (ACC_CACHE[url] = { prims, min: mn, max: mx });
}
// Built-in accessories. joint: root (torso) / neck (head) / lsh / rsh / lhip / rhip. Positions are in character studs.
// fit: centre x/z on the joint, put the model's top at "top" (y) and offset by "offset".
const ACCESSORIES = {
  redCap: { file: '/assets/accessories/red_cap.glb', joint: 'neck', top: 5.52, offset: [0, 0, -0.25], rotY: Math.PI },
  shortHair: { file: '/assets/accessories/short_neat_hair.glb', joint: 'neck', top: 5.34, offset: [0, 0, -0.03], rotY: Math.PI },
  topHat: { file: '/assets/accessories/top_hat.glb', joint: 'neck', top: 6.05, offset: [0, 0, -0.05], rotY: 0 },
  bunHair: { file: '/assets/accessories/bun_hair.glb', joint: 'neck', top: 5.9, offset: [0, 0, -0.15], rotY: 0 },
  longHair: { file: '/assets/accessories/long_brown_hair.glb', joint: 'neck', top: 5.55, offset: [0, 0, -0.25], rotY: Math.PI },
  glasses: { file: '/assets/accessories/glasses.glb', joint: 'neck', top: 4.85, offset: [0, 0, 0.3], rotY: Math.PI , faceWear: true },
  roundGlasses: { file: '/assets/accessories/round_glasses.glb', joint: 'neck', top: 4.9, offset: [0, 0, 0.35], rotY: Math.PI , faceWear: true },
  pinkHair: { file: '/assets/accessories/pink_hair.glb', joint: 'neck', top: 6.18, offset: [0, 0, -0.15], rotY: -Math.PI / 2 },
  longBlackHair: { file: '/assets/accessories/long_black_hair.glb', joint: 'neck', top: 5.55, offset: [0, 0, -0.25], rotY: Math.PI / 2 },
  whiteHood: { file: '/assets/accessories/white_hood.glb', joint: 'neck', top: 5.7, offset: [0, 0, -0.15], rotY: 0 },
  scarf: { file: '/assets/accessories/scarf.glb', joint: 'root', top: 4.5, offset: [0, 0, 0], scale: 1, rotY: Math.PI + 51 * Math.PI / 180 , faceWear: true },   // R faces forward, turned 51° so the long end sits on the noob's left
};

// Body shapes: "body": "female" on a character swaps the torso block for the user's female torso (assets/bodies/src).
const BODIES = { female: '/assets/bodies/female_torso.glb' };

// Outfits: "outfit": "<name>" dresses a character in one of the user's textured R6 outfit models (assets/outfits).
// Only the body is used (head, hood and fake-head parts are dropped, so faces and hats still work): it is split
// into torso, arms and legs like the rig, fitted to the rig's 4x4-stud body and hung on the joints, so it animates.
const OUTFITS = {
  maid: '/assets/outfits/girl_maid_outfit.glb', school: '/assets/outfits/girl_school_outfit.glb',
  pinkHoodie: '/assets/outfits/girl_pink_hoodie.glb', hoodie: '/assets/outfits/hoodie_clothing.glb',
};
// The skin colour painted into each outfit's texture (hands, neck, bare legs). It is recoloured to the character's
// head colour, so the skin matches the head. null: the outfit shows no skin.
const OUTFIT_SKIN = { maid: '#FEF3BB', school: '#FDEA8D', pinkHoodie: '#FFE6D0', hoodie: null };
// Outfit models whose front is already on the rig's front side (the others are turned half round).
const OUTFIT_NO_TURN = new Set(['hoodie']);
const SKIN_TEX = new Map();   // `${img}|${head}` -> recoloured image URL
async function recolorSkin(img, from, to) {
  const key = img + '|' + to;
  if (SKIN_TEX.has(key)) return;
  const bmp = await createImageBitmap(await (await fetch(img)).blob());
  const cv = document.createElement('canvas'); cv.width = bmp.width; cv.height = bmp.height;
  const g = cv.getContext('2d'); g.drawImage(bmp, 0, 0);
  const d = g.getImageData(0, 0, cv.width, cv.height), px = d.data;
  const hx = (h) => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16)), F = hx(from), T = hx(to);
  for (let i = 0; i < px.length; i += 4) {
    if (Math.abs(px[i] - F[0]) > 26 || Math.abs(px[i + 1] - F[1]) > 26 || Math.abs(px[i + 2] - F[2]) > 26) continue;
    for (let c = 0; c < 3; c++) px[i + c] = Math.min(255, Math.round(T[c] * px[i + c] / F[c]));   // keeps the texture's own shading
  }
  g.putImageData(d, 0, 0);
  SKIN_TEX.set(key, URL.createObjectURL(await new Promise(r => cv.toBlob(r, 'image/png'))));
}

// "outfitColor": "#RRGGBB" recolours an outfit: every coloured (not grey) pixel takes that hue, keeping its shading.
const TINT_TEX = new Map();   // `${img}|${color}` -> recoloured image URL
async function tintTex(img, color) {
  const key = img + '|' + color; if (TINT_TEX.has(key)) return;
  const bmp = await createImageBitmap(await (await fetch(img)).blob());
  const cv = document.createElement('canvas'); cv.width = bmp.width; cv.height = bmp.height;
  const g = cv.getContext('2d'); g.drawImage(bmp, 0, 0);
  const d = g.getImageData(0, 0, cv.width, cv.height), px = d.data, T = Color3.FromHexString(color).toHSV();
  for (let i = 0; i < px.length; i += 4) {
    const c = new Color3(px[i] / 255, px[i + 1] / 255, px[i + 2] / 255).toHSV();
    if (c.g < 0.35 || c.b < 0.15) continue;                     // greys, blacks, white trim keep their colour
    const o = Color3.FromHSV(T.r, Math.min(1, c.g * T.g * 0.92), Math.min(1, c.b * 1.25 * T.b));   // a little lighter: the flat shading darkens textures
    px[i] = o.r * 255; px[i + 1] = o.g * 255; px[i + 2] = o.b * 255;
  }
  g.putImageData(d, 0, 0);
  TINT_TEX.set(key, URL.createObjectURL(await new Promise(r => cv.toBlob(r, 'image/png'))));
}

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
  const P = [], N = [], I = [];
  const coords = (a) => { const l = []; for (let k = 0; k <= seg; k++) l.push(-a + r * k / seg); for (let k = 0; k <= seg; k++) l.push(a - r + r * k / seg); return l; };
  const core = h.map(v => v - r);
  for (const [ax, u, v] of [[0, 1, 2], [1, 2, 0], [2, 0, 1]]) for (const sgn of [-1, 1]) {
    const U = coords(h[u]), V = coords(h[v]), base = P.length / 3;
    for (const vv of V) for (const uu of U) {
      const p = []; p[ax] = sgn * h[ax]; p[u] = uu; p[v] = vv;
      const cl = p.map((x, i) => Math.max(-core[i], Math.min(core[i], x)));
      let d = p.map((x, i) => x - cl[i]); const len = Math.hypot(...d); d = d.map(x => x / len);
      P.push(...cl.map((x, i) => c[i] + x + d[i] * r)); N.push(...d);
    }
    const nu = U.length;
    for (let j = 0; j < V.length - 1; j++) for (let i = 0; i < nu - 1; i++) {
      const a = base + j * nu + i, b = a + 1, cc = a + nu, dd = cc + 1;
      if (sgn > 0) I.push(a, b, dd, a, dd, cc); else I.push(a, dd, b, a, cc, dd);
    }
  }
  return { positions: P, normals: N, indices: I };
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
// eyes/mouth mix: a missing half comes from the whole face that is on (or the default smile)
function mixKey(f, e, m) { return (e || f || 'smile') + '|' + (m || f || 'smile'); }
const FACE_SCALE = 0.9; // face decal size relative to the head front
const PART_OF = { lsh: 'larm', rsh: 'rarm', lhip: 'lleg', rhip: 'rleg' };

class Character {
  constructor(id, cfg, scene, faceTex, shadow) {
    this.id = id; this.cfg = cfg;
    const colors = { ...NOOB, ...(cfg.colors || {}) }; this.headHex = colors.head;
    const mat = (hex) => {
      const m = new B.StandardMaterial(id + hex, scene);
      const base = Color3.FromHexString(hex), flat = S_.charFlat ?? 0.55; // flatter, Roblox-like shading: less light response, more own colour, so skin reads the same in sun and shade
      m.diffuseColor = base.scale(1 - flat); m.emissiveColor = base.scale(flat * 0.75);
      const sp = (LIGHTING[S_.lighting || 'cinematic'] || {}).specular ?? 0.15; m.specularColor = new Color3(sp, sp, sp); m.specularPower = 24;
      m.backFaceCulling = false;
      return m;
    };
    this.root = new B.TransformNode(id, scene);
    const joint = (name, parent, pv, ppv) => {
      const j = new B.TransformNode(id + name, scene); j.parent = parent;
      j.position = new Vector3(pv[0] - ppv[0], pv[1] - ppv[1], pv[2] - ppv[2]);
      j.rotationQuaternion = Quaternion.Identity(); return j;
    };
    const box = (part, color, j, pv) => {
      const p = RIG[part], h = [0, 1, 2].map(i => (p.max[i] - p.min[i]) / 2), c = [0, 1, 2].map(i => (p.max[i] + p.min[i]) / 2 - pv[i]);
      const g = roundedBox(c, h, 0.13), m = new B.Mesh(id + part, scene), vd = new B.VertexData();
      Object.assign(vd, g); vd.applyToMesh(m);
      m.material = mat(color); m.parent = j; m.receiveShadows = true; shadow.addShadowCaster(m); return m;
    };
    this.j = { root: joint('root', this.root, PIVOT.root, [0, 0, 0]) };
    const bodyA = ACC_CACHE[BODIES[cfg.body]];
    if (bodyA) { // custom torso mesh, turned so its 2-stud width is along x, then fitted to the rig torso's box
      const T = RIG.torso, src = bodyA.prims.flatMap(pr => [...pr.P]), sw = (bodyA.max[0] - bodyA.min[0]) < (bodyA.max[2] - bodyA.min[2]);
      const mn = sw ? [bodyA.min[2], bodyA.min[1], bodyA.min[0]] : bodyA.min, mx = sw ? [bodyA.max[2], bodyA.max[1], bodyA.max[0]] : bodyA.max, P = new Float32Array(src.length);
      for (let i = 0; i < P.length; i += 3) {
        const v = sw ? [src[i + 2], src[i + 1], src[i]] : [src[i], src[i + 1], src[i + 2]];
        for (let k = 0; k < 3; k++) P[i + k] = T.min[k] + (v[k] - mn[k]) / (mx[k] - mn[k]) * (T.max[k] - T.min[k]) - PIVOT.root[k];
      }
      if (sw) for (let i = 0; i < P.length; i += 9) for (let k = 0; k < 3; k++) { const t = P[i + 3 + k]; P[i + 3 + k] = P[i + 6 + k]; P[i + 6 + k] = t; } // the axis swap mirrors, so rewind
      const m = meshFromSoup(id + 'torso', P, smoothNormals(P, 40), scene);
      m.material = mat(colors.torso); m.parent = this.j.root; m.receiveShadows = true; shadow.addShadowCaster(m);
    } else box('torso', colors.torso, this.j.root, PIVOT.root);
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
        fu.push(0.5 + ((hp[i + k] - mn[0]) / (mx[0] - mn[0]) - 0.5) / FACE_SCALE, 0.5 + ((hp[i + k + 1] - mn[1]) / (mx[1] - mn[1]) - 0.5) / FACE_SCALE);
      }
    }
    const face = meshFromSoup(id + 'face', Float32Array.from(fp), Float32Array.from(fnm), scene, fu);
    const fm = new B.StandardMaterial(id + 'faceMat', scene);
    fm.diffuseTexture = faceTex; fm.useAlphaFromDiffuseTexture = true;
    fm.specularColor = new Color3(0.1, 0.1, 0.1); fm.zOffset = -2; fm.backFaceCulling = false;
    face.material = fm; face.parent = this.j.neck; face.position = head.position.clone(); this.faceMesh = face;
    this.faceMat = fm; this.faceDefault = faceTex;
    for (const k of ['lsh', 'rsh', 'lhip', 'rhip']) {
      this.j[k] = joint(k, this.j.root, PIVOT[k], PIVOT.root);
      box(PART_OF[k], k.endsWith('sh') ? colors.arms : colors.legs, this.j[k], PIVOT[k]);
    }
    const OF = cfg.outfit && ACC_CACHE[OUTFITS[cfg.outfit]];
    if (OF) this.dress(OF, scene, shadow);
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
    // accessories: names from ACCESSORIES or { file, joint, top, offset, scale, rotY }
    for (const a0 of this.accList()) {
      const a = typeof a0 === 'string' ? ACCESSORIES[a0] : { ...(ACCESSORIES[a0.preset] || {}), ...a0 }, A = ACC_CACHE[a?.file];
      if (!A) continue;
      const sc = a.scale ?? 1, cx = (A.min[0] + A.max[0]) / 2, cz = (A.min[2] + A.max[2]) / 2, pv = PIVOT[a.joint || 'root'], o = a.offset || [0, 0, 0];
      const ry = a.rotY || 0, cs = Math.cos(ry), sn = Math.sin(ry);
      A.prims.forEach((pr, k) => {
        const P = new Float32Array(pr.P.length);
        for (let i = 0; i < P.length; i += 3) {
          const x = (pr.P[i] - cx) * sc * (a.mirrorX ? -1 : 1), y = (pr.P[i + 1] - A.max[1]) * sc, z = (pr.P[i + 2] - cz) * sc;
          P[i] = cs * x + sn * z + o[0] - pv[0]; P[i + 1] = y + (a.top ?? pv[1]) + o[1] - pv[1]; P[i + 2] = -sn * x + cs * z + o[2] - pv[2];
        }
        let Nn = pr.N; if (Nn && (ry || a.mirrorX)) { Nn = new Float32Array(pr.N); for (let i = 0; i < Nn.length; i += 3) { const x = pr.N[i] * (a.mirrorX ? -1 : 1), z = pr.N[i + 2]; Nn[i] = cs * x + sn * z; Nn[i + 2] = -sn * x + cs * z; } }
        const m = new B.Mesh(id + 'acc' + k, scene), vd = new B.VertexData();
        vd.positions = P; if (Nn) vd.normals = Nn; if (pr.UV) vd.uvs = pr.UV; vd.indices = pr.I || [...Array(P.length / 3).keys()];
        if (!Nn) { const nn = []; B.VertexData.ComputeNormals(P, vd.indices, nn); vd.normals = nn; }
        vd.applyToMesh(m);
        const mt = new B.StandardMaterial(id + 'accMat' + k, scene);
        if (pr.img || a.texture) { const tx = new B.Texture(a.texture || pr.img, scene, false, a.flipV ?? false); tx.hasAlpha = !!a.alpha; mt.diffuseTexture = tx; mt.useAlphaFromDiffuseTexture = !!a.alpha; } // opaque unless the accessory sets alpha: true
        else if (pr.color) mt.diffuseColor = new Color3(...pr.color.slice(0, 3));
        mt.specularColor = new Color3(0.08, 0.08, 0.08); mt.backFaceCulling = !pr.doubleSided; // OBJ accessories are rewound outward by tools/obj-to-glb.py, so culling hides only inner faces
        m.material = mt; m.parent = this.j[a.joint || 'root']; m.receiveShadows = true; m.metadata = { faceWear: !!a.faceWear }; shadow.addShadowCaster(m);
      });
    }
    if (cfg.scale) this.root.scaling.setAll(cfg.scale);
  }
  // The outfit's texture painted on the character's own body blocks. All outfits are the same R6 body, so each block
  // vertex takes its UV from the matching point on the same face of the outfit's matching part (fitted box to box).
  dress(OF, scene, shadow) {
    const id = this.id, pr = OF.prims.find(pr => { if (!pr.img || !pr.UV) return false; let a = 1e9, b = -1e9; for (let i = 1; i < pr.P.length; i += 3) { a = Math.min(a, pr.P[i]); b = Math.max(b, pr.P[i]); } return b - a > 3; });
    if (!pr) return;
    let y0 = 1e9; for (let i = 1; i < pr.P.length; i += 3) y0 = Math.min(y0, pr.P[i]);
    const mn = [1e9, 0, 1e9], mx = [-1e9, 0, -1e9];
    for (let i = 0; i < pr.P.length; i += 3) if (pr.P[i + 1] - y0 < 4.02) for (const k of [0, 2]) { mn[k] = Math.min(mn[k], pr.P[i + k]); mx[k] = Math.max(mx[k], pr.P[i + k]); }
    const cx = (mn[0] + mx[0]) / 2, cz = (mn[2] + mx[2]) / 2, sx = 4.02 / (mx[0] - mn[0]), sz = 1.02 / (mx[2] - mn[2]);
    let yTop = -1e9; for (let i = 0; i < pr.P.length; i += 3) if (Math.abs(pr.P[i] - cx) * sx > 1.3) yTop = Math.max(yTop, pr.P[i + 1]);
    const sy = 4 / (yTop - y0), I = pr.I || [...Array(pr.P.length / 3).keys()];
    const tn = OUTFIT_NO_TURN.has(this.cfg.outfit) ? 1 : -1;   // Roblox faces -z: most outfits are turned half round
    const V = (i) => [tn * (pr.P[i * 3] - cx) * sx, (pr.P[i * 3 + 1] - y0) * sy, tn * (pr.P[i * 3 + 2] - cz) * sz];
    const parts = {};   // part -> flat faces { ax, sgn, v (3 points), uv (3 pairs) } and the part's box
    for (let t = 0; t < I.length; t += 3) {
      const v = [V(I[t]), V(I[t + 1]), V(I[t + 2])];
      if ((v[0][1] + v[1][1] + v[2][1]) / 3 > 4.0) continue;                // the outfit's own head
      const n = [0, 1, 2].map(a => [0, 1, 2].reduce((s, j) => s + pr.N[I[t + j] * 3 + a], 0) * (a === 1 ? 1 : tn) / 3);
      const part = this.outfitPart(v, n[0] * 3), q = (parts[part] ??= { faces: [], min: [1e9, 1e9, 1e9], max: [-1e9, -1e9, -1e9] });
      for (const p of v) for (let a = 0; a < 3; a++) { q.min[a] = Math.min(q.min[a], p[a]); q.max[a] = Math.max(q.max[a], p[a]); }
      const ax = [0, 1, 2].reduce((b, a) => Math.abs(n[a]) > Math.abs(n[b]) ? a : b, 0);
      if (Math.abs(n[ax]) < 0.9) continue;                                   // bevels: no face of the box
      q.faces.push({ ax, sgn: Math.sign(n[ax]), v, uv: [0, 1, 2].map(j => [pr.UV[I[t + j] * 2], pr.UV[I[t + j] * 2 + 1]]) });
    }
    let img = SKIN_TEX.get(pr.img + '|' + this.headHex) || pr.img; const flat = S_.charFlat ?? 0.55;
    if (this.cfg.outfitColor) img = TINT_TEX.get(img + '|' + this.cfg.outfitColor) || img;
    const mt = new B.StandardMaterial(id + 'outfitMat', scene);
    const tx = new B.Texture(img, scene, false, false); tx.level = 1 - flat * 0.6; mt.diffuseTexture = tx;
    const te = new B.Texture(img, scene, false, false); te.level = flat * 0.6; mt.emissiveTexture = te;   // flat, Roblox-like shading
    mt.specularColor = new Color3(0.06, 0.06, 0.06); mt.backFaceCulling = false;   // like the plain blocks: inside-out meshes still show their outside
    for (const [part, q] of Object.entries(parts)) {
      const m = scene.getMeshByName(id + part); if (!m || !q.faces.length) continue;
      const P = m.getVerticesData(B.VertexBuffer.PositionKind), N = m.getVerticesData(B.VertexBuffer.NormalKind), uv = [];
      const bmn = [1e9, 1e9, 1e9], bmx = [-1e9, -1e9, -1e9];
      for (let i = 0; i < P.length; i++) { bmn[i % 3] = Math.min(bmn[i % 3], P[i]); bmx[i % 3] = Math.max(bmx[i % 3], P[i]); }
      for (let i = 0; i < P.length; i += 3) {
        let ax = [0, 1, 2].reduce((b, a) => Math.abs(N[i + a]) > Math.abs(N[i + b]) ? a : b, 0);
        let sgn = Math.sign(P[i + ax] - (bmn[ax] + bmx[ax]) / 2) || 1;   // the side from the position: some meshes' normals point inward
        const top = part === 'torso' && ax === 1 && sgn > 0;   // shoulder tops: the outfit leaves them dark, so use the front's top edge
        if (top) { ax = 2; sgn = 1; }
        const u = ax === 0 ? 1 : 0, w = ax === 2 ? 1 : 2;   // the two in-face axes
        // the point in the outfit part's box, pulled slightly inside so it lands on this face's triangles
        const pt = [0, 1, 2].map(a => { const f = top && a === 1 ? 0.96 : Math.min(0.985, Math.max(0.015, (P[i + a] - bmn[a]) / (bmx[a] - bmn[a]))); return q.min[a] + f * (q.max[a] - q.min[a]); });
        let best = null, bestD = 1e9;
        for (const f of q.faces) {
          if (f.ax !== ax || f.sgn !== sgn) continue;
          const [a, b, c] = f.v, d = (b[u] - a[u]) * (c[w] - a[w]) - (c[u] - a[u]) * (b[w] - a[w]);
          if (Math.abs(d) < 1e-9) continue;
          const l1 = ((pt[u] - a[u]) * (c[w] - a[w]) - (c[u] - a[u]) * (pt[w] - a[w])) / d, l2 = ((b[u] - a[u]) * (pt[w] - a[w]) - (pt[u] - a[u]) * (b[w] - a[w])) / d, l0 = 1 - l1 - l2;
          const out = Math.max(0, -l0, -l1, -l2) + Math.abs(pt[ax] - a[ax]) * 0.01;   // 0 inside; prefer the outermost layer
          if (out < bestD) { bestD = out; best = [l0, l1, l2, f]; }
        }
        if (!best) { uv.push(0, 0); continue; }
        const [l0, l1, l2, f] = best, cl = [l0, l1, l2].map(x => Math.max(0, x)), sm = cl[0] + cl[1] + cl[2];
        uv.push(...[0, 1].map(k => (cl[0] * f.uv[0][k] + cl[1] * f.uv[1][k] + cl[2] * f.uv[2][k]) / sm));
      }
      // some blocks (the female torso) are wound inside out: point every normal away from the block's centre
      const NN = Float32Array.from(N), ctr = [0, 1, 2].map(a => (bmn[a] + bmx[a]) / 2);
      for (let i = 0; i < NN.length; i += 3) if ((P[i] - ctr[0]) * NN[i] + (P[i + 1] - ctr[1]) * NN[i + 1] + (P[i + 2] - ctr[2]) * NN[i + 2] < 0) for (let a = 0; a < 3; a++) NN[i + a] = -NN[i + a];
      m.setVerticesData(B.VertexBuffer.NormalKind, NN, false);
      m.setVerticesData(B.VertexBuffer.UVKind, uv, false); (this.plainMats ??= []).push([m, m.material]); m.material = mt; this.outfitMat = mt;
    }
  }
  // Which rig part an outfit triangle (rig studs, turned to face -z) belongs to. Arms never reach below 1.7 studs, so
  // anything lower is leg; a side face at |x| ~ 1 that faces inward is an arm's inner side, outward a leg's or the torso's.
  outfitPart(v, nx) {
    const c = [0, 1].map(a => (v[0][a] + v[1][a] + v[2][a]) / 3), side = (c[0] > 0 ? 'l' : 'r');
    const leg = side + 'leg', arm = side + 'arm', minY = Math.min(v[0][1], v[1][1], v[2][1]);
    const ax = v.map(p => Math.abs(p[0])), xs = v.map(p => p[0]);
    if (minY < 1.7) return leg;
    if (Math.abs(nx) > 2.1 && Math.max(...xs) - Math.min(...xs) < 0.05) {   // side face (nx: sum of 3 normals)
      if (Math.abs(c[0]) > 1.3 || Math.sign(nx) !== Math.sign(c[0])) return arm;
      return c[1] < 2 ? leg : 'torso';
    }
    if (Math.abs(c[0]) > 1.15 || (Math.min(...ax) > 0.99 && c[1] > 2.25)) return arm;
    return c[1] < 2 ? leg : 'torso';
  }
  accList() {
    const main = S_.mainCharacter ?? Object.keys(S_.characters || {})[0];
    return this.cfg.accessories ?? (this.id === main ? ['scarf'] : []);
  }
  faceParts(t) { // [face, eyes, mouth] names active at t (null: not set)
    let f = null, e = null, m = null;
    for (const a of ACTIONS) if (a.char === this.id && t >= a.start && t < a.end) { if (a.face) f = a.face; if (a.eyes) e = a.eyes; if (a.mouth) m = a.mouth; }
    return [f, e, m];
  }
  setFace(t) { // expression faces: "face": "<name>" swaps the whole face; "eyes" / "mouth" swap one half (mix and match)
    const [f, e, m] = this.faceParts(t);
    let tex = this.faceDefault;
    if (e || m) tex = FACES[mixKey(f, e, m)] || tex;
    else if (f && FACES[f]) tex = FACES[f];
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
    J.neck.rotationQuaternion = qy(p.headYaw).multiply(qx(p.headPitch)).multiply(qz(p.headRoll));
    // limbs: pitch (forward > 0) then roll outward (> 0)
    J.lsh.rotationQuaternion = qz(p.lArmR).multiply(qx(-p.lArmP));
    J.rsh.rotationQuaternion = qz(-p.rArmR).multiply(qx(-p.rArmP));
    J.lhip.rotationQuaternion = qz(p.lLegR).multiply(qx(-p.lLegP));
    J.rhip.rotationQuaternion = qz(-p.rLegR).multiply(qx(-p.rLegP));
  }
}

// ---------- Animation presets ----------
const KEYS = ['rootY', 'lean', 'twist', 'tilt', 'headPitch', 'headYaw', 'headRoll', 'lArmP', 'lArmR', 'rArmP', 'rArmR', 'lLegP', 'lLegR', 'rLegP', 'rLegR'];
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
  faceplant: (t) => { const u = Math.min(1, t / 0.4), e = u * u; return pose({ lean: PI / 2 * e, rootY: -2.35 * e, lArmP: 2.9 * u, rArmP: 2.9 * u, lArmR: 0.3 * u, rArmR: 0.3 * u, lLegP: -0.35 * u, headPitch: -0.9 * u }); }, // tripped: flat on the face, arms out ahead
  fall: (t) => { const u = Math.min(1, t / 0.35); return pose({ lean: -PI / 2 * u, rootY: -2.3 * u, lArmR: 1.2 * u, rArmR: 1.2 * u }); },
  // story poses
  press: (t) => pose({ lArmP: 1.0, lArmR: -0.35, rArmP: 1.15, rArmR: -0.75, headPitch: 0.3 + 0.05 * S(t * 20) }),      // right hand presses left wrist
  showWrist: (t) => pose({ lArmP: 1.35, lArmR: -0.2, headPitch: 0.25, headYaw: 0.15 }),                                 // looks at own wrist
  guard: (t) => pose({ lArmP: 0.9, lArmR: -0.55, rArmP: 0.8, rArmR: -0.7, lean: 0.05 }),                                 // covers wrist
  holdL: (t) => pose({ lArmP: 0.55, lArmR: 0.35 }),                                                                     // hand out to own left
  holdR: (t) => pose({ rArmP: 0.55, rArmR: 0.35 }),
  lookUp: (t) => pose({ headPitch: -0.55 + 0.03 * S(t * 1.5), lean: -0.05, lArmR: 0.08, rArmR: 0.08 }),                                  // gazing up at the sky
  hug: (t) => pose({ lArmP: 1.5, rArmP: 1.5, lArmR: -0.5, rArmR: -0.5, lean: 0.08, headPitch: 0.1 + 0.02 * S(t * 2) }),          // both arms round someone in front
  push: (t) => pose({ lArmP: 1.55, rArmP: 1.55, lArmR: -0.05, rArmR: -0.05, lean: -0.12, headPitch: -0.1 + 0.05 * S(t * 14) }),  // shoving someone away                                                                     // hand out to own right
  reachDown: (t) => pose({ rArmP: 2.0, rArmR: 0.1, lean: 0.35, headPitch: 0.4 }),
  flail: (t) => pose({ lArmR: 2.4 + 0.5 * S(t * 18), rArmR: 2.4 - 0.5 * S(t * 18 + 1), lLegP: 0.5 * S(t * 14), rLegP: -0.5 * S(t * 14), headPitch: -0.3 }),
  sad: (t) => pose({ headPitch: 0.45, lean: 0.08, lArmR: 0.02, rArmR: 0.02, rootY: -0.05 }),
  angry: (t) => pose({ lArmP: 0.35, rArmP: 0.35, lArmR: -0.25, rArmR: -0.25, lean: 0.12, rootY: 0.03 * S(t * 25) }),
  brag: (t) => pose({ lArmP: 1.4, lArmR: 0.2, headPitch: -0.2, headRoll: 0.1, rootY: 0.04 * Math.abs(S(t * 4)) }),
  swim: (t) => { const s = S(t * 6); return pose({ lArmP: 2.6 + 0.6 * s, rArmP: 2.6 - 0.6 * s, lean: 1.2, headPitch: -1.05, rootY: -2.2, lLegP: 0.3 * s, rLegP: -0.3 * s }); },
  sitSlump: (t) => pose({ rootY: -1.0, lLegP: PI / 2, rLegP: PI / 2, lArmP: 0.4, rArmP: 0.4, headPitch: 0.4, lean: 0.15 }),
  holdUp: (t) => pose({ rArmR: 2.95, rArmP: 0.1 + 0.04 * S(t * 3), headPitch: -0.25, lArmR: 0.15 }),                          // right arm straight up (holding a balloon string)
  shush: (t) => pose({ rArmP: 2.25, rArmR: -0.78, headPitch: 0.05, lean: 0.06, headYaw: 0.04 * S(t * 2) }),                // finger to the lips
  hug: (t) => pose({ lArmP: 1.25, rArmP: 1.25, lArmR: -0.62, rArmR: -0.62, lean: 0.04, rootY: 0.02 * S(t * 18) }),        // squeezes something to the chest
  tiptoe: (t) => { const s = S(t * 5); return pose({ rootY: 0.22 + 0.06 * Math.abs(s), lArmP: -0.25 * s, rArmP: 0.25 * s, lArmR: 0.25, rArmR: 0.25, lLegP: 0.35 * s, rLegP: -0.35 * s, lean: 0.08, headPitch: 0.1 }); },
  read: (t) => pose({ lArmP: 1.05, rArmP: 1.05, lArmR: -0.42, rArmR: -0.42, headPitch: 0.42 + 0.03 * S(t * 1.3), lean: 0.05 }),      // holds an open book low in both hands, eyes down
  readAloud: (t) => pose({ lArmP: 1.45, rArmP: 1.45, lArmR: -0.4, rArmR: -0.4, headPitch: 0.12 + 0.05 * S(t * 7), lean: -0.04, rootY: 0.02 * S(t * 7) }), // book up in front, reading out loud
  carry: (t) => pose({ rArmP: 1.05, rArmR: -0.12, lArmR: 0.06, headPitch: 0.2 }),                                       // something held out in the right hand
  scanShelf: (t) => pose({ headPitch: -0.3 + 0.08 * S(t * 0.9), headYaw: 0.45 * S(t * 1.1), lean: -0.03, rArmP: 0.35, rArmR: 0.1 + 0.05 * S(t * 2), lArmR: 0.06 }), // looking along a tall shelf, head sweeping
  reachUp: (t) => pose({ rArmP: 2.75 + 0.06 * S(t * 3), rArmR: 0.12, headPitch: -0.5, lean: -0.06, rootY: 0.12, lArmR: 0.1 }),  // pulling a book off a high shelf
  walkCarry: (t) => { const s = S(t * 9); return pose({ rootY: 0.08 * Math.abs(s), lArmP: 1.25, rArmP: 1.25, lArmR: -0.28, rArmR: -0.28, lLegP: 0.7 * s, rLegP: -0.7 * s, headPitch: 0.1 }); }, // walking with a stack in both arms
  carryStack: (t) => pose({ lArmP: 1.25, rArmP: 1.25, lArmR: -0.28, rArmR: -0.28, headPitch: 0.15, lean: -0.05 }),          // a stack of books in front, both arms under it
  tie: (t) => pose({ rootY: -1.15, lean: 0.55, lLegP: 1.3, rLegP: 0.2, lArmP: 1.55 + 0.15 * S(t * 9), rArmP: 1.6 - 0.15 * S(t * 9), lArmR: -0.2, rArmR: -0.2, headPitch: 0.5 }), // crouched, tying a knot low down
  shelve: (t) => pose({ rArmP: 1.75, rArmR: -0.05, lean: 0.06, headPitch: -0.1, lArmR: 0.08 }),                            // reaches forward and up to put a book on a shelf
  hugBook: (t) => pose({ lArmP: 0.95, rArmP: 0.95, lArmR: -0.7, rArmR: -0.7, headPitch: 0.25, rootY: 0.015 * S(t * 3) }),   // holds a book against the chest
  shocked: (t) => pose({ lArmP: 0.6, rArmP: 0.6, lArmR: 0.5, rArmR: 0.5, lean: -0.12, headPitch: -0.15, rootY: 0.02 * S(t * 30) }),
};

// Time anchors: any time in script.json may be a number or "L<i>" (start of dialogue line i), "L<i>.end",
// "L<i>@word" (start of the first word in line i that begins with "word"), each with an optional +/- offset.
function parseT(v) {
  if (typeof v !== 'string') return v;
  const m = v.match(/^L(\d+)(?:\.(end)|@([\w']+)(?::(\d+))?)?([+-][\d.]+)?$/i);   // "L12@word:2" = that word's 2nd time in the line
  if (!m) throw new Error('bad time anchor ' + v);
  const ln = TL.lines[+m[1]]; if (!ln) throw new Error('no dialogue line ' + m[1]);
  let t = ln.start;
  if (m[2]) t = ln.end;
  if (m[3]) { const w = ln.words.filter(x => x.w.toLowerCase().replace(/[^\w']/g, '').startsWith(m[3].toLowerCase()))[(+m[4] || 1) - 1]; if (!w) throw new Error(`no word ${m[3]} in line ${m[1]}`); t = w.start; }
  return t + (m[5] ? parseFloat(m[5]) : 0);
}
const lerp = (a, b, w) => a + (b - a) * w;
const smooth = (x) => x <= 0 ? 0 : x >= 1 ? 1 : x * x * (3 - 2 * x);
const easeIO = (x) => x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;

const EASE = { io: easeIO, linear: (x) => x, in: (x) => x * x, out: (x) => 1 - (1 - x) * (1 - x), step: (x) => x < 1 ? 0 : 1 };
function samplePath(keys, t, fields) {
  if (t <= keys[0].t) return keys[0];
  for (let i = 0; i < keys.length - 1; i++) {
    const a = keys[i], b = keys[i + 1];
    if (t <= b.t) {
      const w = (EASE[b.ease] || easeIO)((t - a.t) / Math.max(1e-6, b.t - a.t)), out = { t };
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
let SUB = CAPTION_STYLES.gneef;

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

// ---------- Floating star ratings above heads (3D) ----------
// Per character: "rating": [{ "t": 0, "v": 4.9 }, { "t": "L22@Ding", "v": 4.7 }, { "t": "L40", "v": null }]
// (v null hides it), and optionally "ratingName": [{ "t": "L48@MAX", "name": "MAX" }] for a name tag above it.
// Each is a camera-facing plane in the scene, floating just over the head (hat included), lit by itself,
// so walls and bodies hide it like any other object. Each change pops (a "ding"). "ratingHeight" moves it (studs).
let RATINGS = {};
function keyAt(keys, t) { let k = null; for (const x of keys) if (x.t <= t) k = x; return k; }
function ratingColor(v) { return v >= 4 ? '#FFD23F' : v >= 2.5 ? '#FF9A3C' : v >= 1 ? '#FF5A4E' : '#D0D0D0'; }
function ratingPlane(name, w, h, tw, th) {
  const m = B.MeshBuilder.CreatePlane(name, { width: w, height: h, sideOrientation: B.Mesh.DOUBLESIDE }, scene);
  const tex = new B.DynamicTexture(name + 'Tex', { width: tw, height: th }, scene, true);
  tex.hasAlpha = true; tex.update();   // a DynamicTexture is not ready (and whenReadyAsync waits forever) until its first update
  const mt = new B.StandardMaterial(name + 'Mat', scene);
  mt.diffuseTexture = tex; mt.emissiveTexture = tex; mt.useAlphaFromDiffuseTexture = true;
  mt.disableLighting = true; mt.backFaceCulling = false; mt.fogEnabled = false;
  m.material = mt; m.billboardMode = B.Mesh.BILLBOARDMODE_ALL; m.isPickable = false; m.receiveShadows = false;
  for (const l of scene.effectLayers || []) l.addExcludedMesh?.(m);
  m.setEnabled(false);
  return { m, tex, drawn: null };
}
function setupRatings() {
  RATINGS = {};
  for (const id in chars) {
    const c = S_.characters[id] || {};
    if (!c.rating && !c.ratingName) continue;
    let top = 5.4;   // head top in character studs, raised to the top of any hat
    const ch = chars[id], inv = B.Matrix.Invert(ch.root.getWorldMatrix());
    for (const m of ch.root.getChildMeshes(false)) { m.computeWorldMatrix(true); const bb = m.getBoundingInfo().boundingBox;
      const y = Vector3.TransformCoordinates(new Vector3(bb.centerWorld.x, bb.maximumWorld.y, bb.centerWorld.z), inv).y; if (y < 8) top = Math.max(top, y); }
    RATINGS[id] = { r: (c.rating || []).map(k => ({ ...k, t: parseT(k.t) })).sort((a, b) => a.t - b.t),
                    n: (c.ratingName || []).map(k => ({ ...k, t: parseT(k.t) })).sort((a, b) => a.t - b.t),
                    h: c.ratingHeight ?? top + 0.75,
                    pr: ratingPlane(id + '_rating', 2.3, 0.87, 512, 194), pn: ratingPlane(id + '_rname', 2.8, 0.9, 512, 166) };
  }
}
function drawRatingTex(pl, v, flash) {
  const key = v + '|' + flash; if (pl.drawn === key) return; pl.drawn = key;
  const g = pl.tex.getContext(), W2 = 512, H2 = 194; g.clearRect(0, 0, W2, H2);
  const txt = v.toFixed(Math.abs(v * 10 - Math.round(v * 10)) > 1e-6 ? 2 : 1), col = flash ? '#FFFFFF' : ratingColor(v);
  let size = 120; g.font = `900 ${size}px Montserrat`;
  const tw = g.measureText(txt).width, sw = size * 0.95, w = Math.min(W2 - 8, tw + sw + size * 0.6), hh = H2 - 30;
  g.fillStyle = 'rgba(15,15,25,0.78)'; g.beginPath(); g.roundRect((W2 - w) / 2, 15, w, hh, hh / 2); g.fill();
  g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round';
  const x0 = (W2 - w) / 2 + size * 0.3;
  star(g, x0 + sw / 2, H2 / 2, sw / 2, col);
  g.lineWidth = size * 0.1; g.strokeStyle = 'rgba(0,0,0,0.9)'; g.strokeText(txt, x0 + sw + tw / 2 + size * 0.05, H2 / 2 + 5);
  g.fillStyle = col; g.fillText(txt, x0 + sw + tw / 2 + size * 0.05, H2 / 2 + 5);
  pl.tex.update();
}
function drawNameTex(pl, name) {
  if (pl.drawn === name) return; pl.drawn = name;
  const g = pl.tex.getContext(); g.clearRect(0, 0, 512, 166);
  let size = 130; g.font = `900 ${size}px Montserrat`; const w = g.measureText(name).width; if (w > 480) { size *= 480 / w; g.font = `900 ${size}px Montserrat`; }
  g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round';
  g.lineWidth = size * 0.16; g.strokeStyle = '#FFFFFF'; g.strokeText(name, 256, 88);
  g.fillStyle = '#E3171B'; g.fillText(name, 256, 88);
  pl.tex.update();
}
function updateRatings(t) {
  for (const id in RATINGS) {
    const R = RATINGS[id], ch = chars[id], on = ch.root.isEnabled();
    const rk = keyAt(R.r, t), nk = keyAt(R.n, t), wm = ch.root.getWorldMatrix(), sc = ch.root.scaling.y;
    const showR = on && rk && rk.v != null, showN = on && nk && nk.name;
    R.pr.m.setEnabled(!!showR); R.pn.m.setEnabled(!!showN);
    if (showR) {
      const age = t - rk.t, live = rk.t > -1e8;
      drawRatingTex(R.pr, rk.v, live && age < 0.25);
      const pop = live && age < 0.4 ? 1 + 0.45 * Math.sin(Math.PI * age / 0.4) : 1;
      R.pr.m.position.copyFrom(Vector3.TransformCoordinates(new Vector3(0, R.h, 0), wm)); R.pr.m.scaling.setAll(pop * sc);
    }
    if (showN) {
      const age = t - nk.t, pop = age < 0.5 ? 1 + 0.6 * Math.sin(Math.PI * Math.min(1, age / 0.5)) : 1;
      drawNameTex(R.pn, nk.name);
      R.pn.m.position.copyFrom(Vector3.TransformCoordinates(new Vector3(0, R.h + (showR ? 1.0 : 0), 0), wm)); R.pn.m.scaling.setAll(pop * sc);
    }
  }
}
function star(g, x, y, r, col) {
  g.beginPath();
  for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, rr = i % 2 ? r * 0.45 : r; g.lineTo(x + rr * Math.cos(a), y + rr * Math.sin(a)); }
  g.closePath(); g.lineWidth = r * 0.22; g.strokeStyle = 'rgba(0,0,0,0.9)'; g.stroke(); g.fillStyle = col; g.fill();
}

// ---------- Shots: hard cuts like Gneef's shorts ----------
// Measured on 3 Gneef shorts: a cut every ~1.2-1.3 s (most shots 0.8-1.8 s), about one cut per sentence,
// ~65% of cuts on a sentence start. autoShots reproduces that from the voice timeline.
const SHOT_TYPES = {
  wide:   { dist: 13,  h: 4.4, ty: 3.0, fov: 40, ang: 22 },
  medium: { dist: 8.5, h: 4.4, ty: 3.4, fov: 40, ang: 14 },
  close:  { dist: 6.2, h: 4.6, ty: 4.1, fov: 34, ang: 12 },
  low:    { dist: 6.5, h: 1.3, ty: 3.9, fov: 46, ang: 18 },
  high:   { dist: 9,   h: 10,  ty: 2.8, fov: 42, ang: 25 },
  side:   { dist: 7,   h: 4.0, ty: 3.6, fov: 40, ang: 62 },
  dutch:  { dist: 7.5, h: 4.2, ty: 3.5, fov: 40, ang: 18, roll: 0.13 },
  wrist:  { dist: 3.8, h: 3.3, ty: 2.45, lx: 1.5, lz: 0.5, fov: 24, ang: 38, sideFix: 1 },   // close-up of the left-wrist button
  face:   { dist: 3.6, h: 4.7, ty: 4.5, fov: 30, ang: 10 },
  two:    { dist: 11, h: 4.6, ty: 3.2, fov: 40, ang: 8, lx: -1.8 },                // frames focus + someone on its right
  establish: { dist: 34, h: 16, ty: 3, fov: 42, ang: 30 },
  top:    { dist: 0.01, h: 22, ty: 0, fov: 45, ang: 0 },
};
const AUTO_CYCLE = ['medium', 'close', 'wide', 'low', 'close', 'side', 'medium', 'high', 'close', 'dutch'];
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
  if (!shot.tweak && RATINGS[shot.focus]) // leave room above the head for the star rating
    ty = { ...ty, ty: ty.ty + (shot.type === 'close' || shot.type === 'face' ? 0.7 : 0.4), h: ty.h + 0.5, dist: ty.dist + (shot.type === 'close' || shot.type === 'face' ? 1.4 : 0.8) };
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
  const push = shot.push ?? 0.08; // slow push-in during the shot
  const tgt = [tx, fp.y + ty.ty + dy, tz];
  return {
    from: { pos: shot.pos || at(ty.dist), target: shot.target || tgt, fov: shot.fov || ty.fov, roll: (ty.roll || 0) * side },
    to: { pos: shot.endPos || shot.pos || at(ty.dist * (1 - push)), target: shot.endTarget || shot.target || [tgt[0], tgt[1] + 0.05, tgt[2]], fov: shot.fov || ty.fov, roll: (ty.roll || 0) * side },
    track: shot.track ?? (chars[shot.focus] ? shot.focus : null), base: fp,
  };
}

function planShots(script, tl) {
  if (script.shots) return script.shots.map((s, i) => { const q = { ...s, start: parseT(s.start) }; return { ...q, ...shotCam(q, i) }; });
  const minLen = script.shotMin ?? 0.8, maxLen = script.shotMax ?? 1.8;
  const cuts = [0], lineOf = [0];
  for (const [li, ln] of tl.lines.entries()) {
    for (let i = 0; i < ln.words.length; i++) {
      const ws = ln.words[i].start, last = cuts[cuts.length - 1];
      const sentenceStart = i === 0 || /[.!?]$/.test(ln.words[i - 1].w);
      if ((sentenceStart && ws - last >= minLen) || ws - last >= maxLen || (i === 0 && script.dialogue?.[li]?.cut && ws - last >= 0.35)) { cuts.push(ws); lineOf.push(li); }
    }
  }
  for (let t = cuts[cuts.length - 1] + maxLen; t < tl.duration - minLen; t += maxLen) { cuts.push(t); lineOf.push(tl.lines.length - 1); }
  const focusAt = (t) => {
    let li = -1; tl.lines.forEach((l, k) => { if (l.start <= t + 0.1) li = k; }); li = Math.max(0, li); const ln = tl.lines[li]; // a shot before the first line frames the first line's focus
    const f = script.dialogue?.[li]?.focus ?? ln?.char;
    return (chars[f] || Array.isArray(f) || PROPS.some(p => p.id === f)) ? f : (script.focus || Object.keys(chars)[0]);
  };
  // per-line "shot": a type or a list of types used for that line's cuts in order; extra fields via "shotOpts"
  const used = {};
  return cuts.map((t, i) => {
    const li = lineOf[i], d = script.dialogue?.[li] || {}, k = used[li] = (used[li] ?? -1) + 1;
    const list = d.shot ? [].concat(d.shot) : null;
    const type = list ? list[Math.min(k, list.length - 1)] : AUTO_CYCLE[i % AUTO_CYCLE.length];
    const fl = d.focusList ? d.focusList[Math.min(k, d.focusList.length - 1)] : null;
    const so = Array.isArray(d.shotOpts) ? d.shotOpts[k] || {} : d.shotOpts || {}; // one set for all the line's shots, or one per shot
    const s = { start: t, type, focus: fl ?? focusAt(t + 0.05), ...so };
    return { ...s, ...shotCam(s, i) };
  });
}

// ---------- Lighting presets ----------
// cinematic: warm golden key, cool dim fill, rim light, warm grade, vignette, bloom, shallow depth of field.
// day: the earlier neutral bright look.
export const LIGHTING = {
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
let LIVE_PROPS = [], SUN, PROPS = [], MOTES = [], SHOTS, PIPE, engine, scene, camera, glCanvas, out2d, outCanvas, chars = {}, S_, TL;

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
  S_ = script; TL = timeline;
  await loadRig(rigUrl);
  await document.fonts.load('900 100px Montserrat'); await document.fonts.load('800 100px Montserrat');

  glCanvas = document.createElement('canvas'); glCanvas.width = W; glCanvas.height = H;
  glCanvas.style.width = W + 'px'; glCanvas.style.height = H + 'px';
  document.body.appendChild(glCanvas);
  engine = new B.Engine(glCanvas, true, { preserveDrawingBuffer: true, stencil: true, antialias: true }, false);
  engine.setHardwareScalingLevel(1); engine.setSize(W, H);
  if (script.heightFog) { // fog that thickens with depth (and a little with height): a bottomless well. Distance fog still applies.
    const hf = script.heightFog, f = (v) => Number(v).toFixed(3);
    B.Effect.IncludesShadersStore.fogVertex = '#ifdef FOG\nvFogDistance=vec3(length((view*worldPos).xyz),worldPos.y,0.0);\n#endif\n';
    B.Effect.IncludesShadersStore.fogFragmentDeclaration = '#ifdef FOG\n#define FOGMODE_NONE 0.\n#define FOGMODE_EXP 1.\n#define FOGMODE_EXP2 2.\n#define FOGMODE_LINEAR 3.\n#define E 2.71828\n' +
      'uniform vec4 vFogInfos;uniform vec3 vFogColor;varying vec3 vFogDistance;float CalcFogFactor(){float d=vFogDistance.x;float c=1.0;' +
      'if (FOGMODE_LINEAR==vFogInfos.x){c=(vFogInfos.z-d)/(vFogInfos.z-vFogInfos.y);} else if (FOGMODE_EXP==vFogInfos.x){c=1.0/pow(E,d*vFogInfos.w);} else if (FOGMODE_EXP2==vFogInfos.x){c=1.0/pow(E,d*d*vFogInfos.w*vFogInfos.w);}' +
      `float y=vFogDistance.y;float lo=clamp((${f(hf.below[0])}-y)/(${f(hf.below[0] - hf.below[1])}),0.0,1.0);float hi=clamp((y-${f(hf.above?.[0] ?? 1e5)})/(${f((hf.above?.[1] ?? 2e5) - (hf.above?.[0] ?? 1e5))}),0.0,1.0);` +
      `c=min(c,1.0-${f(hf.max ?? 1)}*lo*lo*(3.0-2.0*lo));c=min(c,1.0-${f(hf.aboveMax ?? 0.8)}*hi*hi*(3.0-2.0*hi));return clamp(c,0.0,1.0);}\n#endif\n`;
  }
  scene = new B.Scene(engine);
  scene.useRightHandedSystem = true;

  const L = { ...LIGHTING[script.lighting || 'cinematic'], ...(script.lightingOverrides || {}) };
  const env = { ground: L.ground, sky: L.sky, fog: true, ...(script.environment || {}) };
  const skyTop = Color3.FromHexString(env.sky[0]), skyBot = Color3.FromHexString(env.sky[1]);
  scene.clearColor = Color4.FromColor3(skyBot);
  // sky dome with vertex-colour gradient
  const sky = B.MeshBuilder.CreateSphere('sky', { diameter: 800, segments: 24, sideOrientation: B.Mesh.DOUBLESIDE }, scene);
  const sp = sky.getVerticesData('position'), col = [];
  for (let i = 0; i < sp.length; i += 3) { const h = Math.min(1, Math.max(0, sp[i + 1] / 400 * 1.6)); const c = Color3.Lerp(skyBot, skyTop, h); col.push(c.r, c.g, c.b, 1); }
  sky.setVerticesData('color', col);
  const skyMat = new B.StandardMaterial('skyMat', scene);
  skyMat.disableLighting = true; skyMat.emissiveColor = Color3.White(); skyMat.fogEnabled = false; skyMat.backFaceCulling = false;
  sky.material = skyMat; sky.infiniteDistance = true;
  if (env.fog) { scene.fogMode = B.Scene.FOGMODE_LINEAR; scene.fogStart = L.fog[0]; scene.fogEnd = L.fog[1]; scene.fogColor = skyBot; }

  // ambient: sky colour from above, warm bounce from below
  const hemi = new B.HemisphericLight('hemi', new Vector3(0, 1, 0), scene);
  hemi.intensity = L.ambient; hemi.diffuse = Color3.FromHexString(L.ambientSky); hemi.groundColor = Color3.FromHexString(L.ambientGround);
  hemi.specular = Color3.Black();
  // key: the shadow-casting sun
  const kd = new Vector3(...L.keyDir).normalize();
  const sun = new B.DirectionalLight('sun', kd, scene);
  sun.position = kd.scale(-25); sun.intensity = L.key; sun.diffuse = Color3.FromHexString(L.keyColor);
  sun.specular = Color3.FromHexString(L.keyColor).scale(0.6);
  const shadow = new B.ShadowGenerator(2048, sun);
  shadow.usePercentageCloserFiltering = true; shadow.filteringQuality = B.ShadowGenerator.QUALITY_HIGH;
  shadow.bias = 0.001; shadow.normalBias = 0.02; shadow.darkness = L.shadowDarkness;
  // the shadow map covers a 60-stud box around the camera target (the world can be large)
  sun.autoUpdateExtends = false; sun.autoCalcShadowZBounds = false;
  Object.assign(sun, { orthoLeft: -30, orthoRight: 30, orthoTop: 30, orthoBottom: -30, shadowMinZ: 1, shadowMaxZ: 160 });
  SUN = sun;
  // fill from the camera side, rim from behind for bright edges
  const fill = new B.DirectionalLight('fill', new Vector3(...L.fillDir).normalize(), scene);
  fill.intensity = L.fill; fill.diffuse = Color3.FromHexString(L.fillColor); FILL = fill; FILL_BASE = { i: L.fill, c: fill.diffuse.clone() }; fill.specular = Color3.Black();
  const rim = new B.DirectionalLight('rim', new Vector3(...L.rimDir).normalize(), scene);
  rim.intensity = L.rim; rim.diffuse = Color3.FromHexString(L.rimColor); rim.specular = Color3.FromHexString(L.rimColor);
  // practical lights: preset ones sit relative to the first character; script "lights" are absolute
  const c0 = Object.values(script.characters || {})[0]?.position || [0, 0, 0];
  const mkPoint = (pos, l, i) => {
    const pl = new B.PointLight('practical' + i, new Vector3(...pos), scene);
    pl.diffuse = Color3.FromHexString(l.color); pl.specular = pl.diffuse.scale(0.5); pl.intensity = l.intensity; pl.range = l.range || 12;
  };
  (L.practical || []).forEach((l, i) => mkPoint(l.offset.map((v, k) => v + (c0[k] || 0)), l, i));
  (script.lights || []).forEach((l, i) => mkPoint(l.pos, l, 'x' + i));
  if (L.glow) { const gl = new B.GlowLayer('glow', scene, { mainTextureSamples: 2 }); gl.intensity = L.glow; gl.addExcludedMesh(sky); }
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

  if (env.ground !== false) { // "environment": {"ground": false} for sets with no ground (a bottomless library well)
    const ground = B.MeshBuilder.CreateGround('ground', { width: 512, height: 512 }, scene);
    const gm = new B.StandardMaterial('groundMat', scene);
    gm.diffuseColor = Color3.FromHexString(env.ground); // plain, no stud texture
    gm.specularColor = new Color3(0.05, 0.05, 0.05);
    ground.material = gm; ground.receiveShadows = true;
  }

  // props: box (default), wedge (Roblox WedgePart: tall at the back -z, slope down to the front +z), cylinder or sphere; optional id, show [t0, t1], keys [{t, pos, rotY, ease}],
  // fall {t, spin}, glow colour, alpha (glass), noShadow
  PROPS = []; const T0 = performance.now(), tlog = (m) => S_.timing && console.error(`[timing] ${m} ${((performance.now() - T0) / 1000).toFixed(1)}s`);
  const matCache = {};
  for (const [i, p0] of (script.props || []).entries()) {
    const p = { ...p0, size: p0.size || [1, 1, 1] };
    // anti z-fighting: every box grows by a tiny, different amount, so faces two props share are never exactly coplanar
    const eps = 0.003 * (1 + (i * 7) % 5), gs = p.size.map(v => v + eps);
    const sh = p.shape || 'box';
    const m = sh === 'cylinder' ? B.MeshBuilder.CreateCylinder('prop' + i, { diameter: p.size[0], height: p.size[1], tessellation: 28 }, scene)
      : sh === 'sphere' ? B.MeshBuilder.CreateSphere('prop' + i, { diameterX: p.size[0], diameterY: p.size[1], diameterZ: p.size[2], segments: 16 }, scene)
      : sh === 'wedge' ? wedgeMesh('prop' + i, gs, scene)
      : B.MeshBuilder.CreateBox('prop' + i, { width: gs[0], height: gs[1], depth: gs[2] }, scene);
    if (p.text) { // "text": a flat sign with real font text, front facing local +z: {str, font, color, glow, bg, align, scale, res}
      const T = typeof p.text === 'string' ? { str: p.text } : p.text, ar = p.size[0] / p.size[1];
      const th = T.res || 128, tw = Math.min(4096, Math.max(64, Math.round(th * ar / 4) * 4));
      const tx = new B.DynamicTexture('text' + i, { width: tw, height: th }, scene, true); tx.hasAlpha = true;
      const g = tx.getContext(), lines = String(T.str).split('\n'), fam = T.font || '900 {px}px Montserrat';
      g.setTransform(-1, 0, 0, 1, tw, 0);   // the plane is turned to face +z in a right-handed scene, which mirrors its UVs: draw mirrored so words read right
      g.clearRect(0, 0, tw, th); if (T.bg) { g.fillStyle = T.bg; g.fillRect(0, 0, tw, th); }
      let px = th * 0.8 / lines.length * (T.scale || 1); g.font = fam.replace('{px}', px);   // "scale" < 1: smaller words, same plane
      const wmax = Math.max(...lines.map(l => g.measureText(l).width)); if (wmax > tw * 0.94) { px *= tw * 0.94 / wmax; g.font = fam.replace('{px}', px); }
      g.textAlign = T.align || 'center'; g.textBaseline = 'middle'; g.fillStyle = T.color || T.glow || '#FFFFFF';
      if (T.glow) { g.shadowColor = T.glow; g.shadowBlur = px * 0.25; }
      const x0 = g.textAlign === 'left' ? tw * 0.03 : tw / 2;
      lines.forEach((l, k) => g.fillText(l, x0, th / 2 + (k - (lines.length - 1) / 2) * px * 1.12));
      tx.update(true);
      m.dispose();
      const pl = B.MeshBuilder.CreatePlane('prop' + i, { width: p.size[0], height: p.size[1], sideOrientation: B.Mesh.FRONTSIDE }, scene);
      pl.rotation.y = 0; pl.bakeTransformIntoVertices(B.Matrix.RotationY(Math.PI)); // face local +z
      const tm = new B.StandardMaterial('textMat' + i, scene);
      if (T.glow) { tm.emissiveTexture = tx; tm.diffuseColor = Color3.Black(); tm.disableLighting = true; } else { tm.diffuseTexture = tx; tm.emissiveColor = new Color3(0.25, 0.25, 0.25); }
      tm.opacityTexture = tx; tm.specularColor = Color3.Black(); tm.backFaceCulling = true; tm.zOffset = -1;
      pl.material = tm; pl.isPickable = false;
      if (p.rotZ) pl.rotation.z = p.rotZ; if (p.rotX) pl.rotation.x = p.rotX;
      const keys = p.keys ? [{ t: -1e9, pos: p.pos, rotY: p.rotY || 0 }, ...p.keys.map(k => ({ ...k, t: parseT(k.t) }))] : null;
      if (keys) for (let k = 1; k < keys.length; k++) { keys[k].pos ??= keys[k - 1].pos; keys[k].rotY ??= keys[k - 1].rotY; }
      PROPS.push({ ...p, m: pl, keys, glow: p.glow || T.glow || '#000', noCollide: true, show: p.show ? p.show.map(parseT) : null, fall: p.fall ? { ...p.fall, t: parseT(p.fall.t) } : null });
      continue;
    }
    const mk = [p.color, p.glow, p.alpha].join('|');
    let pm = matCache[mk];
    if (!pm) {
      pm = matCache[mk] = new B.StandardMaterial('propMat' + i, scene); pm.diffuseColor = Color3.FromHexString(p.color || '#A3A2A5');
      pm.specularColor = new Color3(0.1, 0.1, 0.1);
      if (p.glow) { pm.emissiveColor = Color3.FromHexString(p.glow); pm.disableLighting = true; pm.diffuseColor = Color3.Black(); }
      if (p.alpha !== undefined) { pm.alpha = p.alpha; pm.specularColor = new Color3(0.9, 0.9, 0.9); pm.specularPower = 64; }
    }
    m.material = pm; m.receiveShadows = !p.glow;
    if (!p.glow && !p.noShadow && p.alpha === undefined) shadow.addShadowCaster(m);
    if (p.rotZ) m.rotation.z = p.rotZ; if (p.rotX) m.rotation.x = p.rotX;
    const keys = p.keys ? [{ t: -1e9, pos: p.pos, rotY: p.rotY || 0 }, ...p.keys.map(k => ({ ...k, t: parseT(k.t) }))] : null;
    if (keys) for (let k = 1; k < keys.length; k++) { keys[k].pos ??= keys[k - 1].pos; keys[k].rotY ??= keys[k - 1].rotY; }
    PROPS.push({ ...p, m, keys, show: p.show ? p.show.map(parseT) : null, fall: p.fall ? { ...p.fall, t: parseT(p.fall.t) } : null });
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
  // big sets: props that never move, hide or get referenced are merged per material and per 48-stud cell, so thousands
  // of parts cost a few draw calls. The props keep their own pos/size for the staging checks (p.merged).
  tlog('props created'); if (script.mergeStatic ?? PROPS.length > 400) {
    const groups = new Map(), C = 48;
    for (const p of PROPS) {
      if (p.id || p.keys || p.fall || p.show || p.parent || p.water || p.hold || p.text) continue;
      p.m.position.set(...p.pos); p.m.rotation.y = p.rotY || 0;
      const k = [p.m.material.name, (p.shape || 'box') === 'wedge' ? 'w' : 'o', Math.floor(p.pos[0] / C), Math.floor(p.pos[1] / C), Math.floor(p.pos[2] / C)].join('|');
      if (!groups.has(k)) groups.set(k, []); groups.get(k).push(p);
    }
    for (const list of groups.values()) {
      if (list.length < 2) continue;
      const cast = list.some(p => !p.glow && !p.noShadow && p.alpha === undefined), mat = list[0].m.material;
      const mm = B.Mesh.MergeMeshes(list.map(p => p.m), true, true);
      mm.material = mat; mm.receiveShadows = !list[0].glow; if (cast) shadow.addShadowCaster(mm);
      if (list.length > 40) { mm.subdivide(Math.ceil(list.length / 40)); mm.createOrUpdateSubmeshesOctree(32, 2); mm.useOctreeForPicking = true; } // fast ray picks for the view checks
      for (const p of list) { p.m = mm; p._placed = true; p.merged = true; }
    }
  }

  const faceTex = new B.Texture(faceUrl, scene, false, true, B.Texture.TRILINEAR_SAMPLINGMODE);
  await new Promise(r => faceTex.isReady() ? r() : faceTex.onLoadObservable.addOnce(r));
  faceTex.hasAlpha = true; faceTex.wrapU = faceTex.wrapV = B.Texture.CLAMP_ADDRESSMODE; faceTex.anisotropicFilteringLevel = 8;
  ACTIONS = (script.actions || []).map(a => ({ ...a, start: parseT(a.start), end: parseT(a.end) }));
  const main = script.mainCharacter ?? Object.keys(script.characters || {})[0], files = new Set();
  for (const [id, cfg] of Object.entries(script.characters || {}))
    for (const a of cfg.accessories ?? (id === main ? ['scarf'] : [])) { const f = typeof a === 'string' ? ACCESSORIES[a]?.file : (a.file || ACCESSORIES[a.preset]?.file); if (f) files.add(f); }
  for (const cfg of Object.values(script.characters || {})) if (BODIES[cfg.body]) files.add(BODIES[cfg.body]);
  for (const cfg of Object.values(script.characters || {})) if (OUTFITS[cfg.outfit]) files.add(OUTFITS[cfg.outfit]);
  for (const f of files) { try { await loadAccessory(f); } catch (e) { console.error('accessory ' + f + ': ' + e.message); } }
  for (const cfg of Object.values(script.characters || {})) {   // outfit skin in each wearer's head colour
    const OF = OUTFITS[cfg.outfit] && ACC_CACHE[OUTFITS[cfg.outfit]], skin = OUTFIT_SKIN[cfg.outfit];
    if (OF && skin) for (const pr of OF.prims) if (pr.img) await recolorSkin(pr.img, skin, { ...NOOB, ...(cfg.colors || {}) }.head);
    if (OF && cfg.outfitColor) for (const pr of OF.prims) if (pr.img) {
      const img = SKIN_TEX.get(pr.img + '|' + { ...NOOB, ...(cfg.colors || {}) }.head) || pr.img; await tintTex(img, cfg.outfitColor);
    }
  }
  { // mixed faces: every eyes+mouth combination a character uses, drawn from assets/faces/eyes|mouths (tools/split-faces.py)
    const combos = new Set();
    for (const id of Object.keys(script.characters || {})) {
      const mine = ACTIONS.filter(a => a.char === id && (a.eyes || a.mouth)); if (!mine.length) continue;
      const fake = { id }, ts = [...new Set(mine.flatMap(a => [a.start, a.end]))].sort((a, b) => a - b);
      for (let i = 0; i < ts.length - 1; i++) { const [f, e, m] = Character.prototype.faceParts.call(fake, (ts[i] + ts[i + 1]) / 2); if (e || m) combos.add(mixKey(f, e, m)); }
    }
    const part = (dir, n) => { const base = (script.faces || {})[n]?.match(/([^/]+)\.png$/)?.[1] || n; return `/assets/faces/${dir}/${base}.png`; };
    for (const key of combos) {
      const [e, m] = key.split('|');
      const cv = document.createElement('canvas'); cv.width = cv.height = 512; const g = cv.getContext('2d');
      for (const u of [part('eyes', e), part('mouths', m)]) {
        const r = await fetch(u); if (!r.ok) { console.error('face part missing: ' + u); continue; }
        g.drawImage(await createImageBitmap(await r.blob()), 0, 0, 512, 512);
      }
      const url = URL.createObjectURL(await new Promise(r => cv.toBlob(r, 'image/png')));
      const tx = new B.Texture(url, scene, false, true, B.Texture.TRILINEAR_SAMPLINGMODE, null, null, null, false, B.Engine.TEXTUREFORMAT_RGBA, '.png');
      await new Promise(r => tx.isReady() ? r() : tx.onLoadObservable.addOnce(r));
      tx.hasAlpha = true; tx.wrapU = tx.wrapV = B.Texture.CLAMP_ADDRESSMODE; tx.anisotropicFilteringLevel = 8; FACES[key] = tx;
    }
  }
  for (const name of new Set(ACTIONS.filter(a => a.face).map(a => a.face))) { // assets/faces/<name>.png, else the default face
    const url = (script.faces || {})[name] || `/assets/faces/${name}.png`;
    if (!(await fetch(url, { method: 'HEAD' })).ok) continue;
    const tx = new B.Texture(url, scene, false, true, B.Texture.TRILINEAR_SAMPLINGMODE);
    await new Promise(r => tx.isReady() ? r() : tx.onLoadObservable.addOnce(r));
    tx.hasAlpha = true; tx.wrapU = tx.wrapV = B.Texture.CLAMP_ADDRESSMODE; tx.anisotropicFilteringLevel = 8; FACES[name] = tx;
  }
  for (const [id, cfg] of Object.entries(script.characters || {})) chars[id] = new Character(id, cfg, scene, faceTex, shadow);
  LIVE_PROPS = PROPS.filter(p => !p.merged);
  HELD = PROPS.filter(p => p.hold).map(p => { p.hold = p.hold.map(h => ({ ...h, t0: parseT(h.t[0]), t1: parseT(h.t[1]) })); return p; }); tlog('props+chars'); RIPPLE_INIT(); buildParticles(script);

  camera = new B.FreeCamera('cam', new Vector3(0, 4.5, 9), scene);
  camera.minZ = 0.3; camera.maxZ = 1000; // near plane 0.3 keeps depth precise enough for the anti z-fighting offsets camera.fovMode = B.Camera.FOVMODE_VERTICAL_FIXED;

  // post: MSAA, ACES, colour grade, bloom, vignette, depth of field, grain; SSAO for contact shading
  const pipe = new B.DefaultRenderingPipeline('pipe', true, scene, [camera]);
  pipe.samples = script.draft ? 1 : 4; pipe.fxaaEnabled = true;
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
  if (L.bloom) { pipe.bloomEnabled = true; pipe.bloomThreshold = L.bloom.threshold; pipe.bloomWeight = L.bloom.weight; pipe.bloomKernel = 64; pipe.bloomScale = 0.5; }
  if (L.grain) { pipe.grainEnabled = true; pipe.grain.intensity = L.grain; pipe.grain.animated = false; }
  if (L.dof && !script.draft) {
    pipe.depthOfFieldEnabled = true; pipe.depthOfFieldBlurLevel = B.DepthOfFieldEffectBlurLevel.Medium;
    pipe.depthOfField.fStop = L.dof.fStop; pipe.depthOfField.focalLength = L.dof.focalLength;
  }
  PIPE = pipe;
  if (!script.draft && B.SSAO2RenderingPipeline.IsSupported) {
    const ssao = new B.SSAO2RenderingPipeline('ssao', scene, { ssaoRatio: 0.5, blurRatio: 1 }, [camera]);
    ssao.radius = 1.2; ssao.totalStrength = L.ao; ssao.samples = 16; ssao.expensiveBlur = true; ssao.maxZ = 60;
  }

  ACTIONS = (script.actions || []).map(a => ({ ...a, start: parseT(a.start), end: parseT(a.end) }));
  buildMoves();
  setupRatings();
  for (const m of scene.materials) m.maxSimultaneousLights = 8;
  SUB = CAPTION_STYLES[script.captionStyle || 'gneef'];
  SHOTS = (script.camera && !script.shots) ? null : planShots(script, timeline);
  tlog('shots planned');
  if (SHOTS) SHOTS.forEach((sh, i) => { sh._sig = JSON.stringify([sh.start, SHOTS[i + 1]?.start ?? null, sh.type, sh.focus, sh.pos ?? null, sh.target ?? null, sh.endPos ?? null, sh.tweak ?? null, sh.shake ?? null, sh.snap ?? null]); });
  if (SHOTS && script.autoFrame !== false) autoFrame(script._shotsCache || []); // shots unchanged since an earlier run reuse its framing
  tlog('autoFrame');
  hideSets(); tlog('hideSets');
  outCanvas = document.createElement('canvas'); outCanvas.width = W; outCanvas.height = H;
  out2d = outCanvas.getContext('2d');
  await scene.whenReadyAsync(); tlog('ready');
}

function propState(p, t) {
  let pos = p.pos, rotY = p.rotY || 0, rx = 0, rz = 0;
  if (p.keys) { const s = samplePath(p.keys, t, ['pos', 'rotY']); pos = s.pos; rotY = s.rotY; }
  if (p.fall && t > p.fall.t) {
    const d = t - p.fall.t, g = p.fall.g ?? 30, sp = p.fall.spin ?? 1.5;
    pos = [pos[0] + (p.fall.dx || 0) * d, pos[1] - 0.5 * g * d * d, pos[2] + (p.fall.dz || 0) * d]; rx = sp * d; rz = sp * 0.6 * d;
  }
  return { pos, rotY, rx, rz };
}
function charPos(id, t) {
  const cfg = chars[id].cfg;
  let x = cfg.position?.[0] || 0, y = cfg.position?.[1] || 0, z = cfg.position?.[2] || 0, yaw = cfg.rotationY || 0;
  const path = MOVES[id];
  if (path?.length) {
    const s = samplePath(path, t, ['pos', 'yaw']); x = s.pos[0]; y = s.pos[1]; z = s.pos[2]; yaw = s.yaw;
    const h = moveHeading(path, t);
    if (h) { let d = h.yaw - yaw; d = Math.atan2(Math.sin(d), Math.cos(d)); yaw += d * h.w; }
  }
  return { x, y: y + floorLift(x, y, z), z, yaw };
}
// Characters face the way they move: the heading of the path around t, blended in as they speed up and out as
// they stop (a short window, so turns are smooth). A move key with "face": false (or ease "step") keeps its yaw.
function moveHeading(path, t) {
  const P = (u) => samplePath(path, u, ['pos']).pos;
  let hx = 0, hz = 0, w = 0, wMax = 0;
  for (let k = -3; k <= 3; k++) {
    const u = t + k * 0.08, wk = 1 - Math.abs(k) / 4; wMax += wk;
    const key = path.find(m => m.t >= u);
    if (!key || key === path[0] || key.face === false || key.ease === 'step') continue;
    const a = P(u - 0.04), b = P(u + 0.04), dx = b[0] - a[0], dz = b[2] - a[2], len = Math.hypot(dx, dz), sp = len / 0.08;
    if (sp < 0.4 || sp > 40) continue;                    // standing, or a jump cut
    const f = Math.min(1, (sp - 0.4) / 0.8) * wk; hx += dx / len * f; hz += dz / len * f; w += f;
  }
  if (w < 1e-3) return null;
  return { yaw: Math.atan2(hx, hz), w: Math.min(1, w / wMax * 1.6) };
}
// moves: [{char, t, pos: [x, z] or [x, y, z], yaw, ease: io|linear|in|out|step, face: false keeps yaw while moving}]
let MOVES = {};
function buildMoves() {
  MOVES = {};
  for (const id in chars) {
    const cfg = chars[id].cfg;
    let last = [cfg.position?.[0] || 0, cfg.position?.[1] || 0, cfg.position?.[2] || 0], lastYaw = cfg.rotationY || 0;
    const ms = (S_.moves || []).filter(m => m.char === id).map(m => ({ ...m, t: parseT(m.t) })).sort((a, b) => a.t - b.t);
    if (!ms.length) continue;
    MOVES[id] = [{ t: -1e9, pos: last, yaw: lastYaw }, ...ms.map(m => {
      const pos = m.pos ? (m.pos.length === 3 ? m.pos : [m.pos[0], last[1], m.pos[1]]) : last;
      last = pos; lastYaw = m.yaw ?? lastYaw;
      return { t: m.t, pos, yaw: lastYaw, ease: m.ease, face: m.face };
    })];
  }
}
// "floor": true props (roads, porches, room floors): characters standing on one are lifted onto its top
let FLOORS = [], HELD = [];
function floorLift(x, y, z) {
  let lift = 0;
  for (const f of FLOORS) {
    const top = f.pos[1] + f.size[1] / 2;
    if (Math.abs(x - f.pos[0]) <= f.size[0] / 2 && Math.abs(z - f.pos[2]) <= f.size[2] / 2 && top > y && top - y < 0.7) lift = Math.max(lift, top - y);
  }
  return lift;
}
function charState(id, t) {
  const c = chars[id], cfg = c.cfg;
  if (cfg.grow) { // "grow": [{t, scale}] - the character grows up (scale eases between keys)
    const g = cfg._grow || (cfg._grow = cfg.grow.map(k => ({ t: parseT(k.t), s: k.scale })));
    let sc = g[0].s;
    for (let i = 0; i < g.length; i++) { if (t >= g[i].t) sc = g[i].s; if (i + 1 < g.length && t >= g[i].t && t < g[i + 1].t) { const u = smooth((t - g[i].t) / (g[i + 1].t - g[i].t)); sc = lerp(g[i].s, g[i + 1].s, u); } }
    if (t < g[0].t) sc = g[0].s;
    cfg.scale = sc; c.root.scaling.setAll(sc);
  }
  if (cfg.outfitFrom != null && c.plainMats) { // "outfitFrom": time - the outfit goes on at that time (plain blocks before)
    const on = t >= (cfg._of ??= parseT(cfg.outfitFrom));
    for (const [m, plain] of c.plainMats) { const want = on ? c.outfitMat : plain; if (m.material !== want) m.material = want; }
  }
  const { x, y, z, yaw } = charPos(id, t);
  const p = ANIMS.idle(t);
  for (const a of ACTIONS) {
    if (a.char !== id || !ANIMS[a.anim]) continue;
    const fade = a.fade ?? 0.2, w = Math.min(smooth((t - a.start) / fade), smooth((a.end - t) / fade));
    if (w <= 0) continue;
    const q = ANIMS[a.anim](t - a.start, a.end - a.start);
    for (const k of KEYS) p[k] = lerp(p[k], q[k], w);
  }
  if (cfg.bob !== false) for (const ln of TL.lines) if (ln.char === id) for (const wd of ln.words) { // head bob per spoken word
    const u = (t - wd.start) / Math.max(0.12, wd.end - wd.start);
    if (u >= 0 && u <= 1) { p.headPitch += 0.07 * S(u * PI); p.headRoll += 0.03 * S(u * PI) * (wd.w.length % 2 ? 1 : -1); }
  }
  c.apply(p, x, y, z, yaw);
  c.setButton(t); c.setFace(t);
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
// impact snap (measured frame by frame from a reference Short): the shot starts zoomed in ~1.5x and rolled ~20 deg,
// springs back (roll -20, +5, -1.5 deg; period 0.4 s) while the zoom eases out, and settles in ~0.5 s. amp scales it.
// "zoomOut": 1.3 widens every shot's view by that factor (same camera spot, so it never pushes a camera into a wall)
function zoomOut(fov) { const z = S_?.zoomOut || 1; return z === 1 ? fov : Math.min(80, 2 * Math.atan(Math.tan((fov || 40) * PI / 360) * z) * 180 / PI); }
function snapCam(cam, t, o) {
  const a = o.amp ?? 1, ex = (tau) => Math.exp(-t / tau);
  const roll = a * (o.roll ?? -20) * PI / 180 * ex(0.16) * Math.cos(2 * PI * t / 0.4);
  const zoom = 1 - (1 - 1 / (o.zoom ?? 1.52)) * Math.min(1, a) * ex(0.12);     // < 1: narrower view (zoomed in)
  const y0 = o.y ?? -0.105, sx = a * (o.x ?? 0.27) * ex(0.1) * Math.cos(2 * PI * t / 0.14), sy = a * (y0 * 0.65 * ex(0.04) + y0 * 0.35 * ex(0.5));
  const fv = (cam.fov || 40) * PI / 180, fov2 = 2 * Math.atan(Math.tan(fv / 2) * zoom);
  const dv = cam.target.map((v, k) => v - cam.pos[k]), dl = Math.hypot(...dv), fw = dv.map(v => v / dl);
  let rt = [fw[2], 0, -fw[0]]; const rl = Math.hypot(...rt) || 1; rt = rt.map(v => v / rl);
  const up = [fw[1] * rt[2] - fw[2] * rt[1], fw[2] * rt[0] - fw[0] * rt[2], fw[0] * rt[1] - fw[1] * rt[0]];
  const hy = Math.tan(fov2 / 2) * dl, hx = hy * W / H;                          // half frame size at the target distance
  return { ...cam, fov: fov2 * 180 / PI, roll: (cam.roll || 0) + roll, target: cam.target.map((v, k) => v - rt[k] * sx * 2 * hx + up[k] * sy * 2 * hy) };
}
// ---------- Particles: "particles": [{...emitter}] in script.json ----------
// Deterministic (every particle's state is a formula of t), drawn as camera-facing soft sprites (thin instances).
// Emitter: { t: time or [t0, t1] (stream), count (burst) or rate (per second), pos [x,y,z], radius (spawn sphere) or
//   box [w,h,d], dir [x,y,z] (main direction), speed [min,max], spread 0..1 (0 = straight along dir, 1 = any way),
//   gravity (studs/s^2, negative rises), drag (0..3), life [min,max] s, size [start,end] studs, colors [...hex],
//   alpha (0..1), blend "add" (glows: sparks, magic) | "alpha" (smoke, mist, dust), seed }
let PARTS = null;
function buildParticles(script) {
  PARTS = null; const ems = script.particles || []; if (!ems.length) return;
  const tex = new B.DynamicTexture('partTex', { width: 64, height: 64 }, scene, true), g = tex.getContext();
  const gr = g.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.3, 'rgba(255,255,255,0.6)'); gr.addColorStop(0.65, 'rgba(255,255,255,0.18)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = gr; g.fillRect(0, 0, 64, 64); tex.update(true); tex.hasAlpha = true;
  const mk = (name, add) => {
    const m = B.MeshBuilder.CreatePlane(name, { size: 1 }, scene), mt = new B.StandardMaterial(name + 'Mat', scene);
    mt.disableLighting = true; mt.diffuseColor = Color3.Black(); mt.emissiveColor = Color3.White(); mt.opacityTexture = tex; mt.backFaceCulling = false;
    if (add) mt.alphaMode = B.Engine.ALPHA_ADD;
    m.material = mt; m.isPickable = false; m.hasVertexAlpha = true; m.alwaysSelectAsActiveMesh = true; return m;
  };
  const sets = { add: { mesh: mk('partsAdd', true), list: [] }, alpha: { mesh: mk('partsAlpha', false), list: [] } };
  let seedBase = 1;
  for (const e of ems) {
    let st = (e.seed ?? seedBase++) * 9973 + 17; const R = () => { st = (st * 16807) % 2147483647; return (st - 1) / 2147483646; };
    const rng2 = (v, d) => Array.isArray(v) ? v[0] + (v[1] - v[0]) * R() : (v ?? d);
    const ts = Array.isArray(e.t) ? e.t.map(parseT) : [parseT(e.t), parseT(e.t)];
    const n = Array.isArray(e.t) ? Math.round((ts[1] - ts[0]) * (e.rate || 20)) : (e.count || 20);
    const dir = e.dir || [0, 1, 0], dl = Math.hypot(...dir) || 1, cols = (e.colors || ['#FFFFFF']).map(c => Color3.FromHexString(c));
    const set = sets[e.blend === 'alpha' ? 'alpha' : 'add'];
    for (let k = 0; k < n; k++) {
      const t0 = Array.isArray(e.t) ? ts[0] + (ts[1] - ts[0]) * (k + R()) / n : ts[0] + (e.jitter || 0) * R();
      let u = [R() * 2 - 1, R() * 2 - 1, R() * 2 - 1]; const ul = Math.hypot(...u) || 1; u = u.map(v => v / ul);
      const sp = rng2(e.speed, 2), spr = e.spread ?? 0.6;
      const v = dir.map((d, i) => (d / dl * (1 - spr) + u[i] * spr) * sp);
      const off = e.box ? e.box.map(w => (R() - 0.5) * w) : u.map(x => x * (e.radius || 0) * Math.cbrt(R()));
      set.list.push({ t0, life: rng2(e.life, 1.2), p: e.pos.map((x, i) => x + off[i]), v, g: e.gravity || 0, drag: e.drag || 0,
        s0: rng2(e.size?.[0] ?? e.size, 0.3) * (e.sizeVar ? 1 + e.sizeVar * (R() - 0.5) : 1), s1: e.size?.[1] ?? (e.size?.[0] ?? 0.3) * 0.2,
        c: cols[Math.floor(R() * cols.length)], a: e.alpha ?? 1, fadeIn: e.fadeIn ?? 0.08 });
    }
  }
  for (const k in sets) { const S = sets[k]; S.list.sort((a, b) => a.t0 - b.t0); S.mat = new Float32Array(S.list.length * 16); S.col = new Float32Array(S.list.length * 4); S.mesh.thinInstanceSetBuffer('matrix', S.mat, 16, false); S.mesh.thinInstanceSetBuffer('color', S.col, 4, false); S.mesh.thinInstanceCount = 0; }
  PARTS = sets;
}
function updateParticles(t) {
  if (!PARTS) return;
  camera.computeWorldMatrix(true);
  const q = new Quaternion(); camera.getWorldMatrix().decompose(undefined, q);
  const M = new B.Matrix(), sc = new Vector3(), tr = new Vector3();
  for (const k in PARTS) {
    const S = PARTS[k]; let n = 0;
    for (const p of S.list) {
      if (p.t0 > t) break;
      const a = t - p.t0; if (a >= p.life) continue;
      const u = a / p.life, dg = p.drag ? (1 - Math.exp(-p.drag * a)) / p.drag : a;          // distance factor with drag
      tr.set(p.p[0] + p.v[0] * dg, p.p[1] + p.v[1] * dg - 0.5 * p.g * a * a, p.p[2] + p.v[2] * dg);
      const s = p.s0 + (p.s1 - p.s0) * u; sc.set(s, s, s);
      B.Matrix.ComposeToRef(sc, q, tr, M); M.copyToArray(S.mat, n * 16);
      const al = p.a * Math.min(1, a / Math.max(0.001, p.fadeIn * p.life)) * (1 - u) * (1 - u * 0.3);
      const m = k === 'add' ? al : 1;
      S.col[n * 4] = p.c.r * m; S.col[n * 4 + 1] = p.c.g * m; S.col[n * 4 + 2] = p.c.b * m; S.col[n * 4 + 3] = al; n++;
    }
    S.mesh.thinInstanceCount = n; S.mesh.thinInstanceBufferUpdated('matrix'); S.mesh.thinInstanceBufferUpdated('color');
  }
}
function holdXf(h) { // where a held prop sits for hold entry h, from the character's current pose
  const c = chars[h.char], chain = (j) => { const l = []; for (let n = j; n; n = n.parent) l.unshift(n); l.forEach(n => n.computeWorldMatrix(true)); return j.getWorldMatrix(); };
  const HAND = [0, -1.8, 0], o = h.offset || [0, 0, 0];
  let pos, q, scale = 1;   // "scaleWith": the prop grows with the character (a backpack on a kid who grows up)
  if (h.hand === 'back') { // worn on the torso (a backpack, something tucked in it): offset in torso studs, from the torso's centre
    const wm = chain(c.j.root), rq = new Quaternion(), sv = new Vector3(); wm.decompose(sv, rq);
    pos = Vector3.TransformCoordinates(new Vector3(...o), wm); q = rq; if (h.scaleWith) scale = sv.y;
  } else if (h.hand === 'both') { // between the hands, oriented with the torso
    const a = Vector3.TransformCoordinates(new Vector3(...HAND), chain(c.j.lsh)), b = Vector3.TransformCoordinates(new Vector3(...HAND), chain(c.j.rsh));
    const wm = chain(c.j.root), rq = new Quaternion(); wm.decompose(undefined, rq);
    pos = a.add(b).scale(0.5).add(Vector3.TransformNormal(new Vector3(...o), wm)); q = rq;
  } else {
    const wm = chain(h.hand === 'l' ? c.j.lsh : c.j.rsh), rq = new Quaternion(); wm.decompose(undefined, rq);
    pos = Vector3.TransformCoordinates(new Vector3(HAND[0] + o[0], HAND[1] + o[1], HAND[2] + o[2]), wm); q = rq;
  }
  const r = h.rot || [0, 0, 0];
  return { pos, scale, q: q.multiply(Quaternion.RotationYawPitchRoll(r[1], r[0], r[2])) };
}

let POSE_T = 0, HIDE_PASS = false;
// Which characters block each shot: someone between the camera and what it looks at
// at any of 9 moments of the shot. They stay hidden for the whole shot; the shot's own focus never is.
function blockers(cam, t, keep, out) {
  const P = cam.pos, Tg = cam.target, dv = Tg.map((v, k) => v - P[k]), dl = Math.hypot(...dv) || 1, u = dv.map(v => v / dl);
  for (const id in chars) {
    if (keep.has(id)) continue;
    const q = charPos(id, t), sc = chars[id].cfg.scale || 1;
    for (const hy of [1.2, 2.8, 4.6]) { // legs, torso, head
      const w = [q.x - P[0], q.y + hy * sc - P[1], q.z - P[2]], s = w[0] * u[0] + w[1] * u[1] + w[2] * u[2];
      const perp = Math.hypot(...w.map((v, k) => v - s * u[k]));
      if (s > -0.8 && s < dl - 1.0 && perp < 1.7 * sc) { out.add(id); break; }
    }
  }
}
function hideSets() {
  if (!SHOTS) return;
  HIDE_PASS = true;
  for (let i = 0; i < SHOTS.length; i++) {
    const sh = SHOTS[i], end = SHOTS[i + 1]?.start ?? TL.duration, out = new Set();
    const keep = new Set([sh.track, sh.focus, ...(sh.require || [])].filter(x => typeof x === 'string'));
    for (let k = 0; k < 9; k++) { const t = sh.start + (end - sh.start) * (k + 0.5) / 9; blockers(poseAt(t), t, keep, out); }
    sh._hide = out;
  }
  HIDE_PASS = false;
}
function poseAt(t) {
  POSE_T = t;
  for (const id in chars) charState(id, t);
  for (const p of LIVE_PROPS) {
    const vis = !p.show || (t >= p.show[0] && t < p.show[1]);
    p.m.setEnabled(vis);
    if (vis && (p.keys || p.fall)) { const q = propState(p, t); p.m.position.set(...q.pos); p.m.rotation.set(q.rx + (p.rotX || 0), q.rotY, q.rz + (p.rotZ || 0)); }
    else if (vis && !p._placed && !p.child) { p.m.position.set(...p.pos); p.m.rotation.y = p.rotY || 0; p._placed = true; }
  }
  for (const p of HELD) {
    const h = p.hold.find(q => t >= q.t0 && t < q.t1);
    // let go with "settle": glide from where the hand let go to the prop's keyed spot (no jump)
    const rel = !h && p.m.isEnabled() && p.hold.find(q => q.settle && t >= q.t1 && t < q.t1 + q.settle);
    if (rel) {
      const r = rel._rel || (rel._rel = (() => { charState(rel.char, rel.t1 - 1e-4); const o = holdXf(rel); charState(rel.char, t); return o; })());
      const u = (t - rel.t1) / rel.settle, e = u * u * (3 - 2 * u), k = propState(p, t);
      const kq = Quaternion.RotationYawPitchRoll(k.rotY, k.rx + (p.rotX || 0), k.rz + (p.rotZ || 0));
      p.m.position.copyFrom(Vector3.Lerp(r.pos, new Vector3(...k.pos), e)); p.m.rotationQuaternion = Quaternion.Slerp(r.q, kq, e);
      continue;
    }
    if (!h || !p.m.isEnabled()) { if (p._scaled) { p.m.scaling.setAll(1); p._scaled = false; } if (p.m.rotationQuaternion) { p.m.rotationQuaternion = null; p._placed = false; if (!h && !(p.keys || p.fall)) { p.m.position.set(...p.pos); p.m.rotation.set(p.rotX || 0, p.rotY || 0, p.rotZ || 0); } } continue; }
    const o = holdXf(h); p.m.position.copyFrom(o.pos); p.m.rotationQuaternion = o.q;
    if (o.scale !== 1 || p._scaled) { p.m.scaling.setAll(o.scale); p._scaled = o.scale !== 1; }
  }
  for (const w of WATERS) animateWater(w, t);
  for (const o of MOTES) o.m.position.set(o.x + 0.4 * S(t * 0.5 + o.ph), o.y + 0.3 * S(t * 0.7 + o.ph * 2) + 0.15 * t, o.z + 0.4 * S(t * 0.4 + o.ph * 3));
  let cam;
  if (SHOTS) {
    let i = 0; while (i + 1 < SHOTS.length && SHOTS[i + 1].start <= t) i++;
    const sh = SHOTS[i], end = SHOTS[i + 1]?.start ?? TL.duration;
    const u = Math.min(1, Math.max(0, (t - sh.start) / Math.max(0.01, end - sh.start)));
    const w = 1 - Math.pow(1 - u, 2); // ease-out drift
    cam = { pos: sh.from.pos.map((v, k) => lerp(v, sh.to.pos[k], w)), target: sh.from.target.map((v, k) => lerp(v, sh.to.target[k], w)), fov: zoomOut(sh.from.fov), roll: sh.from.roll, shake: sh.shake };
    if (sh.track && !sh.pos) { // keep a moving focus character in frame
      const now = charPos(sh.track, t), d = [now.x - sh.base.x, now.y - sh.base.y, now.z - sh.base.z];
      cam.pos = cam.pos.map((v, k) => v + d[k]); cam.target = cam.target.map((v, k) => v + d[k]);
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
  } else cam = samplePath(S_.camera || [{ t: 0, pos: [0, 4.5, 9], target: [0, 3.3, 0], fov: 40 }], t, ['pos', 'target', 'fov', 'shake']);
  if (S_.openShake?.style === 'snap' && t < (S_.openShake.dur ?? 0.9)) cam = snapCam(cam, t, S_.openShake);
  if (SHOTS) { const sh = SHOTS.findLast?.(s => s.start <= t); if (sh?.snap && t - sh.start < (sh.snap.dur ?? 0.9)) cam = snapCam(cam, t - sh.start, sh.snap); }
  if (S_.openShake && S_.openShake.style !== 'snap' && t < S_.openShake.dur) { // a quick decaying rumble at the start of the video
    const k = S_.openShake.amp * Math.pow(1 - t / S_.openShake.dur, 2), n = (a, b) => S(t * a) * 0.6 + S(t * b + 1.3) * 0.4;
    cam = { ...cam, pos: [cam.pos[0] + k * n(53, 91), cam.pos[1] + k * n(47, 83), cam.pos[2] + k * 0.6 * n(61, 29)], target: [cam.target[0] + k * 0.5 * n(41, 77), cam.target[1] + k * 0.5 * n(59, 37), cam.target[2]], roll: (cam.roll || 0) + 0.02 * S_.openShake.amp * Math.pow(1 - t / S_.openShake.dur, 2) * n(43, 71) };
  }
  if (ORBIT) { // inspection camera (render.mjs --orbit): circle a character, nobody hidden
    const c = ORBIT.id.includes(',') ? (([x, y, z]) => ({ x, y, z }))(ORBIT.id.split(',').map(Number)) : charPos(ORBIT.id, t), a = ORBIT.yaw * PI / 180, ty = c.y + ORBIT.ty;
    cam = { pos: [c.x + ORBIT.dist * Math.sin(a), ty + ORBIT.h, c.z + ORBIT.dist * Math.cos(a)], target: [c.x, ty, c.z], fov: ORBIT.fov || 40 };
  }
  camera.position.set(...cam.pos);
  if (ORBIT) { for (const id in chars) chars[id].root.setEnabled(true); } else if (!HIDE_PASS) { // hide characters that would block the shot: decided once per shot (setup, hideSets), so nobody pops in or out mid-shot
    const cur = SHOTS ? SHOTS.find((s, i) => s.start <= t && !(SHOTS[i + 1]?.start <= t)) : null;
    let hide = cur?._hide;
    if (!hide) { hide = new Set(); blockers(cam, t, new Set([cur?.track, cur?.focus, ...(cur?.require || [])].filter(x => typeof x === 'string')), hide); } // before hideSets (auto framing): this frame only
    for (const id in chars) chars[id].root.setEnabled(!hide.has(id));
    if (hide.size) for (const p of HELD) { const h = p.hold.find(q => t >= q.t0 && t < q.t1); if (h && hide.has(h.char)) p.m.setEnabled(false); }   // what a hidden character carries goes with them
  }
  camera.fov = (cam.fov || 40) * PI / 180;
  camera.upVector.set(0, 1, 0); // Babylon turns upVector with any roll; reset it or rolls pile up frame after frame
  camera.setTarget(new Vector3(...cam.target));
  camera.rotation.z = 0;
  if (cam.roll) camera.rotation.z += cam.roll;
  if (cam.shake) camera.rotation.z += 0.01 * cam.shake * S(t * 37);
  return cam;
}

let ORBIT = null;
export function setOrbit(o) { ORBIT = o; }
export function renderAt(t) {
  const cam = poseAt(t);
  updateParticles(t);
  if (SUN) SUN.position = new Vector3(...cam.target).subtract(SUN.direction.scale(80));
  if (FILL && S_.cameraFill !== false) { // fill from the camera: faces toward the lens never sit in deep shadow; stronger and warmer when the shot looks into the sun
    const fwd = new Vector3(...cam.target).subtract(camera.position).normalize();
    FILL.direction = fwd.add(new Vector3(0, -0.12, 0)).normalize();
    const back = Math.max(0, -Vector3.Dot(SUN.direction.normalize(), fwd));
    FILL.intensity = FILL_BASE.i * (0.85 + 2.2 * back);
    FILL.diffuse = Color3.Lerp(FILL_BASE.c, Color3.FromHexString('#FFE6CC'), 0.6 * back);
  }
  updateRatings(t);
  if (PIPE?.depthOfFieldEnabled) PIPE.depthOfField.focusDistance = Vector3.Distance(camera.position, new Vector3(...cam.target)) * 1000;
  scene.render();
  out2d.clearRect(0, 0, W, H); out2d.drawImage(glCanvas, 0, 0, W, H);
  const aw = activeWord(TL.lines, t);
  drawSubtitle(out2d, aw, t, aw ? (S_.characters?.[aw.char]?.subtitleColor || '#FFFFFF') : '#fff');
  return outCanvas.toDataURL('image/jpeg', 0.93);
}

// Staging check: characters standing in each other or inside props, sampled over the whole timeline.
// Returns [{t0, t1, what}] intervals. Run: node scripts/render.mjs shorts/<name> --check
export function checkScene(step = 0.1) {
  const ids = Object.keys(chars), found = new Map();
  const add = (k, t) => { const r = found.get(k); if (r && t - r.t1 <= step * 1.5) r.t1 = t; else if (!r) found.set(k, { t0: t, t1: t }); else found.set(k + '#' + t, { t0: t, t1: t }); };
  const solid = PROPS.filter(p => !p.glow && !p.child && p.alpha === undefined && !p.noCollide && !p.floor && !p.hold);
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
        const top = q[1] + hs[1], bot = q[1] - hs[1];
        if (top <= c.y + 0.06 || bot >= c.y + 5 * sc) continue; // floor under the feet, or above the head
        const ry = (p.keys || p.fall) ? propState(p, t).rotY : (p.rotY || 0), co = Math.cos(ry), si = Math.sin(ry), wx = c.x - q[0], wz = c.z - q[2];
        const dx = Math.max(0, Math.abs(co * wx - si * wz) - hs[0]), dz = Math.max(0, Math.abs(si * wx + co * wz) - hs[2]); // in the prop's own frame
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
    if (whole) for (const n of ['torso', 'larm', 'rarm', 'lleg', 'rleg']) { const m = part(n); if (m) pts.push([n, m.getBoundingInfo().boundingBox.centerWorld]); }
    if (whole) { const lb = part('lleg')?.getBoundingInfo().boundingBox; if (lb) pts.push(['feet', new Vector3(lb.centerWorld.x, lb.minimumWorld.y, lb.centerWorld.z)]); }
    const R = RATINGS[id], rk = R && keyAt(R.r, POSE_T);
    if (rk && rk.v != null) { // the star rating badge over the head must be in frame (clear of the top bar) and not hidden
      const wm = c.root.getWorldMatrix(), bc = Vector3.TransformCoordinates(new Vector3(0, R.h, 0), wm), right = camera.getDirection(new Vector3(1, 0, 0)).scale(1.0 * sc);
      const bpts = [bc.add(right), bc.subtract(right), bc.add(new Vector3(0, 0.45 * sc, 0))];
      if (!bpts.every(v => inFrame(v, 0.03)) || project(bc)[1] < 0.07) out.push(`${id} rating cut off`);
      else { const m = hitBy(bc), o = m && ownerOf(m); if (m && o !== id && !(!o && PROPS.some(p => p.glow && p.m === m))) out.push(`${id} rating blocked by ${o || PROPS.find(p => p.m === m)?.id || m.name}`); }
    }
    if (fogged(hc)) out.push(`${id} lost in fog`);
    const off = [...new Set(pts.filter(([, v]) => !inFrame(v)).map(([n]) => n))];
    if (off.length) out.push(`${id} cut off (${off.join(', ')})`);
    { // big enough to read: the whole body at least a fifth of the frame height, a head at least a tenth
      const ps = pts.filter(([n]) => whole ? (n === 'head top' || n === 'feet') : (n === 'head top' || n === 'chin')).map(([, v]) => project(v));
      const hgt = ps.length === 2 ? Math.hypot((ps[0][0] - ps[1][0]) * 9 / 16, ps[0][1] - ps[1][1]) : 1; // screen length, so a body seen from above counts too
      if (hgt < (whole ? MIN_BODY : 0.1)) out.push(`${id} too small (${(hgt * 100).toFixed(0)}% of frame height)`);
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
  MIN_BODY = sh.type === 'establish' || (sh.require || []).some(id => { const p = PROPS.find(q => q.id === id); return p && Math.max(...p.size) > 6; }) ? 0.12 : 0.2;
  const under = (m, j) => { for (let x = m; x; x = x.parent) if (x === j) return true; return false; };
  const insideOwn = (p) => { const c = Math.cos(p.rotY || 0), s = Math.sin(p.rotY || 0), dx = cp.x - p.pos[0], dz = cp.z - p.pos[2];
    const lx = c * dx - s * dz, lz = s * dx + c * dz; return Math.abs(lx) < p.size[0] / 2 && Math.abs(cp.y - p.pos[1]) < p.size[1] / 2 && Math.abs(lz) < p.size[2] / 2; };
  for (const p of PROPS) if (!p.glow && p.alpha === undefined && p.m.isEnabled() && (p.merged ? insideOwn(p) : p.m.getBoundingInfo().boundingBox.intersectsPoint(cp))) { issues.push(`camera inside ${p.id || p.m.name}`); break; }
  if (sh.type === 'wrist' && chars[sh.track]?.btnMesh) {
    const bm = chars[sh.track].btnMesh, bp = bm.getAbsolutePosition(), [x, y, z] = project(bp);
    if (!chars[sh.track].root.isEnabled()) issues.push('button owner hidden');
    if (z < 0 || z > 1 || x < 0.08 || x > 0.92 || y < 0.06 || y > 0.9) issues.push('button out of frame');
    else { const pt = bp.add(cp.subtract(bp).normalize().scale(0.1)), d = pt.subtract(cp), hit = scene.pickWithRay(new B.Ray(cp, d.normalizeToNew(), d.length() - 0.05), pickable);
      if (hit?.hit && !under(hit.pickedMesh, chars[sh.track].j.lsh)) issues.push(`button blocked by ${ownerOf(hit.pickedMesh) || hit.pickedMesh.name}`); }
    const nrm = Vector3.TransformNormal(new Vector3(0, 1, 0), bm.getWorldMatrix()).normalize();
    if (Vector3.Dot(nrm, cp.subtract(bp).normalize()) < 0.2) issues.push('button faces away');
  } else if (typeof sh.focus === 'string' && (chars[sh.focus] || PROPS.some(p => p.id === sh.focus))) {
    const whole = !['close', 'face'].includes(sh.type), big = sh.type === 'top' || sh.type === 'establish';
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
const ALT_TYPES = ['medium', 'close', 'side', 'low', 'face', 'wide'];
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
function autoFrame(cache = []) {
  AUTOFRAME_LOG = []; const TA = performance.now();
  assignShows();
  for (let i = 0; i < SHOTS.length; i++) {
    const orig = SHOTS[i], end = SHOTS[i + 1]?.start ?? TL.duration;
    const hit = cache.find(c => c._sig === orig._sig && JSON.stringify(c.require || []) === JSON.stringify(orig.require || []));
    if (hit) { SHOTS[i] = hit; continue; }
    if (orig.pos || orig.fixed || ((orig.type === 'establish' || orig.type === 'top') && !orig.require?.length)) continue;
    const ts = [0.03, 0.15, 0.27, 0.39, 0.5, 0.62, 0.74, 0.86, 0.97].map(u => orig.start + u * (end - orig.start - 0.034));
    const score = (shot) => { SHOTS[i] = shot; let n = 0; for (const t of ts) { const k = frameIssues(t).issues.length; n += k ? 100 + k : 0; } return n; }; // bad frames first, then how many problems
    let best = orig, bestS = score(orig);
    if (!bestS) { SHOTS[i] = orig; continue; }
    const base = { _sig: orig._sig, start: orig.start, type: orig.type, focus: orig.focus, tweak: orig.tweak, push: orig.push, track: orig.track, shake: orig.shake, snap: orig.snap, require: orig.require };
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
    SHOTS[i] = best; S_.timing && console.error(`[timing] shot ${i} ${orig.type} cands ${cands.length} score ${bestS} ${((performance.now() - TA) / 1000).toFixed(1)}s`);
    AUTOFRAME_LOG.push({ shot: i, t: +orig.start.toFixed(2), was: orig.type, now: best.type + (best.focus !== orig.focus ? ' on ' + best.focus : ''), ok: bestS === 0, left: Math.round(bestS / 100) });
  }
}
let AUTOFRAME_LOG = [], SHOWN = {};
// things each line mentions (dialogue "show": [ids]): how many of the line's frames show them clearly
export const shownLog = () => Object.values(SHOWN);
export const autoFrameLog = () => AUTOFRAME_LOG;
export const shotsDump = () => SHOTS;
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
