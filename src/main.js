import * as THREE from 'three';
import { mergeGeometries } from '../vendor/BufferGeometryUtils.js';
import { Q, QI, LEVELS, setQuality } from './quality.js';
import { initUI, updateStats, updateCtx } from './ui.js';
import { S, save } from './settings.js';
import * as AU from './audio.js';
import { buildFlagpole } from './plaza.js';
import { initVR } from './vr.js';
import { roadQuery, speedLimit, createLaw } from './law.js';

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
import { iniciarModelos, actualizarModelos } from './models.js';
import { T, buildTile, inPoly } from './city.js';
import { loadInteriors, staffUpdate, staffNear, specAt, tillAt, allSpecs } from './ix/index.js';
import { initEcon, tickEcon, speedMul, pay, earn, ask, addCar, E as ECO, fmtMoney, mails, markMailsSeen, unreadMails, applyBrand, applyBrandWeb, resetAll, brandState, applyUber, applyUberNow, uberDriverOk, addInfraction, saveEco, openHeladera } from './econ.js';
import { BRANDS, brandByDomain, pageHtml, govHtml } from './web.js';
import { createUber, fareFor } from './uber.js';
import * as FIGHT from './fight.js';
import { initPeople, updatePeople, spawnPerson } from './people.js';
import { loadRoads, findRoute, progress } from './route.js';
import { loadAddr, addressOf, nearestStreet, crossings } from './addr.js';
import { createAccident } from './accident.js';
import { createHome } from './home.js';
import { buildWelcome } from './welcome.js';
import { buildProps, updateSignals, makeCar, CAR_LEN, sigClock, LIGHTS, stOf } from './props.js';
const { sky, sun, ground, SUN_DIR, skyMat } = initGfx(scene, renderer, COARSE);
try { await iniciarModelos(scene, renderer); } catch (e) { console.warn('modelos nuevos no disponibles', e); }

// ---- carga de teselas ----
const tiles = new Map(); let manifest = null; const queue = []; const pending = new Set();
async function loadManifest() { manifest = await (await fetch('./data/world/manifest.json')).json(); await Promise.all([loadInteriors(), loadAddr().catch(e => console.warn('addr', e))]); }
function wantTiles(px, pz, R) {
  const ci = Math.floor(px / T), cj = Math.floor(pz / T);
  for (let i = ci - R; i <= ci + R; i++) for (let j = cj - R; j <= cj + R; j++) {
    const k = i + '_' + j; if (!manifest.tiles[k] || tiles.has(k) || pending.has(k)) continue; pending.add(k); queue.push([i, j, k]);
  }
  for (const t of tiles.values()) { const near = Math.abs(t.i - ci) <= 1 && Math.abs(t.j - cj) <= 1; if (near && !t.props) { t.props = buildProps(t.data, t.i * T, t.j * T, Q.props); scene.add(t.props); } else if (!near && t.props) { scene.remove(t.props); t.props.userData.quitar?.(); t.props.traverse(o => o.dispose?.()); t.props = null; } }
  for (const [k, t] of tiles) { if (Math.abs(t.i - ci) > R + 1 || Math.abs(t.j - cj) > R + 1) { if (t.props) { scene.remove(t.props); t.props.userData.quitar?.(); } scene.remove(t.grp); t.grp.traverse(o => o.geometry && o.geometry.dispose()); tiles.delete(k); } }
}
function rebuildTile(k) { const t = tiles.get(k); if (!t) return; scene.remove(t.grp); t.grp.traverse(o => o.geometry && o.geometry.dispose()); const grp = buildTile(t.data); grp.position.set(t.i * T, 0, t.j * T); scene.add(grp); t.grp = grp; t.cols = grp.userData.cols; }
async function pump() {
  if (!queue.length) return; const [i, j, k] = queue.shift();
  try { const data = await (await fetch(`./data/world/tiles/${k}.json`)).json(); data.i = i; data.j = j; const grp = buildTile(data); grp.position.set(i * T, 0, j * T); scene.add(grp); tiles.set(k, { i, j, grp, data, cols: grp.userData.cols }); } catch (e) { console.warn('tesela', k, e); }
  pending.delete(k);
}

// ---- colisiones (edificios y árboles) ----
let hitObj = null;
function blocked(x, z, feet, noPol) { if (window.__inApt) return false;
  hitObj = null;
  const ci = Math.floor(x / T), cj = Math.floor(z / T);
  for (let i = ci - 1; i <= ci + 1; i++) for (let j = cj - 1; j <= cj + 1; j++) {
    const t = tiles.get(i + '_' + j); if (!t) continue; const lx = x - i * T, lz = z - j * T;
    for (const [x0, x1, z0, z1, f, h, y0] of t.cols) { if (lx < x0 - 0.3 || lx > x1 + 0.3 || lz < z0 - 0.3 || lz > z1 + 0.3 || feet > h - 0.2 || (y0 && feet + 1.7 < y0)) continue; if (inPoly(lx, lz, f, 0.45)) { hitObj = null; return true; } }
    if (t.props) for (const c of t.props.userData.cars) { if (c.gone) continue; const dx = x - c.x, dz = z - c.z; if (dx * dx + dz * dz > 9) continue; const ch = Math.cos(c.h), sh = -Math.sin(c.h); for (const o of [-1.15, 1.15]) { const ex = x - (c.x + ch * o), ez = z - (c.z + sh * o); if (ex * ex + ez * ez < 1.1) { hitObj = c; return true; } } }
    if (t.props) for (const p of t.props.userData.trees) { const dx = x - p[0], dz = z - p[1]; if (dx * dx + dz * dz < 0.55) { hitObj = null; return true; } }
    if (t.props) for (const b of t.props.userData.balls) { const dx = x - b.x, dz = z - b.z; if (dx * dx + dz * dz < 0.7) { hitObj = null; return true; } }
  }
  for (const c of myCars) { if (drive && c === drive.car) continue; const dx = x - c.x, dz = z - c.z; if (dx * dx + dz * dz > 9) continue; const ch = Math.cos(c.h), sh = -Math.sin(c.h); for (const o of [-1.15, 1.15]) { const ex = x - (c.x + ch * o), ez = z - (c.z + sh * o); if (ex * ex + ez * ez < 1.1) { hitObj = c; return true; } } }
  if (!noPol && law) for (const c of law.cars) { if (drive && c.police === 2) continue; const dx = x - c.x, dz = z - c.z; if (dx * dx + dz * dz > 9) continue; const ch = Math.cos(c.h), sh = -Math.sin(c.h); for (const o of [-1.15, 1.15]) { const ex = x - (c.x + ch * o), ez = z - (c.z + sh * o); if (ex * ex + ez * ez < 1.1) { hitObj = c; return true; } } }
  return false;
}
// movimiento a pie en sub-pasos (no atraviesa paredes finas/oblicuas aunque haya lag ni al rozarlas en diagonal)
function walkMove(mx, mz, feet) { if (APT.active) { APT.walk(mx, mz); return; } const n = Math.max(1, Math.ceil(Math.hypot(mx, mz) / 0.2)), sx = mx / n, sz = mz / n;
  for (let k = 0; k < n; k++) { const ox = player.x, oz = player.z; let nx = ox, nz = oz; if (!blocked(ox + sx, oz, feet)) nx = ox + sx; if (!blocked(nx, oz + sz, feet)) nz = oz + sz; if ((nx !== ox || nz !== oz) && blocked(nx, nz, feet)) { nx = ox; nz = oz; } player.x = nx; player.z = nz; if (nx === ox && nz === oz) break; } }
// ---- autos conducibles ----
const myCars = []; let drive = null;
function carsNear(x, z, r) { let best = null, bd = r * r;
  for (const t of tiles.values()) if (t.props) for (const c of t.props.userData.cars) { if (c.gone) continue; const d = (c.x - x) ** 2 + (c.z - z) ** 2; if (d < bd) { bd = d; best = { c, t, mine: false }; } }
  for (const m of myCars) { if (drive && m === drive.car) continue; const d = (m.x - x) ** 2 + (m.z - z) ** 2; if (d < bd) { bd = d; best = { c: m, mine: true }; } }
  return best; }
function enterCar(hit) { let car;
  if (hit.mine) car = hit.c; else { const c = hit.c; hit.t.props.userData.take(c); const g = makeCar(c.k, c.col); scene.add(g); car = { x: c.x, z: c.z, h: c.h, k: c.k, mesh: g, v: 0, len: CAR_LEN[c.k], cond: 100 }; g.position.set(car.x, 0, car.z); g.rotation.y = car.h; myCars.push(car); if (myCars.length > 6) { const o = myCars.shift(); scene.remove(o.mesh); } }
  drive = { car, camH: car.h }; player.fly = false; player.swim = false; player.vy = 0; blink = 0; blinkLights(car, 0); document.body.classList.add('driving'); $('speedo').classList.remove('hidden'); }
function exitCar() { const c = drive.car; const sx = Math.sin(c.h), sz = Math.cos(c.h); let ok = false;
  for (const k of [2.9, -2.9, 4.2, -4.2]) { const x = c.x + sx * k, z = c.z + sz * k; if (!blocked(x, z, 0) && !waterAt(x, z)) { player.x = x; player.z = z; ok = true; break; } }
  if (!ok) { player.x = c.x + sx * 3; player.z = c.z + sz * 3; }
  player.y = 1.7; player.vy = 0; player.yaw = c.h - Math.PI / 2; player.pitch = 0; c.v = 0; blink = 0; blinkLights(c, 0); setSignal(0); AU.engine(false); drive = null; document.body.classList.remove('driving'); $('speedo').classList.add('hidden'); }
// autos ajenos: estacionados = con llave (se pueden comprar); andando = tienen conductor que se baja a pegarte
function carPrice(c) { return 9000 + 2500 * (c.k || 0); }
function strangerCar(hit) { const c = hit.c;
  if (c.path) { c.stun = 40; c.v = 0; const sx = Math.sin(c.h), sz = Math.cos(c.h), p = spawnPerson(c.x + sx * 2.3, c.z + sz * 2.3, 0); const ins = ['¡¿Qué hacés con mi auto?!', '¡Salí de ahí, ladrón!', '¡Te voy a arreglar!'];
    p.say('😡 ' + ins[Math.floor(Math.random() * ins.length)], 3); toast('🚗💢 ¡El conductor se bajó furioso!');
    p.goto(player.x, player.z, null, 3.4); setTimeout(() => { if (p.dead) return; p.o.x = p.o.x; FIGHT.punch({ o: p.o, off: [0, 0], x: p.o.x, z: p.o.z }, player.x, player.z); p.say('¡Vení para acá!', 3); }, 1800);
    const gone = setInterval(() => { if (p.dead) { clearInterval(gone); return; } if (!p.o.fight && Math.hypot(p.o.x - player.x, p.o.z - player.z) > 40) { p.remove(); clearInterval(gone); } }, 4000); return; }
  const pr = carPrice(c); toast('🔒 Auto cerrado con llave');
  ask('🚗 Comprar auto', `El dueño lo vende por <b>${fmtMoney(pr)}</b>. Tu dinero: ${fmtMoney(ECO.money)}.`, 'Comprar', () => { if (!pay(pr)) { toast('💸 No te alcanza la plata'); return; } hit.t.props.userData.take(c); const car = spawnOwn(c.k, c.col, c.x, c.z, c.h); addCar(c.k, c.col); toast('🔑 ¡Es tuyo! Subite con E.'); enterCar({ mine: true, c: car }); }); }
function spawnOwn(k, col, x, z, h) { const g = makeCar(k, col); scene.add(g); const car = { x, z, h, k, col, mesh: g, v: 0, len: CAR_LEN[k], cond: 100, own: true }; g.position.set(x, 0, z); g.rotation.y = h; myCars.push(car); return car; }
function toggleCar() { if (!started || intro) return; if (!drive && APT.interact()) return; if (drive && drive.passenger) { if (Math.abs(drive.car.v) > 1) { toast('🚖 Esperá a que el auto frene para bajarte.'); return; } UB.passengerExit(); exitCar(); $('speedo').classList.add('hidden'); return; } if (!drive && boardUber()) return; if (drive) exitCar(); else if (S.banUntil > Date.now()) { const r = Math.ceil((S.banUntil - Date.now()) / 1000); toast(`🚫 Estás inhabilitado para usar autos: faltan ${Math.floor(r / 60)}:${String(r % 60).padStart(2, '0')}`); } else { const hit = carsNear(player.x, player.z, window.FRIVEKA_VR ? 14 : 4.5); if (hit && hit.mine && hit.c.broken) toast('🔧 Ese auto está roto por el desgaste.'); else if (hit && hit.mine) enterCar(hit); else if (hit) strangerCar(hit); else toast(window.FRIVEKA_VR ? 'No hay autos cerca (menos de 14 m). Acercate y apretá B.' : 'No hay autos cerca. Acercate a uno y tocá Subir (E).'); } }
function carHit(c, x, z) { const fx = Math.cos(c.h), fz = -Math.sin(c.h), sx = Math.sin(c.h), sz = Math.cos(c.h), L = c.len * 0.95;
  for (const [a, b] of [[0, 0], [L, 0], [-L, 0], [L, 0.85], [L, -0.85], [-L, 0.85], [-L, -0.85]]) { const px = x + fx * a + sx * b, pz = z + fz * a + sz * b; if (blocked(px, pz, 0)) return true; if (waterHit(px, pz)) { hitObj = null; return true; } }
  return false; }
