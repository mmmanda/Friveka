import * as THREE from 'three';
import { mergeGeometries } from '../vendor/BufferGeometryUtils.js';
import { Q, QI, LEVELS, setQuality } from './quality.js';
import { initUI, updateStats } from './ui.js';

const $ = id => document.getElementById(id);
const canvas = $('c');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: Q.aa, powerPreference: 'high-performance' });
const COARSE = matchMedia('(pointer:coarse)').matches || 'ontouchstart' in window;
let touchMode = COARSE || navigator.maxTouchPoints > 0;
function setTouchMode(on) { touchMode = on; document.body.classList.toggle('touch', on); if (started && !intro) $('touch').classList.toggle('hidden', !on); const b = $('modeBtn'); if (b) b.textContent = 'Controles: ' + (on ? 'táctiles' : 'teclado y mouse') + ' (cambiar)'; }
let started = false;
addEventListener('pointerdown', e => { if (e.pointerType === 'touch' || e.pointerType === 'pen') { if (!touchMode) setTouchMode(true); } }, true);
addEventListener('touchstart', () => { if (!touchMode) setTouchMode(true); }, { passive: true, capture: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, Q.pr));
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 0.82;
renderer.shadowMap.enabled = Q.shadow > 0;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;

const scene = new THREE.Scene();
const SKY_TOP = new THREE.Color('#4f93d8'), SKY_HOR = new THREE.Color('#bfdcf3');
scene.fog = new THREE.FogExp2(SKY_HOR, 0.00038 * Q.fogK);
const camera = new THREE.PerspectiveCamera(70, 1, 0.3, 40000);
scene.add(camera);

import { initGfx } from './gfx.js';
import { T, buildTile, inPoly } from './city.js';
import { buildProps, updateSignals, makeCar, CAR_LEN } from './props.js';
const { sky, sun, ground, SUN_DIR, skyMat } = initGfx(scene, renderer, COARSE);

// ---- carga de teselas ----
const tiles = new Map(); let manifest = null; const queue = []; const pending = new Set();
async function loadManifest() { manifest = await (await fetch('./data/world/manifest.json')).json(); }
function wantTiles(px, pz, R) {
  const ci = Math.floor(px / T), cj = Math.floor(pz / T);
  for (let i = ci - R; i <= ci + R; i++) for (let j = cj - R; j <= cj + R; j++) {
    const k = i + '_' + j; if (!manifest.tiles[k] || tiles.has(k) || pending.has(k)) continue; pending.add(k); queue.push([i, j, k]);
  }
  for (const t of tiles.values()) { const near = Math.abs(t.i - ci) <= 1 && Math.abs(t.j - cj) <= 1; if (near && !t.props) { t.props = buildProps(t.data, t.i * T, t.j * T, Q.props); scene.add(t.props); } else if (!near && t.props) { scene.remove(t.props); t.props.traverse(o => o.dispose?.()); t.props = null; } }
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
    if (t.props) for (const c of t.props.userData.cars) { if (c.gone) continue; const dx = x - c.x, dz = z - c.z; if (dx * dx + dz * dz > 9) continue; const ch = Math.cos(c.h), sh = -Math.sin(c.h); for (const o of [-1.15, 1.15]) { const ex = x - (c.x + ch * o), ez = z - (c.z + sh * o); if (ex * ex + ez * ez < 1.1) return true; } }
    if (t.props) for (const p of t.props.userData.trees) { const dx = x - p[0], dz = z - p[1]; if (dx * dx + dz * dz < 0.55) return true; }
  }
  for (const c of myCars) { if (drive && c === drive.car) continue; const dx = x - c.x, dz = z - c.z; if (dx * dx + dz * dz > 9) continue; const ch = Math.cos(c.h), sh = -Math.sin(c.h); for (const o of [-1.15, 1.15]) { const ex = x - (c.x + ch * o), ez = z - (c.z + sh * o); if (ex * ex + ez * ez < 1.1) return true; } }
  return false;
}
// ---- autos conducibles ----
const myCars = []; let drive = null;
function carsNear(x, z, r) { let best = null, bd = r * r;
  for (const t of tiles.values()) if (t.props) for (const c of t.props.userData.cars) { if (c.gone) continue; const d = (c.x - x) ** 2 + (c.z - z) ** 2; if (d < bd) { bd = d; best = { c, t, mine: false }; } }
  for (const m of myCars) { if (drive && m === drive.car) continue; const d = (m.x - x) ** 2 + (m.z - z) ** 2; if (d < bd) { bd = d; best = { c: m, mine: true }; } }
  return best; }
