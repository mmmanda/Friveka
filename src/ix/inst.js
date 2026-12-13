// Instituciones y servicios de la Capital: bomberos, hospital, teatro, universidad, reciclaje, vivero, capilla, palacio municipal, óptica
import { shell } from './shell.js';
import * as SG from './signs.js';

function sign(b, S, name, col, w = 12, hh = 2.4, o = {}) { const sw = Math.min(b.W - 3, w); b.box((b.W - sw) / 2, -0.18, (b.W + sw) / 2, 0.3, S.H + 0.35, S.H + 0.35 + hh, parseInt(col.slice(1), 16)); b.sign('out', -0.2, (b.W - sw) / 2 + 0.2, (b.W + sw) / 2 - 0.2, S.H + 0.45, S.H + 0.25 + hh, 'sg_' + name, SG.textSign(name, col, o.fg || '#ffffff', { w: 1024, h: Math.round(1024 * hh / sw) })); }
const NAME = (s) => ((s && s.name) || '').replace(/ Sector \d+$/, '');
const SEC = (s) => { const m = /Sector (\d+)/.exec((s && s.name) || ''); return m ? ' ' + m[1] : ''; };

export function bomberos(b, s) {
  const W = b.W, D = b.D, H = 6; const S = shell(b, { H, wall: 0xe8e2d8, trim: 0xb3191f, floor: 'tileDark', fascia: { h: 2.4, col: 0xb3191f }, frontWin: false, doorW: 6, doors: [W * 0.25, W * 0.75], awning: 0xb3191f });
  sign(b, S, 'BOMBEROS VOLUNTARIOS' + SEC(s), '#b3191f', 18, 2.2, { fg: '#ffffff' });
  for (let k = 0; k < 2; k++) { const u = W * (0.25 + 0.5 * k); b.box(u - 1.4, 6, u + 1.4, 16, 0.3, 1.4, 0xc0141c); b.box(u - 1.3, 7, u + 1.3, 11, 1.4, 2.6, 0xe9e9ec); b.box(u - 1.1, 11.2, u + 1.1, 15.5, 1.4, 2.2, 0xc0141c); b.box(u - 0.2, 8, u + 0.2, 15.6, 2.7, 3.0, 0xd8d8de); }
  b.wall('u', D - 14, 1, W - 1, 3.6, 0.2, 0xdfe3e8, [[W / 2 - 1.5, W / 2 + 1.5, 0, 2.6, 'door']]);
  for (let u = 3; u < W - 6; u += 6) { b.solid(u, D - 9, u + 3.4, D - 7.8, 0.25, 0.78, 0x8a6a45); b.chair(u + 1.7, D - 6.6, 0x1c3f94); }
  b.solid(W - 9, D - 3, W - 2, D - 1.6, 0.25, 0.9, 0x7a808a); b.lights(S.iu0 + 2, S.iv0 + 2, S.iu1 - 2, S.iv1 - 2, H, 6, 5);
}
export function hospital(b, s) {
  const W = b.W, D = b.D, H = 5; const S = shell(b, { H, wall: 0xf1f4f6, trim: 0x1f8aa8, floor: 'tile', fascia: { h: 2.6, col: 0x1f8aa8 }, fpitch: 8, fwid: 3.4, fsill: 1.0, fhead: 2.8, doorW: 5, awning: 0x1f8aa8 });
  sign(b, S, 'HOSPITAL REGIONAL · GUARDIA 24 HS', '#1f8aa8', 24, 2.4, { fg: '#ffffff' });
  b.solid(W / 2 - 7, 7, W / 2 + 7, 8.4, 0.25, 1.1, 0xdfe7ee); for (let u = 4; u < W - 4; u += 3) b.chair(u, 13, 0x1f8aa8);
  const cv = 16; b.wall('u', cv, 1, W - 1, 3.4, 0.25, 0xe9eef2, [[W / 2 - 2, W / 2 + 2, 0, 2.6, 'door']]);
  const n = Math.max(3, Math.floor((W - 4) / 9)); for (let k = 0; k < n; k++) { const u0 = 2 + k * ((W - 4) / n), u1 = u0 + (W - 4) / n - 0.4; b.wall('v', u1, cv, D - 1, 3.4, 0.2, 0xe9eef2, [[cv + 4, cv + 5.4, 0, 2.3, 'door']]); b.box(u0 + 1, cv + 8, u0 + 3.2, cv + 11, 0.3, 0.9, 0xf8f8fa); b.box(u0 + 1, cv + 8, u0 + 3.2, cv + 8.4, 0.9, 1.5, 0x1f8aa8); }
  b.lights(S.iu0 + 2, S.iv0 + 2, S.iu1 - 2, S.iv1 - 2, H, 6, 5);
}
export function teatro(b, s) {
  const W = b.W, D = b.D, H = 11; const S = shell(b, { H, wall: 0xcfa24a, trim: 0x6b1a22, floor: 'carpet', floorCol: [0.5, 0.1, 0.14], fascia: { h: 3, col: 0x6b1a22 }, frontWin: false, doorW: 6, doors: [W / 2], awning: 0x6b1a22 });
  sign(b, S, 'TEATRO MUNICIPAL', '#6b1a22', 20, 2.6, { fg: '#f2c230' });
  const rows = Math.max(4, Math.min(14, Math.floor((D - 22) / 2.2)));
  for (let r = 0; r < rows; r++) { const v = 10 + r * 2.2; for (let u = 5; u < W - 5; u += 1.3) { if (Math.abs(u - W / 2) < 1.2) continue; b.box(u, v, u + 1.0, v + 0.9, 0.25, 0.8 + r * 0.05, 0x8f1a22); b.box(u, v + 0.8, u + 1.0, v + 1.0, 0.25, 1.4 + r * 0.05, 0x6b1219); } }
  b.solid(2, D - 9, W - 2, D - 1, 0.25, 1.3, 0x4a2c18); b.box(1, D - 1.2, W - 1, D - 0.4, 1.3, H - 1, 0x7a1620); b.box(W / 2 - 6, D - 1.1, W / 2 + 6, D - 0.5, 1.4, 5, 0xf6efe0);
  b.lights(S.iu0 + 2, S.iv0 + 2, S.iu1 - 2, S.iv1 - 2, H, 6, 5);
}
export function universidad(b, s) {
  const W = b.W, D = b.D, H = 6; const n = NAME(s); const S = shell(b, { H, wall: 0xe4dccb, trim: 0x2b4a7a, floor: 'tile', fascia: { h: 2.4, col: 0x2b4a7a }, fpitch: 8, fwid: 3.4, fsill: 1.0, fhead: 3, doorW: 5, awning: 0x2b4a7a });
  sign(b, S, n.replace('Universidad Nacional de Friveka', 'UNIVERSIDAD NACIONAL').toUpperCase(), '#2b4a7a', 22, 2.4, { fg: '#ffffff' });
  b.solid(W / 2 - 6, 6, W / 2 + 6, 7.2, 0.25, 1.1, 0x5b3d22); const cv = 14; b.wall('u', cv, 1, W - 1, 4, 0.25, 0xe2dbc9, [[W / 2 - 2, W / 2 + 2, 0, 2.8, 'door']]);
  const k = Math.max(2, Math.floor((W - 4) / 14)); for (let q = 0; q < k; q++) { const u0 = 2 + q * ((W - 4) / k), u1 = u0 + (W - 4) / k - 0.4; b.wall('v', u1, cv, D - 1, 4, 0.2, 0xe2dbc9, [[cv + 3, cv + 4.6, 0, 2.4, 'door']]); b.box(u0 + 1, D - 1.2, u1 - 1, D - 0.5, 1, 2.8, 0x1d3a2a); for (let r = 0; r < 3; r++) for (let u = u0 + 2; u < u1 - 2; u += 2.2) b.solid(u, cv + 6 + r * 3.2, u + 1.6, cv + 7.1 + r * 3.2, 0.25, 0.78, 0xc99a64); }
  b.lights(S.iu0 + 2, S.iv0 + 2, S.iu1 - 2, S.iv1 - 2, H, 6, 5);
}
export function reciclaje(b, s) {
  const W = b.W, D = b.D, H = 8; const S = shell(b, { H, wall: 0xb8c4b0, trim: 0x2b7a3a, floor: 'tileDark', fascia: { h: 2.2, col: 0x2b7a3a }, frontWin: false, doorW: 8, doors: [W / 2], awning: 0x2b7a3a });
  sign(b, S, NAME(s).toUpperCase(), '#2b7a3a', 20, 2.2, { fg: '#ffffff' });
  const C = [0x2e6fd6, 0x39a85a, 0xf2c230, 0x8a8f96, 0xe8412f];
  for (let r = 0; r < 3; r++) for (let k = 0; k < 5; k++) { const u = 4 + k * ((W - 8) / 5), v = 6 + r * 7; b.box(u, v, u + 2.6, v + 1.8, 0.25, 1.4, C[k]); b.box(u - 0.1, v - 0.1, u + 2.7, v + 1.9, 1.4, 1.55, 0x333333); }
  b.solid(W - 14, D - 10, W - 2, D - 2, 0.25, 3.4, 0x7a6a50); b.lights(S.iu0 + 2, S.iv0 + 2, S.iu1 - 2, S.iv1 - 2, H, 7, 6);
}
export function vivero(b, s) {
  const W = b.W, D = b.D, H = 5; const S = shell(b, { H, wall: 0xdfeadb, trim: 0x2b7a3a, floor: 'tile', fascia: { h: 2, col: 0x2b7a3a }, fpitch: 4, fwid: 3, fsill: 0.3, fhead: 2.8, doorW: 4, awning: 0x2b7a3a });
  sign(b, S, 'VIVERO MUNICIPAL', '#2b7a3a', 14, 1.8, { fg: '#ffffff' });
  for (let r = 0; r < 4; r++) for (let u = 3; u < W - 5; u += 5) { b.solid(u, 5 + r * 5, u + 3.6, 6.2 + r * 5, 0.25, 0.8, 0x7a5a3a); for (let q = 0; q < 3; q++) { b.box(u + 0.3 + q * 1.1, 5.3 + r * 5, u + 1.1 + q * 1.1, 6 + r * 5, 0.8, 1.2, 0xb5643a); b.box(u + 0.2 + q * 1.1, 5.2 + r * 5, u + 1.2 + q * 1.1, 6.1 + r * 5, 1.2, 1.9, 0x2e9a46); } }
  b.lights(S.iu0 + 2, S.iv0 + 2, S.iu1 - 2, S.iv1 - 2, H, 4.6, 4.4);
}
export function capilla(b, s) {
  const W = b.W, D = b.D, H = 7; const S = shell(b, { H, wall: 0xeee6d4, trim: 0x7a5a3a, floor: 'tile', fascia: { h: 1.6, col: 0x7a5a3a }, frontWin: false, doorW: 2.6, doors: [W / 2], awning: 0x7a5a3a });
  sign(b, S, NAME(s).toUpperCase(), '#7a5a3a', 12, 1.4, { fg: '#f4ecd6' });
  for (let r = 0; r < Math.max(3, Math.floor((D - 8) / 2)); r++) for (const sd of [-1, 1]) { const u = W / 2 + sd * 2.2 - 1.2; b.solid(u - (sd > 0 ? 0 : 0.8), 4 + r * 2, u + 2.0 - (sd > 0 ? 0 : 0.8), 4.8 + r * 2, 0.25, 0.9, 0x7a4a24); }
  b.solid(W / 2 - 2.5, D - 3.5, W / 2 + 2.5, D - 1.5, 0.25, 1.0, 0xe9e1d0); b.box(W / 2 - 0.2, D - 0.6, W / 2 + 0.2, D - 0.4, 2.4, 5.2, 0x5b3d22); b.box(W / 2 - 1, D - 0.6, W / 2 + 1, D - 0.4, 3.8, 4.2, 0x5b3d22);
  b.lights(S.iu0 + 1, S.iv0 + 1, S.iu1 - 1, S.iv1 - 1, H, 6.4, 3.4);
}
export function palacio(b, s) {
  const W = b.W, D = b.D, H = 7; const S = shell(b, { H, wall: 0xe9e1cf, trim: 0x1f5fa8, floor: 'tile', fascia: { h: 3, col: 0x1f5fa8 }, fpitch: 8, fwid: 3.4, fsill: 1.0, fhead: 3.2, doorW: 6, awning: 0x1f5fa8 });
  sign(b, S, 'PALACIO MUNICIPAL DE FRIVEKA', '#1f5fa8', 24, 2.6, { fg: '#f2c230' });
  b.solid(W / 2 - 7, 9, W / 2 + 7, 10.4, 0.25, 1.1, 0x5b3d22); const cv = 18; b.wall('u', cv, 1, W - 1, 4, 0.3, 0xe2dbc9, [[W / 2 - 2, W / 2 + 2, 0, 3, 'door']]);
  const k = Math.max(3, Math.floor((W - 4) / 10)); for (let q = 0; q < k; q++) { const u0 = 2 + q * ((W - 4) / k), u1 = u0 + (W - 4) / k - 0.4; b.wall('v', u1, cv, D - 1, 4, 0.2, 0xe2dbc9, [[cv + 3, cv + 4.4, 0, 2.4, 'door']]); b.solid(u0 + 1.5, cv + 6, u0 + 4.5, cv + 7.2, 0.25, 0.78, 0x8a6a45); b.chair(u0 + 3, cv + 8.4, 0x1f5fa8); }
  b.lights(S.iu0 + 2, S.iv0 + 2, S.iu1 - 2, S.iv1 - 2, H, 6.6, 5);
}
export function optica(b, s) {
  const W = b.W, D = b.D, H = 4.2; const S = shell(b, { H, wall: 0xf3f1ec, trim: 0x0f6a8a, floor: 'tile', fascia: { h: 1.8, col: 0x0f6a8a }, fpitch: 4, fwid: 3, fsill: 0.3, fhead: 2.8, doorW: 3, awning: 0x0f6a8a });
  sign(b, S, 'ÓPTICA FRIVEKA', '#0f6a8a', 12, 1.6, { fg: '#ffffff' });
  b.solid(3, 6, 9, 7.2, 0.25, 1.05, 0xdfe7ee); for (let r = 0; r < 3; r++) b.shelfRow(3, W - 3, 10 + r * 3.2, 0.4, 1.8, 0xe6e9ee, [0x1b1b1f, 0x8a5a2a, 0x0f6a8a, 0xd23b34, 0xe9e1d0]);
  b.shelfRow(1, W - 1, D - 1, 0.5, 2.2, 0xe6e9ee, [0x1b1b1f, 0x8a5a2a, 0x0f6a8a]); b.lights(S.iu0 + 1, S.iv0 + 1, S.iu1 - 1, S.iv1 - 1, H, 3.9, 3.4);
}
export function patio(b, s) {
  const W = b.W, D = b.D, H = 4.4; const S = shell(b, { H, wall: 0xf1ece0, trim: 0xd2232a, floor: 'tile', fascia: { h: 1.8, col: 0xd2232a }, fpitch: 4, fwid: 3, fsill: 0.3, fhead: 2.8, doorW: 3.4, awning: 0xd2232a });
  sign(b, S, 'PATIO DE COMIDAS', '#d2232a', 14, 1.7, { fg: '#ffffff' });
  const C = [0xd2232a, 0xf2c230, 0x2e6fd6, 0x39a85a];
  for (let k = 0; k < 4; k++) { const u = 2 + k * ((W - 4) / 4); b.solid(u, D - 4, u + (W - 4) / 4 - 0.6, D - 2.6, 0.25, 1.1, C[k]); b.box(u, D - 1.0, u + (W - 4) / 4 - 0.6, D - 0.5, 2.2, 3.4, C[k]); }
  for (let r = 0; r < 3; r++) for (let u = 4; u < W - 4; u += 5) b.table(u, 8 + r * 6, 1.0, 0.9, 0.75, 0xe9e5dc, 0x303236, 4, 0xd3202b);
  b.lights(S.iu0 + 1, S.iv0 + 1, S.iu1 - 1, S.iv1 - 1, H, 4.0, 3.4);
}