let turnAcc = 0, turnT = 0; const blinkRecent = { '-1': 0, '1': 0 };
let blink = 0, blinkH = 0, blinkT = 0, blinkOn = false, shakeT = 0, shakeA = 0, lawMsgT = 0, crashCd = 0;
function blinkLights(car, on) { const b = car.mesh.userData.blk; if (!b) return; for (const m of b.L) m.visible = on && blink === -1; for (const m of b.R) m.visible = on && blink === 1; }
function setSignal(on) { $('sigL').classList.toggle('on', !!on && blink === -1); $('sigR').classList.toggle('on', !!on && blink === 1); }
function toggleBlink(d) { if (!drive) return; blink = blink === d ? 0 : d; blinkH = drive.car.h; blinkT = 0; blinkOn = false; if (!blink) { blinkLights(drive.car, 0); setSignal(0); } AU.sfx.tick(true); }
function autoDeny(msg) { if (lawMsgT <= 0) { toast('🚦 ' + msg); lawMsgT = 3; } }
function laneLat(q, x, z, h) { const hx = Math.cos(h), hz = -Math.sin(h); return (x - q.cx) * -hz + (z - q.cz) * hx; }
function driveStep(dt) { const c = drive.car; lawMsgT -= dt; crashCd -= dt;
  let thr = (keys.KeyW || keys.ArrowUp ? 1 : 0) - (keys.KeyS || keys.ArrowDown ? 1 : 0) + (touchMode ? 0 : joy.y) + (accBtn ? 1 : 0), st = (keys.KeyD || keys.ArrowRight ? 1 : 0) - (keys.KeyA || keys.ArrowLeft ? 1 : 0) + joy.x;
  thr = Math.max(-1, Math.min(1, thr)); st = Math.max(-1, Math.min(1, st));
  let pedalBrake = brkBtn; if (brkBtn && c.v < 0.4 && !accBtn) { thr = -0.7; pedalBrake = false; }
  const auto = S.law === 'auto', q0 = roadQuery(tiles, T, c.x, c.z);
  const boost = auto ? 1 : (keys.ShiftLeft || keys.ShiftRight || runBtn) ? 1.35 : 1, hb = keys.Space || upBtn; let v = c.v;
  { // manual: al soltar el acelerador mantiene la velocidad; se frena de a poco
    if (thr > 0) v += (v < 0 ? 30 : 15) * thr * dt; else if (thr < 0) v -= (v > 0 ? 12 : 9) * -thr * dt;
    if (pedalBrake) v -= Math.sign(v) * Math.min(Math.abs(v), 12 * dt);
  }
  if (hb) v -= Math.sign(v) * Math.min(Math.abs(v), 38 * dt);
  if (c.broken) v = Math.sign(c.v) * Math.max(0, Math.abs(c.v) - 12 * dt); // roto: solo se frena, ni adelante ni marcha atrás
  if (c.cond === undefined) c.cond = 100; const wearK = (Math.max(...CAR_LEN) / c.len) ** 2; if (!c.broken) { c.cond = Math.max(0, c.cond - Math.abs(c.v) * dt / 1000 * 1.2 * wearK); if (c.cond <= 0) { c.broken = true; toast('🔧 El auto se rompió por el desgaste. Bajá y buscá otro.'); } }
  let vmax = ((q0 && q0.e < 3 && (q0.cls === 'motorway' || q0.cls === 'trunk')) ? 250 / 3.6 : 34) * boost * (c.broken ? 0 : 0.55 + 0.45 * c.cond / 100); if (auto && q0 && q0.e < 9) vmax = Math.min(vmax, speedLimit(q0.cls, q0.name) / 3.6);
  if (v > vmax) v = Math.max(vmax, Math.min(v, c.v) - 14 * dt); v = Math.max(-9, v);
  const h0 = c.h; c.h -= st * Math.sign(v) * Math.min(1, Math.abs(v) / 3) * 1.6 / (1 + Math.abs(v) / 16) * dt;
  { // ley: avisar los giros con el guiño
    blinkRecent['-1'] = Math.max(0, blinkRecent['-1'] - dt); blinkRecent['1'] = Math.max(0, blinkRecent['1'] - dt); if (blink) blinkRecent[blink] = 3;
    if (v > 3) { turnAcc += c.h - h0; turnT += dt; const side = turnAcc > 0 ? -1 : 1;
      if (auto && Math.abs(turnAcc) > 0.45 && blink !== side) { blink = side; blinkH = h0 - turnAcc; blinkT = 0; blinkOn = false; blinkRecent[side] = 3; }
      if (Math.abs(turnAcc) > 0.6) { if (!(blinkRecent[side] > 0)) law.infraction('Girar sin usar el guiño'); turnAcc = 0; turnT = 0; } }
    if (turnT > 2.5 || v <= 3) { turnAcc = 0; turnT = 0; } }
  const fx = Math.cos(c.h), fz = -Math.sin(c.h), nx = c.x + fx * v * dt, nz = c.z + fz * v * dt;
  const viol = (q, x, z) => { // infracción en un punto: [mensaje, gravedad] (null = en regla)
    if (!q) return ['Solo se puede circular por la calle', 99];
    if (q.park && q.e < 6) return null; // estacionamiento: se puede circular y estacionar en toda la playa
    if (q.n >= 2) return null; // cruces y calzadas anchas: sin restricciones
    const rta = /^Ruta /i.test(q.name || '');
    if (q.e > (rta ? 3 : 1.5)) return ['No se puede subir a la vereda (modo automático)', q.e];
    if (rta) return null; // rutas: dos manos y sin carriles marcados en el trazado
    const dot = (Math.cos(c.h) * q.dx - Math.sin(c.h) * q.dz) * Math.sign(v || 1);
    if (q.e < 0.4 && q.ow !== 0 && dot * q.ow < -0.8 && Math.abs(v) > 0.5) return ['Calle de sentido único: no se puede ir a contramano', 1];
    if (q.e < 0.4 && q.ow === 0 && q.w >= 10 && v > 0.5 && Math.abs(dot) > 0.7) { const lat = laneLat(q, x, z, c.h); if (lat < -1.2) return ['Mantenete en tu carril (modo automático)', -lat]; }
    return null; };
  const lawOk = (x, z) => { // automático: solo se bloquea si el movimiento EMPEORA una infracción (nunca te deja trabado)
    if (!auto) return true; const r = viol(roadQuery(tiles, T, x, z), x, z); if (!r) return true;
    const r0 = viol(q0, c.x, c.z); if (r0 && r[1] <= r0[1] + 0.02) return true; autoDeny(r[0]); return false; };
  const free = (x, z) => !carHit(c, x, z) && lawOk(x, z);
  if (free(nx, nz)) { c.x = nx; c.z = nz; }
  else { const ho = hitObj, wall = carHit(c, nx, nz);
    if (wall && Math.abs(v) > 4 && crashCd <= 0) { crash(c, ho, v); v = -v * 0.3; }
    else if (free(nx, c.z)) c.x = nx; else if (free(c.x, nz)) c.z = nz; else v = Math.abs(v) > 2 ? -v * 0.25 : v * 0.5; }
  c.v = v; c.mesh.position.set(c.x, 0, c.z); c.mesh.rotation.y = c.h; c.mesh.rotation.z = -st * Math.min(1, Math.abs(v) / 30) * 0.03;
  player.x = c.x; player.z = c.z; player.y = 1.7; player.moving = Math.abs(v) > 0.5; player.running = false; player.crouch = false; player.swim = false;
  if (blink) { blinkT += dt; const on = (blinkT * 2.5) % 1 < 0.5; if (on !== blinkOn) { blinkOn = on; blinkLights(c, on); setSignal(on); AU.sfx.tick(on); } let dh = c.h - blinkH; dh -= Math.PI * 2 * Math.round(dh / (Math.PI * 2)); if (Math.abs(dh) > 1.0 && blinkT > 1) { blink = 0; blinkLights(c, 0); setSignal(0); } }
  if (S.law === 'manual') law.check(dt, c, { x: c.x, z: c.z, v, h: c.h });
  AU.engine(true, v, thr); $('wheel').style.transform = `rotate(${joy.x * 100 + ((keys.KeyD || keys.ArrowRight ? 1 : 0) - (keys.KeyA || keys.ArrowLeft ? 1 : 0)) * 80}deg)`;
  $('speedo').textContent = Math.round(Math.abs(v) * 3.6) + ' km/h' + (q0 && S.law === 'auto' ? ` / ${speedLimit(q0.cls, q0.name)}` : '') + ` · 🔧${Math.round(c.cond)}%`; }
function crash(c, ho, v) { crashCd = 0.5; ACC.onCarCrash(c, ho, v); { const wk = (Math.max(...CAR_LEN) / c.len) ** 2; c.cond = Math.max(0, (c.cond ?? 100) - (3 + Math.min(1, Math.abs(v) / 22) * 14) * wk); } const k = Math.min(1, Math.abs(v) / 22); AU.sfx.crash(0.4 + k); shakeT = 0.5; shakeA = 0.15 + k * 0.5;
  if (ho) { if (ho.police) { ho.v = 0; ho.stuck = 0; } else if (ho.k !== undefined && !ho.mesh) { ho.stun = 4; } else if (ho.mesh) { ho.v = Math.sign(v) * Math.abs(v) * 0.5; } }
  if (Math.abs(v) > 16) toast('💥 ¡Choque!'); }
function driveCam(dt) { const c = drive.car; let dh = c.h - drive.camH; dh -= Math.PI * 2 * Math.round(dh / (Math.PI * 2)); drive.camH += dh * Math.min(1, dt * 3.2);
  const d = 7.2 + Math.abs(c.v) * 0.07, fx = Math.cos(drive.camH), fz = -Math.sin(drive.camH);
  player.yaw = drive.camH - Math.PI / 2; player.pitch = 0; let sx = 0, sy = 0; if (shakeT > 0) { shakeT -= dt; const a = shakeA * Math.max(0, shakeT / 0.5); sx = (Math.random() - .5) * a; sy = (Math.random() - .5) * a; }
  camera.position.set(c.x - fx * d + sx, 2.9 + Math.abs(c.v) * 0.015 + sy, c.z - fz * d + sx); camera.up.set(0, 1, 0); camera.lookAt(c.x + fx * 7, 1.3, c.z + fz * 7);
  const tf = 70 + Math.abs(c.v) * 0.7; fovNow += (tf - fovNow) * Math.min(1, dt * 4); if (Math.abs(camera.fov - fovNow) > 0.05) { camera.fov = fovNow; camera.updateProjectionMatrix(); } }
// ---- jugador ----
const player = { x: 300, y: 1.7, z: 200, yaw: 0.6, pitch: 0, fly: false, flyH: 120, vy: 0 };
let flySpeed = 90; const keys = {}; let intro = true; let hideUI = false;
const law = createLaw({ tiles, T, scene, makeCar, blocked: (x, z, f) => blocked(x, z, f, true), waterAt: waterHit, toast, sfx: AU.sfx, siren: AU.siren, hud: t => { const e = $('wanted'); e.textContent = t; e.classList.toggle('hidden', !t); }, mode: () => S.law, onBust });
function onBust() { law.clear(); AU.sfx.bust(); if (drive && drive.passenger) { try { UB.passengerExit(); } catch (e) { drive = null; document.body.classList.remove('driving'); } } else if (drive) exitCar(); S.banUntil = Date.now() + 180000; save(); toast('🚔 ¡Te atraparon! No podés usar autos durante 3 minutos'); }
const PLACES = [];
const HOME = [{ n: 'Capital (centro)', x: 965, z: 320, yaw: 0.6 }];

let bobT = 0, fovNow = 70, stepT = 0;
function applyCam(dt = 0.016) {
  if (drive) { driveCam(dt); return; }
  const walking = !player.fly && !intro && player.moving && player.y < 2;
  bobT += dt * (walking ? (player.running ? 12 : 7.5) : 0);
  const amp = walking ? (player.running ? 0.11 : 0.04) : 0;
  camera.position.set(player.x, player.y + Math.abs(Math.sin(bobT)) * amp, player.z);
  camera.rotation.order = 'YXZ'; camera.rotation.set(player.pitch, player.yaw, Math.sin(bobT) * amp * (player.running ? 0.05 : 0.02));
  const tf = player.running ? 84 : 70; fovNow += (tf - fovNow) * Math.min(1, dt * 6); if (Math.abs(camera.fov - fovNow) > 0.05) { camera.fov = fovNow; camera.updateProjectionMatrix(); }
}
addEventListener('keydown', e => { if (e.target.tagName === 'INPUT' && e.target.type !== 'range') return; keys[e.code] = true; if (!started) return;
  if (e.code === 'KeyQ') toggleBlink(-1); if (e.code === 'KeyR' && drive) toggleBlink(1); if (e.code === 'KeyB' && drive) AU.sfx.horn(); if (e.code === 'KeyP') togglePhone();
  if (e.code === 'KeyF') toggleFly();
  if (e.code === 'KeyH') { hideUI = !hideUI; $('hud').classList.toggle('hidden', hideUI); }
  const m = /^Digit([1-9])$/.exec(e.code); if (m && HOME[m[1] - 1]) tp(HOME[m[1] - 1]);
});
addEventListener('keyup', e => keys[e.code] = false);
addEventListener('keydown', e => { if (e.target.tagName === 'INPUT') return; if (e.code === 'KeyE') toggleCar(); });
addEventListener('wheel', e => { flySpeed = Math.min(2000, Math.max(10, flySpeed * (e.deltaY < 0 ? 1.15 : 0.87))); });
function tp(p) { player.x = p.x; player.z = p.z; player.yaw = p.yaw ?? player.yaw; if (!player.fly) player.y = 1.7; }
canvas.addEventListener('click', () => { if (!touchMode && started && !intro && document.pointerLockElement !== canvas) canvas.requestPointerLock?.(); });
addEventListener('mousemove', e => { if (document.pointerLockElement === canvas) { player.yaw -= e.movementX * 0.0022; player.pitch = Math.max(-1.5, Math.min(1.5, player.pitch - e.movementY * 0.0022)); } });
function waterAt(x, z) { return waterBed(x, z) !== 0; }
// puente: sobre una calle de autos el agua no frena ni hunde (rutas que cruzan lagos y arroyos)
function onBridge(x, z) { const q = roadQuery(tiles, T, x, z); return !!q && !q.park && q.e < 0.3; }
function waterHit(x, z) { return waterAt(x, z) && !onBridge(x, z); }
function waterBed(x, z) {
  const ci = Math.floor(x / T), cj = Math.floor(z / T); const t = tiles.get(ci + '_' + cj); if (!t) return 0;
  if (!t.water) { t.water = []; for (const a of t.data.a) if (a[1] === 'water') t.water.push(a[2]); t.rivers = t.data.r.filter(r => r[0] === 'river'); }
  const lx = x - ci * T, lz = z - cj * T;
  for (const f of t.water) if (inPoly(lx, lz, f, 0)) return -3.2;
  for (const [, w, , f] of t.rivers) for (let i = 0; i < f.length - 2; i += 2) { const ax = f[i], az = f[i + 1], dx = f[i + 2] - ax, dz = f[i + 3] - az, L = dx * dx + dz * dz; const u = L ? Math.max(0, Math.min(1, ((lx - ax) * dx + (lz - az) * dz) / L)) : 0; if (Math.hypot(lx - ax - u * dx, lz - az - u * dz) < w / 2) return -2.0; }
  return 0;
}
const FOG0 = scene.fog.density, FOGC = scene.fog.color.clone(); let uwNow = false;
const joy = { x: 0, y: 0, id: null }; let look = { id: null, x: 0, y: 0 }; let runBtn = false, upBtn = false, downBtn = false, accBtn = false, brkBtn = false;
const joyEl = $('joy'), knob = $('knob');
// volante real: se agarra y se gira (como uno de verdad); al soltarlo vuelve solo al centro
const wheel = { a: 0, last: 0 }, wheelEl = $('wheel'), LOCK = Math.PI * 2 * 1.5, FULL = LOCK; // tope a 1,5 vueltas por lado (3 de tope a tope, como un auto real)
const wAng = e => { const r = joyEl.getBoundingClientRect(); return Math.atan2(e.clientY - (r.top + r.height / 2), e.clientX - (r.left + r.width / 2)); };
function setWheel(a) { wheel.a = Math.max(-LOCK, Math.min(LOCK, a)); joy.x = Math.max(-1, Math.min(1, wheel.a / FULL)); joy.y = 0; if (wheelEl) wheelEl.style.transform = `rotate(${wheel.a}rad)`; }
function setJoy(e, start) {
  if (drive && S.steer !== 'joy') { const a = wAng(e); if (start) wheel.last = a; let d = a - wheel.last; d -= Math.PI * 2 * Math.round(d / (Math.PI * 2)); wheel.last = a; setWheel(wheel.a + d); return; }
  const r = joyEl.getBoundingClientRect(); let dx = (e.clientX - (r.left + r.width / 2)) / (r.width / 2), dy = (e.clientY - (r.top + r.height / 2)) / (r.height / 2); const l = Math.hypot(dx, dy); if (l > 1) { dx /= l; dy /= l; } joy.x = dx; joy.y = drive ? 0 : -dy; if (drive && wheelEl) wheelEl.style.transform = `rotate(${dx * 1.6}rad)`; knob.style.transform = `translate(${dx * 40}px,${dy * 40}px)`; }
