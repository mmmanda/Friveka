#!/usr/bin/env python3
"""Genera data/interiors.json: edificios con interior (Sector 1).  Uso: python3 tools/make_interiors.py"""
import json, math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)))); from kindmap import kind_of
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TD = os.path.join(ROOT, 'data/world/tiles'); T = 4000
cache = {}
def tile(i, j):
    k = f'{i}_{j}'
    if k not in cache:
        f = f'{TD}/{k}.json'; cache[k] = json.load(open(f)) if os.path.exists(f) else {'b': [], 'p': [], 'r': [], 'a': []}
    return cache[k]
def inside(f, x, z):
    c = False; n = len(f) // 2
    for a in range(n):
        b = (a + 1) % n; x1, z1, x2, z2 = f[2*a], f[2*a+1], f[2*b], f[2*b+1]
        if (z1 > z) != (z2 > z) and x < (x2 - x1) * (z - z1) / (z2 - z1) + x1: c = not c
    return c
def rect_in(f, r):
    x0, z0, x1, z1 = r
    for k in range(0, 9):
        t = k / 8
        for (x, z) in ((x0 + (x1 - x0) * t, z0), (x0 + (x1 - x0) * t, z1), (x0, z0 + (z1 - z0) * t), (x1, z0 + (z1 - z0) * t)):
            if not inside(f, x, z): return False
    return True
def best_rect(f):
    xs = sorted(set(f[0::2])); zs = sorted(set(f[1::2])); best = None; ba = 0
    # candidatos: vértices y puntos intermedios
    def grid(v):
        lo, hi = min(v), max(v); return sorted(set(v + [lo + (hi - lo) * k / 16 for k in range(17)]))
    cx = grid(xs); cz = grid(zs)
    for a in range(len(cx)):
        for b in range(a + 1, len(cx)):
            for c in range(len(cz)):
                for d in range(c + 1, len(cz)):
                    ar = (cx[b] - cx[a]) * (cz[d] - cz[c])
                    if ar <= ba: continue
                    if rect_in(f, (cx[a], cz[c], cx[b], cz[d])): best = (cx[a], cz[c], cx[b], cz[d]); ba = ar
    return best
def door_side(t, r, prefer=None):
    if prefer: return prefer
    x0, z0, x1, z1 = r; best = None; bd = 1e9
    mids = {'N': ((x0 + x1) / 2, z0 - 8), 'S': ((x0 + x1) / 2, z1 + 8), 'W': (x0 - 8, (z0 + z1) / 2), 'E': (x1 + 8, (z0 + z1) / 2)}
    for side, (mx, mz) in mids.items():
        for rr in t['r']:
            if rr[0] in ('river', 'footway', 'track', 'path'): continue
            p = rr[3]
            for i in range(0, len(p) - 2, 2):
                ax, az, bx, bz = p[i], p[i+1], p[i+2], p[i+3]; dx, dz = bx - ax, bz - az; L = dx*dx + dz*dz
                u = max(0, min(1, ((mx - ax) * dx + (mz - az) * dz) / L)) if L else 0
                d = math.hypot(mx - ax - u * dx, mz - az - u * dz) - rr[1] / 2
                if d < bd: bd = d; best = side
    return best
def inner_roads(t, r):
    x0, z0, x1, z1 = r; out = []
    for rr in t['r']:
        p = rr[3]; pts = [(p[i], p[i+1]) for i in range(0, len(p), 2)]
        if any(x0 - 1 <= x <= x1 + 1 and z0 - 1 <= z <= z1 + 1 for x, z in pts) and max(abs(a - b) for (a, _), (b, _) in zip(pts, pts[1:] + pts[:1])) < 1500:
            seg = [v for xy in pts for v in xy]; out.append({'cls': rr[0], 'w': rr[1], 'name': rr[2], 'pts': [round(v, 1) for v in seg]})
    return out
