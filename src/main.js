import * as THREE from 'three';
import { mergeGeometries } from '../vendor/BufferGeometryUtils.js';

const $ = id => document.getElementById(id);
const canvas = $('c');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
const COARSE = matchMedia('(pointer:coarse)').matches || 'ontouchstart' in window;
let touchMode = COARSE || navigator.maxTouchPoints > 0;
function setTouchMode(on) { touchMode = on; document.body.classList.toggle('touch', on); if (started && !intro) $('touch').classList.toggle('hidden', !on); const b = $('modeBtn'); if (b) b.textContent = 'Controles: ' + (on ? 'táctiles' : 'teclado y mouse') + ' (cambiar)'; }
let started = false;
addEventListener('pointerdown', e => { if (e.pointerType === 'touch' || e.pointerType === 'pen') { if (!touchMode) setTouchMode(true); } }, true);
addEventListener('touchstart', () => { if (!touchMode) setTouchMode(true); }, { passive: true, capture: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, COARSE ? 1.5 : 2));
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;

const scene = new THREE.Scene();
const SKY_TOP = new THREE.Color('#4f93d8'), SKY_HOR = new THREE.Color('#cfe6f5');
scene.fog = new THREE.FogExp2(SKY_HOR, 0.00038);
const camera = new THREE.PerspectiveCamera(70, 1, 0.3, 40000);
scene.add(camera);

// ---- cielo (degradado) ----
const sky = new THREE.Mesh(new THREE.SphereGeometry(30000, 32, 16), new THREE.ShaderMaterial({
  side: THREE.BackSide, depthWrite: false, fog: false,
  uniforms: { top: { value: SKY_TOP }, hor: { value: SKY_HOR }, sun: { value: new THREE.Vector3(0.5, 0.6, 0.3).normalize() } },
  vertexShader: 'varying vec3 v;void main(){v=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader: 'uniform vec3 top,hor,sun;varying vec3 v;void main(){float h=clamp(v.y,0.,1.);vec3 c=mix(hor,top,pow(h,.55));float s=max(dot(normalize(v),sun),0.);c+=vec3(1.,.9,.6)*(pow(s,600.)*1.5+pow(s,8.)*.18);gl_FragColor=vec4(c,1.);}'
}));
sky.renderOrder = -10; scene.add(sky);

// ---- luces ----
scene.add(new THREE.HemisphereLight(0xcfe6ff, 0x6b7a55, 0.85));
const sun = new THREE.DirectionalLight(0xfff0d0, 2.6);
const SUN_DIR = new THREE.Vector3(0.5, 0.6, 0.3).normalize();
sun.castShadow = true; sun.shadow.mapSize.set(COARSE ? 1024 : 2048, COARSE ? 1024 : 2048);
Object.assign(sun.shadow.camera, { left: -260, right: 260, top: 260, bottom: -260, near: 1, far: 1200 });
sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.6;
scene.add(sun, sun.target);

// ---- suelo ----
function noiseTex() {
  const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d');
  g.fillStyle = '#8fae6a'; g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 5200; i++) { const v = 90 + Math.random() * 70; g.fillStyle = `rgba(${v * .8},${v * 1.1},${v * .5},.18)`; g.fillRect(Math.random() * 256, Math.random() * 256, 2 + Math.random() * 4, 2 + Math.random() * 4); }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(2500, 2500); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
const ground = new THREE.Mesh(new THREE.PlaneGeometry(80000, 80000).rotateX(-Math.PI / 2), new THREE.MeshLambertMaterial({ map: noiseTex() }));
ground.receiveShadow = true; ground.renderOrder = 0; ground.material.depthWrite = false; scene.add(ground);

