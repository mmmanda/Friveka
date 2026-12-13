// Friveka Maps: ruteo por calles. Grafo de calles armado con las teselas (cruces calculados por intersección de tramos).
const T = 4000, SKIP = new Set(['river', 'runway', 'taxiway']), FOOT_ONLY = new Set(['footway', 'pedestrian', 'steps', 'path']);
const MULT_CAR = { motorway: 0.6, trunk: 0.65, primary: 0.75, secondary: 0.85, tertiary: 0.95, track: 2.2, service: 1.3 };
let G = null, loading = null;

export function loadRoads() {
  if (G) return Promise.resolve(G); if (loading) return loading;
  loading = (async () => {
    const man = await (await fetch('./data/world/manifest.json')).json();
    const keys = Object.keys(man.tiles), segs = [];
    const lists = await Promise.all(keys.map(k => fetch('./data/world/tiles/' + k + '.json').then(r => r.json()).catch(() => null)));
    keys.forEach((k, n) => { const t = lists[n]; if (!t) return; const [i, j] = k.split('_').map(Number), ox = i * T, oz = j * T;
      for (const r of t.r) { if (SKIP.has(r[0])) continue; const c = r[3]; for (let a = 0; a + 3 < c.length; a += 2) { const x0 = c[a] + ox, z0 = c[a + 1] + oz, x1 = c[a + 2] + ox, z1 = c[a + 3] + oz; if (x0 !== x1 || z0 !== z1) segs.push([x0, z0, x1, z1, r[0], r[4] || 0]); } } });
    G = build(segs); return G;
  })();
  return loading;
}

function build(segs) {
  const GS = 200, grid = new Map(), cuts = segs.map(() => [0, 1]);
  segs.forEach((s, i) => { for (let gx = Math.floor(Math.min(s[0], s[2]) / GS); gx <= Math.floor(Math.max(s[0], s[2]) / GS); gx++) for (let gz = Math.floor(Math.min(s[1], s[3]) / GS); gz <= Math.floor(Math.max(s[1], s[3]) / GS); gz++) { const k = gx + ',' + gz; (grid.get(k) || grid.set(k, []).get(k)).push(i); } });
  const done = new Set(), TOL = 4;
  for (const l of grid.values()) for (let p = 0; p < l.length; p++) for (let q = p + 1; q < l.length; q++) {
    const a = Math.min(l[p], l[q]), b = Math.max(l[p], l[q]), key = a * 100000 + b; if (done.has(key)) continue; done.add(key);
    const s = segs[a], t = segs[b], rx = s[2] - s[0], rz = s[3] - s[1], qx = t[2] - t[0], qz = t[3] - t[1], den = rx * qz - rz * qx; if (Math.abs(den) < 1e-9) continue;
    const u = ((t[0] - s[0]) * qz - (t[1] - s[1]) * qx) / den, v = ((t[0] - s[0]) * rz - (t[1] - s[1]) * rx) / den, e1 = TOL / Math.hypot(rx, rz), e2 = TOL / Math.hypot(qx, qz);
    if (u >= -e1 && u <= 1 + e1 && v >= -e2 && v <= 1 + e2) { cuts[a].push(Math.min(1, Math.max(0, u))); cuts[b].push(Math.min(1, Math.max(0, v))); }
  }
  const ids = new Map(), X = [], Z = [], adj = [], E = []; // E: [a, b, cls]
  const node = (x, z) => { const k = Math.round(x / 2) + ',' + Math.round(z / 2); let n = ids.get(k); if (n === undefined) { n = X.length; ids.set(k, n); X.push(x); Z.push(z); adj.push([]); } return n; };
  segs.forEach((s, i) => { const ts = cuts[i].sort((a, b) => a - b); let prev = null;
    for (const t of ts) { const n = node(s[0] + (s[2] - s[0]) * t, s[1] + (s[3] - s[1]) * t); if (prev !== null && n !== prev) { const L = Math.hypot(X[n] - X[prev], Z[n] - Z[prev]); adj[prev].push([n, L, s[4], s[5]]); adj[n].push([prev, L, s[4], -s[5]]); E.push([prev, n, s[4], s[5]]); } prev = n; } });
  return { X, Z, adj, E };
}

const costOf = (mode, cls, L, d) => mode === 'car' ? (FOOT_ONLY.has(cls) || d < 0 ? Infinity : L * (MULT_CAR[cls] || 1)) : L * (cls === 'motorway' || cls === 'trunk' ? 3 : 1);

function snap(x, z, mode) { // proyección sobre la arista transitable más cercana
  let best = null, bd = 1e18; const { X, Z, E } = G;
  for (let i = 0; i < E.length; i++) { const e = E[i]; if (mode === 'car' && FOOT_ONLY.has(e[2])) continue; const ax = X[e[0]], az = Z[e[0]], dx = X[e[1]] - ax, dz = Z[e[1]] - az, L2 = dx * dx + dz * dz || 1; let t = ((x - ax) * dx + (z - az) * dz) / L2; t = Math.max(0, Math.min(1, t)); const px = ax + dx * t, pz = az + dz * t, d = (px - x) ** 2 + (pz - z) ** 2; if (d < bd) { bd = d; best = { e, px, pz, d: Math.sqrt(d) }; } }
  return best;
}

