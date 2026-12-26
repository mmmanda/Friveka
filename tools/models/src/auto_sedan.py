# Auto sedán de tres volúmenes (apunta a +X). La carrocería es UNA piel por secciones; medio auto reflejado en Y.
# Reutilizable (patrullero):  import os, sys; sys.path.insert(0, os.path.dirname(__file__)); from auto_sedan import auto, vistas
#   r = auto(K, color=0xe6e6e6, tinte=0, patente='...', mats={...})   # mats: pintura, vidrio, negro, zocalo, bajo, cromo
#   r['piel'].arriba(x, y, sale) / .lado(x, z, sale) / .punta(ang, z, frente, sale)  -> puntos sobre la chapa (barral, calcos)
from kit import *
from mathutils.bvhtree import BVHTree
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os, bpy
from mathutils import Matrix, Vector
import kit as KT

class Niveles(tuple):
    """detalle= con la lista exacta de niveles en que se ve la pieza (el taller pregunta detalle >= nivel)"""
    def __ge__(s, n): return n in s
class Lugares(list):
    """lugares donde se exporta una pieza, reemplazando a la original (para hornear lo lejano apartado)"""
    def __iter__(s): return iter(())
    def __radd__(s, otra): return [s[i] for i in range(len(s))]
CERCA, MEDIO, LEJANO = Niveles((0,)), Niveles((1,)), Niveles((2,))
APARTE1, APARTE2 = Vector((0, -7, 0)), Vector((0, 7, 0))   # dónde se hornean la rueda del nivel medio y el auto lejano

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
TECHO = _interp([(-2.42,.94),(-2.385,1.058),(-2.27,1.127),(-2.12,1.110),(-1.95,1.115),(-1.56,1.145),(-1.22,1.335),(-.88,1.462),(-.36,1.52),(.05,1.508),(.36,1.445),(.70,1.235),(1.03,1.025),(1.5,.95),(2.0,.87),(2.26,.812),(2.37,.765),(2.42,.705)])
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
    X = [-2.42,-2.412,-2.395,-2.37,-2.33,-2.27,-2.18,-2.05,-1.90,-1.50,-1.36,-1.22,-1.06,-.98,-.88,-.79,-.70,-.50,-.36,-.26,-.155,-.045,.05,.15,.255,.36,.54,.72,.90,1.03,1.90,2.05,2.16,2.25,2.32,2.37,2.40,2.414,2.42]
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
    if r == 3: return 'zocalo' if en_arco(xm) > RARCO + .02 else 'pintura'
    if r in (10, 11):
        if -.155 < xm < -.045: return 'negro'
        if -.98 < xm < .90: return 'vidrio'
    if r >= 13:
        if .36 < xm < 1.03: return 'vidrio'
        if -1.50 < xm < -.88: return 'vidrio'
    return 'pintura'

def _malla(K, nombre, mats, verts, caras, zonas, tapa_desde, uvs=None, corte=None, **kw):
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
        # la piel se parte en dos mitades en el parante: así ninguna isla mide el largo del auto y la textura rinde
        if corte is not None and not es_tapa and c.x < corte: U[-1] = [(a, b + 24) for a, b in U[-1]]
    nombres = sorted(set(Z), key=lambda z: z != 'pintura')
    o = K.pieza(V, F, mats[nombres[0]], nombre=nombre, uvs=uvs or U, **kw)
    for z in nombres[1:]: o.data.materials.append(K.M[mats[z]]['m'])
    for poli, z in zip(o.data.polygons, Z): poli.material_index = nombres.index(z)
    return o

def carroceria(K, mats):
    X = _estaciones(); S = [seccion(x) for x in X]; N = len(S[0]); n = len(X)
    V = [P(x, y, z) for x, s in zip(X, S) for y, z in s]
    caras, zonas = [], []
    for i in range(n - 1):
        for r in range(1, N - 1):
            a = i*N + r; caras.append((a, a+1, a+N+1, a+N)); zonas.append(_zona(X[i], X[i+1], r))
    # el piso casi no se ve: va con pocas estaciones
    ip = sorted(set(list(range(0, n, 8)) + [n - 1] + [i for i, x in enumerate(X) if abs(x) > 1.9]))
    for i, j in zip(ip, ip[1:]): caras.append((i*N, i*N+1, j*N+1, j*N)); zonas.append('bajo')
    # tapas delantera y trasera, curvadas en planta
    COL = 4; primera_tapa = len(V)
    for i, x, inv in ((n-1, X[-1], False), (0, X[0], True)):
        base = len(V); V += [P(x, y*(1 - j/COL), z) for y, z in S[i] for j in range(COL+1)]
        for r in range(N - 1):
            for j in range(COL):
                a = base + r*(COL+1) + j; q = (a, a+COL+1, a+COL+2, a+1)
                caras.append(q[::-1] if inv else q); zonas.append('bajo' if r <= 2 else ('zocalo' if r == 3 else 'pintura'))
    for nombre, filtro, uv in (('carroceria', lambda z: z != 'bajo', 1.55), ('bajos', lambda z: z == 'bajo', .12)):
        sel = [(c, z) for c, z in zip(caras, zonas) if filtro(z)]
        o = _malla(K, nombre, mats, V, [c for c, _ in sel], [z for _, z in sel], primera_tapa, corte=-.155 if nombre == 'carroceria' else None, suave=44, uv=uv, detalle=1)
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

def lente(K, piel, img, a0, a1, zinf, zsup, frente=True, nu=8, alto=.014, rug=.1, luz=0, metal=0, nombre='lente', uv=1.8, detalle=1):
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
    d.rectangle((0, 0, 399, 129), outline=(20, 20, 22), width=11); d.rectangle((11, 11, 388, 36), fill=(22, 62, 140))
    d.text((200, 24), 'REPÚBLICA ARGENTINA', font=_fuente(19), fill=(255, 255, 255), anchor='mm')
    d.text((200, 82), txt, font=_fuente(64, 'DejaVuSansMono-Bold'), fill=(18, 18, 20), anchor='mm')
    return im