joyEl.addEventListener('pointerdown', e => { joy.id = e.pointerId; try { joyEl.setPointerCapture(e.pointerId); } catch (_) {} setJoy(e, true); e.preventDefault(); });
joyEl.addEventListener('pointermove', e => { if (e.pointerId === joy.id) setJoy(e, false); });
const endJoy = e => { if (e.pointerId === joy.id) { joy.id = null; if (!drive || S.steer === 'joy') { joy.x = joy.y = 0; knob.style.transform = ''; if (drive && wheelEl) wheelEl.style.transform = ''; } } };
function wheelStep(dt) { if (drive && S.steer === 'joy') return; if (drive) { if (joy.id === null && wheel.a) { setWheel(Math.abs(wheel.a) < 0.02 ? 0 : wheel.a * Math.exp(-dt * 3.5)); } } else if (wheel.a) { wheel.a = 0; if (wheelEl) wheelEl.style.transform = ''; if (joy.id === null) joy.x = 0; } }
joyEl.addEventListener('pointerup', endJoy); joyEl.addEventListener('pointercancel', endJoy);
canvas.addEventListener('pointerdown', e => { if (e.pointerType === 'mouse' || !started || intro) return; look = { id: e.pointerId, x: e.clientX, y: e.clientY }; try { canvas.setPointerCapture(e.pointerId); } catch (_) {} });
canvas.addEventListener('pointermove', e => { if (e.pointerId !== look.id) return; player.yaw -= (e.clientX - look.x) * 0.0055; player.pitch = Math.max(-1.5, Math.min(1.5, player.pitch - (e.clientY - look.y) * 0.0055)); look.x = e.clientX; look.y = e.clientY; });
const endLook = e => { if (e.pointerId === look.id) look.id = null; };
canvas.addEventListener('pointerup', endLook); canvas.addEventListener('pointercancel', endLook);
function hold(el, on, off) { el.addEventListener('pointerdown', e => { on(); e.preventDefault(); }); for (const t of ['pointerup', 'pointercancel', 'pointerleave']) el.addEventListener(t, off); }
hold($('bAcc'), () => accBtn = true, () => accBtn = false); hold($('bBrk'), () => brkBtn = true, () => brkBtn = false);
hold($('bUp'), () => upBtn = true, () => upBtn = false); hold($('bDown'), () => downBtn = true, () => downBtn = false);
$('bRun').addEventListener('pointerdown', e => { e.preventDefault(); runBtn = !runBtn; $('bRun').classList.toggle('on', runBtn); });
$('bRun').addEventListener('click', e => e.preventDefault());
$('bCar').addEventListener('pointerdown', e => { e.preventDefault(); toggleCar(); });
function toggleFly() { if (drive) return; player.fly = !player.fly; if (player.fly) player.y = Math.max(player.y, 60); }
const noEmoji = s => String(s).replace(/[\p{Extended_Pictographic}\uFE0F\u200D]/gu, '').replace(/\s{2,}/g, ' ').trim();
function toast(t) { t = noEmoji(t); try { if (vr && vr.toast) vr.toast(t); } catch (_) {} const e = $('toast'); e.textContent = t; e.classList.remove('hidden'); setTimeout(() => e.classList.add('hidden'), 6000); }
function toggleFS() {
  const d = document, el = d.documentElement;
  if (d.fullscreenElement || d.webkitFullscreenElement) { (d.exitFullscreen || d.webkitExitFullscreen).call(d); return; }
  const f = el.requestFullscreen || el.webkitRequestFullscreen;
  if (f) { Promise.resolve(f.call(el)).then(() => { try { screen.orientation?.lock?.('landscape').catch(() => {}); } catch (_) {} }).catch(() => toast('No se pudo pasar a pantalla completa')); }
  else toast('Este navegador no permite pantalla completa en páginas web. Tocá Compartir → «Agregar a pantalla de inicio» y abrilo desde ahí.');
}
$('fs').addEventListener('click', toggleFS);
addEventListener('keydown', e => { if (e.target.tagName === 'INPUT') return; if (e.code === 'KeyG') toggleFS(); });
$('bBlkL').addEventListener('pointerdown', e => { e.preventDefault(); toggleBlink(-1); }); $('bBlkR').addEventListener('pointerdown', e => { e.preventDefault(); toggleBlink(1); }); $('bHorn').addEventListener('pointerdown', e => { e.preventDefault(); AU.sfx.horn(); });
// ---- minimapa ----
const mini = $('mini'), mg = mini.getContext('2d'); let lastMini = [1e9, 1e9, 0], streetName = '—';
const MCOL = { motorway: '#f6c26b', trunk: '#f6c26b', primary: '#f2d98a', secondary: '#e9e2c4', tertiary: '#dcd8cb', residential: '#c9c9c9', unclassified: '#b4b4b4', service: '#8e98a3', track: '#7a7f68', footway: '#7e8a94', pedestrian: '#bdb7a8', river: '#4b8fd0', runway: '#fff', taxiway: '#aaa' };
const CFG = S;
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
  if (trip && trip.route && CFG.mapRoute !== false) { const p = trip.route.pts; mg.strokeStyle = '#ffc928'; mg.lineWidth = 5 / sc; mg.lineJoin = 'round'; mg.beginPath(); const i0 = trip.pr ? Math.min(trip.pr.seg, p.length - 4) : 0; for (let i = i0; i < p.length; i += 2) mg[i > i0 ? 'lineTo' : 'moveTo'](p[i] - player.x, p[i + 1] - player.z); mg.stroke(); }
  if (trip) { let ox = trip.x - player.x, oz = trip.z - player.z; const d = Math.hypot(ox, oz), mr = (S / 2 - 14) / sc; if (d > mr) { ox *= mr / d; oz *= mr / d; } mg.fillStyle = '#ff3b3b'; mg.strokeStyle = '#fff'; mg.lineWidth = 3 / sc; mg.beginPath(); mg.arc(ox, oz, 8 / sc, 0, 7); mg.fill(); mg.stroke(); }
  if (CFG.mapNames !== false) { if (!DEST) loadDest(); else { mg.setTransform(1, 0, 0, 1, 0, 0); const cs = Math.cos(player.yaw), sn = Math.sin(player.yaw), used = []; mg.font = 'bold 10px system-ui, sans-serif'; mg.textAlign = 'center'; mg.textBaseline = 'middle'; mg.lineJoin = 'round'; let nl = 0;
    for (const d of DEST) { if (d.t === 'lugar' || d.t[0] === 'a' && d.t[1] === '_' || d.t === 'city' || d.t === 'village' || d.t === 'county') continue; const rx = d.x - player.x, rz = d.z - player.z; if (Math.abs(rx) > Rm || Math.abs(rz) > Rm) continue; const sx = S / 2 + (rx * cs - rz * sn) * sc, sy = S / 2 + (rx * sn + rz * cs) * sc; if ((sx - S / 2) ** 2 + (sy - S / 2) ** 2 > (S / 2 - 16) ** 2) continue;
      let nm = d.n.replace(/\s*[-–]?\s*Sector \d.*$/, '').replace(/ de Friveka$/, '').trim(); if (nm.length > 17) nm = nm.slice(0, 16) + '…'; if (used.some(u => Math.abs(u[0] - sx) < 44 && Math.abs(u[1] - sy) < 11)) continue; used.push([sx, sy]); if (++nl > 16) break;
      mg.fillStyle = '#ffd23f'; mg.beginPath(); mg.arc(sx, sy - 7, 2.2, 0, 7); mg.fill(); mg.strokeStyle = 'rgba(10,18,30,.9)'; mg.lineWidth = 3; mg.strokeText(nm, sx, sy); mg.fillStyle = '#fff'; mg.fillText(nm, sx, sy); } } }
  mg.restore(); mg.fillStyle = '#ffd23f'; mg.strokeStyle = '#13284a'; mg.lineWidth = 2; mg.beginPath(); mg.moveTo(S / 2, S / 2 - 11); mg.lineTo(S / 2 + 8, S / 2 + 8); mg.lineTo(S / 2, S / 2 + 4); mg.lineTo(S / 2 - 8, S / 2 + 8); mg.closePath(); mg.fill(); mg.stroke();
}

// ---- HUD: lugar y brújula ----
const DEBUG = /[?&]debug/.test(location.search); let PLACES2 = [], placeNow = '';
fetch('./data/world/places.json').then(r => r.json()).then(p => PLACES2 = p).catch(() => {});
function updatePlace() {
  let loc = null, ld = 1e12, cty = null, cd = 1e12; const rank = { city: 0, town: 0, village: 0 };
  for (const p of PLACES2) { const d = (p[1] - player.x) ** 2 + (p[2] - player.z) ** 2; if (p[3] in rank) { if (d < ld) { ld = d; loc = p; } } else if (p[3] === 'county' && d < cd) { cd = d; cty = p; } }
  const dept = cty ? 'DPTO. ' + cty[4].toUpperCase() : 'PROVINCIA DE FRIVEKA'; const name = loc && ld < 9000 * 9000 ? loc[4] : (cty ? 'Zona rural' : 'Provincia de Friveka');
  const q = roadQuery(tiles, T, player.x, player.z), street = q && q.name && q.e < 14 ? q.name : '';
  if (dept !== deptNow) { deptNow = dept; $('dept').textContent = dept; } if (name !== placeNow) { placeNow = name; $('place').textContent = name; } if (!DEBUG && street !== streetNow) { streetNow = street; $('coords').textContent = street; }
}
let deptNow = '', streetNow = '';
const cc = $('compass'), cg = cc.getContext('2d'); const CARD = { 0: 'N', 45: 'NE', 90: 'E', 135: 'SE', 180: 'S', 225: 'SO', 270: 'O', 315: 'NO' };
function drawCompass() {
  const W = cc.width, H = cc.height; cg.clearRect(0, 0, W, H); const hdg = ((-player.yaw * 180 / Math.PI) % 360 + 360) % 360, ppd = W / 150;
  cg.save(); cg.beginPath(); cg.roundRect(0, 6, W, H - 12, 14); cg.fillStyle = 'rgba(11,31,63,.58)'; cg.fill(); cg.strokeStyle = 'rgba(255,255,255,.2)'; cg.lineWidth = 2; cg.stroke(); cg.clip();
  cg.textAlign = 'center'; cg.textBaseline = 'middle';
  for (let a = Math.floor((hdg - 80) / 5) * 5; a <= hdg + 80; a += 5) { const x = W / 2 + (a - hdg) * ppd, k = ((a % 360) + 360) % 360; if (CARD[k] !== undefined) { cg.fillStyle = k === 0 ? '#ffd23f' : '#fff'; cg.font = '800 22px system-ui,sans-serif'; cg.fillText(CARD[k], x, H / 2 + 1); } else { cg.fillStyle = 'rgba(255,255,255,.55)'; cg.fillRect(x - 1, k % 15 === 0 ? H / 2 - 7 : H / 2 - 4, 2, k % 15 === 0 ? 14 : 8); } }
  cg.restore(); cg.fillStyle = '#ffd23f'; cg.beginPath(); cg.moveTo(W / 2 - 8, 0); cg.lineTo(W / 2 + 8, 0); cg.lineTo(W / 2, 11); cg.fill();
  $('nmark').style.transform = `translateX(-50%)`;
}
const flagpole = buildFlagpole(scene, 951, 558);
// ---- peces ----
const FISH = []; let fishIM = null;
{ const body = new THREE.SphereGeometry(0.5, 8, 6); body.scale(0.5, 0.17, 0.12); const tail = new THREE.ConeGeometry(0.14, 0.3, 4); tail.rotateZ(Math.PI / 2); tail.translate(-0.33, 0, 0); tail.scale(1, 1, 0.35);
  fishIM = new THREE.InstancedMesh(mergeGeometries([body, tail]), new THREE.MeshStandardMaterial({ roughness: 0.5, metalness: 0.2 }), 28); fishIM.frustumCulled = false; fishIM.visible = false; scene.add(fishIM);
  const pal = [0xff8a3c, 0xffd23f, 0x9ad0ff, 0xd8e4ee, 0xff5c7a, 0x7be0a6]; for (let i = 0; i < 28; i++) { FISH.push({ x: 0, y: 0, z: 0, h: Math.random() * 6.28, v: 0.6 + Math.random() * 1.1, ok: false, ph: Math.random() * 6 }); fishIM.setColorAt(i, new THREE.Color(pal[i % pal.length])); } }
