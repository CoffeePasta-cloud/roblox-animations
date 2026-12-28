// Camera moves driven by three.js' own OrbitControls (enableDamping = true), baked frame by frame for the renderer.
//   node tools/orbit_camera.mjs < in.json > out.json
// in:  [{ "damping": 0.06, "fps": 60, "pre": 36, "frames": [[px,py,pz, tx,ty,tz, fov], ...] }, ...]   one per shot: where the drag wants the camera; the first `pre` frames only bring it up to speed
// out: [[[px,py,pz, tx,ty,tz, fov], ...], ...]                                                          where the damped controls really have it, without the `pre` frames
import { PerspectiveCamera, Spherical, Vector3 } from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';

let src = ''; for await (const c of process.stdin) src += c;
const r5 = (v) => Math.round(v * 1e5) / 1e5, wrap = (a) => Math.atan2(Math.sin(a), Math.cos(a));
const out = JSON.parse(src).map(({ damping = 0.05, fps = 60, pre = 0, frames }) => {
  const cam = new PerspectiveCamera(50, 9 / 16, 0.1, 1000), ctl = new OrbitControls(cam, null), s = new Spherical(), o = new Vector3();
  ctl.enableDamping = true; ctl.dampingFactor = damping; ctl.minPolarAngle = 0.02; ctl.maxPolarAngle = Math.PI - 0.02;
  const sph = (f) => s.setFromVector3(o.set(f[0] - f[3], f[1] - f[4], f[2] - f[5])).clone();
  const f0 = frames[0]; cam.position.set(f0[0], f0[1], f0[2]); ctl.target.set(f0[3], f0[4], f0[5]); ctl.update(1 / fps);
  let p = sph(f0), rad = p.radius, fov = f0[6]; const res = [], tgt = new Vector3(f0[3], f0[4], f0[5]);
  frames.forEach((f, i) => {
    const q = sph(f); if (i) { ctl._rotateLeft(-wrap(q.theta - p.theta)); ctl._rotateUp(-(q.phi - p.phi)); } p = q;       // the drag of this frame
    const before = new Vector3().copy(ctl.target); tgt.lerp(o.set(f[3], f[4], f[5]), damping); ctl.target.copy(tgt); cam.position.add(tgt.clone().sub(before));      // target, distance and lens are damped the same way
    const r1 = rad + (q.radius - rad) * damping; ctl._scale = r1 / rad; rad = r1; fov += (f[6] - fov) * damping;
    ctl.update(1 / fps); if (i >= pre) res.push([...cam.position.toArray(), ...ctl.target.toArray(), fov].map(r5));
  });
  return res;
});
process.stdout.write(JSON.stringify(out));
