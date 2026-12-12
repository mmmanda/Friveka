// Escuelas y jardines: edificio en anillo (aulas + galería + patio central) o bloque con pasillo para los chicos
import { shell } from './shell.js';
import * as SG from './signs.js';
import { labelMat } from './core.js';

const CHAIRC = [0x2e6fd6, 0xd94f3a, 0xf2c230, 0x39a85a];
function desks(b, u0, v0, u1, v1, small = false) { // pupitres en grilla dentro de un aula (canónicas)
  const sx = small ? 1.1 : 1.45, sz = small ? 1.0 : 1.3; const nc = Math.max(1, Math.floor((u1 - u0 - 1.2) / sx)), nr = Math.max(1, Math.floor((v1 - v0 - 2.6) / sz));
  for (let i = 0; i < nc; i++) for (let j = 0; j < nr; j++) { const u = u0 + 0.8 + sx * (i + 0.5) + ((u1 - u0 - 1.2) - nc * sx) / 2, v = v0 + 2.2 + sz * (j + 0.5); const c = CHAIRC[(i + j) % 4];
    b.box(u - 0.5, v - 0.22, u + 0.5, v + 0.22, small ? 0.5 : 0.72, small ? 0.55 : 0.77, 0xc99a64); b.box(u - 0.45, v - 0.2, u + 0.45, v + 0.2, 0.25, small ? 0.5 : 0.72, 0x7e7f84); b.box(u - 0.2, v + 0.3, u + 0.2, v + 0.62, small ? 0.28 : 0.42, small ? 0.32 : 0.46, c); b.box(u - 0.2, v + 0.58, u + 0.2, v + 0.62, small ? 0.3 : 0.46, small ? 0.6 : 0.85, c); }
  b.solid(u0 + 1, v0 + 0.5, u0 + 2.6, v0 + 1.1, 0.25, 0.78, 0xa06c3a); // escritorio docente
}
function boardOn(b, uA, vA, uB, vB) { b.box(uA, vA, uB, vB, 1.0, 2.2, 0x2f5d46); }
function tree(b, u, v, h = 5) { b.solid(u - 0.25, v - 0.25, u + 0.25, v + 0.25, 0.25, h * 0.55, 0x6b4a2f); b.box(u - 1.6, v - 1.6, u + 1.6, v + 1.6, h * 0.5, h, 0x3f8a4a); b.box(u - 1.1, v - 1.1, u + 1.1, v + 1.1, h, h + 1.0, 0x4a9a54); }
function flagPole(b, u, v) { b.solid(u - 0.08, v - 0.08, u + 0.08, v + 0.08, 0.25, 9, 0xcfd2d6); b.box(u + 0.08, v - 0.03, u + 2.4, v + 0.03, 7.0, 8.6, 0x74acdf); b.box(u + 0.08, v - 0.035, u + 2.4, v + 0.035, 7.55, 8.05, 0xf4f4f4); }
function bench(b, u, v, w = 2) { b.box(u - w / 2, v - 0.25, u + w / 2, v + 0.25, 0.45, 0.5, 0x9a6a3a); b.box(u - w / 2, v - 0.2, u - w / 2 + 0.1, v - 0.15, 0.25, 0.45, 0x333333); b.box(u + w / 2 - 0.1, v - 0.2, u + w / 2, v - 0.15, 0.25, 0.45, 0x333333); }
const PAL = { escuela: { wall: 0xf0cc86, trim: 0x9a6a3a, acc: 0x1f6fb5 } };

// mapa (a,d) -> canónicas según el lado del anillo
function P(b, side, a, d) { return side === 'front' ? [a, d] : side === 'back' ? [a, b.D - d] : side === 'left' ? [d, a] : [b.W - d, a]; }

