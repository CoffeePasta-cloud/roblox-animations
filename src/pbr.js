// PBR look for engine.js ("pbr": true in script.json): material conversion, image-based light, a hand torch (spot light, cookie,
// volumetric beam, bounce light, dust), moonlight shafts, skinned creatures, ghost outlines. Every piece is opt-in from script.json.
const B = window.BABYLON;
const { Vector3, Color3, Quaternion, Matrix } = B;
const lin = (h) => Color3.FromHexString(h).toLinearSpace();
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const rnd = (i) => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
export const stepKeys = (ks, t, d = 1) => { if (!ks?.length) return d; if (t <= ks[0][0]) return ks[0][1]; for (let i = 1; i < ks.length; i++) if (t < ks[i][0]) { const [a, x, e] = ks[i - 1], [b, y] = ks[i]; return e === 'step' ? x : x + (y - x) * (t - a) / Math.max(1e-6, b - a); } return ks.at(-1)[1]; };

// ---------- Image-based light and tone mapping ----------
export async function environment(scene, L) {
  const ip = scene.imageProcessingConfiguration, T = B.ImageProcessingConfiguration;
  ip.toneMappingEnabled = true; ip.toneMappingType = L.toneMapping === 'neutral' ? T.TONEMAPPING_KHR_PBR_NEUTRAL : T.TONEMAPPING_ACES; ip.exposure = L.exposure;
  if (L.env) {
    const tx = B.CubeTexture.CreateFromPrefilteredData(L.env, scene);
    await new Promise((ok, no) => tx.isReady() ? ok() : (tx.onLoadObservable.addOnce(ok), setTimeout(() => no(new Error('env ' + L.env)), 20000)));
    scene.environmentTexture = tx; scene.environmentIntensity = L.envIntensity ?? 0.3;
  }
}

// ---------- StandardMaterial -> PBRMaterial ----------
const TEX = {};
function texSet(scene, n) { // assets/textures/<n>_{albedo,normal,orm}.jpg; orm = AO (R), roughness (G), metallic (B)
  return TEX[n] ??= Object.fromEntries(['albedo', 'normal', 'orm'].map(k => { const t = new B.Texture(`/assets/textures/${n}_${k}.jpg`, scene); t.anisotropicFilteringLevel = 8; t.gammaSpace = k === 'albedo'; return [k, t]; }));
}
export function toPBR(scene, m, o = {}) {
  if (!(m instanceof B.StandardMaterial) || m.disableLighting) return m;   // glow / flat / unlit parts stay as they are
  const p = new B.PBRMaterial(m.name, scene), set = o.tex && texSet(scene, o.tex);
  p.albedoColor = m.diffuseColor.toLinearSpace(); p.albedoTexture = m.diffuseTexture; p.emissiveColor = m.emissiveColor.toLinearSpace(); p.emissiveTexture = m.emissiveTexture;
  p.useAlphaFromAlbedoTexture = m.useAlphaFromDiffuseTexture; p.bumpTexture = m.bumpTexture; p.alpha = m.alpha; p.backFaceCulling = m.backFaceCulling; p.twoSidedLighting = m.twoSidedLighting; p.zOffset = m.zOffset;
  p.metallic = o.metal ?? 0; p.roughness = o.rough ?? 0.75;
  if (set) { // albedo x tint, tangent normals, channel-packed AO / roughness / metallic
    p.albedoTexture = set.albedo; p.bumpTexture = set.normal; p.metallicTexture = set.orm; p.metallic = o.metal ?? 1; p.roughness = o.rough ?? 1;
    p.useRoughnessFromMetallicTextureGreen = true; p.useRoughnessFromMetallicTextureAlpha = false; p.useMetallnessFromMetallicTextureBlue = true; p.useAmbientOcclusionFromMetallicTextureRed = true;
  }
  p.enableSpecularAntiAliasing = true; p.metadata = m.metadata;
  Object.defineProperty(p, 'diffuseTexture', { get() { return p.albedoTexture; }, set(v) { p.albedoTexture = v; } });   // face swaps keep working
  return p;
}
export function worldUV(mesh, size, pos, tile) { // box faces textured at a fixed scale (studs per repeat), continuous over neighbouring boxes
  const P = mesh.getVerticesData('position'), N = mesh.getVerticesData('normal'), U = []; const w = Array.isArray(tile) ? tile : [tile, tile];
  for (let i = 0; i < P.length; i += 3) {
    const a = [0, 1, 2].map(k => Math.abs(N[i + k])), k = a.indexOf(Math.max(...a)), q = [0, 1, 2].map(j => P[i + j] + pos[j]);
    const [u, v] = k === 0 ? [q[2], q[1]] : k === 1 ? [q[0], q[2]] : [q[0], q[1]]; U.push(u / w[0], v / w[1]);
  }
  mesh.setVerticesData('uv', U);
}

