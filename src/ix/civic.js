// Edificios cívicos: comunitario, biblioteca, salud, comisaría, kiosco municipal, CEF, Paseo Libertad, Paseo Rodríguez
import { shell } from './shell.js';
import * as SG from './signs.js';
import { labelMat } from './core.js';

const BOOK = [0xc0392b, 0x2e6fd6, 0xf2c230, 0x2c9e50, 0x8e44ad, 0xe8791f, 0xe9e1d0];
function sign(b, S, name, col, w = 12, hh = 2.4, o = {}) { const sw = Math.min(b.W - 3, w); b.box((b.W - sw) / 2, -0.18, (b.W + sw) / 2, 0.3, S.H + 0.35, S.H + 0.35 + hh, col === '#ffffff' ? 0xdddddd : parseInt(col.slice(1), 16)); b.sign('out', -0.2, (b.W - sw) / 2 + 0.3, (b.W + sw) / 2 - 0.3, S.H + 0.45, S.H + 0.35 + hh - 0.1, 'sg:' + name + col, SG.textSign(name, col, o.fg || '#fff', { w: 1024, h: Math.round(1024 * (hh - 0.1) / (sw - 0.6)), border: o.border })); }
function bookRows(b, u0, u1, v0, v1, step, h = 2.4) { for (let v = v0; v <= v1; v += step) b.shelfRow(u0, u1, v, 0.6, h, 0x7a5a3a, BOOK); }
function readTables(b, u0, v0, u1, v1) { for (let v = v0; v < v1; v += 3.2) for (let u = u0; u < u1 - 4; u += 6.4) { b.solid(u, v - 0.6, u + 4.2, v + 0.6, 0.25, 0.8, 0xc99a64); for (let k = 0; k < 4; k++) { b.chair(u + 0.5 + k * 1.0, v - 1.05, 0x2f5d8a); b.chair(u + 0.5 + k * 1.0, v + 1.05, 0x2f5d8a); } } }
function cross(b, u, v, y, s = 1.2, col = 0xd23b34) { b.box(u - s * 0.15, v - 0.06, u + s * 0.15, v + 0.06, y - s / 2, y + s / 2, col); b.box(u - s / 2, v - 0.06, u + s / 2, v + 0.06, y - s * 0.15, y + s * 0.15, col); }
const ps = (c, h) => c; // alias

// ---------- Biblioteca ----------
export function biblioteca(b, s) {
  const W = b.W, D = b.D, H = 6.2; const S = shell(b, { H, wall: 0xe4d9c7, trim: 0x6a4a2c, floor: 'wood', fascia: { h: 2.4, col: 0x6a4a2c }, fpitch: 7, fwid: 5, fsill: 0.3, fhead: 4.2, doorW: 3.0, awning: 0x6a4a2c });
  sign(b, S, 'BIBLIOTECA PÚBLICA Y ESCOLAR · SECTOR 1', '#6a4a2c', 18, 2.2, { border: '#e6c66a' });
  b.solid(4, 4, 12, 5.2, 0.25, 1.1, 0x6a4a2c); b.box(4, 3.8, 12, 4, 1.1, 1.15, 0xe7d8b8); // mostrador de préstamos
  readTables(b, 6, 14, W - 4, 40); bookRows(b, 4, W / 2 - 5, 48, D - 8, 4.2); bookRows(b, W / 2 + 5, W - 4, 48, D - 8, 4.2);
  b.shelfRow(0.6, W - 0.6, D - 0.9, 0.6, 3.2, 0x6a4a2c, BOOK);
  // rincón infantil
  b.flat(W - 24, 4, W - 2, 22, 0.27, 'carpet', [1.4, 1.1, 0.9]); for (let k = 0; k < 6; k++) b.solid(W - 22 + k * 3.4, 18, W - 20 + k * 3.4, 18.5, 0.27, 1.0, [0xf2c230, 0xe63946, 0x4aa3df][k % 3]);
  for (let k = 0; k < 8; k++) b.box(W - 22 + (k % 4) * 4.6, 7 + Math.floor(k / 4) * 4.2, W - 20 + (k % 4) * 4.6, 9 + Math.floor(k / 4) * 4.2, 0.27, 0.5, [0xf06a4d, 0x4aa3df, 0x58b368, 0xf2c230][k % 4]);
  for (let k = 0; k < 8; k++) { b.solid(W - 38 + k * 2.6, 4, W - 36 + k * 2.6, 5, 0.25, 0.78, 0x4a4d54); b.box(W - 37.8 + k * 2.6, 4.2, W - 37 + k * 2.6, 4.6, 0.78, 1.15, 0x222428); } // computadoras
  b.lights(S.iu0 + 2, S.iv0 + 2, S.iu1 - 2, S.iv1 - 2, H, 6, 5);
  for (let k = 0; k < 4; k++) b.box(W * (0.15 + k * 0.22), D * 0.4, W * (0.15 + k * 0.22) + 6, D * 0.4 + 14, H - 0.05, H, 0xbfe0ff); // claraboyas
}