// ---- textura de fachadas (ventanas) ----
function facadeTex() {
  const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d');
  g.fillStyle = '#fff'; g.fillRect(0, 0, 128, 128);
  g.fillStyle = '#35506b';
  for (let y = 0; y < 2; y++) for (let x = 0; x < 2; x++) g.fillRect(14 + x * 56, 40 + y * 44, 40, 28);
  g.fillStyle = '#e8eef3'; for (let y = 0; y < 2; y++) for (let x = 0; x < 2; x++) g.fillRect(14 + x * 56, 40 + y * 44, 40, 4);
  g.fillStyle = '#fff'; g.fillRect(0, 0, 128, 28);
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
const bMat = new THREE.MeshLambertMaterial({ vertexColors: true, map: facadeTex() });

const FLAT = {
  res: [0x9db57a, 0.02], farm: [0xc7c27a, 0.02], grass: [0x86b266, 0.03], ind: [0xa9a39b, 0.03], com: [0xb8aa96, 0.03], cem: [0x7fa07a, 0.04],
  park: [0x5fa05a, 0.04], pitch: [0x4f9a54, 0.05], lot: [0x8a8f96, 0.05], apron: [0x9a9ea3, 0.05], water: [0x3b82c4, 0.06], wood: [0x3f7a45, 0.04]
};
const flatMats = {}; let ro = 1;
for (const k in FLAT) { flatMats[k] = new THREE.MeshLambertMaterial({ color: FLAT[k][0], side: THREE.DoubleSide, depthWrite: false }); }
const ROAD_COL = { motorway: 0x4a4d55, trunk: 0x4a4d55, primary: 0x50535b, secondary: 0x565961, tertiary: 0x5c5f67, residential: 0x62656d, unclassified: 0x6a6d74, living_street: 0x6e7178, service: 0x74777e, pedestrian: 0xb9b2a4, footway: 0xcfc6b2, path: 0xb0a58c, track: 0xa89a7a, runway: 0x3d3f45, taxiway: 0x55585f, river: 0x3b82c4 };
const roadMats = {};
for (const k in ROAD_COL) roadMats[k] = new THREE.MeshLambertMaterial({ color: ROAD_COL[k], side: THREE.DoubleSide, depthWrite: false });
const SIDEWALK = new Set(['residential','tertiary','secondary','primary','living_street','pedestrian','unclassified']);
const walkMat = new THREE.MeshLambertMaterial({ color: 0xbdb9ae, side: THREE.DoubleSide, depthWrite: false });
const lineMat = new THREE.MeshBasicMaterial({ color: 0xf0e7b8, side: THREE.DoubleSide, depthWrite: false, fog: true });
const BCOL = { yes: [0xe7dcc8, 0xd9c7a8, 0xcfd6dc, 0xe6c9b0], house: [0xe9d9c1, 0xdcc6a3], retail: [0xd7b88f, 0xc6d0d8, 0xe0c9a0], hospital: [0xf2f4f6], warehouse: [0xaab4be, 0xbcc2c6], hangar: [0xa7b0b8], train_station: [0xc9896b, 0xd7a07f], school: [0xe9c27a] };

const T = 4000;
const col = new THREE.Color();
function hash(s) { let h = 2166136261; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return (h >>> 0) / 4294967295; }

function ribbon(pts, w, y) { // pts: plano [x,z,x,z...] -> posiciones/índices
  const n = pts.length / 2, pos = [], idx = [], hw = w / 2;
  const nx = new Float32Array(n), nz = new Float32Array(n);
  for (let i = 0; i < n - 1; i++) {
    const dx = pts[2 * i + 2] - pts[2 * i], dz = pts[2 * i + 3] - pts[2 * i + 1], L = Math.hypot(dx, dz) || 1;
    const ax = -dz / L, az = dx / L;
    nx[i] += ax; nz[i] += az; nx[i + 1] += ax; nz[i + 1] += az;
  }
  for (let i = 0; i < n; i++) {
    let l = Math.hypot(nx[i], nz[i]) || 1; let ux = nx[i] / l, uz = nz[i] / l;
    const m = Math.min(1 / Math.max(l / (i > 0 && i < n - 1 ? 2 : 1), 0.5), 2);
    pos.push(pts[2 * i] + ux * hw * m, y, pts[2 * i + 1] + uz * hw * m, pts[2 * i] - ux * hw * m, y, pts[2 * i + 1] - uz * hw * m);
    if (i < n - 1) { const a = 2 * i; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
  }
  return { pos, idx };
}
function mkGeo(parts) {
  let off = 0; const P = [], I = [];
  for (const p of parts) { P.push(...p.pos); for (const k of p.idx) I.push(k + off); off += p.pos.length / 3; }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals(); return g;
}

function buildTile(data) {
  const grp = new THREE.Group();
  // áreas
  const byKind = {};
  for (const [, kind, flat] of data.a) {
    const n = flat.length / 2; const c = []; for (let i = 0; i < n; i++) c.push(new THREE.Vector2(flat[2 * i], flat[2 * i + 1]));
    const faces = THREE.ShapeUtils.triangulateShape(c, []); if (!faces.length) continue;
    const y = FLAT[kind][1]; const pos = []; for (const v of c) pos.push(v.x, y, v.y);
    (byKind[kind] ||= []).push({ pos, idx: faces.flat() });
  }
  let order = 1;
  for (const k in byKind) { const m = new THREE.Mesh(mkGeo(byKind[k]), flatMats[k]); m.receiveShadow = true; m.renderOrder = order++; grp.add(m); }
  // calles
  const byRoad = {}, lines = [], walks = [];
  for (const [cls, w, , flat] of data.r) {
    if (SIDEWALK.has(cls)) walks.push(ribbon(flat, w + 4.5, 0.07));
    (byRoad[cls] ||= []).push(ribbon(flat, w, 0.1));
    if (w >= 8 && cls !== 'runway') lines.push(ribbon(flat, 0.35, 0.13)); else if (cls === 'runway') lines.push(ribbon(flat, 1.2, 0.13));
  }
  const roadOrder = { river: 9, track: 10, path: 10, footway: 10, service: 11, unclassified: 12, living_street: 12, residential: 13, tertiary: 14, secondary: 15, primary: 16, trunk: 17, motorway: 18, pedestrian: 12, runway: 18, taxiway: 17 };
  for (const k in byRoad) { const m = new THREE.Mesh(mkGeo(byRoad[k]), roadMats[k] || roadMats.residential); m.receiveShadow = true; m.renderOrder = roadOrder[k] || 12; grp.add(m); }
  if (walks.length) { const m = new THREE.Mesh(mkGeo(walks), walkMat); m.receiveShadow = true; m.renderOrder = 9.5; grp.add(m); }
  if (lines.length) { const m = new THREE.Mesh(mkGeo(lines), lineMat); m.renderOrder = 19; grp.add(m); }
  // edificios
  const geos = []; const cols = [];
  for (const [id, h, type, flat] of data.b) {
    const n = flat.length / 2; if (n < 3) continue;
    const c = []; for (let i = 0; i < n; i++) c.push(new THREE.Vector2(flat[2 * i], flat[2 * i + 1]));
    let area = 0; for (let i = 0; i < n; i++) { const a = c[i], b = c[(i + 1) % n]; area += a.x * b.y - b.x * a.y; }
    if (Math.abs(area) < 4) continue;
    const pal = BCOL[type] || BCOL.yes; const hs = hash(id);
    col.set(pal[Math.floor(hs * pal.length) % pal.length]); const shade = 0.9 + 0.2 * hash(id + 'x'); const wr = col.r * shade, wg = col.g * shade, wb = col.b * shade;
    const P = [], N = [], C = [], U = [], I = []; let vi = 0;
    const hh = Math.max(h * (1 + Math.min(Math.sqrt(Math.abs(area) / 2) / 70, 2.2)), 3);
    { let a0 = 1e9, a1 = -1e9, b0 = 1e9, b1 = -1e9; for (const v of c) { if (v.x < a0) a0 = v.x; if (v.x > a1) a1 = v.x; if (v.y < b0) b0 = v.y; if (v.y > b1) b1 = v.y; } cols.push([a0 - 0.6, a1 + 0.6, b0 - 0.6, b1 + 0.6, flat, hh]); }
    for (let i = 0; i < n; i++) {
      const a = c[i], b = c[(i + 1) % n]; const dx = b.x - a.x, dz = b.y - a.y, L = Math.hypot(dx, dz); if (L < 0.2) continue;
      let nx = dz / L, nz = -dx / L; if (area < 0) { nx = -nx; nz = -nz; }
      P.push(a.x, 0, a.y, b.x, 0, b.y, b.x, hh, b.y, a.x, hh, a.y);
      for (let k = 0; k < 4; k++) { N.push(nx, 0, nz); C.push(wr, wg, wb); }
      const ur = Math.max(1, Math.round(L / 4)), vr = Math.max(1, Math.round(hh / 3.2));
      U.push(0, 0, ur, 0, ur, vr, 0, vr);
      // orientación: (a0,b0,b1) debe mirar hacia (nx,nz)
      const e1x = b.x - a.x, e1z = b.y - a.y, e2y = hh; // e1 x e2 con e2=(0,hh,0): (e1y*e2z-e1z*e2y, e1z*e2x-e1x*e2z, e1x*e2y-e1y*e2x) -> (-e1z*hh,0,e1x*hh)
      const cx = -e1z * e2y, cz = e1x * e2y; const flip = (cx * nx + cz * nz) < 0;
      if (flip) I.push(vi, vi + 2, vi + 1, vi, vi + 3, vi + 2); else I.push(vi, vi + 1, vi + 2, vi, vi + 2, vi + 3);
      vi += 4;
    }
    const faces = THREE.ShapeUtils.triangulateShape(c, []);
    const rr = wr * 0.62, rg = wg * 0.6, rb = wb * 0.6;
    for (const v of c) { P.push(v.x, hh, v.y); N.push(0, 1, 0); C.push(rr, rg, rb); U.push(0.05, 0.95); }
    for (const f of faces) {
      const a = c[f[0]], b = c[f[1]], d = c[f[2]]; const up = (b.x - a.x) * (d.y - a.y) - (b.y - a.y) * (d.x - a.x);
      if (up < 0) I.push(vi + f[0], vi + f[1], vi + f[2]); else I.push(vi + f[0], vi + f[2], vi + f[1]);
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3));
    g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I);
    geos.push(g);
  }
  if (geos.length) { const m = new THREE.Mesh(mergeGeometries(geos), bMat); m.castShadow = true; m.receiveShadow = true; m.renderOrder = 30; grp.add(m); geos.forEach(g => g.dispose()); }
  grp.userData.cols = cols;
  return grp;
}


