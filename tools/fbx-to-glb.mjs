// Babylon.js has no FBX loader: convert the rig once.  node tools/fbx-to-glb.mjs assets/RobloxRig.fbx assets/RobloxRig.glb
import fs from 'fs';
import * as THREE from 'three';
import { FBXLoader } from 'three/examples/jsm/loaders/FBXLoader.js';
import { GLTFExporter } from 'three/examples/jsm/exporters/GLTFExporter.js';
globalThis.FileReader = class {
  readAsArrayBuffer(b) { b.arrayBuffer().then(r => { this.result = r; this.onloadend?.(); this.onload?.({ target: this }); }); }
  readAsDataURL(b) { b.arrayBuffer().then(r => { this.result = `data:${b.type || 'application/octet-stream'};base64,${Buffer.from(r).toString('base64')}`; this.onloadend?.(); this.onload?.({ target: this }); }); }
};
const [src, dst] = process.argv.slice(2);
const buf = fs.readFileSync(src);
const obj = new FBXLoader().parse(buf.buffer.slice(buf.byteOffset, buf.byteOffset + buf.byteLength), '');
obj.updateMatrixWorld(true);
const mesh = obj.getObjectByProperty('isMesh', true);
const out = new THREE.Mesh(mesh.geometry.clone().applyMatrix4(mesh.matrixWorld), new THREE.MeshStandardMaterial());
out.name = 'rig';
const glb = await new GLTFExporter().parseAsync(out, { binary: true });
fs.writeFileSync(dst, Buffer.from(glb));
console.log('wrote', dst, glb.byteLength, 'bytes');