const fD = new THREE.Object3D();
function updateFish(dt) {
  const on = !player.fly && player.swim && !intro; fishIM.visible = on; if (!on) return;
  for (let i = 0; i < FISH.length; i++) { const f = FISH[i];
    if (f.ok) { f.ph += dt * 7; f.h += Math.sin(f.ph * 0.3 + i) * dt * 0.8; f.x += Math.cos(f.h) * f.v * dt; f.z -= Math.sin(f.h) * f.v * dt; const b = waterBed(f.x, f.z); if (!b || (f.x - player.x) ** 2 + (f.z - player.z) ** 2 > 1600) f.ok = false; else f.y = Math.max(b + 0.4, Math.min(-0.4, f.y)); }
    if (!f.ok) { for (let k = 0; k < 6; k++) { const a = Math.random() * 6.28, d = 4 + Math.random() * 28, x = player.x + Math.cos(a) * d, z = player.z + Math.sin(a) * d, b = waterBed(x, z); if (b && b < -1.2) { f.x = x; f.z = z; f.y = b + 0.6 + Math.random() * (-b - 1.4); f.h = Math.random() * 6.28; f.ok = true; break; } } }
    if (!f.ok) { fD.position.set(0, -500, 0); fD.scale.setScalar(0.001); } else { fD.position.set(f.x, f.y, f.z); fD.rotation.set(0, f.h, Math.sin(f.ph) * 0.12); fD.scale.setScalar(1.2 + (i % 3) * 0.5); }
    fD.updateMatrix(); fishIM.setMatrixAt(i, fD.matrix); }
  fishIM.instanceMatrix.needsUpdate = true;
}
// ---- celular: Friveka Maps ----
const CATS = [['Todos', null], ['Ciudades', ['city', 'village', 'county']], ['Comisarías', ['police']], ['Salud', ['clinic', 'hospital', 'pharmacy', 'optician']], ['Educación', ['school', 'kindergarten', 'university', 'library']], ['Comercios', ['convenience', 'supermarket', 'mall', 'department_store', 'shoes', 'electronics', 'sports', 'bakery', 'books', 'clothes', 'hardware', 'garden_centre', 'fast_food', 'ice_cream', 'cafe', 'food_court', 'bank', 'atm']], ['Servicios', ['townhall', 'fire_station', 'fuel', 'bus_station', 'courthouse', 'community_centre', 'place_of_worship', 'recycling']], ['Ocio', ['cinema', 'theatre', 'arts_centre']], ['Otros lugares', ['lugar']]];
const TYPE_ES = { casa: 'Tu departamento', cruce: 'Intersección', city: 'Ciudad', village: 'Pueblo', county: 'Departamento', police: 'Comisaría', clinic: 'Clínica', hospital: 'Hospital', pharmacy: 'Farmacia', optician: 'Óptica', school: 'Escuela', kindergarten: 'Jardín', university: 'Universidad', library: 'Biblioteca', convenience: 'Kiosco', supermarket: 'Supermercado', mall: 'Shopping', department_store: 'Tienda', shoes: 'Zapatería', electronics: 'Electrónica', sports: 'Deportes', bakery: 'Panadería', books: 'Librería', clothes: 'Ropa', hardware: 'Ferretería', garden_centre: 'Vivero', fast_food: 'Comida rápida', ice_cream: 'Heladería', cafe: 'Café', food_court: 'Patio de comidas', bank: 'Banco', atm: 'Cajero', townhall: 'Municipalidad', fire_station: 'Bomberos', fuel: 'Estación de servicio', bus_station: 'Terminal', courthouse: 'Tribunales', community_centre: 'Centro comunitario', place_of_worship: 'Templo', recycling: 'Reciclaje', cinema: 'Cine', theatre: 'Teatro', arts_centre: 'Centro cultural', lugar: 'Lugar' };
const AREA_ES = { a_parking: 'Estacionamiento', a_park: 'Parque / plaza', a_barrio: 'Barrio', a_farm: 'Chacra', a_pitch: 'Cancha', a_cem: 'Cementerio', a_muni: 'Municipio', a_predio: 'Predio', a_ind: 'Zona industrial', a_dpto: 'Departamento (área)', a_otros: 'Otro', a_water: 'Lago / agua', a_wood: 'Bosque', a_sector: 'Sector', a_natural: 'Natural' };
Object.assign(TYPE_ES, AREA_ES);
let catsExt = false;
function extendCats() { if (catsExt || !DEST || !DEST.length) return; catsExt = true; const c = {}; for (const d of DEST) c[d.t] = (c[d.t] || 0) + 1; for (const t of Object.keys(c).sort((a, b) => c[b] - c[a])) CATS.push([(TYPE_ES[t] || t) + ' · ' + c[t], [t]]); }
let DEST = null, destLoad = null, phCat = 0, phSel = null, trip = null, beacon = null;
const norm = t => (t || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
// áreas con límites reales (cualquier área: barrios, sectores, municipios, parques, lagos, fincas, predios…): el viaje termina al ENTRAR en ellas
const pipF = (x, z, f) => { let c = false; const n = f.length / 2; for (let a = 0, b = n - 1; a < n; b = a++) { const x1 = f[2 * a], z1 = f[2 * a + 1], x2 = f[2 * b], z2 = f[2 * b + 1]; if ((z1 > z) !== (z2 > z) && x < (x2 - x1) * (z - z1) / (z2 - z1) + x1) c = !c; } return c; };
const pipA = (x, z, polys) => { for (const f of polys) if (pipF(x, z, f)) return true; return false; };
function nearEdge(x, z, polys) { let best = null, bd = 1e30; for (const f of polys) { const n = f.length / 2; for (let a = 0; a < n; a++) { const b = (a + 1) % n, ax = f[2 * a], az = f[2 * a + 1], dx = f[2 * b] - ax, dz = f[2 * b + 1] - az, L = dx * dx + dz * dz, u = L ? Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / L)) : 0, px = ax + dx * u, pz = az + dz * u, d = (px - x) ** 2 + (pz - z) ** 2; if (d < bd) { bd = d; best = [px, pz]; } } } return best; }
const cen = f => { let x = 0, z = 0; for (let i = 0; i < f.length; i += 2) { x += f[i]; z += f[i + 1]; } return [x / (f.length / 2), z / (f.length / 2)]; };
function polyFor(name, x, z, areas) { const c = areas.get(name); if (!c) return null; let best = null, bd = 1e30; for (const f of c) { if (pipF(x, z, f)) return [f]; const m = cen(f), d = (m[0] - x) ** 2 + (m[1] - z) ** 2; if (d < bd) { bd = d; best = f; } } return best ? [best] : null; }
const A_ES = { barrio: 'Barrio', sector: 'Sector', dpto: 'Departamento', muni: 'Municipio', park: 'Parque / plaza', pitch: 'Cancha', cem: 'Cementerio', farm: 'Finca', predio: 'Predio', ind: 'Zona industrial', water: 'Laguna / lago', wood: 'Bosque', parking: 'Estacionamiento', natural: 'Zona natural', otros: 'Área' };
for (const k in A_ES) TYPE_ES['a_' + k] = A_ES[k];
CATS[1][1].push('a_barrio', 'a_sector', 'a_muni', 'a_dpto'); CATS.splice(CATS.length - 1, 0, ['Áreas', Object.keys(A_ES).map(k => 'a_' + k)]);
function loadDest() { if (destLoad) return destLoad; destLoad = Promise.all([fetch('./data/world/places.json').then(r => r.json()), fetch('./data/world/pois.json').then(r => r.json()), fetch('./data/world/areas.json').then(r => r.json()).catch(() => []), fetch('./data/interiors.json').then(r => r.json()).catch(() => [])]).then(([pl, po, ar, ix]) => { DEST = [];
    const ENT = []; for (const e of ix) { if (e.kind === 'void' || !e.rect) continue; const ox = (e.tile ? e.tile[0] : 0) * 4000, oz = (e.tile ? e.tile[1] : 0) * 4000, r = e.rect, f = []; if (e.poly && e.poly.length >= 6) for (let i = 0; i < e.poly.length; i += 2) f.push(e.poly[i] + ox, e.poly[i + 1] + oz); else f.push(r[0] + ox, r[1] + oz, r[2] + ox, r[1] + oz, r[2] + ox, r[3] + oz, r[0] + ox, r[3] + oz); ENT.push({ b: [r[0] + ox, r[1] + oz, r[2] + ox, r[3] + oz], f, a: (r[2] - r[0]) * (r[3] - r[1]) }); }
    const entFor = (x, z) => { let best = null; for (const q of ENT) if (x >= q.b[0] - 3 && x <= q.b[2] + 3 && z >= q.b[1] - 3 && z <= q.b[3] + 3 && (!best || q.a < best.a)) best = q; return best ? [best.f] : null; }; const areas = new Map(); for (const [n, , f] of ar) (areas.get(n) || areas.set(n, []).get(n)).push(f);
    const sectors = []; for (let i = 1; i <= 8; i++) for (const f of areas.get('Sector ' + i) || []) sectors.push(f); const cnames = new Set();
    for (const p of pl) { let polys = null; if (p[3] === 'county') { polys = polyFor('Departamento ' + p[4], p[1], p[2], areas); cnames.add('Departamento ' + p[4]); } else if (p[3] === 'village') polys = polyFor('Municipio de ' + p[4], p[1], p[2], areas); else if (p[3] === 'city' && sectors.length) polys = sectors; DEST.push({ n: p[4], t: p[3], x: p[1], z: p[2], q: norm(p[4]), polys }); }
    for (const p of po) { if (p[1] === 'lugar' && areas.has(p[0])) continue; DEST.push({ n: p[0], t: p[1], x: p[2], z: p[3], q: norm(p[0]), polys: p[1] === 'lugar' ? null : entFor(p[2], p[3]) }); }
    for (const [n, k, f] of ar) { if (cnames.has(n)) continue; const c = cen(f); DEST.push({ n, t: 'a_' + k, x: c[0], z: c[1], q: norm(n), polys: [f] }); }
  }).catch(() => { DEST = []; }); return destLoad; }
const fmtD = d => d < 1000 ? Math.round(d / 10) * 10 + ' m' : (d / 1000).toFixed(1) + ' km';
const CASA = () => APT.home ? { n: '🏠 Casa', t: 'casa', x: APT.home.x, z: APT.home.z, q: 'casa', polys: null } : null;
function extraDest(q) { const out = []; const c = CASA(); if (c && (!q || 'casa'.includes(q) || 'hogar'.includes(q) || 'mi depto'.includes(q))) out.push(c); if (q && q.length > 3) for (const x of crossings(q, player.x, player.z)) out.push({ n: '✚ ' + x.n, t: 'cruce', x: x.x, z: x.z, q: norm(x.n), polys: null }); return out; }
function phRender() {
  if (!DEST) return; const q = norm($('phQ').value.trim()), cats = CATS[phCat][1];
  let list = DEST.filter(d => (!cats || cats.includes(d.t)) && (!q || d.q.includes(q) || norm(TYPE_ES[d.t] || '').includes(q))); if (!cats) list = extraDest(q).concat(list);
  for (const d of list) d.d = Math.hypot(d.x - player.x, d.z - player.z); list.sort((a, b) => (b.t === 'casa') - (a.t === 'casa') || (b.t === 'cruce') - (a.t === 'cruce') || a.d - b.d); const tot = list.length; list = list.slice(0, 60);
  const st0 = $('phList').scrollTop; $('phList').innerHTML = list.map((d, i) => `<button data-i="${i}" class="${phSel === d ? 'on' : ''}"><span>${d.n.replace(/</g, '&lt;')}<br><small>${TYPE_ES[d.t] || d.t}</small></span><small>${fmtD(d.d)}</small></button>`).join('') || '<p style="padding:14px;color:#5d6d88">Sin resultados</p>';
  $('phList').scrollTop = st0; $('phList')._l = list; $('phList').dataset.tot = tot; }
function phSelect(d) { phSel = d; $('phSel').classList.toggle('hidden', !d); if (d) { $('phName').textContent = d.n; $('phInfo').textContent = `${TYPE_ES[d.t] || ''} · a ${fmtD(Math.hypot(d.x - player.x, d.z - player.z))}`; let ad = ''; try { ad = addressOf(d.x, d.z); } catch (e) {} $('phAddr') && ($('phAddr').textContent = ad); } phRender(); }
setInterval(() => { if (!$('phone').classList.contains('hidden') && DEST) { if (phSel) $('phInfo').textContent = `${TYPE_ES[phSel.t] || ''} · a ${fmtD(Math.hypot(phSel.x - player.x, phSel.z - player.z))}`; phRender(); } }, 1000);
function togglePhone(v) { if (!started || intro) return; const el = $('phone'), open = v ?? el.classList.contains('hidden'); el.classList.toggle('hidden', !open); if (open) { try { document.exitPointerLock?.(); } catch (e) {} $('phChips').innerHTML = CATS.map((c, i) => `<button data-c="${i}" class="${i === phCat ? 'on' : ''}">${c[0]}</button>`).join(''); loadDest().then(() => { extendCats(); $('phChips').innerHTML = CATS.map((c, i) => `<button data-c="${i}" class="${i === phCat ? 'on' : ''}">${c[0]}</button>`).join(''); phRender(); }); } }
$('phoneBtn').onclick = () => togglePhone(); $('phClose').onclick = () => togglePhone(false);
$('phone').addEventListener('pointerdown', e => { if (e.target === $('phone')) togglePhone(false); });
$('phQ').addEventListener('input', phRender);
$('phChips').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; phCat = +b.dataset.c; for (const x of $('phChips').children) x.classList.toggle('on', x === b); phRender(); });
$('phList').addEventListener('click', e => { const b = e.target.closest('button'); if (b) phSelect($('phList')._l[+b.dataset.i]); });
const AREA_R = { city: 1800, village: 600 }; // áreas: el viaje termina al entrar (sin polígonos en los datos, se usa un radio)
function inArea(tp) { if (tp.t === 'county') { let b = null, bd = 1e18; for (const p of PLACES2) if (p[3] === 'county') { const d = (p[1] - player.x) ** 2 + (p[2] - player.z) ** 2; if (d < bd) { bd = d; b = p; } } return !!b && b[4] === tp.n; } return Math.hypot(tp.x - player.x, tp.z - player.z) < tp.r; }
function startTrip(d) { if (d.polys && pipA(player.x, player.z, d.polys)) { toast('📍 Ya estás en ' + d.n); return false; } const ne = d.polys ? nearEdge(player.x, player.z, d.polys) : null; trip = { n: d.n, x: ne ? ne[0] : d.x, z: ne ? ne[1] : d.z, r: d.polys ? 0 : AREA_R[d.t] || 0, t: d.t, polys: d.polys };  d = { ...d, x: trip.x, z: trip.z }; $('gName').textContent = d.n; $('gps').classList.remove('hidden'); if (!beacon) { beacon = new THREE.Mesh(new THREE.CylinderGeometry(2, 2, 500, 16, 1, true), new THREE.MeshBasicMaterial({ color: 0xffd23f, transparent: true, opacity: 0.4, depthWrite: false, fog: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending })); beacon.renderOrder = 50; scene.add(beacon); } beacon.position.set(d.x, 250, d.z); beacon.visible = true; lastMini = [1e9, 1e9, 0]; planRoute(true); return true; }