function inPoly(x, z, f, margin = 0) {
  const n = f.length / 2; let c = false, j = n - 1, near = false;
  for (let i = 0; i < n; i++) { const xi = f[2 * i], zi = f[2 * i + 1], xj = f[2 * j], zj = f[2 * j + 1];
    if ((zi > z) !== (zj > z) && x < (xj - xi) * (z - zi) / (zj - zi) + xi) c = !c;
    if (margin) { const dx = xj - xi, dz = zj - zi, L = dx * dx + dz * dz; const u = L ? Math.max(0, Math.min(1, ((x - xi) * dx + (z - zi) * dz) / L)) : 0; if (Math.hypot(x - xi - u * dx, z - zi - u * dz) < margin) near = true; }
    j = i; }
  return c || near;
}
// ---- árboles y faroles (referencia de escala humana) ----
const treeGeo = (() => {
  const trunk = new THREE.CylinderGeometry(0.12, 0.18, 2.6, 6).translate(0, 1.3, 0);
  const crown = new THREE.IcosahedronGeometry(2.1, 1).scale(1, 1.15, 1).translate(0, 4.1, 0);
  const paint = (g, c) => { const k = new THREE.Color(c), a = []; for (let i = 0; i < g.attributes.position.count; i++) a.push(k.r, k.g, k.b); g.setAttribute('color', new THREE.Float32BufferAttribute(a, 3)); g.deleteAttribute('uv'); return g; };
  return mergeGeometries([paint(trunk.toNonIndexed(), 0x6b4a2f), paint(crown.toNonIndexed(), 0x3f8a46)]);
})();
const lampGeo = (() => {
  const pole = new THREE.CylinderGeometry(0.05, 0.08, 6.2, 6).translate(0, 3.1, 0); const arm = new THREE.BoxGeometry(1.2, 0.08, 0.1).translate(0.55, 6.1, 0); const head = new THREE.BoxGeometry(0.5, 0.14, 0.28).translate(1.1, 6.05, 0);
  const paint = (g, c) => { g = g.toNonIndexed(); const k = new THREE.Color(c), a = []; for (let i = 0; i < g.attributes.position.count; i++) a.push(k.r, k.g, k.b); g.setAttribute('color', new THREE.Float32BufferAttribute(a, 3)); g.deleteAttribute('uv'); return g; };
  return mergeGeometries([paint(pole, 0x4c5158), paint(arm, 0x4c5158), paint(head, 0xfff1b8)]);
})();
const propMat = new THREE.MeshLambertMaterial({ vertexColors: true });
const PROP_CLS = new Set(['residential', 'tertiary', 'secondary', 'primary', 'living_street', 'pedestrian']);
function buildProps(data, ox, oz) {
  const trees = [], lamps = [];
  const GS = 40, grid = new Map();
  const put = (gx, gy, o) => { const k = gx + ',' + gy; (grid.get(k) || grid.set(k, []).get(k)).push(o); };
  for (const [cls, w, , flat] of data.r) { if (cls === 'river') continue; for (let i = 0; i < flat.length - 2; i += 2) { const a = [flat[i], flat[i + 1], flat[i + 2], flat[i + 3], w / 2 + 2.0];
    for (let gx = Math.floor((Math.min(a[0], a[2]) - 4) / GS); gx <= Math.floor((Math.max(a[0], a[2]) + 4) / GS); gx++) for (let gy = Math.floor((Math.min(a[1], a[3]) - 4) / GS); gy <= Math.floor((Math.max(a[1], a[3]) + 4) / GS); gy++) put(gx, gy, a); } }
  for (const b of data.b) { const f = b[3]; let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9; for (let i = 0; i < f.length; i += 2) { x0 = Math.min(x0, f[i]); x1 = Math.max(x1, f[i]); y0 = Math.min(y0, f[i + 1]); y1 = Math.max(y1, f[i + 1]); }
    for (let gx = Math.floor((x0 - 2) / GS); gx <= Math.floor((x1 + 2) / GS); gx++) for (let gy = Math.floor((y0 - 2) / GS); gy <= Math.floor((y1 + 2) / GS); gy++) put(gx, gy, [f, x0 - 2, x1 + 2, y0 - 2, y1 + 2]); }
  const free = (x, z) => { const list = grid.get(Math.floor(x / GS) + ',' + Math.floor(z / GS)); if (!list) return true;
    for (const o of list) { if (o.length === 5 && typeof o[0] === 'number') { const [ax, az, bx, bz, r] = o, dx = bx - ax, dz = bz - az, L = dx * dx + dz * dz; const u = L ? Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / L)) : 0; if (Math.hypot(x - ax - u * dx, z - az - u * dz) < r) return false; }
      else { const [f, x0, x1, y0, y1] = o; if (x >= x0 && x <= x1 && z >= y0 && z <= y1 && inPoly(x, z, f, 1.5)) return false; } }
    return true; };
  for (const [cls, w, , flat] of data.r) {
    if (!PROP_CLS.has(cls)) continue; const off = w / 2 + 2.6; let acc = 0, side = 1, n = 0;
    for (let i = 0; i < flat.length - 2; i += 2) {
      const x0 = flat[i], z0 = flat[i + 1], dx = flat[i + 2] - x0, dz = flat[i + 3] - z0, L = Math.hypot(dx, dz); if (L < 1) continue; const nx = -dz / L, nz = dx / L;
      let s = (28 - (acc % 28)) % 28; if (acc === 0) s = 8;
      for (; s < L; s += 28) { const px = x0 + dx * s / L, pz = z0 + dz * s / L; const qx = px + nx * off * side, qz = pz + nz * off * side; if (free(qx, qz)) (n % 2 === 0 ? lamps : trees).push([qx, qz, Math.atan2(nx * side, nz * side)]); n++; side = -side; }
      acc += L;
    }
  }
  const out = new THREE.Group(); const dummy = new THREE.Object3D();
  const mk = (geo, list, scl) => { if (!list.length) return; const im = new THREE.InstancedMesh(geo, propMat, list.length); list.forEach((p, k) => { dummy.position.set(p[0] + ox, 0, p[1] + oz); dummy.rotation.set(0, scl ? p[0] * 7.1 : p[2], 0); const s = scl ? 0.75 + 0.6 * ((Math.abs(p[0] * 13.7 + p[1] * 3.1) % 10) / 10) : 1; dummy.scale.set(s, s, s); dummy.updateMatrix(); im.setMatrixAt(k, dummy.matrix); }); im.castShadow = true; im.frustumCulled = false; out.add(im); };
  mk(treeGeo, trees, true); mk(lampGeo, lamps, false); out.userData.trees = trees.map(p => [p[0] + ox, p[1] + oz]); return out;
}

