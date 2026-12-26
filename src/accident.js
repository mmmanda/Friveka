// Accidentes: desmayo, ambulancia al centro de salud y determinación de culpa (con multa al usuario o al otro conductor)
import * as THREE from 'three';
const AMB_WAIT = 90; // segundos hasta que llega la ambulancia
export function createAccident(G) {
  const A = { state: null, t: 0, cool: 0, T: AMB_WAIT, amb: null };
  const ov = document.createElement('div'); ov.id = 'faintOv'; ov.style.cssText = 'position:fixed;inset:0;z-index:60;background:#000;opacity:0;pointer-events:none;display:flex;flex-direction:column;align-items:center;justify-content:center;color:#fff;font:600 22px system-ui;text-align:center;padding:20px;transition:opacity .6s';
  document.body.appendChild(ov);
  const fmtT = s => Math.floor(s / 60) + ':' + String(Math.max(0, Math.floor(s % 60))).padStart(2, '0');
  const circles = c => [-1.15, 1.15].map(o => [c.x + Math.cos(c.h) * o, c.z - Math.sin(c.h) * o]);
  function clinics() { const out = []; for (const t of G.tiles.values()) for (const p of t.data.p) if (p[3] === 'clinic' || p[3] === 'hospital') out.push([t.i * G.T + p[1], t.j * G.T + p[2], p[3]]); return out; }
  function nearestClinic(x, z) { let best = null, bd = 1e18; for (const c of clinics()) { const d = (c[0] - x) ** 2 + (c[1] - z) ** 2; if (d < bd) { bd = d; best = c; } } return best; }
  // ---- culpa ----
  function userFault(car, other) { // devuelve el motivo si el usuario es culpable, o null
    const q = G.roadQuery(G.tiles, G.T, car.x, car.z); const kmh = Math.abs(car.v) * 3.6;
    if (q && !q.park) { const lim = G.speedLimit(q.cls, q.name); if (kmh > lim * 1.12 + 3) return `exceso de velocidad (${Math.round(kmh)} km/h en zona de ${lim})`;
      const hx = Math.cos(car.h), hz = -Math.sin(car.h); if (q.e < 0.4 && q.n === 1 && q.ow !== 0 && (hx * q.dx + hz * q.dz) * q.ow < -0.8 && car.v > 0) return 'circular a contramano'; if (q.e > 0.4 && kmh > 12) return 'circular fuera de la calzada'; }
    if (other && other.hx !== undefined) { const fx = Math.cos(car.h), fz = -Math.sin(car.h); if (fx * other.hx + fz * other.hz > 0.7 && (car.x - other.x) * other.hx + (car.z - other.z) * other.hz < 0 && car.v > 2) return 'no guardar la distancia (choque por detrás)'; }
    return null;
  }
  function report(culprit, why, sev, extra) { // sev 0..1
    const base = Math.round((800 + sev * 4200) / 50) * 50;
    if (culprit === 'user') { const paid = Math.min(base, Math.floor(G.ECO.money)); if (paid > 0) G.pay(paid); G.law.infraction && G.law.infraction('Accidente: ' + why);
      return { title: '📋 Acta de accidente', html: `<b>Culpable: vos.</b><br>Motivo: ${why}.<br>Multa: <b>${G.fmtMoney(base)}</b>${paid < base ? ` (pagaste ${G.fmtMoney(paid)}, el resto quedó como deuda con el municipio)` : ''}.${extra || ''}` }; }
    const comp = Math.round(base * 0.5 / 50) * 50; G.earn(comp);
    return { title: '📋 Acta de accidente', html: `<b>Culpable: el otro ${extra === 'ped' ? 'conductor' : 'conductor'}.</b><br>Motivo: ${why}.<br>Multa para el otro: ${G.fmtMoney(base)}. Indemnización para vos: <b>+${G.fmtMoney(comp)}</b>.` };
  }
  A.pending = null;
  // ---- estados ----
  function faint(rep) {
    if (A.state) return; A.state = 'down'; A.t = 0; A.rep = rep; A.amb = null; G.forceExit(); A.pos = [G.player.x, G.player.z]; G.AU.sfx.crash(1);
    ov.style.opacity = '0.9'; ov.style.transition = 'opacity 1.2s'; G.toast('😵 ¡Quedaste desmayado!');
  }
  function spawnAmb() {
    const cl = nearestClinic(G.player.x, G.player.z); let sx = G.player.x - 260, sz = G.player.z, name = 'el centro de salud'; if (cl) { sx = cl[0]; sz = cl[1]; A.clinic = cl; } else A.clinic = null;
    if (Math.hypot(sx - G.player.x, sz - G.player.z) > 1400) { const a = Math.atan2(sz - G.player.z, sx - G.player.x); sx = G.player.x + Math.cos(a) * 700; sz = G.player.z + Math.sin(a) * 700; }
    const g = G.makeCar(2, 0xffffff); const stripe = new THREE.Mesh(new THREE.BoxGeometry(2.6, 0.22, 1.86), new THREE.MeshStandardMaterial({ color: 0xd22 })); stripe.position.set(-0.2, 0.7, 0); g.add(stripe);
    const l = [0, 1].map(k => { const b = new THREE.Mesh(new THREE.BoxGeometry(0.4, 0.14, 0.5), new THREE.MeshBasicMaterial({ color: k ? 0xff2020 : 0x2060ff, toneMapped: false })); b.position.set(0.1, 1.9, k ? 0.35 : -0.35); g.add(b); return b; });
    G.scene.add(g); A.amb = { x: sx, z: sz, h: 0, v: 0, mesh: g, l, t: 0 }; g.position.set(sx, 0, sz);
  }
  function wake() {
    const cl = A.clinic; let x = G.player.x, z = G.player.z; if (cl) { const st = G.nearestStreet(cl[0], cl[1], 200); if (st) { x = st.fx; z = st.fz; } else { x = cl[0] + 6; z = cl[1] + 6; } }
    G.player.x = x; G.player.z = z; G.player.y = 1.7; G.player.pitch = 0; G.player.vy = 0;
    G.ECO.hunger = Math.max(G.ECO.hunger, 60); G.ECO.thirst = Math.max(G.ECO.thirst, 60); G.saveEco && G.saveEco();
    ov.style.opacity = '0'; ov.innerHTML = ''; A.state = null; A.cool = 20; if (A.amb) { G.scene.remove(A.amb.mesh); A.amb = null; }
    G.toast('💚 Te recuperaste en el centro de salud.'); if (A.rep) G.ask(A.rep.title, A.rep.html, 'Aceptar', () => {}); A.rep = null;
  }
  A.update = (dt) => {
    A.cool = Math.max(0, A.cool - dt);
    if (A.state === 'down') {
      A.t += dt; if (A.pos) { G.player.x = A.pos[0]; G.player.z = A.pos[1]; } G.player.pitch = 1.2; G.player.y = Math.min(G.player.y, 0.5); const left = A.T - A.t;
      ov.innerHTML = `<div>😵 Estás inconsciente…</div><div style="font-size:16px;opacity:.85;margin-top:10px">🚑 Ambulancia en camino · ${fmtT(left)}</div>`;
      if (!A.amb && left <= 0) { spawnAmb(); G.AU.sfx.alert(); G.toast('🚑 Llegó la ambulancia…'); ov.style.opacity = '0.55'; }
      if (A.amb) { const a = A.amb, dx = G.player.x - a.x, dz = G.player.z - a.z, d = Math.hypot(dx, dz); a.t += dt; a.h = Math.atan2(-dz, dx); const v = Math.min(30, 8 + d * 0.5); if (d > 4) { a.x += dx / d * v * dt; a.z += dz / d * v * dt; } else { A.state = 'carry'; A.t = 0; ov.style.transition = 'opacity .6s'; ov.style.opacity = '1'; }
        a.mesh.position.set(a.x, 0, a.z); a.mesh.rotation.y = a.h; const ph = Math.floor(a.t * 4) % 2; a.l[0].visible = ph === 0; a.l[1].visible = ph === 1; if (Math.floor(a.t * 1.2) !== Math.floor((a.t - dt) * 1.2) && d < 200) G.AU.sfx.alert(); }
      return;
    }
    if (A.state === 'carry') { A.t += dt; ov.innerHTML = `<div>🚑 Te llevan al centro de salud…</div>`; if (A.t > 2.5) { A.state = 'rest'; A.t = 0; } return; }
    if (A.state === 'rest') { A.t += dt; ov.innerHTML = `<div>🏥 Recuperándote en el centro de salud…</div><div style="font-size:16px;opacity:.85;margin-top:10px">${Math.min(100, Math.round(A.t / 12 * 100))}%</div>`; if (A.t > 12) wake(); return; }
    if (A.cool > 0 || G.intro()) return;
    const drive = G.getDrive(), P = G.player, car = drive && !drive.passenger ? drive.car : null;
    G.frame++; if (G.frame % 2) return;
    // 1) el usuario conduciendo atropella countryballs
    if (car && Math.abs(car.v) > 3) { const cc = circles(car);
      for (const t of G.tiles.values()) { const bs = t.props && t.props.userData.balls; if (!bs) continue; for (const b of bs) { if (b.down > 0 || !b.g.visible) continue; if ((b.x - car.x) ** 2 + (b.z - car.z) ** 2 > 36) continue;
        for (const c of cc) if ((b.x - c[0]) ** 2 + (b.z - c[1]) ** 2 < 1.9 * 1.9) { b.down = 6; A.cool = 12; const sev = Math.min(1, Math.abs(car.v) / 20); G.AU.sfx.crash(0.6);
          const rep = report('user', userFault(car, null) || 'atropellar a un countryball', sev, '<br>Atropellaste a un countryball.'); if (Math.abs(car.v) > 9) faint(rep); else { G.toast('💥 ¡Atropellaste a un countryball!'); G.ask(rep.title, rep.html, 'Aceptar', () => {}); } return; } } } }
    // 2) autos NPC en movimiento contra vos (a pie o en auto)
    for (const t of G.tiles.values()) { const cs = t.props && t.props.userData.cars; if (!cs) continue;
      for (const n of cs) { if (n.gone || !n.path || n.v < 1.5) continue; if ((n.x - P.x) ** 2 + (n.z - P.z) ** 2 > 100) continue; const nc = circles(n);
        if (!car) { if (drive) continue; for (const c of nc) if ((P.x - c[0]) ** 2 + (P.z - c[1]) ** 2 < 1.5 * 1.5) { A.cool = 12; n.stun = 3; const q = G.roadQuery(G.tiles, G.T, P.x, P.z); const mine = q && !q.park && q.e < -0.4; const sev = Math.min(1, n.v / 14);
          const rep = mine ? report('user', 'cruzar por la calzada fuera de la esquina', sev * 0.5, '<br>Un auto te atropelló.') : report('npc', 'el otro conductor atropelló a un peatón', sev, 'ped'); faint(rep); return; } }
        else { const uc = circles(car); let hit = false; for (const a of nc) for (const b of uc) if ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 < 2.1 * 2.1) hit = true; if (!hit) continue;
          const uvx = Math.cos(car.h) * car.v, uvz = -Math.sin(car.h) * car.v, rel = Math.hypot(uvx - n.hx * n.v, uvz - n.hz * n.v); if (rel < 4) continue; A.cool = 12; n.stun = 3; const sev = Math.min(1, rel / 20); const why = userFault(car, n);
          G.AU.sfx.crash(0.4 + sev); const rep = why ? report('user', why, sev) : report('npc', 'el otro conductor no respetó tu paso', sev); car.cond = Math.max(0, (car.cond ?? 100) - 4 - sev * 14); car.v *= -0.2;
          if (rel > 11) faint(rep); else { G.toast('💥 ¡Choque!'); G.ask(rep.title, rep.html, 'Aceptar', () => {}); } return; } } }
  };
  // choque del usuario contra un auto NPC al avanzar (lo avisa crash())
  A.onCarCrash = (c, ho, v) => { if (A.state || A.cool > 0 || !ho || ho.police || ho.k === undefined) return; A.cool = 12; const sev = Math.min(1, Math.abs(v) / 20), why = userFault(c, ho); const rep = why ? report('user', why, sev) : report('npc', 'el otro vehículo estaba mal ubicado', sev * 0.6); if (Math.abs(v) > 12) faint(rep); else G.ask(rep.title, rep.html, 'Aceptar', () => {}); };
  A.down = () => !!A.state;
  return A;
}
