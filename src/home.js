// Departamento del usuario: se asigna una vez (siempre el mismo) a un edificio cercano al punto de inicio. Adentro hay un ambiente propio.
import * as THREE from 'three';
import { isCustom, inMall } from './ix/index.js';
import { Grupo, existe } from './models.js';
const KEY = 'friveka.home.v2', HW = 4.2, HD = 3.4; // ambiente de 8.4 x 6.8 m, construido DENTRO del edificio asignado
const hash = s => { let h = 2166136261; for (const c of s) { h ^= c.charCodeAt(0); h = Math.imul(h, 16777619); } return (h >>> 0) / 4294967295; };
export function createHome(G) {
  const H = { home: null, inside: false, room: null, door: null, back: null };
  try { H.home = JSON.parse(localStorage.getItem(KEY)); } catch (e) { H.home = null; }
  const inPoly = (f, x, z) => { let c = false; const n = f.length / 2; for (let a = 0, b = n - 1; a < n; b = a++) { const x1 = f[2 * a], z1 = f[2 * a + 1], x2 = f[2 * b], z2 = f[2 * b + 1]; if ((z1 > z) !== (z2 > z) && x < (x2 - x1) * (z - z1) / (z2 - z1) + x1) c = !c; } return c; };
  function assign() {
    const t = G.tiles.get('0_0'); if (!t) return; const sx = 965 - t.i * G.T, sz = 380 - t.j * G.T; const cands = [];
    for (const [id, h, type, flat] of t.data.b) { if (isCustom(id) || inMall(0, 0, flat) || type === 'house' || type === 'warehouse' || type === 'hangar' || type === 'train_station') continue; const n = flat.length / 2; if (n < 3 || n > 16 || h < 5) continue;
      let cx = 0, cz = 0; for (let i = 0; i < n; i++) { cx += flat[2 * i]; cz += flat[2 * i + 1]; } cx /= n; cz /= n; const d0 = (cx - sx) ** 2 + (cz - sz) ** 2; if (d0 < 60 * 60 || d0 > 2500 * 2500) continue;
      for (let i = 0; i < n; i++) { const j = (i + 1) % n, ax = flat[2 * i], az = flat[2 * i + 1], bx = flat[2 * j], bz = flat[2 * j + 1]; const L = Math.hypot(bx - ax, bz - az); if (L < 9) continue; const mx = (ax + bx) / 2, mz = (az + bz) / 2; let nx = (bz - az) / L, nz = -(bx - ax) / L; if ((cx - mx) * nx + (cz - mz) * nz > 0) { nx = -nx; nz = -nz; }
        const ccx = mx - nx * (HW + 0.6), ccz = mz - nz * (HW + 0.6), ux = -nx, uz = -nz, vx = -uz, vz = ux; let ok = true;
        for (const [a, b] of [[-HW, -HD], [-HW, HD], [HW, -HD], [HW, HD], [0, 0]]) if (!inPoly(flat, ccx + ux * a + vx * b, ccz + uz * a + vz * b)) { ok = false; break; }
        if (ok) cands.push({ d: (mx - sx) ** 2 + (mz - sz) ** 2, id, mx, mz, nx, nz, ccx, ccz }); } }
    cands.sort((a, b) => a.d - b.d); if (!cands.length) return; const b = cands[Math.floor(Math.random() * Math.min(40, cands.length))]; const fl = 1 + Math.floor(Math.random() * 6), un = 'ABCD'[Math.floor(Math.random() * 4)];
    H.home = { id: b.id, x: +(b.mx + b.nx * 1.8 + t.i * G.T).toFixed(1), z: +(b.mz + b.nz * 1.8 + t.j * G.T).toFixed(1), nx: b.nx, nz: b.nz, cx: +(b.ccx + t.i * G.T).toFixed(1), cz: +(b.ccz + t.j * G.T).toFixed(1), label: `Depto ${fl}${un}` };
    try { localStorage.setItem(KEY, JSON.stringify(H.home)); } catch (e) {} G.toast(`🏠 Te asignaron el ${H.home.label} (cartel verde en la vereda del edificio).`);
  }
  function mark() { if (H.door || !H.home) return; const g = new THREE.Group(); const c = document.createElement('canvas'); c.width = 256; c.height = 64; const x = c.getContext('2d'); x.fillStyle = '#1f7a3a'; x.fillRect(0, 0, 256, 64); x.fillStyle = '#fff'; x.font = 'bold 30px system-ui'; x.textAlign = 'center'; x.fillText('🏠 ' + H.home.label, 128, 43);
    const tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace; const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: tx, depthWrite: false })); sp.scale.set(3, 0.75, 1); sp.position.y = 3.2; g.add(sp);
    const beam = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.15, 30, 8), new THREE.MeshBasicMaterial({ color: 0x38d96b, transparent: true, opacity: 0.4 })); beam.position.y = 15; g.add(beam); g.position.set(H.home.x, 0, H.home.z); G.scene.add(g); H.door = g; }
  function build() { if (H.room) return; const g = new THREE.Group(); g.position.set(H.home.cx, 0, H.home.cz); g.rotation.y = Math.atan2(H.home.nz, -H.home.nx); const M = (c, r = 0.9) => new THREE.MeshStandardMaterial({ color: c, roughness: r });
    const box = (w, h, d, x, y, z, mat) => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat); m.position.set(x, y, z); g.add(m); return m; };
    const wall = M(0xe9e2d0), floor = M(0x9b7653, 0.7), wood = M(0x6b4a2f), fab = M(0x3b6ea5), white = M(0xf4f4f4);
    box(HW * 2, 0.2, HD * 2, 0, -0.1, 0, floor); box(HW * 2, 0.2, HD * 2, 0, 3.1, 0, M(0xf1efe6));
    box(HW * 2, 3, 0.2, 0, 1.5, -HD, wall); box(HW * 2, 3, 0.2, 0, 1.5, HD, wall); box(0.2, 3, HD * 2, -HW, 1.5, 0, wall); box(0.2, 3, HD * 2, HW, 1.5, 0, wall);
    const nuevo = existe('cama') && existe('sofa') && existe('heladera_hogar');
    if (nuevo) { // muebles nuevos (instancias); (x,z) locales del ambiente, ry = giro local (0 = mira a +z)
      const th = g.rotation.y, mg = new Grupo({ env: 1, max: 40, cap: 16 }), cs = Math.cos(th), sn = Math.sin(th); H.mg = mg;
      const put = (id, lx, lz, ry, y = 0, col = null) => mg.add(id, H.home.cx + lx * cs + lz * sn, y, H.home.cz - lx * sn + lz * cs, ry + th, col);
      put('cama', -2.6, -2.6, Math.PI / 2); put('mesa_luz', -3.55, -1.65, Math.PI / 2); put('sofa', 2.4, -2.84, 0); put('mesa_ratona', 2.4, -1.4, 0); put('mueble_tv', HW - 0.32, -0.3, -Math.PI / 2);
      put('placard', -HW + 0.4, 0.2, Math.PI / 2); put('heladera_hogar', 3.5, 2.95, Math.PI); put('mesada_cocina', 1.6, 3.05, Math.PI); put('lampara_techo', 0, 0, 0, 3.0 - 0.7);
    } else {
    box(2.0, 0.5, 1.0, -2.6, 0.25, -2.6, white); box(2.0, 0.35, 1.0, -2.6, 0.7, -2.6, fab); box(0.5, 0.2, 0.8, -3.4, 0.95, -2.6, white); // cama
    box(2.2, 0.7, 0.9, 2.4, 0.35, -2.9, fab); box(2.2, 0.5, 0.2, 2.4, 0.95, -3.25, fab); // sillón
    box(1.4, 0.06, 0.8, 2.4, 0.5, -1.4, wood); box(0.08, 0.5, 0.08, 1.8, 0.25, -1.4, wood); box(0.08, 0.5, 0.08, 3.0, 0.25, -1.4, wood); // mesa
    box(0.8, 1.7, 0.7, 3.5, 0.85, 2.7, white); box(0.02, 0.5, 0.02, 3.5, 1.2, 2.34, M(0x888888)); // heladera
    box(1.6, 0.9, 0.6, 1.6, 0.45, 3.0, wood); // mesada
    }
    box(1.5, 1.1, 0.04, -2.0, 1.7, -HD + 0.12, M(0x9fd3ff, 0.2)); // ventana
    box(1.1, 2.1, 0.1, -HW + 0.15, 1.05, 2.0, M(0x7a4a2a)); // puerta
    box(0.9, 0.9, 0.04, 0.5, 1.8, -HD + 0.12, M(0xd9b94a)); // cuadro
    const lamp = new THREE.PointLight(0xfff0d0, 90, 14, 1.6); lamp.position.set(0, 2.6, 0); g.add(lamp); g.add(new THREE.AmbientLight(0xffffff, 0.6));
    G.scene.add(g); H.room = g; }
  const ux = () => -H.home.nx, uz = () => -H.home.nz; const W = (lx, lz) => [H.home.cx + ux() * lx - uz() * lz, H.home.cz + uz() * lx + ux() * lz];
  const exitPos = () => W(-HW + 1.0, 2.0), bedPos = () => W(-2.6, -2.6), fridgePos = () => W(3.5, 2.0);
  H.enter = () => { if (!H.home) return; build(); H.back = { x: H.home.x + H.home.nx * 1.5, z: H.home.z + H.home.nz * 1.5, yaw: G.player.yaw }; const e = W(-HW + 1.8, 2.0); G.player.x = e[0]; G.player.z = e[1]; G.player.y = 1.7; G.player.yaw = Math.atan2(-ux(), -uz()); G.player.pitch = 0; H.inside = true; window.__inApt = true; G.toast(`Estás en tu ${H.home.label}.`); };
  H.sleep = () => { if (H.sleeping) return; H.sleeping = true; const o = document.createElement('div'); o.style.cssText = 'position:fixed;inset:0;background:#000;opacity:0;transition:opacity 1.2s;z-index:9999;pointer-events:none'; document.body.appendChild(o); requestAnimationFrame(() => { o.style.opacity = '1'; });
    setTimeout(() => { G.ECO.hunger = Math.max(0, G.ECO.hunger - 5); G.save(); o.style.transition = 'opacity 1.6s'; o.style.opacity = '0'; G.toast('Dormiste hasta la mañana. Partida guardada.'); setTimeout(() => { o.remove(); H.sleeping = false; }, 1700); }, 2200); };
  H.exit = () => { if (!H.back) return; G.player.x = H.back.x; G.player.z = H.back.z; G.player.y = 1.7; G.player.yaw = H.back.yaw; H.inside = false; window.__inApt = false; };
  H.nearDoor = () => !!H.home && !H.inside && Math.hypot(G.player.x - H.home.x, G.player.z - H.home.z) < 3.2;
  H.prompt = () => { if (!H.inside) return H.nearDoor() ? 'E · entrar a tu ' + H.home.label : ''; const p = G.player; const e = exitPos(); if (Math.hypot(p.x - e[0], p.z - e[1]) < 2) return 'E · salir del departamento'; if (Math.hypot(p.x - bedPos()[0], p.z - bedPos()[1]) < 2.4) return 'E · dormir (guarda tu partida)'; if (Math.hypot(p.x - fridgePos()[0], p.z - fridgePos()[1]) < 2.2) return 'E · abrir la heladera'; return ''; };
  H.interact = () => { if (!H.inside) { if (H.nearDoor()) { H.enter(); return true; } return false; } const pr = H.prompt(); if (/salir/.test(pr)) { H.exit(); return true; } if (/dormir/.test(pr)) { G.ECO.hunger = Math.max(0, G.ECO.hunger - 5); H.sleep(); return true; } if (/heladera/.test(pr)) { import('./econ.js').then(m => m.openHeladera()); return true; } return false; };
  H.update = (dt) => { if (!H.home) { if (G.started()) assign(); } else if (G.started()) mark(); if (H.door) H.door.visible = !H.inside;
    if (H.inside) { const p = G.player, dx = p.x - H.home.cx, dz = p.z - H.home.cz; let lx = dx * ux() + dz * uz(), lz = -dx * uz() + dz * ux(); lx = Math.max(-HW + 0.5, Math.min(HW - 0.5, lx)); lz = Math.max(-HD + 0.5, Math.min(HD - 0.5, lz)); const w = W(lx, lz); p.x = w[0]; p.z = w[1]; } };
  return H;
}
