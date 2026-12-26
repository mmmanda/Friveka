# Camioneta SUV mediana (apunta a +X). Comparte el taller de auto_sedan.py (piel por secciones, ruedas, materiales):
# acá se definen su sección alta, silueta, trompa, pasarruedas cuadrados, vidrios, barras de techo, estribos, cola y lejano.
import os, sys; sys.path.insert(0, os.path.dirname(__file__))
from kit import *
from PIL import Image, ImageDraw, ImageFilter
import bpy
from mathutils import Matrix, Vector
from math import degrees, acos
import auto_sedan as A
from auto_sedan import _interp, _sm, _cano, _malla, Lugares, desplazado, APARTE2, LEJANO

L2 = 2.455
A.XR = XR = 1.41
A.RARCO = R = .43
TECHO = _interp([(-L2,1.150),(-2.435,1.250),(-2.385,1.370),(-2.31,1.520),(-2.22,1.625),(-2.06,1.672),(-1.60,1.700),(-.90,1.712),(-.30,1.708),(.05,1.690),(.28,1.648),(.52,1.545),(.80,1.385),(1.12,1.182),(1.45,1.150),(1.90,1.112),(2.20,1.076),(2.34,1.052),(2.42,1.025),(L2,.970)])
CINTURA = _interp([(-L2,1.080),(-2.40,1.155),(-2.20,1.200),(-1.60,1.210),(-.90,1.150),(0,1.115),(1.12,1.085),(1.50,1.060),(1.90,1.030),(2.20,.995),(2.34,.972),(2.42,.950),(L2,.905)])
PISO = _interp([(-L2,.55),(-2.43,.45),(-2.34,.37),(-2.10,.31),(-1.85,.27),(0,.255),(1.85,.27),(2.20,.29),(2.34,.325),(L2,.41)])
ANCHO = _interp([(-L2,.70),(-2.44,.820),(-2.39,.890),(-2.24,.932),(-1.75,.954),(-.80,.948),(.80,.945),(1.50,.956),(2.00,.942),(2.24,.910),(2.36,.858),(2.42,.780),(L2,.630)], 14)
A.TECHO, A.CINTURA, A.PISO, A.ANCHO = TECHO, CINTURA, PISO, ANCHO

def curva_punta(x, y):
    """trompa y cola bastante planas (frente de SUV, portón casi vertical)"""
    k = .12 if x > 0 else -.08
    return -k * min(abs(y)/.95, 1.1)**2 * _sm((abs(x) - 1.80) / .64)
A.curva_punta = curva_punta

# ---------- pasarrueda cuadrado (superelipse) ----------
NS = 2.7
def alto_arco(c):
    """alto del arco (0..1) para un coseno c = dx/R"""
    return max(0., 1 - min(1., abs(c))**NS) ** (1/NS)

def arco(x):
    z = PISO(x)
    for c in (XR, -XR):
        d = x - c
        if abs(d) < R - 1e-4: z = max(z, A.ZR + R*alto_arco(d/R))
    return z
A.arco = arco

def seccion(x):
    """16 puntos (y,z) de media sección, con los mismos índices que el sedán: flancos altos, hombro marcado y capó plano"""
    W, zb, zt, za, zp = ANCHO(x), CINTURA(x), TECHO(x), arco(x), PISO(x)
    h = max(zt - zb, .01); hueco = A.en_arco(x) < R - 1e-4
    p = [(0, zp), (min(.57, W*.8), zp), (.57 if hueco else W - .10, za if hueco else zp), (W - .030, za), (W - .010, za + .055)]
    p.append((W - .020, max(.475, za + .085)))
    z7 = max(zb - .215, za + .150)
    p.append((W + .002, min(max(.64, za + .120), z7 - .035)))
    p.append((W - .002, z7))
    p.append((W - .034, max(zb - .048, za + .185)))
    zb = max(zb, p[-1][1] + .012)
    Wb = W - .075; p.append((Wb, zb))
    s = _sm((h - .060) / .30); Yr = min(.690, Wb - .06); hg = max(h - .088, 0)
    capo = [(Wb*f, zb + h*g) for f, g in ((.955,.28),(.87,.66),(.74,.84),(.55,.86),(.28,.97),(0,1))]
    cab = [(Wb - .014, zb + .014), ((Wb + Yr)*.5 + .016, zb + .014 + hg*.5), (Yr + .018, zb + .014 + hg), (Yr - .045, zt - .034), (.36, zt - .008), (0, zt)]
    p += [(a[0]*(1-s) + b[0]*s, a[1]*(1-s) + b[1]*s) for a, b in zip(capo, cab)]
    return p
A.seccion = seccion

ARCO_C = (1, .96, .90, .82, .70, .50, .25, 0)     # cosenos de las estaciones del pasarrueda: más juntas en las esquinas cuadradas
ARCO_ANG = tuple(degrees(acos(c)) for c in ARCO_C) + tuple(180 - degrees(acos(c)) for c in ARCO_C[-2::-1])   # caen justo en las estaciones de la piel
def arcos(K, piel, M):
    """protecciones de plástico negro de los pasarruedas, anchas y de hombros cuadrados, apoyadas en la piel"""
    for c, nom in ((XR, 'arco_del'), (-XR, 'arco_tras')):
        aros = []
        for g in ARCO_ANG:
            co = cos(radians(g)); x = c + R*co; hz = alto_arco(co)
            i = min(range(len(piel.X)), key=lambda k: abs(piel.X[k] - x))
            e = piel.v(i, 3)
            zb = piel.v(i, 5)[2]                      # tope de la banda negra de la piel en esta estación
            def en(rr, sale, k=1.0):
                xx, zz = c + rr*co, A.ZR + rr*hz
                return (xx, max(piel.lado(xx, zz)[1], e[1] - .006) + sale, zz + k*max(0., zb + .006 - (A.ZR + (R + .074)*hz)))
            aros.append([(e[0], e[1] - .040, e[2]), (e[0], e[1] + .016, e[2]), en(R + .062, .017, .75), en(R + .074, .0025)])
        def pata(q): return [(px, py, max(.262, PISO(px) + .002)) for px, py, pz in q]
        aros = [pata(aros[0])] + aros + [pata(aros[-1])]
        V = [p for q in aros for p in q]; F, Z, U = [], [], []; L = 0.
        angs = (-15,) + ARCO_ANG + (195,)
        for i in range(len(angs) - 1):
            dl = radians(angs[i+1] - angs[i])*R
            for j, (v0, v1) in enumerate(((0, .05), (.05, .11), (.11, .13))):
                F.append((i*4 + j, i*4 + j + 1, i*4 + j + 5, i*4 + j + 4)); Z.append('zocalo')
                U.append([(L, v0), (L, v1), (L + dl, v1), (L + dl, v0)])
            L += dl
        p0, p1, p3 = (Vector(V[i]) for i in (F[1][0], F[1][1], F[1][3]))
        if (p1 - p0).cross(p3 - p0).y > 0: F = [f[::-1] for f in F]; U = [u[::-1] for u in U]
        o = _malla(K, nom, M, V, F, Z, 10**9, uvs=U, detalle=1, uv=1.1, suave=50); K.espejo(o, 'Y')
