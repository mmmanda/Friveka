# Auto sedán de tres volúmenes (apunta a +X). La carrocería es UNA piel por secciones; medio auto reflejado en Y.
# Reutilizable (patrullero):  import os, sys; sys.path.insert(0, os.path.dirname(__file__)); from auto_sedan import auto, vistas
#   r = auto(K, color=0xe6e6e6, tinte=0, patente='...', mats={...})   # mats: pintura, vidrio, negro, zocalo, bajo, cromo
#   r['piel'].arriba(x, y, sale) / .lado(x, z, sale) / .punta(ang, z, frente, sale)  -> puntos sobre la chapa (barral, calcos)
from kit import *
from mathutils.bvhtree import BVHTree
from PIL import Image, ImageDraw, ImageFont
import os, bpy
from mathutils import Matrix, Vector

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
TECHO = _interp([(-2.42,.94),(-2.385,1.055),(-2.27,1.11),(-1.95,1.115),(-1.56,1.145),(-1.22,1.335),(-.88,1.462),(-.36,1.52),(.05,1.508),(.36,1.445),(.70,1.235),(1.03,1.025),(1.5,.95),(2.0,.87),(2.26,.812),(2.37,.765),(2.42,.705)])
CINTURA = _interp([(-2.42,.92),(-2.36,1.015),(-2.0,1.062),(-1.5,1.078),(-1.0,1.05),(0,1.005),(1.03,.962),(1.5,.89),(2.0,.812),(2.26,.758),(2.37,.718),(2.42,.668)])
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
    z7 = max(zb - .215, za + .125)      # las alturas nunca bajan: en la trompa la cintura es baja y se plegaba
    p.append((W, min(max(.57, za + .098), z7 - .035)))
    p.append((W - .006, z7))
    p.append((W - .032, max(zb - .048, za + .15)))
    zb = max(zb, p[-1][1] + .012)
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

def _malla(K, nombre, mats, verts, caras, zonas, tapa_desde, **kw):
    """UNA pieza con varios materiales (uno por cara) y UV propias por orientación (arriba, costado, frente, cola).
    Que pintura y cristales compartan islas evita que los niveles lejanos tomen texels de otra parte."""
    idx, V, F, Z, T = {}, [], [], [], []
    for c, zona in zip(caras, zonas):
        f = []
        for i in c:
            key = tuple(round(a, 4) for a in verts[i])
            if key not in idx: idx[key] = len(V); V.append(verts[i])
            if idx[key] not in f: f.append(idx[key])
        if len(f) > 2: F.append(f); Z.append(zona); T.append(min(c) >= tapa_desde)
    U = []
    for f, es_tapa in zip(F, T):
        q = [Vector(V[i]) for i in f]; nv = Vector((0, 0, 0))
        for a, b in zip(q, q[1:] + q[:1]): nv += a.cross(b)
        nv.normalize(); c = sum(q, Vector()) / len(q)
        if es_tapa: U.append([(p.y + (13 if c.x > 0 else 16), p.z) for p in q])
        elif abs(nv.z) > .68: U.append([(p.x, p.y + (6 if nv.z > 0 else 9)) for p in q])
        elif abs(nv.x) > .68: U.append([(p.y + (7 if c.x > 0 else 10), p.z) for p in q])
        else: U.append([(p.x, p.z) for p in q])
    nombres = sorted(set(Z), key=lambda z: z != 'pintura')
    o = K.pieza(V, F, mats[nombres[0]], nombre=nombre, uvs=U, **kw)
    for z in nombres[1:]: o.data.materials.append(K.M[mats[z]]['m'])
    for poli, z in zip(o.data.polygons, Z): poli.material_index = nombres.index(z)
    return o

