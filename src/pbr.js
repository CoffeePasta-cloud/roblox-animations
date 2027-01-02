// PBR look, switched on by "pbr": { ... } in script.json. Everything lit becomes a BABYLON.PBRMaterial under an image-based light:
//   "pbr": {
//     "env": "/assets/env/city_day.env",   prefiltered environment (make one of any set with: node scripts/make-env.mjs shorts/<name> x,y,z out.env)
//     "envIntensity": 0.9, "toneMapping": "aces" | "neutral" | "none", "exposure": 1,
//     "key": 2.6, "hemi": 0, "fill": 0, "rim": 0,              light strengths (hemi, fill and rim stay off unless asked: the .env carries the bounce)
//     "shadow": { "type": "pcf" | "esm", "normalBias": 0.03, "bias": 0.0015, "darkness": 0 },
//     "mats": { "<material name>": { "metallic", "roughness", "clearCoat", "envIntensity", "albedo" (x) } },   by the name in the model file (sets/city/pbr.py)
//     "dim": [[video t, 0..1], ...]                             the world goes dark (the lamps don't)
//   }
const B = window.BABYLON;
const { Color3 } = B;
const ORM = {};   // texture url -> its packed AO / roughness / metalness map, or null
const ormUrl = (u) => { const m = /^(.*)\.(jpg|png)(\?.*)?$/.exec(u || ''); return m && u.startsWith('/assets/textures/') ? m[1] + '_orm.jpg' : null; };

/** the PBR twin of a StandardMaterial (own: its name in the model file, for the table) */
function twin(s, scene, cfg, known) {
  const own = s.kitName, t = (cfg.mats || {})[own] || {}, p = new B.PBRMaterial(s.name, scene);
  const spec = s.specularColor ? s.specularColor.r : 0.05;
  p.metallic = t.metallic ?? 0; p.roughness = t.roughness ?? Math.max(0.3, 0.82 - 0.5 * spec);
  p.albedoColor = s.diffuseColor.toLinearSpace().scale(t.albedo ?? 1); p.emissiveColor = (s.emissiveColor || Color3.Black()).toLinearSpace(); p.emissiveTexture = s.emissiveTexture?.level === 0 ? null : s.emissiveTexture;
  p.albedoTexture = s.diffuseTexture; p.bumpTexture = s.bumpTexture; p.invertNormalMapX = s.invertNormalMapX; p.invertNormalMapY = s.invertNormalMapY;
  const orm = known[s.diffuseTexture?.url];
  if (orm) { // one picture, three channels
    p.metallicTexture = orm; p.useAmbientOcclusionFromMetallicTextureRed = true; p.useRoughnessFromMetallicTextureAlpha = false; p.useRoughnessFromMetallicTextureGreen = true; p.useMetallnessFromMetallicTextureBlue = true;
    p.roughness = Math.min(1, p.roughness / 0.8); p.ambientTextureStrength = 1;   // the map's middle value is 0.8
    if (t.metallic === undefined) p.metallic = 1;   // from the blue channel
  }
  p.environmentIntensity = t.envIntensity ?? 1; if (t.clearCoat) { p.clearCoat.isEnabled = true; p.clearCoat.intensity = t.clearCoat; p.clearCoat.roughness = 0.06; }
  p.alpha = s.alpha; p.alphaMode = s.alphaMode; p.useAlphaFromAlbedoTexture = !!s.useAlphaFromDiffuseTexture; if (p.useAlphaFromAlbedoTexture) p.transparencyMode = B.PBRMaterial.PBRMATERIAL_ALPHABLEND;
  p.useRadianceOverAlpha = true; p.useSpecularOverAlpha = true; p.needDepthPrePass = s.needDepthPrePass;
  p.backFaceCulling = s.backFaceCulling; p.twoSidedLighting = s.twoSidedLighting; p.zOffset = s.zOffset; p.disableDepthWrite = s.disableDepthWrite; p.fogEnabled = s.fogEnabled;
  p.usePhysicalLightFalloff = false; p.enableSpecularAntiAliasing = true;   // no sparkle on far bumps
  p.noGlow = s.noGlow; p.glowK = s.glowK; p.maxSimultaneousLights = cfg.maxLights ?? 4;
  // the rest of the engine still says diffuseTexture / diffuseColor (face swaps, buttons)
  Object.defineProperty(p, 'diffuseTexture', { get: () => p.albedoTexture, set: (v) => { p.albedoTexture = v; } });
  Object.defineProperty(p, 'diffuseColor', { get: () => p.albedoColor.toGammaSpace(), set: (c) => { p.albedoColor = c.toLinearSpace(); } });
  return p;
}

