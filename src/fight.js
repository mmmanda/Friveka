// Peleas con countryballs (exclusivo de VR: se golpean con la mano). Un ball golpeado se enoja, te persigue y te pega.
import * as THREE from 'three';
const R = 0.7;
const redMat = new THREE.MeshBasicMaterial({ color: 0xff2a1a, transparent: true, opacity: 0.38, depthWrite: false });
const redGeo = new THREE.SphereGeometry(R * 1.05, 16, 10);
export const ACTIVE = new Set(); export const PL = { hp: 5, max: 5 };
export const hooks = { hurt() {}, hit() {}, ko() {}, lost() {} };
function dress(o) { const r = new THREE.Mesh(redGeo, redMat); r.position.y = R; o.g.add(r); o.fx = [r]; if (o.eyes) o.eyes.set(true); }
function end(o) { const f = o.fight; if (!f) return; for (const m of o.fx || []) o.g.remove(m); o.fx = null; if (o.eyes) o.eyes.set(false); o.g.rotation.z = 0; o.g.position.y = f.y0; if (o.hd !== undefined) o.g.rotation.y = o.hd; if (f.staff) o.g.position.set(o.x, f.y0, o.z); o.fight = null; ACTIVE.delete(o); }
// tg = { o, off:[ox,oz], x, z (mundo), staff }
export function punch(tg, px, pz) {
  const o = tg.o; if (!o.fight) { o.fight = { hp: 4, off: tg.off, x: tg.x, z: tg.z, y0: o.g.position.y, t: 0, atk: 0.9, lunge: 0, ko: 0, kx: 0, kz: 0, staff: !!tg.staff }; dress(o); ACTIVE.add(o); }
  const f = o.fight; if (f.ko > 0) return false;
  const dx = f.x - px, dz = f.z - pz, d = Math.hypot(dx, dz) || 1; f.kx = dx / d * 5; f.kz = dz / d * 5; f.hp--; hooks.hit(o);
  if (f.hp <= 0) { f.ko = 3; hooks.ko(o); } return true;
}
export function update(dt, t, player) {
  for (const o of [...ACTIVE]) { const f = o.fight; f.t += dt; const dx = player.x - f.x, dz = player.z - f.z, d = Math.hypot(dx, dz) || 1;
    f.x += f.kx * dt; f.z += f.kz * dt; const dec = Math.exp(-6 * dt); f.kx *= dec; f.kz *= dec;
    if (d > 45) { end(o); continue; }
    if (f.ko > 0) { f.ko -= dt; o.g.rotation.z += (Math.PI / 2 - o.g.rotation.z) * Math.min(1, dt * 8); if (f.ko <= 0) { end(o); continue; } }
    else {
      const tg = Math.atan2(-dz, dx); let dh = tg - o.g.rotation.y; dh -= Math.PI * 2 * Math.round(dh / (Math.PI * 2)); o.g.rotation.y += dh * Math.min(1, dt * 9);
      if (d > 1.5) { f.x += dx / d * 3.2 * dt; f.z += dz / d * 3.2 * dt; }
      f.atk -= dt; if (f.atk <= 0 && d < 2.2) { f.atk = 1.6; f.lunge = 0.3; PL.hp--; hooks.hurt(o, dx / d, dz / d); player.x += dx / d * -0.7; player.z += dz / d * -0.7; if (PL.hp <= 0) { PL.hp = PL.max; hooks.lost(o); end(o); continue; } }
      o.g.rotation.z = Math.sin(f.t * 32) * 0.05;
    }
    let lx = 0, lz = 0; if (f.lunge > 0) { f.lunge -= dt; const k = Math.sin(Math.max(0, f.lunge) / 0.3 * Math.PI) * 0.6; lx = dx / d * k; lz = dz / d * k; }
    o.g.position.set(f.x + lx - f.off[0], f.y0 + (f.ko > 0 ? 0 : Math.abs(Math.sin(f.t * 9)) * 0.1), f.z + lz - f.off[1]);
    if (!f.staff) { o.x = f.x; o.z = f.z; } }
  if (!ACTIVE.size && PL.hp < PL.max) PL.hp = PL.max;
}