def carroceria(K, mats):
    X = _estaciones(); S = [seccion(x) for x in X]; N = len(S[0]); n = len(X)
    V = [P(x, y, z) for x, s in zip(X, S) for y, z in s]
    caras, zonas = [], []
    for i in range(n - 1):
        for r in range(N - 1):
            a = i*N + r; caras.append((a, a+1, a+N+1, a+N)); zonas.append(_zona(X[i], X[i+1], r))
    # tapas delantera y trasera, curvadas en planta
    COL = 5; primera_tapa = len(V)
    for i, x, inv in ((n-1, X[-1], False), (0, X[0], True)):
        base = len(V); V += [P(x, y*(1 - j/COL), z) for y, z in S[i] for j in range(COL+1)]
        for r in range(N - 1):
            for j in range(COL):
                a = base + r*(COL+1) + j; q = (a, a+COL+1, a+COL+2, a+1)
                caras.append(q[::-1] if inv else q); zonas.append('bajo' if r <= 2 else ('zocalo' if r == 3 else 'pintura'))
    for nombre, filtro, uv in (('carroceria', lambda z: z != 'bajo', 1.0), ('bajos', lambda z: z == 'bajo', .2)):
        sel = [(c, z) for c, z in zip(caras, zonas) if filtro(z)]
        o = _malla(K, nombre, mats, V, [c for c, _ in sel], [z for _, z in sel], primera_tapa, suave=44, uv=uv)
        K.espejo(o, 'Y')
    return Piel(V, caras, X, S)

class Piel:
    """consultas exactas sobre la malla de la carrocería (media, y >= 0): para apoyar luces, molduras o calcos"""
    def __init__(s, V, F, X, S):
        s.V, s.X, s.S = V, X, S
        s.arbol = BVHTree.FromPolygons([Vector(v) for v in V], F, all_triangles=False)
    def _rayo(s, o, d):
        h = s.arbol.ray_cast(Vector(o), Vector(d).normalized(), 12)
        if h[0] is None: return None, None
        p, n = h[0], h[1]
        if n.dot(Vector(d)) > 0: n = -n
        return p, n
    def lado(s, x, z, sale=0):
        """punto del costado en (x, z), separado 'sale' de la chapa"""
        p, n = s._rayo((x, 3, z), (0, -1, 0))
        if p is None: return (x, ANCHO(x), z)
        return tuple(p + n*sale)
    def arriba(s, x, y, sale=0):
        p, n = s._rayo((x, max(abs(y), 2e-4), 3), (0, 0, -1))
        if p is None: return (x, y, TECHO(x))
        q = p + n*sale; return (q.x, q.y if y >= 0 else -q.y, q.z)
    def punta(s, ang, z, frente=True, sale=0):
        """punto de la trompa o la cola visto desde (±1.7, 0): ang en grados desde el eje, negativo hacia -Y"""
        sg = 1 if frente else -1; a = radians(abs(ang)); d = Vector((sg*cos(a), sin(a), 0)); c = Vector((1.7*sg, 2e-4, z))
        p, n = s._rayo(c + d*3, -d)
        if p is None: p, n = c + d*.7, d
        q = p + n*sale; y = q.y
        if ang < 0: y = -y
        elif ang == 0: y = 0
        return (q.x, y, q.z)
    def v(s, i, r, sale=0):
        """vértice de la estación i, fila r (queda exactamente sobre la chapa)"""
        y, z = s.S[i][r]; p = P(s.X[i], y, z); return (p[0], p[1] + sale, p[2])

def lente(K, piel, img, a0, a1, zinf, zsup, frente=True, nu=8, alto=.014, rug=.1, luz=0, metal=0, nombre='lente', uv=1.8, detalle=3):
    """pieza con volumen apoyada en la trompa/cola entre los ángulos a0..a1; el borde queda hundido en la chapa.
    zinf/zsup: número o función de t (0 en a0, 1 en a1)"""
    zi = zinf if callable(zinf) else (lambda t: zinf); zs = zsup if callable(zsup) else (lambda t: zsup)
    TU = [0, .04] + [i/nu for i in range(1, nu)] + [.96, 1]; TV = [(0, -.006), (.09, alto*.75), (.5, alto), (.91, alto*.75), (1, -.006)]
    V, F, C = [], [], []; m = len(TU)
    for j, (tv, sale) in enumerate(TV):
        for i, tu in enumerate(TU):
            z = zi(tu) + (zs(tu) - zi(tu))*tv
            V.append(piel.punta(a0 + (a1 - a0)*tu, z, frente, -.006 if i in (0, m-1) else sale))
    for j in range(len(TV) - 1):
        for i in range(m - 1):
            q = [(i, j), (i+1, j), (i+1, j+1), (i, j+1)]
            if not frente: q = q[::-1]
            F.append([b*m + a for a, b in q]); C.append([(TU[a] if frente else 1 - TU[a], TV[b][0]) for a, b in q])
    L = abs(radians(a1 - a0))*.75; H = abs(zs(.5) - zi(.5))
    U = [[(u*L, v*H) for u, v in c] for c in C]
    return K.pieza(V, F, K.lamina(img, rug=rug, luz=luz, metal=metal), nombre=nombre, cartel=C, uvs=U, detalle=detalle, uv=uv, suave=60)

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

