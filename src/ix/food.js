// Comidas rápidas y café: Mostaza, KFC, McDonald's, Starbucks (réplicas adaptadas al tamaño del mapa)
import { shell } from './shell.js';
import * as SG from './signs.js';

function dining(b, u0, v0, u1, v1, top, chairC, step = 3.6, round = false) {
  const nu = Math.max(1, Math.floor((u1 - u0) / step)), nv = Math.max(1, Math.floor((v1 - v0) / step));
  for (let i = 0; i < nu; i++) for (let j = 0; j < nv; j++) { const u = u0 + (u1 - u0) / nu * (i + 0.5), v = v0 + (v1 - v0) / nv * (j + 0.5); b.table(u, v, 1.0, 0.8, 0.75, top, 0x303236, 4, chairC); b.solid(u - 0.5, v - 0.4, u + 0.5, v + 0.4, 0, 0.75, top, { }); }
}
function counter(b, u0, u1, v, col, topCol = 0xe8e8e6) { b.solid(u0, v, u1, v + 1.0, 0.25, 1.05, col); b.box(u0 - 0.05, v - 0.05, u1 + 0.05, v + 1.05, 1.05, 1.12, topCol); const n = Math.max(1, Math.floor((u1 - u0) / 4.5)); for (let k = 0; k < n; k++) { const u = u0 + (u1 - u0) / n * (k + 0.5); b.box(u - 0.35, v + 0.4, u + 0.35, v + 0.7, 1.12, 1.5, 0x25272b); b.box(u - 0.33, v + 0.38, u + 0.33, v + 0.4, 1.2, 1.45, 0x4b95dc); } }
function kitchen(b, u0, u1, v0, v1) { b.solid(u0, v1 - 1.0, u1, v1, 0.25, 1.1, 0xb9bec4); b.solid(u0 + 1, v0 + 1.2, u0 + 3, v0 + 2.2, 0.25, 1.0, 0xcfd3d8); b.solid(u1 - 3, v0 + 1.2, u1 - 1, v0 + 2.2, 0.25, 1.0, 0xcfd3d8); b.solid((u0 + u1) / 2 - 1, v0 + 1.4, (u0 + u1) / 2 + 1, v0 + 2.0, 0.25, 0.95, 0xa9aeb4); b.box(u0, v1 - 1.0, u1, v1, 2.2, 2.3, 0x9aa0a8); }
function wc(b, u0, v0, u1, v1) { b.solid(u0, v0, u0 + 0.15, v1, 0.25, 2.4, 0xd9d7d0); b.solid(u0, v1 - 0.15, u1, v1, 0.25, 2.4, 0xd9d7d0); b.solid(u1 - 0.15, v0, u1, v1 - 2.6, 0.25, 2.4, 0xd9d7d0); b.sign('sideL', u1 - 0.17, v1 - 2.5, v1 - 0.2, 0.8, 1.4, 'wc', SG.textSign('WC', '#2b6cb0', '#fff', { w: 256, h: 128 })); }
function pole(b, u, v, h, matKey, mat, w, hh) { b.solid(u - 0.2, v - 0.2, u + 0.2, v + 0.2, 0, h, 0x2d2f33); b.box(u - w / 2, v - 0.3, u + w / 2, v + 0.3, h, h + hh, 0x1f2023); b.sign('out', v - 0.32, u - w / 2, u + w / 2, h, h + hh, matKey, mat); b.sign('in', v + 0.32, u - w / 2, u + w / 2, h, h + hh, matKey, mat); }
function menu(b, S, u0, u1, v, y0, y1, bg) { b.sign('out', v, u0, u1, y0, y1, 'menu' + bg, SG.textSign('MENÚ · COMBOS · POSTRES', bg, '#fff', { w: 1024, h: 192 })); }