// ---------- Volumetrics ----------
const COMMON = `precision highp float; varying vec3 vW; uniform vec3 camPos, camFwd, colour; uniform vec2 screen; uniform sampler2D depthS; uniform float time, k; uniform vec2 fogE;
float fogK(float d){ return clamp((fogE.y - d) / (fogE.y - fogE.x), 0., 1.); }
float h3(vec3 p){ p = fract(p * .3183099 + .1); p *= 17.; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float vn(vec3 x){ vec3 i = floor(x), f = fract(x); f = f*f*(3.-2.*f); return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z); }
float haze(vec3 p){ return .45 + .75 * vn(p * .55 + vec3(.0,-.12,.2) * time) * (.6 + .8 * vn(p * 1.7 + vec3(.1,.07,-.15) * time)); }
float sceneT(vec3 rd){ float z = abs(texture2D(depthS, gl_FragCoord.xy / screen).r); return z < .01 ? 1e4 : z / max(.05, dot(rd, camFwd)); }
`;
B.Effect.ShadersStore.volVertexShader = 'precision highp float; attribute vec3 position; uniform mat4 world, viewProjection; varying vec3 vW; void main(){ vec4 w = world * vec4(position, 1.); vW = w.xyz; gl_Position = viewProjection * w; }';
// torch beam: marches the view ray through the cone; light scattered toward the eye is stronger when looking into the lamp
B.Effect.ShadersStore.beamFragmentShader = COMMON + `uniform vec3 apex, dir; uniform float cosA, cosI, len;
void main(){ vec3 rd = normalize(vW - camPos); vec3 co = camPos - apex; float dv = dot(rd, dir), dc = dot(co, dir), c2 = cosA * cosA;
  float a = dv*dv - c2, b = 2.*(dv*dc - dot(rd,co)*c2), c = dc*dc - dot(co,co)*c2, D = b*b - 4.*a*c; if (D < 0.) discard; D = sqrt(D);
  float t0 = (-b - D)/(2.*a), t1 = (-b + D)/(2.*a); if (t0 > t1) { float q = t0; t0 = t1; t1 = q; }
  float s, e; if (a < 0.) { if (dc + t0*dv < 0.) discard; s = t0; e = t1; } else if (dv > 0.) { s = t1; e = 1e3; } else { s = -1e3; e = t0; }
  if (dv > 1e-3) e = min(e, (len - dc) / dv); if (dv < -1e-3) s = max(s, (len - dc) / dv);
  s = max(s, 0.); e = min(e, sceneT(rd)); if (e <= s) discard;
  float sum = 0., n = 20., dt = (e - s) / n, j = h3(vec3(gl_FragCoord.xy, 3.1)); 
  for (float i = 0.; i < 20.; i++) { vec3 p = camPos + rd * (s + (i + j) * dt), q = p - apex; float r = length(q), ca = dot(q, dir) / r;
    float sp = smoothstep(cosA, cosI, ca); sum += sp * (.25 + .75 * sp * sp) / (1.2 + r * r * .22) * haze(p) * exp(-.05 * r) * smoothstep(len, len * .6, r) * fogK(s + (i + j) * dt); }
  float ph = .55 + 1.6 * pow(max(0., -dv), 6.);
  gl_FragColor = vec4(colour * sum * dt * ph * k, 1.); }`;
// light shaft: a slanted box of lit air behind a window; the ray's path length inside it
B.Effect.ShadersStore.shaftFragmentShader = COMMON + `uniform mat4 inv; 
void main(){ vec3 rd = normalize(vW - camPos); vec3 o = (inv * vec4(camPos, 1.)).xyz, d = (inv * vec4(rd, 0.)).xyz; vec3 a = (vec3(0.) - o) / d, b = (vec3(1.) - o) / d, mn = min(a, b), mx = max(a, b);
  float s = max(max(mn.x, max(mn.y, mn.z)), 0.), e = min(min(mx.x, min(mx.y, mx.z)), sceneT(rd)); if (e <= s) discard;
  float sum = 0., dt = (e - s) / 6., j = h3(vec3(gl_FragCoord.xy, 1.7)); for (float i = 0.; i < 6.; i++) { float t = s + (i + j) * dt; vec3 q = o + d * t; vec2 ed = smoothstep(vec2(0.), vec2(.14), q.xy) * smoothstep(vec2(0.), vec2(.14), 1. - q.xy); sum += ed.x * ed.y * (1. - .75 * q.z) * haze(camPos + rd * t) * fogK(t); }
  gl_FragColor = vec4(colour * sum * dt * k, 1.); }`;
function volMat(scene, frag, uniforms) {
  const m = new B.ShaderMaterial(frag, scene, { vertex: 'vol', fragment: frag }, { attributes: ['position'], uniforms: ['world', 'viewProjection', 'camPos', 'camFwd', 'colour', 'screen', 'time', 'k', 'fogE', ...uniforms], samplers: ['depthS'], needAlphaBlending: true });
  m.alphaMode = B.Constants.ALPHA_ONEONE; m.disableDepthWrite = true; m.depthFunction = B.Constants.ALWAYS; m.backFaceCulling = true; m.cullBackFaces = false; return m;
}
export class Volumes {
  constructor(scene, camera, W, H) {
    this.scene = scene; this.cam = camera; this.size = new B.Vector2(W, H); this.list = [];
    this.depth = scene.enableDepthRenderer(camera, false, true, B.Texture.NEAREST_SAMPLINGMODE, true); this.tex = this.depth.getDepthMap();
  }
  add(mesh, mat, update) { mesh.material = mat; mesh.isPickable = false; mesh.alwaysSelectAsActiveMesh = true; mesh.applyFog = false; mat.setTexture('depthS', this.tex); mat.setVector2('screen', this.size); const v = { mesh, mat, update }; this.list.push(v); return v; }
  opaque() { const vol = new Set(this.list.map(v => v.mesh)); this.tex.renderList = this.scene.meshes.filter(m => !vol.has(m) && !m.metadata?.noDepth && m.name !== 'sky' && !(m.material?.needAlphaBlending?.())); }
  shaft(o, a, b, c, colour, k) { // corner o, window edges a (along), b (up), c = light direction x length
    const M = Matrix.FromValues(a.x, a.y, a.z, 0, b.x, b.y, b.z, 0, c.x, c.y, c.z, 0, o.x, o.y, o.z, 1), m = B.MeshBuilder.CreateBox('shaft', { size: 1 }, this.scene);
    const P = m.getVerticesData('position'); for (let i = 0; i < P.length; i++) P[i] += 0.5; m.setVerticesData('position', P); m.bakeTransformIntoVertices(M);
    const mat = volMat(this.scene, 'shaft', ['inv']); mat.setMatrix('inv', Matrix.Invert(M)); mat.setColor3('colour', colour); const v = this.add(m, mat, () => mat.setFloat('k', v.k * this.kShaft)); v.k = k; if (M.determinant() < 0) mat.cullBackFaces = true; this.fixCull(v); return v;
  }
  fixCull(v) { v.mat.backFaceCulling = false; v.mat.depthFunction = B.Constants.ALWAYS; const I = v.mesh.getIndices(), P = v.mesh.getVerticesData('position'), c = [0, 0, 0]; for (let i = 0; i < P.length; i++) c[i % 3] += P[i] / (P.length / 3);   // keep only the faces turned away from the eye: each pixel is shaded once, also from inside
    const out = []; for (let i = 0; i < I.length; i += 3) { const V = [0, 1, 2].map(k => new Vector3(...P.slice(I[i + k] * 3, I[i + k] * 3 + 3))), n = Vector3.Cross(V[1].subtract(V[0]), V[2].subtract(V[0])); out.push(...(Vector3.Dot(n, V[0].subtract(new Vector3(...c))) > 0 ? [I[i], I[i + 1], I[i + 2]] : [I[i], I[i + 2], I[i + 1]])); }
    v.mesh.setIndices(out); v.mat.backFaceCulling = true; v.mat.cullBackFaces = false; v.mat.sideOrientation = B.Material.ClockWiseSideOrientation; }
  kShaft = 1;
  update(t) { const f = this.cam.getForwardRay(1).direction; for (const v of this.list) { v.mat.setVector3('camPos', this.cam.globalPosition); v.mat.setVector3('camFwd', f); v.mat.setFloat('time', t); v.mat.setVector2('fogE', new B.Vector2(this.scene.fogStart, this.scene.fogEnd)); v.update?.(t); } }
}