// ---------- Centro comunitario ----------
export function comunitario(b, s) {
  const W = b.W, D = b.D, H = 6.5; const S = shell(b, { H, wall: 0xd7e6cf, trim: 0x3f7a4a, floor: 'tile', fascia: { h: 2.2, col: 0x3f7a4a }, fpitch: 7, fwid: 4.5, fsill: 0.8, fhead: 3.6, doorW: 3.2, awning: 0x3f7a4a });
  sign(b, S, 'CENTRO COMUNITARIO · SECTOR 1', '#3f7a4a', 16, 2.2, { border: '#f2e3a0' });
  b.solid(6, 3, 16, 4.1, 0.25, 1.1, 0x7a5a3a); // recepción
  const hw0 = W * 0.2, hw1 = W * 0.8, hv0 = 14, hv1 = D - 12;
  b.flat(hw0, hv0, hw1, hv1, 0.27, 'wood', [1, 1, 1]);
  for (let v = hv0 + 6; v < hv1 - 14; v += 2) for (let u = hw0 + 4; u < hw1 - 4; u += 1.6) { if (((u * 7 + v * 3) | 0) % 5 === 0) continue; b.box(u - 0.2, v - 0.2, u + 0.2, v + 0.2, 0.27, 0.5, 0x4a6fa5); b.box(u - 0.2, v + 0.15, u + 0.2, v + 0.2, 0.5, 0.9, 0x4a6fa5); }
  b.solid(hw0 + 2, hv1 - 9, hw1 - 2, hv1 - 1, 0.25, 1.2, 0x4a2f1a); b.box(hw0 + 2, hv1 - 9, hw1 - 2, hv1 - 8.6, 1.2, 4.6, 0x8a2332); // escenario + telón
  // talleres a los lados
  for (let side = 0; side < 2; side++) for (let k = 0; k < 4; k++) { const u0 = side ? hw1 + 2 : 2, u1 = side ? W - 2 : hw0 - 2, v0 = 12 + k * 16, v1 = v0 + 14; b.wall('u', v0, u0, u1, 3.2, 0.18, 0xf2ecde, [[(u0 + u1) / 2 - 0.7, (u0 + u1) / 2 + 0.7, 0, 2.3, 'door']]); b.solid((u0 + u1) / 2 - 3, v0 + 4, (u0 + u1) / 2 + 3, v0 + 6, 0.25, 0.8, 0xc99a64); for (let q = 0; q < 6; q++) b.chair((u0 + u1) / 2 - 2.5 + q, v0 + 3.4, 0x4a6fa5); }
  b.solid(W - 24, 4, W - 8, 10, 0.25, 1.0, 0xb9bec4); // comedor / cocina
  b.lights(S.iu0 + 2, S.iv0 + 2, S.iu1 - 2, S.iv1 - 2, H, 6, 5);
}

