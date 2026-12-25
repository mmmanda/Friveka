# Auto sedán de tres volúmenes (apunta a +X). Reutilizable: auto(K, ...) arma todo y devuelve las superficies
# (para calcos, barral de patrullero, etc.). La carrocería es UNA piel por secciones, medio auto reflejado en Y.
from kit import *
from PIL import Image, ImageDraw, ImageFont

XR, YR, ZR, R = 1.38, .855, .34, .34   # centro y radio de las ruedas
RARCO = .405

def _interp(tabla, n=10):
    pts = suave(tabla, n)
    xs, zs = [p[0] for p in pts], [p[1] for p in pts]
    def f(x):
        if x <= xs[0]: return zs[0]
        if x >= xs[-1]: return zs[-1]
        for i in range(1, len(xs)):
            if xs[i] >= x:
                t = (x - xs[i-1]) / max(xs[i] - xs[i-1], 1e-9); return zs[i-1] + (zs[i] - zs[i-1]) * t
    return f

def _sm(t): t = max(0., min(1., t)); return t * t * (3 - 2 * t)

# ---------- perfiles de la carrocería ----------
TECHO = _interp([(-2.42,.94),(-2.385,1.055),(-2.27,1.11),(-1.95,1.115),(-1.56,1.145),(-1.22,1.335),(-.88,1.462),(-.36,1.52),(.05,1.508),(.36,1.445),(.70,1.235),(1.03,1.025),(1.5,.945),(2.0,.85),(2.27,.77),(2.37,.72),(2.42,.66)])
CINTURA = _interp([(-2.42,.92),(-2.36,1.015),(-2.0,1.062),(-1.5,1.078),(-1.0,1.05),(0,1.005),(1.03,.962),(1.5,.878),(2.0,.79),(2.27,.715),(2.37,.675),(2.42,.625)])
PISO = _interp([(-2.42,.47),(-2.39,.37),(-2.3,.31),(-2.0,.27),(-1.8,.25),(0,.215),(2.0,.215),(2.25,.23),(2.36,.27),(2.42,.36)])
ANCHO = _interp([(-2.42,.60),(-2.405,.73),(-2.36,.825),(-2.22,.89),(-1.75,.938),(-.8,.944),(.8,.938),(1.6,.944),(2.0,.912),(2.2,.865),(2.32,.80),(2.385,.71),(2.42,.56)], 14)

def arco(x):
    """borde inferior lateral: zócalo o pasarrueda"""
    z = PISO(x)
    for c in (XR, -XR):
        d = x - c
        if abs(d) < RARCO: z = max(z, ZR + sqrt(RARCO**2 - d*d))
    return z

def en_arco(x): return min(abs(x - XR), abs(x + XR))

def seccion(x):
    """16 puntos (y,z) de media sección, desde el centro del piso hasta el centro del techo"""
    W, zb, zt, za, zp = ANCHO(x), CINTURA(x), TECHO(x), arco(x), PISO(x)
    h = max(zt - zb, .01); d = en_arco(x); hueco = d < RARCO
    lab = .013 * _sm((RARCO + .06 - d) / .06)   # labio del pasarrueda
    p = [(0, zp), (min(.57, W*.8), zp), (.57 if hueco else W - .10, za if hueco else zp), (W - .032 + lab, za), (W - .012 + lab, za + .048)]
    p.append((W - .03 + lab*.3, max(.385, za + .072)))
    p.append((W, max(.57, za + .098)))
    p.append((W - .006, max(zb - .215, za + .125)))
    p.append((W - .032, max(zb - .048, za + .15)))
    Wb = W - .078; p.append((Wb, zb))
    s = _sm((h - .045) / .30); Yr = min(.635, Wb - .06); hg = max(h - .088, 0)
    capo = [(Wb*f, zb + h*g) for f, g in ((.955,.10),(.88,.36),(.75,.66),(.55,.86),(.28,.975),(0,1))]
    cab = [(Wb - .016, zb + .014), ((Wb + Yr)*.5 + .018, zb + .014 + hg*.5), (Yr + .018, zb + .014 + hg), (Yr - .05, zt - .036), (.33, zt - .009), (0, zt)]
    p += [(a[0]*(1-s) + b[0]*s, a[1]*(1-s) + b[1]*s) for a, b in zip(capo, cab)]
    return p

