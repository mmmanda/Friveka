// Calles, leyes de tránsito y policía
import * as THREE from 'three';
const DRIVE = new Set(['motorway', 'trunk', 'primary', 'secondary', 'tertiary', 'residential', 'unclassified', 'living_street', 'service']);
const LIMITS = { motorway: 250, trunk: 250, primary: 80, secondary: 60, tertiary: 50, residential: 40, unclassified: 40, living_street: 20, service: 30 };
export const speedLimit = (cls, name) => (name && /^Ruta Provincial/i.test(name)) ? 120 : (LIMITS[cls] || 40); // rutas provinciales 120, nacionales (autopistas y accesos) 250
function grid(t) {
  if (t.rq) return t.rq; const G = 40, m = new Map(); let id = 0;
  for (const r of t.data.r) { id++; if (!DRIVE.has(r[0])) continue; const f = r[3], hw = r[1] / 2;
    for (let i = 0; i < f.length - 2; i += 2) { const s = { id, cls: r[0], w: r[1], name: r[2], ow: r[4] || 0, ax: f[i], az: f[i + 1], bx: f[i + 2], bz: f[i + 3] };
      for (let gx = Math.floor((Math.min(s.ax, s.bx) - hw - 5) / G); gx <= Math.floor((Math.max(s.ax, s.bx) + hw + 5) / G); gx++) for (let gy = Math.floor((Math.min(s.az, s.bz) - hw - 5) / G); gy <= Math.floor((Math.max(s.az, s.bz) + hw + 5) / G); gy++) { const k = gx + ',' + gy; (m.get(k) || m.set(k, []).get(k)).push(s); } } }
  return t.rq = { G, m };
}
// calle más cercana: { cls,w,name,ow,dx,dz,e (distancia al borde de la calzada; <0 = sobre la calzada),cx,cz,n (calles a <4 m del borde) }
export function roadQuery(tiles, T, x, z) {
  const ci = Math.floor(x / T), cj = Math.floor(z / T); let best = null; const ids = new Set();
  for (let di = -1; di <= 1; di++) for (let dj = -1; dj <= 1; dj++) { const t = tiles.get((ci + di) + '_' + (cj + dj)); if (!t) continue; const lx = x - t.i * T, lz = z - t.j * T; if (lx < -80 || lx > T + 80 || lz < -80 || lz > T + 80) continue;
    const g = grid(t); const list = g.m.get(Math.floor(lx / g.G) + ',' + Math.floor(lz / g.G)); if (!list) continue;
    for (const s of list) { const dx = s.bx - s.ax, dz = s.bz - s.az, L2 = dx * dx + dz * dz; if (!L2) continue; const u = Math.max(0, Math.min(1, ((lx - s.ax) * dx + (lz - s.az) * dz) / L2)); const px = s.ax + u * dx, pz = s.az + u * dz; const e = Math.hypot(lx - px, lz - pz) - s.w / 2;
      if (e < 4) ids.add(t.i + ',' + t.j + ',' + s.id); if (!best || e < best.e) { const L = Math.sqrt(L2); best = { park: /^Estacionamiento/i.test(s.name || ''), cls: s.cls, w: s.w, name: s.name, ow: s.ow, dx: dx / L, dz: dz / L, e, cx: px + t.i * T, cz: pz + t.j * T }; } } }
  if (best) best.n = ids.size; return best;
}
export function createLaw(G) {
  const L = { wanted: false, cars: [], tw: 0, bust: 0, away: 0, spawned: 0, tm: { sp: 0, ww: 0, ln: 0, off: 0 }, cool: 0, last: '', strikes: 0, strikeT: 0 };
  const lightMat = [new THREE.MeshBasicMaterial({ color: 0x2a6bff, toneMapped: false }), new THREE.MeshBasicMaterial({ color: 0xff2a2a, toneMapped: false })];
  function bases() { const out = []; for (const t of G.tiles.values()) for (const p of t.data.p) if (p[3] === 'police') out.push([t.i * G.T + p[1], t.j * G.T + p[2]]); return out; }
  function spawn(px, pz) {
    let best = null, bd = 1e12; for (const b of bases()) { const d = (b[0] - px) ** 2 + (b[1] - pz) ** 2; if (d < bd) { bd = d; best = b; } }
    let x = px - 140, z = pz; if (best && bd < 6000 * 6000) { x = best[0]; z = best[1]; }
    const g = G.makeCar(0, 0xf6f6f6); const bar = new THREE.Group(); for (let k = 0; k < 2; k++) { const b = new THREE.Mesh(new THREE.BoxGeometry(0.4, 0.14, 0.5), lightMat[k]); b.position.set(0.1, 1.62, k ? 0.35 : -0.35); bar.add(b); } g.add(bar);
    const stripe = new THREE.Mesh(new THREE.BoxGeometry(2.6, 0.2, 1.84), new THREE.MeshStandardMaterial({ color: 0x1b3fa0 })); stripe.position.set(-0.2, 0.62, 0); g.add(stripe);
    G.scene.add(g); const c = { x, z, h: Math.atan2(0, 1), v: 0, stuck: 0, mesh: g, bar, len: 2.3, police: true }; g.position.set(x, 0, z); L.cars.push(c); }
  L.infraction = (why) => { if (G.mode() !== 'manual' || L.cool > 0) return; L.cool = 6; L.last = why; if (!L.wanted) { L.strikes++; L.strikeT = 120; if (L.strikes < 3) { G.sfx.alert(); G.toast(`⚠ ${why} — infracción ${L.strikes}/3 (a la tercera te persigue la policía)`); return; } L.strikes = 0; L.wanted = true; L.tw = 0; L.bust = 0; L.away = 0; L.spawned = 0; G.sfx.alert(); G.toast('⚠ ' + why + ' — la policía te persigue'); G.hud('🚨 Te persigue la policía'); } else G.toast('⚠ ' + why); };
  L.clear = (msg) => { L.wanted = false; L.strikes = 0; for (const c of L.cars) G.scene.remove(c.mesh); L.cars.length = 0; G.siren(0); G.hud(''); if (msg) G.toast(msg); };
  L.check = (dt, car, p) => { // p: {x,z,v (m/s con signo),h}
    L.cool = Math.max(0, L.cool - dt); if (G.mode() !== 'manual') return; const q = roadQuery(G.tiles, G.T, p.x, p.z); if (!q || q.park) return; const kmh = Math.abs(p.v) * 3.6, tm = L.tm;
    const rta = /^Ruta /i.test(q.name || ''); // rutas: dos manos, sin veredas; los bordes y las curvas del trazado se toleran más
    const hx = Math.cos(p.h), hz = -Math.sin(p.h), dot = hx * q.dx + hz * q.dz, onRoad = q.e < (rta ? 1.2 : 0.4);
    const lim = speedLimit(q.cls, q.name); tm.sp = onRoad && kmh > lim * 1.12 + 3 ? tm.sp + dt : Math.max(0, tm.sp - dt); if (tm.sp > 1.6) { L.infraction(`Exceso de velocidad (máx. ${lim} km/h)`); tm.sp = 0; }
    tm.ww = !rta && onRoad && q.n === 1 && q.ow !== 0 && dot * q.ow < -0.8 && kmh > 8 && p.v > 0 ? tm.ww + dt : 0; if (tm.ww > 1) { L.infraction('Circular a contramano'); tm.ww = 0; }
    tm.off = q.e > (rta ? 2.5 : 0.4) && kmh > 8 ? tm.off + dt : 0; if (tm.off > 1.2) { L.infraction('Circular fuera de la calzada'); tm.off = 0; }
    if (!rta && onRoad && q.n === 1 && q.ow === 0 && Math.abs(dot) > 0.7 && kmh > 8 && p.v > 0) { const rx = -hz, rz = hx, lat = (p.x - q.cx) * rx + (p.z - q.cz) * rz; if (lat < -0.4) { tm.ln += dt; const lim2 = q.w >= 10 ? 1.2 : 5; if (tm.ln > lim2) { L.infraction(q.w >= 10 ? 'Invadir el carril contrario' : 'Rebase indebido'); tm.ln = 0; } } else tm.ln = Math.max(0, tm.ln - dt); } else tm.ln = 0;
  };
  L.update = (dt, tx, tz, tv, inCar) => {
    if (!L.wanted && L.strikes > 0) { L.strikeT -= dt; if (L.strikeT <= 0) L.strikes = 0; }
    if (!L.wanted) return; L.tw += dt;
    if (L.spawned === 0 || (L.spawned === 1 && L.tw > 25) || (L.spawned === 2 && L.tw > 60)) { spawn(tx, tz); L.spawned++; }
    let nd = 1e9;
    for (const c of L.cars) { const dx = tx - c.x, dz = tz - c.z, d = Math.hypot(dx, dz); nd = Math.min(nd, d);
      const want = Math.atan2(-dz, dx); // h con frente (cos h, -sin h)
      let ph = c.h, chosen = want; const fv = [0, 0.5, -0.5, 1, -1, 1.6, -1.6, 2.4, -2.4];
      for (const o of fv) { const a = want + o, px = c.x + Math.cos(a) * 9, pz = c.z - Math.sin(a) * 9; if (!G.blocked(px, pz, 0) && !G.waterAt(px, pz)) { chosen = a; break; } }
      let dh = chosen - ph; dh -= Math.PI * 2 * Math.round(dh / (Math.PI * 2)); c.h += Math.max(-3.2 * dt, Math.min(3.2 * dt, dh));
      const vmax = 34 * 1.35 * 1.25, tgt = d < 14 ? Math.max(tv, 4) : Math.min(vmax, 10 + d * 0.9); c.v += (tgt - c.v) * Math.min(1, dt * 2);
      const nx = c.x + Math.cos(c.h) * c.v * dt, nz = c.z - Math.sin(c.h) * c.v * dt;
      if (G.blocked(nx, nz, 0) || G.waterAt(nx, nz)) { c.stuck += dt; c.v *= 0.5; if (c.stuck > 1.2) { c.h += 1.3; } if (c.stuck > 4) { c.x += Math.cos(want) * 30; c.z -= Math.sin(want) * 30; c.stuck = 0; } } else { c.x = nx; c.z = nz; c.stuck = Math.max(0, c.stuck - dt); }
      c.mesh.position.set(c.x, 0, c.z); c.mesh.rotation.y = c.h; const ph2 = Math.floor(L.tw * 4) % 2; c.bar.children[0].visible = ph2 === 0; c.bar.children[1].visible = ph2 === 1; }
    G.siren(Math.max(0, 1 - nd / 450));
    if (nd < 7) { L.bust += dt; if (L.bust > 1.4) { G.onBust(); return; } } else L.bust = Math.max(0, L.bust - dt);
    L.away = nd > 380 ? L.away + dt : 0; if (L.away > 12) L.clear('Lograste escapar de la policía');
  };
  return L;
}