def img_antiniebla():
    W, H = 256, 128; im = Image.new('RGB', (W, H), (18, 19, 22)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 14, W-11, H-15), 40, fill=(70, 75, 82))
    d.ellipse((76, 12, 180, 116), fill=(150, 165, 180), outline=(220, 225, 232), width=8); d.ellipse((108, 36, 134, 60), fill=(250, 252, 255))
    return im

def img_toma():
    W, H = 512, 96; im = Image.new('RGB', (W, H), (26, 27, 30)); d = ImageDraw.Draw(im)
    for r in range(6):
        for c in range(28):
            x = c*20 + (r % 2)*10; y = r*16
            d.polygon([(x+4, y+2), (x+14, y+2), (x+18, y+8), (x+14, y+14), (x+4, y+14), (x, y+8)], fill=(8, 9, 10))
    return im

# ---------- ruedas ----------
RL = .236   # radio que cubre la imagen de la llanta (hasta donde empieza la goma)
def img_llanta():
    T = 512; c = T/2; E = c/RL; im = Image.new('RGB', (T, T), (20, 21, 24)); d = ImageDraw.Draw(im)
    def aro(r, col, w=0): d.ellipse((c-r*E, c-r*E, c+r*E, c+r*E), fill=None if w else col, outline=col if w else None, width=round(w*E) or 1)
    def pol(r, b): return (c + r*E*cos(b), c + r*E*sin(b))
    d.rectangle((0, 0, T, T), fill=(200, 204, 210)); aro(.212, (20, 21, 24))             # labio del aro
    aro(.165, (92, 95, 100)); aro(.158, (112, 115, 121), .004); aro(.10, (60, 62, 66), .007)   # disco de freno detrás
    d.pieslice((c-.16*E, c-.16*E, c+.16*E, c+.16*E), 150, 200, fill=(70, 72, 78))   # mordaza
    for k in range(5):
        a = -pi/2 + 2*pi*k/5
        for s in (-1, 1): d.polygon([pol(.045, a + s*.62), pol(.215, a + s*.345), pol(.215, a + s*.07), pol(.056, a + s*.05)], fill=(206, 210, 216))
    aro(.072, (170, 174, 180))
    return im