# (clave, x, z, tipo, marca/nombre, puerta opcional)
TG = [
 ('jardin2', -1505, 2927, 'kinder', 'Jardín Infantil N2 "El Oso Celeste"', None),
 ('comunitario1', -1233, 2898, 'comunitario', 'Centro Comunitario Sector 1', None),
 ('almacen_romano', -974, 2794, 'almacen', 'Almacén Barrio Romano', None),
 ('escuela1', -937, 2441, 'escuela', 'Escuela Primaria y Secundaria N1 "Fransisco de Aguirre"', None),
 ('almacen_manantial', -782, 2292, 'almacen', 'Almacén Barrio Manantial', None),
 ('escuela5', -629, 2598, 'escuela', 'Escuela Secundaria N5 "Canasto de estudio"', None),
 ('jardin6', -665, 2633, 'kinder', 'Jardín de Infantes N6 "Alfombra de tigre"', None),
 ('laanonima', -227, 2777, 'laanonima', 'La Anónima', None),
 ('tucuman', -179, 2600, 'tucuman', 'Tucumán Kiosco Ciudad de Friveka', None),
 ('biblioteca1', -179, 2297, 'biblioteca', 'Biblioteca pública y escolar Sector 1', None),
 ('escuela3', -103, 2222, 'escuela', 'Escuela Provincial N3 "Castro"', None),
 ('escuela4', -28, 2898, 'escuela', 'Escuela Católica Primaria N4 "San Nicolás"', None),
 ('escuela8', 273, 2485, 'escuela', 'Escuela N8 "La Madrid"', None),
 ('salud1', 348, 2822, 'salud', 'Centro de Salud Sector 1', 'S'),
 ('escuela7', 574, 1692, 'escuela', 'Escuela Nacional N7 "Friveka"', None),
 ('paseo1', 650, 2373, 'paseo', 'Paseo Libertad Sector 1', 'S'),
 ('kfc1', 586, 2433, 'kfc', 'KFC Sector 1', 'E'),
 ('mcd1', 584, 2370, 'mcdonalds', "McDonald's Sector 1", 'E'),
 ('starbucks1', 582, 2305, 'starbucks', 'Starbucks Sector 1', 'E'),
 ('mckio1', 720, 2426, 'mckio', 'McKio - Sector 1', 'W'),
 ('muni1', 720, 2382, 'municipalidad', 'Municipalidad de Friveka Sector 1', 'W'),
 ('cda1', 720, 2405, 'centro_atencion', 'Centro de Atención - Paseo Libertad 1', 'W'),
 ('dobles1', 720, 2449, 'zapatillas', 'Zapatillas DobleM - Sector 1', 'W'),
 ('carrefour1', 741, 2320, 'carrefour', 'Carrefour Sector 1', 'W'),
 ('mostaza1', 71, 2778, 'mostaza', 'Mostaza', None),
 ('kiosco_mun1', 527, 1442, 'kiosco_mun', 'Kiosco Municipal 1', None),
 ('comisaria1', 725, 936, 'comisaria', 'Comisaría Sector 1', None),
 ('almacen_rodriguez', 901, 2751, 'rodriguez', 'Almacén y Paseo Rodríguez', 'W'),
]
for n, (x, z) in enumerate([(-1416, 2236), (-1140, 2867), (-570, 2325), (-570, 2923), (-1560, 2658), (30, 2779), (366, 2406), (542, 2841), (1000, 2841)]):
    TG.append((f'open25_{n+1}', x, z, 'open25', 'OPEN 25HS!', None))
# ---------- Sector 2 ----------
for key, x, z, kind, name, pref in [
 ('mostaza2', 1444.6, 2654.1, 'mostaza', 'Mostaza', None), ('salud2', 1553.0, 2372.8, 'salud', 'Centro de Salud Sector 2', None), ('comisaria2', 1176.6, 1389.7, 'comisaria', 'Comisaría Sector 2', None),
 ('comunitario2', 1176.6, 2297.2, 'comunitario', 'Centro Comunitario y Biblioteca pública Sector 2', None), ('kiosco_mun2', 2682.4, 2751.0, 'kiosco_mun', 'Kiosco Municipal 2', None), ('kiosco_mun3', 1176.6, 2599.7, 'kiosco_mun', 'Kiosco Municipal 3', None),
 ('dia1', 1881.5, 2111.7, 'dia', 'DIA', None), ('farmacity_s', 2474.2, 2113.5, 'farmacity', 'Farmacity', None), ('joshua1', 2080.1, 1994.7, 'joshua', 'Almacenes Joshua González N1', None), ('joshua2', 1628.3, 1692.2, 'joshua', 'Almacenes Joshua González N2', None)]:
    TG.append((key, x, z, kind, name, pref))