// ---------- Centro de salud ----------
export function salud(b, s) {
  const W = b.W, D = b.D, H = 4.4; const S = shell(b, { H, wall: 0xf7f9fb, trim: 0x2a7bb8, floor: 'tile', floorCol: [0.95, 1, 1], fascia: { h: 2.2, col: 0x2a7bb8 }, fpitch: 8, fwid: 5, fsill: 0.8, fhead: 3.2, doorW: 4.0, doors: [W * 0.5], awning: 0x2a7bb8 });
  sign(b, S, 'CENTRO DE SALUD · SECTOR 1', '#2a7bb8', 18, 2.2, { border: '#fff' }); cross(b, W / 2 - 11, -0.25, H + 1.4, 2.0, 0xe63946);
  // recepción y sala de espera
  b.solid(W / 2 - 6, 6, W / 2 + 6, 7.2, 0.25, 1.1, 0xe9eef2);
  for (let k = 0; k < 5; k++) for (const side of [-1, 1]) { b.box(W / 2 + side * 16 - 3, 4 + k * 3, W / 2 + side * 16 + 3, 4.7 + k * 3, 0.45, 0.5, 0x2a7bb8); b.box(W / 2 + side * 16 - 3, 4.7 + k * 3, W / 2 + side * 16 + 3, 4.9 + k * 3, 0.5, 0.95, 0x2a7bb8); }
  // pasillo central a lo ancho y consultorios (atrás)
  const cv = 24; b.wall('u', cv, 1, W - 1, 3.4, 0.2, 0xeaf3f8, [[W / 2 - 3, W / 2 + 3, 0, 2.6, 'door']]);
  const n = Math.floor((W - 6) / 7); const st = (W - 6) / n;
  for (let k = 0; k < n; k++) { const u0 = 3 + st * k, u1 = u0 + st; b.wall('v', u0, cv, D - 0.3, 3.4, 0.15, 0xeaf3f8); b.wall('u', cv + 8, u0, u1, 3.4, 0.15, 0xeaf3f8, [[(u0 + u1) / 2 - 0.6, (u0 + u1) / 2 + 0.6, 0, 2.2, 'door']]);
    const uc = (u0 + u1) / 2; b.solid(uc - 1, cv + 10.5, uc + 1, cv + 13, 0.25, 0.7, 0xeef0f2); b.box(uc - 1, cv + 10.5, uc + 1, cv + 11.2, 0.7, 0.8, 0x4aa3df); b.solid(uc - 1.4, cv + 14.8, uc + 0.6, cv + 15.8, 0.25, 0.78, 0xb9a07a); b.chair(uc - 0.4, cv + 16.4, 0x4a4d54); b.solid(u1 - 0.9, cv + 9.0, u1 - 0.2, cv + 11.4, 0.25, 1.8, 0xdfe6ea);
    if (k % 2 === 0) { const c2 = cv + 8; } }
  // sala de emergencias (ala izquierda) y farmacia (ala derecha)
  b.solid(3, 8, 20, 9, 0.25, 1.0, 0xe9eef2); for (let k = 0; k < 4; k++) { b.solid(5 + k * 3.6, 12, 7.2 + k * 3.6, 16, 0.25, 0.75, 0xeef0f2); b.box(5 + k * 3.6, 12, 7.2 + k * 3.6, 13, 0.75, 0.85, 0xe63946); }
  b.solid(W - 24, 8, W - 6, 9.2, 0.25, 1.1, 0x58b368); b.sign('out', 10.0, W - 22, W - 8, 2.0, 3.2, 'farm', SG.textSign('FARMACIA', '#58b368', '#fff', { w: 512, h: 128 })); b.shelfRow(W - 22, W - 8, 15, 0.6, 2.2, 0xd6dce2, [0xf2f2f2, 0x58b368, 0x4aa3df, 0xe63946]);
  b.lights(S.iu0 + 2, S.iv0 + 2, S.iu1 - 2, S.iv1 - 2, H, 5, 4);
}

