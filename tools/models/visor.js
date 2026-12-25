// Visor del taller: node visor.js <id> -> vista.png, detalle.png, tecnica.png con la luz y el material reales del juego
const { chromium } = require('playwright'); const fs = require('fs'), path = require('path'); const REPO = path.resolve(__dirname, '../..'); const TALLER = process.env.TALLER || '/tmp/claude-0/s/874301402137/scratchpad/taller';
const id = process.argv[2]; const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.png': 'image/png', '.bin': 'application/octet-stream' };
const lock = require('child_process');
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }); const p = await (await b.newContext({ viewport: { width: 1600, height: 1000 } })).newPage(); const errs = [];
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error' && !/404/.test(m.text())) errs.push(m.text().slice(0, 400)); });
  await p.route('http://f.test/**', r => { const u = decodeURIComponent(new URL(r.request().url()).pathname).slice(1); const f = u === 'visor.html' || u === 'visor_pagina.js' ? path.join(__dirname, u) : u.startsWith('t/') ? path.join(TALLER, u.slice(2)) : path.join(REPO, u); if (!fs.existsSync(f)) return r.fulfill({ status: 404, body: '' }); r.fulfill({ contentType: MIME[path.extname(f)] || 'application/octet-stream', body: fs.readFileSync(f) }); });
  await p.goto('http://f.test/visor.html?id=' + id); await p.waitForFunction(() => window.__listo || window.__error, null, { timeout: 90000 }); const e = await p.evaluate(() => window.__error); if (e) { console.log('ERROR visor:', e); process.exit(1); }
  for (const h of ['vista', 'detalle', 'tecnica']) { await p.evaluate(h => window.__hoja(h), h); await p.screenshot({ path: path.join(TALLER, id, h + '.png') }); }
  if (errs.length) console.log('ERROR visor:', errs[0]); console.log(['vista', 'detalle', 'tecnica'].map(h => path.join(TALLER, id, h + '.png')).join('\n')); await b.close();
})();
