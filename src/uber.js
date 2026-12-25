// Uber: un auto REAL del mapa (estacionado o circulando) sale de donde está, llega hasta vos por las calles y te lleva al destino
// respetando mano derecha, sentido de las calles, límites de velocidad, semáforos y obstáculos.
import * as THREE from 'three';
import { findRoute, loadRoads } from './route.js';
import { speedLimit, roadQuery } from './law.js';
import { LIGHTS, stOf } from './props.js';
const signTex = (() => { const c = document.createElement('canvas'); c.width = 128; c.height = 48; const g = c.getContext('2d'); g.fillStyle = '#fff'; g.fillRect(0, 0, 128, 48); g.fillStyle = '#000'; g.font = '800 34px system-ui,Arial'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('UBER', 64, 26); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; })();
export const fareFor = (len) => Math.round((1500 + 0.45 * len) / 50) * 50;
export function createUber(G) {
  const U = { state: 'idle', car: null, dest: null, fare: 0, taken: null, wait: 0, leaveT: 0 };
  let ghost = 0, R = null, cum = null, total = 0, s = 0, obstT = 0, obst = 99, stopWait = 0, lastReroute = 0;
  const setRoute = (r) => { R = r; cum = [0]; for (let i = 2; i < r.pts.length; i += 2) cum.push(cum[cum.length - 1] + Math.hypot(r.pts[i] - r.pts[i - 2], r.pts[i + 1] - r.pts[i - 1])); total = cum[cum.length - 1]; s = 0; };
  function at(d) { const p = R.pts; d = Math.max(0, Math.min(total, d)); let i = 0; while (i < cum.length - 2 && cum[i + 1] < d) i++; const seg = cum[i + 1] - cum[i] || 1, u = (d - cum[i]) / seg, dx = p[2 * i + 2] - p[2 * i], dz = p[2 * i + 3] - p[2 * i + 1], L = Math.hypot(dx, dz) || 1; return { x: p[2 * i] + dx * u, z: p[2 * i + 1] + dz * u, hx: dx / L, hz: dz / L }; }
  const status = (t) => { U.msg = t; G.status && G.status(t); };
  U.request = async (dest) => {
    if (U.state !== 'idle' || U.busy) { G.toast('🚖 Ya tenés un viaje en curso.'); return false; }
    U.busy = true; try { await loadRoads(); } finally { U.busy = false; } if (U.state !== 'idle') return false; const P = G.player;
    const est = findRoute(P.x, P.z, dest.x, dest.z, 'car'); if (!est) { G.toast('🚖 No hay ruta en auto hasta ese destino.'); return false; }
    const fare = fareFor(est.len); if (G.money() < fare) { G.toast(`💸 No te alcanza para el viaje (${G.fmt(fare)}).`); return false; }
    // buscar autos reales cerca y elegir el que llega más rápido
    const cand = []; for (const t of G.tiles.values()) { const cs = t.props && t.props.userData.cars; if (!cs) continue; for (const c of cs) { if (c.gone) continue; const d = Math.hypot(c.x - P.x, c.z - P.z); if (d < 1400 && d > 15) cand.push({ c, t, d }); } }
    cand.sort((a, b) => a.d - b.d); let best = null;
    for (const q of cand.slice(0, 14)) { const r = findRoute(q.c.x, q.c.z, P.x, P.z, 'car'); if (r && r.len < 3500 && (!best || r.len < best.r.len)) best = { ...q, r }; }
    if (!best) { G.toast('🚖 No hay conductores disponibles cerca.'); return false; }
    const c = best.c; best.t.props.userData.take(c);
    const mesh = G.makeCar(c.k, c.col); const sign = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.2, 0.9), new THREE.MeshBasicMaterial({ map: signTex })); sign.position.set(0, 1.78, 0); mesh.add(sign); G.scene.add(mesh);
    U.car = { x: c.x, z: c.z, h: c.h, k: c.k, mesh, v: 0, len: G.CAR_LEN[c.k], cond: 100, uber: true }; mesh.position.set(c.x, 0, c.z); mesh.rotation.y = c.h;
    U.dest = dest; U.fare = fare; U.state = 'pickup'; U.pickup = [P.x, P.z]; U.wait = 0; setRoute(best.r); stopWait = 0; lastReroute = 0;
    G.toast(`🚖 Tu Uber viene en camino (${Math.round(best.r.len)} m, ~${Math.max(1, Math.round(best.r.len / 8 / 60))} min). Esperalo sobre la vereda.`); return true; };
  U.cancel = (msg) => { if (U.state === 'idle') return; if (U.state === 'trip' && G.riding()) { G.toast('🚖 No podés cancelar en pleno viaje: pedile que frene y bajate.'); return; } finish(msg || '🚖 Viaje cancelado.'); };
  function finish(msg) { if (U.car) { G.scene.remove(U.car.mesh); } U.car = null; U.state = 'idle'; R = null; G.rideEnd && G.rideEnd(); if (msg) G.toast(msg); status(''); }
  U.canBoard = () => U.state === 'arrived' && Math.hypot(G.player.x - U.car.x, G.player.z - U.car.z) < 8;
  U.board = () => { const c = U.car; const r = findRoute(c.x, c.z, U.dest.x, U.dest.z, 'car'); if (!r) { G.toast('🚖 El conductor no encuentra ruta al destino.'); return false; } setRoute(r); U.state = 'trip'; G.toast(`🚖 Viaje a ${U.dest.n} iniciado. Tarifa ${G.fmt(U.fare)}.`); return true; };
  U.passengerExit = () => { // se baja antes de tiempo: paga lo recorrido
    if (U.state !== 'trip') return; const frac = Math.min(1, s / Math.max(1, total)); const pay = Math.min(G.money(), Math.max(500, Math.round(U.fare * frac / 50) * 50)); G.charge(pay); G.toast(`🚖 Te bajaste antes de llegar. Pagaste ${G.fmt(pay)}.`); U.state = 'leaving'; U.leaveT = 5; };
  function limitAt(x, z) { const q = roadQuery(G.tiles, G.T, x, z); return { q, lim: ((q && !q.park) ? speedLimit(q.cls, q.name) : 30) / 3.6 * 0.92 }; }
  U.update = (dt, t) => {
    if (U.state === 'idle') return; const c = U.car; if (!c) return;
    if (U.state === 'leaving') { U.leaveT -= dt; c.v = Math.max(0, c.v - 4 * dt); if (U.leaveT <= 0) finish(); return; }
    if (U.state === 'arrived') { U.wait += dt; if (U.wait > 300) finish('🚖 El conductor se cansó de esperar y se fue.'); return; }
    // pickup: si te movés mucho, recalcula
    if (U.state === 'pickup') { lastReroute += dt; if (lastReroute > 6 && Math.hypot(G.player.x - U.pickup[0], G.player.z - U.pickup[1]) > 60) { const r = findRoute(c.x, c.z, G.player.x, G.player.z, 'car'); if (r) { setRoute(r); U.pickup = [G.player.x, G.player.z]; } lastReroute = 0; } }
    const hd = at(s), { q, lim } = limitAt(c.x, c.z); let vmax = lim;
    const a2 = at(s + 22), dot = hd.hx * a2.hx + hd.hz * a2.hz; if (dot < 0.5) vmax = Math.min(vmax, 4.5); else if (dot < 0.9) vmax = Math.min(vmax, 7.5);
    const rem = total - s, stopAt = U.state === 'pickup' ? 6.5 : 4; vmax = Math.min(vmax, Math.sqrt(2 * 2.6 * Math.max(0, rem - stopAt)) + 0.3);
    // semáforos
    for (const arr of LIGHTS.values()) for (const h of arr) { const dx = h.x - c.x, dz = h.z - c.z; if (Math.abs(dx) > 48 || Math.abs(dz) > 48) continue; const ahead = dx * hd.hx + dz * hd.hz, lat = Math.abs(-dx * hd.hz + dz * hd.hx); if (ahead < 1.5 || ahead > 46 || lat > 11) continue; if (h.fx * hd.hx + h.fz * hd.hz > -0.6) continue;
      const st = stOf(t, h.off, h.group); if (st === 2) continue; if (st === 1 && ahead < 14) continue; vmax = Math.min(vmax, Math.sqrt(2 * 3.2 * Math.max(0, ahead - 4.5))); }
    // obstáculos (otros autos, peatones, el propio jugador)
    obstT -= dt; if (obstT <= 0) { obstT = 0.2; obst = 99; const chk = (x, z, w) => { const dx = x - c.x, dz = z - c.z, ah = dx * hd.hx + dz * hd.hz, lat = Math.abs(-dx * hd.hz + dz * hd.hx); if (ah > 0.5 && ah < 20 && lat < w) obst = Math.min(obst, ah); };
      for (const o of G.carsAround(c.x, c.z, 24)) if (o !== c && !(ghost > 0)) { const b = obst; chk(o.x, o.z, 1.7); if (obst < b) U.who = o.path ? 'mov' : 'parked'; } if (!G.riding()) chk(G.player.x, G.player.z, 2.2); for (const p of G.peopleAround ? G.peopleAround(c.x, c.z, 24) : []) chk(p.x, p.z, 2); }
    if (obst < 99) { vmax = Math.min(vmax, Math.sqrt(2 * 4 * Math.max(0, obst - 5.5))); }
    if (vmax < 0.3 && c.v < 0.3) stopWait += dt; else stopWait = 0; if (stopWait > 10) { ghost = 8; stopWait = 0; obstT = 0; }  ghost -= dt; // no quedarse trabado para siempre
    U.dbg = { vmax: +vmax.toFixed(2), obst: +obst.toFixed(1), rem: +rem.toFixed(1), lim: +lim.toFixed(1), s: +s.toFixed(1), total: +total.toFixed(1), who: U.who }; const dv = vmax - c.v; c.v += Math.max(-7 * dt, Math.min(2.4 * dt, dv)); if (c.v < 0) c.v = 0; s = Math.min(total, s + c.v * dt);
    const p = at(s), lane = q && q.ow === 0 && !q.park ? Math.min(2.4, (q.w || 7) / 4) : 0, rx = -p.hz, rz = p.hx; const tx = p.x + rx * lane, tz = p.z + rz * lane, k = 1 - Math.exp(-dt * 7);
    const ox = c.x, oz = c.z; c.x += (tx - c.x) * k; c.z += (tz - c.z) * k; const mvx = c.x - ox, mvz = c.z - oz; const th = (Math.hypot(mvx, mvz) > 0.002 ? Math.atan2(mvx, mvz) : Math.atan2(p.hx, p.hz)) - Math.PI / 2; let dh = th - c.h; dh -= Math.PI * 2 * Math.round(dh / (Math.PI * 2)); c.h += dh * Math.min(1, dt * 6);
    c.mesh.position.set(c.x, 0, c.z); c.mesh.rotation.y = c.h;
    status(U.state === 'pickup' ? `🚖 Tu Uber llega en ${Math.max(1, Math.round(rem / Math.max(5, c.v) / 60 * 10) / 10)} min` : `🚖 ${U.dest.n}: faltan ${rem < 1000 ? Math.round(rem / 10) * 10 + ' m' : (rem / 1000).toFixed(1) + ' km'}`);
    if (rem < stopAt + 1.5 && c.v < 0.4) { if (U.state === 'pickup') { U.state = 'arrived'; U.wait = 0; G.toast('🚖 ¡Tu Uber llegó! Acercate al auto y tocá «Subir».'); } else if (U.state === 'trip') { const pay = Math.min(G.money(), U.fare); G.charge(pay); G.toast(`🚖 Llegaste a ${U.dest.n}. Pagaste ${G.fmt(pay)}.`); U.state = 'leaving'; U.leaveT = 5; G.arrived && G.arrived(); } }
  };
  return U;
}
