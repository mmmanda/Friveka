// Cáscara común: piso, cielorraso, techo, muros con ventanas, puerta y parapeto de cartel
import { winOps, rgb } from './core.js';

export function shell(b, o = {}) {
  const t = o.t ?? 0.3, H = o.H ?? 4, W = b.W, D = b.D; const wall = o.wall ?? 0xe8e4da, trim = o.trim ?? 0x8a8780, roof = o.roof ?? 0xb8bbbe;
  const dw = o.doorW ?? 2.4, du = o.doorU ?? W / 2, dh = o.doorH ?? 2.7; const doors = o.doors ?? [du];
  // piso y cielorraso
  b.flat(0, 0, W, D, 0.25, o.floor ?? 'tile', o.floorCol ?? [1, 1, 1]);
  if (!o.noCeil) b.flat(0, 0, W, D, H, o.ceil ?? 'ceil', o.ceilCol ?? [1, 1, 1], { down: true });
  // techo y parapeto
  if (!o.noRoof) { b.box(0, 0, W, D, H, H + 0.35, roof, {}); const p = o.parapet ?? 0.5; if (p > 0) { b.box(0, 0, W, 0.3, H + 0.35, H + 0.35 + p, wall); b.box(0, D - 0.3, W, D, H + 0.35, H + 0.35 + p, wall); b.box(0, 0.3, 0.3, D - 0.3, H + 0.35, H + 0.35 + p, wall); b.box(W - 0.3, 0.3, W, D - 0.3, H + 0.35, H + 0.35 + p, wall); } }
  // fachada alta para cartel
  const fz = o.fascia; if (fz) { const hh = fz.h ?? 1.8; b.box(-0.05, -0.12, W + 0.05, 0.3, H + 0.35, H + 0.35 + hh, fz.col ?? wall); }
  // muros
  const sill = o.sill ?? 0.9, head = o.head ?? 2.5, pitch = o.pitch ?? 4.5, wid = o.wid ?? 2.4;
  const doorSkip = doors.map(u => [u - dw / 2, u + dw / 2]);
  const front = []; for (const u of doors) front.push([u - dw / 2, u + dw / 2, 0, dh, 'door']);
  if (o.frontWin !== false) front.push(...winOps(0.6, W - 0.6, o.fsill ?? sill, o.fhead ?? head, o.fpitch ?? pitch, o.fwid ?? wid, doorSkip));
  b.wall('u', t / 2, 0, W, H, t, wall, front);
  b.wall('u', D - t / 2, 0, W, H, t, wall, o.backWin ? winOps(0.6, W - 0.6, sill, head, pitch, wid) : (o.backDoors || []).map(u => [u - 1.2, u + 1.2, 0, 2.6, 'door']));
  const sw = o.sideWin === false ? [] : winOps(2, D - 2, sill, head, pitch * 1.3, wid);
  b.wall('v', t / 2, 0, D, H, t, wall, o.sideDoorsL || sw); b.wall('v', W - t / 2, 0, D, H, t, wall, o.sideDoorsR || sw);
  // zócalo y cornisa
  b.box(-0.08, -0.08, W + 0.08, 0.02, 0, 0.45, trim); b.box(-0.08, -0.08, 0.02, D + 0.08, 0, 0.45, trim); b.box(W - 0.02, -0.08, W + 0.08, D + 0.08, 0, 0.45, trim); b.box(-0.08, D - 0.02, W + 0.08, D + 0.08, 0, 0.45, trim);
  b.box(-0.15, -0.15, W + 0.15, 0.1, H - 0.35, H + 0.05, o.cornice ?? trim); b.box(-0.15, D - 0.1, W + 0.15, D + 0.15, H - 0.35, H + 0.05, o.cornice ?? trim);
  b.box(-0.15, -0.15, 0.1, D + 0.15, H - 0.35, H + 0.05, o.cornice ?? trim); b.box(W - 0.1, -0.15, W + 0.15, D + 0.15, H - 0.35, H + 0.05, o.cornice ?? trim);
  // marco de puerta
  for (const u of doors) { b.box(u - dw / 2 - 0.12, -0.1, u - dw / 2, 0.35, 0, dh + 0.1, o.doorCol ?? 0x2b2d31); b.box(u + dw / 2, -0.1, u + dw / 2 + 0.12, 0.35, 0, dh + 0.1, o.doorCol ?? 0x2b2d31); b.box(u - dw / 2 - 0.12, -0.1, u + dw / 2 + 0.12, 0.35, dh, dh + 0.12, o.doorCol ?? 0x2b2d31); }
  // toldo opcional
  if (o.awning) b.box(0.2, -1.6, W - 0.2, 0, H - 1.0, H - 0.88, o.awning);
  return { iu0: t, iu1: W - t, iv0: t, iv1: D - t, H, doors, dw };
}
