#!/usr/bin/env python3
"""Genera data/world/addr.json: numeración de calles. Cada cuadra = 100 números (entre sus dos veredas); calles del mismo nombre dentro de un mismo Sector forman UNA sola calle aunque se corten.
Rutas (Ruta Provincial/Nacional, autopistas, accesos) no se numeran: se miden por km. Uso: python3 tools/make_addr.py"""
import json, math, os, re, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); T = 4000
man = json.load(open(f'{ROOT}/data/world/manifest.json'))
areas = json.load(open(f'{ROOT}/data/world/areas.json'))
SECT = {a[0]: a[2] for a in areas if a[1] == 'sector'}
def inside(f, x, z):
    c = False; n = len(f) // 2
    for a in range(n):
        b = (a + 1) % n; x1, z1, x2, z2 = f[2*a], f[2*a+1], f[2*b], f[2*b+1]
        if (z1 > z) != (z2 > z) and x < (x2 - x1) * (z - z1) / (z2 - z1) + x1: c = not c
    return c
def sector(x, z):
    for k, f in SECT.items():
        if inside(f, x, z): return k
    return None
SKIP = {'river', 'runway', 'taxiway', 'footway', 'pedestrian', 'steps', 'path', 'track'}
roads = []
for k in man['tiles']:
    i, j = map(int, k.split('_')); t = json.load(open(f'{ROOT}/data/world/tiles/{k}.json'))
    for r in t['r']:
        if r[0] in SKIP: continue
        f = r[3]; roads.append((r[0], r[2] or '', [(f[a] + i * T, f[a + 1] + j * T) for a in range(0, len(f), 2)]))
ROUTE = re.compile(r'^(Ruta (Provincial|Nacional)|Autopista|Acceso)', re.I)
def is_route(cls, name): return cls in ('motorway', 'trunk') or bool(ROUTE.match(name))
segs = []  # (ax,az,bx,bz,name,sector,route)
for cls, name, p in roads:
    rt = is_route(cls, name)
    for a in range(len(p) - 1):
        (x0, z0), (x1, z1) = p[a], p[a + 1]; mx, mz = (x0 + x1) / 2, (z0 + z1) / 2
        segs.append((x0, z0, x1, z1, name, None if rt else sector(mx, mz), rt, cls))
GS = 150; grid = collections.defaultdict(list)
for n, s in enumerate(segs):
    for gx in range(int(min(s[0], s[2]) // GS), int(max(s[0], s[2]) // GS) + 1):
        for gz in range(int(min(s[1], s[3]) // GS), int(max(s[1], s[3]) // GS) + 1): grid[(gx, gz)].append(n)
groups = collections.defaultdict(list)
for n, s in enumerate(segs):
    if not s[4]: continue
    if s[6]: groups['R|' + s[4]].append(n)
    elif s[5]: groups[s[4] + '|' + s[5]].append(n)
out = {}
for key, ids in groups.items():
    sx = sz = sw = 0; mxx = mzz = mxz = 0
    for n in ids:
        x0, z0, x1, z1 = segs[n][:4]; L = math.hypot(x1 - x0, z1 - z0) or 1e-6; dx, dz = (x1 - x0) / L, (z1 - z0) / L
        if dx < 0 or (abs(dx) < 1e-9 and dz < 0): dx, dz = -dx, -dz
        mxx += L * dx * dx; mzz += L * dz * dz; mxz += L * dx * dz
    th = 0.5 * math.atan2(2 * mxz, mxx - mzz); dx, dz = math.cos(th), math.sin(th)
    if dx < 0 or (abs(dx) < 1e-9 and dz < 0): dx, dz = -dx, -dz
    pr = lambda x, z: x * dx + z * dz
    ss = [pr(segs[n][0], segs[n][1]) for n in ids] + [pr(segs[n][2], segs[n][3]) for n in ids]; lo, hi = min(ss), max(ss)
    if key.startswith('R|'): out[key] = {'d': [round(dx, 5), round(dz, 5)], 'o': round(lo, 1)}; continue
    cuts = {lo, hi}; name = segs[ids[0]][4]
    for n in ids:
        a = segs[n]; ax, az, bx, bz = a[:4]; rx, rz = bx - ax, bz - az
        cand = set()
        for gx in range(int(min(ax, bx) // GS), int(max(ax, bx) // GS) + 1):
            for gz in range(int(min(az, bz) // GS), int(max(az, bz) // GS) + 1): cand.update(grid[(gx, gz)])
        for m in cand:
            b = segs[m]
            if b[4] == name and b[5] == a[5]: continue
            cx0, cz0, cx1, cz1 = b[:4]; qx, qz = cx1 - cx0, cz1 - cz0; den = rx * qz - rz * qx
            if abs(den) < 1e-9: continue
            u = ((cx0 - ax) * qz - (cz0 - az) * qx) / den; v = ((cx0 - ax) * rz - (cz0 - az) * rx) / den
            if -0.02 <= u <= 1.02 and -0.02 <= v <= 1.02: cuts.add(round(pr(ax + rx * u, az + rz * u), 1))
    cs = sorted(cuts); m = [cs[0]]
    for c in cs[1:]:
        if c - m[-1] >= 22: m.append(c)
        elif c == cs[-1]: m[-1] = c
    out[key] = {'d': [round(dx, 5), round(dz, 5)], 'c': m}
json.dump(out, open(f'{ROOT}/data/world/addr.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(out), 'calles/rutas', sum(1 for k in out if k.startswith('R|')), 'rutas', os.path.getsize(f'{ROOT}/data/world/addr.json') // 1024, 'KB')
