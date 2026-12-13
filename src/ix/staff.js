// Empleados NPC (countryballs con uniforme) dentro de cada local: 1 a 3 por lugar, bandera al azar en cada carga
import * as THREE from 'three';
import { FLAGS, flagTexture } from '../flags.js';
import { addEyes } from '../eyes.js';
const R = 0.7;
const sphereGeo = new THREE.SphereGeometry(R, 20, 14), eyeGeo = new THREE.SphereGeometry(0.2, 10, 8), rimGeo = new THREE.SphereGeometry(0.236, 10, 8), rimMat = new THREE.MeshBasicMaterial({ color: 0x0a0a0a });
const eyeMat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.3 });
const flagMats = new Map(), std = new Map(), tagMats = new Map();
const flagMat = i => { let m = flagMats.get(i); if (!m) { m = new THREE.MeshStandardMaterial({ map: flagTexture(i), roughness: 0.55, metalness: 0.05 }); flagMats.set(i, m); } return m; };
const col = c => { let m = std.get(c); if (!m) { m = new THREE.MeshStandardMaterial({ color: c, roughness: 0.7 }); std.set(c, m); } return m; };
function tagMat(text) { let m = tagMats.get(text); if (m) return m; const c = document.createElement('canvas'); c.width = 320; c.height = 64; const g = c.getContext('2d'); g.fillStyle = 'rgba(11,31,63,.82)'; g.beginPath(); g.roundRect(4, 8, 312, 48, 20); g.fill(); g.fillStyle = '#fff'; g.font = '700 28px system-ui,Arial,sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(text, 160, 33, 296);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; m = new THREE.SpriteMaterial({ map: t, depthWrite: false, transparent: true }); tagMats.set(text, m); return m; }

// oficio de cada tipo de lugar: banda del uniforme, sombrero, colores
const ROLE = {
  open25: ['Cajero', 'cap', 0xe8402a, 0xe8402a], almacen: ['Almacenero', 'cap', 0x2f6b4f, 0x2f6b4f], mckio: ['Cajero', 'cap', 0xe8402a, 0x222222], tucuman: ['Vendedor', 'cap', 0x2b2478, 0x2b2478],
  laanonima: ['Cajero', 'cap', 0x1f7a3a, 0x1f7a3a], carrefour: ['Cajero', 'cap', 0x1a4f9c, 0x1a4f9c], mostaza: ['Cocinero', 'chef', 0xcd2a30, 0xffffff], kfc: ['Cocinero', 'chef', 0xd3202b, 0xffffff],
  mcdonalds: ['Empleado', 'cap', 0xd4202b, 0xd4202b], starbucks: ['Barista', 'cap', 0x00704a, 0x00704a], escuela: ['Docente', 'mortar', 0x2a4a80, 0x111111], kinder: ['Maestra jardinera', 'bow', 0xf08fb2, 0xffe36a],
  comunitario: ['Asistente', 'none', 0x8a5f3c, 0], biblioteca: ['Bibliotecario', 'glasses', 0x7a5a3a, 0], salud: ['Enfermero', 'nurse', 0xf2f2f2, 0xffffff], comisaria: ['Policía', 'police', 0x14213d, 0x14213d],
  kiosco_mun: ['Kiosquero', 'cap', 0x2a6bd6, 0x2a6bd6], cef: ['Entrenador', 'cap', 0x2c9e50, 0x2c9e50], paseo: ['Seguridad', 'police', 0x1b1b1f, 0x1b1b1f], rodriguez: ['Comerciante', 'cap', 0x2f6b4f, 0x2f6b4f],
  municipalidad: ['Empleado municipal', 'none', 0x74c3ec, 0], centro_atencion: ['Atención al público', 'none', 0x8c1a1f, 0], zapatillas: ['Vendedor', 'cap', 0xffd400, 0x111214],
  burgerking: ['Cocinero', 'cap', 0xf5821f, 0xf5821f], subway: ['Sandwichero', 'cap', 0x009743, 0xffc600], havanna: ['Vendedor', 'bow', 0xd5321f, 0xf2b138], musimundo: ['Vendedor', 'cap', 0xe3001b, 0xe3001b], tucu: ['Heladero', 'cap', 0x19b5c5, 0xff4f9a], ypf: ['Playero', 'cap', 0x0b3d91, 0xffd200], ypffull: ['Cajero', 'cap', 0x0b3d91, 0x0b3d91], terminal: ['Boletero', 'police', 0x12284f, 0x12284f],
  freddo: ['Heladero', 'cap', 0x6cc4ea, 0x2a2d31], fravega: ['Vendedor', 'cap', 0x6d2fb0, 0x6d2fb0], chango: ['Cajero', 'cap', 0x1c5fd0, 0xffd400], coto: ['Cajero', 'cap', 0xd2232a, 0xd2232a], cine: ['Boletero', 'bow', 0x8f0f17, 0xf4ecd6],
  dia: ['Cajero', 'cap', 0xd6252b, 0xd6252b], wendys: ['Cocinero', 'chef', 0xe2203d, 0xffffff], grido: ['Heladero', 'cap', 0x1d3f9b, 0x1d3f9b], farmacity: ['Farmacéutico', 'nurse', 0x2e9a3f, 0xffffff], marathon: ['Vendedor', 'cap', 0x17171a, 0x17171a],
  mcpostres: ['Heladero', 'cap', 0xd4202b, 0xffffff], joshua: ['Cajero', 'cap', 0x000000, 0xffffff], cafe_aire: ['Barista', 'cap', 0x6b4a2f, 0x6b4a2f], el_sol: ['Cajero', 'cap', 0xf2b01a, 0xf2b01a], despensa: ['Despensero', 'cap', 0x2f7a3f, 0x2f7a3f],
  libreria: ['Librero', 'glasses', 0x1c2f5c, 0], banco: ['Cajero bancario', 'bow', 0x0f6b73, 0xffffff], panaderia: ['Panadero', 'chef', 0xb8742a, 0xffffff], calzados: ['Vendedor', 'cap', 0x7a1f2b, 0x7a1f2b], moda: ['Vendedor', 'bow', 0x222222, 0xf4d36b], electro: ['Vendedor', 'cap', 0xc8102e, 0xc8102e], shopping: ['Seguridad', 'police', 0x1c2f5c, 0x1c2f5c],
};
export function makePerson(label) { return ball([label || 'Cliente', 'none', 0x6b7a99, 0]); }
function ball(role) {
  const [label, hat, band, hc] = role; const g = new THREE.Group(); const fi = Math.floor(Math.random() * FLAGS.length);
  const body = new THREE.Mesh(sphereGeo, flagMat(fi)); body.position.y = R; body.castShadow = true; g.add(body);
  const eyes = addEyes(g, R);
  // uniforme: faja alrededor del cuerpo
  const bm = new THREE.Mesh(new THREE.CylinderGeometry(R * 1.015, R * 1.015, 0.3, 24, 1, true), col(band)); bm.position.y = R * 0.55; g.add(bm);
  const top = R * 2, add = (geo, c, x, y, z) => { const m = new THREE.Mesh(geo, col(c)); m.position.set(x, y, z); g.add(m); return m; };
  if (hat === 'cap') { add(new THREE.SphereGeometry(R * 0.62, 14, 8, 0, 6.283, 0, 1.45), hc, 0, top - 0.12, 0); add(new THREE.BoxGeometry(0.4, 0.05, 0.5), hc, R * 0.62, top - 0.15, 0); }
  else if (hat === 'chef') { add(new THREE.CylinderGeometry(0.3, 0.26, 0.5, 12), hc, 0, top + 0.15, 0); add(new THREE.SphereGeometry(0.34, 10, 8), hc, 0, top + 0.5, 0); }
  else if (hat === 'police') { add(new THREE.CylinderGeometry(R * 0.55, R * 0.62, 0.3, 14), hc, 0, top - 0.02, 0); add(new THREE.BoxGeometry(0.42, 0.04, 0.5), 0x111111, R * 0.6, top - 0.12, 0); add(new THREE.CylinderGeometry(0.09, 0.09, 0.03, 10), 0xf2c230, R * 0.56, top + 0.02, 0).rotation.z = Math.PI / 2; }
  else if (hat === 'mortar') { add(new THREE.BoxGeometry(0.9, 0.06, 0.9), hc, 0, top + 0.08, 0); add(new THREE.CylinderGeometry(0.3, 0.3, 0.2, 12), hc, 0, top - 0.04, 0); }
  else if (hat === 'nurse') { add(new THREE.BoxGeometry(0.6, 0.3, 0.6), 0xffffff, 0, top + 0.02, 0); add(new THREE.BoxGeometry(0.02, 0.2, 0.08), 0xd23b34, 0.31, top + 0.02, 0); add(new THREE.BoxGeometry(0.02, 0.08, 0.2), 0xd23b34, 0.31, top + 0.02, 0); }
  else if (hat === 'bow') { add(new THREE.BoxGeometry(0.2, 0.28, 0.4), hc, R * 0.9, R * 0.62, 0); add(new THREE.SphereGeometry(0.12, 8, 6), hc, R * 1.0, R * 0.62, 0); }
  else if (hat === 'glasses') { for (const s of [-1, 1]) { const r = new THREE.Mesh(new THREE.TorusGeometry(0.17, 0.025, 6, 14), col(0x222222)); r.position.set(R * 0.83, R * 1.3, s * 0.24); r.rotation.y = Math.PI / 2; g.add(r); } }
  const tag = new THREE.Sprite(tagMat(label)); tag.scale.set(2.4, 0.6, 1); tag.position.y = R * 2 + 0.9; tag.visible = false; g.add(tag);
  return { g, body, tag, ph: Math.random() * 9, eyes };
}

// posiciones (u,v canónicas) según el tipo de local
function spots(b, s, n) {
  const W = b.W, D = b.D, k = s.kind, out = [];
  if (k === 'kfc' || k === 'mcdonalds' || k === 'starbucks' || k === 'mostaza') { const cv = (s.mall ? Math.min(30, D - 7) : Math.min(D * 0.58, D - 7)) + 1.9; for (let i = 0; i < n; i++) out.push([Math.min(W - 6, 8 + i * 6 + b.R('s' + i) * 3), cv]); }
  else { const du = s.doorU ?? W / 2; for (let i = 0; i < n; i++) out.push([Math.max(2, Math.min(W - 2, du + (i % 2 ? 1 : -1) * (3.6 + Math.floor(i / 2) * 2.6))), 2.4]); }
  if (k === 'paseo') { out.length = 0; const st = s.stores || [], c0 = Math.max(...st.filter(q => q[4] === 'E').map(q => q[2])) - b.x0, c1 = Math.min(...st.filter(q => q[4] === 'W').map(q => q[0])) - b.x0; for (let i = 0; i < n; i++) out.push([i % 2 ? c0 + 10 : c1 - 10, 8 + i * 9]); }
  if (k === 'mcpostres') { out.length = 0; for (let i = 0; i < n; i++) out.push([3 + i * 4.5 > W - 3 ? W - 3 : 3 + i * 4.5, D - 4.2]); }
  if (k === 'shopping') { out.length = 0; const ue = s.ue ?? W / 2; for (let i = 0; i < n; i++) out.push([ue + (i % 2 ? 5 : -5), 5 + i * 3]); } // vigilantes cerca de la entrada, a los costados del carril central
  return out;
}

const REG = new Set();
export function buildStaff(b, s, list) {
  const role = ROLE[s.kind]; if (!role) return; const n = 1 + Math.floor(Math.random() * 3);
  const fx = b.X(0, 0) - b.X(0, 1), fz = b.Z(0, 0) - b.Z(0, 1); let hd = Math.atan2(-fz, fx); if (s.kind === 'mcpostres') hd += Math.PI; // mirando hacia la puerta
  for (const [u, v] of spots(b, s, n)) { const o = ball(role); o.x = b.X(u, v); o.z = b.Z(u, v); o.hd = hd; o.g.position.set(o.x, 0.25, o.z); o.g.rotation.y = hd; list.push(o); }
}
export function staffGroup(list, i, j) {
  const g = new THREE.Group(); for (const o of list) g.add(o.g); const rec = { g, list, ox: i * 4000, oz: j * 4000 }; REG.add(rec); return g;
}
// anima solo a los cercanos; saluda mirando al jugador
export function staffUpdate(dt, px, pz, t) {
  for (const r of REG) { if (!r.g.parent) { REG.delete(r); continue; }
    for (const o of r.list) { const dx = px - (o.x + r.ox), dz = pz - (o.z + r.oz), d2 = dx * dx + dz * dz, vis = d2 < 90 * 90; if (o.g.visible !== vis) o.g.visible = vis; if (!vis || o.fight) continue;
      o.tag.visible = d2 < 12 * 12; let tgt = o.hd; if (d2 < 6 * 6) tgt = Math.atan2(-dz, dx); let dh = tgt - o.g.rotation.y; dh -= Math.PI * 2 * Math.round(dh / (Math.PI * 2)); o.g.rotation.y += dh * Math.min(1, dt * 5);
      const sq = 1 + Math.sin(t * 2 + o.ph) * 0.02; o.body.scale.set(1 / sq, sq, 1 / sq); } }
}

// staff a menos de r metros de (x,z) mundo (para los golpes en VR)
export function staffNear(x, z, r, out) { for (const rc of REG) { if (!rc.g.parent) continue; for (const o of rc.list) { const f = o.fight, wx = f ? f.x : o.x + rc.ox, wz = f ? f.z : o.z + rc.oz; if (Math.abs(wx - x) < r && Math.abs(wz - z) < r) out.push({ o, off: [rc.ox, rc.oz], x: wx, z: wz, staff: true }); } } }