function enterCar(hit) { let car;
  if (hit.mine) car = hit.c; else { const c = hit.c; hit.t.props.userData.take(c); const g = makeCar(c.k, c.col); scene.add(g); car = { x: c.x, z: c.z, h: c.h, k: c.k, mesh: g, v: 0, len: CAR_LEN[c.k] }; g.position.set(car.x, 0, car.z); g.rotation.y = car.h; myCars.push(car); if (myCars.length > 6) { const o = myCars.shift(); scene.remove(o.mesh); } }
  drive = { car, camH: car.h }; player.fly = false; player.swim = false; player.vy = 0; document.body.classList.add('driving'); $('speedo').classList.remove('hidden'); }
function exitCar() { const c = drive.car; const sx = Math.sin(c.h), sz = Math.cos(c.h); let ok = false;
  for (const k of [2.9, -2.9, 4.2, -4.2]) { const x = c.x + sx * k, z = c.z + sz * k; if (!blocked(x, z, 0) && !waterAt(x, z)) { player.x = x; player.z = z; ok = true; break; } }
  if (!ok) { player.x = c.x + sx * 3; player.z = c.z + sz * 3; }
  player.y = 1.7; player.vy = 0; player.yaw = c.h - Math.PI / 2; player.pitch = 0; c.v = 0; drive = null; document.body.classList.remove('driving'); $('speedo').classList.add('hidden'); }
function toggleCar() { if (!started || intro) return; if (drive) exitCar(); else { const hit = carsNear(player.x, player.z, 4.5); if (hit) enterCar(hit); else toast('No hay autos cerca. Acercate a uno y tocá Subir (E).'); } }
function carHit(c, x, z) { const fx = Math.cos(c.h), fz = -Math.sin(c.h), sx = Math.sin(c.h), sz = Math.cos(c.h), L = c.len * 0.95;
  for (const [a, b] of [[0, 0], [L, 0], [-L, 0], [L, 0.85], [L, -0.85], [-L, 0.85], [-L, -0.85]]) { const px = x + fx * a + sx * b, pz = z + fz * a + sz * b; if (blocked(px, pz, 0) || waterAt(px, pz)) return true; }
  return false; }
function driveStep(dt) { const c = drive.car;
  let thr = (keys.KeyW || keys.ArrowUp ? 1 : 0) - (keys.KeyS || keys.ArrowDown ? 1 : 0) + joy.y, st = (keys.KeyD || keys.ArrowRight ? 1 : 0) - (keys.KeyA || keys.ArrowLeft ? 1 : 0) + joy.x;
  thr = Math.max(-1, Math.min(1, thr)); st = Math.max(-1, Math.min(1, st));
  const boost = (keys.ShiftLeft || keys.ShiftRight || runBtn) ? 1.35 : 1, hb = keys.Space || upBtn; let v = c.v;
  if (thr > 0) v += (v < 0 ? 30 : 15) * thr * dt; else if (thr < 0) v -= (v > 0 ? 30 : 9) * -thr * dt; else v -= Math.sign(v) * Math.min(Math.abs(v), 5 * dt);
  if (hb) v -= Math.sign(v) * Math.min(Math.abs(v), 38 * dt);
  v = Math.max(-9, Math.min(34 * boost, v));
  c.h -= st * Math.sign(v) * Math.min(1, Math.abs(v) / 3) * 1.6 / (1 + Math.abs(v) / 16) * dt;
  const fx = Math.cos(c.h), fz = -Math.sin(c.h), nx = c.x + fx * v * dt, nz = c.z + fz * v * dt;
  if (!carHit(c, nx, nz)) { c.x = nx; c.z = nz; } else if (!carHit(c, nx, c.z)) c.x = nx; else if (!carHit(c, c.x, nz)) c.z = nz; else v = -v * 0.25;
  c.v = v; c.mesh.position.set(c.x, 0, c.z); c.mesh.rotation.y = c.h; c.mesh.rotation.z = -st * Math.min(1, Math.abs(v) / 30) * 0.03;
  player.x = c.x; player.z = c.z; player.y = 1.7; player.moving = Math.abs(v) > 0.5; player.running = false; player.crouch = false; player.swim = false;
  $('speedo').textContent = Math.round(Math.abs(v) * 3.6) + ' km/h'; }
