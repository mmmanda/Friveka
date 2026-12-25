// Departamento del usuario: se asigna una vez (siempre el mismo) a un edificio cercano al punto de inicio. Adentro hay un ambiente propio.
import * as THREE from 'three';
import { isCustom, inMall } from './ix/index.js';
const KEY = 'friveka.home.v1', RX = -60000, RZ = -60000, HW = 4.2, HD = 3.4; // ambiente de 8.4 x 6.8 m
const hash = s => { let h = 2166136261; for (const c of s) { h ^= c.charCodeAt(0); h = Math.imul(h, 16777619); } return (h >>> 0) / 4294967295; };
export function createHome(G) {
  const H = { home: null, inside: false, room: null, door: null, back: null };
  try { H.home = JSON.parse(localStorage.getItem(KEY)); } catch (e) { H.home = null; }
  function assign() {
    const t = G.tiles.get('0_0'); if (!t) return; let best = null, bd = 1e18;
    for (const [id, h, type, flat] of t.data.b) { if (isCustom(id) || inMall(0, 0, flat) || type === 'house' || type === 'warehouse' || type === 'hangar' || type === 'train_station') continue; const n = flat.length / 2; if (n < 3 || n > 12 || h < 6) continue;
      let cx = 0, cz = 0, ar = 0; for (let i = 0; i < n; i++) { cx += flat[2 * i]; cz += flat[2 * i + 1]; const j = (i + 1) % n; ar += flat[2 * i] * flat[2 * j + 1] - flat[2 * j] * flat[2 * i + 1]; } cx /= n; cz /= n; ar = Math.abs(ar) / 2; if (ar < 150 || ar > 2500) continue;
      const d = (cx + t.i * G.T - 965) ** 2 + (cz + t.j * G.T - 380) ** 2; if (d < bd && d > 60 * 60) { bd = d; best = { id, flat, n, cx, cz }; } }
    if (!best) return; // borde del edificio más cercano al punto de inicio
    let be = null, ed = 1e18; const sx = 965 - t.i * G.T, sz = 380 - t.j * G.T;
    for (let i = 0; i < best.n; i++) { const j = (i + 1) % best.n, ax = best.flat[2 * i], az = best.flat[2 * i + 1], bx = best.flat[2 * j], bz = best.flat[2 * j + 1]; const L = Math.hypot(bx - ax, bz - az); if (L < 4) continue; const mx = (ax + bx) / 2, mz = (az + bz) / 2, d = (mx - sx) ** 2 + (mz - sz) ** 2; if (d < ed) { ed = d; let nx = (bz - az) / L, nz = -(bx - ax) / L; if ((best.cx - mx) * nx + (best.cz - mz) * nz > 0) { nx = -nx; nz = -nz; } be = { x: mx + nx * 1.8, z: mz + nz * 1.8, nx, nz }; } }
    if (!be) return; const fl = 1 + Math.floor(hash(best.id) * 6), un = 'ABCD'[Math.floor(hash(best.id + 'u') * 4)];
    H.home = { id: best.id, x: +(be.x + t.i * G.T).toFixed(1), z: +(be.z + t.j * G.T).toFixed(1), nx: be.nx, nz: be.nz, label: `Depto ${fl}${un}` };
    try { localStorage.setItem(KEY, JSON.stringify(H.home)); } catch (e) {} G.toast(`🏠 Te asignaron el ${H.home.label}. Está marcado con un cartel verde en la vereda de un edificio cerca de donde empezaste.`);
  }
  function mark() { if (H.door || !H.home) return; const g = new THREE.Group(); const c = document.createElement('canvas'); c.width = 256; c.height = 64; const x = c.getContext('2d'); x.fillStyle = '#1f7a3a'; x.fillRect(0, 0, 256, 64); x.fillStyle = '#fff'; x.font = 'bold 30px system-ui'; x.textAlign = 'center'; x.fillText('🏠 ' + H.home.label, 128, 43);
    const tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace; const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: tx, depthWrite: false })); sp.scale.set(3, 0.75, 1); sp.position.y = 3.2; g.add(sp);
    const beam = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.15, 30, 8), new THREE.MeshBasicMaterial({ color: 0x38d96b, transparent: true, opacity: 0.4 })); beam.position.y = 15; g.add(beam); g.position.set(H.home.x, 0, H.home.z); G.scene.add(g); H.door = g; }
  function build() { if (H.room) return; const g = new THREE.Group(); g.position.set(RX, 0, RZ); const M = (c, r = 0.9) => new THREE.MeshStandardMaterial({ color: c, roughness: r });
    const box = (w, h, d, x, y, z, mat) => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat); m.position.set(x, y, z); g.add(m); return m; };
    const wall = M(0xe9e2d0), floor = M(0x9b7653, 0.7), wood = M(0x6b4a2f), fab = M(0x3b6ea5), white = M(0xf4f4f4);
    box(HW * 2, 0.2, HD * 2, 0, -0.1, 0, floor); box(HW * 2, 0.2, HD * 2, 0, 3.1, 0, M(0xf1efe6));
    box(HW * 2, 3, 0.2, 0, 1.5, -HD, wall); box(HW * 2, 3, 0.2, 0, 1.5, HD, wall); box(0.2, 3, HD * 2, -HW, 1.5, 0, wall); box(0.2, 3, HD * 2, HW, 1.5, 0, wall);
    box(2.0, 0.5, 1.0, -2.6, 0.25, -2.6, white); box(2.0, 0.35, 1.0, -2.6, 0.7, -2.6, fab); box(0.5, 0.2, 0.8, -3.4, 0.95, -2.6, white); // cama
    box(2.2, 0.7, 0.9, 2.4, 0.35, -2.9, fab); box(2.2, 0.5, 0.2, 2.4, 0.95, -3.25, fab); // sillón
    box(1.4, 0.06, 0.8, 2.4, 0.5, -1.4, wood); box(0.08, 0.5, 0.08, 1.8, 0.25, -1.4, wood); box(0.08, 0.5, 0.08, 3.0, 0.25, -1.4, wood); // mesa
    box(0.8, 1.7, 0.7, 3.5, 0.85, 2.7, white); box(0.02, 0.5, 0.02, 3.5, 1.2, 2.34, M(0x888888)); // heladera
    box(1.6, 0.9, 0.6, 1.6, 0.45, 3.0, wood); // mesada
    box(1.5, 1.1, 0.04, -2.0, 1.7, -HD + 0.12, M(0x9fd3ff, 0.2)); // ventana
    box(1.1, 2.1, 0.1, -HW + 0.15, 1.05, 2.0, M(0x7a4a2a)); // puerta
    box(0.9, 0.9, 0.04, 0.5, 1.8, -HD + 0.12, M(0xd9b94a)); // cuadro
    const lamp = new THREE.PointLight(0xfff0d0, 90, 14, 1.6); lamp.position.set(0, 2.6, 0); g.add(lamp); g.add(new THREE.AmbientLight(0xffffff, 0.6));
    G.scene.add(g); H.room = g; }
  const exitPos = () => [RX - HW + 1.0, RZ + 2.0], bedPos = [RX - 2.6, RZ - 2.6], fridgePos = [RX + 3.5, RZ + 2.0];
  H.enter = () => { if (!H.home) return; build(); H.back = { x: H.home.x + H.home.nx * 1.5, z: H.home.z + H.home.nz * 1.5, yaw: G.player.yaw }; const e = exitPos(); G.player.x = e[0] + 0.5; G.player.z = e[1]; G.player.y = 1.7; G.player.yaw = -Math.PI / 2; G.player.pitch = 0; H.inside = true; G.toast(`🏠 Estás en tu ${H.home.label}.`); };
  H.exit = () => { if (!H.back) return; G.player.x = H.back.x; G.player.z = H.back.z; G.player.y = 1.7; G.player.yaw = H.back.yaw; H.inside = false; };
  H.nearDoor = () => !!H.home && !H.inside && Math.hypot(G.player.x - H.home.x, G.player.z - H.home.z) < 3.2;
  H.prompt = () => { if (!H.inside) return H.nearDoor() ? 'E · entrar a tu ' + H.home.label : ''; const p = G.player; const e = exitPos(); if (Math.hypot(p.x - e[0], p.z - e[1]) < 2) return 'E · salir del departamento'; if (Math.hypot(p.x - bedPos[0], p.z - bedPos[1]) < 2.4) return 'E · dormir (guarda tu partida)'; if (Math.hypot(p.x - fridgePos[0], p.z - fridgePos[1]) < 2.2) return 'E · tomar algo de la heladera'; return ''; };
  H.interact = () => { if (!H.inside) { if (H.nearDoor()) { H.enter(); return true; } return false; } const pr = H.prompt(); if (/salir/.test(pr)) { H.exit(); return true; } if (/dormir/.test(pr)) { G.ECO.hunger = Math.max(0, G.ECO.hunger - 5); G.save(); G.toast('💤 Dormiste un rato. Partida guardada.'); return true; } if (/heladera/.test(pr)) { G.ECO.thirst = Math.min(100, G.ECO.thirst + 25); G.toast('🥤 Tomaste agua de la heladera.'); return true; } return false; };
  H.update = (dt) => { if (!H.home) { if (G.started()) assign(); } else if (G.started()) mark(); if (H.door) H.door.visible = !H.inside;
    if (H.inside) { const p = G.player; p.x = Math.max(RX - HW + 0.5, Math.min(RX + HW - 0.5, p.x)); p.z = Math.max(RZ - HD + 0.5, Math.min(RZ + HD - 0.5, p.z)); } };
  return H;
}