// ---- Friveka Maps: ruta por calles, recalculo si te desviás ----
let routeMesh = null, offT = 0, routeBusy = false;
function clearRouteViz() { if (routeMesh) { routeMesh.visible = false; } }
function buildRouteViz(r, w) {
  if (!r) { clearRouteViz(); return; } const p = r.pts, n = p.length / 2, pos = new Float32Array(n * 6), idx = [];
  for (let i = 0; i < n; i++) { const a = Math.max(0, i - 1), b = Math.min(n - 1, i + 1); let dx = p[2 * b] - p[2 * a], dz = p[2 * b + 1] - p[2 * a + 1]; const L = Math.hypot(dx, dz) || 1; dx /= L; dz /= L; const nx = -dz * w, nz = dx * w;
    pos.set([p[2 * i] + nx, 0.45, p[2 * i + 1] + nz, p[2 * i] - nx, 0.45, p[2 * i + 1] - nz], i * 6); if (i < n - 1) idx.push(2 * i, 2 * i + 1, 2 * i + 2, 2 * i + 1, 2 * i + 3, 2 * i + 2); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setIndex(idx);
  if (!routeMesh) { routeMesh = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color: 0xffc928, transparent: true, opacity: 0.9, depthWrite: false, fog: false, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 })); routeMesh.frustumCulled = false; routeMesh.renderOrder = 40; scene.add(routeMesh); } else { routeMesh.geometry.dispose(); routeMesh.geometry = g; } routeMesh.visible = S.route3d !== false;
}
async function planRoute(first) {
  if (!trip || routeBusy) return; routeBusy = true; const t = trip;
  try { await loadRoads(); if (trip !== t) return; const mode = drive ? 'car' : 'foot';
    if (t.polys && !first) { const ne = nearEdge(player.x, player.z, t.polys); if (ne) { t.x = ne[0]; t.z = ne[1]; if (beacon) beacon.position.set(ne[0], 250, ne[1]); } }
    const r = findRoute(player.x, player.z, t.x, t.z, mode); t.route = r; t.mode = mode; offT = 0; buildRouteViz(r, mode === 'car' ? 1.6 : 0.9);
    if (!r && first) toast('No encontré calles hasta allá: te guío en línea recta.');
  } catch (e) { console.warn('ruta', e); } finally { routeBusy = false; }
}
function routeTick(dt) {
  if (!trip || !trip.route) return null; const m = drive ? 'car' : 'foot'; const pr = progress(trip.route, player.x, player.z, m === 'car' ? 45 : 25);
  if (routeMesh && routeMesh.visible) routeMesh.geometry.setDrawRange((pr.seg / 2) * 6, Infinity);
  if (m !== trip.mode) { planRoute(false); return pr; }
  if (pr.off > (m === 'car' ? 38 : 28)) { offT += dt; if (offT > 1.6 && !routeBusy) { toast('🔄 Recalculando ruta…'); planRoute(false); } } else offT = 0;
  return pr;
}
function endTrip(msg) { if (typeof DR !== 'undefined' && (DR.state === 'toPickup' || DR.state === 'toDest')) { if (DR.person) { DR.person.remove(); DR.person = null; } DR.state = 'idle'; DR.req = null; DR.t = 20; if (!msg) msg = '🚖 Viaje de Uber cancelado'; } trip = null; clearRouteViz(); $('gps').classList.add('hidden'); if (beacon) beacon.visible = false; if (msg) { toast(msg); AU.sfx.arrive(); } lastMini = [1e9, 1e9, 0]; }
$('gStop').onclick = () => endTrip();
$('phGo').onclick = () => { if (!phSel) return; const ok = startTrip(phSel); togglePhone(false); if (ok) toast('🧭 Viaje iniciado hacia ' + phSel.n + '. Seguí la flecha.'); };
// ---- configuración ----
function buildSet() {
  const calidad = LEVELS.map((l, i) => `<button data-q="${i}" class="${i === QI ? 'on' : ''}">${l.name}</button>`).join('');
  $('setBody').innerHTML = `<h4>CALIDAD GRÁFICA</h4><div class="opts" id="sQ">${calidad}</div><p>Cambiarla recarga el juego.</p>
  <h4>REGULACIÓN DE TRÁNSITO</h4><div class="opts" id="sL"><button data-l="auto" class="${S.law === 'auto' ? 'on' : ''}">Regulación automática</button><button data-l="manual" class="${S.law === 'manual' ? 'on' : ''}">Regulación manual</button></div>
  <p id="sLd"></p>
  <h4>SONIDO</h4><label>Música <input type="range" id="sMu" min="0" max="1" step="0.05" value="${S.music}"></label><label>Efectos <input type="range" id="sFx" min="0" max="1" step="0.05" value="${S.fx}"></label>
  <h4>CONTROLES</h4><div class="opts"><button id="sTouch">${touchMode ? 'Táctiles (joystick)' : 'Teclado y mouse'} · cambiar</button><button id="sUI">Personalizar interfaz</button></div>
  <h4>PROGRESO</h4><div class="opts"><button id="sReset" style="background:#a33">🗑 Reiniciar todo el progreso al 100%</button></div>
  <h4>FRIVEKA MAPS Y MINIMAPA</h4><div class="opts" id="sMp"><button data-k="mapRoute" class="${S.mapRoute !== false ? 'on' : ''}">Ruta en el minimapa 2D</button><button data-k="route3d" class="${S.route3d !== false ? 'on' : ''}">Ruta amarilla en 3D</button><button data-k="mapNames" class="${S.mapNames !== false ? 'on' : ''}">Nombres de lugares en el minimapa</button></div>
  <h4>DIRECCIÓN DEL AUTO (TÁCTIL)</h4><div class="opts" id="sSt"><button data-s="wheel" class="${S.steer !== 'joy' ? 'on' : ''}">Volante real (varias vueltas)</button><button data-s="joy" class="${S.steer === 'joy' ? 'on' : ''}">Joystick simple</button></div><p>Volante real: girás en círculos y vuelve solo al soltar. Joystick simple: deslizás el dedo a izquierda/derecha.</p>`;
  $('sMp').onclick = e => { const b = e.target.closest('button'); if (!b) return; const k = b.dataset.k; S[k] = S[k] === false; save(); b.classList.toggle('on', S[k] !== false); if (k === 'route3d' && routeMesh) routeMesh.visible = S.route3d !== false && !!(trip && trip.route); lastMini = [1e9, 1e9, 0]; };
  $('sSt').onclick = e => { const b = e.target.closest('button'); if (!b) return; S.steer = b.dataset.s; save(); joy.x = 0; wheel.a = 0; if (wheelEl) wheelEl.style.transform = ''; for (const x of $('sSt').children) x.classList.toggle('on', x === b); };
  const d = () => $('sLd').textContent = S.law === 'auto' ? 'El juego cumple las leyes por vos: pone el guiño en cada giro, la velocidad se limita al máximo de la calle y no podés subir a la vereda, ir a contramano ni invadir el carril contrario. No hay policía.' : 'Conducís libre, pero rige la ley: si superás la velocidad, vas a contramano, rebasás invadís el carril contrario, subís a la vereda o girás sin guiño, te persigue la policía desde la comisaría más cercana (25 % más rápida que cualquier auto). Si te atrapan, no podés usar autos por un tiempo.';
  d();
  $('sQ').onclick = e => { const b = e.target.closest('button'); if (b && +b.dataset.q !== QI) setQuality(+b.dataset.q); };
  $('sL').onclick = e => { const b = e.target.closest('button'); if (!b) return; S.law = b.dataset.l; save(); if (S.law === 'auto' && law.wanted) law.clear('Modo automático: la persecución terminó'); for (const x of $('sL').children) x.classList.toggle('on', x === b); d(); };
  $('sMu').oninput = e => { S.music = +e.target.value; save(); AU.setVol(); }; $('sFx').oninput = e => { S.fx = +e.target.value; save(); AU.setVol(); };
  $('sReset').onclick = () => { if (confirm('¿Borrar TODO el progreso (dinero, autos, trabajos, mails, vetos)? No se puede deshacer.')) resetAll(); };
  $('sTouch').onclick = () => { setTouchMode(!touchMode); buildSet(); }; $('sUI').onclick = () => { openSet(false); $('cfgBtn').click(); $('cfgIntro')?.click(); };
}
function openSet(v) { $('set').classList.toggle('hidden', !v); if (v) { try { document.exitPointerLock?.(); } catch (e) {} AU.init(); buildSet(); } }
$('setIntro').onclick = () => openSet(true); $('setClose').onclick = () => openSet(false); $('set').addEventListener('pointerdown', e => { if (e.target === $('set')) openSet(false); });
$('cfgSet').onclick = () => { $('cfg').classList.add('hidden'); openSet(true); };
addEventListener('keydown', e => { if (e.code === 'Escape') { openSet(false); togglePhone(false); } });
addEventListener('pointerdown', () => AU.init()); addEventListener('keydown', () => AU.init());
// ---- bucle ----
function resize() { if (renderer.xr.isPresenting) return; const w = innerWidth, h = innerHeight; renderer.setSize(w, h, false); camera.aspect = w / h; camera.updateProjectionMatrix(); }
addEventListener('resize', resize); resize();

// ---- Uber + FMail (celular) ----
const carsAround = (x, z, r) => { const out = []; for (const t of tiles.values()) { const cs = t.props && t.props.userData.cars; if (!cs) continue; for (const c of cs) if (!c.gone && Math.abs(c.x - x) < r && Math.abs(c.z - z) < r) out.push(c); } for (const m of myCars) if (Math.abs(m.x - x) < r && Math.abs(m.z - z) < r) out.push(m); return out; };
const UB = createUber({ tiles, T, scene, makeCar, CAR_LEN, player, toast, money: () => ECO.money, fmt: fmtMoney, charge: n => { pay(Math.min(n, ECO.money)); }, carsAround, riding: () => !!(drive && drive.passenger),
  status: t => { const e = $('ubStat'); if (e) e.textContent = t; const g = $('gDist'); }, arrived: () => { if (drive && drive.passenger) exitCar(); }, rideEnd: () => { if (drive && drive.passenger) exitCar(); } });
window.__uber = UB;
function boardUber() { if (!UB.canBoard()) return false; if (!UB.board()) return true; drive = { car: UB.car, camH: UB.car.h, passenger: true }; player.fly = false; player.swim = false; player.vy = 0; toast('🚖 Viajás de pasajero. Tocá «Bajar» solo si hace falta.'); return true; }
let ubSel = null;
function ubRender() { if (!DEST) return; const q = norm($('ubQ').value.trim()); let list = extraDest(q).concat(DEST.filter(d => !q || d.q.includes(q))); for (const d of list) d.d = Math.hypot(d.x - player.x, d.z - player.z); list.sort((a, b) => (b.t === 'casa') - (a.t === 'casa') || (b.t === 'cruce') - (a.t === 'cruce') || a.d - b.d); list = list.slice(0, 40);
  $('ubList').innerHTML = list.map((d, i) => `<button data-i="${i}" class="${ubSel === d ? 'on' : ''}"><span>${d.n.replace(/</g, '&lt;')}<br><small>${TYPE_ES[d.t] || d.t}</small></span><small>${fmtD(d.d)}</small></button>`).join('') || '<p style="padding:14px;color:#5d6d88">Sin resultados</p>'; $('ubList')._l = list; }
function ubSelect(d) { ubSel = d; $('ubSel').classList.toggle('hidden', !d); if (d) { $('ubName').textContent = d.n; const dist = Math.hypot(d.x - player.x, d.z - player.z) * 1.3; $('ubInfo').textContent = `Tarifa estimada ${fmtMoney(fareFor(dist))} · ~${Math.max(1, Math.round(dist / 9 / 60))} min`; } ubRender(); }
function ubButtons() { const act = UB.state !== 'idle'; $('ubGo').classList.toggle('hidden', act); $('ubCancel').classList.toggle('hidden', !act); }
function phoneApp(a) { for (const k of ['maps', 'uber', 'chrome', 'mail']) $('app' + k[0].toUpperCase() + k.slice(1)).classList.toggle('hidden', k !== a); document.querySelectorAll('#phTabs button').forEach(b => b.classList.toggle('on', b.dataset.app === a));
  if (a === 'uber') loadDest().then(() => { ubRender(); ubButtons(); drvRender(); }); if (a === 'chrome') chRender(); if (a === 'mail') { renderMail(); markMailsSeen(); $('mailDot').classList.add('hidden'); $('phoneBtn').classList.remove('ping'); } }