A.arcos = arcos

# ---------- piel ----------
def _estaciones():
    X = [-L2,-2.435,-2.41,-2.385,-2.31,-2.22,-2.12,-2.00,-1.84,-1.64,-1.42,-1.20,-1.09,-.98,-.74,-.40,-.07,.05,.28,.52,.80,.97,1.12,1.90,2.12,2.34,2.40,2.435,L2]
    for c in (XR, -XR):
        for cc in ARCO_C: X += [c + R*cc, c - R*cc]
        X += [c + R + .045, c - R - .045]
    fijas = (-2.385,-2.22,-2.00,-1.09,-.98,-.07,.05,.28,.97,1.12)   # bordes de vidrios
    out = []
    for x in sorted(X):
        if not out or x - out[-1] > .012: out.append(x)
        elif x in fijas: out[-1] = x
    out[-1] = L2
    return out

def _zona(x0, x1, r):
    xm = (x0 + x1) / 2
    if r <= 2: return 'bajo'
    if r <= 4: return 'zocalo'
    if r in (10, 11):
        if -.07 < xm < .05 or -1.09 < xm < -.98: return 'negro'
        if -2.00 < xm < .97: return 'vidrio'
    if r >= 13:
        if .28 < xm < 1.12: return 'vidrio'
        if -2.385 < xm < -2.22: return 'vidrio'
    return 'pintura'

def _zona_punta(r): return 'bajo' if r <= 2 else ('zocalo' if r <= 4 else 'pintura')

def carroceria(K, mats):
    X = _estaciones(); S = [seccion(x) for x in X]; N = len(S[0]); n = len(X); P = A.P
    V = [P(x, y, z) for x, s in zip(X, S) for y, z in s]
    caras, zonas = [], []
    for i in range(n - 1):
        for r in range(1, N - 1):
            a = i*N + r; caras.append((a, a+1, a+N+1, a+N)); zonas.append(_zona(X[i], X[i+1], r))
    ip = sorted(set(list(range(0, n, 8)) + [n - 1] + [i for i, x in enumerate(X) if abs(x) > 1.95]))
    for i, j in zip(ip, ip[1:]): caras.append((i*N, i*N+1, j*N+1, j*N)); zonas.append('bajo')
    COL = 3; primera_tapa = len(V)
    for i, x, inv in ((n-1, X[-1], False), (0, X[0], True)):
        base = len(V); V += [P(x, y*(1 - j/COL), z) for y, z in S[i] for j in range(COL+1)]
        for r in range(N - 1):
            for j in range(COL):
                a = base + r*(COL+1) + j; q = (a, a+COL+1, a+COL+2, a+1)
                caras.append(q[::-1] if inv else q); zonas.append(_zona_punta(r))
    for nombre, filtro, uv in (('carroceria', lambda z: z != 'bajo', 1.55), ('bajos', lambda z: z == 'bajo', .12)):
        sel = [(c, z) for c, z in zip(caras, zonas) if filtro(z)]
        o = _malla(K, nombre, mats, V, [c for c, _ in sel], [z for _, z in sel], primera_tapa, corte=-.07 if nombre == 'carroceria' else None, suave=44, uv=uv, detalle=1)
        K.espejo(o, 'Y')
    return A.Piel(V, caras, X, S)
A.carroceria = carroceria