// ---------- Hand torch ----------
// script "flashlight": { char, joint, at, q (tools/grip.py), colour, intensity, angle, inner, beam, bounce, flicker: [[t, k, "step"?]], hall: { min, max },
//   drop: { t, keys: [{ t, pos, rot: [x, y, z], ease }] } }   after drop.t it leaves the hand and follows the keys
export class Torch {
  constructor(scene, o, vol, parent) {
    this.o = o; this.scene = scene; this.parent = parent; const c = this.colour = lin(o.colour || '#FFE9C4');
    const n = this.node = new B.TransformNode('torch', scene); n.rotationQuaternion = Quaternion.Identity();
    const mat = (name, col, metal, rough) => { const m = new B.PBRMaterial(name, scene); m.albedoColor = lin(col); m.metallic = metal; m.roughness = rough; return m; };
    const black = mat('torchBody', '#1E2126', .75, .42), steel = mat('torchRing', '#A9AFB8', 1, .28), red = mat('torchBtn', '#B22A22', 0, .4); this.meshes = [];
    const cyl = (d0, d1, h, z, m) => { const q = B.MeshBuilder.CreateCylinder('torchPart', { diameterBottom: d0, diameterTop: d1, height: h, tessellation: 28 }, scene); q.rotation.x = Math.PI / 2; q.position.z = z; q.material = m; q.parent = n; this.meshes.push(q); return q; };
    cyl(.40, .40, 1.5, 0, black); for (let i = 0; i < 6; i++) cyl(.43, .43, .07, -.5 + i * .17, black); cyl(.42, .42, .09, -.78, steel); cyl(.42, .70, .42, .94, black); cyl(.74, .74, .2, 1.22, steel);
    const b = B.MeshBuilder.CreateBox('torchPart', { width: .14, height: .1, depth: .26 }, scene); b.position.set(0, .22, .42); b.parent = n; b.material = red; this.meshes.push(b);
    const lens = this.lens = cyl(.62, .62, .03, 1.325, null), lm = this.lensMat = new B.StandardMaterial('torchLens', scene); lm.disableLighting = true; lens.material = lm;
    const s = this.spot = new B.SpotLight('torch', Vector3.Zero(), new Vector3(0, 0, 1), o.angle ?? .95, 1, scene); s.innerAngle = (o.angle ?? .95) * .7; s.diffuse = c; s.specular = c; s.falloffType = B.Light.FALLOFF_GLTF; s.range = 70;   // inverse square; the cookie shapes the spot
    s.shadowMinZ = .5; s.shadowMaxZ = o.range ?? 40; s.radius = .02;
    s.projectionTexture = this.cookie(); s.projectionTextureLightNear = .1; s.projectionTextureLightFar = 60;
    const g = this.bounceL = new B.PointLight('bounce', Vector3.Zero(), scene); g.diffuse = lin(o.bounceColour || '#E8D2AC'); g.specular = Color3.Black(); g.falloffType = B.Light.FALLOFF_STANDARD; g.range = 17;
    this.k = { intensity: o.intensity ?? 5000, beam: o.beam ?? 1, bounce: o.bounce ?? 2.2 };
    const len = o.beamLen ?? 24, a = (o.angle ?? .95) / 2, cone = B.MeshBuilder.CreateCylinder('beam', { diameterTop: 2 * len * Math.tan(a) * 1.05, diameterBottom: .02, height: len, tessellation: 40 }, scene);
    cone.bakeTransformIntoVertices(Matrix.Translation(0, len / 2, 0).multiply(Matrix.RotationX(Math.PI / 2))); cone.rotationQuaternion = Quaternion.Identity();
    const bm = volMat(scene, 'beam', ['apex', 'dir', 'cosA', 'cosI', 'len']); bm.setColor3('colour', c); bm.setFloat('cosA', Math.cos(a)); bm.setFloat('cosI', Math.cos((o.inner ?? .3) / 2)); bm.setFloat('len', len);
    this.beam = vol.add(cone, bm); vol.fixCull(this.beam); this.flare = this.disc(); this.dust(o.dust ?? 260);
  }
  cookie() { // what the reflector throws: hot centre, soft ring, faint uneven bands
    const N = 512, t = new B.DynamicTexture('cookie', N, this.scene, true), g = t.getContext(), im = g.createImageData(N, N);
    for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const u = (x - N / 2 + .5) / (N / 2), v = (y - N / 2 + .5) / (N / 2), r = Math.hypot(u, v), a = Math.atan2(v, u);
      let k = .30 + .70 * Math.exp(-((r / .27) ** 2)) + .16 * Math.exp(-(((r - .56) / .07) ** 2)) - .10 * Math.exp(-(((r - .42) / .05) ** 2)); k *= 1 + .05 * Math.sin(a * 3 + 1 + r * 9) + .03 * Math.sin(a * 7 + 2); k *= 1 - clamp((r - .80) / .18) ** 1.5;
      const i = 4 * (y * N + x); im.data[i] = 255 * clamp(k); im.data[i + 1] = 255 * clamp(k * (.985 - .05 * r)); im.data[i + 2] = 255 * clamp(k * (.97 - .13 * r)); im.data[i + 3] = 255; }
    g.putImageData(im, 0, 0); t.update(); t.wrapU = t.wrapV = B.Texture.CLAMP_ADDRESSMODE; return t;
  }
  radial(name, stops) { const t = new B.DynamicTexture(name, 256, this.scene, true), g = t.getContext(), q = g.createRadialGradient(128, 128, 0, 128, 128, 127); g.fillStyle = '#000'; g.fillRect(0, 0, 256, 256); stops.forEach(([a, c]) => q.addColorStop(a, c)); g.fillStyle = q; g.fillRect(0, 0, 256, 256); t.update(); return t; }
  glowMat(name, tex) { const m = new B.StandardMaterial(name, this.scene); m.disableLighting = true; m.emissiveTexture = tex; m.diffuseColor = Color3.Black(); m.alphaMode = B.Constants.ALPHA_ADD; m.alpha = .999; m.disableDepthWrite = true; m.backFaceCulling = false; m.fogEnabled = false; return m; }
  disc() { // glare round the lens, strongest when it points at the eye
    const m = B.MeshBuilder.CreatePlane('flare', { size: 1 }, this.scene); m.material = this.glowMat('flareM', this.radial('flareT', [[0, 'rgba(255,246,226,1)'], [.08, 'rgba(255,232,190,.75)'], [.25, 'rgba(230,190,130,.20)'], [.55, 'rgba(150,120,90,.05)'], [1, 'rgba(0,0,0,0)']]));
    m.billboardMode = B.Mesh.BILLBOARDMODE_ALL; m.metadata = { noDepth: true }; m.isPickable = false; return m;
  }
  dust(n) { const m = this.motes = B.MeshBuilder.CreatePlane('dust', { size: 1 }, this.scene); m.material = this.glowMat('dustM', this.radial('dustT', [[0, 'rgba(255,255,255,1)'], [.4, 'rgba(255,255,255,.4)'], [1, 'rgba(0,0,0,0)']])); m.metadata = { noDepth: true }; m.alwaysSelectAsActiveMesh = true; m.isPickable = false;
    this.nd = n; this.dm = new Float32Array(n * 16); this.dc = new Float32Array(n * 4); m.thinInstanceSetBuffer('matrix', this.dm, 16, false); m.thinInstanceSetBuffer('color', this.dc, 4, false); }
  world() { const c = []; for (let q = this.node; q; q = q.parent) c.unshift(q); c.forEach(q => q.computeWorldMatrix(true)); return this.node.getWorldMatrix(); }
  hold() { this.node.parent = this.parent; this.node.position.set(...this.o.at); this.node.rotationQuaternion = new Quaternion(...this.o.q); this.node.scaling.setAll(1); }
  prepare(poseAtT, parseT) { // where the torch is when it leaves the hand = the first key of the fall
    const d = this.o.drop; if (!d) return; poseAtT(parseT(d.t) - 1e-3); this.hold(); const q = new Quaternion(), p = new Vector3(), s = new Vector3(); this.world().decompose(s, q, p); this.sc = s.x;
    this.keys = [{ t: parseT(d.t), p, q }, ...d.keys.map(k => ({ t: parseT(k.t), p: new Vector3(...k.pos), q: Quaternion.FromEulerAngles(...k.rot), ease: k.ease }))];
  }
  update(t, cam, EASE) {
    const K = this.keys, n = this.node;
    if (K && t >= K[0].t) { let i = 0; while (i + 1 < K.length && K[i + 1].t <= t) i++; const a = K[i], b = K[i + 1] || a, u = a === b ? 0 : (EASE[b.ease] || ((x) => x))(clamp((t - a.t) / (b.t - a.t))); n.parent = null; n.scaling.setAll(this.sc); n.position.copyFrom(Vector3.Lerp(a.p, b.p, u)); n.rotationQuaternion = Quaternion.Slerp(a.q, b.q, u); } else this.hold();
    const M = this.world(), pos = Vector3.TransformCoordinates(new Vector3(0, 0, 1.36), M), dir = Vector3.TransformNormal(new Vector3(0, 0, 1), M).normalize(), f = this.level = stepKeys(this.o.flicker, t) * (1 + .018 * Math.sin(t * 31) + .012 * Math.sin(t * 53.7));
    const on = f > .004; this.spot.setEnabled(on); this.bounceL.setEnabled(on); this.beam.mesh.setEnabled(on && this.k.beam > 0); this.flare.setEnabled(on);
    this.spot.position.copyFrom(pos); this.spot.direction.copyFrom(dir); this.spot.intensity = this.k.intensity * f; this.lensMat.emissiveColor = new Color3(1, .93, .78).scale(.12 + .88 * Math.sqrt(clamp(f)));
    const h = this.o.hall; let d = 16; if (h) for (let a = 0; a < 3; a++) { const v = dir.asArray()[a], p = pos.asArray()[a]; if (Math.abs(v) > 1e-4) { const q = ((v > 0 ? h.max[a] : h.min[a]) - p) / v; if (q > 0) d = Math.min(d, q); } }
    const hit = pos.add(dir.scale(Math.max(.3, d - 1.3))); this.bounceL.position.copyFrom(hit); this.bounceL.intensity = this.k.bounce * f / (1 + (d / 9) ** 2);   // one warm bounce from the lit patch
    const C = this.beam.mesh; C.position.copyFrom(pos); C.rotationQuaternion = Quaternion.FromUnitVectorsToRef(new Vector3(0, 0, 1), dir, new Quaternion()); const bm = this.beam.mat; bm.setVector3('apex', pos.subtract(dir.scale(.1))); bm.setVector3('dir', dir); bm.setFloat('k', this.k.beam * f);
    const to = cam.globalPosition.subtract(pos), dist = to.length(), fc = clamp(Vector3.Dot(to.scale(1 / dist), dir)); this.flare.position.copyFrom(pos.add(to.scale(.25 / dist))); const fs = (.9 + 3.4 * fc ** 5 + 2.5 * fc ** 30) * (this.sc ?? 1); this.flare.scaling.setAll(fs); this.flare.material.emissiveColor = Color3.Black(); this.flare.material.emissiveTexture.level = f * clamp(.12 + fc * 1.5, 0, 1.2) * (fc > 0 ? 1 : .25);
    const R = cam.getWorldMatrix().m, cA = Math.cos((this.o.angle ?? .95) / 2), cI = Math.cos((this.o.inner ?? .3) / 2), X = h ? [h.min[0], h.max[0]] : [-6, 6], Y = h ? [h.min[1], h.max[1]] : [0, 10];
    for (let i = 0; i < this.nd; i++) { const Lz = 22, z0 = pos.z + dir.z * 8 - Lz / 2, w = (a, l) => ((a % l) + l) % l; const px = X[0] + w(rnd(i) * (X[1] - X[0]) + .25 * Math.sin(t * .5 + i), X[1] - X[0]), py = Y[0] + w(rnd(i + 500) * (Y[1] - Y[0]) - .10 * t * (.5 + rnd(i + 77)), Y[1] - Y[0]), pz = z0 + w(rnd(i + 900) * Lz + .2 * Math.sin(t * .4 + i * 2) - z0, Lz);
      const q = new Vector3(px - pos.x, py - pos.y, pz - pos.z), r = q.length(), sp = clamp((Vector3.Dot(q, dir) / r - cA) / (cI - cA)), e = f * sp * sp * Math.min(1, 7 / (1 + r * r * .12)) * (.4 + .6 * rnd(i + 31)), s = .028 + .045 * rnd(i + 13) ** 3, o = i * 16;
      for (let k = 0; k < 3; k++) for (let j = 0; j < 3; j++) this.dm[o + k * 4 + j] = R[k * 4 + j] * s; this.dm[o + 12] = px; this.dm[o + 13] = py; this.dm[o + 14] = pz; this.dm[o + 15] = 1; this.dc.set([e, e * .93, e * .8, 1], i * 4); }
    this.motes.thinInstanceBufferUpdated('matrix'); this.motes.thinInstanceBufferUpdated('color');
  }
}

