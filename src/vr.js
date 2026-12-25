// Modo VR (Meta Quest 3, WebXR). Solo se carga desde /VR/q3/. El juego normal no lo usa.
import * as THREE from 'three';
import * as FIGHT from './fight.js';
import { createMenu } from './vrmenu.js';
import { setVR } from './people.js';
export function initVR(o) {
  const { renderer, scene, camera, player, joy, setBtn, act } = o;
  const qs = new URLSearchParams(location.search), SCALE = +(qs.get('scale') || 0.85);
  renderer.xr.enabled = true; renderer.xr.setReferenceSpaceType('local-floor');
  renderer.xr.setFramebufferScaleFactor(SCALE); renderer.xr.setFoveation(1);
  camera.near = 0.1; camera.updateProjectionMatrix();
  const rig = new THREE.Group(); scene.add(rig); rig.add(camera);
  // controles visibles (cajitas) + panel de muñeca en la mano izquierda
  const panelC = document.createElement('canvas'); panelC.width = 512; panelC.height = 256; const pg = panelC.getContext('2d');
  const panelT = new THREE.CanvasTexture(panelC); panelT.colorSpace = THREE.SRGBColorSpace;
  const panel = new THREE.Mesh(new THREE.PlaneGeometry(0.2, 0.1), new THREE.MeshBasicMaterial({ map: panelT, transparent: true, depthTest: false })); panel.renderOrder = 99; panel.position.set(0, 0.03, 0.1); panel.rotation.x = -Math.PI / 2.4;
  // manos con guante (en los controles): palma + 5 dedos que se cierran con el gatillo y el agarre
  const skin = new THREE.MeshStandardMaterial({ color: 0xf6f2ea, roughness: 0.6 });
  const gloves = {};
  function makeGlove() {
    const G = new THREE.Group(), fingers = [];
    const palm = new THREE.Mesh(new THREE.SphereGeometry(0.05, 14, 10), skin); palm.scale.set(0.95, 0.5, 1.05); palm.position.z = -0.01; G.add(palm);
    const mk = (x, z, len, rad, ry) => { const f = new THREE.Group(); f.position.set(x, 0, z); f.rotation.y = ry || 0; const geo = new THREE.CapsuleGeometry(rad, len, 4, 8); geo.rotateX(Math.PI / 2); const m = new THREE.Mesh(geo, skin); m.position.z = -(len / 2 + rad); f.add(m); G.add(f); return f; };
    const idx = mk(-0.026, -0.05, 0.05, 0.011), mid = mk(-0.008, -0.055, 0.058, 0.0115), ring = mk(0.01, -0.052, 0.05, 0.0108), pnk = mk(0.027, -0.045, 0.036, 0.0098), th = mk(0.05, -0.012, 0.04, 0.0125, -0.7);
    return { G, idx, rest: [mid, ring, pnk], th, set(trig, sq, thumb) { this.idx.scale.z = 1 - 0.62 * trig; for (const f of this.rest) f.scale.z = 1 - 0.62 * sq; this.th.scale.z = 1 - 0.45 * thumb; } };
  }
  for (let i = 0; i < 2; i++) { const g = renderer.xr.getControllerGrip(i); const gl = makeGlove(); g.add(gl.G); rig.add(g);
    g.addEventListener('connected', e => { const hnd = e.data.handedness; g.userData.hand = hnd; gloves[hnd] = gl; gl.G.visible = !e.data.hand; gl.G.scale.x = hnd === 'left' ? -1 : 1; if (hnd === 'left') g.add(panel); else if (panel.parent === g) g.remove(panel); });
    g.addEventListener('disconnected', () => { gl.G.visible = false; if (gloves[g.userData.hand] === gl) delete gloves[g.userData.hand]; }); }
  // manos reales (seguimiento de dedos): huesos y palma entre las articulaciones
  const FING = [['thumb-metacarpal', 'thumb-phalanx-proximal', 'thumb-phalanx-distal', 'thumb-tip'], ['index-finger-metacarpal', 'index-finger-phalanx-proximal', 'index-finger-phalanx-intermediate', 'index-finger-phalanx-distal', 'index-finger-tip'], ['middle-finger-metacarpal', 'middle-finger-phalanx-proximal', 'middle-finger-phalanx-intermediate', 'middle-finger-phalanx-distal', 'middle-finger-tip'], ['ring-finger-metacarpal', 'ring-finger-phalanx-proximal', 'ring-finger-phalanx-intermediate', 'ring-finger-phalanx-distal', 'ring-finger-tip'], ['pinky-finger-metacarpal', 'pinky-finger-phalanx-proximal', 'pinky-finger-phalanx-intermediate', 'pinky-finger-phalanx-distal', 'pinky-finger-tip']];
  const segGeo = new THREE.CylinderGeometry(1, 1, 1, 8), UP = new THREE.Vector3(0, 1, 0), dd = new THREE.Vector3(), q2 = new THREE.Quaternion();
  function buildHand(h) { const segs = [], balls = [], pal = new THREE.BufferGeometry(); pal.setAttribute('position', new THREE.BufferAttribute(new Float32Array(9 * 3), 3)); pal.setIndex([0, 1, 2, 0, 2, 3, 0, 3, 4, 0, 4, 5]); const pm = new THREE.Mesh(pal, new THREE.MeshStandardMaterial({ color: 0xf6f2ea, side: THREE.DoubleSide, roughness: 0.6 })); pm.frustumCulled = false; h.add(pm);
    for (const ch of FING) for (let k = 0; k < ch.length - 1; k++) { const m = new THREE.Mesh(segGeo, skin); m.frustumCulled = false; h.add(m); segs.push([m, ch[k], ch[k + 1], k]); const b = new THREE.Mesh(new THREE.SphereGeometry(1, 8, 6), skin); b.frustumCulled = false; h.add(b); balls.push([b, ch[k + 1], k]); }
    h.userData.m = { segs, pal, pm, balls }; }
  function updHand(h) { if (!h.userData.m) buildHand(h); const { segs, pal, pm, balls } = h.userData.m, J = h.joints; if (!J['wrist']) return;
    for (const [m, a, b, k] of segs) { const A = J[a], B = J[b]; if (!A || !B) { m.visible = false; continue; } m.visible = true; dd.subVectors(B.position, A.position); const len = dd.length() || 0.001; m.position.addVectors(A.position, B.position).multiplyScalar(0.5); q2.setFromUnitVectors(UP, dd.multiplyScalar(1 / len)); m.quaternion.copy(q2); const r = 0.0105 - k * 0.0012; m.scale.set(r, len, r); }
    for (const [b, n, k] of balls) { const B = J[n]; if (!B) { b.visible = false; continue; } b.visible = true; b.position.copy(B.position); const r = 0.0112 - k * 0.0012; b.scale.setScalar(Math.max(r, 0.0065)); }
    const P = ['wrist', 'thumb-phalanx-proximal', 'index-finger-metacarpal', 'middle-finger-metacarpal', 'ring-finger-metacarpal', 'pinky-finger-metacarpal', 'pinky-finger-phalanx-proximal', 'ring-finger-phalanx-proximal', 'middle-finger-phalanx-proximal'], arr = pal.attributes.position.array;
    const pts = [J['wrist'], J['index-finger-phalanx-proximal'], J['middle-finger-phalanx-proximal'], J['ring-finger-phalanx-proximal'], J['pinky-finger-phalanx-proximal'], J['pinky-finger-metacarpal']]; let ok = true; pts.forEach((p, i) => { if (!p) ok = false; else { arr[i * 3] = p.position.x; arr[i * 3 + 1] = p.position.y; arr[i * 3 + 2] = p.position.z; } }); pm.visible = ok; pal.attributes.position.needsUpdate = true; pal.computeVertexNormals(); }

  // seguimiento de dedos (hand tracking): esferitas en cada articulación; pellizcos = gatillo / caminar / menú
  const hands = [0, 1].map(i => { const h = renderer.xr.getHand(i); rig.add(h); h.addEventListener('connected', e => { h.userData.h = e.data.handedness; h.userData.on = !!e.data.hand; }); h.addEventListener('disconnected', () => { h.userData.on = false; }); return h; });
  const jGeo = new THREE.SphereGeometry(0.007, 8, 6), jMat = new THREE.MeshBasicMaterial({ color: 0xffd23f, depthTest: false });
  // avisos (toast) flotando delante de la cabeza
  const tc = document.createElement('canvas'); tc.width = 1024; tc.height = 160; const tg2 = tc.getContext('2d'), tt = new THREE.CanvasTexture(tc); tt.colorSpace = THREE.SRGBColorSpace; const tsp = new THREE.Sprite(new THREE.SpriteMaterial({ map: tt, transparent: true, depthTest: false, fog: false })); tsp.renderOrder = 97; tsp.scale.set(1.3, 0.203, 1); tsp.visible = false; scene.add(tsp); let toastT = 0;
  function toastVR(txt) { tg2.clearRect(0, 0, 1024, 160); tg2.fillStyle = 'rgba(11,31,63,.92)'; tg2.beginPath(); tg2.roundRect(4, 4, 1016, 152, 30); tg2.fill(); tg2.fillStyle = '#fff'; tg2.font = 'bold 40px sans-serif'; tg2.textAlign = 'center'; tg2.textBaseline = 'middle'; const w = String(txt).split(' '), L = []; let c = ''; for (const x of w) { const t2 = c ? c + ' ' + x : x; if (tg2.measureText(t2).width > 960 && c) { L.push(c); c = x; } else c = t2; } if (c) L.push(c); L.slice(0, 2).forEach((l, i) => tg2.fillText(l, 512, 80 + (i - (Math.min(L.length, 2) - 1) / 2) * 50)); tt.needsUpdate = true; toastT = 4; tsp.visible = true; }
  const menu = createMenu(renderer, rig, camera, act, scene, (i, ms) => buzz(i, ms));
  let lastHud = '', hudT = 0, snapLock = false, prev = {}, on = false;
  function drawPanel(txt) { if (txt === lastHud) return; lastHud = txt; pg.clearRect(0, 0, 512, 256); pg.fillStyle = 'rgba(11,31,63,.85)'; pg.beginPath(); pg.roundRect(0, 0, 512, 256, 28); pg.fill(); pg.fillStyle = '#fff'; pg.font = 'bold 34px sans-serif'; pg.textBaseline = 'top'; txt.split('\n').forEach((l, i) => pg.fillText(l, 22, 18 + i * 46, 470)); panelT.needsUpdate = true; }
  const pinchState = {}, tmpL = new THREE.Vector3(), hv = new THREE.Vector3(), hq = new THREE.Quaternion(), hs = new THREE.Vector3(), eul = new THREE.Euler(0, 0, 0, 'YXZ'), hp = [new THREE.Vector3(), new THREE.Vector3()], hl = [null, null], hc = [0, 0];
  function buzz(i, ms) { const s = renderer.xr.getSession(); if (!s) return; for (const src of s.inputSources) { const a = src.gamepad && src.gamepad.hapticActuators && src.gamepad.hapticActuators[0]; if (a && a.pulse && (i === 2 || src.handedness === (i === 0 ? 'left' : 'right'))) a.pulse(0.9, ms); } }
  // golpes: mover rápido una mano contra un countryball
  function punches(dt) {
    for (let i = 0; i < 2; i++) { const g = renderer.xr.getControllerGrip(i); g.getWorldPosition(hp[i]); hc[i] -= dt; const p = hp[i]; const pl = rig.worldToLocal(tmpL.copy(p));
      if (hl[i] && dt > 0) { const v = pl.distanceTo(hl[i]) / dt; if (v > 2.2 && hc[i] <= 0) { for (const tg of act.near(p.x, p.z, 1.1)) { const o = tg.o, cy = o.g.position.y + 0.7; if (Math.hypot(tg.x - p.x, tg.z - p.z) < 0.85 && Math.abs(p.y - cy) < 0.95) { if (FIGHT.punch(tg, player.x, player.z)) { hc[i] = 0.4; buzz(2, 60); } break; } } } }
      (hl[i] || (hl[i] = new THREE.Vector3())).copy(pl); }
  }
  // llamar cada cuadro, después de applyCam
  function update(dt, t) {
    const s = renderer.xr.getSession(); if (!s) return; on = true; setVR(true);
    let L = null, R = null; for (const src of s.inputSources) { if (!src.gamepad) continue; if (src.handedness === 'left') L = src.gamepad; else if (src.handedness === 'right') R = src.gamepad; }
    const ax = (g, i) => (g && g.axes[i]) || 0, bt = (g, i) => !!(g && g.buttons[i] && g.buttons[i].pressed);
    const edge = (k, v) => { const r = v && !prev[k]; prev[k] = v; return r; };
    // dirección relativa a hacia dónde mirás
    { const xc = renderer.xr.getCamera(), cc = (xc.cameras && xc.cameras[0]) || xc; cc.matrixWorld.decompose(hv, hq, hs); } eul.setFromQuaternion(hq); const h = eul.y - player.yaw; // hacia donde mira la cabeza (pose real del visor)
    let hl = null, hr = null; for (const h of hands) { if (!h.userData.on) continue; updHand(h); if (h.joints['thumb-tip']) { if (h.userData.h === 'left') hl = h; else hr = h; } }
    const pn = (h, f) => { if (!h || !h.visible || !h.joints['thumb-tip'] || !h.joints[f]) return false; const d = h.joints[f].position.distanceTo(h.joints['thumb-tip'].position), k = (h.userData.h || '') + f; const on2 = pinchState[k] ? d < 0.04 : d < 0.025; pinchState[k] = on2; return on2; };
    const pLi = pn(hl, 'index-finger-tip'), pLm = pn(hl, 'middle-finger-tip'), pRi = pn(hr, 'index-finger-tip'), pRm = pn(hr, 'middle-finger-tip');
    let sx = ax(L, 2), sy = -ax(L, 3); if (!L && hl && !menu.isOpen()) { sx = 0; sy = pLi ? 1 : 0; } if (Math.hypot(sx, sy) < 0.15) { sx = 0; sy = 0; }
    const fx = -Math.sin(h) * sy + Math.cos(h) * sx, fz = -Math.cos(h) * sy - Math.sin(h) * sx;
    for (const [nm, gp] of [['left', L], ['right', R]]) { const gl = gloves[nm]; if (gl && gp) gl.set(gp.buttons[0] ? gp.buttons[0].value : 0, gp.buttons[1] ? gp.buttons[1].value : 0, (gp.buttons[4] && gp.buttons[4].pressed) || (gp.buttons[5] && gp.buttons[5].pressed) ? 1 : 0); }
    const mo = menu.isOpen(); if (mo) { sx = sy = 0; }
    if (act.drive()) { joy.x = sx; joy.y = 0; } else { joy.x = mo ? 0 : fx; joy.y = mo ? 0 : -fz; }
    // derecha: giro por saltos de 30° (comodidad) y subir/bajar si volás
    const rx = ax(R, 2), ry = -ax(R, 3);
    if (Math.abs(rx) > 0.7 && !mo) { if (!snapLock) { player.yaw -= Math.sign(rx) * Math.PI / 6; snapLock = true; } } else if (Math.abs(rx) < 0.4) snapLock = false;
    setBtn('up', bt(R, 4) || (player.fly && ry > 0.5)); setBtn('down', player.fly && ry < -0.5);
    setBtn('run', !act.drive() && (bt(L, 1) || bt(R, 1) || bt(L, 3) || pRm));
    setBtn('acc', !mo && bt(R, 0)); setBtn('brk', !mo && bt(L, 0));
    const tR = edge('TR', bt(R, 0) || pRi), tL = edge('TL', bt(L, 0) || (pLi && mo)); if (!mo && edge('RP', pRi)) act.action(); if (edge('LM', pLm)) menu.toggle(); if (act.drive() && !mo) { if (edge('GL', bt(L, 1))) act.blink(-1); if (edge('GR', bt(R, 1))) act.blink(1); }
    if (edge('B', bt(R, 5))) act.car(); if (!mo && (edge('X', bt(L, 4)) || edge('RS', bt(R, 3)))) act.action(); if (edge('Y', bt(L, 5))) menu.toggle();
    // posición del rig: el jugador se mueve, la cabeza se suma
    if (act.drive()) { rig.position.set(camera.position.x, camera.position.y - 1.5, camera.position.z); } else rig.position.set(player.x, player.y - 1.7, player.z);
    rig.rotation.y = player.yaw;
    if (toastT > 0) { toastT -= dt; if (toastT <= 0) tsp.visible = false; else { const xc = renderer.xr.getCamera(), cc = (xc.cameras && xc.cameras[0]) || xc; cc.matrixWorld.decompose(hv, hq, hs); const fw = new THREE.Vector3(0, 0, -1).applyQuaternion(hq); fw.y = 0; fw.normalize(); tsp.position.set(hv.x + fw.x * 1.2, hv.y - 0.38, hv.z + fw.z * 1.2); } }
    menu.frame(tL, tR, mo ? -ry : 0, dt); if (!menu.isOpen()) punches(dt);
    if (act.intro() && act.ready()) act.start();
    hudT -= dt; if (hudT <= 0) { hudT = 0.25; drawPanel(act.hud() + act.fightHud()); }
  }
  async function enter() {
    const info = `[${location.href}] ${navigator.userAgent}${window.self !== window.top ? ' [dentro de un iframe]' : ''}`;
    if (!navigator.xr) { alert('Este navegador no expone WebXR (navigator.xr).\n' + info); return; }
    let ok = false; try { ok = await navigator.xr.isSessionSupported('immersive-vr'); } catch (e) { ok = false; }
    if (!ok) { alert('El navegador dice que NO soporta immersive-vr.\nAbrí la página directo en el Navegador de Meta Quest (no dentro de itch.io ni de otra app).\n' + info); return; }
    let s = null, err = null;
    for (const opt of [{ optionalFeatures: ['local-floor', 'bounded-floor', 'hand-tracking'] }, { optionalFeatures: ['local-floor', 'bounded-floor'] }, {}]) { try { s = await navigator.xr.requestSession('immersive-vr', opt); break; } catch (e) { err = e; } }
    if (!s) { alert('No se pudo iniciar la sesión VR: ' + (err && (err.name + ' · ' + err.message)) + '\n' + info); return; }
    try {
      s.addEventListener('end', () => { on = false; setVR(false); menu.toggle(false); prev = {}; rig.position.set(0, 0, 0); rig.rotation.set(0, 0, 0); joy.x = joy.y = 0; for (const k of ['up', 'down', 'run', 'acc', 'brk']) setBtn(k, false); });
      await renderer.xr.setSession(s); act.start();
    } catch (e) { alert('Error al arrancar VR: ' + e.name + ' · ' + e.message); try { s.end(); } catch (_) {} }
  }
  return { update, enter, buzz, toast: toastVR, rig, isOn: () => on };
}
