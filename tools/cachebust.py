#!/usr/bin/env python3
"""Rompe la caché del navegador: reescribe el importmap de index.html (y VR/q3/index.html) con ?v=<versión> para cada módulo de src/. Correr después de subir la versión."""
import glob, json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for f in ('index.html', 'VR/q3/index.html'):
    p = os.path.join(ROOT, f); s = open(p).read(); v = re.search(r'Friveq Mapping · v([\d.]+)', s).group(1)
    mods = sorted(glob.glob(os.path.join(ROOT, 'src/**/*.js'), recursive=True)); imp = {'three': './vendor/three.module.js'}
    for m in mods: r = './' + os.path.relpath(m, ROOT).replace(os.sep, '/'); imp[r] = f'{r}?v={v}'
    s = re.sub(r'<script type="importmap">.*?</script>', '<script type="importmap">' + json.dumps({'imports': imp}) + '</script>', s, count=1, flags=re.S)
    s = re.sub(r'<script type="module" src="\./src/main\.js[^"]*">', f'<script type="module" src="./src/main.js?v={v}">', s, count=1)
    open(p, 'w').write(s); print(f, 'v' + v, len(mods), 'módulos')