// ---------- Comisaría ----------
export function comisaria(b, s) {
  const W = b.W, D = b.D, H = 4.6; const S = shell(b, { H, wall: 0xdfe6ee, trim: 0x1c3f94, floor: 'tile', fascia: { h: 2.2, col: 0x1c3f94 }, fpitch: 8, fwid: 3.4, fsill: 1.0, fhead: 2.8, doorW: 3.2, awning: 0x1c3f94 });
  sign(b, S, 'POLICÍA DE FRIVEKA · COMISARÍA SECTOR 1', '#1c3f94', 20, 2.2, { border: '#f2c230' });
  b.solid(W / 2 - 6, 8, W / 2 + 6, 9.2, 0.25, 1.1, 0x2b3a5a); for (let k = 0; k < 4; k++) b.box(W / 2 - 14 + k * 2.6, 3.5, W / 2 - 12 + k * 2.6, 4.1, 0.45, 0.5, 0x7a808a);
  b.sign('in', S.iv0 + 0.02, W / 2 + 3, W / 2 + 7.5, 0.8, 3.8, 'badge', SG.mural('badge', (g, w, h) => { g.fillStyle = '#e9edf3'; g.fillRect(0, 0, w, h); g.fillStyle = '#1c3f94'; g.beginPath(); g.arc(w / 2, h / 2, 100, 0, 7); g.fill(); g.fillStyle = '#f2c230'; g.beginPath(); g.moveTo(w / 2, h / 2 - 80); for (let i = 1; i < 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, r = i % 2 ? 36 : 80; g.lineTo(w / 2 + Math.cos(a) * r, h / 2 + Math.sin(a) * r); } g.closePath(); g.fill(); }, 256, 256));
  // oficinas (izquierda) y calabozos (derecha)
  const cv = 14; b.wall('u', cv, 1, W - 1, 3.4, 0.2, 0xe6ebf2, [[W / 2 - 1.5, W / 2 + 1.5, 0, 2.6, 'door']]);
  for (let k = 0; k < 4; k++) { const u0 = 2 + k * 13, u1 = u0 + 12; b.wall('u', cv + 12, u0, u1, 3.4, 0.15, 0xe6ebf2, [[u0 + 5, u0 + 6.2, 0, 2.2, 'door']]); b.wall('v', u0, cv, cv + 12, 3.4, 0.15, 0xe6ebf2); b.solid(u0 + 3, cv + 3, u0 + 6, cv + 4.2, 0.25, 0.78, 0x8a6a45); b.chair(u0 + 4.5, cv + 5, 0x1c3f94); }
  for (let k = 0; k < 4; k++) { const u0 = W - 36 + k * 8, v0 = D - 22; b.wall('u', v0, u0, u0 + 7.8, 3.2, 0.1, 0x555a62, [], {}); for (let q = 0; q < 8; q++) b.solid(u0 + q * 1.0, v0 - 0.05, u0 + q * 1.0 + 0.08, v0 + 0.05, 0.25, 2.8, 0x2b2d31); b.wall('v', u0, v0, D - 0.3, 3.2, 0.15, 0xc9ced6); b.box(u0 + 1, D - 3, u0 + 3.4, D - 0.5, 0.25, 0.7, 0x6a6f78); }
  b.wall('v', W - 36, D - 22, D - 0.3, 3.2, 0.15, 0xc9ced6);
  // cochera de patrullas (fondo izquierdo)
  b.flat(1, D - 24, 36, D - 0.4, 0.27, 'tileDark', [1, 1, 1]); for (let k = 0; k < 2; k++) { const u = 8 + k * 14; b.box(u - 1.1, D - 14, u + 1.1, D - 8.6, 0.3, 1.0, 0xf4f4f6); b.box(u - 1.0, D - 13, u + 1.0, D - 10, 1.0, 1.6, 0x222428); b.box(u - 0.5, D - 11.8, u + 0.5, D - 11.2, 1.6, 1.72, 0x2e6fd6); b.solid(u - 1.2, D - 14.2, u + 1.2, D - 8.4, 0.25, 1.7, 0xf4f4f6); }
  b.lights(S.iu0 + 2, S.iv0 + 2, S.iu1 - 2, S.iv1 - 2, H, 5, 4);
}