// ---- carga de teselas ----
const tiles = new Map(); let manifest = null; const queue = []; const pending = new Set();
async function loadManifest() { manifest = await (await fetch('./data/world/manifest.json')).json(); }
function wantTiles(px, pz, R) {
  const ci = Math.floor(px / T), cj = Math.floor(pz / T);
  for (let i = ci - R; i <= ci + R; i++) for (let j = cj - R; j <= cj + R; j++) {
    const k = i + '_' + j; if (!manifest.tiles[k] || tiles.has(k) || pending.has(k)) continue; pending.add(k); queue.push([i, j, k]);
  }
  for (const t of tiles.values()) { const near = Math.abs(t.i - ci) <= 1 && Math.abs(t.j - cj) <= 1; if (near && !t.props) { t.props = buildProps(t.data, t.i * T, t.j * T); scene.add(t.props); } else if (!near && t.props) { scene.remove(t.props); t.props.traverse(o => o.dispose?.()); t.props = null; } }
  for (const [k, t] of tiles) { if (Math.abs(t.i - ci) > R + 1 || Math.abs(t.j - cj) > R + 1) { if (t.props) { scene.remove(t.props); } scene.remove(t.grp); t.grp.traverse(o => o.geometry && o.geometry.dispose()); tiles.delete(k); } }
}
async function pump() {
  if (!queue.length) return; const [i, j, k] = queue.shift();
  try { const data = await (await fetch(`./data/world/tiles/${k}.json`)).json(); const grp = buildTile(data); grp.position.set(i * T, 0, j * T); scene.add(grp); tiles.set(k, { i, j, grp, data, cols: grp.userData.cols }); } catch (e) { console.warn('tesela', k, e); }
  pending.delete(k);
}

