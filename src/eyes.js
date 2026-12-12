// Ojos de countryball como en los videos: óvalo blanco con borde negro; enojado = tapa superior cortada en diagonal (más baja hacia el centro).
import * as THREE from 'three';
const R = 0.7, RX = 0.19, RY = 0.225, BORD = 0.034, TILT = Math.tan(24 * Math.PI / 180);
const white = new THREE.MeshBasicMaterial({ color: 0xf6f8fc, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 });
const black = new THREE.MeshBasicMaterial({ color: 0x0a0a0a, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
const cache = new Map();
// óvalo (rx,ry) recortado por la recta y = y0 - TILT*inner*x (se conserva lo de abajo); inner = +1/-1 hacia dónde está el centro de la cara
function shape(rx, ry, y0, inner, angry) {
  let pts = []; for (let i = 0; i < 28; i++) { const a = i / 28 * Math.PI * 2; pts.push([Math.cos(a) * rx, Math.sin(a) * ry]); }
  if (angry) { const f = p => y0 - TILT * inner * p[0] - p[1]; const out = []; for (let i = 0; i < pts.length; i++) { const A = pts[i], B = pts[(i + 1) % pts.length], fa = f(A), fb = f(B);
      if (fa >= 0) out.push(A); if ((fa >= 0) !== (fb >= 0)) { const k = fa / (fa - fb); out.push([A[0] + (B[0] - A[0]) * k, A[1] + (B[1] - A[1]) * k]); } } pts = out; }
  const sh = new THREE.Shape(pts.map(p => new THREE.Vector2(p[0], p[1]))); const g = new THREE.ShapeGeometry(sh); g.rotateY(Math.PI / 2); return g; // normal +x; x de la forma -> -z del mundo
}
function geo(side, angry, kind) {
  const k = side + '|' + angry + '|' + kind; let g = cache.get(k); if (g) return g;
  const inner = side; // lado z>0 -> el centro de la cara queda hacia -z = +x de la forma
  g = kind === 'w' ? shape(RX, RY, -0.05 * RY, inner, angry) : shape(RX + BORD, RY + BORD, -0.05 * RY + BORD * 1.1, inner, angry); cache.set(k, g); return g;
}
const Z = new THREE.Vector3(1, 0, 0);
export function addEyes(g, cy) {
  const parts = [];
  for (const s of [-1, 1]) { const dz = s * 0.24, dy = 0.21, nx = Math.sqrt(R * R - dz * dz - dy * dy), n = new THREE.Vector3(nx, dy, dz).normalize(); const q = new THREE.Quaternion().setFromUnitVectors(Z, n);
    for (const [kind, off, mat] of [['b', 0.008, black], ['w', 0.016, white]]) { const m = new THREE.Mesh(geo(s, false, kind), mat); m.position.set(n.x * (R + off), cy + n.y * (R + off), n.z * (R + off)); m.quaternion.copy(q); m.userData.eye = [s, kind]; g.add(m); parts.push(m); } }
  return { parts, set(angry) { for (const m of parts) m.geometry = geo(m.userData.eye[0], angry, m.userData.eye[1]); } };
}
