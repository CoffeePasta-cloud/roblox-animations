import fs from 'fs';
import * as THREE from 'three';
import { FBXLoader } from 'three/examples/jsm/loaders/FBXLoader.js';
globalThis.window = globalThis; globalThis.self = globalThis;
const buf = fs.readFileSync(process.argv[2]);
const loader = new FBXLoader();
const obj = loader.parse(buf.buffer.slice(buf.byteOffset, buf.byteOffset+buf.byteLength), '');
obj.updateMatrixWorld(true);
obj.traverse(o => {
  const b = new THREE.Box3().setFromObject(o);
  const d = o.parent ? '  '.repeat((function c(x){let n=0;while(x.parent){n++;x=x.parent}return n})(o)) : '';
  console.log(d + o.type, JSON.stringify(o.name), 'pos', o.position.toArray().map(v=>+v.toFixed(2)), 'rot', [o.rotation.x,o.rotation.y,o.rotation.z].map(v=>+v.toFixed(2)), 'scale', o.scale.toArray().map(v=>+v.toFixed(2)), o.isMesh ? ('verts '+o.geometry.attributes.position.count+' mat '+[].concat(o.material).map(m=>m.name+':'+m.color?.getHexString()+(m.map?' map':'')).join(',') + ' box '+b.min.toArray().map(v=>+v.toFixed(1))+'→'+b.max.toArray().map(v=>+v.toFixed(1))) : '');
});
console.log('anims', obj.animations.length);