class Heap { constructor() { this.a = []; } push(k, v) { const a = this.a; a.push([k, v]); let i = a.length - 1; while (i > 0) { const p = (i - 1) >> 1; if (a[p][0] <= a[i][0]) break; [a[p], a[i]] = [a[i], a[p]]; i = p; } }
  pop() { const a = this.a, top = a[0], last = a.pop(); if (a.length) { a[0] = last; let i = 0; for (;;) { let l = 2 * i + 1, r = l + 1, m = i; if (l < a.length && a[l][0] < a[m][0]) m = l; if (r < a.length && a[r][0] < a[m][0]) m = r; if (m === i) break; [a[m], a[i]] = [a[i], a[m]]; i = m; } } return top; } get size() { return this.a.length; } }

// ruta de (sx,sz) a (gx,gz); devuelve { pts:[x,z,...], len } o null
export function findRoute(sx, sz, gx, gz, mode) { return route(sx, sz, gx, gz, mode, false) || (mode === 'car' ? route(sx, sz, gx, gz, mode, true) : null); }
function route(sx, sz, gx, gz, mode, free) {
  if (!G) return null; const s = snap(sx, sz, mode), g = snap(gx, gz, mode); if (!s || !g || s.d > 400 || g.d > 600) return null;
  const { X, Z, adj } = G, N = X.length, S = N, Gn = N + 1;
  // nodos virtuales: S (con aristas a ambos extremos) y G (aristas desde ambos extremos)
  const sa = s.e[0], sb = s.e[1], ga = g.e[0], gb = g.e[1]; const dS = (n) => Math.hypot(X[n] - s.px, Z[n] - s.pz), dG = (n) => Math.hypot(X[n] - g.px, Z[n] - g.pz);
  const vs = [[sa, dS(sa), -s.e[3]], [sb, dS(sb), s.e[3]]]; adj[ga].push([Gn, dG(ga), g.e[2], g.e[3]]); adj[gb].push([Gn, dG(gb), g.e[2], -g.e[3]]);
  const cl = (n) => n === S ? [s.px, s.pz] : n === Gn ? [g.px, g.pz] : [X[n], Z[n]];
  const gc = new Map([[S, 0]]), prev = new Map(), heap = new Heap(); heap.push(0, S); let found = false;
  const h = (n) => { const [x, z] = cl(n); return Math.hypot(x - g.px, z - g.pz) * 0.55; };
  const fwd = Math.hypot(g.px - X[s.e[0]], g.pz - Z[s.e[0]]) >= Math.hypot(s.px - X[s.e[0]], s.pz - Z[s.e[0]]), ow = s.e[3]; const same = s.e[0] === g.e[0] && s.e[1] === g.e[1] && (mode !== 'car' || free || ow === 0 || (fwd ? ow > 0 : ow < 0)); // mismo tramo: ir directo
  while (heap.size) {
    const [, u] = heap.pop(); if (u === Gn) { found = true; break; } const cu = gc.get(u);
    const nb = u === S ? vs.map(([n, L, d]) => [n, L, s.e[2], d]) : adj[u];
    for (const [v, L, cls, dd] of nb) { const c = costOf(mode, cls, L, free ? 0 : dd); if (c === Infinity) continue; const nc = cu + c; if (nc < (gc.get(v) ?? Infinity)) { gc.set(v, nc); prev.set(v, u); heap.push(nc + h(v), v); } }
    if (same && u === S) { const L = Math.hypot(s.px - g.px, s.pz - g.pz); if (L < (gc.get(Gn) ?? Infinity)) { gc.set(Gn, L); prev.set(Gn, S); heap.push(L, Gn); } }
  }
  adj[ga].pop(); adj[gb].pop(); // quita las aristas temporales hacia G (nunca se agregan otras)
  if (!found) return null;
  const path = []; for (let n = Gn; n !== undefined; n = prev.get(n)) path.push(n); path.reverse();
  const pts = [sx, sz]; for (const n of path) { const [x, z] = cl(n); pts.push(x, z); } pts.push(gx, gz);
  let len = 0; for (let i = 2; i < pts.length; i += 2) len += Math.hypot(pts[i] - pts[i - 2], pts[i + 1] - pts[i - 1]);
  return { pts, len };
}

// progreso del jugador sobre la ruta: distancia a la ruta, metros que faltan y punto a `ahead` m por delante
export function progress(route, x, z, ahead) {
  const p = route.pts; let best = 1e18, bs = 0, acc = 0, bi = 0; const cum = [0];
  for (let i = 2; i < p.length; i += 2) cum.push(cum[cum.length - 1] + Math.hypot(p[i] - p[i - 2], p[i + 1] - p[i - 1]));
  for (let i = 0; i + 3 < p.length; i += 2) { const ax = p[i], az = p[i + 1], dx = p[i + 2] - ax, dz = p[i + 3] - az, L2 = dx * dx + dz * dz || 1; let t = ((x - ax) * dx + (z - az) * dz) / L2; t = Math.max(0, Math.min(1, t)); const d = Math.hypot(ax + dx * t - x, az + dz * t - z); if (d < best) { best = d; bs = cum[i / 2] + Math.sqrt(L2) * t; bi = i; } }
  const total = cum[cum.length - 1], target = Math.min(total, bs + ahead); let k = 0; while (k + 1 < cum.length - 1 && cum[k + 1] < target) k++;
  const seg = cum[k + 1] - cum[k] || 1, tt = (target - cum[k]) / seg;
  return { seg: bi, off: best, remaining: Math.max(0, total - bs), tx: p[2 * k] + (p[2 * k + 2] - p[2 * k]) * tt, tz: p[2 * k + 1] + (p[2 * k + 3] - p[2 * k + 1]) * tt };
}
