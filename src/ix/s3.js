// Sector 3: Estación de servicio YPF, Terminal de ómnibus y la plaza del Paseo Libertad 3
import * as SG from './signs.js';
import { labelMat } from './core.js';

function pylon(b, u, v, h, w, key, mat) { b.box(u - 0.25, v - 0.25, u + 0.25, v + 0.25, 0, h, 0x4a4d52); b.sign('out', v - 0.27, u - w / 2, u + w / 2, h, h + w * 2, key, mat); b.sign('in', v + 0.27, u - w / 2, u + w / 2, h, h + w * 2, key, mat); }

// ---- YPF: playón con marquesina azul y blanca, surtidores y torre de precios ----
export function ypf(b, s) {
  const W = b.W, D = b.D, H = 5.8;
  b.flat(0, 0, W, D, 0.05, 'tileDark');
  const u0 = 12, u1 = W - 12, v0 = 10, v1 = D - 26; // marquesina
  b.box(u0, v0, u1, v1, H, H + 0.45, 0xf4f6fa); b.box(u0 - 0.2, v0 - 0.2, u1 + 0.2, v0 + 0.2, H - 0.5, H + 0.7, 0x0b3d91); b.box(u0 - 0.2, v1 - 0.2, u1 + 0.2, v1 + 0.2, H - 0.5, H + 0.7, 0x0b3d91); b.box(u0 - 0.2, v0, u0 + 0.2, v1, H - 0.5, H + 0.7, 0x0b3d91); b.box(u1 - 0.2, v0, u1 + 0.2, v1, H - 0.5, H + 0.7, 0x0b3d91);
  b.box(u0, v0 + 0.3, u1, v0 + 0.5, H - 0.55, H - 0.45, 0xffd200);
  const sw = Math.min(14, (u1 - u0) * 0.3); b.sign('out', v0 - 0.22, (u0 + u1) / 2 - sw / 2, (u0 + u1) / 2 + sw / 2, H - 0.45, H - 0.45 + sw / 4, 'ypf', SG.ypf());
  for (let u = u0 + 4; u < u1; u += 16) for (const v of [v0 + 4, v1 - 4]) b.solid(u - 0.3, v - 0.3, u + 0.3, v + 0.3, 0.05, H, 0xe9edf2);
  b.lights(u0 + 1, v0 + 1, u1 - 1, v1 - 1, H, 6, 6);
  for (const v of [v0 + 9, v1 - 9]) for (let u = u0 + 9; u < u1 - 4; u += 12) {
    b.box(u - 1.2, v - 2.2, u + 1.2, v + 2.2, 0.05, 0.25, 0x9a9da3);
    for (const d of [-1, 1]) { b.solid(u + d * 0.7 - 0.35, v - 0.45, u + d * 0.7 + 0.35, v + 0.45, 0.25, 1.75, 0xf2f4f7); b.box(u + d * 0.7 - 0.36, v - 0.46, u + d * 0.7 + 0.36, v + 0.46, 1.1, 1.75, 0x0b3d91); b.box(u + d * 0.7 - 0.2, v - 0.47, u + d * 0.7 + 0.2, v + 0.47, 1.35, 1.6, 0x24d0ff); }
  }
  pylon(b, 6, -3, 8, 2.4, 'ypfPylon', SG.ypfPylon());
  b.box(0, 0, W, 0.4, 0, 0.5, 0x555a60); b.box(0, D - 0.4, W, D, 0, 0.5, 0x555a60);
}