export function fastfood(b, kind, mall = false) {
  const W = b.W, D = b.D; const cfg = {
    mostaza: { H: 6.4, wall: 0xcd2a30, trim: 0x8f1b20, floor: 'tileDark', fascia: { h: 1.6, col: 0xcd2a30 }, top: 0xf0e4cf, chair: 0xcd2a30, doorW: 2.6 },
    kfc: { H: 5.0, wall: 0x3c3f46, trim: 0xd3202b, floor: 'tile', fascia: { h: 0.0 }, top: 0xf5f0e8, chair: 0xd3202b, doorW: 2.6 },
    mcdonalds: { H: 5.0, wall: 0x35363a, trim: 0xf2f2f2, floor: 'tile', fascia: { h: 0 }, top: 0xe8dcc8, chair: 0xd4202b, doorW: 3.0 },
    starbucks: { H: 4.2, wall: 0x2d3b34, trim: 0x8a5f3c, floor: 'wood', fascia: { h: 0 }, top: 0x6b4a2f, chair: 0x2d6a4f, doorW: 2.4 },
  }[kind];
  const S = shell(b, { H: cfg.H, wall: cfg.wall, trim: cfg.trim, floor: cfg.floor, fascia: cfg.fascia.h ? cfg.fascia : undefined, fsill: 0.2, fhead: kind === 'mostaza' ? 4.6 : 3.4, fpitch: 5, fwid: 4.2, sideWin: !mall, doorW: cfg.doorW, doorU: W * 0.5, roof: 0xcfd2d6, parapet: 0.7 });
  const cu0 = 2.5, cu1 = W - 2.5, cv = mall ? Math.min(30, D - 7) : Math.min(D * 0.58, D - 7);
  counter(b, cu0, cu1 - 1.5, cv, kind === 'starbucks' ? 0x3a2a1c : 0xbfc3c8); kitchen(b, cu0, cu1, cv + 1, D - 0.3);
  dining(b, 2, 2.2, W - 2, cv - 1.6, cfg.top, cfg.chair, kind === 'starbucks' ? 4.2 : 3.6);
  if (D > 18) wc(b, W - 4.5, D - 5.2, W - 0.3, D - 0.3);
  // luces y cartelería interior
  b.lights(S.iu0 + 1.5, S.iv0 + 1.5, S.iu1 - 1.5, S.iv1 - 1.5, S.H, 3.8, 3.6);
  menu(b, S, cu0 + 1, Math.min(cu1 - 1, cu0 + 8), D - 0.34, 2.4, 3.6, kind === 'kfc' ? '#d3202b' : kind === 'starbucks' ? '#00704a' : kind === 'mcdonalds' ? '#2b2b2e' : '#cd2a30');
  if (mall) return S; // dentro del Paseo: sin torres ni carteles gigantes (solo la placa de entrada)
  // ---- fachada y exteriores por marca ----
  if (kind === 'mostaza') {
    const sw = Math.min(W - 3, 11); b.sign('out', -0.22, (W - sw) / 2, (W + sw) / 2, 4.8, 4.8 + sw / 4.65, 'mostaza', SG.mostaza());
    // chapa perforada roja del 2º nivel + mural de graffiti en el lateral
    b.box(-0.08, -0.12, W + 0.08, 0.35, 4.7, 6.4, 0x982127);
    b.sign('sideR', W + 0.02, 3, D - 3, 0.8, 4.2, 'graf', SG.mural('graf', (g, w, h) => { g.fillStyle = '#e8e2d6'; g.fillRect(0, 0, w, h); const c = ['#d6232a', '#f2c230', '#2e6fd6', '#39a85a', '#111']; for (let i = 0; i < 26; i++) { g.fillStyle = c[i % 5]; g.beginPath(); g.ellipse(Math.random() * w, Math.random() * h, 20 + Math.random() * 60, 12 + Math.random() * 30, Math.random() * 3, 0, 7); g.fill(); } g.fillStyle = '#111'; g.font = 'bold 70px Arial'; g.fillText('MOSTAZA', 90, 150); }, 512, 256));
    if (!mall) pole(b, W - 1.5, -3.2, 7.5, 'mostazaPole', SG.mostazaPole(), 2.0, 2.6);
    // mezanine decorativo (2º nivel con vista al salón)
    b.box(S.iu0, cv + 1.2, W - 0.3, D - 0.3, 3.2, 3.4, 0xb3b7bc); b.box(S.iu0, cv + 0.95, W - 0.3, cv + 1.2, 3.4, 4.3, 0xd9d9d9);
  } else if (kind === 'kfc') {
    b.box(0.0, -0.14, 9.0, 0.3, 0.45, H0(S), 0xd3202b); // torre roja con el coronel
    b.sign('out', -0.2, 0.6, 8.4, 1.5, 4.4, 'kfcw', SG.kfc());
    b.box(9.0, -0.12, W, 0.3, 0.5, S.H, 0xb88a5a); // revestimiento de madera
    b.box(0, -0.2, W, 0.3, S.H - 0.7, S.H + 0.2, 0xd3202b);
    if (!mall) { pole(b, 3, -4, 9, 'kfcp', SG.kfc(), 3.2, 3.2); b.sign('out', -3.9, 1.4, 4.6, 8.0, 8.9, 'autoserv', SG.textSign('AUTOSERVICIO', '#d3202b', '#fff', { w: 512, h: 100 })); }
  } else if (kind === 'mcdonalds') {
    b.box(W - 8.5, -0.2, W - 5.5, 0.3, 0.45, 8.2, 0xd4202b); b.sign('out', -0.25, W - 8.5, W - 5.5, 5.6, 8.1, 'mcdArch', SG.mcdArch());
    b.sign('out', -0.22, 1.0, W - 9.5, S.H - 1.5, S.H - 0.4, 'mcdName', SG.mcdName()); b.box(-0.3, -3.0, W - 0.5, 0.3, S.H + 0.1, S.H + 0.5, 0xf5f5f5); // alero blanco
    b.sign('out', -0.22, 1.2, 4.4, S.H - 3.4, S.H - 2.4, 'mccafe', SG.mccafe());
    for (let k = 0; k < 9; k++) b.box(1 + k * 0.55, -0.12, 1.25 + k * 0.55, 0.35, 0.5, 3.4, 0x8b6b49);
    if (!mall) pole(b, W - 3, -4.5, 9, 'mcdp', SG.mcd(), 3.4, 3.4);
  } else if (kind === 'starbucks') {
    b.box(-0.4, -3.2, W + 0.4, 0.3, S.H + 0.15, S.H + 0.35, 0x8a5f3c); for (let k = 0; k < 10; k++) b.box(-0.2 + k * (W / 9.5), -3.2, 0 + k * (W / 9.5), 0.3, S.H + 0.35, S.H + 0.55, 0xa57a52); // pérgola de madera
    for (let k = 0; k < 4; k++) b.solid(0 + k * (W / 3.2), -3.1, 0.3 + k * (W / 3.2), -2.8, 0, S.H + 0.15, 0x3a2a1c);
    if (!mall) { pole(b, W - 1.5, -5, 8.5, 'sbp', SG.starbucks(), 3.0, 3.0); b.sign('out', -5.35, W - 3, W, 7.4, 8.5, 'drive', SG.driveThru()); } else b.sign('out', -0.22, W - 4.5, W - 1.5, S.H - 3.2, S.H - 0.4, 'sbp', SG.starbucks());
    for (let k = 0; k < 6; k++) b.solid(1 + k * 3, -2.6, 2.4 + k * 3, -1.6, 0, 0.8, 0x3f8a52); // canteros
    b.sign('out', -0.22, W / 2 - 3.5, W / 2 + 3.5, S.H - 1.3, S.H - 0.3, 'sbname', SG.textSign('STARBUCKS COFFEE', '#00704a', '#fff', { w: 768, h: 110 }));
  }
}
const H0 = (S) => S.H + 0.2;