function driveCam(dt) { const c = drive.car; let dh = c.h - drive.camH; dh -= Math.PI * 2 * Math.round(dh / (Math.PI * 2)); drive.camH += dh * Math.min(1, dt * 3.2);
  const d = 7.2 + Math.abs(c.v) * 0.07, fx = Math.cos(drive.camH), fz = -Math.sin(drive.camH);
  camera.position.set(c.x - fx * d, 2.9 + Math.abs(c.v) * 0.015, c.z - fz * d); camera.up.set(0, 1, 0); camera.lookAt(c.x + fx * 7, 1.3, c.z + fz * 7);
  const tf = 70 + Math.abs(c.v) * 0.7; fovNow += (tf - fovNow) * Math.min(1, dt * 4); if (Math.abs(camera.fov - fovNow) > 0.05) { camera.fov = fovNow; camera.updateProjectionMatrix(); } }
// ---- jugador ----
const player = { x: 300, y: 1.7, z: 200, yaw: 0.6, pitch: 0, fly: false, flyH: 120, vy: 0 };
let flySpeed = 90; const keys = {}; let intro = true; let hideUI = false;
const PLACES = [];
const HOME = [{ n: 'Capital (centro)', x: 965, z: 320, yaw: 0.6 }];

let bobT = 0, fovNow = 70;
function applyCam(dt = 0.016) {
  if (drive) { driveCam(dt); return; }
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
addEventListener('keydown', e => { if (e.code === 'KeyE') toggleCar(); });
addEventListener('wheel', e => { flySpeed = Math.min(2000, Math.max(10, flySpeed * (e.deltaY < 0 ? 1.15 : 0.87))); });
function tp(p) { player.x = p.x; player.z = p.z; player.yaw = p.yaw ?? player.yaw; if (!player.fly) player.y = 1.7; }
canvas.addEventListener('click', () => { if (!touchMode && started && !intro && document.pointerLockElement !== canvas) canvas.requestPointerLock?.(); });
addEventListener('mousemove', e => { if (document.pointerLockElement === canvas) { player.yaw -= e.movementX * 0.0022; player.pitch = Math.max(-1.5, Math.min(1.5, player.pitch - e.movementY * 0.0022)); } });
function waterAt(x, z) {
  const ci = Math.floor(x / T), cj = Math.floor(z / T); const t = tiles.get(ci + '_' + cj); if (!t) return false;
  if (!t.water) { t.water = []; for (const a of t.data.a) if (a[1] === 'water') t.water.push(a[2]); t.rivers = t.data.r.filter(r => r[0] === 'river'); }
  const lx = x - ci * T, lz = z - cj * T;
  for (const f of t.water) if (inPoly(lx, lz, f, 0)) return true;
  for (const [, w, , f] of t.rivers) for (let i = 0; i < f.length - 2; i += 2) { const ax = f[i], az = f[i + 1], dx = f[i + 2] - ax, dz = f[i + 3] - az, L = dx * dx + dz * dz; const u = L ? Math.max(0, Math.min(1, ((lx - ax) * dx + (lz - az) * dz) / L)) : 0; if (Math.hypot(lx - ax - u * dx, lz - az - u * dz) < w / 2) return true; }
  return false;
}
const FOG0 = scene.fog.density, FOGC = scene.fog.color.clone(); let uwNow = false;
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
$('bCar').addEventListener('pointerdown', e => { e.preventDefault(); toggleCar(); });
function toggleFly() { if (drive) return; player.fly = !player.fly; if (player.fly) player.y = Math.max(player.y, 60); }
function toast(t) { const e = $('toast'); e.textContent = t; e.classList.remove('hidden'); setTimeout(() => e.classList.add('hidden'), 6000); }
function toggleFS() {
  const d = document, el = d.documentElement;
  if (d.fullscreenElement || d.webkitFullscreenElement) { (d.exitFullscreen || d.webkitExitFullscreen).call(d); return; }
  const f = el.requestFullscreen || el.webkitRequestFullscreen;
  if (f) { Promise.resolve(f.call(el)).then(() => { try { screen.orientation?.lock?.('landscape').catch(() => {}); } catch (_) {} }).catch(() => toast('No se pudo pasar a pantalla completa')); }
  else toast('Este navegador no permite pantalla completa en páginas web. Tocá Compartir → «Agregar a pantalla de inicio» y abrilo desde ahí.');
}
$('fs').addEventListener('click', toggleFS);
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
}