def ruedas(K):
    """una rueda armada en (+XR,+YR) mirando a +Y; el resto son copias. Cubierta, aro y fondo pintado son una sola pieza"""
    bi = img_llanta(); ruta = os.path.join(K.out, 'llanta.png'); bi.save(ruta); im = bpy.data.images.load(ruta)
    def rueda(N):
        x, y, z = N.xyz(N.pos()); dx = N.mat('SUBTRACT', x, XR); dz = N.mat('SUBTRACT', z, ZR)
        r = N.mat('SQRT', N.mat('ADD', N.mat('MULTIPLY', dx, dx), N.mat('MULTIPLY', dz, dz)))
        uvw = N.vec(N.mat('ADD', N.mat('DIVIDE', dx, 2*RL), .5), N.mat('ADD', N.mat('DIVIDE', dz, 2*RL), .5), 0.0)
        cara = N.imagen(im, uvw, 'EXTEND')[0]
        es_llanta = N.mat('MULTIPLY', N.rango(r, .2325, .2355, 1, 0), N.rango(y, YR, YR + .02))
        goma = N.mezcla(N.rango(N.ruido(14, 3), .35, .7, 0, .3), lin(0x1b1c1e), lin(0x2a2b2e))
        col = N.mezcla(es_llanta, goma, cara)
        # surcos de la banda de rodamiento
        surco = N.mat('MULTIPLY', N.rango(N.mat('ABSOLUTE', N.mat('SINE', N.mat('MULTIPLY', N.mat('SUBTRACT', y, YR), 105.0))), .0, .28, 1, 0), N.rango(r, .334, .338))
        col = N.mezcla(surco, col, (.002, .002, .002))
        return dict(color=col, rug=N.rango(es_llanta, 0, 1, .86, .3), metal=N.mat('MULTIPLY', es_llanta, .55), relieve=N.mat('SUBTRACT', 1.0, surco), prof=.006)
    base = []
    def t(perfil, mat, seg, nombre, det=3, uv=1.0, sv=50):
        o = K.torno(perfil, (XR, YR, ZR), mat, seg, rot=(-90, 0, 0), nombre=nombre, detalle=det, uv=uv, suave=sv); base.append(o); return o
    t([(.232,-.085),(.305,-.108),(R,-.06),(R,.06),(.31,.108),(.24,.09),(.231,.104),(.212,.101),(.204,.048),(0,.048)], K.material('rueda', rueda), 20, 'rueda', sv=75)
    llanta = K.material('llanta', lambda N: dict(color=lin(0xe6e8ec), rug=.26, metal=.6))
    # cinco rayos dobles (prisma achaflanado, sin cara trasera)
    def pol(rr, a, y): return (XR + rr*cos(a), y, ZR + rr*sin(a))
    for k in range(5):
        a = pi/2 + 2*pi*k/5
        for s in (-1, 1):
            q = [(.048, a + s*.62), (.213, a + s*.345), (.213, a + s*.07), (.058, a + s*.05)]
            m = sum(b for _, b in q)/4
            if s < 0: q = q[::-1]
            V = [pol(rr, b, YR + .046) for rr, b in q] + [pol(rr, m + (b - m)*.72, YR + (.092 if rr < .1 else .083)) for rr, b in q]
            F = [(4, 5, 6, 7)] + [(i, (i+1) % 4, (i+1) % 4 + 4, i + 4) for i in range(4)]
            c3 = sum((Vector(v) for v in V), Vector()) / 8
            for ic, f in enumerate(F):
                p0, p1, p2 = (Vector(V[i]) for i in f[:3]); cf = sum((Vector(V[i]) for i in f), Vector()) / 4
                if (p1 - p0).cross(p2 - p0).dot(cf - c3) < 0: F[ic] = f[::-1]
            base.append(K.pieza(V, F, llanta, nombre='rayo', detalle=1, uv=.7, suave=25))
    t([(.070,.046),(.066,.094),(.052,.101),(.0,.102)], llanta, 16, 'cubo', 1, .8)
    tapa = K.material('tapa_cubo', lambda N: dict(color=lin(0x1a1b1e), rug=.25, metal=.4))
    t([(.027,.1015),(.022,.107),(.0,.108)], tapa, 10, 'tapa', 0)
    for k in range(5):
        a = pi/2 + pi/5 + 2*pi*k/5
        base.append(K.torno([(.0095,0),(.0075,.006),(0,.007)], (XR + .045*cos(a), YR + .0985, ZR + .045*sin(a)), tapa, 6, rot=(-90,0,0), nombre='tuerca', detalle=0))
    for o in base:
        T = Matrix.Translation((-2*XR, 0, 0)); Sy = Matrix.Diagonal((1, -1, 1, 1))
        K.P[o.name]['cop'] += [T, Sy, Sy @ T]

# ---------- chapa: pintura con juntas proyectadas ----------
def _imgs_juntas(K):
    E = 500   # px por metro
    lat = Image.new('L', (2500, 800), 255); d = ImageDraw.Draw(lat)
    def L(pts, w=6, v=0): d.line([((x + 2.5)*E, (1.6 - z)*E) for x, z in pts], fill=v, width=w, joint='curve')
    for t in ([(.97, 1.02), (.99, .80), (.965, .50), (.90, .30)], [(-.10, 1.05), (-.09, .70), (-.085, .29)], [(-1.02, 1.09), (-1.08, .92), (-1.045, .70), (-.965, .50), (-.895, .30)], [(.90, .30), (-.90, .30)]): L(t)
    L([(1.78, .545), (2.10, .585), (2.50, .60)], 4); L([(-1.78, .60), (-2.10, .66), (-2.50, .69)], 4)   # paragolpes
    for x in (.09, -.83):   # cazoletas de las manijas
        d.ellipse(((x - .115 + 2.5)*E, (1.6 - .915)*E, (x + .115 + 2.5)*E, (1.6 - .845)*E), fill=150, outline=40, width=4)
    d.ellipse(((-1.66 - .072 + 2.5)*E, (1.6 - .965)*E, (-1.66 + .072 + 2.5)*E, (1.6 - .835)*E), outline=20, width=4)   # tapa de combustible
    sup = Image.new('L', (2500, 600), 255); d2 = ImageDraw.Draw(sup)
    def T(pts, w=6): d2.line([((x + 2.5)*E, (1.2 - y)*E) for x, y in pts], fill=0, width=w, joint='curve')
    T([(1.07, .80), (1.55, .79), (1.90, .735), (2.14, .655), (2.26, .56)]); T([(2.26, .56), (2.29, .35), (2.30, -.05)]); T([(1.075, .80), (1.07, -.05)], 4)
    T([(-1.62, -.05), (-1.62, .35), (-1.64, .58), (-1.70, .69), (-1.90, .725), (-2.12, .72), (-2.28, .68), (-2.36, .62)])
    out = []
    for nom, im in (('j_lat', lat), ('j_sup', sup)):
        p = os.path.join(K.out, nom + '.png'); im.convert('RGB').save(p); bi = bpy.data.images.load(p); bi.colorspace_settings.name = 'Non-Color'; out.append(bi)
    return out