function renderMail() { const L = mails(); $('mailList').innerHTML = L.length ? L.map(m => `<div class="ml ${m.ok ? 'ok' : 'no'}"><b>${m.subj.replace(/</g, '&lt;')}</b><small>${new Date(m.t).toLocaleString('es-AR')}</small><p>${m.body.replace(/</g, '&lt;')}</p>${m.go ? `<button data-go="${m.go.x},${m.go.z}" data-n="${m.go.n.replace(/"/g, '')}">📍 Ir con el GPS</button>` : ''}</div>`).join('') : '<p style="padding:14px;color:#5d6d88">No tenés mails. Si dejás currículums en locales, las respuestas llegan acá (tardan unos 5 minutos).</p>'; }
$('mailList').addEventListener('click', e => { const b = e.target.closest('[data-go]'); if (!b) return; const [x, z] = b.dataset.go.split(',').map(Number); togglePhone(false); startTrip({ n: b.dataset.n, x, z, t: 'shop' }); });
document.querySelectorAll('#phTabs button').forEach(b => b.onclick = () => phoneApp(b.dataset.app)); document.querySelectorAll('.phx').forEach(b => b.onclick = () => togglePhone(false));
$('ubQ').addEventListener('input', ubRender); $('ubList').addEventListener('click', e => { const b = e.target.closest('button[data-i]'); if (b && $('ubList')._l) ubSelect($('ubList')._l[+b.dataset.i]); });
$('ubGo').onclick = async () => { if (!ubSel) return; const ok = await UB.request(ubSel); ubButtons(); if (ok) togglePhone(false); }; $('ubCancel').onclick = () => { UB.cancel(); ubButtons(); };
setInterval(() => { if (unreadMails() > 0) { $('mailDot').classList.remove('hidden'); } if (!$('phone').classList.contains('hidden')) { if (!$('appMail').classList.contains('hidden')) renderMail(); ubButtons(); } }, 1500);

// ---- Chrome (webs de las franquicias) ----
function chRender() { const raw = $('chUrl').value.trim(); if (!raw) { $('chPage').innerHTML = '<div style="padding:18px;color:#34445f"><h3>🌐 Chrome</h3><p>Escribí la dirección de una franquicia para ver su web y postularte.</p><p style="opacity:.7;font-size:13px">Mirá todos los sitios en <b>www.friveka.ar</b>. Las cadenas internacionales terminan en <b>.com</b>, las nacionales en <b>.ar</b> y las provinciales en <b>.fri</b>.</p></div>'; return; }
  if (/^(https?:\/\/)?(www\.)?friveka\.ar\/?$/i.test(raw)) { $('chPage').innerHTML = govHtml(); return; }
  const b = brandByDomain(raw); if (!b) { $('chPage').innerHTML = '<div style="padding:22px;color:#34445f"><h3>😕 No se puede acceder a este sitio</h3><p>No encontramos <b>' + raw.replace(/</g, '&lt;') + '</b>. Revisá que esté bien escrita (¿.com, .ar o .fri?).</p></div>'; return; }
  $('chPage').innerHTML = pageHtml(b, brandState(b.id)); }
$('chGo').onclick = chRender; $('chUrl').addEventListener('keydown', e => { if (e.key === 'Enter') chRender(); });
$('chPage').addEventListener('click', e => { const b = e.target.closest('[data-ap]'); if (!b || b.dataset.busy) return; b.dataset.busy = 1; const id = b.dataset.ap; const box = document.createElement('div'); box.style.cssText = 'margin:10px 0;padding:10px;background:#fff;color:#222;border-radius:8px;font-weight:600'; b.after(box);
  const steps = ['🔎 Buscando tu currículum virtual…', '💼 Abriendo LinkedIn…', '📂 Buscando historial…']; let i = 0; box.textContent = steps[0];
  const iv = setInterval(() => { i++; if (i < steps.length) { box.textContent = steps[i]; return; } clearInterval(iv); const r = applyBrandWeb(id); box.textContent = !r ? 'No disponible.' : r.busy ? '⚠ Ya tenés un empleo: renunciá antes de postularte a otra cadena.' : r.ok ? '✅ ¡Aceptado!' + (r.local ? ' Te asignaron: ' + r.local + ' (mirá FMail).' : '') : '❌ Rechazado. No te van a contratar en ningún local de esta cadena.'; setTimeout(chRender, 3500); }, 1500); });

// ---- conductor de Uber ----
const DR = { on: false, state: 'idle', req: null, person: null, t: 20, infr0: 0 };
function drvRender() { const e = $('ubDrv'); if (!e) return; const d = ECO.drv;
  if (!d) e.innerHTML = '<b>🚗 Manejá con Uber</b><br><small>Te aceptan según tu historial de infracciones (' + (ECO.infr || 0) + ' hasta ahora).</small><button id="drvApply">Postularme como conductor</button>';
  else if (!d.done) e.innerHTML = '<b>🚗 Solicitud en revisión…</b><br><small>La respuesta llega por FMail.</small>';
  else if (!d.ok) e.innerHTML = '<b>🚫 Solicitud rechazada</b><br><small>Tenés ' + (ECO.infr || 0) + ' infracciones.</small><button id="drvApply">Volver a postularme</button>';
  else e.innerHTML = `<b>🟢 Sos conductor de Uber</b><br><small>Infracciones acumuladas: ${ECO.infr || 0}. ${DR.on ? 'Conectado: esperá pedidos manejando tu auto.' : ''}</small><button id="drvOn">${DR.on ? '⏸ Desconectarse' : '▶ Conectarse'}</button>`;
  const a = $('drvApply'); if (a) a.onclick = () => { if (a.dataset.busy) return; a.dataset.busy = 1; const st = ['🔎 Buscando tu licencia…', '💼 Abriendo LinkedIn…', '📂 Revisando tu historial de infracciones…']; let i = 0; e.insertAdjacentHTML('beforeend', '<div id="drvMsg" style="margin-top:8px;font-weight:600">' + st[0] + '</div>'); const iv = setInterval(() => { if (++i < st.length) { $('drvMsg').textContent = st[i]; return; } clearInterval(iv); const ok = applyUberNow(); $('drvMsg').textContent = ok ? '✅ ¡Aceptado como conductor!' : '❌ Rechazado: demasiadas infracciones (' + (ECO.infr || 0) + ').'; setTimeout(drvRender, 2500); }, 1500); }; const o = $('drvOn'); if (o) o.onclick = () => { DR.on = !DR.on; if (!DR.on) drvStop(); else DR.t = 8; drvRender(); toast(DR.on ? '🟢 Conectado: te van a llegar pedidos.' : '⏸ Desconectado'); }; }
function drvStop() { if (DR.person) { DR.person.remove(); DR.person = null; } const had = !!DR.req; DR.state = 'idle'; DR.req = null; if (trip && had) endTrip('Viaje cancelado'); }
function curbPoint(x, z) { const q = roadQuery(tiles, T, x, z); if (!q || q.e > 120) return [x, z]; let nx = -q.dz, nz = q.dx; if ((x - q.cx) * nx + (z - q.cz) * nz < 0) { nx = -nx; nz = -nz; } const off = (q.w || 8) / 2 + 2.5; return [q.cx + nx * off, q.cz + nz * off]; }
function drvNew() { if (!DEST || !DEST.length) { loadDest(); return; } const near = DEST.filter(d => { const k = Math.hypot(d.x - player.x, d.z - player.z); return k > 150 && k < 900 && !d.polys; }), far = DEST.filter(d => { const k = Math.hypot(d.x - player.x, d.z - player.z); return k > 700 && k < 3000 && !d.polys; }); if (!near.length || !far.length) return;
  const a = near[Math.floor(Math.random() * near.length)], b = far[Math.floor(Math.random() * far.length)]; const len = Math.hypot(b.x - a.x, b.z - a.z) * 1.25; const fare = Math.round((1200 + 0.4 * len) / 50) * 50; DR.state = 'offer';
  ask('🚖 Nuevo pedido de Uber', `Recoger en <b>${a.n}</b> y llevar a <b>${b.n}</b> (~${(len / 1000).toFixed(1)} km). Pago: <b>${fmtMoney(fare)}</b>.`, 'Aceptar', () => { if (!DR.on || DR.state !== 'offer') return; const ca = curbPoint(a.x, a.z), cb = curbPoint(b.x, b.z); DR.req = { a: { ...a, x: ca[0], z: ca[1] }, b: { ...b, x: cb[0], z: cb[1] }, fare }; DR.state = 'toPickup'; DR.person = spawnPerson(ca[0], ca[1], 0); DR.person.say('¡Acá estoy, Uber!', 999); startTrip({ n: 'Pasajero en ' + a.n, x: ca[0], z: ca[1] }); if (trip) trip.noEnd = true; toast('🧭 Seguí el GPS hasta el pasajero (en tu auto).'); }); setTimeout(() => { if (DR.state === 'offer') DR.state = 'idle'; DR.t = 25; }, 15000); }
function driverTick(dt) { if (!DR.on) return; if (DR.state === 'idle') { DR.t -= dt; if (DR.t <= 0 && drive && !drive.passenger) { DR.t = 40; drvNew(); } }
  if (DR.state === 'toDest' && DR.req && drive && !drive.passenger && Math.hypot(player.x - DR.req.b.x, player.z - DR.req.b.z) < 35) { const bad = (ECO.infr || 0) - DR.infr0; const pay0 = DR.req.fare; const p = bad >= 2 ? Math.round(pay0 / 2 / 50) * 50 : pay0; earn(p); toast(bad >= 2 ? `🚖 Llegaron, pero te infraccionaron ${bad} veces: calificación baja. Cobrás ${fmtMoney(p)}.` : `🚖 ¡Viaje completo! Cobraste ${fmtMoney(p)}.`); DR.state = 'idle'; if (trip) endTrip(); DR.req = null; DR.t = 20; if (DR.person) { DR.person.remove(); DR.person = null; } } }
// ---- policía: patrullaje ----
const PAT = { on: false, caught: 0, err: 0 }; const INF = ['Exceso de velocidad', 'Cruce en rojo', 'Contramano', 'Mal estacionado', 'Sin VTV', 'Luces apagadas']; let radarEl = null, radarT = 0, radarCar = null;
function recOf(c) { if (!c.rec) { const h = Math.abs(Math.sin(c.x * 12.9898 + c.z * 78.233)) * 43758.5453 % 1, n = h < 0.25 ? 3 + (h < 0.08 ? 1 : 0) : Math.floor(h * 3.2); c.rec = { n, list: INF.slice().sort(() => Math.random() - 0.5).slice(0, n), plate: String.fromCharCode(65 + (h * 26 | 0)) + String.fromCharCode(65 + (h * 677 % 26 | 0)) + ' ' + (100 + (h * 899 | 0)) + ' ' + String.fromCharCode(65 + (h * 17389 % 26 | 0)) + String.fromCharCode(65 + (h * 9731 % 26 | 0)), done: false }; } return c.rec; }
function patrolStart() { if (PAT.on) { toast('🚔 Ya estás de patrulla.'); return; } PAT.on = true; PAT.caught = 0; PAT.err = 0; const fx = -Math.sin(player.yaw), fz = -Math.cos(player.yaw); spawnOwn(0, 0xf6f6f6, player.x + fx * 5, player.z + fz * 5, Math.atan2(-fz, fx)); toast('🚔 Turno de patrulla: subite al patrullero y buscá autos con 3 o más infracciones. Detenelos con T.'); radarEnsure(); }
function radarEnsure() { if (!radarEl) { radarEl = document.createElement('div'); radarEl.id = 'radar'; document.body.appendChild(radarEl); } }
function patrolTick(dt) { if (!PAT.on) { if (radarEl) radarEl.style.display = 'none'; return; } radarT -= dt; if (radarT > 0) return; radarT = 0.4; radarEnsure(); const px = drive ? Math.cos(drive.car.h) : -Math.sin(player.yaw), pz = drive ? -Math.sin(drive.car.h) : -Math.cos(player.yaw); let best = null, bd = 1e9;
  for (const c of carsAround(player.x, player.z, 45)) { if (!c.path || c.gone || (c.rec && c.rec.done)) continue; const dx = c.x - player.x, dz = c.z - player.z, d = Math.hypot(dx, dz); if (d < bd && (dx * px + dz * pz) / (d || 1) > 0.2) { bd = d; best = c; } }
  radarCar = best && bd < 45 ? best : null; if (!radarCar) { radarEl.style.display = 'none'; return; } const r = recOf(radarCar); radarEl.style.display = 'block'; radarEl.className = r.n >= 3 ? 'red' : ''; radarEl.innerHTML = `📡 ${r.plate} · ${Math.round(bd)} m<br>${r.n ? r.n + ' infracciones: ' + r.list.join(', ') : 'Sin infracciones'}${r.n >= 3 ? '<br>🚨 BUSCADO' : ''}`; }
