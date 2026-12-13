// Cine Libertad: estética del Paseo Libertad (rojo bordó + crema + dorado). Hall con boletería y candy bar, 3 salas con butacas escalonadas.
import { shell } from './shell.js';
import * as SG from './signs.js';

const RED = 0x8f0f17, CREAM = 0xf0e8d2, GOLD = 0xe0b84c;
function poster(b, u, v0, w, h, i) { b.sign('in', v0, u, u + w, 1.2, 1.2 + h, 'cp' + i, SG.mural('cinep' + i, (g, W, H) => { const c = ['#6a1b9a', '#1565c0', '#2e7d32', '#ef6c00', '#b71c1c', '#00838f'][i % 6]; g.fillStyle = c; g.fillRect(0, 0, W, H); g.fillStyle = 'rgba(255,255,255,.85)'; g.beginPath(); g.arc(W / 2, H * 0.42, W * 0.22, 0, 7); g.fill(); g.fillStyle = '#fff'; g.font = '900 ' + Math.floor(W * 0.16) + 'px Georgia, serif'; g.textAlign = 'center'; g.fillText('ESTRENO', W / 2, H * 0.86); g.strokeStyle = '#e0b84c'; g.lineWidth = 6; g.strokeRect(6, 6, W - 12, H - 12); })); }

export function cine(b, s) {
  const W = b.W, D = b.D, H = 9;
  const S = shell(b, { H, wall: CREAM, trim: RED, floor: 'tile', floorCol: [1.1, 0.78, 0.78], fascia: { h: 3.2, col: RED }, fpitch: 6, fwid: 4, fsill: 0.3, fhead: 3.4, doorW: 5, awning: RED, frontWin: true });
  // fachada: marquesina dorada + cartel
  const sw = Math.min(W - 4, 14), su = (W - sw) / 2; b.box(su - 0.2, -0.2, su + sw + 0.2, 0.3, H + 0.3, H + 0.3 + sw * 420 / 1024 + 0.4, GOLD);
  b.sign('out', -0.22, su, su + sw, H + 0.5, H + 0.5 + sw * 420 / 1024, 'cine_logo', SG.cineLogo()); b.box(0, -3.2, W, 0.3, H - 0.5, H - 0.2, RED); b.box(0, -3.2, W, -3.0, H - 0.6, H - 0.2, GOLD);
  // hall (v 0–16): boletería a la izquierda, candy bar a la derecha, carteles
  const hv = 16; b.lights(S.iu0 + 2, S.iv0 + 2, S.iu1 - 2, hv, H, 5, 4);
  b.solid(3, 6, 11, 7.4, 0.25, 1.15, 0x5a1a1f); b.box(3, 6, 11, 7.4, 1.15, 1.22, GOLD); b.sign('in', 7.42, 3, 11, 2.3, 3.4, 'cine_bol', SG.textSign('BOLETERÍA', '#8f0f17', '#f4ecd6', { w: 512, h: 128 }));
  b.solid(W - 14, 6, W - 3, 7.6, 0.25, 1.15, 0x4a2a18); b.box(W - 14, 6, W - 3, 7.6, 1.15, 1.22, 0xf0e8d2); for (let k = 0; k < 3; k++) { b.box(W - 12 + k * 3, 7.8, W - 10.6 + k * 3, 9.0, 1.22, 2.6, 0xf2c230); b.box(W - 12.2 + k * 3, 7.6, W - 10.4 + k * 3, 9.2, 2.6, 2.9, 0xd2232a); }
  b.sign('in', 7.62, W - 14, W - 3, 2.9, 4.0, 'cine_candy', SG.textSign('CANDY BAR · POCHOCLOS', '#4a2a18', '#f2c230', { w: 768, h: 128 }));
  for (let i = 0; i < 5; i++) poster(b, 4 + i * ((W - 8) / 5), S.iv0 + 0.02, Math.min(5, (W - 8) / 5 - 1), 4.2, i);
  for (const u of [W / 2 - 6, W / 2 + 6]) { b.solid(u - 0.6, 11, u + 0.6, 12.2, 0.25, 0.9, 0x5a1a1f); b.box(u - 0.4, 11.1, u + 0.4, 12.1, 0.9, 1.0, GOLD); } // bancos del hall
  // tabique con 3 puertas a las salas
  b.wall('u', hv, 1, W - 1, H - 1, 0.5, 0x4a0d12, [0, 1, 2].map(k => { const c = (W / 6) * (2 * k + 1); return [c - 1.6, c + 1.6, 0, 3, 'door']; }));
  // salas: butacas escalonadas hacia el fondo y pantalla
  for (let k = 0; k < 3; k++) { const u0 = 1.5 + k * ((W - 3) / 3), u1 = u0 + (W - 3) / 3 - 1.5; b.flat(u0, hv + 0.3, u1, D - 0.4, 0.27, 'carpet', [0.55, 0.12, 0.14]);
    b.wall('v', u0 - 0.2, hv, D - 0.3, H - 1, 0.3, 0x4a0d12); b.wall('v', u1 + 0.2, hv, D - 0.3, H - 1, 0.3, 0x4a0d12);
    const rows = Math.max(3, Math.min(9, Math.floor((D - hv - 12) / 2.4)));
    for (let r = 0; r < rows; r++) { const v = hv + 5 + r * 2.4; b.solid(u0 + 1.2, v - 0.1, u1 - 1.2, v + 2.3, 0.25, 0.25 + r * 0.16, 0x2a1214); for (let u = u0 + 2; u < u1 - 2; u += 1.25) { b.box(u, v + 0.2, u + 1.0, v + 1.0, 0.25 + r * 0.16, 0.7 + r * 0.16, 0xb2232a); b.box(u, v + 0.05, u + 1.0, v + 0.25, 0.25 + r * 0.16, 1.2 + r * 0.16, 0x8f1a22); } }
    b.box(u0 + 1.5, D - 1.4, u1 - 1.5, D - 1.1, 1.4, H - 2.2, 0xf6f6f4); b.box(u0 + 1.3, D - 1.45, u1 - 1.3, D - 1.38, 1.3, H - 2.1, 0x111114);
    b.sign('in', hv + 0.28, (u0 + u1) / 2 - 1.5, (u0 + u1) / 2 + 1.5, 3.4, 4.2, 'sala' + k, SG.textSign('SALA ' + (k + 1), '#8f0f17', '#f4ecd6', { w: 256, h: 96 })); }
  b.lights(S.iu0 + 2, hv + 2, S.iu1 - 2, S.iv1 - 2, H, 6, 5);
}