def materiales(K, color=0xe6e6e6, tinte=1):
    lat, sup = _imgs_juntas(K)
    def chapa(N):
        a = lin(color); x, y, z = N.xyz(N.pos()); n = N.n('NewGeometry').outputs['True Normal']; nx, ny, nz = N.xyz(n)
        ay = N.mat('ABSOLUTE', y)
        ul = N.vec(N.mat('DIVIDE', N.mat('ADD', x, 2.5), 5.0), N.mat('DIVIDE', z, 1.6), 0.0)
        us = N.vec(N.mat('DIVIDE', N.mat('ADD', x, 2.5), 5.0), N.mat('DIVIDE', N.mat('ADD', ay, 0.0), 1.2), 0.0)
        vl = N.xyz(N.imagen(lat, ul, 'EXTEND')[0])[0]; vs = N.xyz(N.imagen(sup, us, 'EXTEND')[0])[0]
        wl = N.rango(N.mat('ABSOLUTE', ny), .45, .55); ws = N.rango(nz, .4, .5)
        g = N.mat('MAXIMUM', N.mat('MULTIPLY', N.mat('SUBTRACT', 1.0, vl), wl), N.mat('MULTIPLY', N.mat('SUBTRACT', 1.0, vs), ws), lim=True)
        col = N.mezcla(N.rango(N.ruido(2.5, 2, .5), .4, .7, 0, .03), a, mezcla(a, (0, 0, 0), .3))
        # las juntas también toman el tinte: quedan del color del auto, más oscuro
        col = N.mezcla(g, col, (.085, .085, .085))
        return dict(color=col, rug=N.rango(g, 0, 1, .16, .6), metal=.22, tinte=tinte, relieve=N.mat('SUBTRACT', 1.0, g), prof=.004)
    return dict(
        pintura=K.material('chapa%06x' % color, chapa),
        vidrio=K.material('cristal', lambda N: dict(color=N.rampa(N.rango(N.xyz(N.pos())[2], 1.0, 1.5), [(0, lin(0x0b1015)), (.55, lin(0x141d26)), (1, lin(0x2c3a47))]), rug=.045, tinte=tinte)),
        negro=K.material('negrobrillo', lambda N: dict(color=lin(0x121316), rug=.38, tinte=tinte)),
        zocalo=K.plastico(0x232427, brillo=.55, textura=.8, tinte=tinte),
        bajo=K.material('bajos', lambda N: dict(color=lin(0x0f1011), rug=.95, tinte=tinte)),
        cromo=K.material('cromado', lambda N: dict(color=lin(0xd8dbe0), rug=.12, metal=1)))

# ---------- detalles ----------
def _cano(K, pts, r, mat, nombre, seg=5, detalle=3, espejo=True, uv=.3):
    o = K.cano(pts, r, mat, seg=seg, nombre=nombre, detalle=detalle, uv=uv, tapas=False)
    if espejo: K.espejo(o, 'Y')
    return o