def curva_punta(x, y):
    """los extremos se curvan en planta: desplazamiento en X"""
    k = .17 if x > 0 else -.13
    return -k * min(abs(y)/.95, 1.1)**2 * _sm((abs(x) - 1.72) / .70)

def P(x, y, z): return (x + curva_punta(x, y), y, z)

# estaciones
def _estaciones():
    X = [-2.42,-2.412,-2.395,-2.37,-2.33,-2.27,-2.18,-2.05,-1.90,-1.50,-1.36,-1.22,-1.06,-.98,-.88,-.70,-.50,-.36,-.155,-.045,.15,.36,.54,.72,.90,1.03,1.90,2.05,2.16,2.25,2.32,2.37,2.40,2.414,2.42]
    for c in (XR, -XR):
        for a in (0,14,30,46,62,76,86): X += [c + RARCO*cos(radians(a)), c - RARCO*cos(radians(a))]
        X += [c + RARCO + .045, c - RARCO - .045]
    out = []
    for x in sorted(X):
        if not out or x - out[-1] > .012: out.append(x)
    out[-1] = 2.42
    return out

# qué material lleva cada cara (tramo de estación entre x0 y x1, fila r)
def _zona(x0, x1, r):
    xm = (x0 + x1) / 2
    if r <= 2: return 'bajo'
    if r == 3: return 'zocalo'
    if r in (10, 11):
        if -.155 < xm < -.045: return 'negro'
        if -.98 < xm < .90: return 'vidrio'
    if r >= 13:
        if .36 < xm < 1.03: return 'vidrio'
        if -1.50 < xm < -.88: return 'vidrio'
    return 'pintura'

def _malla(K, nombre, mat, verts, caras, **kw):
    idx, V, F = {}, [], []
    for c in caras:
        f = []
        for i in c:
            key = tuple(round(a, 4) for a in verts[i])
            if key not in idx: idx[key] = len(V); V.append(verts[i])
            if idx[key] not in f: f.append(idx[key])
        if len(f) > 2: F.append(f)
    return K.pieza(V, F, mat, nombre=nombre, **kw)

def carroceria(K, mats):
    X = _estaciones(); S = [seccion(x) for x in X]; N = len(S[0]); n = len(X)
    V = [P(x, y, z) for x, s in zip(X, S) for y, z in s]
    grupos = {}
    for i in range(n - 1):
        for r in range(N - 1):
            a = i*N + r; grupos.setdefault(_zona(X[i], X[i+1], r), []).append((a, a+1, a+N+1, a+N))
    # tapas delantera y trasera (parrilla / baúl), curvadas en planta
    COL = 6
    for i, x, inv in ((n-1, X[-1], False), (0, X[0], True)):
        base = len(V); V += [P(x, y*(1 - j/COL), z) for y, z in S[i] for j in range(COL+1)]
        for r in range(N - 1):
            for j in range(COL):
                a = base + r*(COL+1) + j; q = (a, a+COL+1, a+COL+2, a+1)
                grupos.setdefault('bajo' if r <= 2 else ('zocalo' if r == 3 else 'pintura'), []).append(q[::-1] if inv else q)
    for g, caras in grupos.items():
        o = _malla(K, 'carr_' + g, mats[g], V, caras, suave=47 if g == 'pintura' else 38, uv={'bajo': .25, 'zocalo': .6, 'pintura': 1.0, 'vidrio': .7, 'negro': .6}[g])
        K.espejo(o, 'Y')