# ---------- juntas de la chapa ----------
def _imgs_juntas(K):
    E = 500; SS = 2
    def lienzo(w, h): return Image.new('L', (w*SS, h*SS), 128)
    def linea(d, alto, pts, ancho, v, dz=0):
        d.line([((x + 2.5)*E*SS, (alto - z - dz)*E*SS) for x, z in pts], fill=v, width=max(1, int(ancho*E*SS)), joint='curve')
    lat = lienzo(2500, 800); d = ImageDraw.Draw(lat)
    nervio = [(x, CINTURA(x) - .218) for x in [-2.25 + i*.1 for i in range(46)]]
    bajo = suave([(-.90, .66), (-.45, .625), (.3, .600), (.95, .625)], 8)
    for pts in (nervio, bajo):
        linea(d, 1.6, pts, .024, 255, .012); linea(d, 1.6, pts, .028, 42, -.015)
    lat = lat.filter(ImageFilter.GaussianBlur(5*SS)); d = ImageDraw.Draw(lat)
    def junta(pts, w=.011):
        linea(d, 1.6, pts, .006, 225, -.009); linea(d, 1.6, pts, w, 0)
    for t in ([(1.05, 1.09), (1.03, .90), (.975, .72), (.90, .60), (.885, .49)], [(-.02, 1.13), (-.005, .80), (0, .49)], [(-1.04, 1.17), (-1.11, 1.00), (-1.085, .86), (-.97, .71), (-.905, .60), (-.89, .49)]): junta(suave(t, 8))
    junta([(.885, .495), (-.89, .495)])
    junta(suave([(1.80, .66), (2.10, .70), (2.50, .715)], 8), .008); junta(suave([(-1.82, .72), (-2.15, .755), (-2.50, .76)], 8), .008)   # paragolpes
    for x in (.17, -.80):   # cazoletas de las manijas
        c = lambda dx, dz: (((x + dx + 2.5)*E*SS), (1.6 - .995 - dz)*E*SS)
        d.ellipse((*c(-.115, .038), *c(.115, -.038)), fill=82, outline=30, width=4*SS)
        d.arc((*c(-.11, .034), *c(.11, -.034)), 20, 160, fill=232, width=4*SS)
    sup = lienzo(2500, 600); d2 = ImageDraw.Draw(sup)
    def T(pts, w=.011):
        linea(d2, 1.2, pts, .006, 222, .010); linea(d2, 1.2, pts, w, 0)
    T(suave([(1.165, .815), (1.55, .80), (1.95, .765), (2.23, .70), (2.34, .57), (2.37, .30), (2.385, -.05)], 8))   # capó
    T([(1.175, .815), (1.165, -.05)], .008)
    for sgn in (1,):   # nervios del capó
        nv = suave([(1.22, .48), (1.80, .45), (2.30, .37)], 8)
        linea(d2, 1.2, nv, .020, 215, .012); linea(d2, 1.2, nv, .018, 75, -.008)
    out = []
    for nom, im in (('j_lat', lat), ('j_sup', sup)):
        im = im.resize((im.width // SS, im.height // SS), Image.LANCZOS)
        p = os.path.join(K.out, nom + '.png'); im.convert('RGB').save(p); bi = bpy.data.images.load(p); bi.colorspace_settings.name = 'Non-Color'; out.append(bi)
    return out
A._imgs_juntas = _imgs_juntas

# ---------- vidrios, barras, estribos ----------
def barras(K, piel, M):
    """barras de techo de aluminio sobre dos patas carenadas por lado (marcan la altura total)"""
    pts = [(.20, .600, piel.arriba(.20, .600)[2] + .004), (.04, .606, 1.720), (-.30, .610, 1.7435), (-1.00, .610, 1.7445), (-1.55, .608, 1.7390), (-1.86, .600, 1.715), (-2.03, .592, piel.arriba(-2.03, .592)[2] + .004)]
    b = K.cano(pts, .016, M['cromo'], seg=6, nombre='barra', detalle=1, uv=.5, perfil=[(.022, 0), (.012, .015), (-.012, .015), (-.022, 0), (-.012, -.011), (.012, -.011)]); K.espejo(b, 'Y')
    for x in (-.42, -1.38):
        z = piel.arriba(x, .61)[2]
        o = K.cano([(x, .610, z - .008), (x, .610, 1.737)], .022, M['cromo'], seg=6, nombre='pata_barra', detalle=0, uv=.4, tapas=False, r2=.016, perfil=[(.090, 0), (.035, .022), (-.055, .022), (-.090, 0), (-.055, -.022), (.035, -.022)]); K.espejo(o, 'Y')

def estribos(K, piel, M):
    """estribo de plástico con pisadera de aluminio, entre los dos pasarruedas"""
    x0, x1 = -XR + R + .075, XR - R - .075
    perfil = [(.050, -.010), (.050, .012), (.034, .023), (-.034, .023), (-.050, .012), (-.050, -.010), (-.030, -.023), (.030, -.023)]
    e = K.cano([(x0, .930, .300), (x1, .930, .300)], .02, M['zocalo'], nombre='estribo', detalle=1, uv=.5, perfil=perfil, suave=45); K.espejo(e, 'Y')
    V = [(x0 + .07, .912, .3245), (x1 - .07, .912, .3245), (x1 - .07, .958, .3245), (x0 + .07, .958, .3245)]
    t = K.pieza(V, [(0, 1, 2, 3)], M['cromo'], nombre='estribo_filo', uvs=[[(v[0], v[1]) for v in V]], detalle=0, uv=.4); K.espejo(t, 'Y')

def aleron(K, piel, M):
    ys = [0, .20, .40, .54, .62]; aros = []
    for y in [-v for v in ys[::-1]] + ys[1:]:
        t = abs(y)/.62; largo = 1 - .5*t**4
        zr = lambda x: piel.arriba(x, y)[2]
        xa, xp = -2.02, -2.17 - .22*largo
        aros.append([(xa, y, zr(xa) - .006), (-2.19, y, zr(-2.19) + .028 - .008*t), (xp + .06, y, 1.660 - .022*t**2), (xp, y, 1.632 - .022*t**2),
                     (xp + .016, y, 1.606 - .022*t**2), (-2.25, y, zr(-2.25) - .008), (xa - .05, y, zr(xa - .05) - .022)])
    n = len(aros[0]); m = len(aros); V = [p for a in aros for p in a]; F, U = [], []
    for i in range(m - 1):
        for j in range(n - 1):
            F.append((i*n + j, (i+1)*n + j, (i+1)*n + j + 1, i*n + j + 1))
            U.append([(V[k][1], (j + (1 if k % n != j else 0))*.07) for k in F[-1]])
    for k, i in enumerate((0, m - 1)):
        f = tuple(i*n + j for j in range(n)); F.append(f if i == 0 else f[::-1]); U.append([(V[t][0] + 3 + k, V[t][2]) for t in F[-1]])
    p0, p1, p2 = (Vector(V[i]) for i in F[1][:3])
    if (p1 - p0).cross(p2 - p0).z < 0: F = [f[::-1] for f in F]; U = [u[::-1] for u in U]
    K.pieza(V, F, M['pintura'], nombre='aleron', uvs=U, suave=50, uv=.8, detalle=1)
    K.cano([(-2.385, y, 1.617) for y in (-.14, 0, .14)], .011, K.luz(0xb01018, .3), seg=5, nombre='luz_freno', detalle=0, uv=.6)

def vidriado(K, piel, M):
    idx = lambda a, b: [i for i, x in enumerate(piel.X) if a - .011 <= x <= b + .011]
    ii = idx(-2.00, .97)
    def ralo(I, paso=.075):
        fijas = (-2.00, -1.09, -.98, -.07, .05, .97); out = [I[0]]
        for i in I[1:-1]:
            if any(abs(piel.X[i] - f) < .012 for f in fijas) or piel.X[i] - piel.X[out[-1]] >= paso: out.append(i)
        return out + [I[-1]]
    ii = ralo(ii)
    _cano(K, [piel.v(i, 10, .003) for i in ii], .011, M['cromo'], 'moldura_cintura', seg=3, detalle=0)
    _cano(K, [piel.v(ii[0], 10, .002)] + [piel.v(i, 12, .002) for i in ii] + [piel.v(ii[-1], 10, .002)], .012, M['negro'], 'marco_vent', seg=3, detalle=0)
    for x0, x1 in ((.28, 1.12), (-2.385, -2.22)):
        jj = idx(x0, x1)
        borde = [piel.v(jj[0], r) for r in (15, 14, 13)] + [piel.v(i, 13) for i in jj[1:-1]] + [piel.v(jj[-1], r) for r in (13, 14, 15)]
        _cano(K, borde, .010, M['negro'], 'burlete', seg=3, detalle=0)
    for y0, y1 in ((.52, .04), (-.06, -.54)):
        ym = (y0 + y1)/2
        K.cano([piel.arriba(1.075, y0, .024), piel.arriba(1.02, ym, .026), piel.arriba(.985, y1, .022)], .008, M['negro'], seg=4, nombre='escobilla', tapas=False, detalle=0, uv=.5)
        K.cano([piel.arriba(1.13, y0 + .04, .004), piel.arriba(1.02, ym, .034)], .006, M['negro'], seg=4, nombre='brazo_limpia', tapas=False, detalle=0, uv=.5)
    K.cano([piel.arriba(-2.375, .0, .006), piel.arriba(-2.335, -.05, .026)], .009, M['negro'], seg=4, nombre='brazo_luneta', tapas=False, detalle=0, uv=.5)
    K.cano([piel.arriba(-2.34, y, .020) for y in (.14, -.05, -.34)], .009, M['negro'], seg=4, nombre='escobilla_luneta', tapas=False, detalle=0, uv=.5)
    aleron(K, piel, M); barras(K, piel, M); estribos(K, piel, M)
A.vidriado = vidriado

MX, MZ = .97, 1.165   # posición del espejo
def laterales(K, piel, M):
    """manijas, espejos y antena"""
    for x in (.17, -.80):
        z = .998
        h = K.cano([piel.lado(x - .090, z, .002), piel.lado(x - .062, z, .023), piel.lado(x + .062, z, .023), piel.lado(x + .090, z, .002)], .016, M['pintura'], seg=6, nombre='manija', tapas=False, detalle=0, uv=.7)
        K.espejo(h, 'Y')
    pie = K.cano([(MX, .835, MZ - .085), (MX, .858, MZ - .040), (MX - .002, .884, MZ - .012)], .030, M['negro'], seg=6, nombre='pie_espejo', tapas=False, uv=.5, detalle=1, perfil=[(.062, 0), (.025, .018), (-.045, .016), (-.060, 0), (-.045, -.016), (.025, -.018)]); K.espejo(pie, 'Y')
    aros = []
    # carcasa más grande y cuadrada que la de los autos: (y, atrás, adelante, abajo, arriba) relativos
    for y, xb, xf, z0, z1 in ((.858, -.030, .014, -.026, .026), (.880, -.052, .042, -.044, .056), (.932, -.064, .066, -.054, .076), (.970, -.058, .058, -.050, .078), (.990, -.048, .030, -.038, .068), (.995, -.034, .002, -.016, .048)):
        cx, rx, cz, rz = MX + (xb + xf)/2, (xf - xb)/2, MZ + (z0 + z1)/2, (z1 - z0)/2; aro = []
        for i in range(12):
            a = 2*pi*i/12; ex, ez = cos(a), sin(a)
            ex = abs(ex)**.55 * (1 if ex > 0 else -1); ez = abs(ez)**.55 * (1 if ez > 0 else -1)
            aro.append((cx + rx*(ex if ex > 0 else max(ex*1.6, -1)), y, cz + rz*ez))
        aros.append(aro[::-1])
    m_, n_ = len(aros), len(aros[0])
    F = [(i*n_ + j, i*n_ + (j+1) % n_, (i+1)*n_ + (j+1) % n_, (i+1)*n_ + j) for i in range(m_ - 1) for j in range(n_)]
    U = [[(j*.028, i*.03), ((j+1)*.028, i*.03), ((j+1)*.028, (i+1)*.03), (j*.028, (i+1)*.03)] for i in range(m_ - 1) for j in range(n_)]
    F += [tuple(range(n_))[::-1], tuple((m_-1)*n_ + j for j in range(n_))]
    V = [p for a in aros for p in a]; U += [[(V[i][0], V[i][2] + .2*k) for i in f] for k, f in enumerate(F[-2:])]
    esp = K.pieza(V, F, M['pintura'], nombre='espejo_carc', uvs=U, suave=55, uv=1.0, detalle=1); K.espejo(esp, 'Y')
    plata = K.material('luna', lambda N: dict(color=N.rampa(N.rango(N.xyz(N.pos())[2], MZ - .04, MZ + .06), [(0, lin(0x3b4652)), (1, lin(0xc2d2e2))]), rug=.05, metal=.8))
    q = rrect(.110, .096, .030, 3, .932, MZ + .012)
    luna = K.pieza([(MX - .0655, y, z) for y, z in q], [tuple(range(len(q)))[::-1]], plata, nombre='luna', uvs=[[tuple(c) for c in q[::-1]]], detalle=1, uv=.8); K.espejo(luna, 'Y')
    A.giro_espejo(K, [(MX + .045, .896, MZ + .020), (MX + .0665, .935, MZ + .020), (MX + .052, .974, MZ + .024)], .006)
    # antena aleta de tiburón, entre las barras
    T = TECHO
    q = [(-1.66, T(-1.66) - .022), (-1.75, T(-1.75) + .006), (-1.85, 1.735), (-1.95, 1.755), (-2.005, 1.754), (-2.025, 1.738), (-1.99, T(-1.99) - .03)]
    w = [.014, .016, .012, .010, .009, .012, .022]; n_ = len(q)
    V = [(x, -a, z) for (x, z), a in zip(q, w)] + [(x, a, z) for (x, z), a in zip(q, w)]
    F = [tuple(range(n_)), tuple(range(n_, 2*n_))[::-1]] + [(i + n_, i + 1 + n_, i + 1, i) for i in range(n_ - 1)]
    U = [[(V[i][0], V[i][2]) for i in F[0]], [(V[i][0], V[i][2] + .2) for i in F[1]]] + [[(i*.08, .03), ((i+1)*.08, .03), ((i+1)*.08, 0), (i*.08, 0)] for i in range(n_ - 1)]
    K.pieza(V, F, M['pintura'], nombre='aleta', uvs=U, suave=50, detalle=1, uv=.8)
A.laterales = laterales

def tapa_combustible(K, piel, M, color, tinte):
    """de un solo lado (-Y), cuadrada de puntas redondeadas"""
    junta = K.material('junta_tapa', lambda N: dict(color=mezcla(lin(color), (0, 0, 0), .75), rug=.6, tinte=tinte))
    n, cx, cz = 12, -1.80, 1.015; V = []
    sq = lambda v: abs(v)**.55 * (1 if v > 0 else -1)
    for rr, sale in ((.080, .0015), (.067, .0035), (.060, .0065)):
        for i in range(n):
            a = 2*pi*i/n; p = piel.lado(cx + rr*sq(cos(a)), cz + rr*.9*sq(sin(a)), sale); V.append((p[0], -p[1], p[2]))
    p = piel.lado(cx, cz, .009); V.append((p[0], -p[1], p[2])); F, Z = [], []
    for j, z in ((0, 'junta'), (1, 'pintura')):
        for i in range(n): k = (i + 1) % n; F.append((j*n + i, j*n + k, (j+1)*n + k, (j+1)*n + i)); Z.append(z)
    for i in range(n): F.append((2*n + i, 2*n + (i + 1) % n, 3*n)); Z.append('pintura')
    p0, p1, p2 = (Vector(V[i]) for i in F[0][:3])
    if (p1 - p0).cross(p2 - p0).y > 0: F = [f[::-1] for f in F]
    _malla(K, 'tapa_nafta', dict(pintura=M['pintura'], junta=junta), V, F, Z, 10**9, uvs=[[(V[i][0], V[i][2]) for i in f] for f in F], suave=50, uv=1.0, detalle=1)
A.tapa_combustible = tapa_combustible

# ---------- imágenes de trompa y cola ----------
def img_faro():
    """faro fino y alto: barra diurna continua arriba y tres proyectores cuadrados. u=0 adentro, u=1 afuera"""
    W, H = 768, 176; im = Image.new('RGB', (W, H), (10, 11, 14)); d = ImageDraw.Draw(im)
    for y in range(12, H - 12):
        c = int(128 - 98 * (y - 12) / (H - 24)); d.line((12, y, W - 13, y), fill=(c, c + 7, c + 17))
    d.line([(18, 40), (690, 40), (736, 66), (736, 136)], fill=(150, 178, 208), width=34, joint='curve')
    d.line([(18, 40), (690, 40), (736, 66), (736, 136)], fill=(252, 254, 255), width=18, joint='curve')
    for x0 in (120, 260, 400):
        d.rounded_rectangle((x0, 72, x0 + 118, 144), 14, fill=(18, 23, 33), outline=(196, 204, 214), width=8)
        d.rounded_rectangle((x0 + 24, 90, x0 + 94, 126), 8, fill=(140, 176, 214)); d.line((x0 + 32, 99, x0 + 86, 99), fill=(244, 250, 255), width=10)
    d.rounded_rectangle((560, 86, 690, 134), 16, fill=(204, 122, 28))
    for x in range(576, 684, 26): d.line((x, 94, x, 126), fill=(250, 186, 78), width=9)
    d.rounded_rectangle((5, 5, W - 6, H - 6), 30, outline=(8, 9, 11), width=12)
    return im.resize((512, 118), Image.LANCZOS)

def _rombos(d, W, H):
    """trama de panal en relieve"""
    for r in range(H // 30 + 2):
        for c in range(W // 44 + 2):
            x = c*44 + (r % 2)*22; y = r*30 - 8
            d.polygon([(x - 19, y), (x - 9, y - 12), (x + 9, y - 12), (x + 19, y), (x + 9, y + 12), (x - 9, y + 12)], fill=(5, 6, 7), outline=(92, 97, 106))
            d.line((x - 9, y - 12, x + 9, y - 12), fill=(176, 182, 192), width=3)

def img_parrilla():
    """parrilla alta de SUV: panal grande partido por un ala cromada"""
    W, H = 768, 384; im = Image.new('RGB', (W, H), (16, 17, 20)); d = ImageDraw.Draw(im)
    _rombos(d, W, H)
    d.rectangle((0, 108, W, 138), fill=(150, 156, 166)); d.rectangle((0, 108, W, 117), fill=(236, 240, 246)); d.rectangle((0, 138, W, 150), fill=(4, 4, 5))
    d.rectangle((0, 0, W, 14), fill=(20, 21, 24)); d.rectangle((0, H - 14, W, H), fill=(20, 21, 24))
    return im.resize((512, 256), Image.LANCZOS)

def img_parrilla_lejos():
    """sin la trama fina, que de lejos se vuelve ruido: fondo oscuro, ala cromada ancha y marco; contraste fuerte"""
    im = Image.new('RGB', (256, 128), (12, 13, 16)); d = ImageDraw.Draw(im)
    for y in (46, 74, 100): d.line((14, y, 241, y), fill=(52, 55, 62), width=5)
    d.rectangle((0, 34, 255, 54), fill=(206, 212, 222)); d.rectangle((0, 34, 255, 39), fill=(250, 252, 255)); d.rectangle((0, 54, 255, 59), fill=(6, 6, 7))
    d.rectangle((0, 0, 255, 127), outline=(176, 182, 192), width=9)
    return im

def img_toma():
    W, H = 512, 128; im = Image.new('RGB', (W, H), (24, 25, 28)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((14, 14, W - 15, H - 15), 34, fill=(7, 8, 9), outline=(62, 66, 73), width=5)
    for y in (44, 68, 92): d.line((28, y, W - 29, y), fill=(40, 43, 49), width=8)
    return im

def img_colmillo():
    """toma vertical del paragolpes con luz antiniebla en barra"""
    W, H = 160, 320; im = Image.new('RGB', (W, H), (24, 25, 28)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((12, 10, W - 13, H - 11), 46, fill=(7, 8, 9), outline=(150, 156, 166), width=9)
    for y in (60, 120): d.rounded_rectangle((38, y, W - 39, y + 38), 14, fill=(186, 204, 224)); d.line((48, y + 11, W - 49, y + 11), fill=(252, 254, 255), width=8)
    for y in range(190, 280, 24): d.line((34, y, W - 35, y), fill=(40, 43, 49), width=8)
    return im

def img_plata():
    """placa protectora inferior de aluminio con dos ranuras"""
    W, H = 512, 96; im = Image.new('RGB', (W, H), (176, 181, 188)); d = ImageDraw.Draw(im)
    for y in range(H): c = int(212 - 90 * y / H); d.line((0, y, W, y), fill=(c, c + 4, c + 10))
    for x in (90, 312): d.rounded_rectangle((x, 38, x + 110, 62), 11, fill=(38, 40, 45))
    for x in (30, 256, 482): d.ellipse((x - 9, 41, x + 9, 59), fill=(92, 96, 104), outline=(230, 234, 240), width=3)
    d.rectangle((0, 0, W - 1, H - 1), outline=(60, 63, 70), width=6)
    return im

def img_escape():
    W, H = 256, 128; im = Image.new('RGB', (W, H), (30, 31, 34)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 12, W - 7, H - 13), 38, fill=(214, 218, 224), outline=(96, 100, 108), width=6)
    d.rounded_rectangle((28, 32, W - 29, H - 33), 26, fill=(8, 8, 9), outline=(70, 72, 78), width=7)
    d.line((46, 22, W - 46, 22), fill=(255, 255, 255), width=7)
    return im

def img_piloto():
    """piloto trasero horizontal: dos barras LED apiladas que siguen la luneta. u=0 (izquierda) hacia el costado"""
    W, H = 640, 256; im = Image.new('RGB', (W, H), (46, 3, 7)); d = ImageDraw.Draw(im)
    for y in range(10, H - 10):
        t = y / H; d.line((10, y, W - 11, y), fill=(int(172 - 90 * t), int(12 - 7 * t), int(19 - 10 * t)))
    for pts in ([(626, 62), (90, 62), (58, 90), (58, 150)], [(626, 124), (150, 124), (120, 150), (120, 160)]):
        d.line(pts, fill=(255, 54, 40), width=28, joint='curve'); d.line(pts, fill=(255, 176, 148), width=8, joint='curve')
    d.rounded_rectangle((180, 166, 380, 214), 18, fill=(208, 112, 24)); d.line((200, 178, 360, 178), fill=(252, 196, 96), width=8)
    d.rounded_rectangle((420, 166, 600, 214), 18, fill=(206, 210, 218)); d.line((440, 180, 580, 180), fill=(250, 252, 255), width=10)
    d.line((34, 22, W - 36, 20), fill=(238, 108, 98), width=6)
    d.rounded_rectangle((4, 4, W - 5, H - 5), 40, outline=(20, 2, 4), width=12)
    return im.resize((384, 154), Image.LANCZOS)

def img_barra():
    """barra de luz que une los pilotos"""
    W, H = 512, 48; im = Image.new('RGB', (W, H), (58, 4, 9)); d = ImageDraw.Draw(im)
    d.line((0, 24, W, 24), fill=(214, 30, 28), width=16); d.line((0, 22, W, 22), fill=(255, 118, 96), width=5)
    for x in range(0, W, 16): d.line((x, 6, x, 42), fill=(100, 6, 10), width=2)
    d.rectangle((0, 0, W - 1, H - 1), outline=(20, 2, 4), width=5)
    return im

# formas compartidas con el nivel lejano
_borde = lambda t, a: max(0, abs(2*t - 1) - a)/(1 - a)
FARO = (24, 63, lambda t: .852 + .018*t, lambda t: .947 - .012*max(0, t - .8)*5)
PARRILLA = (-22, 22, lambda t: .625 + .060*_borde(t, .55), lambda t: .935)
TOMA = (-27, 27, lambda t: .458, lambda t: .585 - .040*_borde(t, .6))
COLMILLO = (37, 49, lambda t: .455, lambda t: .735)
PILOTO = (27, 72, lambda t: .975 + .030*max(0, t - .6)/.4, lambda t: 1.155 - .010*t)
BARRA = (-27, 27, lambda t: 1.082, lambda t: 1.138)
Z_PAT_D, Z_PAT_T = .508, .895

def lente_alta(K, piel, img, a0, a1, zinf, zsup, nu=6, nv=3, alto=.018, rug=.07, luz=.18, nombre='piloto', uv=1.3, frente=False, metal=0):
    """como A.lente pero con las filas que hagan falta para que la chapa curva no asome"""
    TU = [0, .05] + [i/nu for i in range(1, nu)] + [.95, 1]; TV = [0, .07] + [i/nv for i in range(1, nv)] + [.93, 1]
    V, F, C = [], [], []; m = len(TU)
    for j, tv in enumerate(TV):
        for i, tu in enumerate(TU):
            borde = i in (0, m - 1) or j in (0, len(TV) - 1)
            z = zinf(tu) + (zsup(tu) - zinf(tu))*tv
            V.append(piel.punta(a0 + (a1 - a0)*tu, z, frente, -.006 if borde else alto))
    for j in range(len(TV) - 1):
        for i in range(m - 1):
            q = [(i, j), (i+1, j), (i+1, j+1), (i, j+1)]
            if not frente: q = q[::-1]
            F.append([b*m + a for a, b in q]); C.append([(TU[a] if frente else 1 - TU[a], TV[b]) for a, b in q])
    L = abs(radians(a1 - a0))*.75; H = abs(zsup(.5) - zinf(.5))
    return K.pieza(V, F, K.lamina(img, rug=rug, luz=luz, metal=metal), nombre=nombre, cartel=C, uvs=[[(u*L, v*H) for u, v in c] for c in C], detalle=1, uv=uv, suave=60)

def puntas(K, piel, M, patente):
    cromo = M['cromo']
    f = lente_alta(K, piel, img_faro(), *FARO, frente=True, nu=6, nv=2, alto=.017, rug=.05, luz=.14, nombre='faro', uv=1.45); K.espejo(f, 'Y')
    lente_alta(K, piel, img_parrilla(), *PARRILLA, frente=True, nu=8, nv=3, alto=.012, rug=.25, luz=0, metal=.35, nombre='parrilla', uv=1.2)
    K.cano(A._borde_lente(piel, *PARRILLA, True, .012, 5), .012, cromo, seg=4, cerrado=True, nombre='marco_parr', detalle=0, uv=.3)
    n = 12; q = [(cos(2*pi*i/n), sin(2*pi*i/n)) for i in range(n)]
    def emblema(x, z, s, r, nombre):
        V = [(x, s*r*c, z + r*v) for c, v in q]; C = [[(.5 + .5*c, .5 + .5*v) for c, v in q]]
        K.pieza(V, [tuple(range(n))], K.lamina(A.img_emblema(), rug=.18, metal=.6), nombre=nombre, cartel=C, uvs=[[(u*.11, v*.11) for u, v in C[0]]], uv=1.6, detalle=1)
        V2 = [(x - s*.020, s*(r + .006)*c, z + (r + .006)*v) for c, v in q] + V
        K.pieza(V2, [(i, (i+1) % n, (i+1) % n + n, i + n) for i in range(n)], cromo, nombre=nombre + '_borde', uvs=[[(i*.027, 0), ((i+1)*.027, 0), ((i+1)*.027, .018), (i*.027, .018)] for i in range(n)], detalle=0, uv=.5)
    emblema(piel.punta(0, .845)[0] + .028, .845, 1, .066, 'emblema')
    emblema(piel.punta(0, 1.016, False)[0] - .016, 1.016, -1, .046, 'emblema_cola')
    lente_alta(K, piel, img_toma(), *TOMA, frente=True, nu=6, nv=2, alto=.008, rug=.45, luz=0, nombre='toma', uv=.6)
    c = lente_alta(K, piel, img_colmillo(), *COLMILLO, frente=True, nu=2, nv=3, alto=.012, rug=.2, luz=.06, nombre='colmillo', uv=1.1); K.espejo(c, 'Y')
    lente_alta(K, piel, img_plata(), -25, 25, lambda t: .388 + .012*_borde(t, .6), lambda t: .452, frente=True, nu=6, nv=1, alto=.022, rug=.3, luz=0, metal=.6, nombre='placa_del', uv=.8)
    pil = lente_alta(K, piel, img_piloto(), *PILOTO, nu=7, nv=3, nombre='piloto'); K.espejo(pil, 'Y')
    lente_alta(K, piel, img_barra(), *BARRA, nu=6, nv=1, alto=.012, nombre='barra_luz', uv=1.0)
    # manija del portón sobre la patente
    _cano(K, [piel.punta(a, .988, False, s_) for a, s_ in ((-13, -.008), (-10, .007), (0, .010), (10, .007), (13, -.008))], .012, M['negro'], 'manija_porton', detalle=0, espejo=False)
    lente_alta(K, piel, img_plata(), -25, 25, lambda t: .565, lambda t: .655 - .02*_borde(t, .7), nu=5, nv=1, alto=.014, rug=.3, luz=0, metal=.6, nombre='placa_tras', uv=.8)
    r = K.cano([piel.punta(a, .715, False, .003) for a in (45, 50, 55, 60)], .013, K.luz(0xa00c14, .08), seg=4, nombre='reflector', detalle=0, uv=.5); K.espejo(r, 'Y')
    for frente, z in ((True, Z_PAT_D), (False, Z_PAT_T)):
        s = 1 if frente else -1; x = piel.punta(0, z, frente)[0]
        xc = x + .0135*s; C = [[(0, 0), (1, 0), (1, 1), (0, 1)]]
        K.pieza([(xc, -.212*s, z - .072), (xc, .212*s, z - .072), (xc, .212*s, z + .072), (xc, -.212*s, z + .072)], [(0, 1, 2, 3)], K.lamina(A.img_patente(patente), rug=.4), nombre='patente', cartel=C, uvs=[[(u*.42, v*.14) for u, v in C[0]]], uv=2.0, detalle=1)
    # dos salidas de escape rectangulares con marco cromado, embutidas en el paragolpes
    e = lente_alta(K, piel, img_escape(), 29, 41, lambda t: .558, lambda t: .632, nu=2, nv=1, alto=.016, rug=.25, luz=0, metal=.6, nombre='escape', uv=1.2); K.espejo(e, 'Y')
A.puntas = puntas

def lejano(K, piel, M, patente):
    """nivel lejano dibujado a mano: la misma piel con pocas secciones; luces, patentes, barras y espejos simples"""
    D = APARTE2; T = Matrix.Translation(-D); Sy = Matrix.Diagonal((1, -1, 1, 1))
    X = [-L2, -2.385, -2.22, -2.00, -XR - R, -XR - R*.85, -XR - R*.70, -XR + R*.70, -XR + R*.85, -XR + R, -.07, .05, .28,
         XR - R, XR - R*.85, XR - R*.70, XR + R*.70, XR + R*.85, XR + R, 2.34, L2]
    IDS = [0, 2, 5, 7, 9, 12, 15]; REP = [1, 3, 5, 7, 10, 13]
    S = [seccion(x) for x in X]; N = len(IDS); n = len(X)
    for x, q in zip(X, S):   # banda negra más ancha alrededor del arco, como las protecciones
        if A.en_arco(x) < R + .01: q[5] = (q[5][0], max(q[5][1], q[2][1] + .125))
    V = [tuple(Vector(A.P(x, *s[i])) + D) for x, s in zip(X, S) for i in IDS]
    caras, zonas = [], []
    for i in range(n - 1):
        for r in range(N - 1):
            a = i*N + r; caras.append((a, a+1, a+N+1, a+N)); zonas.append('zocalo' if r == 1 else _zona(X[i], X[i+1], REP[r]))
    primera_tapa = len(V)
    for i, x, inv in ((n-1, X[-1], False), (0, X[0], True)):
        base = len(V); V += [tuple(Vector(A.P(x, S[i][k][0]*(1 - j), S[i][k][1])) + D) for k in IDS[1:] for j in (0, 1)]
        for r in range(N - 2):
            a = base + r*2; q = (a, a+2, a+3, a+1)
            caras.append(q[::-1] if inv else q); zonas.append('zocalo' if r == 0 else 'pintura')
    mats = {k: desplazado(K, M[k], D) for k in ('pintura', 'vidrio', 'negro', 'zocalo', 'bajo')}
    K.M[mats['vidrio']]['d']['tinte'] = K.M[M['pintura']]['d']['tinte']
    o = _malla(K, 'lejos', mats, V, caras, zonas, primera_tapa, suave=50, uv=.8, detalle=LEJANO)
    K.P[o.name]['cop'] = Lugares([T, Sy @ T])
    def lamina(img, a0, a1, zi, zs, frente, nombre, sale=.03, doble=True, uvk=.34, **kw):
        TT = (0, .5, 1) if doble is False else (0, .33, .67, 1); m = len(TT)
        VV = (0, 1)
        V = [tuple(Vector(piel.punta(a0 + (a1 - a0)*t, zi(t) + (zs(t) - zi(t))*v, frente, sale)) + D) for v in VV for t in TT]
        F = [(i, i+1, m + i+1, m + i) for i in range(m - 1)]; uv = [(t, v) for v in VV for t in TT]
        if not frente: F = [f[::-1] for f in F]; uv = [(1 - t, v) for t, v in uv]
        C = [[uv[i] for i in f] for f in F]
        o = K.pieza(V, F, K.lamina(img, **kw), nombre=nombre, cartel=C, uvs=[[(u*.5, v*.14) for u, v in c] for c in C], uv=uvk, detalle=LEJANO, suave=60)
        K.P[o.name]['cop'] = Lugares([T, Sy @ T] if doble else [T])
    lamina(img_faro(), *FARO, True, 'faro_l', sale=.035, rug=.05, luz=.14)
    lamina(img_piloto(), *PILOTO, False, 'piloto_l', sale=.045, rug=.07, luz=.18)
    lamina(img_parrilla_lejos(), *PARRILLA, True, 'parrilla_l', doble=False, rug=.25, metal=.35, uvk=1.0)
    for frente, z in ((True, Z_PAT_D), (False, Z_PAT_T)):
        s = 1 if frente else -1; xc = piel.punta(0, z, frente)[0] + .05*s; C = [[(0, 0), (1, 0), (1, 1), (0, 1)]]
        o = K.pieza([tuple(Vector(q) + D) for q in ((xc, -.21*s, z - .07), (xc, .21*s, z - .07), (xc, .21*s, z + .07), (xc, -.21*s, z + .07))], [(0, 1, 2, 3)], K.lamina(A.img_patente(patente), rug=.4), nombre='patente_l', cartel=C, uvs=[[(u*.4, v*.13) for u, v in C[0]]], uv=.45, detalle=LEJANO)
        K.P[o.name]['cop'] = Lugares([T])
    # barra de techo (tira en L invertida) y espejo (bloque)
    def bloque(pts, F, mat, nombre):
        o = K.pieza([tuple(Vector(q) + D) for q in pts], F, mat, nombre=nombre, uvs=[[(pts[i][0] + pts[i][1], pts[i][2]) for i in f] for f in F], uv=.3, detalle=LEJANO, suave=40)
        K.P[o.name]['cop'] = Lugares([T, Sy @ T])
    plata = desplazado(K, M['cromo'], D)
    xs = [(.22, piel.arriba(.22, .61)[2]), (-.20, 1.755), (-1.70, 1.752), (-2.04, piel.arriba(-2.04, .61)[2])]
    pts = [(x, y, z + dz) for x, z in xs for y, dz in ((.585, -.025), (.605, .004), (.635, -.025))]
    bloque(pts, [(i*3 + j + 1, i*3 + j, i*3 + 3 + j, i*3 + 3 + j + 1) for i in range(3) for j in range(2)], plata, 'barra_l')
    x0, x1, y0, y1, z0, z1 = MX - .055, MX + .055, .85, .99, MZ - .05, MZ + .07
    pts = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    bloque(pts, [(4, 6, 7, 5), (1, 5, 7, 3), (0, 2, 6, 4)], mats['pintura'], 'espejo_l')
A.lejano = lejano

# ---------- ruedas: rayos con más texeles y rueda lejana sin tapa interior ----------
def ruedas(K):
    XR_, YR_, ZR_ = A.XR, A.YR, A.ZR; RL_ = A.RL; R_ = A.R if hasattr(A, 'R') else .34
    bi = A.img_llanta(); ruta = os.path.join(K.out, 'llanta.png'); bi.save(ruta); im = bpy.data.images.load(ruta)
    def rueda(N):
        x, y, z = N.xyz(N.pos()); dx = N.mat('SUBTRACT', x, XR_); dz = N.mat('SUBTRACT', z, ZR_)
        r = N.mat('SQRT', N.mat('ADD', N.mat('MULTIPLY', dx, dx), N.mat('MULTIPLY', dz, dz)))
        uvw = N.vec(N.mat('ADD', N.mat('DIVIDE', dx, 2*RL_), .5), N.mat('ADD', N.mat('DIVIDE', dz, 2*RL_), .5), 0.0)
        cara = N.imagen(im, uvw, 'EXTEND')[0]
        es_llanta = N.mat('MULTIPLY', N.rango(r, .2325, .2355, 1, 0), N.rango(y, YR_, YR_ + .02))
        goma = N.mezcla(N.rango(N.ruido(14, 3), .35, .7, 0, .3), lin(0x1b1c1e), lin(0x2a2b2e))
        def aro(rc, a): return N.rango(N.mat('ABSOLUTE', N.mat('SUBTRACT', r, rc)), a * .5, a, 1, 0)
        banda = N.mat('MULTIPLY', aro(.283, .017), N.rango(y, YR_ + .05, YR_ + .06))
        goma = N.mezcla(N.mat('MULTIPLY', banda, .5), goma, lin(0x3a3b3f))
        hend = N.mat('MAXIMUM', aro(.262, .006), aro(.308, .006), lim=True); goma = N.mezcla(N.mat('MULTIPLY', hend, N.rango(y, YR_ + .05, YR_ + .06)), goma, (.002, .002, .002))
        col = N.mezcla(es_llanta, goma, cara)
        surco = N.mat('MULTIPLY', N.rango(N.mat('ABSOLUTE', N.mat('SINE', N.mat('MULTIPLY', N.mat('SUBTRACT', y, YR_), 105.0))), .0, .28, 1, 0), N.rango(r, .334, .338))
        col = N.mezcla(surco, col, (.002, .002, .002))
        rel = N.mat('SUBTRACT', N.mat('ADD', 1.0, N.mat('MULTIPLY', banda, .5)), N.mat('ADD', surco, hend))
        return dict(color=col, rug=N.rango(es_llanta, 0, 1, .82, .3), metal=N.mat('MULTIPLY', es_llanta, .55), relieve=rel, prof=.006)
    goma = K.material('rueda', rueda); base = []
    def t(perfil, mat, seg, nombre, det=A.CERCA, uv=1.0, sv=50):
        o = K.torno(perfil, (XR_, YR_, ZR_), mat, seg, rot=(-90, 0, 0), nombre=nombre, detalle=det, uv=uv, suave=sv); base.append(o); return o
    t([(.25,-.095),(R_,-.064),(R_,.064),(.322,.106),(.239,.096),(.226,.108),(.212,.101),(.204,.048),(0,.048)], goma, 28, 'rueda', sv=75, uv=.9)
    llanta = K.material('llanta', lambda N: dict(color=lin(0xe6e8ec), rug=.26, metal=.6))
    def cubo(N):
        x, y, z = N.xyz(N.pos()); dx = N.mat('SUBTRACT', x, XR_); dz = N.mat('SUBTRACT', z, ZR_)
        r = N.mat('SQRT', N.mat('ADD', N.mat('MULTIPLY', dx, dx), N.mat('MULTIPLY', dz, dz)))
        ang = N.mat('ARCTAN2', dx, dz); paso = 2*pi/5
        k = N.mat('SUBTRACT', N.mat('FRACT', N.mat('ADD', N.mat('DIVIDE', ang, paso), .0)), .5)
        u = N.mat('MULTIPLY', N.mat('MULTIPLY', k, paso), .046); v = N.mat('SUBTRACT', r, .046)
        d = N.mat('SQRT', N.mat('ADD', N.mat('MULTIPLY', u, u), N.mat('MULTIPLY', v, v)))
        tuerca = N.rango(d, .009, .012, 1, 0); tapa = N.rango(r, .024, .027, 1, 0); filete = N.rango(N.mat('ABSOLUTE', N.mat('SUBTRACT', r, .0245)), .002, .004, 1, 0)
        col = N.mezcla(tuerca, lin(0xd9dce1), lin(0x26282c)); col = N.mezcla(tapa, col, lin(0x1d2a48)); col = N.mezcla(filete, col, lin(0xf2f4f6))
        return dict(color=col, rug=.24, metal=.6)
    t([(.070,.046),(.062,.095),(.028,.101),(.0,.104)], K.material('cubo', cubo), 12, 'cubo', uv=1.2)
    for o in base: K.P[o.name]['cop'] += A._copias_rueda()[1:]
    def pol(rr, a, y): return (XR_ + rr*cos(a), y, ZR_ + rr*sin(a))
    a = pi/2 + 2*pi*2/5
    q = [(.048, a + .62), (.213, a + .345), (.213, a + .07), (.058, a + .05)]; m = sum(b for _, b in q)/4
    V = [pol(rr, b, YR_ + .046) for rr, b in q] + [pol(rr, m + (b - m)*.66, YR_ + (.094 if rr < .1 else .086)) for rr, b in q]
    F = [(4, 5, 6, 7)] + [(i, (i+1) % 4, (i+1) % 4 + 4, i + 4) for i in range(4)]
    c3 = sum((Vector(v) for v in V), Vector()) / 8
    for ic, f in enumerate(F):
        p0, p1, p2 = (Vector(V[i]) for i in f[:3]); cf = sum((Vector(V[i]) for i in f), Vector()) / 4
        if (p1 - p0).cross(p2 - p0).dot(cf - c3) < 0: F[ic] = f[::-1]
    plano = lambda i: Vector((V[i][0], V[i][2]))
    U = []
    for f in F:
        if set(f) == {4, 5, 6, 7}: U.append([tuple(plano(i)) for i in f]); continue
        arr = [i for i in f if i >= 4]; u_ = (plano(arr[1]) - plano(arr[0])).normalized(); nv = Vector((-u_.y, u_.x))
        if nv.dot(plano(arr[0]) - sum((plano(i) for i in (4, 5, 6, 7)), Vector((0, 0)))/4) < 0: nv = -nv
        U.append([tuple(plano(i)) if i >= 4 else tuple(plano(i + 4) + nv*.042) for i in f])
    o = K.pieza(V, F, llanta, nombre='rayo', uvs=U, detalle=A.CERCA, uv=RAYO_UV, suave=25)
    C = Matrix.Translation((XR_, 0, ZR_)); Ci = C.inverted()
    Mx = C @ Matrix.Rotation(-(a - pi/2), 4, 'Y') @ Matrix.Diagonal((-1, 1, 1, 1)) @ Matrix.Rotation(a - pi/2, 4, 'Y') @ Ci
    cinco = [C @ Matrix.Rotation(2*pi*k/5, 4, 'Y') @ Ci @ S for k in range(5) for S in (Matrix.Identity(4), Mx)]
    K.P[o.name]['cop'] += [W @ G for W in A._copias_rueda() for G in cinco][1:]
    for D, det, seg, perfil, uv, nom in (
            (A.APARTE1, A.MEDIO, 16, [(.27,-.10),(R_,-.064),(R_,.064),(.318,.108),(.234,.100),(0,.086)], .5, 'rueda_media'),
            (A.APARTE2, A.LEJANO, RUEDA_LEJOS_SEG, [(R_,-.085),(R_,.082),(.245,.108),(0,.09)], .34, 'rueda_lejana')):
        o = K.torno(perfil, Vector((XR_, YR_, ZR_)) + D, desplazado(K, goma, D), seg, rot=(-90, 0, 0), nombre=nom, detalle=det, uv=uv, suave=50)
        if nom == 'rueda_lejana': quitar_tapa(o)
        K.P[o.name]['cop'] = Lugares(W @ Matrix.Translation(-D) for W in A._copias_rueda())
A.ruedas = ruedas
RAYO_UV = 1.9; RUEDA_LEJOS_SEG = 10

def quitar_tapa(o):
    """borra la tapa interior (mira a -Y, pegada al pasarrueda)"""
    import bmesh
    bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
    mal = [f for f in bm.faces if f.normal.y < -.98 and len(f.verts) >= 3]
    bmesh.ops.delete(bm, geom=mal, context='FACES'); bm.to_mesh(o.data); bm.free()

def modelo(K):
    r = A.auto(K, patente='AF 915 QT')
    A.giros(K, r['piel'], FARO, PILOTO, ((.72, .90), (.24, .51)), ((.41, .72), (.16, .35)), .017, .018)
    K.vista('frente34', (5.6, -4.0, 2.1), (.25, 0, .80), 34)
    K.vista('cola34', (-5.6, -3.8, 2.2), (-.3, 0, .85), 34)
    K.vista('perfil', (0, -11.2, 1.1), (0, 0, .88), 27)
    K.vista('rueda', (2.3, -2.9, 1.0), (1.2, -.8, .65), 34)