def vidriado(K, piel, M):
    """burletes, marcos y limpiaparabrisas, apoyados en los vértices de la chapa"""
    idx = lambda a, b: [i for i, x in enumerate(piel.X) if a - .011 <= x <= b + .011]
    ii = idx(-.98, .90)
    _cano(K, [piel.v(i, 10, .003) for i in ii], .011, M['cromo'], 'moldura_cintura', detalle=1)
    _cano(K, [piel.v(ii[0], 10, .002)] + [piel.v(i, 12, .002) for i in ii] + [piel.v(ii[-1], 10, .002)], .010, M['negro'], 'marco_vent', detalle=1)
    for x0, x1 in ((.36, 1.03), (-1.50, -.88)):
        jj = idx(x0, x1)
        borde = [piel.v(jj[0], r) for r in (15, 14, 13)] + [piel.v(i, 13) for i in jj[1:-1]] + [piel.v(jj[-1], r) for r in (13, 14, 15)]
        _cano(K, borde, .008, M['negro'], 'burlete', seg=4, detalle=1)
    for y0, y1 in ((.50, .04), (-.06, -.52)):
        ym = (y0 + y1)/2
        K.cano([piel.arriba(.985, y0, .024), piel.arriba(.93, ym, .026), piel.arriba(.895, y1, .022)], .008, M['negro'], seg=4, nombre='escobilla', detalle=0, uv=.5)
        K.cano([piel.arriba(1.04, y0 + .04, .004), piel.arriba(.93, ym, .034)], .006, M['negro'], seg=4, nombre='brazo_limpia', detalle=0, uv=.5)
    K.cano([piel.arriba(-1.47, y, .016) for y in (-.13, 0, .13)], .013, K.luz(0xb01018, .25), seg=6, nombre='luz_freno', detalle=0, uv=.6)

def laterales(K, piel, M):
    """manijas, tapa de combustible, espejos y antena"""
    for x in (.09, -.83):
        z = .883
        h = K.cano([piel.lado(x - .082, z, .002), piel.lado(x - .056, z, .022), piel.lado(x + .056, z, .022), piel.lado(x + .082, z, .002)], .014, M['pintura'], seg=6, nombre='manija', detalle=0, uv=.7)
        K.espejo(h, 'Y')
    # espejos retrovisores: carcasa en gota, luna plana atrás, pie negro y luz de giro
    zm = 1.085
    pie = K.cano([(.875, .835, .985), (.868, .868, 1.02), (.86, .90, 1.05)], .030, M['negro'], seg=6, nombre='pie_espejo', uv=.5, detalle=1, perfil=[(.062, 0), (.03, .022), (-.05, .018), (-.062, 0), (-.05, -.018), (.03, -.022)]); K.espejo(pie, 'Y')
    aros = []
    for y, rx, rz, dz in ((.872, .050, .036, -.012), (.888, .084, .054, -.005), (.925, .104, .067, 0), (.962, .100, .068, .002), (.986, .078, .058, .003), (.995, .046, .040, .003)):
        aro = []
        for i in range(12):
            a = 2*pi*i/12; cx, cz = cos(a), sin(a)
            ex = abs(cx)**.65 * (1 if cx > 0 else -1); ez = abs(cz)**.65 * (1 if cz > 0 else -1)
            aro.append((.852 + rx*(ex if ex > 0 else max(ex, -.30)), y, zm + dz + rz*ez))
        aros.append(aro[::-1])
    esp = K.loft(aros, M['pintura'], nombre='espejo_carc', suave=55, uv=.9, detalle=1); K.espejo(esp, 'Y')
    luna = K.extruir(rrect(.098, .100, .038, 3, .932, zm), .008, (.8175, 0, 0), M['cromo'], eje='X', r=0, nombre='luna', detalle=1, uv=.6); K.espejo(luna, 'Y')
    giro = K.cano([(.937, .898, zm + .008), (.950, .943, zm + .012), (.915, .984, zm + .010)], .0058, K.luz(0xe08a20, .25), seg=5, nombre='giro_espejo', detalle=0, uv=.6); K.espejo(giro, 'Y')
    # antena aleta de tiburón (marca la altura total)
    K.extruir([(-1.00, TECHO(-1.00) - .03), (-.70, TECHO(-.70) - .022), (-.77, TECHO(-.77) + .004), (-.90, 1.522), (-.955, 1.540), (-.985, 1.532)], .042, (0, -.021, 0), M['pintura'], eje='Y', r=.014, n=1, nombre='aleta', detalle=1, uv=.7)

