// Direcciones: numeración de calles (100 números por cuadra), Sector/Barrio/Departamento, km de rutas. Datos: data/world/addr.json (tools/make_addr.py), areas.json y teselas.
const T = 4000, SKIP = new Set(['river', 'runway', 'taxiway', 'footway', 'pedestrian', 'steps', 'path', 'track']);
let A = null, AR = null, SEGS = null, GRID = null, loading = null; const GS = 120;
const inP = (f, x, z) => { let c = false; const n = f.length / 2; for (let a = 0, b = n - 1; a < n; b = a++) { const x1 = f[2 * a], z1 = f[2 * a + 1], x2 = f[2 * b], z2 = f[2 * b + 1]; if ((z1 > z) !== (z2 > z) && x < (x2 - x1) * (z - z1) / (z2 - z1) + x1) c = !c; } return c; };
const ROUTE = /^(Ruta (Provincial|Nacional)|Autopista|Acceso)/i;
export function loadAddr() {
  if (loading) return loading;
  loading = (async () => {
    const [ad, ar, man] = await Promise.all([fetch('./data/world/addr.json').then(r => r.json()), fetch('./data/world/areas.json').then(r => r.json()), fetch('./data/world/manifest.json').then(r => r.json())]);
    A = ad; AR = { sector: [], barrio: [], dpto: [] };
    for (const [n, k, f] of ar) if (AR[k]) { let x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9; for (let i = 0; i < f.length; i += 2) { x0 = Math.min(x0, f[i]); x1 = Math.max(x1, f[i]); z0 = Math.min(z0, f[i + 1]); z1 = Math.max(z1, f[i + 1]); } AR[k].push({ n, f, b: [x0, z0, x1, z1] }); }
    const keys = Object.keys(man.tiles); SEGS = []; GRID = new Map();
    const lists = await Promise.all(keys.map(k => fetch('./data/world/tiles/' + k + '.json').then(r => r.json()).catch(() => null)));
    keys.forEach((k, n) => { const t = lists[n]; if (!t) return; const [i, j] = k.split('_').map(Number), ox = i * T, oz = j * T;
      for (const r of t.r) { if (SKIP.has(r[0]) || !r[2]) continue; const c = r[3];
        for (let a = 0; a + 3 < c.length; a += 2) { const s = [c[a] + ox, c[a + 1] + oz, c[a + 2] + ox, c[a + 3] + oz, r[2], r[0], r[1]]; const id = SEGS.push(s) - 1;
          for (let gx = Math.floor(Math.min(s[0], s[2]) / GS); gx <= Math.floor(Math.max(s[0], s[2]) / GS); gx++) for (let gz = Math.floor(Math.min(s[1], s[3]) / GS); gz <= Math.floor(Math.max(s[1], s[3]) / GS); gz++) { const kk = gx + ',' + gz; (GRID.get(kk) || GRID.set(kk, []).get(kk)).push(id); } } } });
    return true;
  })();
  return loading;
}
const find = (k, x, z) => { if (!AR) return null; for (const p of AR[k]) { const b = p.b; if (x < b[0] || x > b[2] || z < b[1] || z > b[3]) continue; if (inP(p.f, x, z)) return p.n; } return null; };
export const sectorAt = (x, z) => find('sector', x, z);
export const barrioAt = (x, z) => find('barrio', x, z);
export const dptoAt = (x, z) => { const n = find('dpto', x, z); return n ? n.replace(/^Departamento /, '') : (sectorAt(x, z) ? 'Capital' : null); };
export const isRoute = (name, cls) => cls === 'motorway' || cls === 'trunk' || ROUTE.test(name || '');
// número de puerta en (x,z) sobre la calle `name`; (ux,uz) = dirección de la calle en ese punto
export function numberAt(name, x, z, ux, uz, cls) {
  if (!A) return null; const sec = sectorAt(x, z);
  if (isRoute(name, cls)) { const g = A['R|' + name]; if (!g) return null; const s = x * g.d[0] + z * g.d[1]; return { route: true, km: Math.max(0, (s - g.o) / 1000) }; }
  if (!sec) return null; const g = A[name + '|' + sec]; if (!g) return null; const c = g.c, s = x * g.d[0] + z * g.d[1];
  let i = 0; while (i + 2 < c.length && c[i + 1] <= s) i++;
  const len = (c[i + 1] - c[i]) || 1, f = Math.max(0, Math.min(0.999, (s - c[i]) / len)); let n = i * 100 + Math.floor(f * 100);
  const side = (ux * g.d[1] - uz * g.d[0]) >= 0 ? 1 : 0; // lado izquierdo (según el sentido creciente): impares
  n = Math.max(1, (n & ~1) + (side ? 1 : 0)); if (n < 1) n = 1;
  return { block: i, nblocks: c.length - 1, num: n, sector: sec, lo: i * 100, hi: (i + 1) * 100 };
}
export function nearestStreet(x, z, maxD = 60) {
  if (!SEGS) return null; let best = null, bd = maxD * maxD; const gx = Math.floor(x / GS), gz = Math.floor(z / GS), seen = new Set();
  for (let a = gx - 1; a <= gx + 1; a++) for (let b = gz - 1; b <= gz + 1; b++) for (const id of GRID.get(a + ',' + b) || []) { if (seen.has(id)) continue; seen.add(id); const s = SEGS[id], dx = s[2] - s[0], dz = s[3] - s[1], L2 = dx * dx + dz * dz || 1, u = Math.max(0, Math.min(1, ((x - s[0]) * dx + (z - s[1]) * dz) / L2)), fx = s[0] + dx * u, fz = s[1] + dz * u, d = (x - fx) ** 2 + (z - fz) ** 2; if (d < bd) { bd = d; const L = Math.sqrt(L2); best = { w: s[6] || 8, name: s[4], cls: s[5], ux: dx / L, uz: dz / L, fx, fz, side: (dx * (z - fz) - dz * (x - fx)), dist: Math.sqrt(d) }; } }
  return best;
}
// "Calle X, num. 123. Sector 3 · Barrio Y, Dpto. Capital"  /  "Ruta Provincial 5, km 12,3. Dpto. Los Tarcos"
export function addressOf(x, z) {
  const st = nearestStreet(x, z), dep = dptoAt(x, z), sec = sectorAt(x, z), bar = barrioAt(x, z);
  const place = sec ? sec + (bar ? ' · ' + bar : '') : (bar || 'Zona rural');
  if (!st) return place + (dep ? ', Dpto. ' + dep : '');
  const nu = numberAt(st.name, x, z, st.ux, st.uz, st.cls); let calle;
  if (nu && nu.route) calle = `${st.name}, km ${nu.km.toFixed(1).replace('.', ',')}`; else if (nu) { const nn = nu.num + (st.side >= 0 ? 0 : 0); calle = `${st.name}, núm. ${nu.num}`; } else calle = `${st.name}, s/n`;
  return `${calle}. ${place}${dep ? ', Dpto. ' + dep : ''}`;
}
// contenido de un cartel de calle en (x,z)
export function plateInfo(name, x, z, ux, uz, cls) {
  const sec = sectorAt(x, z), bar = barrioAt(x, z), place = sec ? sec + (bar ? ' · ' + bar.replace(/^Barrio /, 'B° ') : '') : (bar || '');
  const nu = A ? numberAt(name, x, z, ux, uz, cls) : null; let nums = '';
  if (nu && nu.route) nums = 'KM ' + Math.round(nu.km); else if (nu) { const lo = nu.lo, hi = nu.hi; nums = (nu.block > 0 ? `${lo - 100 < 0 ? 0 : lo}` : '0') + '|' + (nu.block < nu.nblocks - 1 ? `${hi}` : `${hi}`); nums = `${lo}|${hi}`; }
  return { nums, place };
}
export const segments = () => SEGS || [];
export function sectorDist(x, z) { if (!AR) return 1e9; let best = 1e9; for (const p of AR.sector) { const f = p.f, b = p.b; if (x < b[0] - 80 || x > b[2] + 80 || z < b[1] - 80 || z > b[3] + 80) continue; if (inP(f, x, z)) return 0;
    for (let i = 0, n = f.length / 2, j = n - 1; i < n; j = i++) { const ax = f[2 * j], az = f[2 * j + 1], dx = f[2 * i] - ax, dz = f[2 * i + 1] - az, L2 = dx * dx + dz * dz || 1, u = Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / L2)); best = Math.min(best, Math.hypot(x - ax - dx * u, z - az - dz * u)); } } return best; }