function extraAct() {
  if (PAT.on && radarCar && !radarCar.gone && radarCar.rec && !radarCar.rec.done && Math.hypot(radarCar.x - player.x, radarCar.z - player.z) < 9) return { label: `🚔 Detener ${radarCar.rec.plate} (T)`, run: () => { const c = radarCar, r = c.rec; r.done = true; c.stun = 90; c.v = 0;
    if (r.n >= 3) { PAT.caught++; earn(2000); toast(`🚔 ¡Detenido! ${r.n} infracciones. Cobrás $2.000 (${PAT.caught}/3).`); } else { PAT.err++; toast(`❌ Tenía solo ${r.n} infracción(es): no correspondía detenerlo (${PAT.err}/3 errores).`); }
    if (PAT.caught >= 3) { PAT.on = false; toast('🚔 Turno de patrulla completo. ¡Buen trabajo!'); } else if (PAT.err >= 3) { PAT.on = false; toast('🚔 Demasiados errores: te sacaron de la patrulla.'); } } };
  if (DR.on && DR.state === 'toPickup' && DR.req && drive && !drive.passenger && Math.hypot(DR.req.a.x - player.x, DR.req.a.z - player.z) < 14) return { label: '🚖 Subir al pasajero (T)', run: () => { if (DR.person) { DR.person.remove(); DR.person = null; } DR.state = 'toDest'; DR.infr0 = ECO.infr || 0; startTrip({ n: DR.req.b.n, x: DR.req.b.x, z: DR.req.b.z }); if (trip) trip.noEnd = true; toast('🚖 Pasajero a bordo. Llevalo al destino respetando las reglas.'); } };
  return null; }
{ const _inf = law.infraction; law.infraction = (w) => { if (drive && !drive.passenger && S.law === 'manual' && law.cool <= 0) addInfraction(); return _inf(w); }; }
setInterval(() => { if (started && !intro) { driverTick(1); patrolTick(0.4); } }, 1000);
const clock = new THREE.Clock(); let t0 = 0; let frame = 0;
const IS_VR = !!window.FRIVEKA_VR; let vr = null;
function loop() {
  if (!IS_VR) requestAnimationFrame(loop);
  const dt = Math.min(clock.getDelta(), 0.1); t0 += dt; frame++;
  if (intro) { // órbita cinematográfica sobre la Capital
    const a = t0 * 0.07; player.x = 965 + Math.sin(a) * 500; player.z = 320 + Math.cos(a) * 500; player.y = 190; player.yaw = a + Math.PI; player.pitch = -0.38;
  } else if (drive) { if (drive.passenger) { player.x = drive.car.x; player.z = drive.car.z; player.y = 1.7; const sp = $('speedo'); sp.classList.remove('hidden'); sp.textContent = Math.round(Math.abs(drive.car.v) * 3.6) + ' km/h · Uber'; } else driveStep(dt); } else {
    let fw = (keys.KeyW || keys.ArrowUp ? 1 : 0) - (keys.KeyS || keys.ArrowDown ? 1 : 0) + joy.y, st = (keys.KeyD || keys.ArrowRight ? 1 : 0) - (keys.KeyA || keys.ArrowLeft ? 1 : 0) + joy.x;
    fw = Math.max(-1, Math.min(1, fw)); st = Math.max(-1, Math.min(1, st)); if (ACC.down() || APT.busy) { fw = 0; st = 0; keys.Space = false; }
    const run = keys.ShiftLeft || keys.ShiftRight || runBtn; const crouch = !player.fly && (keys.KeyC || downBtn); player.crouch = crouch; const bed = player.fly ? 0 : waterBed(player.x, player.z), wat = bed !== 0 && !onBridge(player.x, player.z); if (wat && !player.swim) { AU.sfx.splash(); } player.swim = wat; const sp = player.fly ? flySpeed * (run ? 4 : 1) : (wat ? (run ? 4.2 : 2.6) : crouch ? 2.2 : run ? 14 : 5.5) * speedMul();
    player.running = !player.fly && run && (fw || st) && !crouch && !wat; player.moving = !!(fw || st);
    const sy = Math.sin(player.yaw), cy = Math.cos(player.yaw); let dx = -sy * fw + cy * st, dz = -cy * fw - sy * st; const L = Math.hypot(dx, dz) || 1;
    if (fw || st) { if (player.fly || wat) { const cp = Math.cos(player.pitch), uw3 = wat && player.y < 0.9; const k3 = uw3 ? cp : player.fly ? cp : 1; const fx = -sy * k3 * fw, fz = -cy * k3 * fw, fy = Math.sin(player.pitch) * fw; const mx = (fx + cy * st) * sp * dt, mz = (fz - sy * st) * sp * dt; if (player.fly) { player.x += mx; player.z += mz; player.y += fy * sp * dt; } else { const feet = player.y - 1.7; walkMove(mx, mz, feet); if (uw3 || fy > 0.2) player.vyIn = fy * sp; } } else { const feet = player.y - 1.7; const mx = dx / L * sp * dt, mz = dz / L * sp * dt; walkMove(mx, mz, feet); } }
    if (player.fly) { if (keys.Space || upBtn) player.y += sp * 0.6 * dt; if (keys.KeyC || downBtn) player.y -= sp * 0.6 * dt; player.y = Math.max(2, Math.min(8000, player.y)); }
    else if (wat) { // nadar de verdad: se puede hundir, bucear y explorar el fondo
      let tv = player.vyIn || 0; player.vyIn = 0; if (keys.Space || upBtn) tv += 2.4; if (crouch) tv -= 2.4; if (!tv && player.y < 0.85) tv = 0.55; tv = Math.max(-3.2, Math.min(3.2, tv));
      if (player.y > 0.9) player.vy -= 17 * dt; else player.vy += (tv - player.vy) * Math.min(1, dt * 3.5);
      player.y += player.vy * dt; const lo = bed + 0.45; if (player.y < lo) { player.y = lo; if (player.vy < 0) player.vy = 0; } if (player.y > 0.85 && player.y < 0.95 && player.vy > 0 && !(keys.Space || upBtn)) { player.y = 0.85; player.vy = 0; }
    }
    else if (APT.active) { APT.eyeY(dt); player.vy = 0; }
    else { const eye = crouch ? 1.0 : 1.7; if ((keys.Space || upBtn) && !crouch && player.y <= eye + 0.05) player.vy = 7.6; player.vy -= 17 * dt; player.y += player.vy * dt; if (player.y < eye) { if (player.vy < 0 && player.y > eye - 0.5) { player.y += (eye - player.y) * Math.min(1, dt * 12); player.vy = 0; } else if (player.vy <= 0 && eye - player.y > 0.5 && player.y > -4) { player.y += (eye - player.y) * Math.min(1, dt * 7); player.vy = 0; } else { player.y = eye; player.vy = 0; } } }
    if (!player.fly && !wat && player.moving && player.y < 2.2) { stepT -= dt; if (stepT <= 0) { stepT = player.running ? 0.27 : crouch ? 0.6 : 0.45; AU.sfx.step(player.running); } }
  }
  if (!drive) AU.engine(false);
  law.update(dt, player.x, player.z, drive ? drive.car.v : 0, !!drive); if (S.law === 'auto' && law.wanted) law.clear();
  if (trip && trip.route && frame % 3 === 0) trip.pr = routeTick(dt * 3);
  if (trip && trip.polys && !trip.route && frame % 5 === 0) { const ne = nearEdge(player.x, player.z, trip.polys); if (ne) { trip.x = ne[0]; trip.z = ne[1]; if (beacon) beacon.position.set(ne[0], 250, ne[1]); } }
  if (trip) { const pr = trip.route && trip.pr; const dx = (pr ? pr.tx : trip.x) - player.x, dz = (pr ? pr.tz : trip.z) - player.z, dd = Math.hypot(trip.x - player.x, trip.z - player.z), sy = Math.sin(player.yaw), cy = Math.cos(player.yaw); $('gArrow').style.transform = `rotate(${Math.atan2(dx * cy - dz * sy, -dx * sy - dz * cy)}rad)`; if (frame % 3 === 0) $('gDist').textContent = fmtD(Math.max(0, (pr ? pr.remaining : dd) - (trip.r || 0))); if (!trip.noEnd && (trip.polys ? pipA(player.x, player.z, trip.polys) : (trip.r || trip.t === 'county') ? inArea(trip) : dd < (drive ? 30 : 12))) endTrip('📍 Llegaste a ' + trip.n); }
  sigClock.t = t0; ACC.update(dt); APT.update(dt);
  FIGHT.update(dt, t0, player); updatePeople(dt, t0); UB.update(dt, t0); if (started && !intro) tickEcon(dt);
  wheelStep(dt);
  applyCam(dt); if (vr) vr.update(dt, t0);
  { const uw = !player.fly && player.swim && player.y < 0.05; if (uw !== uwNow) { uwNow = uw; $('uw').classList.toggle('hidden', !uw); scene.fog.density = uw ? 0.03 : FOG0; scene.fog.color.set(uw ? 0x1f6f9a : FOGC); if (!uw) scene.fog.color.copy(FOGC); AU.muffle(uw); } }
  updateFish(dt); if (frame % 2 === 0 && (player.x - 951) ** 2 + (player.z - 558) ** 2 < 2500 * 2500) flagpole.update(t0);
  sun.position.set(player.x + SUN_DIR.x * 500, SUN_DIR.y * 500, player.z + SUN_DIR.z * 500); sun.target.position.set(player.x, 0, player.z);
  sky.position.set(player.x, 0, player.z); { const p = 80000 / 6500; ground.position.set(Math.round(player.x / p) * p, 0, Math.round(player.z / p) * p); skyMat.uniforms.time.value = t0; }
  { const near = []; for (const t of tiles.values()) if (t.props) { near.push(t.props); t.props.userData.update?.(dt, player.x, player.z); } staffUpdate(dt, player.x, player.z, t0); if (frame % 15 === 0) updateSignals(near, t0); }
  if (manifest && frame % 20 === 0) wantTiles(player.x, player.z, player.fly && player.y > 300 ? Q.R + 1 : Q.R);
  if (frame % 4 === 0) { const far = Math.max(1.9 / (0.00038 * Q.fogK), player.fly ? player.y * 5 : 0), px = player.x, pz = player.z; for (const t of tiles.values()) { const ox = t.i * T, oz = t.j * T; for (const c of t.grp.children) { const bs = c.isMesh && c.geometry && c.geometry.boundingSphere; if (!bs) continue; c.visible = Math.hypot(ox + bs.center.x - px, oz + bs.center.z - pz) - bs.radius < far; } if (t.props) for (const c of t.props.children) { if (!c.userData.chunk || !c.boundingSphere) continue; c.visible = Math.hypot(c.boundingSphere.center.x - px, c.boundingSphere.center.z - pz) - c.boundingSphere.radius < far; } } }
  if (frame % 2 === 0) pump();
  if (!intro && !hideUI && frame % 6 === 0) { if (!(vr && vr.isOn())) drawCompass(); $('mode').textContent = drive ? 'Conduciendo' : player.fly ? `Volando · ${flySpeed | 0} m/s` : player.swim ? (player.y < 0.05 ? 'Buceando' : 'Nadando') : player.crouch ? 'Agachado' : player.running ? 'Corriendo' : player.moving ? 'Caminando' : 'Quieto'; if (DEBUG) $('coords').textContent = `x ${player.x | 0}  z ${player.z | 0}  alt ${player.y.toFixed(0)} m`; if (frame % 12 === 0) updatePlace(); }
  if (!hideUI && !(vr && vr.isOn()) && (drive ? frame % 3 === 0 && (Math.hypot(player.x - lastMini[0], player.z - lastMini[1]) > 1 || Math.abs(player.yaw - lastMini[2]) > 0.02) : (Math.hypot(player.x - lastMini[0], player.z - lastMini[1]) > 8 || Math.abs(player.yaw - lastMini[2]) > 0.05))) { drawMini(); lastMini = [player.x, player.z, player.yaw]; }
  if (frame % 6 === 0) { updateStats(player, frame); const hp = !drive && !intro ? APT.prompt() : ''; const hit = !drive && !player.fly && !intro && !APT.inside ? (carsNear(player.x, player.z, 4.5) || (UB.canBoard() ? { uber: true } : null)) : null; $('prompt').classList.toggle('hidden', !hit && !hp); if (hit) $('prompt').textContent = touchMode ? 'Subir' : 'E · subir al auto'; else if (hp) $('prompt').textContent = touchMode ? hp.replace('E · ', '') : hp; $('bCar').classList.toggle('on', !!hit || !!hp || !!drive); $('bCar').querySelector('use').setAttribute('href', drive || hit || !hp ? '#i-car' : /puerta|llave|salir|entrar|ascensor|golpear/.test(hp) ? '#i-door' : '#i-hand'); $('bCarT').textContent = drive ? 'Bajar' : (!hit && hp) ? (/salir/.test(hp) ? 'Salir' : /entrar/.test(hp) ? 'Entrar' : /puerta|llave/.test(hp) ? 'Puerta' : 'Usar') : 'Subir'; updateCtx({ near: !!hit || !!hp, drive: !!drive }); }
  actualizarModelos(camera);
  renderer.render(scene, camera);
}
$('go').disabled = true;
initPeople(scene, camera);
initEcon({ toast, spec: () => (started && !intro ? specAt(player.x, player.z) : null), player: () => player, staffNear, scene, allSpecs, extraAct: () => extraAct(), patrolStart: () => patrolStart() });
FIGHT.hooks.hurt = () => { AU.sfx.crash(0.5); toast('💢 ¡Te pegó!'); }; FIGHT.hooks.hit = () => AU.sfx.crash(0.25); FIGHT.hooks.ko = () => toast('🥊 ¡KO!'); FIGHT.hooks.lost = () => { const l = Math.min(ECO.money, 500); pay(l); toast(`Te molieron a golpes: perdiste ${fmtMoney(l)}`); };
loadAddr().then(() => { try { window.__welcomeN = buildWelcome(scene); } catch (e) { console.warn('welcome', e); } }).catch(() => {});
loadManifest().then(async () => {
  wantTiles(965, 320, 2); while (queue.length || pending.size) { await pump(); await new Promise(r => setTimeout(r, 0)); }
  $('load').textContent = `${tiles.size} sectores cargados`; $('goTxt').textContent = 'Explorar'; $('go').disabled = false; updatePlace();
});
const ACC = createAccident({ tiles, T, scene, makeCar, player, law, roadQuery, speedLimit, toast, pay, earn, ask, fmtMoney, addInfraction, ECO, AU, nearestStreet, frame: 0, getDrive: () => drive, intro: () => intro, forceExit: () => { if (drive) { if (drive.car) { drive.car.v = 0; if (drive.car.steer !== undefined) drive.car.steer = 0; } if (drive.passenger) { drive = null; document.body.classList.remove('driving'); } else exitCar(); } } });
window.__acc = ACC;
const APT = createHome({ heladera: openHeladera, rebuildTile, canvasBlur: k => { renderer.domElement.style.filter = k > 0.02 ? `blur(${(k * 8).toFixed(1)}px)` : ''; }, tiles, T, scene, player, toast, ECO, started: () => started && !intro, save: () => saveEco() }); window.__home = APT;
// tutorial inicial (una sola vez)
const TUT = { i: 0, x0: 0, z0: 0, ok: (() => { try { return localStorage.getItem('friveka.tut') === '1' || !!localStorage.getItem('friveka.world.v1'); } catch (e) { return false; } })() };
const FIRST = (() => { try { return !localStorage.getItem('friveka.world.v1') && !localStorage.getItem('friveka.home.in'); } catch (e) { return false; } })(); let firstT = 0;
function parkAtHome() { const h = APT.home; if (!h || TUT.parked || drive) return; const ox = h.ox + h.nx * 8, oz = h.oz + h.nz * 8, st = nearestStreet(ox, oz, 300); if (!st) return; TUT.parked = true;
  const nx = -st.uz, nz = st.ux, sg = ((ox - st.fx) * nx + (oz - st.fz) * nz) >= 0 ? 1 : -1, cx = st.fx + nx * sg * 1.8, cz = st.fz + nz * sg * 1.8, ch = Math.atan2(-st.uz, st.ux), own = myCars.filter(c => c.own);
  own.forEach((c, i) => { c.x = cx + st.ux * 6 * i; c.z = cz + st.uz * 6 * i; c.h = ch; c.mesh.position.set(c.x, 0, c.z); c.mesh.rotation.y = ch; }); }