def img_faro():
    """óptica moderna: fondo ahumado, dos módulos LED rectangulares, firma de luz diurna y giro en la punta. u=0 adentro, u=1 afuera"""
    W, H = 768, 192; im = Image.new('RGB', (W, H), (12, 13, 16)); d = ImageDraw.Draw(im)
    for y in range(14, H - 14):
        t = (y - 14) / (H - 28); c = int(150 - 112 * t); d.line((14, y, W - 15, y), fill=(c, c + 8, c + 18))
    d.line([(20, 22), (W - 22, 22)], fill=(225, 232, 240), width=9)          # ceja cromada
    for x0 in (60, 250):
        d.rounded_rectangle((x0, 52, x0 + 165, 132), 20, fill=(20, 24, 31), outline=(196, 204, 214), width=8)
        for k in range(3):
            xx = x0 + 22 + k * 45; d.rounded_rectangle((xx, 70, xx + 33, 114), 8, fill=(188, 210, 232)); d.rectangle((xx + 5, 75, xx + 28, 88), fill=(245, 250, 255))
    d.line([(26, 158), (500, 158), (650, 140), (730, 60)], fill=(250, 253, 255), width=17, joint='curve')   # luz diurna
    d.rounded_rectangle((470, 62, 640, 112), 22, fill=(196, 120, 30))
    for x in range(486, 630, 26): d.line((x, 68, x, 106), fill=(250, 184, 74), width=10)
    d.rounded_rectangle((5, 5, W - 6, H - 6), 40, outline=(9, 10, 12), width=12)
    return im.resize((512, 128), Image.LANCZOS)

def img_piloto():
    """piloto trasero: rojo profundo, barra LED en C hacia afuera (izquierda de la imagen), retroceso y giro hacia adentro"""
    W, H = 768, 256; im = Image.new('RGB', (W, H), (52, 4, 8)); d = ImageDraw.Draw(im)
    for y in range(12, H - 12):
        t = (y - 12) / (H - 24); d.line((12, y, W - 13, y), fill=(int(168 - 70 * t), int(12 - 6 * t), int(18 - 8 * t)))
    for x in range(30, W - 20, 17): d.line((x, 16, x, H - 16), fill=(122, 8, 13), width=3)
    d.line([(720, 50), (150, 50), (70, 84), (70, 180), (190, 205), (430, 205)], fill=(255, 62, 46), width=30, joint='curve')
    d.line([(720, 50), (150, 50), (70, 84), (70, 180), (190, 205), (430, 205)], fill=(255, 168, 140), width=8, joint='curve')
    d.line([(160, 100), (715, 100)], fill=(236, 36, 34), width=16)
    d.rounded_rectangle((150, 130, 370, 178), 12, fill=(214, 122, 28)); d.rounded_rectangle((470, 138, 715, 205), 14, fill=(226, 228, 232))
    for x in range(490, 700, 30): d.line((x, 144, x, 199), fill=(176, 182, 192), width=6)
    d.line((28, 26, W - 30, 22), fill=(236, 92, 84), width=6)
    d.rounded_rectangle((5, 5, W - 6, H - 6), 46, outline=(24, 3, 5), width=12)
    return im.resize((512, 176), Image.LANCZOS)