// ---------- Kiosco municipal ----------
export function kioscoMun(b, s) {
  const W = b.W, D = b.D, H = 3.8; const S = shell(b, { H, wall: 0xdbe7f5, trim: 0x1f5fa8, floor: 'tile', fascia: { h: 1.6, col: 0x1f5fa8 }, fpitch: 4, fwid: 3, fsill: 0.3, fhead: 2.8, doorW: 2.4, awning: 0x1f5fa8 });
  sign(b, S, 'KIOSCO MUNICIPAL Nº 1', '#1f5fa8', 12, 1.5, { border: '#fff' });
  b.solid(4, 3, 13, 4.1, 0.25, 1.05, 0x38598a); for (let r = 0; r < 3; r++) b.shelfRow(4, W - 4, 9 + r * 4.5, 0.55, 1.8, 0xdde3ea, [0xe8412f, 0xf2c230, 0x2e6fd6, 0x39a85a, 0xf5f0e2]);
  b.shelfRow(1, W - 1, D - 1, 0.55, 2.2, 0xdde3ea, [0xe8412f, 0xf2c230, 0x2e6fd6, 0x39a85a]); b.lights(S.iu0 + 1, S.iv0 + 1, S.iu1 - 1, S.iv1 - 1, H, 3.6, 3.4);
}