# ---------- consultas sobre la superficie ----------
def y_lado(x, z):
    """semiancho exterior de la carrocería en (x,z)"""
    p = seccion(x)[3:13]
    for (y0, z0), (y1, z1) in zip(p, p[1:]):
        if z0 <= z <= z1: return y0 + (y1 - y0) * (z - z0) / max(z1 - z0, 1e-9)
    return p[0][0] if z < p[0][1] else p[-1][0]

def z_sup(x, y):
    """altura de la cara superior en (x,y)"""
    p = seccion(x)[8:]
    for (y0, z0), (y1, z1) in zip(p, p[1:]):
        if y1 <= abs(y) <= y0: return z0 + (z1 - z0) * (y0 - abs(y)) / max(y0 - y1, 1e-9)
    return p[-1][1] if abs(y) < .1 else p[0][1]

def x_punta(y, frente=True):
    """X de la superficie de la trompa o la cola a la altura |y|"""
    y = abs(y); s = 1 if frente else -1; x = 2.42 * s
    if y > ANCHO(x):
        a, b = 1.7*s, x
        for _ in range(30):
            m = (a + b) / 2
            if ANCHO(m) > y: a = m
            else: b = m
        x = a
    return x + curva_punta(x, y)

def parche(K, img, y0, y1, zinf, zsup, frente=True, nu=8, nv=2, sale=.007, rug=.12, luz=0, metal=0, nombre='parche', detalle=3, uv=1.6):
    """lámina curva apoyada sobre la trompa (o cola) entre y0..y1; zinf/zsup: número o función de t (0..1 a lo ancho)"""
    zi = zinf if callable(zinf) else (lambda t: zinf); zs = zsup if callable(zsup) else (lambda t: zsup)
    m = K.lamina(img, rug=rug, luz=luz, metal=metal); s = 1 if frente else -1
    V, F, C, U = [], [], [], []
    for j in range(nv + 1):
        for i in range(nu + 1):
            t = i / nu; y = y0 + (y1 - y0) * t
            if not frente: y = y1 - (y1 - y0) * t
            tt = (abs(y) - y0) / (y1 - y0) if y0 >= 0 else t
            z = zi(tt) + (zs(tt) - zi(tt)) * j / nv
            V.append((x_punta(y, frente) + sale*s, y, z))
    for j in range(nv):
        for i in range(nu):
            a = j*(nu+1) + i; q = (a, a+1, a+nu+2, a+nu+1); F.append(q)
            C.append([((v % (nu+1))/nu, (v // (nu+1))/nv) for v in q])
    U = [[(u*abs(y1-y0), v*.12) for u, v in c] for c in C]
    return K.pieza(V, F, m, nombre=nombre, cartel=C, uvs=U, detalle=detalle, uv=uv, suave=60)

# ---------- imágenes ----------
def _fuente(n, f='DejaVuSans-Bold'): return ImageFont.truetype(f'/usr/share/fonts/truetype/dejavu/{f}.ttf', n)

def img_patente(txt):
    im = Image.new('RGB', (400, 130), (244, 244, 240)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 399, 129), outline=(20, 20, 22), width=6); d.rectangle((6, 6, 393, 34), fill=(22, 62, 140))
    d.text((200, 20), 'REPÚBLICA ARGENTINA', font=_fuente(19), fill=(255, 255, 255), anchor='mm')
    d.text((200, 82), txt, font=_fuente(64, 'DejaVuSansMono-Bold'), fill=(18, 18, 20), anchor='mm')
    return im

def img_faro():
    W, H = 512, 160; im = Image.new('RGB', (W, H), (16, 18, 21)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((12, 12, W-13, H-13), 50, fill=(150, 160, 170))
    for i in range(70): d.line((12, 20 + i*1.8, W-13, 20 + i*1.8), fill=(150 - i, 162 - i, 176 - i), width=2)
    for cx, r in ((135, 52), (265, 48)):
        d.ellipse((cx-r, 82-r, cx+r, 82+r), fill=(30, 34, 40), outline=(225, 230, 236), width=9)
        d.ellipse((cx-r*.55, 82-r*.55, cx+r*.55, 82+r*.55), fill=(120, 150, 175)); d.ellipse((cx-r*.34, 82-r*.42, cx-r*.02, 82-r*.1), fill=(250, 252, 255))
    d.rounded_rectangle((335, 45, 480, 115), 30, fill=(214, 140, 40))
    for x in range(350, 470, 20): d.line((x, 50, x, 110), fill=(245, 190, 90), width=6)
    d.line((30, 30, W-40, 24), fill=(252, 253, 255), width=12)  # luz diurna
    return im

def img_piloto():
    W, H = 512, 192; im = Image.new('RGB', (W, H), (18, 8, 9)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, W-9, H-9), 40, fill=(150, 12, 18))
    for y in range(20, H-20, 9): d.line((20, y, W-20, y), fill=(178, 22, 28), width=3)
    d.line([(40, 45), (440, 45), (470, 80), (470, 145)], fill=(255, 70, 60), width=18, joint='curve')
    d.line([(80, 85), (400, 85)], fill=(255, 60, 52), width=10)
    d.rounded_rectangle((60, 115, 230, 160), 12, fill=(222, 222, 226))
    d.rounded_rectangle((245, 115, 420, 160), 12, fill=(226, 128, 26))
    return im

def img_parrilla():
    W, H = 512, 192; im = Image.new('RGB', (W, H), (13, 14, 16)); d = ImageDraw.Draw(im)
    for y in range(30, H-20, 36):
        d.rectangle((0, y, W, y+10), fill=(150, 154, 160)); d.rectangle((0, y, W, y+3), fill=(225, 228, 232))
    d.rectangle((0, 0, W, 9), fill=(215, 218, 224)); d.rectangle((0, H-7, W, H), fill=(120, 124, 130))
    return im

def img_toma():
    W, H = 512, 96; im = Image.new('RGB', (W, H), (26, 27, 30)); d = ImageDraw.Draw(im)
    for r in range(6):
        for c in range(28):
            x = c*20 + (r % 2)*10; y = r*16
            d.polygon([(x+4, y+2), (x+14, y+2), (x+18, y+8), (x+14, y+14), (x+4, y+14), (x, y+8)], fill=(8, 9, 10))
    return im

# ---------- ruedas ----------
def ruedas(K, mats):
    """una rueda armada en (+XR,+YR) mirando a +Y; el resto son copias"""
    goma = K.material('neumatico', lambda N: dict(color=N.mezcla(N.rango(N.ruido(14, 3), .35, .7, 0, .3), lin(0x1b1c1e), lin(0x2a2b2e)), rug=.86, relieve=N.rango(N.onda(9.0, 'Z', 0, 0), .86, .97, 1, 0), prof=.006))
    llanta = K.material('llanta', lambda N: dict(color=lin(0xc9ccd1), rug=.24, metal=.85))
    fondo = K.material('fondollanta', lambda N: dict(color=lin(0x17181b), rug=.7, metal=.2))
    disco = K.material('discofreno', lambda N: dict(color=lin(0x6d7075), rug=.45, metal=.8))
    base = []
    def t(perfil, mat, seg, nombre, det=3, uv=1.0):
        o = K.torno(perfil, (XR, YR, ZR), mat, seg, rot=(-90, 0, 0), nombre=nombre, detalle=det, uv=uv, suave=50); base.append(o); return o
    g = t([(.232,-.092),(.29,-.107),(.323,-.096),(.338,-.074),(R,-.05),(R,.05),(.338,.074),(.323,.096),(.295,.108),(.262,.104),(.236,.088)], goma, 28, 'neumatico')
    t([(.238,.086),(.232,.101),(.217,.101),(.208,.082),(.202,.04)], llanta, 28, 'aro')
    t([(.208,-.02),(.207,.03),(.0,.03)], fondo, 20, 'tambor', uv=.4)
    t([(.165,.033),(.163,.045),(.07,.045)], disco, 20, 'disco', 1, .6)
    # cinco rayos dobles
    def pol(r, a): return (r*cos(a), r*sin(a))
    for k in range(5):
        a = pi/2 + 2*pi*k/5
        for s in (-1, 1):
            poli = [pol(.048, a + s*.55), pol(.213, a + s*.245), pol(.213, a + s*.085), pol(.058, a + s*.08)]
            if s < 0: poli = poli[::-1]
            o = K.extruir([(px + XR, pz + ZR) for px, pz in poli], .026, (0, YR + .064, 0), llanta, eje='Y', r=.006, n=1, nombre='rayo', uv=.8); base.append(o)
    t([(.074,.06),(.072,.094),(.058,.101),(.0,.103)], llanta, 20, 'cubo')
    t([(.029,.102),(.027,.108),(.0,.109)], fondo, 12, 'tapa', 0)
    for k in range(5):
        a = pi/2 + pi/5 + 2*pi*k/5
        o = K.torno([(.0095,0),(.0085,.008),(0,.009)], (XR + .048*cos(a), YR + .099, ZR + .048*sin(a)), disco, 8, rot=(-90,0,0), nombre='tuerca', detalle=0); base.append(o)
    for o in base:
        en = o.matrix_world.translation.copy()
        # copia a la rueda trasera y ambas reflejadas al otro costado
        K.copias(o, [((-2*XR, 0, 0), 0)]) if False else None
        c = K.P[o.name]['cop']
        T = Matrix.Translation((-2*XR, 0, 0)); Sy = Matrix.Diagonal((1, -1, 1, 1))
        c += [T, Sy, Sy @ T]

# ---------- detalles ----------
def _linea(K, pts, r, mat, nombre, horno=True, seg=6, detalle=3, espejo=True, uv=.6):
    o = K.cano(pts, r, mat, seg=seg, nombre=nombre, detalle=detalle, uv=uv)
    if espejo: K.espejo(o, 'Y')
    if horno: K.solo_relieve(o)
    return o

def _sobre_lado(xz, sale=.0):
    return [(x + curva_punta(x, y_lado(x, z)), y_lado(x, z) + sale, z) for x, z in xz]

def _densa(p, paso=.05):
    out = []
    for a, b in zip(p, p[1:]):
        n = max(1, int(hypot(b[0]-a[0], b[1]-a[1]) / paso))
        out += [(a[0] + (b[0]-a[0])*i/n, a[1] + (b[1]-a[1])*i/n) for i in range(n)]
    return out + [p[-1]]

def detalles(K, mats, patente):
    negro, pintura = mats['negro'], mats['pintura']
    plast = mats['zocalo']; cromo = K.material('cromado', lambda N: dict(color=lin(0xd8dbe0), rug=.12, metal=1))
    junta = K.liso(0x16171a, rug=.6)
    # --- juntas de puertas, capó, baúl y tapa de nafta (horneadas)
    for tramo in ([(.97, .99), (.99, .80), (.96, .50), (.90, .31)], [(-.10, 1.01), (-.09, .70), (-.085, .29)], [(-1.02, 1.045), (-1.075, .92), (-1.04, .70), (-.96, .50), (-.90, .31)], [(.90, .31), (-.90, .31)]):
        _linea(K, _sobre_lado(_densa(tramo)), .0042, junta, 'junta')
    for xs, ys in (([1.06, 1.3, 1.55, 1.8, 2.0, 2.18, 2.30], [.80, .80, .79, .76, .72, .66, .58]),):
        _linea(K, [(x + curva_punta(x, y), y, z_sup(x, y)) for x, y in zip(xs, ys)], .0042, junta, 'junta_capo')
    _linea(K, [(x + curva_punta(x, y), y, z_sup(x, y)) for x, y in [(2.30, .58), (2.31, .4), (2.31, .2), (2.31, 0)]], .0042, junta, 'junta_capo2')
    _linea(K, [(x + curva_punta(x, y), y, z_sup(x, y)) for x, y in [(-1.62, 0), (-1.62, .3), (-1.63, .55), (-1.67, .68), (-1.85, .72), (-2.05, .72), (-2.25, .69), (-2.36, .62)]], .0042, junta, 'junta_baul')
    cx, cz = -1.62, .90
    _linea(K, _sobre_lado([(cx + .075*cos(2*pi*i/16), cz + .065*sin(2*pi*i/16)) for i in range(17)]), .0038, junta, 'tapa_nafta', espejo=False)
    # --- molduras de ventanillas: burlete abajo, marco cromado arriba
    xs = [-.98,-.88,-.70,-.50,-.36,-.155,-.045,.15,.36,.54,.72,.90]
    abajo = [P(x, seccion(x)[10][0] + .004, seccion(x)[10][1]) for x in xs]
    arriba = [P(x, seccion(x)[12][0] + .004, seccion(x)[12][1] + .004) for x in xs]
    _linea(K, abajo, .011, negro, 'burlete', horno=False, seg=5, detalle=1)
    _linea(K, [abajo[0]] + arriba + [abajo[-1]], .0095, cromo, 'marco', horno=False, seg=5, detalle=1)
    # burletes de parabrisas y luneta
    for x0, x1 in ((.36, 1.03), (-1.50, -.88)):
        pil = [x0, (x0+x1)/2 - (x1-x0)*.25, (x0+x1)/2, (x0+x1)/2 + (x1-x0)*.25, x1]
        _linea(K, [P(x, seccion(x)[13][0], seccion(x)[13][1] + .002) for x in pil], .009, negro, 'burlete_v', horno=False, seg=5, detalle=1)
        for x in (x0, x1):
            s = seccion(x); _linea(K, [P(x, y, z + .002) for y, z in s[13:]], .009, negro, 'burlete_h', horno=False, seg=5, detalle=1)
    # --- limpiaparabrisas
    for y0, y1 in ((.52, .02), (-.08, -.56)):
        o = K.cano([(x + curva_punta(x, y), y, z_sup(x, y) + .022) for x, y in ((.985, y0), (.93, (y0+y1)/2), (.90, y1))], .008, negro, seg=5, nombre='escobilla', detalle=0)
        K.cano([(1.035, y0 + .03, z_sup(1.035, y0) + .004), (.93, (y0+y1)/2, z_sup(.93, (y0+y1)/2) + .032)], .006, negro, seg=5, nombre='brazo_limpia', detalle=0)
    # --- manijas con su cazoleta
    for x in (.09, -.83):
        z = .885
        _linea(K, _sobre_lado([(x + .105*cos(a), z - .006 + .033*sin(a)) for a in [2*pi*i/16 for i in range(17)]]), .0035, junta, 'cazoleta')
        h = K.cano([(x - .085, y_lado(x - .085, z) + .004, z), (x - .055, y_lado(x - .05, z) + .024, z + .002), (x + .055, y_lado(x + .05, z) + .024, z + .002), (x + .085, y_lado(x + .085, z) + .004, z)], .014, pintura, seg=7, nombre='manija', detalle=1); K.espejo(h, 'Y')
    # --- moldura baja cromada de puertas
    _linea(K, _sobre_lado(_densa([(.93, .395), (-.93, .395)], .2), .002), .011, cromo, 'moldura', horno=False, seg=5, detalle=0)
    # --- espejos retrovisores: carcasa, espejo, pie y luz de giro
    zm = 1.075
    pie = K.cano([(.86, .84, .99), (.855, .875, 1.015), (.85, .915, 1.045)], .024, negro, seg=8, nombre='pie_espejo'); K.espejo(pie, 'Y')
    aros = []
    for y, rx, rz, dx in ((.878, .035, .035, 0), (.895, .066, .058, 0), (.935, .080, .068, -.004), (.972, .070, .062, -.014), (.990, .048, .046, -.024), (.995, .018, .022, -.030)):
        aro = []
        for i in range(14):
            a = 2*pi*i/14; cx, cz = cos(a), sin(a)
            ex = (abs(cx)**.8) * (1 if cx > 0 else -1); ez = (abs(cz)**.8) * (1 if cz > 0 else -1)
            aro.append((.865 + dx + rx*(ex if ex > 0 else max(ex, -.42)), y, zm + rz*ez))
        aros.append(aro[::-1])
    esp = K.loft(aros, pintura, nombre='espejo_carc', suave=50); K.espejo(esp, 'Y')
    vid = K.extruir(rrect(.095, .092, .035, 4, .937, zm), .008, (0, 0, 0), negro, eje='Y', r=.002, n=1, nombre='espejo_cara', detalle=0) if False else None
    luna = K.extruir([(y, z) for y, z in rrect(.092, .09, .036, 4, .937, zm)], .01, (.823, 0, 0), cromo, eje='X', r=.002, n=1, nombre='luna', detalle=1); K.espejo(luna, 'Y')
    giro = K.cano([(.93, .895, zm + .012), (.943, .94, zm + .012), (.915, .975, zm + .008)], .008, K.luz(0xe08a20, .25), seg=5, nombre='giro_espejo', detalle=0); K.espejo(giro, 'Y')
    # --- antena aleta de tiburón (marca la altura total)
    al = K.extruir([(-1.00, TECHO(-1.00) - .03), (-.70, TECHO(-.70) - .022), (-.77, TECHO(-.77) + .004), (-.90, 1.522), (-.955, 1.540), (-.985, 1.532)], .042, (0, -.021, 0), pintura, eje='Y', r=.014, n=2, nombre='aleta', detalle=1)
    # --- trompa: faros envolventes, parrilla, patente, toma baja y antinieblas
    faro = img_faro()
    f = parche(K, faro, .345, .775, lambda t: .528 + .062*t, lambda t: .622 + .05*t - .02*max(0, t - .8)*5, nu=9, sale=.008, rug=.06, luz=.12, nombre='faro'); K.espejo(f, 'Y')
    parche(K, img_parrilla(), -.33, .33, .522, .618, nu=8, sale=.008, rug=.25, metal=.4, nombre='parrilla', uv=1.3)
    for z, r in ((.622, .010), (.517, .007)):
        K.cano([(x_punta(y) + .009, y, z) for y in [-.335 + .67*i/8 for i in range(9)]], r, cromo, seg=6, nombre='marco_parr', detalle=1)
    e = K.extruir(rrect(.11, .058, .028, 5, 0, .57), .016, (x_punta(0) - .002, 0, 0), cromo, eje='X', r=.004, nombre='insignia', detalle=1)
    parche(K, img_toma(), -.56, .56, .272, .368, nu=10, sale=.007, rug=.5, nombre='toma', uv=.9)
    anti = parche(K, img_faro().crop((60, 10, 330, 155)), .635, .745, .335, .395, nu=3, nv=1, sale=.008, rug=.08, nombre='antiniebla', detalle=1); K.espejo(anti, 'Y')
    parche(K, img_patente(patente), -.20, .20, .385, .515, nu=4, nv=1, sale=.012, rug=.4, nombre='patente_del', uv=2.2)
    # --- cola: pilotos, moldura, patente, luz de freno, difusor y escape
    pil = parche(K, img_piloto(), .40, .815, lambda t: .755 + .02*t, lambda t: .905 + .035*t, frente=False, nu=9, sale=.008, rug=.08, luz=.18, nombre='piloto'); K.espejo(pil, 'Y')
    K.cano([(x_punta(y, False) - .008, y, .872) for y in [-.395 + .79*i/8 for i in range(9)]], .011, cromo, seg=6, nombre='moldura_cola', detalle=1)
    parche(K, img_patente(patente), -.20, .20, .70, .83, frente=False, nu=4, nv=1, sale=.012, rug=.4, nombre='patente_tra', uv=2.2)
    parche(K, img_toma(), -.62, .62, .375, .48, frente=False, nu=10, sale=.007, rug=.5, nombre='difusor', uv=.7)
    K.cano([(x_punta(y, False) - .004, y, .545) for y in [-.62 + 1.24*i/10 for i in range(11)]], .007, cromo, seg=5, nombre='moldura_parag', detalle=1)
    esc = K.torno([(.026, -.01), (.043, -.01), (.047, .11), (.04, .115), (.034, .02), (0, .02)], (-2.245, .50, .325), cromo, 14, rot=(0, -90, 0), nombre='escape', detalle=1)
    stop = K.cano([(-1.505, y, z_sup(-1.505, y) + .018) for y in (-.14, 0, .14)], .013, K.luz(0xb01018, .25), seg=6, nombre='luz_freno', detalle=0)
    # junta del paragolpes delantero y trasero
    for frente, z in ((True, .47), (False, .62)):
        s = 1 if frente else -1
        ys = [.58 + i*.05 for i in range(6)]
        o = K.cano([(x_punta(y, frente) + .001*s, y, z) for y in ys] + [(s*1.80, y_lado(s*1.80, z), z)], .0038, junta, seg=5, nombre='junta_parag', uv=.4); K.espejo(o, 'Y'); K.solo_relieve(o)

def materiales(K, color=0xe4e4e4, tinte=1):
    def chapa(N):
        a = lin(color)
        return dict(color=N.mezcla(N.rango(N.ruido(2.5, 2, .5), .4, .7, 0, .035), a, mezcla(a, (0, 0, 0), .3)), rug=.17, metal=.22, tinte=tinte)
    return dict(
        pintura=K.material('chapa%06x' % color, chapa),
        vidrio=K.material('cristal', lambda N: dict(color=N.rampa(N.rango(N.xyz(N.pos())[2], 1.0, 1.5), [(0, lin(0x0b1015)), (.55, lin(0x141d26)), (1, lin(0x2c3a47))]), rug=.045)),
        negro=K.material('negrobrillo', lambda N: dict(color=lin(0x121316), rug=.22)),
        zocalo=K.plastico(0x232427, brillo=.55, textura=.8),
        bajo=K.material('bajos', lambda N: dict(color=lin(0x0f1011), rug=.95)))

def auto(K, color=0xe4e4e4, tinte=1, patente='AF 482 KD', mats=None):
    """arma el sedán completo. mats: reemplaza materiales por zona (pintura, vidrio, negro, zocalo, bajo).
    Devuelve los materiales y las funciones de superficie para agregar equipamiento."""
    M = materiales(K, color, tinte); M.update(mats or {})
    K.jaula = .007; K.fuerza_ao = .7
    carroceria(K, M); ruedas(K, M); detalles(K, M, patente)
    return dict(mats=M, y_lado=y_lado, z_sup=z_sup, x_punta=x_punta, seccion=seccion, techo=TECHO, cintura=CINTURA, punto=P)

def vistas(K):
    K.vista('frente34', (6.0, -4.2, 2.1), (.2, 0, .65), 34)
    K.vista('cola34', (-6.0, -4.0, 2.2), (-.2, 0, .7), 34)
    K.vista('perfil', (0, -11, 1.0), (0, 0, .75), 27)
    K.vista('rueda', (2.3, -2.6, .9), (1.3, -.8, .5), 32)

from mathutils import Matrix
def modelo(K):
    auto(K); vistas(K)