for n, (x, z) in enumerate([(1294.6, 2236.0), (1445.2, 1631.0), (1445.2, 2689.7), (1837.3, 2113.3), (2040.1, 1479.7), (2291.6, 2778.8), (2442.2, 1659.6), (2442.2, 2113.3)]):
    TG.append((f'open25_s2_{n+1}', x, z, 'open25', 'OPEN 25HS!', None))
for key, x, z, kind, name in [('escuela10', 1915.5, 1595.9, 'escuela', 'Escuela N10 La Madrid'), ('colegio11', 1176.6, 1692.2, 'escuela', 'Colegio Privado N11 "Pequeña Gran Enseñanza"'), ('escuela12', 1106.0, 1994.7, 'escuela', 'Escuela N12 "Los Anchos"'),
    ('escuela13', 2117.3, 2448.5, 'escuela', 'Escuela N13 "Escolaridad Los Arroyos"'), ('escuela17', 2531.9, 1809.4, 'escuela', 'Escuela N17 "Andenes del Futuro"'), ('jardin18', 2565.8, 1885.1, 'kinder', 'Jardín de Infantes N18 "La Jirafa Azul"')]:
    TG.append((key, x, z, kind, name, None))
# ---------- Sector 3 (polígonos reales de provincia-friveka-final.json) ----------
for key, x, z, kind, name in [
 ('burgerking3', 2930, 1508, 'burgerking', 'Burger King'), ('ypf3', 2532, 1057, 'ypf', 'Estación de Servicio YPF Sector 3'), ('ypffull3', 2494, 1052, 'ypffull', 'YPF Full'),
 ('terminal3', 2779, 985, 'terminal', 'Terminal de la Ciudad de Friveka'), ('carrefour3', 2936, 1415, 'carrefour', 'Carrefour'), ('starbucks3', 2710, 1750, 'starbucks', 'Starbucks'), ('grido3', 2711, 1781, 'grido', 'Grido'),
 ('salud3', 2908, 1768, 'salud', 'Centro de Salud Sector 3'), ('comisaria3', 1478, 785, 'comisaria', 'Comisaría Sector 3'), ('comunitario3', 2231, 1541, 'comunitario', 'Centro Comunitario y Biblioteca pública Sector 3'),
 ('kiosco_mun4', 3285, 1995, 'kiosco_mun', 'Kiosco Municipal 4'), ('mostaza3b', 3381, 2778, 'mostaza', 'Mostaza'), ('joshua3', 2532, 785, 'joshua', 'Almacenes Joshua González N3'),
 ('escuela14', 1930, 1204, 'escuela', 'Escuela N14 "Juana Azurduy"'), ('escuela16', 2231, 1087, 'escuela', 'Escuela Técnica N16 "Ingeniero Friveka"'), ('escuela19', 3431, 785, 'escuela', 'Escuela Provincial N19 "Lola Mora"'), ('escuela20', 2833, 2146, 'escuela', 'Colegio Secundario N20 "Terminal del Saber"'),
 ('jardin15', 1963, 1280, 'kinder', 'Jardín de Infantes N15 "Los Pichoncitos"'),
 ('alm_andenes', 2488, 892, 'almacen', 'Almacén Barrio Los Andenes'), ('alm_plazaeste', 1823, 1043, 'almacen', 'Almacén Barrio Plaza Este'), ('alm_sancayetano', 3472, 1648, 'almacen', 'Almacén Barrio San Cayetano'), ('alm_terminal', 3241, 829, 'almacen', 'Almacén Barrio Terminal'), ('alm_greenman', 3178, 2190, 'almacen', 'Almacén Barrio Villa Greenman')]:
    TG.append((key, x, z, kind, name, None))
for n, (x, z) in enumerate([(1539, 1055), (2258, 692), (2560, 1177), (2894, 1508), (3195, 2023), (3346, 1357), (3456, 875), (3346, 2779)]):
    TG.append((f'open25_s3_{n+1}', x, z, 'open25', 'OPEN 25HS!', None))
