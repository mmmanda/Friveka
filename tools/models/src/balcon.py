# Balcón francés: losa de hormigón moldurada (media losa reflejada), baranda de hierro de barrotes cuadrados con
# planchuelas, pasamanos plano y nudos forjados, dos jardineras de barro con malvones.
# La cara de atrás (y = +.275) va contra la fachada. Nivel lejano dibujado aparte (tiras planas).
from kit import *
from PIL import Image, ImageDraw, ImageFilter

XL, YF, YW = 1.78, -.275, .275       # medio ancho, frente y pared
XB, YB = 1.740, -.235                # eje de la baranda (costados y frente)
ZL, ZT = .120, .750                  # cara de arriba de la losa, tope del pasamanos
XM = .580                            # parantes intermedios
ZI, ZF, ZP = .171, .665, .737        # planchuela de abajo, planchuela del friso, cara de abajo del pasamanos

class Niveles(tuple):
    """detalle= con la lista exacta de niveles en que se ve la pieza"""
    def __ge__(s, n): return n in s
CERCA, CM, LEJOS = Niveles((0,)), Niveles((0, 1)), Niveles((2,))
class Lugares(list):
    """lugares donde se exporta una pieza, reemplazando a la original (para hornear el nivel lejano apartado)"""
    def __iter__(s): return iter(())
    def __radd__(s, otra): return [s[i] for i in range(len(s))]
def T(x, y=0, z=0): return Matrix.Translation((x, y, z))
def Rz(g): return Matrix.Rotation(radians(g), 4, 'Z')
S = Matrix.Diagonal((-1, 1, 1, 1))

def cara(V, F, U, pts, uvs, hacia):
    """agrega un polígono orientado para que su normal apunte hacia 'hacia'"""
    a, b, c = (Vector(p) for p in pts[:3]); n = (b - a).cross(c - a)
    if n.length < 1e-10 and len(pts) > 3: n = (c - a).cross(Vector(pts[3]) - a)
    i0 = len(V); V += [tuple(p) for p in pts]; o = list(range(len(pts)))
    if n.dot(Vector(hacia)) < 0: o.reverse()
    F.append([i0 + i for i in o]); U.append([uvs[i] for i in o])

def malla(K, V, F, U, mat, nombre, **kw):
    """pieza con vértices soldados (para que el sombreado suave funcione)"""
    mapa, W, G = {}, [], []
    for f in F:
        g = []
        for i in f:
            q = tuple(round(c, 5) for c in V[i])
            if q not in mapa: mapa[q] = len(W); W.append(V[i])
            g.append(mapa[q])
        G.append(g)
    return K.pieza(W, G, mat, uvs=U, nombre=nombre, **kw)

def recorrido(xs, yf, entero=False):
    """estaciones de un barrido en U: (función (o, z) -> punto, dirección de afuera del tramo, eje de la textura)"""
    E = [lambda o, z: (-xs - o, YW, z), lambda o, z: (-xs - o, yf - o, z)]
    if entero: E += [lambda o, z: (xs + o, yf - o, z), lambda o, z: (xs + o, YW, z)]; D = [((-1, 0), 1), ((0, -1), 0), ((1, 0), 1)]
    else: E += [lambda o, z: (0, yf - o, z)]; D = [((-1, 0), 1), ((0, -1), 0)]
    return E, D

def barrido(K, perfil, xs, yf, mat, nombre, aristas=None, entero=False, **kw):
    """perfil cerrado o abierto [(o hacia afuera, z)] antihorario, barrido en U con ingletes. aristas: qué tramos del perfil"""
    E, D = recorrido(xs, yf, entero); V, F, U = [], [], []; n = len(perfil); L = [0]
    for i in range(n): L.append(L[-1] + hypot(perfil[(i + 1) % n][0] - perfil[i][0], perfil[(i + 1) % n][1] - perfil[i][1]))
    for i in (aristas if aristas is not None else range(n - 1)):
        a, b = perfil[i], perfil[(i + 1) % n]; no, nz = b[1] - a[1], -(b[0] - a[0])
        for j, ((dx, dy), eje) in enumerate(D):
            pts = [E[j](*a), E[j](*b), E[j + 1](*b), E[j + 1](*a)]
            cara(V, F, U, pts, [(p[eje] + j * 9, v) for p, v in zip(pts, (L[i], L[i + 1], L[i + 1], L[i]))], (dx * no, dy * no, nz))
    return malla(K, V, F, U, mat, nombre, **kw)