// ---- Terminal de ómnibus: hall con boleterías + andenes cubiertos con dársenas numeradas ----
const board = () => labelMat('termBoard', 1024, 512, (g, w, h) => {
  g.fillStyle = '#0b1020'; g.fillRect(0, 0, w, h); g.fillStyle = '#ffd23f'; g.font = 'bold 54px Arial'; g.textAlign = 'left'; g.textBaseline = 'middle'; g.fillText('SALIDAS', 30, 44);
  const rows = [['08:10', 'Ciudad de Friveka', 'D3'], ['08:45', 'El Rodeo', 'D5'], ['09:20', 'Los Ralos', 'D1'], ['10:00', 'Santa Lucía', 'D7'], ['10:35', 'Los Nogales', 'D2'], ['11:15', 'Villa Quinteros', 'D6'], ['12:00', 'Monte Grande', 'D4']];
  g.font = 'bold 42px Arial'; rows.forEach((r, i) => { g.fillStyle = '#7ee2a8'; g.fillText(r[0], 30, 110 + i * 56); g.fillStyle = '#fff'; g.fillText(r[1], 190, 110 + i * 56); g.fillStyle = '#ffd23f'; g.fillText(r[2], 900, 110 + i * 56); });
});
export function terminal(b, s) {
  const W = b.W, D = b.D, HD = 58, H = 9, t = 0.5, hu0 = 70, hu1 = W - 70, hw = hu1 - hu0, du = W / 2, wc = 0xe4e1d8;
  b.flat(0, 0, W, D, 0.04, 'tileDark');                                   // playa / calzada de dársenas
  b.flat(hu0, 0, hu1, HD, 0.2, 'tile', [1.05, 1.03, 1.0]); b.flat(hu0, 0, hu1, HD, H, 'ceil', [1, 1, 1], { down: true }); b.box(hu0, 0, hu1, HD, H, H + 0.5, 0xc9ccd1);
  b.lights(hu0 + 2, 2, hu1 - 2, HD - 2, H, 9, 9, 1.6);
  const bw = 4.2; // paredes del hall
  b.wall('u', t / 2, hu0, hu1, H, t, wc, [[du - 5, du + 5, 0, 3.4, 'door'], [hu0 + 10, du - 6, 0.5, 4.5, 'glass'], [du + 6, hu1 - 10, 0.5, 4.5, 'glass']]);
  b.wall('u', HD - t / 2, hu0, hu1, H, t, wc, Array.from({ length: 6 }, (_, i) => { const c = hu0 + (hw / 6) * (i + 0.5); return [c - 2.4, c + 2.4, 0, 3.4, 'door']; }));
  b.wall('v', hu0 + t / 2, 0, HD, H, t, wc); b.wall('v', hu1 - t / 2, 0, HD, H, t, wc);
  b.box(hu0, -0.1, hu1, 0.2, 5.0, 5.6, 0x12284f); b.sign('out', -0.12, du - 14, du + 14, 5.7, 5.7 + 28 * 300 / 1024, 'termSg', SG.terminalSign());
  // boleterías sobre el lado oeste (u chico) y tablero de salidas
  for (let i = 0; i < 6; i++) { const u = hu0 + 6 + i * 6; b.solid(u, HD - 9, u + 4.2, HD - 7.4, 0.2, 1.15, 0x2b3f6b); b.box(u + 1.7, HD - 8.4, u + 2.5, HD - 8.0, 1.15, 1.5, 0x25272b); b.box(u, HD - 9.1, u + 4.2, HD - 9.0, 2.2, 2.8, 0x12284f); }
  b.sign('in', 2 + 0.6, du - 5, du + 5, 5.4, 5.4 + 10 * 0.5, 'termBoard', board());
  for (let r = 0; r < 4; r++) for (let u = hu0 + 14; u < hu1 - 14; u += 3.2) if (Math.abs(u - du) > 6) { b.box(u, 14 + r * 5.5, u + 2.6, 14.9 + r * 5.5, 0.2, 0.55, 0x2f6fb5); b.box(u, 14 + r * 5.5, u + 2.6, 14.12 + r * 5.5, 0.55, 1.0, 0x2f6fb5); }
  for (let u = hu0 + 12; u < hu1 - 6; u += 18) b.solid(u, 38, u + 0.7, 38.7, 0.2, H, 0xdcdad2);
  b.solid(hu1 - 18, 6, hu1 - 8, 8, 0.2, 1.2, 0x7a1f2b); b.box(hu1 - 18, 6, hu1 - 8, 8, 1.2, 1.3, 0xf4f4f4); // kiosco de café
  // andenes cubiertos: 6 dársenas con número, calzada entre ellos
  const n = 6, pw = hw / n;
  for (let i = 0; i < n; i++) { const c = hu0 + pw * (i + 0.5), a0 = c - pw / 2 + 4, a1 = c + pw / 2 - 4;
    b.box(a0, HD + 4, a1, D - 16, 0.04, 0.3, 0xb9b8b0); b.box(a0 - 1, HD + 4, a1 + 1, D - 16, 4.8, 5.2, 0xe9edf2); b.box(a0 - 1, HD + 4, a1 + 1, HD + 4.4, 4.2, 5.2, 0x12284f);
    for (const v of [HD + 8, (HD + D - 16) / 2, D - 20]) for (const u of [a0 + 0.5, a1 - 0.5]) b.solid(u - 0.2, v - 0.2, u + 0.2, v + 0.2, 0.04, 4.8, 0xe9edf2);
    b.sign('out', HD + 3.9, c - 1.5, c + 1.5, 3.6, 4.4, 'dars' + (i + 1), SG.textSign('DÁRSENA ' + (i + 1), '#12284f', '#ffd23f', { w: 512, h: 160 }));
    for (let v = HD + 14; v < D - 22; v += 3.6) b.box(c - 0.1, v, c + 0.1, v + 1.8, 0.05, 0.07, 0xf2f2f2); } // línea de eje
  // cartel de acceso de colectivos
  b.box(W - 1, 20, W, 30, 0, 3, 0x3a3d44);
}

