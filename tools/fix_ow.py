#!/usr/bin/env python3
"""Une pares de calzadas de un solo sentido que coinciden (misma calle, sentidos opuestos, mismo trazado)
en una sola calle de doble mano (ow=0). Uso: python3 tools/fix_ow.py [data/world/tiles]"""
import json, glob, sys, math
D = sys.argv[1] if len(sys.argv) > 1 else 'data/world/tiles'
def dseg(p, f):
    b = 1e9
    for i in range(0, len(f) - 2, 2):
        ax, az, bx, bz = f[i], f[i+1], f[i+2], f[i+3]; dx, dz = bx-ax, bz-az; L = dx*dx+dz*dz
        u = max(0, min(1, ((p[0]-ax)*dx+(p[1]-az)*dz)/L)) if L else 0
        b = min(b, math.hypot(p[0]-ax-u*dx, p[1]-az-u*dz))
    return b
def dense(f, st=4):
    out = []
    for i in range(0, len(f) - 2, 2):
        ax, az, bx, bz = f[i], f[i+1], f[i+2], f[i+3]; n = max(1, int(math.hypot(bx-ax, bz-az)/st))
        out += [(ax+(bx-ax)*k/n, az+(bz-az)*k/n) for k in range(n)]
    out.append((f[-2], f[-1])); return out
T = 4000.0
files = {}; items = []  # (fn, idx, nombre, ow, pts mundo)
for fn in glob.glob(D + '/*.json'):
    d = json.load(open(fn)); files[fn] = d; b = fn.split('/')[-1][:-5].split('_'); ox, oz = int(b[0]) * T, int(b[1]) * T
    for k, r in enumerate(d['r']):
        if len(r) > 4 and r[4] != 0 and r[2]:
            f = r[3]; w = []; [w.extend([f[j] + ox, f[j+1] + oz]) for j in range(0, len(f), 2)]
            items.append((fn, k, r[2], r[4], w))
tot = 0; hit = set()
for a in range(len(items)):
    for b in range(a + 1, len(items)):
        A, B = items[a], items[b]
        if A[2] != B[2] or A[3] == 0 or B[3] == 0: continue
        fa, fb = A[4], B[4]; dd = (fa[-2]-fa[0])*(fb[-2]-fb[0]) + (fa[-1]-fa[1])*(fb[-1]-fb[1])
        if A[3] * B[3] * (1 if dd > 0 else -1) != -1: continue
        if all(dseg(p, fb) < 2.5 for p in dense(fa)) and all(dseg(p, fa) < 2.5 for p in dense(fb)): hit.add((A[0], A[1])); hit.add((B[0], B[1])); tot += 1
for fn, d in files.items():
    ch = False
    for k, r in enumerate(d['r']):
        if (fn, k) in hit: r[4] = 0; ch = True
    if ch: json.dump(d, open(fn, 'w'), separators=(',', ':'), ensure_ascii=False)
print('pares unidos:', tot)