def repetir(K, o, lugares):
    """la pieza (armada en el origen) se hornea en lugares[0] y comparte textura en el resto"""
    M0 = lugares[0]; o.matrix_world = M0; K.P[o.name]['cop'] = [M @ M0.inverted() for M in lugares[1:]]; return o

_apartados = [0]
def aparte(K, o, lugares=None):
    """pieza del nivel lejano: se hornea sola, muy arriba, y se exporta en sus lugares"""
    _apartados[0] += 1; D = T(0, 0, 2 + 1.6 * _apartados[0]); o.matrix_world = D @ o.matrix_world
    K.P[o.name]['cop'] = Lugares([M @ D.inverted() for M in (lugares or [Matrix.Identity(4)])]); return o

def lamina_tira(K, pts, mat, hacia, nombre, **kw):
    V, F, U = [], [], []; a = Vector(pts[0]); ex = (Vector(pts[1]) - a).normalized(); ey = (Vector(pts[3]) - a).normalized()
    cara(V, F, U, pts, [((Vector(p) - a).dot(ex), (Vector(p) - a).dot(ey)) for p in pts], hacia)
    return malla(K, V, F, U, mat, nombre, **kw)

def modelo(K):
    _apartados[0] = 0
    hierro = K.pintura(0x2f3338, brillo=.40, desgaste=.8, grano=.4)
    barro = K.material('barro', lambda N: (lambda m, f: dict(
        color=N.mezcla(N.rango(N.ruido(5, 4, .6), .42, .68, 0, .55), N.mezcla(N.rango(m, .3, .7), lin(0xa9542f), lin(0xbd6b42)), lin(0xd59a78)),
        rug=N.rango(f, .3, .7, .74, .9), relieve=f, prof=.0012))(N.ruido(11, 4, .65), N.ruido(70, 3, .6)))
    suelo = K.tierra(0x46311f)

    def hormigon(N):
        a = lin(0xb6b2a9); p = N.xyz(N.pos()); m = N.ruido(3.2, 5, .62, vec=N.pos()); f = N.ruido(48, 3, .65); por = N.celdas(75)
        col = N.mezcla(N.rango(m, .32, .7), mezcla(a, (0, 0, 0), .17), mezcla(a, (1, .97, .9), .16))
        col = N.mezcla(N.rango(por, .0, .22, .45, 0), col, mezcla(a, (0, 0, 0), .5))
        col = N.mezcla(N.rango(f, .45, .7, 0, .18), col, mezcla(a, (0, 0, 0), .35))
        # chorreaduras muy suaves que bajan desde el borde de arriba del frente
        chorro = N.ruido(1, 4, .6, vec=N.vec(N.mat('MULTIPLY', N.mat('ADD', p[0], p[1]), 22), 0, N.mat('MULTIPLY', p[2], 3)))
        col = N.mezcla(N.mat('MULTIPLY', N.rango(chorro, .52, .72, 0, .42), N.rango(p[2], .060, .112)), col, mezcla(a, (.1, .09, .07), .5))
        col = N.mezcla(N.mat('MULTIPLY', N.borde(.006), .4), col, mezcla(a, (1, 1, 1), .35))
        # gotero: canaleta oscura en la cara de abajo, paralela al frente y a los costados
        dy = N.mat('SUBTRACT', p[1], YF); dx = N.mat('SUBTRACT', XL, N.mat('ABSOLUTE', p[0])); d = N.mat('MINIMUM', dx, dy)
        g = N.mat('MULTIPLY', N.rango(N.mat('ABSOLUTE', N.mat('SUBTRACT', d, .083)), .007, .013, 1, 0), N.rango(p[2], .001, .003, 1, 0))
        col = N.mezcla(N.mat('MULTIPLY', g, .8), col, mezcla(a, (0, 0, 0), .65))
        # dos desagües redondos con su aureola de humedad
        rd = N.mat('SQRT', N.mat('ADD', N.mat('POWER', N.mat('SUBTRACT', N.mat('ABSOLUTE', p[0]), 1.45), 2), N.mat('POWER', N.mat('SUBTRACT', p[1], YF + .16), 2))); abajo = N.rango(p[2], .001, .003, 1, 0)
        col = N.mezcla(N.mat('MULTIPLY', N.rango(rd, .035, .13, .4, 0), abajo), col, mezcla(a, (.12, .1, .07), .55))
        col = N.mezcla(N.mat('MULTIPLY', N.rango(rd, .030, .036, 1, 0), abajo), col, mezcla(a, (1, 1, 1), .3))
        col = N.mezcla(N.mat('MULTIPLY', N.rango(rd, .019, .025, 1, 0), abajo), col, (.012, .012, .012))
        return dict(color=col, rug=.88, relieve=N.mat('ADD', N.mat('ADD', f, N.rango(por, 0, .2, -.6, 0)), N.mat('MULTIPLY', g, -3)), prof=.0022)
    losa = K.material('losa', hormigon)

    # ================= LOSA (media, reflejada) =================
    PL = [(-.048, 0), (-.043, .011), (-.031, .016), (-.019, .034), (-.012, .048), (-.012, .056), (0, .061), (0, .110), (-.004, .1175), (-.012, ZL)]
    K.espejo(barrido(K, PL, XL, YF, losa, 'moldura', suave=50, detalle=CM, uv=1.4))
    for z, d, nz, nom, dens in ((ZL, .012, 1, 'losa_arriba', .42), (0, .048, -1, 'losa_abajo', .85)):
        pts = [(-XL + d, YW, z), (-XL + d, YF + d, z), (0, YF + d, z), (0, YW, z)]
        K.espejo(lamina_tira(K, pts, losa, (0, 0, nz), nom, detalle=CM, uv=dens, suave=30))

    # ================= PASAMANOS Y PLANCHUELAS =================
    def seccion(hw, z0, z1): return [(-hw, z0), (hw, z0), (hw, z1), (-hw, z1)]        # aristas: 0 abajo, 1 frente, 2 arriba, 3 atrás
    PM = [(-.022, ZP), (.022, ZP), (.025, ZP + .003), (.025, ZT - .003), (.022, ZT), (-.022, ZT), (-.025, ZT - .003), (-.025, ZP + .003)]
    def tira_u(perfil, aristas, nom, det, dens): K.espejo(barrido(K, perfil, XB, YB, hierro, nom, aristas=aristas, detalle=det, uv=dens * .55, suave=50))
    tira_u(PM, (0, 2, 4), 'pasamanos', CM, 1.0); tira_u(PM, (1, 3, 5, 6, 7), 'pasamanos_cantos', CERCA, .8)
    P2 = seccion(.010, ZF - .0055, ZF + .0055); tira_u(P2, (1,), 'friso', CM, .7); tira_u(P2, (0, 2, 3), 'friso_resto', CERCA, .5)
    P3 = seccion(.014, ZI - .006, ZI + .006); tira_u(P3, (1,), 'zocalo', CM, .7); tira_u(P3, (0, 2, 3), 'zocalo_resto', CERCA, .5)
    # rosetas de amure contra la pared
    ro = K.caja((.066, .008, .028), (0, 0, 0), hierro, r=0, nombre='amure', detalle=CERCA, uv=.6)
    repetir(K, ro, [T(sx * XB, YW - .004, ZP - .004) for sx in (-1, 1)])

    # ================= PARANTES Y BARROTES =================
    def prisma(w, z0, z1, caras, nom, det, lugares, dens=.55):
        """caras de un prisma cuadrado parado: 'f' frente (-Y), 'd' derecha, 'i' izquierda, 'a' atrás"""
        h = w / 2; V, F, U = [], [], []
        Q = dict(f=((-h, -h), (h, -h), (0, -1, 0)), d=((h, -h), (h, h), (1, 0, 0)), a=((h, h), (-h, h), (0, 1, 0)), i=((-h, h), (-h, -h), (-1, 0, 0)))
        for k, c in enumerate(caras):
            p, q, n = Q[c]; pts = [(*p, z0), (*q, z0), (*q, z1), (*p, z1)]
            cara(V, F, U, pts, [(k * .1, 0), (k * .1 + w, 0), (k * .1 + w, z1 - z0), (k * .1, z1 - z0)], n)
        return repetir(K, malla(K, V, F, U, hierro, nom, detalle=det, uv=dens, suave=30), lugares)
    # parantes del frente (esquinas e intermedios)
    PF = [T(x, YB, 0) for x in (-XM, XM, -XB, XB)]
    prisma(.028, ZL, ZP, 'f', 'parante_f', CM, PF)
    prisma(.028, ZL, ZP, 'di', 'parante_lados', CERCA, [T(x, YB, 0) for x in (-XM, XM)])
    prisma(.028, ZL, ZP, 'i', 'parante_esq', CM, [T(-XB, YB, 0), T(XB, YB, 0) @ S])
    prisma(.028, ZL, ZP, 'a', 'parante_esq_atras', CERCA, [T(sx * XB, YB, 0) for sx in (-1, 1)], .4)
    # parantes contra la pared (planchuela)
    PW_ = [T(-XB, YW - .014, 0), T(XB, YW - .014, 0) @ S]
    prisma(.028, ZL, ZP, 'fi', 'parante_pared', CM, PW_)
    prisma(.028, ZL, ZP, 'd', 'parante_pared_resto', CERCA, PW_, .4)
    # barrotes del frente: 9 por paño
    paso = 2 * XM / 10
    xs_bar = [c + (k - 5) * paso for c in (0, -2 * XM, 2 * XM) for k in range(1, 10)]
    zb0, zb1 = ZI + .004, ZP + .001
    prisma(.014, zb0, zb1, 'f', 'barrote_f', CM, [T(x, YB, 0) for x in xs_bar])
    prisma(.014, zb0, zb1, 'di', 'barrote_lados', CERCA, [T(x, YB, 0) for x in xs_bar])
    # barrotes de los costados: 4 por lado
    ys_bar = [YB + (YW - .014 - YB) * k / 5 for k in (2, 1, 3, 4)]
    def lado(ys): return [T(-XB, y, 0) for y in ys] + [T(XB, y, 0) @ S for y in ys]      # reflejados: 'i' queda siempre afuera
    prisma(.014, zb0, zb1, 'fi', 'barrote_c', CM, lado(ys_bar[:2]), .45)                  # de media distancia: dos por lado
    prisma(.014, zb0, zb1, 'da', 'barrote_c_resto', CERCA, lado(ys_bar[:2]), .4)
    prisma(.014, zb0, zb1, 'fdai', 'barrote_c2', CERCA, lado(ys_bar[2:]), .4)
    # nudos forjados: en el 3.º y el 7.º barrote de cada paño
    V, F, U = [], [], []; rn, hn = .025, .056; q = [(rn, 0, 0), (0, rn, 0), (-rn, 0, 0), (0, -rn, 0)]
    for k in range(4):
        a, b = q[k], q[(k + 1) % 4]; n = (a[0] + b[0], a[1] + b[1], 0)
        for s in (1, -1): cara(V, F, U, [a, b, (0, 0, s * hn)], [(k * .03, s * .002), (k * .03 + .027, s * .002), (k * .03 + .013, s * .048)], (n[0], n[1], s * .02))
    nudo = malla(K, V, F, U, hierro, 'nudo', detalle=CERCA, uv=1.1, suave=35)
    repetir(K, nudo, [T(c + d * paso, YB, .425) for c in (0, -2 * XM, 2 * XM) for d in (-2, 2)])
    # chapas de base de los parantes (horneadas en la losa)
    for x, y in [(x, YB) for x in (-XB, -XM, XM, XB)] + [(x, YW - .03) for x in (-XB, XB)]:
        K.solo_relieve(K.caja((.066, .056, .004), (x, y, ZL + .001), hierro, r=0, nombre='chapa_base'))

    # ================= JARDINERAS =================
    XJ, YJ = 1.16, -.085            # centro de cada jardinera
    LJ, AJ, ZR = .80, .180, .292
    def octo(w, d, c, z): return [(sx, sy, z) for sx, sy in ((w / 2 - c, -d / 2), (w / 2, -d / 2 + c), (w / 2, d / 2 - c), (w / 2 - c, d / 2), (-w / 2 + c, d / 2), (-w / 2, d / 2 - c), (-w / 2, -d / 2 + c), (-w / 2 + c, -d / 2))]
    def anillos(A, nom, det, dens):
        V, F, U = [], [], []
        for i in range(len(A) - 1):
            u = 0
            for k in range(8):
                l = (k + 1) % 8; pts = [A[i][k], A[i][l], A[i + 1][l], A[i + 1][k]]; largo = (Vector(A[i][l]) - Vector(A[i][k])).length
                m = sum((Vector(p) for p in pts), Vector()) / 4; arriba = abs(A[i][k][2] - A[i + 1][k][2]) < 1e-4
                hacia = (0, 0, 1) if arriba else (m.x, m.y * 4, -.01)
                v0, v1 = i * .2, i * .2 + (Vector(A[i + 1][k]) - Vector(A[i][k])).length
                cara(V, F, U, pts, [(u, v0), (u + largo, v0), (u + largo, v1), (u, v1)], hacia); u += largo
        return malla(K, V, F, U, barro, nom, detalle=det, uv=dens, suave=50)
    PJ = [T(-XJ, YJ, 0), T(XJ, YJ, 0) @ Rz(180)]
    cuerpo = [octo(LJ - .055, AJ - .048, .022, ZL), octo(LJ - .016, AJ - .014, .028, ZR - .034)]
    labio = [cuerpo[1], octo(LJ, AJ, .030, ZR - .030), octo(LJ - .003, AJ - .003, .030, ZR)]
    repetir(K, anillos(cuerpo, 'jardinera', CM, 1.0), PJ)
    repetir(K, anillos(labio[:2], 'jardinera_escalon', CERCA, .6), PJ)
    repetir(K, anillos(labio[1:], 'jardinera_labio', CM, 1.0), PJ)
    repetir(K, anillos([labio[-1], octo(LJ - .034, AJ - .034, .022, ZR)], 'jardinera_boca', CERCA, .8), PJ)
    V, F, U = [], [], []; t = octo(LJ - .034, AJ - .034, .022, ZR - .008); cara(V, F, U, t, [(p[0], p[1]) for p in t], (0, 0, 1))
    repetir(K, malla(K, V, F, U, suelo, 'tierra', detalle=CERCA, uv=.4), PJ)

    # ================= MALVONES =================
    # hojas de malvón pintadas: redondas, de borde ondulado, con su anillo oscuro y nervaduras, unas sobre otras
    lm = Image.new('RGB', (256, 256), (58, 104, 42)); d = ImageDraw.Draw(lm); az = random.Random(3)
    def redonda(x, y, rr, g, col):
        pts = [(x + rr * (1 + .07 * cos(9 * a)) * cos(a), y + rr * (1 + .07 * cos(9 * a)) * sin(a) * .9) for a in (2 * pi * k / 36 for k in range(36)) ]
        d.polygon([(px + 1, py + 2) for px, py in pts], fill=(52, 94, 38)); d.polygon(pts, fill=col, outline=tuple(min(255, c + 34) for c in col))
        for k in range(5): a = g + (k - 2) * .75 - pi / 2; d.line([(x, y + rr * .25), (x + rr * .72 * cos(a), y + rr * .72 * sin(a))], fill=tuple(min(255, c + 16) for c in col), width=2)
    for capa, (n, base_) in enumerate(((110, (70, 122, 48)), (90, (84, 138, 52)), (64, (102, 156, 60)))):
        for i in range(n):
            j = az.randint(-14, 14); redonda(az.uniform(0, 256), az.uniform(0, 256), az.uniform(14, 21), az.uniform(-.8, .8), (base_[0] + j, base_[1] + j, base_[2] + j // 2))
    mata = K.lamina(lm.filter(ImageFilter.GaussianBlur(.6)), rug=.74)
    hoja = K.hoja(0x579a3c, 0x8cc04c)
    im = Image.new('RGB', (128, 128), (150, 26, 22)); d = ImageDraw.Draw(im); az = random.Random(7)
    puestos = [(64 + rr * cos(a), 64 + rr * sin(a)) for rr, n, a0 in ((44, 7, 0), (0, 1, 0)) for a in (a0 + 2 * pi * k / n for k in range(n))]
    for x, y in puestos:
        g = az.random() * 6.3; col = az.choice(((222, 42, 34), (236, 66, 48), (244, 98, 74), (204, 30, 30)))
        d.ellipse((x - 25, y - 25, x + 25, y + 25), fill=(92, 10, 14))
        for k in range(5):
            a = g + 2 * pi * k / 5; cx, cy = x + 12 * cos(a), y + 12 * sin(a); d.ellipse((cx - 11, cy - 11, cx + 11, cy + 11), fill=col)
        d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(252, 196, 130))
    flor = K.lamina(im.filter(ImageFilter.GaussianBlur(.7)), rug=.62)
    rng = K.rng
    # masa de hojas: tres matas redondeadas de distinta altura, que se encajan (cada una con su propio centro de luz)
    brotes = []
    PP = [T(-XJ, YJ, 0), T(XJ, YJ, 0) @ S]                          # la otra es la reflejada: flores siempre a la calle
    for q, (cx, ax, ay, h, fase) in enumerate(((-.212, .182, .100, .150, .3), (.035, .162, .092, .116, .9), (.236, .165, .104, .168, .1))):
        V, F, U = [], [], []; c = Vector((cx, 0, ZR - .02))
        def tri(pts, v):
            cara(V, F, U, pts, [(p.x + p.y * .9, p.z + p.y * .8 + v) for p in pts], sum(pts, Vector()) / len(pts) - c)
        def anillo(n, kx, z, f): return [Vector((cx + ax * kx * cos(2 * pi * (k + f) / n) * rng.uniform(.9, 1.1), ay * kx * sin(2 * pi * (k + f) / n) * rng.uniform(.92, 1.08), z + rng.uniform(-.012, .012))) for k in range(n)]
        A = anillo(4, .84, ZR - .012, fase); B = anillo(6, 1.0, ZR + h * .60, fase + .5)
        for k in range(6): B[k] = Vector((cx + (B[k].x - cx) * (1.07, .94)[k % 2], B[k].y * (1.05, .95)[k % 2], B[k].z + (.012, -.010)[k % 2])); top = Vector((cx + rng.uniform(-.035, .035), rng.uniform(-.02, .02), ZR + h))
        i = j = 0                                                   # cose el anillo de 4 con el de 7 avanzando por ángulo
        while i < 4 or j < 6:
            if j < 6 and (i >= 4 or (j + 1 + fase + .5) / 6 <= (i + 1 + fase) / 4): tri([A[i % 4], B[(j + 1) % 6], B[j % 6]], 0); j += 1
            else: tri([A[i % 4], A[(i + 1) % 4], B[j % 6]], 0); i += 1
        for k in range(6): tri([B[k], B[(k + 1) % 6], top], 0)
        orden = sorted(range(6), key=lambda k: B[k].y)              # las puntas más a la calle primero
        brotes += [(B[k], c) for k in orden[:4]] + [(top - Vector((0, 0, .012)), c)] + [(B[orden[4]], c)]
        W, G, mapa = [], [], {}
        for f in F:
            g_ = []
            for i in f:
                t = tuple(round(v_, 5) for v_ in V[i])
                if t not in mapa: mapa[t] = len(W); W.append(V[i])
                g_.append(mapa[t])
            G.append(g_)
        def plano_de(f):                                             # proyección por el eje dominante: hojas sin estirar
            a, b, d_ = (Vector(V[i]) for i in f[:3]); n = (b - a).cross(d_ - a); k = max(range(3), key=lambda j: abs(n[j])); i0, i1 = ((1, 2), (0, 2), (0, 1))[k]
            return [(.5 + (V[i][i0] - (cx, 0, ZR)[i0]) / .66 + k * .13, .5 + (V[i][i1] - (cx, 0, ZR + .06)[i1]) / .66) for i in f]
        foto = [plano_de(f) for f in F]
        o = K.pieza(W, G, mata, cartel=foto, nombre='mata%d' % q, detalle=CM, uv=1.6, suave=180); repetir(K, o, PP)
    # hojas sueltas que rompen la silueta y cuelgan sobre el borde
    V, F, U = [], [], []
    def una_hoja(base, fuera, largo, ancho, caida):
        d = Vector(fuera).normalized(); lado = d.cross(Vector((0, 0, 1))).normalized(); n = lado.cross(d).normalized()
        if n.z < 0: n = -n
        b = Vector(base); u = len(F) * .09
        # hoja redondeada de malvón: cinco puntas, apenas curvada
        forma = ((0, 0, 0), (.50, .36, .010), (.34, .86, .004), (-.34, .86, .004), (-.50, .36, .010))
        pts = [b + lado * a * ancho + d * t * largo + n * h + Vector((0, 0, caida * t * t)) for a, t, h in forma]
        cara(V, F, U, pts, [(u + a * ancho, t * largo) for a, t, h in forma], n + Vector((0, -.6, 0)))
    for i, (p, c) in enumerate(brotes[:17] if len(brotes) <= 17 else [brotes[int(k * len(brotes) / 17)] for k in range(17)]):
        fuera = p - c; fuera.z *= .35; fuera.y *= 1.6; fuera.normalize(); arriba = p.z > ZR + .11
        base = p.lerp(c, .16)
        una_hoja(base, (fuera.x + rng.uniform(-.25, .25), fuera.y + rng.uniform(-.2, .2), .25 if arriba else .05), rng.uniform(.070, .096), rng.uniform(.066, .088), .016 if arriba else rng.uniform(-.036, -.012))
    hojas = malla(K, V, F, U, hoja, 'hojas', detalle=CERCA, uv=.7, suave=60); repetir(K, hojas, PP)     # sin follaje(): su centro no acompaña a las copias
    # ramilletes de flores: cabezuelas de seis puntas, abombadas, sobre las matas
    def ramillete(lista, nom, det, dens):
        V, F, U, C = [], [], [], []
        for x, y, z, r, g in lista:
            c = Vector((x, y, z)); eje = Vector((x * .2, -.62, .7)).normalized(); ex = eje.cross(Vector((0, 0, 1))).normalized(); ey = ex.cross(eje)
            ang = [2 * pi * k / 6 + g for k in range(6)]; rr = [r * rng.uniform(.9, 1.15) * (1.08 if k % 2 == 0 else .88) for k in range(6)]
            aro = [c + (ex * cos(a) + ey * sin(a)) * q for a, q in zip(ang, rr)]; top = c + eje * r * .24
            for k in range(6):
                l = (k + 1) % 6; n0 = len(F); pts = [aro[k], aro[l], top]
                cara(V, F, U, pts, [((p - c).dot(ex), (p - c).dot(ey)) for p in pts], sum(pts, Vector()) / 3 - (c - eje * r))
                C.append([(.5 + uu / (2.4 * r), .5 + vv / (2.4 * r)) for uu, vv in U[n0]]); U[n0] = [(uu + x, vv + z) for uu, vv in U[n0]]
        W, G, mapa = [], [], {}
        for f in F:
            g_ = []
            for i in f:
                q = tuple(round(v, 5) for v in V[i])
                if q not in mapa: mapa[q] = len(W); W.append(V[i])
                g_.append(mapa[q])
            G.append(g_)
        o = K.pieza(W, G, flor, uvs=U, cartel=C, nombre=nom, detalle=det, uv=dens, suave=180); return repetir(K, o, PP)
    ramillete([(-.232, -.082, ZR + .140, .056, .2), (.030, -.098, ZR + .096, .046, 1.1), (.222, -.076, ZR + .168, .060, .6)], 'flores', CM, 2.0)
    ramillete([(.325, -.094, ZR + .072, .040, .4)], 'flores_chica', CERCA, 1.4)

    # ================= NIVEL LEJANO (tiras planas, horneado apartado) =================
    PLJ = [(-.048, 0), (0, .060), (0, ZL)]
    aparte(K, barrido(K, PLJ, XL, YF, losa, 'l_losa', entero=True, detalle=LEJOS, uv=.22, suave=30))
    for z, d, nz, nom in ((ZL, 0, 1, 'l_arriba'), (0, .048, -1, 'l_abajo')):
        aparte(K, lamina_tira(K, [(-XL + d, YW, z), (-XL + d, YF + d, z), (XL - d, YF + d, z), (XL - d, YW, z)], losa, (0, 0, nz), nom, detalle=LEJOS, uv=.18))
    hierro_l = K.liso(0x2f3338, rug=.45)
    aparte(K, barrido(K, [(.022, ZP - .006), (.022, ZT), (-.022, ZT)], XB, YB, hierro_l, 'l_pasamanos', entero=True, detalle=LEJOS, uv=.2, suave=30))
    aparte(K, barrido(K, [(.012, ZI - .008), (.012, ZI + .008)], XB, YB, hierro_l, 'l_zocalo', entero=True, detalle=LEJOS, uv=.2))
    def barra_l(w, lugares, nom):
        aparte(K, lamina_tira(K, [(-w / 2, 0, ZL), (w / 2, 0, ZL), (w / 2, 0, ZP), (-w / 2, 0, ZP)], hierro_l, (0, -1, 0), nom, detalle=LEJOS, uv=.35), lugares)
    barra_l(.026, [T(c + (k - 2.5) * 2 * XM / 5, YB - .007, 0) for c in (0, -2 * XM, 2 * XM) for k in range(1, 5)], 'l_barrote')
    barra_l(.040, [T(x, YB - .012, 0) for x in (-XB, -XM, XM, XB)], 'l_parante')
    barra_l(.028, [T(sx * (XB + .012), y, 0) @ Rz(sx * 32) for sx in (-1, 1) for y in (-.07, .10)], 'l_costado')
    PL_J = [T(-XJ, YJ, 0), T(XJ, YJ, 0)]                    # sin girar: las caras planas miran a la calle
    aparte(K, lamina_tira(K, [(-LJ / 2 + .025, -AJ / 2 + .012, ZL), (LJ / 2 - .025, -AJ / 2 + .012, ZL), (LJ / 2, -AJ / 2, ZR), (-LJ / 2, -AJ / 2, ZR)], barro, (0, -1, 0), 'l_jardinera', detalle=LEJOS, uv=.35), PL_J)
    lejana = K.material('mata_lejos', lambda N: dict(color=N.mezcla(N.rango(N.ruido(16, 2, .5), .57, .63), N.rampa(N.ruido(30, 2, .6), [(.38, lin(0x3b6e2a)), (.62, lin(0x6ca446))]), lin(0xd23a2e)), rug=.75))
    V, F, U = [], [], []
    sil = [Vector(p) for p in ((-.385, -.075, ZR), (.385, -.075, ZR), (.34, -.095, ZR + .105), (.13, -.07, ZR + .175), (-.17, -.07, ZR + .165), (-.35, -.095, ZR + .095))]
    cara(V, F, U, sil, [(p.x, p.z) for p in sil], (0, -1, 0))
    techo = [sil[5], sil[4], sil[3], sil[2], Vector((.30, .06, ZR)), Vector((-.30, .06, ZR))]
    for pts in ([techo[0], techo[1], techo[5]], [techo[1], techo[2], techo[5]], [techo[2], techo[4], techo[5]], [techo[2], techo[3], techo[4]]):
        cara(V, F, U, pts, [(p.x, p.z + p.y + .4) for p in pts], (0, .3, 1))
    aparte(K, malla(K, V, F, U, lejana, 'l_mata', detalle=LEJOS, uv=.5, suave=50), PL_J)

    if os.environ.get('CNT'):
        tot = {}
        for nm, q in K.P.items():
            if q['horno']: continue
            o = q['o']; me = o.data; tr = sum(len(pl.vertices) - 2 for pl in me.polygons) * (1 + len(q['cop']))
            if 0 in q['det']: tot[nm] = tr
        sh = {}
        for nm, q in K.P.items():
            if q['horno']: continue
            me = q['o'].data; a3 = sum(pl.area for pl in me.polygons); sh[nm] = (a3 * q['uv'] ** 2, a3, q['uv'])
        T_ = sum(v[0] for v in sh.values()); print('SHARE', [(k, round(100 * v[0] / T_, 1), round(v[1], 3), v[2]) for k, v in sorted(sh.items(), key=lambda t: -t[1][0])])
        print('RAW0', sum(tot.values()), sorted(tot.items(), key=lambda t: -t[1]))
    K.ao = .16; K.fuerza_ao = .8
    K.vista('frente', (-1.95, -1.55, .72), (-1.15, -.05, .33), 36)
    K.vista('desde_abajo', (-2.75, -1.55, -.95), (-1.25, -.08, .12), 40)
    K.vista('costado', (-3.3, -.75, .85), (-1.55, 0, .35), 30)
    K.vista('jardinera', (-.80, -.92, .70), (-1.15, -.10, .34), 36)