# pendientes de la auditoría (polígonos reales): resto de OPEN 25HS, DIA, La Anónima, Grido y Escuela N9 de los Sectores 1-3
for key, x, z, kind, name in [('escuela9', 3134, 2898, 'escuela', 'Escuela N9 "Domingo F. Sarmiento"'), ('dia2b', 1233, 2922, 'dia', 'DIA'), ('laanonima2', 1279, 2921, 'laanonima', 'La Anónima'), ('grido3b', 3045, 2924, 'grido', 'Grido')]:
    TG.append((key, x, z, kind, name, None))
for n, (x, z) in enumerate([(2743, 2476), (1000, 1328), (2894, 2923), (1087, 830), (1837, 2923), (301, 1328), (183, 1871), (786, 1962)]):
    TG.append((f'open25_aud{n+1}', x, z, 'open25', 'OPEN 25HS!', None))
# marcas nuevas (Sectores 4-8): pruebas de diseño; los Paseos de esos sectores se arman en la tanda siguiente
for key, x, z, kind, name in [('cine6', 729, -1033, 'cine', 'Cine Libertad'), ('chango7', -1308, -413, 'chango', 'ChangoMâs Sector 7'), ('coto5', 1252, -867, 'coto', 'Coto Sector 5'), ('freddo7', -1368, -353, 'freddo', 'Freddo Sector 7'), ('fravega4', 3414, 24, 'fravega', 'Frávega Sector 4')]:
    TG.append((key, x, z, kind, name, None))
for key, x, z, kind, name in json.load(open(os.path.join(ROOT, 'tools/s48.json'))):
    TG.append((key, x, z, kind, name, None))
IDS = {'mckio1': 'w2182', 'muni1': 'w2188', 'cda1': 'w2185', 'dobles1': 'w2178', 'paseo1': 'w2068', 'tucuman': 'w2012'}
# locales del Paseo: pegados entre sí y a las paredes; una sola puerta hacia el pasillo central (x 626-692)
MALLRECT = {'starbucks1': (508.5, 2256.5, 626.0, 2339.0), 'mcd1': (508.5, 2339.0, 626.0, 2403.0), 'kfc1': (508.5, 2403.0, 626.0, 2465.5),
            'carrefour1': (692.0, 2256.5, 759.0, 2371.6), 'muni1': (692.0, 2371.6, 744.0, 2395.5), 'cda1': (692.0, 2395.5, 744.0, 2419.0),
            'mckio1': (692.0, 2419.0, 744.0, 2442.5), 'dobles1': (692.0, 2442.5, 744.5, 2466.0)}