// ---------- CEF Municipal (techado, una sola entrada) ----------
export function cef(b, s) {
  const W = b.W, D = b.D, H = 14; const S = shell(b, { H, wall: 0xcfd6dd, trim: 0x2b3a5a, floor: 'court', floorCol: [1, 1, 1], fascia: { h: 3.5, col: 0x2b3a5a }, frontWin: false, sideWin: false, doorW: 6, doors: [W / 2], awning: 0x2b3a5a, roof: 0x9aa0a8 });
  sign(b, S, 'CEF MUNICIPAL Nº 1', '#2b3a5a', 30, 3.4, { border: '#f2c230' });
  // hall de entrada con boletería y vestuarios; luego una sola nave techada
  const lv = 24; b.wall('u', lv, 1, W - 1, 8, 0.4, 0xd9dde2, [[W / 2 - 6, W / 2 + 6, 0, 4.2, 'door']]);
  b.flat(0.3, 0.3, W - 0.3, lv, 0.27, 'tile', [1, 1, 1]); b.solid(W / 2 - 14, 8, W / 2 - 6, 9.2, 0.25, 1.1, 0x2b3a5a);
  for (const side of [0, 1]) { const u0 = side ? W - 36 : 1, u1 = u0 + 35; b.wall('v', side ? u0 : u1, 1, lv - 1, 3.4, 0.2, 0xe9edf0); for (let k = 0; k < 5; k++) { b.solid(u0 + 2 + k * 5.5, 2, u0 + 3.6 + k * 5.5, 5, 0.25, 2.0, 0x4a6fa5); b.box(u0 + 2.2 + k * 5.5, 5.2, u0 + 3.4 + k * 5.5, 5.4, 0.3, 0.5, 0xc99a64); } b.sign(side ? 'sideR' : 'sideL', side ? u0 + 0.12 : u1 - 0.12, 8, 16, 2.0, 3.0, 'vest' + side, SG.textSign('VESTUARIOS', '#2b3a5a', '#fff', { w: 512, h: 128 })); }
  // canchas: baloncesto/futsal con líneas, aros y tribunas
  const cv0 = lv + 6, cv1 = D - 6; const lines = 0xf2f2f2;
  const nCourts = W > 200 ? 2 : 1; const cw = (W - 80) / nCourts;
  for (let k = 0; k < nCourts; k++) { const u0 = 40 + k * cw + 4, u1 = 40 + (k + 1) * cw - 4; const cvm = (cv0 + cv1) / 2; const dep = Math.min(cv1 - cv0 - 10, 70);
    b.box(u0, cvm - dep / 2, u1, cvm - dep / 2 + 0.2, 0.27, 0.29, lines); b.box(u0, cvm + dep / 2 - 0.2, u1, cvm + dep / 2, 0.27, 0.29, lines); b.box(u0, cvm - dep / 2, u0 + 0.2, cvm + dep / 2, 0.27, 0.29, lines); b.box(u1 - 0.2, cvm - dep / 2, u1, cvm + dep / 2, 0.27, 0.29, lines); b.box(u0, cvm - 0.1, u1, cvm + 0.1, 0.27, 0.29, lines);
    for (const e of [0, 1]) { const vv = e ? cvm + dep / 2 : cvm - dep / 2; b.solid((u0 + u1) / 2 - 0.1, vv - 0.1 + (e ? 1.5 : -1.5), (u0 + u1) / 2 + 0.1, vv + 0.1 + (e ? 1.5 : -1.5), 0.25, 3.6, 0xdddddd); b.box((u0 + u1) / 2 - 1, vv - 0.1 + (e ? 1.4 : -1.4), (u0 + u1) / 2 + 1, vv + 0.1 + (e ? 1.4 : -1.4), 3.0, 4.0, 0xf2f2f2); } }
  // tribunas escalonadas a lo largo de ambas paredes
  for (const side of [0, 1]) for (let step = 0; step < 6; step++) { const u0 = side ? W - 2 - (step + 1) * 1.1 : 1 + step * 1.1; const u1 = side ? W - 2 - step * 1.1 : 1 + (step + 1) * 1.1; b.solid(side ? u0 : u0, cv0 + 4, side ? u1 : u1, cv1 - 4, 0.25, 0.45 + step * 0.45, step % 2 ? 0xc9ced6 : 0x2b3a5a); }
  // gimnasio con aparatos al fondo
  for (let k = 0; k < 10; k++) { const u = 8 + k * 3, v = D - 8; b.solid(u - 0.5, v - 1, u + 0.5, v + 1, 0.25, 1.1, 0x4a4d54); b.box(u - 0.4, v - 0.8, u + 0.4, v + 0.8, 1.1, 1.3, 0xe63946); }
  for (let k = 0; k < 6; k++) b.box(W - 60 + k * 1.6, D - 6, W - 59 + k * 1.6, D - 5, 0.27, 0.6, 0x333333);
  // claraboyas y luces
  for (let k = 0; k < Math.floor(W / 20); k++) b.box(8 + k * 20, cv0, 14 + k * 20, cv1, H - 0.03, H, 0xd9f0ff);
  b.lights(S.iu0 + 4, lv + 2, S.iu1 - 4, S.iv1 - 2, H, 12, 10, 2);
}

