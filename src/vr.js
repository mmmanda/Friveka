// Modo VR (Meta Quest 3, WebXR). Solo se carga desde /VR/q3/. El juego normal no lo usa.
import * as THREE from 'three';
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
  let lastHud = '', hudT = 0, snapLock = false, prev = {}, on = false;
  function drawPanel(txt) { if (txt === lastHud) return; lastHud = txt; pg.clearRect(0, 0, 512, 256); pg.fillStyle = 'rgba(11,31,63,.85)'; pg.beginPath(); pg.roundRect(0, 0, 512, 256, 28); pg.fill(); pg.fillStyle = '#fff'; pg.font = 'bold 34px sans-serif'; pg.textBaseline = 'top'; txt.split('\n').forEach((l, i) => pg.fillText(l, 22, 18 + i * 46, 470)); panelT.needsUpdate = true; }
  const eul = new THREE.Euler(0, 0, 0, 'YXZ');
  // llamar cada cuadro, después de applyCam
  function update(dt, t) {
    const s = renderer.xr.getSession(); if (!s) return; on = true;
    let L = null, R = null; for (const src of s.inputSources) { if (!src.gamepad) continue; if (src.handedness === 'left') L = src.gamepad; else if (src.handedness === 'right') R = src.gamepad; }
    const ax = (g, i) => (g && g.axes[i]) || 0, bt = (g, i) => !!(g && g.buttons[i] && g.buttons[i].pressed);
    const edge = (k, v) => { const r = v && !prev[k]; prev[k] = v; return r; };
    // dirección relativa a hacia dónde mirás
    eul.setFromQuaternion(camera.quaternion); const h = eul.y;
    let sx = ax(L, 2), sy = -ax(L, 3); if (Math.hypot(sx, sy) < 0.15) { sx = 0; sy = 0; }
    const fx = -Math.sin(h) * sy + Math.cos(h) * sx, fz = -Math.cos(h) * sy - Math.sin(h) * sx;
    if (act.drive()) { joy.x = sx; joy.y = 0; } else { joy.x = fx; joy.y = -fz; }
    // derecha: giro por saltos de 30° (comodidad) y subir/bajar si volás
    const rx = ax(R, 2), ry = -ax(R, 3);
    if (Math.abs(rx) > 0.7) { if (!snapLock) { player.yaw -= Math.sign(rx) * Math.PI / 6; snapLock = true; } } else if (Math.abs(rx) < 0.4) snapLock = false;
    setBtn('up', bt(R, 4) || (player.fly && ry > 0.5)); setBtn('down', player.fly && ry < -0.5);
    setBtn('run', bt(L, 1) || bt(R, 1) || bt(L, 3));
    setBtn('acc', bt(R, 0)); setBtn('brk', bt(L, 0));
    if (edge('B', bt(R, 5))) act.car(); if (edge('X', bt(L, 4))) act.fly(); if (edge('Y', bt(L, 5))) act.cancel();
    // posición del rig: el jugador se mueve, la cabeza se suma
    if (act.drive()) { rig.position.set(camera.position.x, camera.position.y - 1.5, camera.position.z); } else rig.position.set(player.x, player.y - 1.7, player.z);
    rig.rotation.y = player.yaw;
    hudT -= dt; if (hudT <= 0) { hudT = 0.25; drawPanel(act.hud()); }
  }
  async function enter() {
    const info = `[${location.href}] ${navigator.userAgent}${window.self !== window.top ? ' [dentro de un iframe]' : ''}`;
    if (!navigator.xr) { alert('Este navegador no expone WebXR (navigator.xr).\n' + info); return; }
    let ok = false; try { ok = await navigator.xr.isSessionSupported('immersive-vr'); } catch (e) { ok = false; }
    if (!ok) { alert('El navegador dice que NO soporta immersive-vr.\nAbrí la página directo en el Navegador de Meta Quest (no dentro de itch.io ni de otra app).\n' + info); return; }
    let s = null, err = null;
    for (const opt of [{ optionalFeatures: ['local-floor', 'bounded-floor'] }, {}]) { try { s = await navigator.xr.requestSession('immersive-vr', opt); break; } catch (e) { err = e; } }
    if (!s) { alert('No se pudo iniciar la sesión VR: ' + (err && (err.name + ' · ' + err.message)) + '\n' + info); return; }
    try {
      s.addEventListener('end', () => { on = false; rig.position.set(0, 0, 0); rig.rotation.set(0, 0, 0); joy.x = joy.y = 0; for (const k of ['up', 'down', 'run', 'acc', 'brk']) setBtn(k, false); });
      await renderer.xr.setSession(s); act.start();
    } catch (e) { alert('Error al arrancar VR: ' + e.name + ' · ' + e.message); try { s.end(); } catch (_) {} }
  }
  return { update, enter, rig, isOn: () => on };
}