MALLN = {'kfc1': 1, 'dobles1': 2, 'mcd1': 3, 'mckio1': 4, 'starbucks1': 5, 'cda1': 6, 'muni1': 7, 'carrefour1': 8}
MALL = {'starbucks1', 'mcd1', 'kfc1', 'carrefour1', 'mckio1', 'muni1', 'cda1', 'dobles1'}
out = []
for key, x, z, kind, name, pref in TG:
    i, j = math.floor(x / T), math.floor(z / T); t = tile(i, j); X, Z = x - T * i, z - T * j
    poi = [q for q in t['p'] if abs(q[1] - X) < 25 and abs(q[2] - Z) < 25]; ids = [q[0] for q in poi]
    bs = [b for b in t['b'] if b[0] in ids and (b[0].startswith('w') or b[0].startswith('wc'))] or [b for b in t['b'] if inside(b[3], X, Z)]
    if key in IDS: bs = [b for b in t['b'] if b[0] == IDS[key]]
    if kind in ('kfc', 'mcdonalds', 'starbucks', 'carrefour', 'mckio'): bs = [b for b in bs if b[0] != 'w2068'] or bs
    if not bs: print('SIN EDIFICIO', key); continue
    b = bs[0]
    f = b[3]; r = best_rect(f)
    if key == 'salud1': r = (r[0], r[1], r[2], 2822.0 - 0)  # el estacionamiento (calle interior) queda al sur
    if kind == 'paseo': r = (508.0, 2256.0, 759.5, 2466.0)  # el estacionamiento (calle en anillo) queda afuera
    if key in MALLRECT: r = MALLRECT[key]
    d = door_side(t, r, pref)
    if key.startswith('s48'):
        CAP = {'open25': (40, 30), 'almacen': (40, 30), 'kiosco_mun': (36, 28), 'bomberos': (70, 55), 'escuela': (90, 60), 'kinder': (60, 45), 'hospital': (120, 80), 'teatro': (80, 70), 'palacio': (100, 70), 'universidad': (100, 60), 'reciclaje': (80, 60), 'capilla': (30, 40), 'vivero': (60, 45), 'carrefour': (90, 65), 'dia': (60, 40), 'laanonima': (70, 50), 'salud': (60, 45), 'comisaria': (70, 50), 'comunitario': (60, 45), 'biblioteca': (70, 50)}
        cw, cd = CAP.get(kind, (60, 40)); x0, z0, x1, z1 = r; ew = d in 'NS'
        wid, dep = (x1 - x0, z1 - z0) if ew else (z1 - z0, x1 - x0); nw, nd = min(wid, cw), min(dep, cd)
        if ew: mx = (x0 + x1) / 2; x0, x1 = mx - nw / 2, mx + nw / 2; z0, z1 = (z0, z0 + nd) if d == 'N' else (z1 - nd, z1)
        else: mz = (z0 + z1) / 2; z0, z1 = mz - nw / 2, mz + nw / 2; x0, x1 = (x0, x0 + nd) if d == 'W' else (x1 - nd, x1)
        r = (x0, z0, x1, z1)
    e = {'key': key, 'id': b[0], 'tile': [i, j], 'kind': kind, 'name': name, 'rect': [round(v, 1) for v in r], 'door': d, 'poly': f, 'h0': b[1]}
    if key in MALL: e['mall'] = True; e['n'] = MALLN[key]
    if kind == 'paseo': e['cut'] = [744.5, 2372.0]; e['stores'] = [[*MALLRECT[k], ('E' if MALLRECT[k][0] < 600 else 'W'), KK] for k, KK in [('kfc1','kfc'),('mcd1','mcdonalds'),('starbucks1','starbucks'),('carrefour1','carrefour'),('muni1','municipalidad'),('cda1','centro_atencion'),('mckio1','mckio'),('dobles1','zapatillas')]]; e['locals'] = [[KK, MALLN[k]] for k, KK in [('kfc1','kfc'),('mcd1','mcdonalds'),('starbucks1','starbucks'),('carrefour1','carrefour'),('muni1','municipalidad'),('cda1','centro_atencion'),('mckio1','mckio'),('dobles1','zapatillas')]]  # al sur de z=2372 la pared este retrocede a x=744.5
    if kind == 'rodriguez': e['doorU'] = round(2753 - r[1], 1)
    if kind in ('salud', 'almacen', 'rodriguez'): e['roads'] = inner_roads(t, r)
    out.append(e)

# Paseo Libertad S2: locales pegados; el pasillo central va de x 2403 a 2497; carrefour al fondo (norte)
EXPL = {'paseo2': ((2340, 2574, 2552, 2769.5), 'S', 'w2479', 'paseo'), 'carrefour2': ((2340, 2574, 2552, 2642), 'S', 'w2493', 'carrefour'),
        'wendys2': ((2340, 2642, 2403, 2702), 'E', 'w2497', 'wendys'), 'grido2': ((2340, 2702, 2403, 2769.5), 'E', 'w2501', 'grido'),
        'mckio2': ((2497, 2642, 2552, 2661), 'W', 'w2505', 'mckio'), 'cda2': ((2497, 2661, 2552, 2692), 'W', 'w2508', 'centro_atencion'), 'muni2': ((2497, 2692, 2552, 2706), 'W', 'w2511', 'municipalidad'),
        'farma2': ((2497, 2706, 2552, 2723), 'W', 'w2514', 'farmacity'), 'marathon2': ((2497, 2723, 2552, 2751), 'W', 'w2517', 'marathon'), 'mcpostres2': ((2497, 2751, 2563, 2769.5), 'W', 'w2520', 'mcpostres')}
