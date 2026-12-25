// NPC countryballs: bolas con bandera que pasean por las veredas
import * as THREE from 'three';
import { FLAGS, flagTexture } from './flags.js';
import { addEyes } from './eyes.js';
const R = 0.7;
const sphereGeo = new THREE.SphereGeometry(R, 20, 14), eyeGeo = new THREE.SphereGeometry(0.2, 10, 8), pupGeo = new THREE.SphereGeometry(0.085, 8, 6), rimGeo = new THREE.SphereGeometry(0.236, 10, 8), rimMat = new THREE.MeshBasicMaterial({ color: 0x0a0a0a });
const eyeMat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.3 }), pupMat = new THREE.MeshBasicMaterial({ color: 0x111111 });
const ballMats = new Map(), labelMats = new Map();
const ballMat = i => { let m = ballMats.get(i); if (!m) { m = new THREE.MeshStandardMaterial({ map: flagTexture(i), roughness: 0.55, metalness: 0.05 }); ballMats.set(i, m); } return m; };
function labelMat(i) { let m = labelMats.get(i); if (m) return m; const c = document.createElement('canvas'); c.width = 256; c.height = 64; const g = c.getContext('2d'); g.fillStyle = 'rgba(11,31,63,.78)'; g.beginPath(); g.roundRect(4, 8, 248, 48, 20); g.fill(); g.fillStyle = '#fff'; g.font = '700 28px system-ui,Arial,sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(FLAGS[i][0], 128, 33);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; m = new THREE.SpriteMaterial({ map: t, depthWrite: false, transparent: true }); labelMats.set(i, m); return m; }
const hash = (a, b) => { const s = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return s - Math.floor(s); };
export function makeBalls(data, ox, oz, quality, roads) {
  const group = new THREE.Group(), balls = []; if (quality <= 0) return null;
  for (const [cls, w, , flat] of data.r) { if (!roads.has(cls) || w < 6) continue; const cum = [0]; for (let i = 0; i < flat.length - 2; i += 2) cum.push(cum[cum.length - 1] + Math.hypot(flat[i + 2] - flat[i], flat[i + 3] - flat[i + 1])); const len = cum[cum.length - 1]; if (len < 25) continue;
    const n = Math.min(3, Math.floor(len / 90 * quality)); for (let k = 0; k < n && balls.length < 36; k++) {
      const h = Math.random(); const fi = Math.floor(Math.random() * FLAGS.length);
      const g = new THREE.Group(); const body = new THREE.Mesh(sphereGeo, ballMat(fi)); body.castShadow = true; g.add(body);
      const eyes = addEyes(g, 0);
      const lab = new THREE.Sprite(labelMat(fi)); lab.scale.set(2.0, 0.5, 1); lab.position.y = R * 2 + 0.55; lab.visible = false; g.add(lab); body.position.y = R;
      g.children.forEach(c => { if (c !== body && c !== lab) c.position.y += R; });
      group.add(g); balls.push({ g, body, lab, flat, cum, len, w, s: h * len, dir: h > 0.5 ? 1 : -1, side: k % 2 ? 1 : -1, v: 0.9 + Math.random() * 1.1, wait: 0, hd: 0, x: 0, z: 0, ph: h * 9, fi, face: false, eyes }); } }
  if (!balls.length) return null;
  const place = (b, dt) => { const f = b.flat, cum = b.cum; let i = 0; while (i < cum.length - 2 && cum[i + 1] < b.s) i++; const sg = cum[i + 1] - cum[i] || 1, u = (b.s - cum[i]) / sg; const dx = f[2 * i + 2] - f[2 * i], dz = f[2 * i + 3] - f[2 * i + 1], L = Math.hypot(dx, dz) || 1; const off = b.side * (b.w / 2 + 1.5);
    b.x = f[2 * i] + dx * u - dz / L * off + ox; b.z = f[2 * i + 1] + dz * u + dx / L * off + oz; b.mx = dx / L * b.dir; b.mz = dz / L * b.dir; };
  for (const b of balls) { place(b); b.hd = Math.atan2(-b.mz, b.mx); b.g.position.set(b.x, 0, b.z); b.g.rotation.y = b.hd; }
  const update = (dt, px, pz, t) => {
    for (const b of balls) { const dxp = px - b.x, dzp = pz - b.z, d2 = dxp * dxp + dzp * dzp; const vis = d2 < 160 * 160; if (b.g.visible !== vis) b.g.visible = vis; if (!vis || b.fight) continue; if (b.down > 0) { b.down -= dt; b.g.rotation.z = Math.min(1.5, b.g.rotation.z + dt * 9); if (b.down <= 0) b.g.rotation.z = 0; continue; }
      const close = d2 < 4.5 * 4.5; b.lab.visible = d2 < 14 * 14; let tgt = b.hd, mv = 1;
      if (close) { tgt = Math.atan2(-dzp, dxp); mv = 0; } else if (b.wait > 0) { b.wait -= dt; mv = 0; }
      if (mv) { b.s += b.dir * b.v * dt; if (b.s > b.len || b.s < 0) { b.dir = -b.dir; b.s = Math.max(0, Math.min(b.len, b.s)); b.wait = 1 + hash(b.s, b.ph) * 3; } place(b); tgt = Math.atan2(-b.mz, b.mx); if (hash(Math.floor(t), b.ph) < 0.004) b.wait = 2 + hash(b.ph, t) * 3; }
      let dh = tgt - b.hd; dh -= Math.PI * 2 * Math.round(dh / (Math.PI * 2)); b.hd += dh * Math.min(1, dt * 7);
      const bob = mv ? Math.abs(Math.sin(t * 5 + b.ph)) * 0.09 : 0; b.g.position.set(b.x, bob, b.z); b.g.rotation.set(0, b.hd, mv ? Math.sin(t * 5 + b.ph) * 0.07 : 0); b.g.rotation.order = 'YXZ';
      const sq = 1 + (mv ? Math.sin(t * 10 + b.ph) * 0.03 : 0); b.body.scale.set(1 / sq, sq, 1 / sq); } };
  return { group, balls, update };
}