function band(b, side, a0, a1, cd, pitch, H, wallCol, lobby, small) {
  const n = Math.max(1, Math.round((a1 - a0) / pitch)), st = (a1 - a0) / n; const along = side === 'front' || side === 'back'; const sepC = side === 'front' ? cd : side === 'back' ? b.D - cd : side === 'left' ? cd : b.W - cd;
  const doors = []; const lobbyR = lobby || [1e9, -1e9];
  for (let k = 0; k < n; k++) { const ac = a0 + st * (k + 0.5); if (ac > lobbyR[0] && ac < lobbyR[1]) continue; doors.push([ac - 0.6, ac + 0.6, 0, 2.3, 'door']); }
  if (lobby) doors.push([lobbyR[0] + 2, lobbyR[1] - 2, 0, 2.8, 'door']);
  b.wall(along ? 'u' : 'v', sepC, a0, a1, H, 0.2, 0xe9e5dc, doors);
  for (let k = 0; k <= n; k++) { const a = a0 + st * k; if (a > lobbyR[0] + 0.1 && a < lobbyR[1] - 0.1) continue; const [u0, v0] = P(b, side, a, 0.3), [u1, v1] = P(b, side, a, cd); if (along) b.wall('v', a, Math.min(v0, v1), Math.max(v0, v1), H, 0.2, 0xe9e5dc); else b.wall('u', a, Math.min(u0, u1), Math.max(u0, u1), H, 0.2, 0xe9e5dc); }
  for (let k = 0; k < n; k++) { const ac = a0 + st * (k + 0.5); if (ac > lobbyR[0] && ac < lobbyR[1]) continue; const [ua, va] = P(b, side, a0 + st * k + 0.15, 0.3), [ub, vb] = P(b, side, a0 + st * (k + 1) - 0.15, cd - 0.1); const u0 = Math.min(ua, ub), u1 = Math.max(ua, ub), v0 = Math.min(va, vb), v1 = Math.max(va, vb);
    // contenido del aula con orientación canónica simple (filas hacia el lado largo)
    desks(b, u0, v0, u1, v1, small);
    const [bu0, bv0] = P(b, side, a0 + st * k + 0.3, 0.45), [bu1, bv1] = P(b, side, a0 + st * k + 0.3 + 0.1, cd - 0.5); boardOn(b, Math.min(bu0, bu1), Math.min(bv0, bv1), Math.max(bu0, bu1), Math.max(bv0, bv1)); }
}