NAMES2 = {'paseo2': 'Paseo Libertad Sector 2', 'carrefour2': 'Carrefour Sector 2', 'wendys2': "Wendy's Sector 2", 'grido2': 'Grido Sector 2', 'mckio2': 'McKio Sector 2', 'cda2': 'Centro de Atención - Paseo Libertad 2', 'muni2': 'Municipalidad de Friveka Sector 2', 'farma2': 'Farmacity Sector 2', 'marathon2': 'Marathon Sector 2', 'mcpostres2': "McDonald's Postres Sector 2"}
N2 = {'grido2': 1, 'marathon2': 2, 'wendys2': 3, 'farma2': 4, 'muni2': 5, 'cda2': 6, 'mckio2': 7, 'carrefour2': 8}
t0 = tile(0, 0)
def bpoly(i):
    return [b for b in t0['b'] if b[0] == i][0]
out2 = []
stores2 = [[*EXPL[k][0], EXPL[k][1], EXPL[k][3]] for k in N2 if k not in ('carrefour2',)]
for k, (r, d, wid, kind) in EXPL.items():
    b = bpoly(wid); e = {'key': k, 'id': wid, 'tile': [0, 0], 'kind': kind, 'name': NAMES2[k], 'rect': list(r), 'door': d, 'poly': b[3], 'h0': b[1]}
    if k in N2: e['mall'] = True; e['n'] = N2[k]
    if k == 'paseo2': e['stores'] = stores2; e['locals'] = [[EXPL[q][3], n] for q, n in N2.items()]; e['gap'] = [0, 18.5]
    out2.append(e)
for wid in ('w2524', 'w2527'):  # pabellones sueltos que quedarían dentro del Paseo: se suprimen
    b = bpoly(wid); f = b[3]; out2.append({'key': 'void_' + wid, 'id': wid, 'tile': [0, 0], 'kind': 'void', 'name': '', 'rect': [min(f[0::2]), min(f[1::2]), max(f[0::2]), max(f[1::2])], 'door': 'S', 'poly': f, 'h0': b[1]})
# Shopping Sergio Brandan Capital Sur (wc37): 13 locales en dos hileras frente a la galería (z 2109-2122); entrada al sur
SUB = [('wc38', 'el_sol', 'Autoservicio El Sol', (1114, 2082, 1144, 2109), 'S'), ('wc39', 'despensa', 'Despensa Grande', (1145, 2082, 1160, 2109), 'S'), ('wc40', 'libreria', 'Librería La Esquina', (1161, 2082, 1176, 2109), 'S'),
       ('wc41', 'mckio', 'McKio', (1177, 2082, 1192, 2109), 'S'), ('wc42', 'open25', 'OPEN 25HS!', (1192, 2082, 1207, 2109), 'S'), ('wc43', 'cafe_aire', 'Café del Aire', (1208, 2082, 1223, 2109), 'S'), ('wc44', 'banco', 'Banco Provincia de Friveka', (1224, 2082, 1239, 2109), 'S'),
       ('wc45', 'panaderia', 'Panadería El Pueblo', (1114, 2122, 1134, 2148), 'N'), ('wc46', 'calzados', 'Calzados Friveka', (1135, 2122, 1155, 2148), 'N'), ('wc47', 'moda', 'Moda Brandan', (1156, 2122, 1173, 2148), 'N'),
       ('wc48', 'electro', 'Electro Hogar Friveka', (1180, 2122, 1197, 2148), 'N'), ('wc49', 'mckio', 'McKio', (1198, 2122, 1218, 2148), 'N'), ('wc50', 'cafe_aire', 'Café del Aire', (1219, 2122, 1239, 2148), 'N')]
b = bpoly('wc37'); out2.append({'key': 'shopping1', 'id': 'wc37', 'tile': [0, 0], 'kind': 'shopping', 'name': 'Shopping Sergio Brandan Capital Sur', 'rect': [1111, 2080, 1241, 2150], 'door': 'S', 'poly': b[3], 'h0': b[1], 'ue': 65.0,
    'subs': [{'id': i, 'kind': k, 'name': n, 'rect': list(r), 'door': d} for i, k, n, r, d in SUB]})
for i, k, n, r, d in SUB:
    b = bpoly(i); out2.append({'key': 'void_' + i, 'id': i, 'tile': [0, 0], 'kind': 'void', 'name': '', 'rect': list(r), 'door': 'S', 'poly': b[3], 'h0': b[1]})

out.extend(out2)