// ---------- Skinned creatures (tools/make_monster.py) ----------
// script "creatures": [{ id, file, scale, pos, rot, keys: [{ t, pos, rot, lit, <channel>..., ease }], show, tremble }]; "lit" 0..1 = how far it has come out of the dark
export class Creature {
  constructor(scene, o) { this.o = o; this.scene = scene; }
  async load() {
    const base = this.o.file.replace(/[^/]*$/, ''), J = this.J = await (await fetch(this.o.file)).json(), buf = await (await fetch(base + J.bin)).arrayBuffer(), A = (k, T = Float32Array) => new T(buf, ...J.acc[k]), sc = this.scene;
    const n = this.node = new B.TransformNode(this.o.id, sc), sk = this.skel = new B.Skeleton(this.o.id + 'sk', this.o.id + 'sk', sc); this.bones = [];
    for (const b of J.bones) this.bones.push(new B.Bone(b.name, sk, b.parent < 0 ? null : this.bones[b.parent], Matrix.Translation(...b.pos)));
    const P = A('pos'), N = A('nor'), C = A('col'), W = A('weight'), Jn = A('joint'), I = A('index', Uint32Array); this.meshes = [];
    for (const s of J.sub) { // one mesh per material part
      const ix = I.subarray(s.start, s.start + s.count); let lo = 1e9, hi = -1; for (const i of ix) { if (i < lo) lo = i; if (i > hi) hi = i; } const nv = hi - lo + 1, cut = (a, k) => a.subarray(lo * k, (hi + 1) * k), c4 = new Float32Array(nv * 4).fill(1); for (let i = 0; i < nv; i++) for (let k = 0; k < 3; k++) c4[i * 4 + k] = C[(lo + i) * 3 + k];
      const m = new B.Mesh(this.o.id + '.' + s.name, sc), vd = new B.VertexData(); vd.positions = cut(P, 3); vd.normals = cut(N, 3); vd.colors = c4; vd.matricesIndices = cut(Jn, 4); vd.matricesWeights = cut(W, 4); vd.indices = ix.map(i => i - lo); if (J.acc.uv) vd.uvs = cut(A('uv'), 2); vd.applyToMesh(m);
      const pm = new B.PBRMaterial(this.o.id + s.name, sc); pm.albedoColor = Color3.White(); pm.metallic = 0; pm.roughness = s.rough; pm.maxSimultaneousLights = 8; if (J.tex) pm.albedoTexture = new B.Texture(base + J.tex, sc); pm.backFaceCulling = false; pm.twoSidedLighting = false; if (s.emissive) { m.useVertexColors = false; pm.albedoColor = Color3.Black(); pm.unlit = false; this.eye = [...(this.eye || []), [pm, new Color3(...s.emissive)]]; } else pm.subSurface.isTranslucencyEnabled = false;
      m.hasVertexAlpha = false; m.material = pm; m.parent = n; m.skeleton = sk; m.alwaysSelectAsActiveMesh = true; m.receiveShadows = true; this.meshes.push(m);
    }
    return this;
  }
  update(t, s) { // s: sampled keys { pos, rot, lit, eye, <channels> }
    this.node.setEnabled(s.on); if (!s.on) return; const q = this.J.bones.map(() => [0, 0, 0]), ax = { x: 0, y: 1, z: 2 };
    for (const [ch, l] of Object.entries(this.J.channels)) for (const [b, a, g] of l) q[b][ax[a]] += (s[ch] || 0) * g;
    const tr = (this.o.tremble ?? 0); this.J.bones.forEach((b, i) => { if (i) { q[i][1] += tr * .05 * Math.sin(t * 2.1 + i * 1.7); q[i][0] += tr * .03 * Math.sin(t * 2.9 + i * 2.3); } this.bones[i].updateMatrix(Matrix.Compose(Vector3.One(), Quaternion.FromEulerAngles(...q[i]), new Vector3(...b.pos)), false); });
    this.node.position.set(...s.pos); this.node.rotation.set(...s.rot); this.node.scaling.setAll(this.o.scale ?? 1);
    for (const m of this.meshes) { m.visibility = 1 - (s.gone || 0); m.material.directIntensity = s.lit; m.material.environmentIntensity = s.lit * (this.o.env ?? .4); } for (const [m, c] of this.eye || []) m.emissiveColor = c.scale(s.eye);
  }
}