// ---------- Paseo Libertad: atrio techado entre los locales ----------
export function paseo(b, s) {
  const x0 = b.x0, z0 = b.z0; const U = (z) => z - z0, V = (x) => x - x0; // puerta 'W': z=z0+u, x=x0+v
  const ax0 = 626, ax1 = 693, az0 = 2262, az1 = 2470, H = 9.5;
  const u0 = U(az0), u1 = U(az1), v0 = V(ax0), v1 = V(ax1);
  b.flat(u0, v0, u1, v1, 0.25, 'tile', [1.02, 1, 0.96]); b.flat(u0, v0, u1, v1, H, 'ceil', [1, 1, 1], { down: true });
  b.box(u0, v0, u1, v1, H, H + 0.4, 0xc8cbd0);
  // claraboyas alargadas
  for (let u = u0 + 8; u < u1 - 10; u += 16) b.box(u, v0 + 14, u + 8, v1 - 14, H - 0.04, H, 0xcfeaff);
  // extremos: muros de vidrio con puerta (acceso norte y entrada principal sur)
  for (const [uu, big] of [[u0, false], [u1, true]]) { b.wall('v', uu, v0, v1, H, 0.3, 0xdadde2, [[(v0 + v1) / 2 - 4, (v0 + v1) / 2 + 4, 0, 4, 'door'], [v0 + 4, (v0 + v1) / 2 - 7, 0.4, 5.5, 'glass'], [(v0 + v1) / 2 + 7, v1 - 4, 0.4, 5.5, 'glass']]); }
  // marquesina roja con el cartel grande (ref.) sobre la entrada sur, mirando al sur
  const eU = U(2470); b.box(eU - 0.3, V(634), eU + 7.2, V(686), 4.4, 5.6, 0x8c1a1f); b.box(eU + 6.6, V(634), eU + 7.2, V(686), 5.6, 10.0, 0x8c1a1f);
  b.sign('sideR', eU + 7.22, V(636), V(684), 5.7, 9.9, 'paseoSign', SG.paseo()); b.solid(eU + 6.6, V(634), eU + 7.2, V(635), 0.25, 4.4, 0xd8d2c4); b.solid(eU + 6.6, V(685), eU + 7.2, V(686), 0.25, 4.4, 0xd8d2c4);
  // mobiliario: fuente central, bancos, canteros, mesas de patio de comidas
  const cu = (u0 + u1) / 2, cv = (v0 + v1) / 2; b.solid(cu - 4, cv - 4, cu + 4, cv + 4, 0.25, 0.9, 0xc9c3b6); b.flat(cu - 3.4, cv - 3.4, cu + 3.4, cv + 3.4, 0.95, 'tile', [0.4, 0.7, 1.1]); b.solid(cu - 0.4, cv - 0.4, cu + 0.4, cv + 0.4, 0.95, 3.2, 0xd8d2c4);
  for (let u = u0 + 12; u < u1 - 8; u += 18) { b.solid(u, v1 - 3.4, u + 3, v1 - 0.4, 0.25, 0.7, 0x6a4a2c); b.box(u + 0.2, v1 - 3.2, u + 2.8, v1 - 0.6, 0.7, 2.4, 0x3f8a52); b.box(u, v1 - 3.4 - 1.0, u + 2.2, v1 - 3.4 - 0.5, 0.45, 0.5, 0x9a6a3a); }
  for (let u = u0 + 10; u < u1 - 10; u += 7.2) for (let v = v0 + 3; v < v0 + 12; v += 3.6) { b.table(u, v, 1.0, 0.9, 0.75, 0xe9e5dc, 0x303236, 4, 0xd3202b); }
  b.lights(u0 + 4, v0 + 3, u1 - 4, v1 - 3, H, 8, 6, 1.8);
  // Centro de atención (lado este, entre Carrefour y McKio)
  const eu0 = U(2372), eu1 = U(2434), ev0 = V(693), ev1 = V(762);
  b.flat(eu0, ev0, eu1, ev1, 0.25, 'tile', [1, 1, 1]); b.flat(eu0, ev0, eu1, ev1, 4.2, 'ceil', [1, 1, 1], { down: true }); b.box(eu0, ev0, eu1, ev1, 4.2, 4.6, 0xb8bbbe);
  b.wall('u', eu0 + 0.15, ev0, ev1, 4.2, 0.3, 0xe6e2da); b.wall('u', eu1 - 0.15, ev0, ev1, 4.2, 0.3, 0xe6e2da); b.wall('v', ev1 - 0.15, eu0, eu1, 4.2, 0.3, 0xe6e2da);
  b.wall('v', ev0 + 0.15, eu0, eu1, 4.2, 0.3, 0xe6e2da, [[(eu0 + eu1) / 2 - 1.6, (eu0 + eu1) / 2 + 1.6, 0, 2.7, 'door'], [eu0 + 2, (eu0 + eu1) / 2 - 3, 0.8, 3.0, 'glass'], [(eu0 + eu1) / 2 + 3, eu1 - 2, 0.8, 3.0, 'glass']]);
  b.sign('sideL', ev0 - 0.1, (eu0 + eu1) / 2 - 5, (eu0 + eu1) / 2 + 5, 4.6, 5.8, 'catn', SG.textSign('CENTRO DE ATENCIÓN · PASEO LIBERTAD', '#8c1a1f', '#fff', { w: 1024, h: 120 }));
  b.solid(eu0 + 4, ev0 + 6, eu1 - 4, ev0 + 7.2, 0.25, 1.1, 0x6a4a2c); for (let k = 0; k < 4; k++) b.chair((eu0 + eu1) / 2 - 3 + k * 2, ev0 + 3.5, 0x4a6fa5);
  b.lights(eu0 + 2, ev0 + 2, eu1 - 2, ev1 - 2, 4.2, 4, 3.5);
}

