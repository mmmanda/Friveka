// Mástil con la bandera de Friveka en lo alto de la Plaza Central
import * as THREE from 'three';
import { flatFlagTexture } from './flags.js';
export function buildFlagpole(scene, x, z, H = 70) {
  const g = new THREE.Group(); g.position.set(x, 0, z);
  const metal = new THREE.MeshStandardMaterial({ color: 0xe9edf2, roughness: 0.35, metalness: 0.6 });
  const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.3, H, 10), metal); pole.position.y = H / 2; pole.castShadow = true; g.add(pole);
  const base = new THREE.Mesh(new THREE.CylinderGeometry(1.6, 2, 1.0, 16), new THREE.MeshStandardMaterial({ color: 0x9aa3ad, roughness: 0.8 })); base.position.y = 0.5; g.add(base);
  const top = new THREE.Mesh(new THREE.SphereGeometry(0.5, 12, 10), new THREE.MeshStandardMaterial({ color: 0xffd23f, roughness: 0.3, metalness: 0.8 })); top.position.y = H + 0.4; g.add(top);
  const FW = 18, FH = 10.8, SX = 30, SY = 14, geo = new THREE.PlaneGeometry(FW, FH, SX, SY); const base0 = geo.attributes.position.array.slice();
  const cloth = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ map: flatFlagTexture(-1), side: THREE.DoubleSide, roughness: 0.8 })); cloth.position.set(FW / 2 + 0.3, H - FH / 2 - 0.6, 0); cloth.castShadow = true; g.add(cloth);
  for (const y of [H - 0.9, H - FH - 0.3]) { const r = new THREE.Mesh(new THREE.TorusGeometry(0.26, 0.05, 6, 12), metal); r.position.set(0.15, y, 0); r.rotation.y = Math.PI / 2; g.add(r); }
  scene.add(g);
  const P = geo.attributes.position;
  return { group: g, pos: [x, z], update(t) { for (let i = 0; i < P.count; i++) { const bx = base0[3 * i] + FW / 2, k = bx / FW; // 0 en el mástil, 1 en la punta
      P.setZ(i, Math.sin(bx * 0.55 - t * 3.2 + base0[3 * i + 1] * 0.25) * 1.1 * k + Math.sin(bx * 0.25 - t * 1.7) * 0.5 * k); }
    P.needsUpdate = true; geo.computeVertexNormals(); } };
}