# Paseos Libertad de los Sectores 4-8: un solo edificio con los locales adentro; se arma como Paseo 1-3 (galería con una sola entrada al sur, locales pegados)
PH, PD, HALL = 180.0, 200.0, 70.0
for sec, (ti, tj), wid in [(4, (0, -1), 'w2897'), (5, (0, -1), 'w3154'), (6, (0, -1), 'w3397'), (7, (-1, -1), 'w3634'), (8, (-1, 0), 'w3868')]:
    tt = tile(ti, tj); bq = [q for q in tt['b'] if q[0] == wid][0]; f = bq[3]
    pn = [q[4] for q in tt['p'] if inside(f, q[1], q[2]) and not q[4].startswith('Paseo Libertad')]
    ks = [(kind_of(n), n) for n in pn]; ks = [k for k in ks if k[0]]
    r = best_rect(f); W0, D0 = r[2] - r[0], r[3] - r[1]; wv, dv = min(W0, PH), min(D0, PD); mx = (r[0] + r[2]) / 2
    x0, x1, z1 = mx - wv / 2, mx + wv / 2, r[3]; z0 = z1 - dv; sd = (wv - HALL) / 2
    west, east = ks[0::2], ks[1::2]; stores = []; locals_ = []; ents = []; n = 0
    for side, lst in (('E', west), ('W', east)):
        h = dv / max(1, len(lst))
        for q, (kd, nm) in enumerate(lst):
            n += 1; rr = (x0, z0 + q * h, x0 + sd, z0 + (q + 1) * h) if side == 'E' else (x1 - sd, z0 + q * h, x1, z0 + (q + 1) * h)
            rr = [round(v, 1) for v in rr]; stores.append([*rr, side, kd]); locals_.append([kd, n])
            ents.append({'key': f'p{sec}_{n}', 'id': f'p{sec}_{n}', 'tile': [ti, tj], 'kind': kd, 'name': nm, 'rect': rr, 'door': side, 'poly': [], 'h0': bq[1], 'mall': True, 'n': n})
    out.append({'key': f'paseo{sec}', 'id': wid, 'tile': [ti, tj], 'kind': 'paseo', 'name': f'Paseo Libertad Sector {sec}', 'rect': [round(v, 1) for v in (x0, z0, x1, z1)], 'door': 'S', 'poly': f, 'h0': bq[1], 'stores': stores, 'locals': locals_})
    out.extend(ents); print('paseo', sec, len(ks), 'locales de', len(pn))

# Shoppings Sergio Brandan de los Sectores 4-8 (misma plantilla que el Sur): subedificios wcNN con su POI adentro
for key, (ti, tj), wid, lo, hi, tag in [('shopping_e', (0, 0), 'wc20', 21, 33, 'CAPITAL ESTE'), ('shopping_o', (-1, 0), 'wc54', 55, 67, 'CAPITAL OESTE'), ('shopping_n', (0, -1), 'wc2', 3, 16, 'CAPITAL NORTE')]:
    tt = tile(ti, tj); BB = {q[0]: q for q in tt['b']}; m = BB[wid][3]; mr = [min(m[0::2]), min(m[1::2]), max(m[0::2]), max(m[1::2])]; mid = (mr[1] + mr[3]) / 2; subs = []
    for k in range(lo, hi + 1):
        bq = BB.get(f'wc{k}')
        if not bq: continue
        f = bq[3]; r = [min(f[0::2]), min(f[1::2]), max(f[0::2]), max(f[1::2])]; pn = [q[4] for q in tt['p'] if q[0] == bq[0]]
        kd = kind_of(pn[0]) if pn else None
        if not kd: print('SUB SIN KIND', bq[0], pn); continue
        subs.append((bq[0], kd, pn[0], r, 'S' if (r[1] + r[3]) / 2 < mid else 'N', f, bq[1]))
    ox, oz = ti * T, tj * T
    out.append({'key': key, 'id': wid, 'tile': [ti, tj], 'kind': 'shopping', 'name': 'Shopping Sergio Brandan ' + tag.title(), 'tag': tag, 'rect': [round(v, 1) for v in mr], 'door': 'S', 'poly': m, 'h0': BB[wid][1], 'ue': round((mr[2] - mr[0]) / 2, 1),
        'subs': [{'id': i, 'kind': k, 'name': n, 'rect': [round(v, 1) for v in r], 'door': d} for i, k, n, r, d, f, h in subs]})
    for i, k, n, r, d, f, h in subs: out.append({'key': 'void_' + i, 'id': i, 'tile': [ti, tj], 'kind': 'void', 'name': '', 'rect': r, 'door': 'S', 'poly': f, 'h0': h})

