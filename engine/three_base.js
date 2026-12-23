// Shared 3D setup. The 3D picture is drawn first, then captions and labels go on top of it.
import * as THREE from './lib/three.module.min.js';
export const scene = new THREE.Scene();
export let renderer, cam, sun, ground;
export function open3d(sky, floor) {
  renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); renderer.setPixelRatio(1); renderer.setSize(W, H, false);
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap; renderer.shadowMap.autoUpdate = true; renderer.localClippingEnabled = true;
  scene.background = new THREE.Color(sky); scene.fog = new THREE.Fog(sky, 10, 100); cam = new THREE.PerspectiveCamera(32, W / H, .02, 900);
  scene.add(new THREE.HemisphereLight('#ffffff', '#8c93a8', 1.7)); sun = new THREE.DirectionalLight('#fff4e0', 2.9); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.bias = -.0004; sun.shadow.normalBias = .02; scene.add(sun, sun.target);
  const fill = new THREE.DirectionalLight('#cfe0ff', .9); fill.position.set(-6, 3, -5); scene.add(fill);
  if (floor) { ground = new THREE.Mesh(new THREE.CircleGeometry(400, 48), new THREE.MeshStandardMaterial({ color: floor, roughness: 1 })); ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; scene.add(ground); }
}
export function light(cx, cy, cz, r) { sun.target.position.set(cx, cy, cz); sun.position.set(cx + r * 1.1, cy + r * 1.7, cz + r * 1.2); const c = sun.shadow.camera; c.left = c.bottom = -r; c.right = c.top = r; c.near = .01; c.far = r * 5; c.updateProjectionMatrix(); }
// camera from beat values: az and el in degrees, dist, look [x,y,z]
export function aim(t, dflt) {
  const b = beatAt(t), get = x => ({ ...dflt, ...x.camNow }), a = beats[b.i - 1], v = get(b), k = a ? ease(seg(t, b.t0, b.t0 + Math.min(1.4, b.sec * .5))) : 1, u = a ? get(a) : v, spin = x => (t - x.t0) * (x.camNow.orbit || 0);
  const az = lerp(u.az + (a ? (a.camNow.orbit || 0) * a.sec : 0), v.az, k) + spin(b) * k, el = lerp(u.el, v.el, k), look = [0, 1, 2].map(i => lerp(u.look[i], v.look[i], k)), dist = Math.exp(lerp(Math.log(u.dist * .94), Math.log(v.dist * (1 - .06 * seg(t, b.t0, b.t0 + b.sec))), k)) * (H > W ? 1.35 : 1);
  const A = az * Math.PI / 180, E = el * Math.PI / 180; cam.position.set(look[0] + Math.sin(A) * Math.cos(E) * dist, look[1] + Math.sin(E) * dist, look[2] + Math.cos(A) * Math.cos(E) * dist); cam.lookAt(...look); if (H > W) cam.setViewOffset(W, H, 0, H * .05, W, H); cam.near = dist * .02; cam.far = dist * 40; scene.fog.near = dist * (story.fogNear || 1.5); scene.fog.far = dist * (story.fogFar || 5); cam.updateProjectionMatrix(); return { look, dist };
}
export function screen(v) { const p = v.clone().project(cam); return { x: (p.x + 1) / 2 * W, y: (1 - p.y) / 2 * H, on: p.z < 1 }; }
export { THREE };