// A flat picture hanging in the dark in place of a modelled creature ({ id, image, height, keys: [{ t, pos, rot, lit (0 unseen .. 1) }], feather, fps }).
// It keeps its own light (no fog, no lamps). A picture without transparency gets soft oval edges so it melts into the dark.
export class Picture {
  constructor(scene, o) { this.o = o; this.scene = scene; this.J = { channels: {} }; }
  async load() {
    const o = this.o, im = await new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => no(new Error('cannot load ' + o.image)); i.src = o.image; }), k = Math.min(1, 1536 / Math.max(im.width, im.height)), w = Math.round(im.width * k), h = Math.round(im.height * k);
    const tx = new B.DynamicTexture(o.id + 'tx', { width: w, height: h }, this.scene, true), g = tx.getContext(); g.clearRect(0, 0, w, h); g.drawImage(im, 0, 0, w, h);
    const a = g.getImageData(0, 0, w, h).data; let clear = 0, n = 0; for (let i = 3; i < a.length; i += 4 * 37) { n++; if (a[i] < 128) clear++; }
    if (o.feather ?? clear / n < 0.02) { g.globalCompositeOperation = 'destination-in'; g.save(); g.translate(w / 2, h / 2); g.scale(w / 2, h / 2); const r = g.createRadialGradient(0, 0, 0.55, 0, 0, 1); r.addColorStop(0, '#000'); r.addColorStop(0.6, 'rgba(0,0,0,.55)'); r.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = r; g.fillRect(-1, -1, 2, 2); g.restore(); g.globalCompositeOperation = 'source-over'; }
    tx.hasAlpha = true; tx.update(true); tx.wrapU = tx.wrapV = B.Texture.CLAMP_ADDRESSMODE;
    const H = o.height ?? 6, m = new B.Mesh(o.id, this.scene), vd = new B.VertexData(), x = H * w / h / 2, y = H / 2; vd.positions = [x, -y, 0, -x, -y, 0, -x, y, 0, x, y, 0]; vd.uvs = [0, 0, 1, 0, 1, 1, 0, 1]; vd.normals = [0, 0, -1, 0, 0, -1, 0, 0, -1, 0, 0, -1]; vd.indices = [0, 1, 2, 0, 2, 3]; vd.applyToMesh(m);   // seen from -z, left is +x
    const mt = new B.StandardMaterial(o.id + 'm', this.scene); mt.disableLighting = true; mt.emissiveTexture = tx; mt.opacityTexture = tx; mt.diffuseColor = mt.specularColor = mt.emissiveColor = Color3.Black(); tx.level = o.gain ?? 1; mt.backFaceCulling = false; mt.fogEnabled = false; m.material = mt; this.node = m; this.meshes = []; this.mesh = m; return this;
  }
  update(t, s) { const on = s.on && s.lit > 0.003; this.node.setEnabled(on); if (!on) return; const j = (this.o.tremble ?? 0) * .05, q = Math.floor(t * 12); this.node.position.set(s.pos[0] + (rnd(q) - .5) * j, s.pos[1] + (rnd(q + 50) - .5) * j, s.pos[2]); this.node.rotation.set(...s.rot); this.node.material.alpha = s.lit; }
}