// ---- Paseo Libertad 3: plaza peatonal entre los locales (los locales son edificios aparte) ----
export function plaza(b, s) {
  const W = b.W, D = b.D, uc = W / 2, vc = D / 2;
  b.flat(0, 0, W, D, 0.06, 'pave', [1, 1, 1]);
  // arco de entrada por el norte con el cartel del Paseo
  for (const u of [uc - 30, uc + 30]) b.solid(u - 0.7, 1.3, u + 0.7, 2.3, 0.06, 7.2, 0xc1272d);
  b.box(uc - 30.7, 1.3, uc + 30.7, 2.3, 6.4, 7.4, 0xc1272d); b.sign('out', 1.28, uc - 6, uc + 6, 5.2, 5.2 + 12 * 420 / 1024, 'paseoArc3', SG.paseo()); b.sign('in', 2.32, uc - 6, uc + 6, 5.2, 5.2 + 12 * 420 / 1024, 'paseoArc3', SG.paseo());
  // fuente central
  b.solid(uc - 4, vc - 4, uc + 4, vc + 4, 0.06, 0.6, 0xcfd2d6); b.box(uc - 3.5, vc - 3.5, uc + 3.5, vc + 3.5, 0.55, 0.62, 0x4aa3d8); b.solid(uc - 0.5, vc - 0.5, uc + 0.5, vc + 0.5, 0.6, 2.4, 0xdcdfe3); b.box(uc - 1.4, vc - 1.4, uc + 1.4, vc + 1.4, 2.4, 2.55, 0x4aa3d8);
  for (const du of [-14, 14]) for (const dv of [-22, 0, 22]) { b.solid(uc + du - 1.2, vc + dv - 1.2, uc + du + 1.2, vc + dv + 1.2, 0.06, 0.55, 0x8a6b4a); b.box(uc + du - 1.0, vc + dv - 1.0, uc + du + 1.0, vc + dv + 1.0, 0.55, 1.2, 0x3f8f4a); } // canteros
  for (const dv of [-12, 12]) for (const du of [-9, 9]) { b.solid(uc + du - 1.2, vc + dv - 0.3, uc + du + 1.2, vc + dv + 0.3, 0.06, 0.5, 0x6b4a2f); b.box(uc + du - 1.2, vc + dv - 0.3, uc + du + 1.2, vc + dv - 0.2, 0.5, 0.9, 0x6b4a2f); } // bancos
  for (const du of [-22, 22]) for (const dv of [-40, -10, 20, 50]) { b.box(uc + du - 0.1, vc + dv - 0.1, uc + du + 0.1, vc + dv + 0.1, 0.06, 4.6, 0x3a3d44); b.box(uc + du - 0.35, vc + dv - 0.35, uc + du + 0.35, vc + dv + 0.35, 4.6, 4.75, 0xfff4cf); }
}