def img_parrilla():
    W, H = 768, 224; im = Image.new('RGB', (W, H), (11, 12, 14)); d = ImageDraw.Draw(im)
    for y in range(0, H, 16):
        for x in range((y // 16 % 2) * 10, W, 20): d.polygon([(x, y + 8), (x + 6, y + 2), (x + 14, y + 8), (x + 6, y + 14)], fill=(30, 32, 36))
    for y in (48, 112, 172):
        d.rectangle((0, y, W, y + 17), fill=(118, 123, 131)); d.rectangle((0, y, W, y + 6), fill=(228, 232, 238)); d.rectangle((0, y + 17, W, y + 25), fill=(3, 3, 4))
    return im.resize((512, 150), Image.LANCZOS)

def img_emblema():
    """emblema inventado: aro cromado, campo azul noche y un sol naciente de tres rayos"""
    T = 256; im = Image.new('RGB', (T, T), (206, 211, 218)); d = ImageDraw.Draw(im)
    d.ellipse((26, 26, T - 27, T - 27), fill=(24, 34, 58), outline=(248, 250, 252), width=10)
    for dx in (-52, 0, 52): d.line([(128, 172), (128 + dx, 76 + abs(dx) * .35)], fill=(226, 230, 236), width=18)
    d.line([(66, 180), (190, 180)], fill=(226, 230, 236), width=16)
    return im

def img_antiniebla():
    W, H = 256, 128; im = Image.new('RGB', (W, H), (9, 10, 12)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 10, W - 9, H - 11), 40, fill=(28, 30, 34), outline=(128, 133, 142), width=6)
    d.rounded_rectangle((40, 42, W - 41, H - 43), 22, fill=(170, 186, 204))
    d.line((58, 55, W - 58, 55), fill=(248, 252, 255), width=12)
    return im

def img_toma():
    W, H = 512, 128; im = Image.new('RGB', (W, H), (27, 28, 31)); d = ImageDraw.Draw(im)
    for r in range(8):
        for c in range(28):
            x = c*20 + (r % 2)*10; y = r*16
            d.polygon([(x+4, y+2), (x+14, y+2), (x+18, y+8), (x+14, y+14), (x+4, y+14), (x, y+8)], fill=(7, 8, 9))
    d.rectangle((0, 0, W, 8), fill=(42, 44, 48)); d.rectangle((0, H - 8, W, H), fill=(42, 44, 48))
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

def _copias_rueda():
    T = Matrix.Translation((-2*XR, 0, 0)); Sy = Matrix.Diagonal((1, -1, 1, 1)); return [Matrix.Identity(4), T, Sy, Sy @ T]

def ruedas(K):
    """una rueda armada en (+XR,+YR) mirando a +Y; el resto son copias. Cubierta, aro y fondo pintado son una sola pieza.
    Los niveles medio y lejano tienen su propia rueda (redonda, con la llanta pintada), horneada apartada"""
    bi = img_llanta(); ruta = os.path.join(K.out, 'llanta.png'); bi.save(ruta); im = bpy.data.images.load(ruta)
    def rueda(N):
        x, y, z = N.xyz(N.pos()); dx = N.mat('SUBTRACT', x, XR); dz = N.mat('SUBTRACT', z, ZR)
        r = N.mat('SQRT', N.mat('ADD', N.mat('MULTIPLY', dx, dx), N.mat('MULTIPLY', dz, dz)))
        uvw = N.vec(N.mat('ADD', N.mat('DIVIDE', dx, 2*RL), .5), N.mat('ADD', N.mat('DIVIDE', dz, 2*RL), .5), 0.0)
        cara = N.imagen(im, uvw, 'EXTEND')[0]
        es_llanta = N.mat('MULTIPLY', N.rango(r, .2325, .2355, 1, 0), N.rango(y, YR, YR + .02))
        goma = N.mezcla(N.rango(N.ruido(14, 3), .35, .7, 0, .3), lin(0x1b1c1e), lin(0x2a2b2e))
        def aro(rc, a): return N.rango(N.mat('ABSOLUTE', N.mat('SUBTRACT', r, rc)), a * .5, a, 1, 0)
        # flanco: banda en relieve, filete de protección y dos hendiduras
        banda = N.mat('MULTIPLY', aro(.283, .017), N.rango(y, YR + .05, YR + .06))
        goma = N.mezcla(N.mat('MULTIPLY', banda, .5), goma, lin(0x3a3b3f))
        hend = N.mat('MAXIMUM', aro(.262, .006), aro(.308, .006), lim=True); goma = N.mezcla(N.mat('MULTIPLY', hend, N.rango(y, YR + .05, YR + .06)), goma, (.002, .002, .002))
        col = N.mezcla(es_llanta, goma, cara)
        # surcos de la banda de rodamiento
        surco = N.mat('MULTIPLY', N.rango(N.mat('ABSOLUTE', N.mat('SINE', N.mat('MULTIPLY', N.mat('SUBTRACT', y, YR), 105.0))), .0, .28, 1, 0), N.rango(r, .334, .338))
        col = N.mezcla(surco, col, (.002, .002, .002))
        rel = N.mat('SUBTRACT', N.mat('ADD', 1.0, N.mat('MULTIPLY', banda, .5)), N.mat('ADD', surco, hend))
        return dict(color=col, rug=N.rango(es_llanta, 0, 1, .82, .3), metal=N.mat('MULTIPLY', es_llanta, .55), relieve=rel, prof=.006)
    goma = K.material('rueda', rueda); base = []
    def t(perfil, mat, seg, nombre, det=CERCA, uv=1.0, sv=50):
        o = K.torno(perfil, (XR, YR, ZR), mat, seg, rot=(-90, 0, 0), nombre=nombre, detalle=det, uv=uv, suave=sv); base.append(o); return o
    t([(.25,-.095),(R,-.064),(R,.064),(.322,.106),(.239,.096),(.226,.108),(.212,.101),(.204,.048),(0,.048)], goma, 32, 'rueda', sv=75, uv=.9)
    llanta = K.material('llanta', lambda N: dict(color=lin(0xe6e8ec), rug=.26, metal=.6))
    def cubo(N):
        x, y, z = N.xyz(N.pos()); dx = N.mat('SUBTRACT', x, XR); dz = N.mat('SUBTRACT', z, ZR)
        r = N.mat('SQRT', N.mat('ADD', N.mat('MULTIPLY', dx, dx), N.mat('MULTIPLY', dz, dz)))
        ang = N.mat('ARCTAN2', dx, dz); paso = 2*pi/5
        k = N.mat('SUBTRACT', N.mat('FRACT', N.mat('ADD', N.mat('DIVIDE', ang, paso), .0)), .5)   # tuercas entre rayo y rayo
        u = N.mat('MULTIPLY', N.mat('MULTIPLY', k, paso), .046); v = N.mat('SUBTRACT', r, .046)
        d = N.mat('SQRT', N.mat('ADD', N.mat('MULTIPLY', u, u), N.mat('MULTIPLY', v, v)))
        tuerca = N.rango(d, .009, .012, 1, 0); tapa = N.rango(r, .024, .027, 1, 0); filete = N.rango(N.mat('ABSOLUTE', N.mat('SUBTRACT', r, .0245)), .002, .004, 1, 0)
        col = N.mezcla(tuerca, lin(0xd9dce1), lin(0x26282c)); col = N.mezcla(tapa, col, lin(0x1d2a48)); col = N.mezcla(filete, col, lin(0xf2f4f6))
        return dict(color=col, rug=.24, metal=.6)
    t([(.070,.046),(.062,.095),(.028,.101),(.0,.104)], K.material('cubo', cubo), 12, 'cubo', uv=1.2)
    for o in base: K.P[o.name]['cop'] += _copias_rueda()[1:]
    # cinco rayos dobles: un solo prisma, repetido reflejado y girado (comparten textura)
    def pol(rr, a, y): return (XR + rr*cos(a), y, ZR + rr*sin(a))
    a = pi/2 + 2*pi*2/5
    q = [(.048, a + .62), (.213, a + .345), (.213, a + .07), (.058, a + .05)]; m = sum(b for _, b in q)/4
    V = [pol(rr, b, YR + .046) for rr, b in q] + [pol(rr, m + (b - m)*.66, YR + (.094 if rr < .1 else .086)) for rr, b in q]
    F = [(4, 5, 6, 7)] + [(i, (i+1) % 4, (i+1) % 4 + 4, i + 4) for i in range(4)]
    c3 = sum((Vector(v) for v in V), Vector()) / 8
    for ic, f in enumerate(F):
        p0, p1, p2 = (Vector(V[i]) for i in f[:3]); cf = sum((Vector(V[i]) for i in f), Vector()) / 4
        if (p1 - p0).cross(p2 - p0).dot(cf - c3) < 0: F[ic] = f[::-1]
    plano = lambda i: Vector((V[i][0], V[i][2]))
    U = []
    for f in F:
        if set(f) == {4, 5, 6, 7}: U.append([tuple(plano(i)) for i in f]); continue
        # cada flanco se abate hacia afuera de la cara de arriba
        arr = [i for i in f if i >= 4]; u_ = (plano(arr[1]) - plano(arr[0])).normalized(); nv = Vector((-u_.y, u_.x))
        if nv.dot(plano(arr[0]) - sum((plano(i) for i in (4, 5, 6, 7)), Vector((0, 0)))/4) < 0: nv = -nv
        U.append([tuple(plano(i)) if i >= 4 else tuple(plano(i + 4) + nv*.042) for i in f])   # flancos rectos: no se pisan
    o = K.pieza(V, F, llanta, nombre='rayo', uvs=U, detalle=CERCA, uv=.85, suave=25)
    C = Matrix.Translation((XR, 0, ZR)); Ci = C.inverted()
    Mx = C @ Matrix.Rotation(-(a - pi/2), 4, 'Y') @ Matrix.Diagonal((-1, 1, 1, 1)) @ Matrix.Rotation(a - pi/2, 4, 'Y') @ Ci
    cinco = [C @ Matrix.Rotation(2*pi*k/5, 4, 'Y') @ Ci @ S for k in range(5) for S in (Matrix.Identity(4), Mx)]
    K.P[o.name]['cop'] += [W @ G for W in _copias_rueda() for G in cinco][1:]
    # ruedas de los niveles medio (16 lados) y lejano (10 lados)
    for D, det, seg, perfil, uv, nom in (
            (APARTE1, MEDIO, 16, [(.27,-.10),(R,-.064),(R,.064),(.318,.108),(.234,.100),(0,.086)], .5, 'rueda_media'),
            (APARTE2, LEJANO, 9, [(R,-.085),(R,.082),(.245,.108),(0,.09)], .34, 'rueda_lejana')):
        o = K.torno(perfil, Vector((XR, YR, ZR)) + D, desplazado(K, goma, D), seg, rot=(-90, 0, 0), nombre=nom, detalle=det, uv=uv, suave=50)
        K.P[o.name]['cop'] = Lugares(W @ Matrix.Translation(-D) for W in _copias_rueda())

def desplazado(K, nombre, D):
    """copia de un material para una pieza que se hornea corrida D: las proyecciones por posición siguen cayendo donde van"""
    nuevo = '%s_%d_%d' % (nombre, D.y, D.x)
    if nuevo in K.M: return nuevo
    if 'N' not in K.M[nombre]: return nombre   # vidrio transparente: no tiene nodos que correr
    src = K.M[nombre]; m = src['m'].copy(); nt = m.node_tree
    for g in [n for n in nt.nodes if n.bl_idname == 'ShaderNodeNewGeometry']:
        destinos = [l.to_socket for l in g.outputs['Position'].links]
        if not destinos: continue
        v = nt.nodes.new('ShaderNodeVectorMath'); v.operation = 'SUBTRACT'; nt.links.new(g.outputs['Position'], v.inputs[0]); v.inputs[1].default_value = D
        for s_ in destinos: nt.links.new(v.outputs[0], s_)
    def igual(val):
        if not isinstance(val, bpy.types.NodeSocket): return val
        return next(o for o in nt.nodes[val.node.name].outputs if o.identifier == val.identifier)
    N = KT.Nodos.__new__(KT.Nodos); N.m = m; N.nt = nt; N._c = None
    K.M[nuevo] = dict(m=m, N=N, d={k: igual(v) for k, v in src['d'].items()}); return nuevo

# ---------- chapa: pintura con juntas proyectadas ----------
def _imgs_juntas(K):
    """mapas de la chapa (gris 128 = liso, oscuro = junta, claro = filo que toma luz): de costado (x,z) y de arriba (x,|y|)"""
    E = 500; SS = 2   # px por metro y sobremuestreo (las líneas quedan sin dientes)
    def lienzo(w, h): return Image.new('L', (w*SS, h*SS), 128)
    def linea(d, alto, pts, ancho, v, dz=0):
        d.line([((x + 2.5)*E*SS, (alto - z - dz)*E*SS) for x, z in pts], fill=v, width=max(1, int(ancho*E*SS)), joint='curve')
    lat = lienzo(2500, 800)
    # nervio de cintura y nervio bajo de las puertas: luz arriba, sombra abajo, difuminados
    d = ImageDraw.Draw(lat)
    nervio = [(x, CINTURA(x) - .218) for x in [-2.20 + i*.1 for i in range(41)]]
    bajo = suave([(-.93, .50), (-.5, .455), (.3, .435), (.93, .445)], 8)
    for pts in (nervio, bajo):
        linea(d, 1.6, pts, .024, 255, .012); linea(d, 1.6, pts, .028, 42, -.015)
    lat = lat.filter(ImageFilter.GaussianBlur(5*SS)); d = ImageDraw.Draw(lat)
    def junta(pts, w=.011):
        linea(d, 1.6, pts, .006, 225, -.009); linea(d, 1.6, pts, w, 0)
    for t in ([(.97, 1.02), (.99, .80), (.965, .50), (.90, .305)], [(-.10, 1.05), (-.09, .70), (-.085, .295)], [(-1.02, 1.09), (-1.075, .92), (-1.045, .70), (-.965, .50), (-.895, .305)]): junta(suave(t, 8))
    junta([(.90, .305), (-.895, .305)])
    junta(suave([(1.76, .545), (2.10, .575), (2.50, .595)], 8), .008); junta(suave([(-1.78, .60), (-2.10, .65), (-2.50, .68)], 8), .008)   # paragolpes
    for x in (.09, -.83):   # cazoletas de las manijas
        c = lambda dx, dz: (((x + dx + 2.5)*E*SS), (1.6 - .88 - dz)*E*SS)
        d.ellipse((*c(-.115, .036), *c(.115, -.036)), fill=82, outline=30, width=4*SS)
        d.arc((*c(-.11, .032), *c(.11, -.032)), 20, 160, fill=232, width=4*SS)
    sup = lienzo(2500, 600); d2 = ImageDraw.Draw(sup)
    def T(pts, w=.011):
        linea(d2, 1.2, pts, .006, 222, .010); linea(d2, 1.2, pts, w, 0)
    T(suave([(1.075, .80), (1.55, .775), (1.93, .715), (2.14, .625), (2.23, .50), (2.265, .30), (2.28, -.05)], 8))   # capó
    T([(1.085, .80), (1.075, -.05)], .008)
    T(suave([(-1.63, -.05), (-1.63, .35), (-1.655, .58), (-1.72, .675), (-1.90, .715), (-2.12, .71), (-2.33, .665)], 8))   # baúl
    out = []
    for nom, im in (('j_lat', lat), ('j_sup', sup)):
        im = im.resize((im.width // SS, im.height // SS), Image.LANCZOS)
        p = os.path.join(K.out, nom + '.png'); im.convert('RGB').save(p); bi = bpy.data.images.load(p); bi.colorspace_settings.name = 'Non-Color'; out.append(bi)
    return out

def materiales(K, color=0xe6e6e6, tinte=1):
    lat, sup = _imgs_juntas(K)
    def chapa(N):
        a = lin(color); x, y, z = N.xyz(N.pos()); n = N.n('NewGeometry').outputs['True Normal']; nx, ny, nz = N.xyz(n)
        ay = N.mat('ABSOLUTE', y)
        ul = N.vec(N.mat('DIVIDE', N.mat('ADD', x, 2.5), 5.0), N.mat('DIVIDE', z, 1.6), 0.0)
        us = N.vec(N.mat('DIVIDE', N.mat('ADD', x, 2.5), 5.0), N.mat('DIVIDE', ay, 1.2), 0.0)
        vl = N.xyz(N.imagen(lat, ul, 'EXTEND')[0])[0]; vs = N.xyz(N.imagen(sup, us, 'EXTEND')[0])[0]
        wl = N.rango(N.mat('ABSOLUTE', ny), .45, .55); ws = N.rango(nz, .4, .5)
        oscuro = N.mat('MAXIMUM', N.mat('MULTIPLY', N.rango(vl, .06, .485, 1, 0), wl), N.mat('MULTIPLY', N.rango(vs, .06, .485, 1, 0), ws), lim=True)
        claro = N.mat('MAXIMUM', N.mat('MULTIPLY', N.rango(vl, .52, .88), wl), N.mat('MULTIPLY', N.rango(vs, .52, .88), ws), lim=True)
        # junta entre baúl y paragolpes en la cola
        jc = N.mat('MULTIPLY', N.mat('MULTIPLY', N.rango(N.mat('ABSOLUTE', N.mat('SUBTRACT', z, .672)), .004, .008, 1, 0), N.rango(nx, -.75, -.55, 1, 0)), N.rango(ay, .60, .64, 1, 0))
        oscuro = N.mat('MAXIMUM', oscuro, jc, lim=True)
        col = N.mezcla(N.rango(N.ruido(2.5, 2, .5), .4, .7, 0, .03), a, mezcla(a, (0, 0, 0), .3))
        # la chapa vertical refleja el piso abajo: un poco más oscura hacia el zócalo
        col = N.mezcla(N.mat('MULTIPLY', N.rango(z, .30, .80, .24, 0), wl), col, mezcla(a, (0, 0, 0), .7))
        col = N.mezcla(N.mat('MULTIPLY', claro, .85), col, (1.0, 1.0, 1.0))
        # las juntas también toman el tinte: quedan del color del auto, más oscuro
        col = N.mezcla(oscuro, col, mezcla(a, (0, 0, 0), .72))
        rel = N.mat('ADD', N.mat('SUBTRACT', 1.0, oscuro), N.mat('MULTIPLY', claro, .25))
        return dict(color=col, rug=N.rango(oscuro, 0, 1, .16, .6), metal=.22, tinte=tinte, relieve=rel, prof=.004)
    def cristal(N):
        x, y, z = N.xyz(N.pos())
        base = N.rampa(N.rango(z, 1.0, 1.5), [(0, lin(0x0c1218)), (.55, lin(0x17222e)), (1, lin(0x2e4155))])
        k = N.mat('FRACT', N.mat('MULTIPLY', N.mat('ADD', N.mat('ADD', x, N.mat('MULTIPLY', z, 1.5)), N.mat('MULTIPLY', N.mat('ABSOLUTE', y), .35)), .72))
        def banda(a, b, s): return N.mat('MULTIPLY', N.rango(k, a, a + s), N.rango(k, b, b + s, 1, 0))
        refl = N.mat('ADD', banda(.05, .22, .07), N.mat('MULTIPLY', banda(.36, .41, .025), .7), lim=True)
        col = N.mezcla(N.mat('MULTIPLY', refl, .42), base, lin(0x5e7690))
        return dict(color=col, rug=.045, metal=.25, tinte=tinte*.3)
    return dict(
        pintura=K.material('chapa%06x' % color, chapa),
        vidrio=K.material('cristal', cristal),
        negro=K.material('negrobrillo', lambda N: dict(color=lin(0x121316), rug=.3, tinte=tinte)),
        zocalo=K.plastico(0x232427, brillo=.55, textura=.8, tinte=tinte),
        bajo=K.material('bajos', lambda N: dict(color=lin(0x0f1011), rug=.95, tinte=tinte)),
        cromo=K.material('cromado', lambda N: dict(color=lin(0xd8dbe0), rug=.12, metal=1)))

# ---------- detalles ----------
def _cano(K, pts, r, mat, nombre, seg=4, detalle=1, espejo=True, uv=.2):
    o = K.cano(pts, r, mat, seg=seg, nombre=nombre, detalle=detalle, uv=uv, tapas=False)
    if espejo: K.espejo(o, 'Y')
    return o

def vidriado(K, piel, M):
    """burletes, marcos y limpiaparabrisas, apoyados en los vértices de la chapa"""
    idx = lambda a, b: [i for i, x in enumerate(piel.X) if a - .011 <= x <= b + .011]
    ii = idx(-.98, .90)
    _cano(K, [piel.v(i, 10, .003) for i in ii], .011, M['cromo'], 'moldura_cintura', detalle=0)
    _cano(K, [piel.v(ii[0], 10, .002)] + [piel.v(i, 12, .002) for i in ii] + [piel.v(ii[-1], 10, .002)], .011, M['negro'], 'marco_vent', detalle=0)
    for x0, x1 in ((.36, 1.03), (-1.50, -.88)):
        jj = idx(x0, x1)
        borde = [piel.v(jj[0], r) for r in (15, 14, 13)] + [piel.v(i, 13) for i in jj[1:-1]] + [piel.v(jj[-1], r) for r in (13, 14, 15)]
        _cano(K, borde, .010, M['negro'], 'burlete', seg=3, detalle=0)
    for y0, y1 in ((.50, .04), (-.06, -.52)):
        ym = (y0 + y1)/2
        K.cano([piel.arriba(.985, y0, .024), piel.arriba(.93, ym, .026), piel.arriba(.895, y1, .022)], .008, M['negro'], seg=4, nombre='escobilla', tapas=False, detalle=0, uv=.5)
        K.cano([piel.arriba(1.04, y0 + .04, .004), piel.arriba(.93, ym, .034)], .006, M['negro'], seg=4, nombre='brazo_limpia', tapas=False, detalle=0, uv=.5)
    K.cano([piel.arriba(-1.47, y, .016) for y in (-.13, 0, .13)], .013, K.luz(0xb01018, .25), seg=5, nombre='luz_freno', tapas=False, detalle=0, uv=.6)

def arcos(K, piel, M):
    """reborde del pasarrueda: una pestaña fina de chapa que sigue el arco y tapa el quiebre de la malla; por dentro, negra"""
    angs = [-12, -2] + [i*180/13 for i in range(1, 13)] + [182, 192]
    for c, nom in ((XR, 'arco_del'), (-XR, 'arco_tras')):
        V, F, Z, U = [], [], [], []
        for g in angs:
            a = radians(g); cx, cz = cos(a), sin(a); k = .25 + .75*_sm((min(g, 180 - g) + 12) / 36)   # se afina hacia el zócalo
            def en(rr): return (c + rr*cx, max(.262, ZR + rr*cz))
            xm, zm = en(RARCO + .016); ym = piel.lado(xm, zm)[1]
            xi, zi = en(RARCO - .005); xo, zo = en(RARCO + .040); yo = piel.lado(xo, zo)[1]
            V += [(xi, ym - .03, zi), (xi, ym + .002*k, zi), (xm, ym + .009*k, zm), (xo, yo - .006, zo)]
        L = .0
        for i in range(len(angs) - 1):
            dl = radians(angs[i+1] - angs[i])*RARCO
            for j, (v0, v1) in enumerate(((0, .03), (.03, .052), (.052, .078))):
                F.append((i*4 + j, i*4 + j + 1, i*4 + j + 5, i*4 + j + 4)); Z.append('bajo' if j == 0 else 'pintura')
                U.append([(L, v0), (L, v1), (L + dl, v1), (L + dl, v0)])
            L += dl
        # orientación: la cara de arriba de la pestaña mira hacia +Y
        p0, p1, p3 = (Vector(V[i]) for i in (F[1][0], F[1][1], F[1][3]))
        if (p1 - p0).cross(p3 - p0).y < 0: F = [f[::-1] for f in F]; U = [u[::-1] for u in U]
        o = _malla(K, nom, M, V, F, Z, 10**9, uvs=U, detalle=1, uv=.6, suave=50); K.espejo(o, 'Y')

def tapa_combustible(K, piel, M, color, tinte):
    """de un solo lado (-Y): por eso es geometría y no un dibujo de la chapa, que se refleja"""
    junta = K.material('junta_tapa', lambda N: dict(color=mezcla(lin(color), (0, 0, 0), .75), rug=.6, tinte=tinte))
    n, cx, cz = 16, -1.66, .90; V = []
    for rr, sale in ((.079, .0015), (.066, .0035), (.060, .0065)):
        for i in range(n):
            a = 2*pi*i/n; p = piel.lado(cx + rr*cos(a), cz + rr*sin(a), sale); V.append((p[0], -p[1], p[2]))
    p = piel.lado(cx, cz, .009); V.append((p[0], -p[1], p[2])); F, Z = [], []
    for j, z in ((0, 'junta'), (1, 'pintura')):
        for i in range(n): k = (i + 1) % n; F.append((j*n + i, j*n + k, (j+1)*n + k, (j+1)*n + i)); Z.append(z)
    for i in range(n): F.append((2*n + i, 2*n + (i + 1) % n, 3*n)); Z.append('pintura')
    p0, p1, p2 = (Vector(V[i]) for i in F[0][:3])
    if (p1 - p0).cross(p2 - p0).y > 0: F = [f[::-1] for f in F]
    _malla(K, 'tapa_nafta', dict(pintura=M['pintura'], junta=junta), V, F, Z, 10**9, uvs=[[(V[i][0], V[i][2]) for i in f] for f in F], suave=50, uv=1.0, detalle=1)

def laterales(K, piel, M):
    """manijas, espejos y antena"""
    for x in (.09, -.83):
        z = .883
        h = K.cano([piel.lado(x - .086, z, .002), piel.lado(x - .060, z, .022), piel.lado(x + .060, z, .022), piel.lado(x + .086, z, .002)], .015, M['pintura'], seg=6, nombre='manija', tapas=False, detalle=0, uv=.7)
        K.espejo(h, 'Y')
    # espejos retrovisores: carcasa aerodinámica, luna plana atrás, brazo negro y luz de giro
    pie = K.cano([(.885, .842, .99), (.886, .862, 1.04), (.884, .884, 1.066)], .030, M['negro'], seg=6, nombre='pie_espejo', tapas=False, uv=.5, detalle=1, perfil=[(.060, 0), (.025, .017), (-.045, .015), (-.058, 0), (-.045, -.015), (.025, -.017)]); K.espejo(pie, 'Y')
    aros = []
    for y, xb, xf, z0, z1 in ((.856, .856, .900, 1.060, 1.104), (.878, .836, .926, 1.046, 1.124), (.930, .826, .948, 1.040, 1.140), (.970, .832, .938, 1.046, 1.142), (.989, .844, .912, 1.058, 1.134), (.995, .858, .884, 1.078, 1.118)):
        cx, rx, cz, rz = (xb + xf)/2, (xf - xb)/2, (z0 + z1)/2, (z1 - z0)/2; aro = []
        for i in range(12):
            a = 2*pi*i/12; ex, ez = cos(a), sin(a)
            ex = abs(ex)**.6 * (1 if ex > 0 else -1); ez = abs(ez)**.6 * (1 if ez > 0 else -1)
            aro.append((cx + rx*(ex if ex > 0 else max(ex*1.6, -1)), y, cz + rz*ez))
        aros.append(aro[::-1])
    m_, n_ = len(aros), len(aros[0])
    F = [(i*n_ + j, i*n_ + (j+1) % n_, (i+1)*n_ + (j+1) % n_, (i+1)*n_ + j) for i in range(m_ - 1) for j in range(n_)]
    U = [[(j*.026, i*.03), ((j+1)*.026, i*.03), ((j+1)*.026, (i+1)*.03), (j*.026, (i+1)*.03)] for i in range(m_ - 1) for j in range(n_)]
    F += [tuple(range(n_))[::-1], tuple((m_-1)*n_ + j for j in range(n_))]
    V = [p for a in aros for p in a]; U += [[(V[i][0], V[i][2] + .2*k) for i in f] for k, f in enumerate(F[-2:])]
    esp = K.pieza(V, F, M['pintura'], nombre='espejo_carc', uvs=U, suave=55, uv=1.0, detalle=1); K.espejo(esp, 'Y')
    plata = K.material('luna', lambda N: dict(color=N.rampa(N.rango(N.xyz(N.pos())[2], 1.05, 1.14), [(0, lin(0x3b4652)), (1, lin(0xc2d2e2))]), rug=.05, metal=.8))
    q = rrect(.104, .076, .028, 3, .928, 1.093)
    luna = K.pieza([(.8245, y, z) for y, z in q], [tuple(range(len(q)))[::-1]], plata, nombre='luna', uvs=[[tuple(c) for c in q[::-1]]], detalle=1, uv=.8); K.espejo(luna, 'Y')
    giro_espejo(K, [(.929, .892, 1.092), (.9455, .933, 1.092), (.933, .974, 1.096)], .0055)
    # antena aleta de tiburón (marca la altura total)
    T = TECHO
    q = [(-.66, T(-.66) - .022), (-.75, T(-.75) + .006), (-.84, 1.512), (-.93, 1.537), (-.985, 1.540), (-1.005, 1.522), (-.97, T(-.97) - .03)]
    w = [.014, .016, .012, .010, .009, .012, .022]; n_ = len(q)
    V = [(x, -a, z) for (x, z), a in zip(q, w)] + [(x, a, z) for (x, z), a in zip(q, w)]
    F = [tuple(range(n_)), tuple(range(n_, 2*n_))[::-1]] + [(i + n_, i + 1 + n_, i + 1, i) for i in range(n_ - 1)]
    U = [[(V[i][0], V[i][2]) for i in F[0]], [(V[i][0], V[i][2] + .2) for i in F[1]]] + [[(i*.08, .03), ((i+1)*.08, .03), ((i+1)*.08, 0), (i*.08, 0)] for i in range(n_ - 1)]
    K.pieza(V, F, M['pintura'], nombre='aleta', uvs=U, suave=50, detalle=1, uv=.8)

def giro_espejo(K, pts, r, seg=4):
    """luz de giro del espejo: una en cada parte (giroL = +Y, giroR = -Y)"""
    mat = K.luz(0xff8a1a, 1.0)
    for parte, sg in (('giroL', 1), ('giroR', -1)):
        K.parte(parte); K.cano([(x, sg*y, z) for x, y, z in pts], r, mat, seg=seg, nombre='giro_espejo_' + parte[-1], tapas=False, detalle=0, uv=.6)
    K.parte('base')

def giro_cristal(K, piel, zona, a0, a1, zi, zs, frente, tu, ty, lado, alto, nombre, nu=4, nv=2, sobre=.004):
    """cristal ámbar de giro: lámina que copia la lente (mismas coordenadas de punta) a 'sobre' metros por encima.
    tu=(t0,t1) tramo del ancho de la óptica, ty=(v0,v1) tramo del alto (0 abajo). lado: +1 izquierda (+Y), -1 derecha (-Y)"""
    zi = zi if callable(zi) else (lambda t, c=zi: c); zs = zs if callable(zs) else (lambda t, c=zs: c)
    V, F = [], []; m = nu + 1
    for j in range(nv + 1):
        fv = j/nv; tv = ty[0] + (ty[1] - ty[0])*fv; bj = 0 if j in (0, nv) else 1
        for i in range(m):
            t = tu[0] + (tu[1] - tu[0])*i/nu; bi = 0 if i in (0, nu) else 1
            z = zi(t) + (zs(t) - zi(t))*tv; ang = (a0 + (a1 - a0)*t)*lado
            V.append(piel.punta(ang, z, frente, alto*(.8 + .2*bi*bj) + sobre))
    for j in range(nv):
        for i in range(nu):
            q = [j*m + i, j*m + i + 1, (j+1)*m + i + 1, (j+1)*m + i]
            if (frente) != (lado > 0): q = q[::-1]
            F.append(tuple(q))
    U = [[(V[k][1]*8, V[k][2]*8) for k in f] for f in F]
    return K.pieza(V, F, K.luz(0xff8a1a, 1.0), nombre=nombre, uvs=U, detalle=1, uv=.5, suave=0)

def giros(K, piel, faro, piloto, zf, zp, af, ap):
    """faro/piloto = (a0,a1,zi,zs); zf/zp = ((t0,t1),(v0,v1)) zona ámbar pintada; af/ap = alto de la lente"""
    for parte, lado, n in (('giroL', 1, 'L'), ('giroR', -1, 'R')):
        K.parte(parte)
        giro_cristal(K, piel, 'f', *faro, True, zf[0], zf[1], lado, af, 'giro_del_' + n)
        giro_cristal(K, piel, 'p', *piloto, False, zp[0], zp[1], lado, ap, 'giro_tras_' + n)
    K.parte('base')

def _borde_lente(piel, a0, a1, zi, zs, frente, sale, n):
    """contorno cerrado de una pieza de trompa/cola"""
    A = [a0 + (a1 - a0)*i/n for i in range(n + 1)]
    return [piel.punta(a, zs(i/n), frente, sale) for i, a in enumerate(A)] + [piel.punta(a, zi(1 - i/n), frente, sale) for i, a in enumerate(A[::-1])]

# formas de faros, parrilla y pilotos (compartidas con el nivel lejano)
FARO = (23, 66, lambda t: .588 + .040*t + .060*max(0, t - .7)/.3, lambda t: .668 + .080*t**.8 - .05*max(0, t - .8)*5*t)
PILOTO = (24, 74, lambda t: .770 + .025*t + .070*max(0, t - .72)/.28, lambda t: .920 + .032*t - .025*max(0, t - .8)*5)
PARR_I = lambda t: .532 + .038*max(0, abs(2*t - 1) - .55)/.45
PARR_S = lambda t: .668 - .010*max(0, abs(2*t - 1) - .7)/.3
PARRILLA = (-21, 21, PARR_I, PARR_S)

def puntas(K, piel, M, patente):
    """luces, parrilla, patentes, tomas, difusor y escape"""
    cromo = M['cromo']
    f = lente(K, piel, img_faro(), *FARO, nu=8, alto=.016, rug=.05, luz=.12, nombre='faro', uv=1.45); K.espejo(f, 'Y')
    lente(K, piel, img_parrilla(), *PARRILLA, nu=8, alto=.009, rug=.25, metal=.35, nombre='parrilla', uv=1.2)
    o = K.cano(_borde_lente(piel, *PARRILLA, True, .008, 6), .0095, cromo, seg=4, cerrado=True, nombre='marco_parr', detalle=0, uv=.3)
    # emblema inventado, plano, sobre la parrilla
    px = piel.punta(0, .606)[0] + .022; n = 14; q = [(cos(2*pi*i/n), sin(2*pi*i/n)) for i in range(n)]
    V = [(px, .058*c, .606 + .058*s) for c, s in q]; C = [[(.5 + .5*c, .5 + .5*s) for c, s in q]]
    K.pieza(V, [tuple(range(n))], K.lamina(img_emblema(), rug=.18, metal=.6), nombre='emblema', cartel=C, uvs=[[(u*.11, v*.11) for u, v in C[0]]], uv=1.6, detalle=1)
    V2 = [(px - .016, .064*c, .606 + .064*s) for c, s in q] + V
    K.pieza(V2, [(i, (i+1) % n, (i+1) % n + n, i + n) for i in range(n)], cromo, nombre='emblema_borde', uvs=[[(i*.027, 0), ((i+1)*.027, 0), ((i+1)*.027, .018), (i*.027, .018)] for i in range(n)], detalle=0, uv=.5)
    lente(K, piel, img_toma(), -36, 36, lambda t: .268 + .020*max(0, abs(2*t - 1) - .7)/.3, lambda t: .392 - .030*max(0, abs(2*t - 1) - .6)/.4, nu=10, alto=.008, rug=.5, nombre='toma', uv=.55)
    a = lente(K, piel, img_antiniebla(), 40, 55, .335, .408, nu=3, alto=.011, rug=.08, nombre='antiniebla', uv=1.3); K.espejo(a, 'Y')
    pil = lente(K, piel, img_piloto(), *PILOTO, frente=False, nu=8, alto=.017, rug=.07, luz=.18, nombre='piloto', uv=1.3); K.espejo(pil, 'Y')
    _cano(K, [piel.punta(a, .885, False, .006) for a in (-24, -18, -12, -6, 0, 6, 12, 18, 24)], .012, cromo, 'moldura_cola', detalle=0, espejo=False)
    lente(K, piel, img_toma(), -40, 40, .372, .488, frente=False, nu=10, alto=.008, rug=.5, nombre='difusor', uv=.45)
    _cano(K, [piel.punta(a, .525, False, .003) for a in (-40, -30, -20, -10, 0, 10, 20, 30, 40)], .007, cromo, 'moldura_parag', detalle=0, espejo=False)
    # patentes: marco negro y chapa plana
    for frente, z in ((True, .462), (False, .715)):
        s = 1 if frente else -1; x = piel.punta(0, z, frente)[0]
        xc = x + .0135*s; C = [[(0, 0), (1, 0), (1, 1), (0, 1)]]
        K.pieza([(xc, -.212*s, z - .072), (xc, .212*s, z - .072), (xc, .212*s, z + .072), (xc, -.212*s, z + .072)], [(0, 1, 2, 3)], K.lamina(img_patente(patente), rug=.4), nombre='patente', cartel=C, uvs=[[(u*.42, v*.14) for u, v in C[0]]], uv=2.0, detalle=1)
    # salida de escape ovalada, embutida en el difusor (lado -Y)
    p = piel.punta(-27, .40, False)
    o = K.torno([(.040, -.05), (.048, .028), (.040, .032), (.034, .004), (0, .004)], (p[0] + .002, p[1], .418), cromo, 12, rot=(0, -90, 0), nombre='escape', detalle=1, uv=.6)
    o.data.transform(Matrix.Diagonal((.72, 1.3, 1, 1)))

def lejano(K, piel, M, patente):
    """nivel lejano dibujado a mano (la simplificación automática deformaba techo y ruedas): la misma piel con pocas
    secciones y 7 puntos por sección, con sus materiales, y las luces y patentes en láminas. Se hornea apartado"""
    D = APARTE2; T = Matrix.Translation(-D); Sy = Matrix.Diagonal((1, -1, 1, 1))
    X = [-2.42, -2.34, -XR - RARCO, -XR - RARCO*.72, -XR, -XR + RARCO*.72, -XR + RARCO, -.70, -.36, -.05, .36, XR - RARCO, XR - RARCO*.72, XR, XR + RARCO*.72, XR + RARCO, 2.15, 2.32, 2.42]
    IDS = [2, 4, 7, 9, 12, 15]; REP = [3, 4, 7, 10, 13]   # puntos de la sección y fila que representa cada tramo
    S = [seccion(x) for x in X]; N = len(IDS); n = len(X)
    V = [tuple(Vector(P(x, *s[i])) + D) for x, s in zip(X, S) for i in IDS]
    caras, zonas = [], []
    for i in range(n - 1):
        for r in range(N - 1):
            a = i*N + r; caras.append((a, a+1, a+N+1, a+N)); zonas.append('zocalo' if r == 0 else _zona(X[i], X[i+1], REP[r]))
    primera_tapa = len(V)
    for i, x, inv in ((n-1, X[-1], False), (0, X[0], True)):
        base = len(V); V += [tuple(Vector(P(x, S[i][k][0]*(1 - j), S[i][k][1])) + D) for k in IDS for j in (0, 1)]
        for r in range(N - 1):
            a = base + r*2; q = (a, a+2, a+3, a+1)
            caras.append(q[::-1] if inv else q); zonas.append('zocalo' if r == 0 else 'pintura')
    for c in (XR, -XR):   # pared interior del pasarrueda: que no se vea a través
        b = len(V); V += [tuple(Vector(q) + D) for q in ((c - .40, .62, .23), (c - .40, .62, .68), (c + .40, .62, .68), (c + .40, .62, .23))]; caras.append((b, b+1, b+2, b+3)); zonas.append('bajo')
    # piso (mira hacia abajo): sin él no hay sombra debajo del auto
    b = len(V); V += [tuple(Vector(q) + D) for q in ((-2.25, 0, .235), (-2.25, .84, .235), (2.25, .84, .235), (2.25, 0, .235))]; caras.append((b, b+1, b+2, b+3)); zonas.append('bajo')
    mats = {k: desplazado(K, M[k], D) for k in ('pintura', 'vidrio', 'negro', 'zocalo', 'bajo')}
    K.M[mats['vidrio']]['d']['tinte'] = K.M[M['pintura']]['d']['tinte']
    o = _malla(K, 'lejos', mats, V, caras, zonas, primera_tapa, suave=50, uv=.28, detalle=LEJANO)
    K.P[o.name]['cop'] = Lugares([T, Sy @ T])
    def lamina(img, a0, a1, zi, zs, frente, nombre, sale=.02, doble=True, **kw):
        A = [a0 + (a1 - a0)*t for t in (0, .5, 1)]
        V = [tuple(Vector(piel.punta(a, z(t), frente, sale)) + D) for z in (zi, zs) for a, t in zip(A, (0, .5, 1))]
        F = [(0, 1, 4, 3), (1, 2, 5, 4)]; uv = [(t, v) for v in (0, 1) for t in (0, .5, 1)]
        if not frente: F = [f[::-1] for f in F]; uv = [(1 - t, v) for t, v in uv]
        C = [[uv[i] for i in f] for f in F]
        o = K.pieza(V, F, K.lamina(img, **kw), nombre=nombre, cartel=C, uvs=[[(u*.5, v*.14) for u, v in c] for c in C], uv=.34, detalle=LEJANO, suave=60)
        K.P[o.name]['cop'] = Lugares([T, Sy @ T] if doble else [T])
    lamina(img_faro(), *FARO, True, 'faro_l', rug=.05, luz=.12)
    lamina(img_piloto(), *PILOTO, False, 'piloto_l', rug=.07, luz=.18)
    lamina(img_parrilla(), *PARRILLA, True, 'parrilla_l', doble=False, rug=.25, metal=.35)
    for frente, z in ((True, .462), (False, .715)):
        s = 1 if frente else -1; xc = piel.punta(0, z, frente)[0] + .03*s; C = [[(0, 0), (1, 0), (1, 1), (0, 1)]]
        o = K.pieza([tuple(Vector(q) + D) for q in ((xc, -.21*s, z - .07), (xc, .21*s, z - .07), (xc, .21*s, z + .07), (xc, -.21*s, z + .07))], [(0, 1, 2, 3)], K.lamina(img_patente(patente), rug=.4), nombre='patente_l', cartel=C, uvs=[[(u*.4, v*.13) for u, v in C[0]]], uv=.45, detalle=LEJANO)
        K.P[o.name]['cop'] = Lugares([T])

def auto(K, color=0xe6e6e6, tinte=1, patente='AF 482 KD', mats=None):
    """arma el sedán completo. mats: reemplaza materiales por zona (pintura, vidrio, negro, zocalo, bajo, cromo).
    Devuelve los materiales y la piel (piel.lado / piel.arriba / piel.punta / piel.v) para agregar equipamiento."""
    M = materiales(K, color, tinte); M.update(mats or {})
    K.fuerza_ao = .7
    piel = carroceria(K, M); ruedas(K); arcos(K, piel, M); vidriado(K, piel, M); laterales(K, piel, M); tapa_combustible(K, piel, M, color, tinte); puntas(K, piel, M, patente); lejano(K, piel, M, patente)
    return dict(mats=M, piel=piel, techo=TECHO, cintura=CINTURA, seccion=seccion, punto=P)

def vistas(K):
    K.vista('frente34', (5.6, -3.9, 1.9), (.3, 0, .65), 34)
    K.vista('cola34', (-5.6, -3.7, 2.0), (-.3, 0, .7), 34)
    K.vista('perfil', (0, -11, 1.0), (0, 0, .75), 27)
    K.vista('rueda', (1.75, -2.3, .65), (1.38, -.95, .35), 30)

def modelo(K):
    r = auto(K)
    giros(K, r['piel'], FARO, PILOTO, ((.60, .82), (.36, .64)), ((.53, .80), (.30, .50)), .016, .017)
    vistas(K)