def puntas(K, piel, M, patente):
    """luces, parrilla, patentes, tomas, difusor y escape"""
    cromo = M['cromo']
    f = lente(K, piel, img_faro(), 24, 60, lambda t: .585 + .045*t, lambda t: .662 + .085*t**.8 - .04*max(0, t - .8)*5*t, nu=6, alto=.016, rug=.05, luz=.12, nombre='faro'); K.espejo(f, 'Y')
    lente(K, piel, img_parrilla(), -22, 22, .535, .662, nu=8, alto=.010, rug=.25, metal=.35, nombre='parrilla', uv=1.3, detalle=1)
    for z, r in ((.668, .010), (.530, .007)):
        _cano(K, [piel.punta(a, z, True, .009) for a in (-22.5, -17, -11, -5, 0, 5, 11, 17, 22.5)], r, cromo, 'marco_parr', detalle=1, espejo=False)
    p = piel.punta(0, .600)
    K.extruir(rrect(.11, .060, .029, 3, 0, .600), .018, (p[0], 0, 0), cromo, eje='X', r=.004, n=1, nombre='insignia', detalle=1, uv=.8)
    lente(K, piel, img_toma(), -34, 34, .272, .372, nu=10, alto=.008, rug=.5, nombre='toma', uv=.8, detalle=1)
    a = lente(K, piel, img_antiniebla(), 41, 53, .338, .402, nu=3, alto=.011, rug=.08, nombre='antiniebla', detalle=1, uv=1.4); K.espejo(a, 'Y')
    pil = lente(K, piel, img_piloto(), 25, 63, lambda t: .775 + .02*t, lambda t: .915 + .03*t, frente=False, nu=6, alto=.016, rug=.07, luz=.18, nombre='piloto'); K.espejo(pil, 'Y')
    _cano(K, [piel.punta(a, .885, False, .006) for a in (-25, -19, -13, -6, 0, 6, 13, 19, 25)], .011, cromo, 'moldura_cola', detalle=1, espejo=False)
    lente(K, piel, img_toma(), -40, 40, .375, .485, frente=False, nu=10, alto=.008, rug=.5, nombre='difusor', uv=.6, detalle=1)
    _cano(K, [piel.punta(a, .525, False, .003) for a in (-40, -30, -20, -10, 0, 10, 20, 30, 40)], .007, cromo, 'moldura_parag', detalle=1, espejo=False)
    # patentes: marco negro y chapa plana
    for frente, z in ((True, .462), (False, .715)):
        s = 1 if frente else -1; x = piel.punta(0, z, frente)[0]
        K.extruir(rrect(.422, .148, .012, 2, 0, z), .02, (x - (.008 if frente else .012), 0, 0), M['negro'], eje='X', r=.002, n=1, nombre='portapatente', detalle=1, uv=.5)
        xc = x + .0135*s; C = [[(0, 0), (1, 0), (1, 1), (0, 1)]]
        K.pieza([(xc, -.20*s, z - .065), (xc, .20*s, z - .065), (xc, .20*s, z + .065), (xc, -.20*s, z + .065)], [(0, 1, 2, 3)], K.lamina(img_patente(patente), rug=.4), nombre='patente', cartel=C, uvs=[[(u*.4, v*.13) for u, v in C[0]]], uv=2.2)
    p = piel.punta(27, .39, False)
    K.torno([(.024, -.015), (.040, -.015), (.044, .11), (.037, .115), (.030, .03), (0, .03)], (p[0] + .095, p[1], .375), cromo, 12, rot=(0, -90, 0), nombre='escape', detalle=1, uv=.6)

def auto(K, color=0xe6e6e6, tinte=1, patente='AF 482 KD', mats=None):
    """arma el sedán completo. mats: reemplaza materiales por zona (pintura, vidrio, negro, zocalo, bajo, cromo).
    Devuelve los materiales y la piel (piel.lado / piel.arriba / piel.punta / piel.v) para agregar equipamiento."""
    M = materiales(K, color, tinte); M.update(mats or {})
    K.fuerza_ao = .7
    piel = carroceria(K, M); ruedas(K); vidriado(K, piel, M); laterales(K, piel, M); puntas(K, piel, M, patente)
    return dict(mats=M, piel=piel, techo=TECHO, cintura=CINTURA, seccion=seccion, punto=P)

def vistas(K):
    K.vista('frente34', (5.6, -3.9, 1.9), (.3, 0, .65), 34)
    K.vista('cola34', (-5.6, -3.7, 2.0), (-.3, 0, .7), 34)
    K.vista('perfil', (0, -11, 1.0), (0, 0, .75), 27)
    K.vista('rueda', (1.75, -2.3, .65), (1.38, -.95, .35), 30)

def modelo(K):
    auto(K)
    vistas(K)