// ---- colisiones (edificios y árboles) ----
function blocked(x, z, feet) {
  const ci = Math.floor(x / T), cj = Math.floor(z / T);
  for (let i = ci - 1; i <= ci + 1; i++) for (let j = cj - 1; j <= cj + 1; j++) {
    const t = tiles.get(i + '_' + j); if (!t) continue; const lx = x - i * T, lz = z - j * T;
    for (const [x0, x1, z0, z1, f, h] of t.cols) { if (lx < x0 - 0.3 || lx > x1 + 0.3 || lz < z0 - 0.3 || lz > z1 + 0.3 || feet > h - 0.2) continue; if (inPoly(lx, lz, f, 0.45)) return true; }
    if (t.props) for (const p of t.props.userData.trees) { const dx = x - p[0], dz = z - p[1]; if (dx * dx + dz * dz < 0.55) return true; }
  }
  return false;
}
// ---- jugador ----
const player = { x: 300, y: 1.7, z: 200, yaw: 0.6, pitch: 0, fly: false, flyH: 120, vy: 0 };
let flySpeed = 90; const keys = {}; let intro = true; let hideUI = false;
const PLACES = [];
const HOME = [{ n: 'Capital (centro)', x: 965, z: 320, yaw: 0.6 }];

let bobT = 0, fovNow = 70;
function applyCam(dt = 0.016) {
  const walking = !player.fly && !intro && player.moving && player.y < 2;
  bobT += dt * (walking ? (player.running ? 12 : 7.5) : 0);
  const amp = walking ? (player.running ? 0.11 : 0.04) : 0;
  camera.position.set(player.x, player.y + Math.abs(Math.sin(bobT)) * amp, player.z);
  camera.rotation.order = 'YXZ'; camera.rotation.set(player.pitch, player.yaw, Math.sin(bobT) * amp * (player.running ? 0.05 : 0.02));
  const tf = player.running ? 84 : 70; fovNow += (tf - fovNow) * Math.min(1, dt * 6); if (Math.abs(camera.fov - fovNow) > 0.05) { camera.fov = fovNow; camera.updateProjectionMatrix(); }
}
addEventListener('keydown', e => { keys[e.code] = true; if (!started) return;
  if (e.code === 'KeyF') toggleFly();
  if (e.code === 'KeyH') { hideUI = !hideUI; $('hud').classList.toggle('hidden', hideUI); }
  const m = /^Digit([1-9])$/.exec(e.code); if (m && HOME[m[1] - 1]) tp(HOME[m[1] - 1]);
});
addEventListener('keyup', e => keys[e.code] = false);
addEventListener('wheel', e => { flySpeed = Math.min(2000, Math.max(10, flySpeed * (e.deltaY < 0 ? 1.15 : 0.87))); });
function tp(p) { player.x = p.x; player.z = p.z; player.yaw = p.yaw ?? player.yaw; if (!player.fly) player.y = 1.7; }
canvas.addEventListener('click', () => { if (!touchMode && started && !intro && document.pointerLockElement !== canvas) canvas.requestPointerLock?.(); });
addEventListener('mousemove', e => { if (document.pointerLockElement === canvas) { player.yaw -= e.movementX * 0.0022; player.pitch = Math.max(-1.5, Math.min(1.5, player.pitch - e.movementY * 0.0022)); } });
const joy = { x: 0, y: 0, id: null }; let look = { id: null, x: 0, y: 0 }; let runBtn = false, upBtn = false, downBtn = false;
const joyEl = $('joy'), knob = $('knob');
function setJoy(e) { const r = joyEl.getBoundingClientRect(); let dx = (e.clientX - (r.left + r.width / 2)) / (r.width / 2), dy = (e.clientY - (r.top + r.height / 2)) / (r.height / 2); const l = Math.hypot(dx, dy); if (l > 1) { dx /= l; dy /= l; } joy.x = dx; joy.y = -dy; knob.style.transform = `translate(${dx * 40}px,${dy * 40}px)`; }
joyEl.addEventListener('pointerdown', e => { joy.id = e.pointerId; try { joyEl.setPointerCapture(e.pointerId); } catch (_) {} setJoy(e); e.preventDefault(); });
joyEl.addEventListener('pointermove', e => { if (e.pointerId === joy.id) setJoy(e); });
const endJoy = e => { if (e.pointerId === joy.id) { joy.id = null; joy.x = joy.y = 0; knob.style.transform = ''; } };
joyEl.addEventListener('pointerup', endJoy); joyEl.addEventListener('pointercancel', endJoy);
canvas.addEventListener('pointerdown', e => { if (e.pointerType === 'mouse' || !started || intro) return; look = { id: e.pointerId, x: e.clientX, y: e.clientY }; try { canvas.setPointerCapture(e.pointerId); } catch (_) {} });
canvas.addEventListener('pointermove', e => { if (e.pointerId !== look.id) return; player.yaw -= (e.clientX - look.x) * 0.0055; player.pitch = Math.max(-1.5, Math.min(1.5, player.pitch - (e.clientY - look.y) * 0.0055)); look.x = e.clientX; look.y = e.clientY; });
const endLook = e => { if (e.pointerId === look.id) look.id = null; };
canvas.addEventListener('pointerup', endLook); canvas.addEventListener('pointercancel', endLook);
function hold(el, on, off) { el.addEventListener('pointerdown', e => { on(); e.preventDefault(); }); for (const t of ['pointerup', 'pointercancel', 'pointerleave']) el.addEventListener(t, off); }
hold($('bUp'), () => upBtn = true, () => upBtn = false); hold($('bDown'), () => downBtn = true, () => downBtn = false);
$('bRun').addEventListener('pointerdown', e => { e.preventDefault(); runBtn = !runBtn; $('bRun').classList.toggle('on', runBtn); });
$('bRun').addEventListener('click', e => e.preventDefault());
function toggleFly() { player.fly = !player.fly; if (player.fly) player.y = Math.max(player.y, 60); }
function toast(t) { const e = $('toast'); e.textContent = t; e.classList.remove('hidden'); setTimeout(() => e.classList.add('hidden'), 6000); }
function toggleFS() {
  const d = document, el = d.documentElement;
  if (d.fullscreenElement || d.webkitFullscreenElement) { (d.exitFullscreen || d.webkitExitFullscreen).call(d); return; }
  const f = el.requestFullscreen || el.webkitRequestFullscreen;
  if (f) { Promise.resolve(f.call(el)).then(() => { try { screen.orientation?.lock?.('landscape').catch(() => {}); } catch (_) {} }).catch(() => toast('No se pudo pasar a pantalla completa')); }
  else toast('Este navegador no permite pantalla completa en páginas web. Tocá Compartir → «Agregar a pantalla de inicio» y abrilo desde ahí.');
}
$('fs').addEventListener('click', toggleFS);
addEventListener('fullscreenchange', () => { $('fs').textContent = document.fullscreenElement ? '✕' : '⛶'; });
addEventListener('keydown', e => { if (e.code === 'KeyG') toggleFS(); });
// ---- minimapa ----
const mini = $('mini'), mg = mini.getContext('2d'); let lastMini = [1e9, 1e9, 0], streetName = '—';
const MCOL = { motorway: '#f6c26b', trunk: '#f6c26b', primary: '#f2d98a', secondary: '#e9e2c4', tertiary: '#dcd8cb', residential: '#c9c9c9', unclassified: '#b4b4b4', service: '#8e98a3', track: '#7a7f68', footway: '#7e8a94', pedestrian: '#bdb7a8', river: '#4b8fd0', runway: '#fff', taxiway: '#aaa' };
function drawMini() {
  const S = 220, Rm = 260; const sc = S / 2 / Rm; mg.clearRect(0, 0, S, S); mg.save(); mg.beginPath(); mg.arc(S / 2, S / 2, S / 2, 0, 7); mg.clip(); mg.fillStyle = '#34503a'; mg.fillRect(0, 0, S, S);
  mg.translate(S / 2, S / 2); mg.rotate(player.yaw); mg.scale(sc, sc); // arriba = hacia donde mirás
  let best = 1e9; streetName = '—';
  for (const t of tiles.values()) {
    const ox = t.i * T - player.x, oz = t.j * T - player.z; if (Math.abs(ox + T / 2) > T / 2 + Rm + 100 || Math.abs(oz + T / 2) > T / 2 + Rm + 100) continue;
    for (const [kind, flat] of t.data.a.map(a => [a[1], a[2]])) { if (kind !== 'water' && kind !== 'park' && kind !== 'wood') continue; mg.fillStyle = kind === 'water' ? '#3b82c4' : '#4f8a52'; mg.beginPath(); for (let i = 0; i < flat.length; i += 2) mg[i ? 'lineTo' : 'moveTo'](flat[i] + ox, flat[i + 1] + oz); mg.closePath(); mg.fill(); }
    mg.lineCap = 'round';
    for (const [cls, w, name, flat] of t.data.r) {
      mg.strokeStyle = MCOL[cls] || '#bbb'; mg.lineWidth = Math.max(w * 0.9, 3 / sc * 0.6); mg.beginPath();
      for (let i = 0; i < flat.length; i += 2) { const x = flat[i] + ox, z = flat[i + 1] + oz; mg[i ? 'lineTo' : 'moveTo'](x, z); if (name && cls !== 'river') { const d = x * x + z * z; if (d < best && d < 60 * 60) { best = d; streetName = name; } } }
      mg.stroke();
    }
    mg.fillStyle = 'rgba(40,40,48,.9)'; for (const b of t.data.b) { const f = b[3]; mg.beginPath(); for (let i = 0; i < f.length; i += 2) mg[i ? 'lineTo' : 'moveTo'](f[i] + ox, f[i + 1] + oz); mg.closePath(); mg.fill(); }
  }
  mg.restore(); mg.fillStyle = '#ffd23f'; mg.strokeStyle = '#13284a'; mg.lineWidth = 2; mg.beginPath(); mg.moveTo(S / 2, S / 2 - 11); mg.lineTo(S / 2 + 8, S / 2 + 8); mg.lineTo(S / 2, S / 2 + 4); mg.lineTo(S / 2 - 8, S / 2 + 8); mg.closePath(); mg.fill(); mg.stroke();
  $('street').textContent = streetName;
}