// ---- HUD: lugar y brújula ----
const DEBUG = /[?&]debug/.test(location.search); let PLACES2 = [], placeNow = '';
fetch('./data/world/places.json').then(r => r.json()).then(p => PLACES2 = p).catch(() => {});
function updatePlace() {
  let best = null, bd = 1e12; const rank = { city: 0, town: 0, village: 0 };
  for (const p of PLACES2) { if (!(p[3] in rank)) continue; const d = (p[1] - player.x) ** 2 + (p[2] - player.z) ** 2; if (d < bd) { bd = d; best = p; } }
  let name = best && bd < 9000 * 9000 ? best[4] : '';
  if (!name) { let b2 = null, d2 = 1e12; for (const p of PLACES2) { if (p[3] !== 'county') continue; const d = (p[1] - player.x) ** 2 + (p[2] - player.z) ** 2; if (d < d2) { d2 = d; b2 = p; } } name = b2 ? 'Dpto. ' + b2[4] : 'Provincia de Friveka'; }
  if (name !== placeNow) { placeNow = name; $('place').textContent = name; }
}
const cc = $('compass'), cg = cc.getContext('2d'); const CARD = { 0: 'N', 45: 'NE', 90: 'E', 135: 'SE', 180: 'S', 225: 'SO', 270: 'O', 315: 'NO' };
function drawCompass() {
  const W = cc.width, H = cc.height; cg.clearRect(0, 0, W, H); const hdg = ((-player.yaw * 180 / Math.PI) % 360 + 360) % 360, ppd = W / 150;
  cg.save(); cg.beginPath(); cg.roundRect(0, 6, W, H - 12, 14); cg.fillStyle = 'rgba(11,31,63,.58)'; cg.fill(); cg.strokeStyle = 'rgba(255,255,255,.2)'; cg.lineWidth = 2; cg.stroke(); cg.clip();
  cg.textAlign = 'center'; cg.textBaseline = 'middle';
  for (let a = Math.floor((hdg - 80) / 5) * 5; a <= hdg + 80; a += 5) { const x = W / 2 + (a - hdg) * ppd, k = ((a % 360) + 360) % 360; if (CARD[k] !== undefined) { cg.fillStyle = k === 0 ? '#ffd23f' : '#fff'; cg.font = '800 22px system-ui,sans-serif'; cg.fillText(CARD[k], x, H / 2 + 1); } else { cg.fillStyle = 'rgba(255,255,255,.55)'; cg.fillRect(x - 1, k % 15 === 0 ? H / 2 - 7 : H / 2 - 4, 2, k % 15 === 0 ? 14 : 8); } }
  cg.restore(); cg.fillStyle = '#ffd23f'; cg.beginPath(); cg.moveTo(W / 2 - 8, 0); cg.lineTo(W / 2 + 8, 0); cg.lineTo(W / 2, 11); cg.fill();
  $('nmark').style.transform = `translateX(-50%)`;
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
  } else if (drive) { driveStep(dt); } else {
    let fw = (keys.KeyW || keys.ArrowUp ? 1 : 0) - (keys.KeyS || keys.ArrowDown ? 1 : 0) + joy.y, st = (keys.KeyD || keys.ArrowRight ? 1 : 0) - (keys.KeyA || keys.ArrowLeft ? 1 : 0) + joy.x;
    fw = Math.max(-1, Math.min(1, fw)); st = Math.max(-1, Math.min(1, st));
    const run = keys.ShiftLeft || keys.ShiftRight || runBtn; const crouch = !player.fly && (keys.KeyC || downBtn); player.crouch = crouch; const wat = !player.fly && waterAt(player.x, player.z); player.swim = wat; const sp = player.fly ? flySpeed * (run ? 4 : 1) : (wat ? (crouch ? 1.8 : run ? 5 : 2.8) : crouch ? 2.2 : run ? 14 : 5.5);
    player.running = !player.fly && run && (fw || st) && !crouch && !wat; player.moving = !!(fw || st);
    const sy = Math.sin(player.yaw), cy = Math.cos(player.yaw); let dx = -sy * fw + cy * st, dz = -cy * fw - sy * st; const L = Math.hypot(dx, dz) || 1;
    if (fw || st) { if (player.fly) { const cp = Math.cos(player.pitch); const fx = -sy * cp * fw, fz = -cy * cp * fw, fy = Math.sin(player.pitch) * fw; player.x += (fx + cy * st) * sp * dt; player.z += (fz - sy * st) * sp * dt; player.y += fy * sp * dt; } else { const feet = player.y - 1.7; const mx = dx / L * sp * dt, mz = dz / L * sp * dt; if (!blocked(player.x + mx, player.z, feet)) player.x += mx; if (!blocked(player.x, player.z + mz, feet)) player.z += mz; } }
    if (player.fly) { if (keys.Space || upBtn) player.y += sp * 0.6 * dt; if (keys.KeyC || downBtn) player.y -= sp * 0.6 * dt; player.y = Math.max(2, Math.min(8000, player.y)); }
    else { const eye = wat ? (crouch ? -0.7 : 0.85) : crouch ? 1.0 : 1.7; if ((keys.Space || upBtn) && !crouch && (wat ? player.y <= eye + 0.6 : player.y <= eye + 0.05)) player.vy = wat ? 3.2 : 7.6; if (wat) { player.vy -= 6 * dt; if (player.y < eye) { player.y += (eye - player.y) * Math.min(1, dt * 8); player.vy = Math.max(player.vy, 0); } else if (player.y > eye + 1.6) player.vy -= 10 * dt; } else player.vy -= 17 * dt; player.y += player.vy * dt; if (player.y < eye) { if (player.vy < 0 && player.y > eye - 0.5) { player.y += (eye - player.y) * Math.min(1, dt * 12); player.vy = 0; } else { player.y = eye; player.vy = 0; } } }
  }
  applyCam(dt);
  { const uw = !player.fly && player.swim && player.y < 0.05; if (uw !== uwNow) { uwNow = uw; $('uw').classList.toggle('hidden', !uw); scene.fog.density = uw ? 0.03 : FOG0; scene.fog.color.set(uw ? 0x1f6f9a : FOGC); if (!uw) scene.fog.color.copy(FOGC); } }
  sun.position.set(player.x + SUN_DIR.x * 500, SUN_DIR.y * 500, player.z + SUN_DIR.z * 500); sun.target.position.set(player.x, 0, player.z);
  sky.position.set(player.x, 0, player.z); { const p = 80000 / 6500; ground.position.set(Math.round(player.x / p) * p, 0, Math.round(player.z / p) * p); skyMat.uniforms.time.value = t0; }
  { const near = []; for (const t of tiles.values()) if (t.props) { near.push(t.props); t.props.userData.update?.(dt, player.x, player.z); } if (frame % 15 === 0) updateSignals(near, t0); }
  if (manifest && frame % 20 === 0) wantTiles(player.x, player.z, player.fly && player.y > 300 ? Q.R + 1 : Q.R);
  if (frame % 2 === 0) pump();
  if (!intro && !hideUI && frame % 6 === 0) { drawCompass(); $('mode').textContent = drive ? 'Conduciendo' : player.fly ? `Volando · ${flySpeed | 0} m/s` : player.swim ? (player.y < 0.05 ? 'Buceando' : 'Nadando') : player.crouch ? 'Agachado' : player.running ? 'Corriendo' : player.moving ? 'Caminando' : 'Quieto'; if (DEBUG) $('coords').textContent = `x ${player.x | 0}  z ${player.z | 0}  alt ${player.y.toFixed(0)} m`; if (frame % 30 === 0) updatePlace(); }
  if (!hideUI && (Math.hypot(player.x - lastMini[0], player.z - lastMini[1]) > 8 || Math.abs(player.yaw - lastMini[2]) > 0.05)) { drawMini(); lastMini = [player.x, player.z, player.yaw]; }
  if (frame % 6 === 0) { updateStats(player, frame); const hit = !drive && !player.fly && !intro ? carsNear(player.x, player.z, 4.5) : null; $('prompt').classList.toggle('hidden', !hit); if (hit) $('prompt').textContent = touchMode ? 'Tocá «Subir» para conducir' : 'E · subir al auto'; $('bCar').classList.toggle('on', !!hit || !!drive); $('bCarT').textContent = drive ? 'Bajar' : 'Subir'; }
  renderer.render(scene, camera);
}
$('go').disabled = true;
loadManifest().then(async () => {
  wantTiles(965, 320, 2); while (queue.length || pending.size) { await pump(); await new Promise(r => setTimeout(r, 0)); }
  $('load').textContent = `${tiles.size} sectores cargados`; $('goTxt').textContent = 'Explorar'; $('go').disabled = false; updatePlace();
});
$('go').onclick = () => { document.body.classList.remove('intro'); intro = false; started = true; $('intro').classList.add('hidden'); player.fly = false; player.x = 965; player.z = 380; player.y = 1.7; player.yaw = 0; player.pitch = 0; if (!touchMode) canvas.requestPointerLock?.(); else { $('touch').classList.remove('hidden'); toggleFS(); } };
{ const qb = $('qual'); qb.innerHTML = LEVELS.map((l, i) => `<button data-q="${i}" class="${i === QI ? 'on' : ''}">${l.name}</button>`).join(''); qb.onclick = e => { const b = e.target.closest('button'); if (b && +b.dataset.q !== QI) setQuality(+b.dataset.q); }; }
$('modeBtn').onclick = () => setTouchMode(!touchMode);
setTouchMode(touchMode); initUI();
$('hud').classList.remove('hidden');
window.__friveka = { player, tiles, scene, camera, renderer, startExplore: () => $('go').onclick(), setIntro: v => { intro = v; } };
loop();