// ---------- Ghost outlines ----------
// Flat id picture of the ghosts (and whoever stands in front of them), drawn with its own camera without post effects; its borders become white lines on the finished frame.
B.Effect.ShadersStore.idVertexShader = 'precision highp float; attribute vec3 position; uniform mat4 world, viewProjection; void main(){ gl_Position = viewProjection * world * vec4(position, 1.); }';
B.Effect.ShadersStore.idFragmentShader = 'precision highp float; uniform vec3 id; void main(){ gl_FragColor = vec4(id, 1.); }';
export class Ghosts {
  constructor(scene, glow) { this.scene = scene; this.glow = glow; const c = this.cam = new B.FreeCamera('ghostCam', Vector3.Zero(), scene); c.layerMask = 0x40000000; this.mats = new Map(); }
  mat(r, g, b) { const k = r + ',' + g + ',' + b; if (!this.mats.has(k)) { const m = new B.ShaderMaterial('id' + k, this.scene, { vertex: 'id', fragment: 'id' }, { attributes: ['position'], uniforms: ['world', 'viewProjection', 'id'] }); m.backFaceCulling = false; m.setVector3('id', new Vector3(r / 255, g / 255, b / 255)); this.mats.set(k, m); } return this.mats.get(k); }
  ids(glCanvas, main, list) { // flat id picture of some characters ([character, number]) seen by the main camera, as RGBA words; 0xFF000000 = nothing
    const sc = this.scene, W = glCanvas.width, H = glCanvas.height, saved = [], roots = [], c = this.cam; c.position.copyFrom(main.position); c.rotation.copyFrom(main.rotation); c.fov = main.fov; c.minZ = main.minZ; c.maxZ = main.maxZ;
    for (const [ch, id] of list) { roots.push([ch.root, ch.root.isEnabled()]); ch.root.setEnabled(true); let k = 0; for (const m of ch.root.getChildMeshes(false)) { if (!m.getTotalVertices() || m === ch.faceMesh || !m.isEnabled()) continue; saved.push([m, m.material, m.layerMask]); m.layerMask = 0x40000000; m.material = this.mat(60 + id * 50, 12 + (k++) * 12, 0); } }
    const st = [sc.activeCamera, sc.renderTargetsEnabled, sc.postProcessesEnabled, sc.clearColor, this.glow?.isEnabled]; sc.activeCamera = c; sc.renderTargetsEnabled = false; sc.postProcessesEnabled = false; sc.clearColor = new B.Color4(0, 0, 0, 1); if (this.glow) this.glow.isEnabled = false;
    sc.render(); [sc.activeCamera, sc.renderTargetsEnabled, sc.postProcessesEnabled, sc.clearColor] = st; if (this.glow) this.glow.isEnabled = st[4]; for (const [m, a, l] of saved) { m.material = a; m.layerMask = l; } for (const [r, e] of roots) r.setEnabled(e);
    const cv = this.cv ??= Object.assign(document.createElement('canvas'), { width: W, height: H }), x = cv.getContext('2d', { willReadFrequently: true }); x.globalCompositeOperation = 'copy'; x.drawImage(glCanvas, 0, 0); x.globalCompositeOperation = 'source-over'; return x.getImageData(0, 0, W, H);
  }
  // Dashed white outlines: the borders between the parts are traced ONCE (through a slightly wider lens, so nothing is missing at the frame's edge) into lines, smoothed, cut into even dashes ("- - -")
  // and hung in the scene at the depth of the character they belong to. Every frame only projects them again: tracing per frame makes the dashes jump about.
  trace(glCanvas, main, ghosts, o) {
    const WIDE = 1.15, real = main.fov, zoom = Math.tan(real * WIDE / 2) / Math.tan(real / 2); main = { position: main.position, rotation: main.rotation, fov: real * WIDE, minZ: main.minZ, maxZ: main.maxZ };
    const W = glCanvas.width, H = glCanvas.height, w = W >> 1, h = H >> 1, im = this.ids(glCanvas, main, ghosts.map((c, i) => [c, i + 1])), d = new Uint32Array(im.data.buffer), L = new Int16Array(w * h), code = (v) => { const r = v & 255, g = (v >> 8) & 255; if (!r && !g) return 0; return (r - 60) % 50 || g % 12 || r < 60 || g < 12 ? -1 : ((r - 60) / 50) * 32 + g / 12; };
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) L[y * w + x] = code(d[y * 2 * W + x * 2]);
    for (let n = 0; n < 2; n++) { const Q = L.slice(); for (let y = 1; y < h - 1; y++) for (let x = 1; x < w - 1; x++) { const i = y * w + x, c = {}; let b = Q[i], m = 0; for (let v = -1; v < 2; v++) for (let u = -1; u < 2; u++) { const q = Q[i + v * w + u]; if (q < 0) continue; c[q] = (c[q] || 0) + 1; if (c[q] > m || (c[q] === m && q === Q[i])) { m = c[q]; b = q; } } L[i] = b; } }   // blended rim pixels take the commonest neighbour
    const N = w + 1, E = new Uint8Array(N * (h + 1)), D = [1, N, -1, -N];
    for (let y = 1; y < h - 1; y++) for (let x = 1; x < w - 1; x++) { const i = y * w + x; if (L[i] !== L[i + 1]) { const a = y * N + x + 1; E[a] |= 2; E[a + N] |= 8; } if (L[i] !== L[i + w]) { const a = (y + 1) * N + x; E[a] |= 1; E[a + 1] |= 4; } }
    const deg = (v) => (v & 1) + (v >> 1 & 1) + (v >> 2 & 1) + (v >> 3 & 1), lines = [], walk = (s, k) => { const P = [s]; let a = s; for (;;) { const b = a + D[k]; E[a] &= ~(1 << k); E[b] &= ~(1 << ((k + 2) & 3)); P.push(b); a = b; if (J[a] || a === s) break; const e = E[a]; if (!e) break; k = e & 1 ? 0 : e & 2 ? 1 : e & 4 ? 2 : 3; } return P; }, J = new Uint8Array(E.length);
    for (let i = 0; i < E.length; i++) J[i] = deg(E[i]) > 2 ? 1 : 0; for (let i = 0; i < E.length; i++) if (J[i]) for (let k = 0; k < 4; k++) if (E[i] >> k & 1) lines.push(walk(i, k)); for (let i = 0; i < E.length; i++) while (E[i]) lines.push(walk(i, E[i] & 1 ? 0 : E[i] & 2 ? 1 : E[i] & 4 ? 2 : 3));
    const [on, off] = (o.dash || [30, 20]).map(v => v / zoom), MIN = (o.min ?? 44) / zoom, out = [], inv = this.vp().clone().invert(), eye = this.cam.position.clone(), fwd = this.cam.getForwardRay().direction.normalize(), dep = ghosts.map(c => Vector3.Dot(c.j.neck.getAbsolutePosition().subtract(eye), fwd));
    const world = (px, py, z) => { const q = Vector3.TransformCoordinates(new Vector3(px / W * 2 - 1, 1 - py / H * 2, .5), inv).subtract(eye); return eye.add(q.scale(z / Vector3.Dot(q, fwd))); };
    for (const l of lines) { let X = l.map(i => 2 * (i % N)), Y = l.map(i => 2 * Math.floor(i / N)); const n = X.length, loop = l[0] === l[n - 1], sm = (A) => A.map((v, i) => { if (!loop && (i === 0 || i === n - 1)) return v; let s = 0, c = 0; const r = loop ? 5 : Math.min(5, i, n - 1 - i); for (let u = -r; u <= r; u++) { s += A[loop ? (i + u + n - 1) % (n - 1) : i + u]; c++; } return s / c; }); for (let k = 0; k < 2; k++) { X = sm(X); Y = sm(Y); }
      let len = 0; for (let i = 1; i < n; i++) len += Math.hypot(X[i] - X[i - 1], Y[i] - Y[i - 1]); if (len < MIN) continue; const p = (on + off), m = Math.max(1, Math.round((len + (loop ? 0 : off)) / p)), f = (len + (loop ? 0 : off)) / (m * p);   // a whole number of dashes per line, so every line ends on a dash
      const hits = ghosts.map(() => 0); for (const v of l) { const x = v % N, y = Math.floor(v / N); for (const q of [[0, 0], [-1, 0], [0, -1], [-1, -1]]) { const c = L[Math.min(h - 1, y + q[1] < 0 ? 0 : y + q[1]) * w + Math.min(w - 1, x + q[0] < 0 ? 0 : x + q[0])]; if (c > 0 && hits[(c >> 5) - 1] !== undefined) hits[(c >> 5) - 1]++; } }
      let z = Infinity; hits.forEach((c, i) => { if (c > .3 * n && dep[i] < z) z = dep[i]; }); if (!isFinite(z)) z = dep[hits.indexOf(Math.max(...hits))];   // a border between two people belongs to the nearer one
      let dash = true, left = on * f, cur = [world(X[0], Y[0], z)];   // walk along the line, cutting it where a dash or a gap is used up
      for (let i = 1; i < n; i++) {
        let x0 = X[i - 1], y0 = Y[i - 1], d = Math.hypot(X[i] - x0, Y[i] - y0);
        while (d > left) { const k = left / d; x0 += (X[i] - x0) * k; y0 += (Y[i] - y0) * k; d -= left; const q = world(x0, y0, z); if (dash) { cur.push(q); out.push(cur); cur = []; } else cur = [q]; dash = !dash; left = (dash ? on : off) * f; }
        left -= d; if (dash) cur.push(world(X[i], Y[i], z));
      }
      if (cur.length > 1) out.push(cur); }
    return out;
  }
  vp() { const c = this.cam; return c.getViewMatrix(true).multiply(c.getProjectionMatrix(true)); }
  dashed(g2, glCanvas, main, dashes, front, o) {
    const W = glCanvas.width, H = glCanvas.height, c = this.cam, cv = this.cv2 ??= Object.assign(document.createElement('canvas'), { width: W, height: H }), g = cv.getContext('2d'); c.position.copyFrom(main.position); c.rotation.copyFrom(main.rotation); c.fov = main.fov; c.minZ = main.minZ; c.maxZ = main.maxZ;
    const M = this.vp().m; g.globalCompositeOperation = 'source-over'; g.clearRect(0, 0, W, H); g.strokeStyle = '#FFFFFF'; g.lineWidth = o.width ?? 6; g.lineCap = 'butt'; g.lineJoin = 'round'; g.beginPath();
    for (const d of dashes) d.forEach((v, i) => { const k = v.x * M[3] + v.y * M[7] + v.z * M[11] + M[15], x = ((v.x * M[0] + v.y * M[4] + v.z * M[8] + M[12]) / k + 1) * W / 2, y = (1 - (v.x * M[1] + v.y * M[5] + v.z * M[9] + M[13]) / k) * H / 2; if (k > 0) i ? g.lineTo(x, y) : g.moveTo(x, y); }); g.stroke();
    if (front.length) { const q = this.ids(glCanvas, main, front.map(c => [c, 1])), e = new Uint32Array(q.data.buffer); for (let i = 0; i < e.length; i++) e[i] = (e[i] & 0xFFFFFF) ? 0xFFFFFFFF : 0; const c3 = this.cv3 ??= Object.assign(document.createElement('canvas'), { width: W, height: H }); c3.getContext('2d').putImageData(q, 0, 0); g.globalCompositeOperation = 'destination-out'; g.drawImage(c3, 0, 0); }
    g2.save(); g2.globalCompositeOperation = 'lighter'; g2.filter = 'blur(10px)'; g2.globalAlpha = .45; g2.drawImage(cv, 0, 0); g2.restore(); g2.drawImage(cv, 0, 0, W, H);
  }
  draw(g2, glCanvas, main, ghosts, front, alpha, t) {
    const sc = this.scene, W = glCanvas.width, H = glCanvas.height, saved = [], roots = []; const c = this.cam; c.position.copyFrom(main.position); c.rotation.copyFrom(main.rotation); c.fov = main.fov; c.minZ = main.minZ; c.maxZ = main.maxZ;
    const put = (ch, id) => { roots.push([ch.root, ch.root.isEnabled()]); ch.root.setEnabled(true); let k = 0; for (const m of ch.root.getChildMeshes(false)) { if (!m.getTotalVertices() || m === ch.faceMesh || !m.isEnabled()) continue; saved.push([m, m.material, m.layerMask]); m.layerMask = 0x40000000; m.material = id === 0 ? this.mat(0, 0, 255) : this.mat(40 + id * 60, 10 + (k++) * 20, 0); } };
    ghosts.forEach((x, i) => put(x, i + 1)); front.forEach(x => put(x, 0));
    const st = [sc.activeCamera, sc.renderTargetsEnabled, sc.postProcessesEnabled, sc.clearColor, this.glow?.isEnabled]; sc.activeCamera = c; sc.renderTargetsEnabled = false; sc.postProcessesEnabled = false; sc.clearColor = new B.Color4(0, 0, 0, 1); if (this.glow) this.glow.isEnabled = false;
    sc.render(); [sc.activeCamera, sc.renderTargetsEnabled, sc.postProcessesEnabled, sc.clearColor] = st; if (this.glow) this.glow.isEnabled = st[4];
    for (const [m, a, l] of saved) { m.material = a; m.layerMask = l; } for (const [r, e] of roots) r.setEnabled(e);
    const cv = this.cv ??= Object.assign(document.createElement('canvas'), { width: W, height: H }), x = cv.getContext('2d', { willReadFrequently: true }); x.globalCompositeOperation = 'source-over'; x.clearRect(0, 0, W, H); x.drawImage(glCanvas, 0, 0); const im = x.getImageData(0, 0, W, H), d = new Uint32Array(im.data.buffer), o = new Uint32Array(d.length), isF = (v) => ((v >> 16) & 255) > 6, bg = (v) => (v & 0xFFFFFF) === 0;
    for (let y = 1; y < H - 1; y++) for (let i = y * W + 1, e = y * W + W - 1; i < e; i++) { const a = d[i]; for (const j of [i + 1, i + W]) { const b = d[j]; if (a === b || isF(a) || isF(b) || isF(d[i - 2]) || isF(d[j + 2]) || isF(d[Math.max(0, i - 2 * W)]) || isF(d[Math.min(d.length - 1, j + 2 * W)])) continue; const sil = bg(a) || bg(b), al = sil ? 255 : 200; o[i] = Math.max(o[i] >>> 24, al) << 24 | 0xFFFFFF; if (sil) { o[i + 1] = o[i - 1] = o[i + W] = o[i - W] = 0xFFFFFFFF; } } }
    im.data.set(new Uint8ClampedArray(o.buffer)); x.putImageData(im, 0, 0);
    g2.save(); g2.globalAlpha = alpha; g2.globalCompositeOperation = 'lighter'; const jy = Math.floor(t * 24), gx = (rnd(jy) - .5) * (rnd(jy + 9) > .7 ? 26 : 2);   // now and then the whole drawing jumps sideways
    g2.filter = 'blur(14px)'; g2.globalAlpha = alpha * .8; g2.drawImage(cv, gx, 0); g2.filter = 'blur(4px)'; g2.globalAlpha = alpha * .7; g2.drawImage(cv, gx, 0); g2.filter = 'blur(.7px)'; g2.globalCompositeOperation = 'source-over'; g2.globalAlpha = alpha; for (const [a, b] of [[0, 0], [1, 0], [0, 1], [-1, 0], [0, -1]]) g2.drawImage(cv, gx + a, b); g2.restore();
  }
}