function tutTick() { if (FIRST && started) parkAtHome(); if (FIRST && started && !intro && !TUT.asked && !drive) { firstT += 0.5; if (APT.home || firstT > 20) { TUT.asked = true; if (APT.home) { APT.enter(); try { localStorage.setItem('friveka.home.in', '1'); } catch (e) {} }
      if (!TUT.ok) { let yes = false; try { yes = confirm('🎓 ¿Querés hacer el tutorial? (son 5 pasos cortos; podés saltearlo)'); } catch (e) {} if (!yes) { TUT.ok = true; try { localStorage.setItem('friveka.tut', '1'); } catch (e) {} } } } }
  if (TUT.ok || !started || intro || (FIRST && !TUT.asked)) { if (window.__tutText) window.__tutText = ''; return; }
  const steps = [() => touchMode ? '/5 · Movete con el joystick y mirá arrastrando' : '🎓 1/5 · Movete con WASD y mirá con el mouse', () => '/5 · Abrí el celular 📱', () => '/5 · Subite a tu auto 🚗', () => '/5 · Manejá un poco y bajate (3 infracciones = policía)', () => '/5 · Conseguí empleo (local o Chrome: friveka.ar)'];
  if (!TUT.x0) { TUT.x0 = player.x; TUT.z0 = player.z; }
  const done = [() => Math.hypot(player.x - TUT.x0, player.z - TUT.z0) > 10, () => !$('phone').classList.contains('hidden'), () => !!drive, () => TUT.dd > 120 || (!drive && TUT.drove), () => !!ECO.job];
  if (drive) { TUT.drove = true; if (TUT.lx !== undefined) TUT.dd = (TUT.dd || 0) + Math.hypot(player.x - TUT.lx, player.z - TUT.lz); TUT.lx = player.x; TUT.lz = player.z; } else TUT.lx = undefined; if (TUT.i < steps.length && done[TUT.i]()) { TUT.i++; if (TUT.i >= steps.length) { TUT.ok = true; try { localStorage.setItem('friveka.tut', '1'); } catch (e) {} toast('🎓 ¡Tutorial completo!'); window.__tutText = ''; return; } }
  window.__tutText = steps[TUT.i](); }
setInterval(tutTick, 500);
const WKEY = 'friveka.world.v1';
function loadWorld() { try { const s = JSON.parse(localStorage.getItem(WKEY)); return s && isFinite(s.px) && isFinite(s.pz) ? s : null; } catch (e) { return null; } }
function saveWorld() { if (window.__noSave || !started || intro || PAT.on) return; try { let px = player.x, pz = player.z; if (APT.inside && APT.back) { px = APT.back.x; pz = APT.back.z; } if (drive && !drive.passenger) { px = drive.car.x + Math.cos(drive.car.h + 1.57) * 3; pz = drive.car.z - Math.sin(drive.car.h + 1.57) * 3; } else if (drive) return; localStorage.setItem(WKEY, JSON.stringify({ px: +px.toFixed(1), pz: +pz.toFixed(1), yaw: +player.yaw.toFixed(2), strikes: law.wanted ? 2 : law.strikes, cars: myCars.filter(c => c.own).map(c => ({ k: c.k, col: c.col, x: +c.x.toFixed(1), z: +c.z.toFixed(1), h: +c.h.toFixed(2), cond: +(c.cond ?? 100).toFixed(1), broken: !!c.broken })) })); } catch (e) {} }
setInterval(saveWorld, 5000); addEventListener('pagehide', saveWorld); document.addEventListener('visibilitychange', () => { if (document.hidden) saveWorld(); });
$('go').onclick = () => { AU.init(); document.body.classList.remove('intro'); intro = false; started = true; $('intro').classList.add('hidden'); player.fly = false; player.x = 965; player.z = 380; player.y = 1.7; player.yaw = 0; player.pitch = 0; const sv = loadWorld(); if (sv) { player.x = sv.px; player.z = sv.pz; player.yaw = sv.yaw || 0; if (sv.strikes) { law.strikes = sv.strikes; law.strikeT = 120; } for (const q of sv.cars || []) { const c = spawnOwn(q.k, q.col, q.x, q.z, q.h); c.cond = q.cond; if (q.broken) c.broken = true; } }
  if (!myCars.some(c => c.own)) { // tu auto queda sobre la calle más cercana y vos en la vereda al lado, mirando a lo largo de la calle
    const st = nearestStreet(965, 380, 500); let cx = 972, cz = 372, ch = 0;
    if (st) { const nx = -st.uz, nz = st.ux, sg = ((965 - st.fx) * nx + (380 - st.fz) * nz) >= 0 ? 1 : -1; cx = st.fx + nx * sg * 1.8 * -1; cz = st.fz + nz * sg * 1.8 * -1; ch = Math.atan2(-st.uz, st.ux);
      player.x = st.fx + nx * sg * (st.w / 2 + 2.2); player.z = st.fz + nz * sg * (st.w / 2 + 2.2); player.yaw = Math.atan2(-st.ux, -st.uz); }
    spawnOwn(0, 0x2b5fb8, cx, cz, ch); ECO.cars.forEach((q, i) => spawnOwn(q.k, q.col, cx + (st ? st.ux : 1) * 6 * (i + 1), cz + (st ? st.uz : 0) * 6 * (i + 1), ch)); } if (!touchMode) canvas.requestPointerLock?.(); else { $('touch').classList.remove('hidden'); toggleFS(); } };
{ const qb = $('qual'); qb.innerHTML = LEVELS.map((l, i) => `<button data-q="${i}" class="${i === QI ? 'on' : ''}">${l.name}</button>`).join(''); qb.onclick = e => { const b = e.target.closest('button'); if (b && +b.dataset.q !== QI) setQuality(+b.dataset.q); }; }
$('modeBtn').onclick = () => setTouchMode(!touchMode);
setTouchMode(touchMode); initUI();
$('hud').classList.remove('hidden');
window.__friveka = { startTrip, FIGHT, wheel, joy, getTrip: () => trip, dbgCar: (x, z, h) => { const g = makeCar(0, 0xb02020); scene.add(g); const car = { x, z, h, k: 0, mesh: g, v: 0, len: CAR_LEN[0], cond: 100 }; g.position.set(x, 0, z); g.rotation.y = h; myCars.push(car); enterCar({ mine: true, c: car }); return car; }, myCars: () => myCars, player, tiles, scene, camera, renderer, startExplore: () => $('go').onclick(), setIntro: v => { intro = v; } };
if (IS_VR) {
  touchMode = true; setTouchMode(true); loadDest();
  vr = initVR({ renderer, scene, camera, player, joy, setBtn: (k, v) => { if (k === 'up') upBtn = v; else if (k === 'down') downBtn = v; else if (k === 'run') runBtn = v; else if (k === 'acc') accBtn = v; else if (k === 'brk') brkBtn = v; },
    act: { phone: v => togglePhone(v), phoneApp: a => phoneApp(a), brand: raw => { raw = String(raw || '').trim(); if (!raw) return null; if (/^(https?:\/\/)?(www\.)?friveka\.ar\/?$/i.test(raw)) return { n: 'Friveka.ar', e: '🏛', c: ['#1b4f9c', '#cfe0ff', '#fff'], slogan: 'Gobierno de la Provincia' }; return brandByDomain(raw) || null; }, sites: () => ['www.friveka.ar', ...BRANDS.map(b => b.d)], site: d => { phoneApp('chrome'); $('chUrl').value = d; chRender(); }, action: () => { const b = $('ecoAct'); if (b && !b.classList.contains('hidden')) b.click(); else toast('No hay nada para hacer acá'); }, actLabel: () => { const b = $('ecoAct'); return b && !b.classList.contains('hidden') ? b.textContent : ''; }, inv: () => $('ecoInv').click(), shop: () => $('ecoShop').click(), isFly: () => player.fly, closeDom: r => { if (!r) return; if (r.id === 'phone') togglePhone(false); else { r.classList.add('hidden'); r.innerHTML = ''; } },
      drive: () => !!drive, car: () => toggleCar(), fly: () => toggleFly(), cancel: () => { if (trip) endTrip('Viaje cancelado'); }, start: () => { if (intro) $('go').click(); },
      law: () => S.law, setLaw: v => { S.law = v; save(); if (v === 'auto' && law.wanted) law.clear('Modo automático: la persecución terminó'); toast(v === 'auto' ? '🚦 Regulación automática' : '🚦 Regulación manual'); },
      blink: v => { if (!drive) { toast('Los guiños se usan dentro del auto'); return; } toggleBlink(v); }, trip: () => trip,
      cats: () => CATS.map(c => c[0]),
      list: (ci, pg, per) => { loadDest(); if (!DEST) return { items: [], total: 0 }; const cs = CATS[ci][1]; let l = DEST.filter(d => !cs || cs.includes(d.t)); for (const d of l) d.d = Math.hypot(d.x - player.x, d.z - player.z); l.sort((a, b) => a.d - b.d); return { total: l.length, items: l.slice(pg * per, pg * per + per).map(d => ({ n: d.n.length > 30 ? d.n.slice(0, 29) + '…' : d.n, t: TYPE_ES[d.t] || d.t, d: fmtD(d.d), ref: d })) }; },
      go: d => { startTrip(d); toast('🧭 Viaje iniciado hacia ' + d.n); },
      intro: () => intro, ready: () => !$('go').disabled,
      near: (x, z, r) => { const out = []; for (const t of tiles.values()) { const bl = t.props && t.props.userData.balls; if (bl) for (const b of bl) if (Math.abs(b.x - x) < r && Math.abs(b.z - z) < r && b.g.visible) out.push({ o: b, off: [0, 0], x: b.x, z: b.z }); } staffNear(x, z, r, out); return out; },
      fightHud: () => FIGHT.PL.hp < FIGHT.PL.max || FIGHT.ACTIVE.size ? '  ❤'.repeat(0) + '❤'.repeat(FIGHT.PL.hp) + '·'.repeat(FIGHT.PL.max - FIGHT.PL.hp) : '',
      hud: () => `${$('place').textContent}\n${$('coords').textContent || ''}\n` + (drive ? $('speedo').textContent : $('mode').textContent + (carsNear(player.x, player.z, 14) ? '\n🚗 B: subir al auto' : '\nY: menú')) + (trip ? `\n→ ${trip.n.slice(0, 22)} ${$('gDist').textContent}` : '') + ($('ecoGoal') && $('ecoGoal').textContent ? '\n' + $('ecoGoal').textContent.slice(0, 60) : '') + (($('ecoAct') && !$('ecoAct').classList.contains('hidden')) ? '\nX: ' + $('ecoAct').textContent.slice(0, 26) : '') } });
  FIGHT.hooks.hurt = () => { AU.sfx.crash(0.5); toast('💢 ¡Te pegó!'); vr.buzz(1, 160); }; FIGHT.hooks.hit = () => { AU.sfx.crash(0.25); }; FIGHT.hooks.ko = () => toast('🥊 ¡KO!'); FIGHT.hooks.lost = () => toast('Perdiste la pelea. El Countryball se calmó.');
  $('vrBtn')?.addEventListener('click', () => vr.enter());
  renderer.setAnimationLoop(loop);
} else loop();

// Menú del logo F
{ const m = document.createElement('div'); m.id = 'fmenu'; m.className = 'hidden'; m.innerHTML = '<button id="fmMenu">🏠 Ir al menú</button><button id="fmSet">⚙ Configuraciones</button><button id="fmCtl">🎮 Personalizar controles</button>'; document.body.appendChild(m);
  const ic = document.querySelector('#loc .ico'); ic.style.cssText = 'cursor:pointer;pointer-events:auto'; ic.addEventListener('click', e => { e.stopPropagation(); m.classList.toggle('hidden'); try { document.exitPointerLock?.(); } catch (_) {} });
  addEventListener('pointerdown', e => { if (!m.contains(e.target) && !e.target.closest('#loc .ico')) m.classList.add('hidden'); });
  $('fmMenu').onclick = () => location.reload(); $('fmSet').onclick = () => { m.classList.add('hidden'); openSet(true); }; $('fmCtl').onclick = () => { m.classList.add('hidden'); $('cfgBtn').click(); }; }
window.__dbg = { patrolStart: () => patrolStart(), PAT: () => PAT, DR: () => DR, drvNew: () => drvNew(), driverTick, patrolTick, curbPoint };
window.__r = renderer; window.__scene = scene;
window.__tiles = tiles; window.__law = law;
window.__sig = { LIGHTS, stOf, sigClock };
window.__addr = { crossings, nearestStreet };

// sin emojis en la interfaz: se quitan de celular, diálogos y menús (los iconos son SVG propios)
{ const RE = /[\p{Extended_Pictographic}\uFE0F\u200D]/gu; const clean = root => { const w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT); let n; const L = []; while ((n = w.nextNode())) if (RE.test(n.nodeValue)) { RE.lastIndex = 0; L.push(n); } RE.lastIndex = 0; for (const t of L) t.nodeValue = t.nodeValue.replace(RE, '').replace(/^\s+/, ''); };
  let q = false; const mo = new MutationObserver(() => { if (q) return; q = true; requestAnimationFrame(() => { q = false; for (const id of ['phone', 'ecoDlg', 'set', 'intro', 'toast']) { const e = document.getElementById(id); if (e) clean(e); } }); });
  mo.observe(document.body, { childList: true, subtree: true, characterData: true }); for (const id of ['phone', 'intro']) { const e = document.getElementById(id); if (e) clean(e); } }
