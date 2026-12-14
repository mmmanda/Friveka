// Modo VR (Meta Quest 3, WebXR). Solo se carga desde /VR/q3/. El juego normal no lo usa.
import * as THREE from 'three';
import * as FIGHT from './fight.js';
import { createMenu } from './vrmenu.js';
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
  for (let i = 0; i < 2; i++) { const g = renderer.xr.getControllerGrip(i); const m = new THREE.Mesh(new THREE.BoxGeometry(0.035, 0.035, 0.13), new THREE.MeshStandardMaterial({ color: 0x2a3a5a })); m.position.z = 0.03; g.add(m); rig.add(g);
    g.addEventListener('connected', e => { g.userData.hand = e.data.handedness; if (e.data.handedness === 'left') g.add(panel); }); }
  // seguimiento de dedos (hand tracking): esferitas en cada articulación; pellizcos = gatillo / caminar / menú
  const hands = [0, 1].map(i => { const h = renderer.xr.getHand(i); rig.add(h); h.addEventListener('connected', e => { h.userData.h = e.data.handedness; h.userData.on = !!e.data.hand; }); h.addEventListener('disconnected', () => { h.userData.on = false; }); return h; });
  const jGeo = new THREE.SphereGeometry(0.007, 8, 6), jMat = new THREE.MeshBasicMaterial({ color: 0xffd23f, depthTest: false });
  const menu = createMenu(renderer, rig, camera, act, scene, (i, ms) => buzz(i, ms));
  let lastHud = '', hudT = 0, snapLock = false, prev = {}, on = false;
  function drawPanel(txt) { if (txt === lastHud) return; lastHud = txt; pg.clearRect(0, 0, 512, 256); pg.fillStyle = 'rgba(11,31,63,.85)'; pg.beginPath(); pg.roundRect(0, 0, 512, 256, 28); pg.fill(); pg.fillStyle = '#fff'; pg.font = 'bold 34px sans-serif'; pg.textBaseline = 'top'; txt.split('\n').forEach((l, i) => pg.fillText(l, 22, 18 + i * 46, 470)); panelT.needsUpdate = true; }
  const hv = new THREE.Vector3(), hq = new THREE.Quaternion(), hs = new THREE.Vector3(), eul = new THREE.Euler(0, 0, 0, 'YXZ'), hp = [new THREE.Vector3(), new THREE.Vector3()], hl = [null, null], hc = [0, 0];
  function buzz(i, ms) { const s = renderer.xr.getSession(); if (!s) return; for (const src of s.inputSources) { const a = src.gamepad && src.gamepad.hapticActuators && src.gamepad.hapticActuators[0]; if (a && a.pulse && (i === 2 || src.handedness === (i === 0 ? 'left' : 'right'))) a.pulse(0.9, ms); } }
  // golpes: mover rápido una mano contra un countryball
  function punches(dt) {
    for (let i = 0; i < 2; i++) { const g = renderer.xr.getControllerGrip(i); g.getWorldPosition(hp[i]); hc[i] -= dt; const p = hp[i];
      if (hl[i] && dt > 0) { const v = p.distanceTo(hl[i]) / dt; if (v > 2.2 && hc[i] <= 0) { for (const tg of act.near(p.x, p.z, 1.1)) { const o = tg.o, cy = o.g.position.y + 0.7; if (Math.hypot(tg.x - p.x, tg.z - p.z) < 0.85 && Math.abs(p.y - cy) < 0.95) { if (FIGHT.punch(tg, player.x, player.z)) { hc[i] = 0.4; buzz(2, 60); } break; } } } }
      (hl[i] || (hl[i] = new THREE.Vector3())).copy(p); }
  }
  // llamar cada cuadro, después de applyCam
  function update(dt, t) {
    const s = renderer.xr.getSession(); if (!s) return; on = true;
    let L = null, R = null; for (const src of s.inputSources) { if (!src.gamepad) continue; if (src.handedness === 'left') L = src.gamepad; else if (src.handedness === 'right') R = src.gamepad; }
    const ax = (g, i) => (g && g.axes[i]) || 0, bt = (g, i) => !!(g && g.buttons[i] && g.buttons[i].pressed);
    const edge = (k, v) => { const r = v && !prev[k]; prev[k] = v; return r; };
    // dirección relativa a hacia dónde mirás
    { const xc = renderer.xr.getCamera(), cc = (xc.cameras && xc.cameras[0]) || xc; cc.matrixWorld.decompose(hv, hq, hs); } eul.setFromQuaternion(hq); const h = eul.y - player.yaw; // hacia donde mira la cabeza (pose real del visor)
    let hl = null, hr = null; for (const h of hands) { if (!h.userData.on) continue; for (const k in h.joints) { const j = h.joints[k]; if (!j.userData.s) { j.userData.s = 1; const m = new THREE.Mesh(jGeo, jMat); m.renderOrder = 98; j.add(m); } } if (h.joints['thumb-tip']) { if (h.userData.h === 'left') hl = h; else hr = h; } }
    const pn = (h, f) => !!(h && h.joints['thumb-tip'] && h.joints[f] && h.joints[f].position.distanceTo(h.joints['thumb-tip'].position) < 0.025);
    const pLi = pn(hl, 'index-finger-tip'), pLm = pn(hl, 'middle-finger-tip'), pRi = pn(hr, 'index-finger-tip'), pRm = pn(hr, 'middle-finger-tip');
    let sx = ax(L, 2), sy = -ax(L, 3); if (!L && hl && !menu.isOpen()) { sx = 0; sy = pLi ? 1 : 0; } if (Math.hypot(sx, sy) < 0.15) { sx = 0; sy = 0; }
    const fx = -Math.sin(h) * sy + Math.cos(h) * sx, fz = -Math.cos(h) * sy - Math.sin(h) * sx;
    const mo = menu.isOpen(); if (mo) { sx = sy = 0; }
    if (act.drive()) { joy.x = sx; joy.y = 0; } else { joy.x = mo ? 0 : fx; joy.y = mo ? 0 : -fz; }
    // derecha: giro por saltos de 30° (comodidad) y subir/bajar si volás
    const rx = ax(R, 2), ry = -ax(R, 3);
    if (Math.abs(rx) > 0.7) { if (!snapLock) { player.yaw -= Math.sign(rx) * Math.PI / 6; snapLock = true; } } else if (Math.abs(rx) < 0.4) snapLock = false;
    setBtn('up', bt(R, 4) || (player.fly && ry > 0.5)); setBtn('down', player.fly && ry < -0.5);
    setBtn('run', !act.drive() && (bt(L, 1) || bt(R, 1) || bt(L, 3) || pRm));
    setBtn('acc', !mo && bt(R, 0)); setBtn('brk', !mo && bt(L, 0));
    const tR = edge('TR', bt(R, 0) || pRi), tL = edge('TL', bt(L, 0) || (pLi && mo)); if (!mo && edge('RP', pRi)) act.action(); if (edge('LM', pLm)) menu.toggle(); if (act.drive() && !mo) { if (edge('GL', bt(L, 1))) act.blink(-1); if (edge('GR', bt(R, 1))) act.blink(1); }
    if (edge('B', bt(R, 5))) act.car(); if (!mo && (edge('X', bt(L, 4)) || edge('RS', bt(R, 3)))) act.action(); if (edge('Y', bt(L, 5))) menu.toggle();
    // posición del rig: el jugador se mueve, la cabeza se suma
    if (act.drive()) { rig.position.set(camera.position.x, camera.position.y - 1.5, camera.position.z); } else rig.position.set(player.x, player.y - 1.7, player.z);
    rig.rotation.y = player.yaw;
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
      s.addEventListener('end', () => { on = false; rig.position.set(0, 0, 0); rig.rotation.set(0, 0, 0); joy.x = joy.y = 0; for (const k of ['up', 'down', 'run', 'acc', 'brk']) setBtn(k, false); });
      await renderer.xr.setSession(s); act.start();
    } catch (e) { alert('Error al arrancar VR: ' + e.name + ' · ' + e.message); try { s.end(); } catch (_) {} }
  }
  return { update, enter, buzz, rig, isOn: () => on };
}