export async function toPBR(scene, cfg, chars) {
  const known = {}, std = scene.materials.filter(m => m.getClassName() === 'StandardMaterial' && !m.disableLighting);
  for (const url of new Set(std.map(m => m.diffuseTexture?.url).filter(Boolean))) {
    const u = ormUrl(url); if (!u) continue;
    if (!(u in ORM)) ORM[u] = (await fetch(u, { method: 'HEAD' })).ok;
    if (ORM[u]) { const t = new B.Texture(u, scene, false, false); t.gammaSpace = false; t.anisotropicFilteringLevel = 8; known[url] = t; }
  }
  const map = new Map(); for (const s of std) map.set(s, twin(s, scene, cfg, known));
  for (const m of scene.meshes) { const q = map.get(m.material); if (q) m.material = q; }
  for (const id in chars) { const c = chars[id]; for (const k of ['faceMat', 'mouthMat', 'btnMat']) if (map.has(c[k])) c[k] = map.get(c[k]); }
}

/** image-based light, tone mapping, key light and shadows */
export function pbrLights(scene, cfg, { sun, hemi, fill, rim, shadow, pipe }) {
  if (cfg.env) { const env = B.CubeTexture.CreateFromPrefilteredData(cfg.env, scene); env.rotationY = cfg.envRotation || 0; scene.environmentTexture = env; }
  scene.environmentIntensity = cfg.envIntensity ?? 1;
  const ic = scene.imageProcessingConfiguration, IP = B.ImageProcessingConfiguration;
  const tone = (q) => { q.toneMappingEnabled = cfg.toneMapping !== 'none'; q.toneMappingType = cfg.toneMapping === 'neutral' ? IP.TONEMAPPING_KHR_PBR_NEUTRAL : IP.TONEMAPPING_ACES; q.exposure = cfg.exposure ?? 1; if (cfg.contrast) q.contrast = cfg.contrast; };
  tone(ic); tone(pipe.imageProcessing);   // the pipeline's post step draws it; the scene's own settings say the same
  sun.intensity = cfg.key ?? 2.5;
  for (const [l, v] of [[hemi, cfg.hemi], [fill, cfg.fill], [rim, cfg.rim]]) { l.intensity = v || 0; l.setEnabled(!!v); }
  setShadow(shadow, cfg.shadow || {});
}
export function setShadow(g, c) {
  g.useBlurExponentialShadowMap = false; g.usePercentageCloserFiltering = false;
  if (c.type === 'esm') { g.useBlurExponentialShadowMap = true; g.useKernelBlur = true; g.blurKernel = c.blur ?? 24; g.depthScale = c.depthScale ?? 60; }
  else { g.usePercentageCloserFiltering = true; g.filteringQuality = B.ShadowGenerator.QUALITY_HIGH; }
  g.bias = c.bias ?? 0.0015; g.normalBias = c.normalBias ?? 0.03; g.darkness = c.darkness ?? 0;
}
/** the shadow camera's near and far planes just round what stands in the box: R studs round the target, from the ground up to "top" */
export function tightShadow(sun, target, R, top = 40, low = -1.5) {
  const d = sun.direction.normalizeToNew(), D = 80; let a = 1e9, b = -1e9;
  for (const x of [-R, R]) for (const z of [-R, R]) for (const y of [low - target[1], top - target[1]]) { const q = D + x * d.x + y * d.y + z * d.z; a = Math.min(a, q); b = Math.max(b, q); }
  sun.shadowMinZ = Math.max(0.5, a); sun.shadowMaxZ = b;
}