// cruces de calles: "Calle A y Calle B" -> [{n,x,z}] más cercanos a (px,pz)
const nrm = t => (t || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
let BYNAME = null;
const segDist = (s, t) => { const f = (px, pz, a) => { const dx = a[2] - a[0], dz = a[3] - a[1], L2 = dx * dx + dz * dz || 1, u = Math.max(0, Math.min(1, ((px - a[0]) * dx + (pz - a[1]) * dz) / L2)); return Math.hypot(px - a[0] - u * dx, pz - a[1] - u * dz); };
  return Math.min(f(s[0], s[1], t), f(s[2], s[3], t), f(t[0], t[1], s), f(t[2], t[3], s)); };
export function crossings(q, px, pz) {
  if (!SEGS) return []; const m = /^(.+?)\s+(?:y|e|esquina|esq\.?|con|&|x)\s+(.+)$/.exec(nrm(q).trim()); if (!m) return [];
  if (!BYNAME) { BYNAME = new Map(); for (const s of SEGS) { const k = nrm(s[4]); if (k.startsWith("estacionamiento")) continue; (BYNAME.get(k) || BYNAME.set(k, []).get(k)).push(s); } }
  const pick = p => { p = p.trim(); if (p.length < 2) return []; const out = []; for (const k of BYNAME.keys()) if (k.includes(p)) out.push(k); out.sort((a, b) => (a.startsWith(p) ? 0 : 1) - (b.startsWith(p) ? 0 : 1) || a.length - b.length); return out.slice(0, 5); };
  const A = pick(m[1]), B = pick(m[2]); const res = [];
  for (const ka of A) for (const kb of B) { if (ka === kb) continue; const sa = BYNAME.get(ka), sb = BYNAME.get(kb);
    for (const s of sa) for (const t of sb) { if (Math.min(s[0], s[2]) - 8 > Math.max(t[0], t[2]) || Math.max(s[0], s[2]) + 8 < Math.min(t[0], t[2]) || Math.min(s[1], s[3]) - 8 > Math.max(t[1], t[3]) || Math.max(s[1], s[3]) + 8 < Math.min(t[1], t[3])) continue; if (segDist(s, t) > 6) continue;
      // punto de cruce: extremo/punto de s más cercano a t
      let bx = (s[0] + s[2]) / 2, bz = (s[1] + s[3]) / 2, bd = 1e9; for (const [x, z] of [[s[0], s[1]], [s[2], s[3]], [t[0], t[1]], [t[2], t[3]]]) { const d = Math.min(Math.hypot(x - s[0], z - s[1]), Math.hypot(x - s[2], z - s[3])) + Math.min(Math.hypot(x - t[0], z - t[1]), Math.hypot(x - t[2], z - t[3])); if (d < bd) { bd = d; bx = x; bz = z; } }
      if (res.some(r => Math.hypot(r.x - bx, r.z - bz) < 30)) continue; res.push({ n: s[4] + ' y ' + t[4], x: bx, z: bz }); } }
  res.sort((p, q2) => Math.hypot(p.x - px, p.z - pz) - Math.hypot(q2.x - px, q2.z - pz)); return res.slice(0, 8);
}
