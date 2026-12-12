import * as THREE from 'three';
import { mergeGeometries } from '../vendor/BufferGeometryUtils.js';
import { Q, QI, LEVELS, setQuality } from './quality.js';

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
import { buildProps, updateSignals } from './props.js';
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
    if (t.props) for (const c of t.props.userData.cars) { const dx = x - c.x, dz = z - c.z; if (dx * dx + dz * dz > 9) continue; const ch = Math.cos(c.h), sh = -Math.sin(c.h); for (const o of [-1.15, 1.15]) { const ex = x - (c.x + ch * o), ez = z - (c.z + sh * o); if (ex * ex + ez * ez < 1.1) return true; } }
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
  } else {
    let fw = (keys.KeyW || keys.ArrowUp ? 1 : 0) - (keys.KeyS || keys.ArrowDown ? 1 : 0) + joy.y, st = (keys.KeyD || keys.ArrowRight ? 1 : 0) - (keys.KeyA || keys.ArrowLeft ? 1 : 0) + joy.x;
    fw = Math.max(-1, Math.min(1, fw)); st = Math.max(-1, Math.min(1, st));
    const run = keys.ShiftLeft || keys.ShiftRight || runBtn; const crouch = !player.fly && (keys.KeyC || downBtn); player.crouch = crouch; const sp = player.fly ? flySpeed * (run ? 4 : 1) : (crouch ? 2.2 : run ? 14 : 5.5);
    player.running = !player.fly && run && (fw || st) && !crouch; player.moving = !!(fw || st);
    const sy = Math.sin(player.yaw), cy = Math.cos(player.yaw); let dx = -sy * fw + cy * st, dz = -cy * fw - sy * st; const L = Math.hypot(dx, dz) || 1;
    if (fw || st) { if (player.fly) { const cp = Math.cos(player.pitch); const fx = -sy * cp * fw, fz = -cy * cp * fw, fy = Math.sin(player.pitch) * fw; player.x += (fx + cy * st) * sp * dt; player.z += (fz - sy * st) * sp * dt; player.y += fy * sp * dt; } else { const feet = player.y - 1.7; const mx = dx / L * sp * dt, mz = dz / L * sp * dt; if (!blocked(player.x + mx, player.z, feet)) player.x += mx; if (!blocked(player.x, player.z + mz, feet)) player.z += mz; } }
    if (player.fly) { if (keys.Space || upBtn) player.y += sp * 0.6 * dt; if (keys.KeyC || downBtn) player.y -= sp * 0.6 * dt; player.y = Math.max(2, Math.min(8000, player.y)); }
    else { const eye = crouch ? 1.0 : 1.7; if ((keys.Space || upBtn) && !crouch && player.y <= eye + 0.05) player.vy = 7.6; player.vy -= 17 * dt; player.y += player.vy * dt; if (player.y < eye) { if (player.vy < 0 && player.y > eye - 0.5) { player.y += (eye - player.y) * Math.min(1, dt * 12); player.vy = 0; } else { player.y = eye; player.vy = 0; } } }
  }
  applyCam(dt);
  sun.position.set(player.x + SUN_DIR.x * 500, SUN_DIR.y * 500, player.z + SUN_DIR.z * 500); sun.target.position.set(player.x, 0, player.z);
  sky.position.set(player.x, 0, player.z); { const p = 80000 / 6500; ground.position.set(Math.round(player.x / p) * p, 0, Math.round(player.z / p) * p); skyMat.uniforms.time.value = t0; }
  { const near = []; for (const t of tiles.values()) if (t.props) { near.push(t.props); t.props.userData.update?.(dt, player.x, player.z); } if (frame % 15 === 0) updateSignals(near, t0); }
  if (manifest && frame % 20 === 0) wantTiles(player.x, player.z, player.fly && player.y > 300 ? Q.R + 1 : Q.R);
  if (frame % 2 === 0) pump();
  if (!intro && !hideUI && frame % 6 === 0) { drawCompass(); $('mode').textContent = player.fly ? `Volando · ${flySpeed | 0} m/s` : player.crouch ? 'Agachado' : player.running ? 'Corriendo' : player.moving ? 'Caminando' : 'Quieto'; if (DEBUG) $('coords').textContent = `x ${player.x | 0}  z ${player.z | 0}  alt ${player.y.toFixed(0)} m`; if (frame % 30 === 0) updatePlace(); }
  if (!hideUI && (Math.hypot(player.x - lastMini[0], player.z - lastMini[1]) > 8 || Math.abs(player.yaw - lastMini[2]) > 0.05)) { drawMini(); lastMini = [player.x, player.z, player.yaw]; }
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
setTouchMode(touchMode);
$('hud').classList.remove('hidden');
window.__friveka = { player, tiles, scene, camera, renderer, startExplore: () => $('go').onclick(), setIntro: v => { intro = v; } };
loop();