# Paseo Libertad 3: plaza peatonal rodeada de locales sueltos (cada uno es un edificio); numeración por hileras
P3 = [('dia3', 'w2639', 'dia', 'S', 1, 'Día Sector 3'), ('subway3', 'w2644', 'subway', 'E', 2, 'Subway Sector 3'), ('mostaza3', 'w2647', 'mostaza', 'E', 3, 'Mostaza Sector 3'), ('musimundo3', 'w2650', 'musimundo', 'E', 4, 'Musimundo Sector 3'),
      ('cda3', 'w2655', 'centro_atencion', 'W', 5, 'Centro de Atención - Paseo Libertad 3'), ('muni3', 'w2658', 'municipalidad', 'W', 6, 'Municipalidad de Friveka Sector 3'), ('marathon3', 'w2661', 'marathon', 'W', 7, 'Marathon Sector 3'),
      ('mckio3', 'w2664', 'mckio', 'W', 8, 'McKio Sector 3'), ('havanna3', 'w2667', 'havanna', 'W', 9, 'Havanna Sector 3'), ('dobles3', 'w2670', 'zapatillas', 'W', 10, 'Zapatillas DobleM Sector 3'), ('tucu3', 'w2675', 'tucu', 'N', 11, 'Heladería Tucu Sector 3')]
t00 = tile(0, 0)
for key, wid, kind, d, n, name in P3:
    b = [q for q in t00['b'] if q[0] == wid][0]; f = b[3]; r = (min(f[0::2]), min(f[1::2]), max(f[0::2]), max(f[1::2]))
    out.append({'key': key, 'id': wid, 'tile': [0, 0], 'kind': kind, 'name': name, 'rect': [round(v, 1) for v in r], 'door': d, 'poly': f, 'h0': b[1], 'mall': True, 'n': n})
b = [q for q in t00['b'] if q[0] == 'w2618'][0]; out.append({'key': 'void_w2618', 'id': 'w2618', 'tile': [0, 0], 'kind': 'void', 'name': '', 'rect': [min(b[3][0::2]), min(b[3][1::2]), max(b[3][0::2]), max(b[3][1::2])], 'door': 'S', 'poly': b[3], 'h0': b[1]})
_st = [e for e in out if e['key'] in ('subway3','mostaza3','musimundo3','cda3','muni3','marathon3','mckio3','havanna3','dobles3')]
_kk = {e['key']: e for e in out}
out.append({'key': 'paseo3', 'id': 'paseo3', 'tile': [0, 0], 'kind': 'paseo', 'name': 'Paseo Libertad Sector 3', 'rect': [2215.7, 769.6, 2396.4, 995.0], 'door': 'S', 'poly': [], 'h0': 12,
    'stores': [[*e['rect'], e['door'], e['kind']] for e in _st], 'locals': [[e['kind'], e['n']] for e in sorted([_kk[k] for k in ('dia3','subway3','mostaza3','musimundo3','cda3','muni3','marathon3','mckio3','havanna3','dobles3','tucu3')], key=lambda e: e['n'])]})
# CEF Municipal 1: es un 'pitch' sin edificio; se le construye uno techado con entrada única
out.append({'key': 'cef1', 'id': 'cef1', 'tile': [-1, 0], 'kind': 'cef', 'name': 'CEF Municipal 1', 'rect': [4000 - 254.0, 1767.9, 4000 + 47.1, 2070.4], 'door': 'S', 'poly': [], 'h0': 12})
json.dump(out, open(os.path.join(ROOT, 'data/interiors.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
for e in out: print(e['key'], e['id'], e['kind'], [round(v) for v in e['rect']], 'W', round(e['rect'][2]-e['rect'][0]), 'D', round(e['rect'][3]-e['rect'][1]), e['door'], len(e.get('roads', [])))