// ---- bucle ----
function resize() { const w = innerWidth, h = innerHeight; renderer.setSize(w, h, false); camera.aspect = w / h; camera.updateProjectionMatrix(); }
addEventListener('resize', resize); resize();
const clock = new THREE.Clock(); let t0 = 0; let frame = 0;
function loop() {
  requestAnimationFrame(loop);
  const dt = Math.min(clock.getDelta(), 0.1); t0 += dt; frame++;
  if (intro) { // órbita cinematográfica sobre la Capital
    const a = t0 * 0.07; player.x = 965 + Math.sin(a) * 500; player.z = 320 + Math.cos(a) * 500; player.y = 190; player.yaw = a + Math.PI; player.pitch = -0.38;
  } else {
    let fw = (keys.KeyW || keys.ArrowUp ? 1 : 0) - (keys.KeyS || keys.ArrowDown ? 1 : 0) + joy.y, st = (keys.KeyD || keys.ArrowRight ? 1 : 0) - (keys.KeyA || keys.ArrowLeft ? 1 : 0) + joy.x;
    fw = Math.max(-1, Math.min(1, fw)); st = Math.max(-1, Math.min(1, st));
    const run = keys.ShiftLeft || keys.ShiftRight || runBtn; const crouch = !player.fly && (keys.KeyC || downBtn); const sp = player.fly ? flySpeed * (run ? 4 : 1) : (crouch ? 2.2 : run ? 14 : 5.5);
    player.running = !player.fly && run && (fw || st) && !crouch; player.moving = !!(fw || st);
    const sy = Math.sin(player.yaw), cy = Math.cos(player.yaw); let dx = -sy * fw + cy * st, dz = -cy * fw - sy * st; const L = Math.hypot(dx, dz) || 1;
    if (fw || st) { if (player.fly) { const cp = Math.cos(player.pitch); const fx = -sy * cp * fw, fz = -cy * cp * fw, fy = Math.sin(player.pitch) * fw; player.x += (fx + cy * st) * sp * dt; player.z += (fz - sy * st) * sp * dt; player.y += fy * sp * dt; } else { const feet = player.y - 1.7; const mx = dx / L * sp * dt, mz = dz / L * sp * dt; if (!blocked(player.x + mx, player.z, feet)) player.x += mx; if (!blocked(player.x, player.z + mz, feet)) player.z += mz; } }
    if (player.fly) { if (keys.Space || upBtn) player.y += sp * 0.6 * dt; if (keys.KeyC || downBtn) player.y -= sp * 0.6 * dt; player.y = Math.max(2, Math.min(8000, player.y)); }
    else { const eye = crouch ? 1.0 : 1.7; if ((keys.Space || upBtn) && !crouch && player.y <= eye + 0.05) player.vy = 7.6; player.vy -= 17 * dt; player.y += player.vy * dt; if (player.y < eye) { if (player.vy < 0 && player.y > eye - 0.5) { player.y += (eye - player.y) * Math.min(1, dt * 12); player.vy = 0; } else { player.y = eye; player.vy = 0; } } }
  }
  applyCam(dt);
  sun.position.set(player.x + SUN_DIR.x * 500, SUN_DIR.y * 500, player.z + SUN_DIR.z * 500); sun.target.position.set(player.x, 0, player.z);
  sky.position.set(player.x, 0, player.z); ground.position.set(player.x, 0, player.z);
  if (manifest && frame % 20 === 0) wantTiles(player.x, player.z, player.fly && player.y > 300 ? 3 : 2);
  if (frame % 2 === 0) pump();
  if (!intro && !hideUI) { $('coords').textContent = `x ${player.x | 0}  z ${player.z | 0}  ·  alt ${player.y.toFixed(0)} m`; $('mode').textContent = player.fly ? `Volando · vel ${flySpeed | 0} m/s (rueda) · F para caminar` : 'Caminando · F para volar · H oculta la interfaz'; }
  if (!hideUI && (Math.hypot(player.x - lastMini[0], player.z - lastMini[1]) > 8 || Math.abs(player.yaw - lastMini[2]) > 0.05)) { drawMini(); lastMini = [player.x, player.z, player.yaw]; }
  renderer.render(scene, camera);
}
$('go').disabled = true;
loadManifest().then(async () => {
  wantTiles(965, 320, 2); while (queue.length || pending.size) { await pump(); await new Promise(r => setTimeout(r, 0)); }
  $('load').textContent = `${tiles.size} teselas cargadas`; $('go').disabled = false;
});
$('go').onclick = () => { intro = false; started = true; $('intro').classList.add('hidden'); player.fly = false; player.x = 965; player.z = 380; player.y = 1.7; player.yaw = 0; player.pitch = 0; if (!touchMode) canvas.requestPointerLock?.(); else { $('touch').classList.remove('hidden'); toggleFS(); } };
$('modeBtn').onclick = () => setTouchMode(!touchMode);
setTouchMode(touchMode);
$('hud').classList.remove('hidden');
window.__friveka = { player, tiles, scene, camera, renderer, startExplore: () => $('go').onclick(), setIntro: v => { intro = v; } };
loop();