// ---------- Almacén y Paseo Rodríguez (galería con locales) ----------
export function rodriguez(b, s) {
  const W = b.W, D = b.D, H = 4.6; const du = s.doorU ?? W / 2;
  const S = shell(b, { H, wall: 0xe9dfc9, trim: 0x6a4a2c, floor: 'pave', fascia: { h: 1.8, col: 0x2f6b4f }, fpitch: 4, fwid: 2.6, fsill: 0.8, fhead: 2.6, doorW: 6, doorU: du, frontWin: true, awning: 0x2f6b4f });
  b.sign('out', -0.15, du - 6, du + 6, 5.0, 6.4, 'rod', SG.textSign('PASEO RODRÍGUEZ', '#2f6b4f', '#fff6d8', { w: 1024, h: 120, border: '#e6c66a' }));
  // galería peatonal que atraviesa el edificio y locales a los lados
  const g0 = du - 3, g1 = du + 3; const names = ['VERDULERÍA', 'ALMACÉN RODRÍGUEZ', 'LIBRERÍA', 'PANADERÍA', 'FERRETERÍA', 'PELUQUERÍA'];
  b.wall('v', g0, 0.3, D - 0.3, H, 0.2, 0xefe6d0, (() => { const o = []; for (let k = 0; k < 5; k++) o.push([4 + k * (D - 8) / 5 + 1.2, 4 + k * (D - 8) / 5 + 3.6, 0, 2.5, 'door']); return o; })());
  b.wall('v', g1, 0.3, D - 0.3, H, 0.2, 0xefe6d0, (() => { const o = []; for (let k = 0; k < 5; k++) o.push([4 + k * (D - 8) / 5 + 1.2, 4 + k * (D - 8) / 5 + 3.6, 0, 2.5, 'door']); return o; })());
  for (let k = 0; k < 5; k++) { const v = 4 + k * (D - 8) / 5; for (const [side, c] of [[0, g0], [1, g1]]) { const nm = names[(k + side * 3) % names.length]; b.sign(side ? 'sideL' : 'sideR', side ? g1 - 0.12 : g0 + 0.12, v, v + 4.8, 2.7, 3.5, 'rn' + nm, SG.textSign(nm, '#2f6b4f', '#fff6d8', { w: 512, h: 96 })); const ub = side ? g1 + 1 : 1; const ue = side ? W - 1 : g0 - 1; b.shelfRow(ub + 1, ue - 1, v + 2.4, 0.5, 1.8, 0xd9cdb4, [0xe8412f, 0xf2c230, 0x2e6fd6, 0x39a85a]); b.solid(side ? g1 + 0.4 : g0 - 1.6, v + 3.5, side ? g1 + 1.6 : g0 - 0.4, v + 4.4, 0.25, 1.0, 0x6a4a2c); } }
  b.lights(g0, S.iv0 + 1, g1, S.iv1 - 1, H, 2.6, 4.4); b.lights(1, S.iv0 + 1, g0 - 1, S.iv1 - 1, H, 4, 4); b.lights(g1 + 1, S.iv0 + 1, W - 1, S.iv1 - 1, H, 4, 4);
}