export function escuela(b, s) {
  const W = b.W, D = b.D; const big = Math.min(W, D) > 150; const cd = 8, gd = 3.5, band_ = cd + gd, H = 4.2;
  const S = shell(b, { H, wall: s.key === 'escuela4' ? 0xe8dccb : 0xf0cc86, trim: 0x8a5a2e, floor: 'tile', noCeil: true, noRoof: true, parapet: 0, fascia: undefined, fpitch: 4.4, fwid: 2.6, fsill: 0.9, fhead: 2.6, sideWin: true, doorW: 3.2, doorU: W / 2, pitch: 4.4, awning: 0x1f6fb5 });
  // techos y cielorrasos por franja
  const strips = [[0, 0, W, band_], [0, D - band_, W, D], [0, band_, band_, D - band_], [W - band_, band_, W, D - band_]];
  for (const [a, c, d, e] of strips) { b.box(a, c, d, e, H, H + 0.35, 0xb8bbbe); b.flat(a, c, d, e, H, 'ceil', [1, 1, 1], { down: true }); }
  // patio
  b.flat(band_, band_, W - band_, D - band_, 0.26, 'pave', [1, 1, 1]);
  const small = false; const pitch = big ? 9.5 : 8.6; const lob = [W / 2 - 6, W / 2 + 6];
  band(b, 'front', 0.3, W - 0.3, cd, pitch, H, 0xe9e5dc, lob, small); band(b, 'back', 0.3, W - 0.3, cd, pitch, H, 0xe9e5dc, null, small);
  band(b, 'left', band_ - 0.3 + 0.3, D - band_ + 0.3 - 0.3, cd, pitch, H, 0xe9e5dc, null, small); band(b, 'right', band_, D - band_, cd, pitch, H, 0xe9e5dc, null, small);
  // columnas de la galería
  const colStep = 5; for (let a = band_; a < W - band_ + 0.1; a += colStep) { b.solid(a - 0.2, band_ - 0.2, a + 0.2, band_ + 0.2, 0.25, H, 0xe3dfd6); b.solid(a - 0.2, D - band_ - 0.2, a + 0.2, D - band_ + 0.2, 0.25, H, 0xe3dfd6); }
  for (let a = band_ + colStep; a < D - band_; a += colStep) { b.solid(band_ - 0.2, a - 0.2, band_ + 0.2, a + 0.2, 0.25, H, 0xe3dfd6); b.solid(W - band_ - 0.2, a - 0.2, W - band_ + 0.2, a + 0.2, 0.25, H, 0xe3dfd6); }
  // hall de entrada
  const lu0 = W / 2 - 6, lu1 = W / 2 + 6; b.solid(lu0 + 0.5, 5.8, lu0 + 3.5, 6.8, 0.25, 1.1, 0x7a5a3a); bench(b, lu1 - 2, 3, 2.4); bench(b, lu0 + 2, 3, 2.4);
  b.sign('in', S.iv0 + 0.02, W / 2 - 2.7, W / 2 + 2.7, 2.95, 4.15, 'esc:' + s.name, SG.textSign(s.name.replace(/"/g, ''), '#1f6fb5', '#fff', { w: 1024, h: 230, border: '#f2c230' }));
  // patio: cancha, árboles, mástil
  const pw = W - 2 * band_, pd = D - 2 * band_;
  if (pw > 30 && pd > 20) { const cw = Math.min(pw * 0.5, 40), cdp = Math.min(pd * 0.5, 22); b.flat(W / 2 - cw / 2, D / 2 - cdp / 2, W / 2 + cw / 2, D / 2 + cdp / 2, 0.3, 'court', [1, 1, 1]);
    b.box(W / 2 - cw / 2, D / 2 - 0.1, W / 2 + cw / 2, D / 2 + 0.1, 0.31, 0.32, 0xf2f2f2); for (const e of [-1, 1]) { const u = W / 2 + e * cw / 2; b.solid(u - 0.1, D / 2 - 0.1, u + 0.1, D / 2 + 0.1, 0.25, 3.0, 0xdddddd); b.box(u - 0.1 * e - 0.5, D / 2 - 0.9, u - 0.1 * e + 0.5, D / 2 + 0.9, 3.0, 3.1, 0xe8e8e8); } }
  flagPole(b, W / 2, band_ + 4);
  for (let k = 0; k < Math.min(20, Math.floor(pw / 18)); k++) { tree(b, band_ + 8 + k * 17, band_ + 3, 5); tree(b, band_ + 8 + k * 17, D - band_ - 3, 5); }
  for (let k = 0; k < 6; k++) bench(b, band_ + 12 + k * ((pw - 24) / 5), D - band_ - 8);
  // SUM / gimnasio en el patio de las escuelas grandes
  if (pw > 60 && pd > 50) { const gu0 = W / 2 - 18, gu1 = W / 2 + 18, gv0 = D - band_ - 26, gv1 = D - band_ - 4; b.solid(gu0, gv0, gu1, gv1, 0.25, 7, 0xd9d5cb); b.box(gu0 - 0.3, gv0 - 0.3, gu1 + 0.3, gv1 + 0.3, 7, 7.5, 0x888d94); b.wall('u', gv0 + 0.2, gu0 + 15, gu0 + 21, 7, 0.3, 0xd9d5cb, [[gu0 + 15.5, gu0 + 20.5, 0, 3.0, 'door']], { nocol: false }); b.sign('out', gv0 - 0.02, gu0 + 6, gu1 - 6, 4.4, 6, 'sum', SG.textSign('SUM · GIMNASIO', '#1f6fb5', '#fff', { w: 512, h: 128 })); }
  if (s.key === 'escuela4') { // capilla con cruz
    const cu = band_ + 6, cv = D / 2; b.solid(cu, cv - 6, cu + 12, cv + 6, 0.25, 6, 0xf0e8d8); b.box(cu - 0.3, cv - 6.3, cu + 12.3, cv + 6.3, 6, 6.4, 0x9a6a3a); b.box(cu + 5.8, cv - 0.15, cu + 6.2, cv + 0.15, 6.4, 9.0, 0xe9e0c8); b.box(cu + 4.8, cv - 0.15, cu + 7.2, cv + 0.15, 8.0, 8.4, 0xe9e0c8); b.sign('sideR', cu + 12.02, cv - 4, cv + 4, 1.0, 3.2, 'capilla', SG.textSign('CAPILLA SAN NICOLÁS', '#8a5a2e', '#fff', { w: 512, h: 128 })); }
  // cartel exterior
  const sw = Math.min(W - 4, 14); b.box((W - sw) / 2, -0.18, (W + sw) / 2, 0.3, H + 0.35, H + 0.35 + 2.4, 0x1f6fb5); b.sign('out', -0.2, (W - sw) / 2 + 0.3, (W + sw) / 2 - 0.3, H + 0.45, H + 0.35 + 2.3, 'escx:' + s.name, SG.textSign(s.name.replace(/"/g, ''), '#1f6fb5', '#fff', { w: 1024, h: 180, border: '#f2c230' }));
  b.lights(S.iu0 + 2, S.iv0 + 2, S.iu1 - 2, 8, H, 5, 3.5); b.lights(S.iu0 + 2, D - 8, S.iu1 - 2, D - S.iv0 - 2, H, 5, 3.5);
}

// ---------- jardín de infantes ----------
export function kinder(b, s) {
  const W = b.W, D = b.D, H = 3.6; const tiger = /tigre/i.test(s.name);
  const S = shell(b, { H, wall: tiger ? 0xf6d58a : 0xa9d6f2, trim: tiger ? 0xe8791f : 0x2e6fd6, floor: 'carpet', floorCol: tiger ? [2.6, 2.0, 1.3] : [1.9, 2.2, 2.6], fascia: { h: 1.4, col: tiger ? 0xe8791f : 0x2e6fd6 }, fpitch: 3.6, fwid: 2.4, fsill: 0.5, fhead: 2.4, doorW: 2.4, awning: tiger ? 0xe8791f : 0x2e6fd6, roof: 0xd8dde2 });
  const sw = Math.min(W - 2, 9); b.sign('out', -0.18, (W - sw) / 2, (W + sw) / 2, H + 0.5, H + 1.7, 'kg:' + s.name, SG.textSign(s.name.replace(/"/g, ''), tiger ? '#e8791f' : '#2e6fd6', '#fff', { w: 1024, h: 170 }));
  // mural del animal en el hall
  b.sign('in', S.iv0 + 0.02, W / 2 + 2.6, W / 2 + 7.8, 0.6, 3.2, 'kgm:' + tiger, SG.mural('kgm' + tiger, (g, w, h) => { g.fillStyle = tiger ? '#fbe6b0' : '#cfe8f8'; g.fillRect(0, 0, w, h); g.fillStyle = tiger ? '#e8791f' : '#2e6fd6'; g.beginPath(); g.arc(w / 2, h / 2 + 10, 90, 0, 7); g.fill(); g.beginPath(); g.arc(w / 2 - 70, h / 2 - 60, 32, 0, 7); g.arc(w / 2 + 70, h / 2 - 60, 32, 0, 7); g.fill(); g.fillStyle = '#fff'; g.beginPath(); g.arc(w / 2 - 30, h / 2, 14, 0, 7); g.arc(w / 2 + 30, h / 2, 14, 0, 7); g.fill(); g.fillStyle = '#111'; g.beginPath(); g.arc(w / 2 - 30, h / 2, 6, 0, 7); g.arc(w / 2 + 30, h / 2, 6, 0, 7); g.fill(); if (tiger) { g.fillStyle = '#111'; for (let i = 0; i < 4; i++) { g.fillRect(w / 2 - 80 + i * 50, h / 2 - 70, 10, 30); } } g.fillStyle = '#e63946'; g.fillRect(w / 2 - 20, h / 2 + 36, 40, 8); }, 512, 256));
  // salas en las esquinas + juego central
  const rw = Math.min(W * 0.38, 14), rd = Math.min(D * 0.34, 12);
  const rooms = [[S.iu0, S.iv1 - rd, S.iu0 + rw, S.iv1], [S.iu1 - rw, S.iv1 - rd, S.iu1, S.iv1], [S.iu0, 5, S.iu0 + rw * 0.8, 5 + rd * 0.8], [S.iu1 - rw * 0.8, 5, S.iu1, 5 + rd * 0.8]];
  const CS = [0xf06a4d, 0x4aa3df, 0xf2c230, 0x58b368];
  for (let k = 0; k < 4; k++) { const [u0, v0, u1, v1] = rooms[k]; const dv = k < 2 ? v0 : v1; b.wall('u', dv, u0, u1, 2.6, 0.15, 0xf6f1e4, [[(u0 + u1) / 2 - 0.7, (u0 + u1) / 2 + 0.7, 0, 2.0, 'door']]);
    const du = k % 2 ? u0 : u1; b.wall('v', du, Math.min(v0, v1), Math.max(v0, v1), 2.6, 0.15, 0xf6f1e4);
    for (let i = 0; i < 3; i++) for (let j = 0; j < 2; j++) { const u = (u0 + u1) / 2 - 3 + i * 3, v = (v0 + v1) / 2 + (j - 0.5) * 3 + (k < 2 ? 0.8 : -0.8); b.box(u - 0.5, v - 0.35, u + 0.5, v + 0.35, 0.3, 0.38, CS[(i + j + k) % 4]); for (const [cu, cv] of [[-0.5, 0], [0.5, 0]]) b.box(u + cu - 0.15, v - 0.5, u + cu + 0.15, v - 0.2, 0.0, 0.3, CS[(i + k) % 4]); } }
  // zona de juego: toboganes, cubos y pelotero
  const cu = W / 2, cv = D * 0.55; b.solid(cu - 2.2, cv - 1.6, cu + 0.6, cv + 1.6, 0.25, 0.7, 0xf2c230); b.box(cu - 2.2, cv - 1.6, cu - 1.6, cv + 1.6, 0.7, 1.6, 0xe63946); b.box(cu - 1.6, cv - 0.5, cu + 2.4, cv + 0.5, 0.8, 0.85, 0x4aa3df);
  for (let i = 0; i < 9; i++) b.box(cu + 2.5 + (i % 3) * 0.7, cv - 2 + Math.floor(i / 3) * 0.7, cu + 3.1 + (i % 3) * 0.7, cv - 1.4 + Math.floor(i / 3) * 0.7, 0.25, 0.85, CS[i % 4]);
  b.lights(S.iu0 + 1, S.iv0 + 1, S.iu1 - 1, S.iv1 - 1, H, 3.6, 3.4);
}
