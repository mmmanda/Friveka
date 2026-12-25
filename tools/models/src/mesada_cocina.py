# Bajo mesada de cocina de 1,60 m: granito gris con canto pulido, bacha de acero bajo mesada, monocomando
# cuello de cisne, zócalo de azulejo con guardacanto de aluminio, 3 puertas + 3 cajones enmarcados y barrales.
from kit import *
import mathutils.geometry as mg

def reflejo(cx): return Matrix.Translation((2 * cx, 0, 0)) @ Matrix.Diagonal((-1, 1, 1, 1))

def modelo(K):
    K.jaula = .009                          # las puertas lisas del nivel lejano hornean también su marco (6,5 mm)
    def laca(N):                            # laca satinada: pareja, con el canto apenas más claro
        a = lin(0xf5f3ef); m = N.ruido(3, 3, .55); col = N.mezcla(N.rango(m, .35, .7, 0, .05), a, mezcla(a, (0, 0, 0), .5))
        return dict(color=N.mezcla(N.mat('MULTIPLY', N.borde(.003), .3), col, (1, 1, 1)), rug=N.rango(m, .3, .7, .33, .42), tinte=1)
    def gris_mara(N):                       # granito gris: cuarzo claro, feldespato y mica negra
        a = lin(0x9a9692); q = N.celdas(165, sal='Color'); g = N.ruido(30, 3, .6); v = N.mat('ADD', N.mat('MULTIPLY', N.xyz(q)[0], .62), N.mat('MULTIPLY', g, .38))
        col = N.rampa(v, [(.24, lin(0x3b3a3c)), (.31, lin(0x6f6b69)), (.42, lin(0x8f8a86)), (.56, lin(0xa8a39e)), (.70, lin(0xc4beb6))], 'CONSTANT')
        return dict(color=N.mezcla(.18, col, a), rug=N.rango(N.ruido(5, 3), .3, .7, .15, .24))
    mueble = K.material('laca', laca)
    oscuro = K.liso(0x17181a, .9)
    def inoxidable(N):                      # acero cepillado de bacha: claro, con raya fina a lo largo
        a = lin(0xe3e5e6); c = N.ruido(1, 3, .6, 0, N.coord((3, 90, 90))); m = N.ruido(6, 3, .6)
        return dict(color=N.mezcla(N.rango(c, .3, .7, 0, .16), N.mezcla(N.rango(m, .35, .7, 0, .06), a, (0, 0, 0)), (0, 0, 0)), rug=N.rango(c, .3, .7, .30, .40), metal=.72)
    zocalo = K.liso(0xb4b7ba, .42, metal=.35)
    granito = K.material('gris_mara', gris_mara)
    acero = K.material('inoxidable', inoxidable)
    cromo = K.liso(0xe9ebec, .14, metal=.9)
    inox = K.liso(0xdcdee0, .34, metal=.75)
    alu = K.liso(0xd9dbdd, .36, metal=.7)
    P = K.P

    # ---------- medidas generales ----------
    ZM, ZB = .90, .87                       # cara superior e inferior del granito
    CARC, FR = -.249, -.268                 # frente del cuerpo y frente de las puertas
    COL = (-.5925, -.1975, .1975, .5925)    # cuatro columnas de 39,5 cm
    Z0, Z1 = .105, .861; LUZ = .003
    XB, YB, BW, BD, BR = -.395, -.040, .54, .372, .058   # boca de la bacha

    # ---------- puertas y frentes de cajón: MDF laqueado, marco y panel rebajado ----------
    # tablero = lo que se ve siempre; marco = moldura de cerca y media distancia (queda horneada en el tablero para lejos)
    def aros(lista, cx, z0, z1, uv, nombre, det, cerrar):
        w, h = .392, z1 - z0; V, U = [], []
        for i, y, cum in lista:
            for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1)): V.append((sx * (w / 2 - i), y, sz * (h / 2 - i))); U.append((sx * (w / 2 - i + cum), sz * (h / 2 - i + cum)))
        m = len(lista) - 1; F = [(k * 4 + q, k * 4 + (q + 1) % 4, k * 4 + 4 + (q + 1) % 4, k * 4 + 4 + q) for k in range(m) for q in range(4)] + ([(m * 4, m * 4 + 1, m * 4 + 2, m * 4 + 3)] if cerrar else [])
        return K.pieza(V, F, mueble, (cx, FR, (z0 + z1) / 2), nombre=nombre, suave=50, uv=uv, detalle=det, uvs=[[U[v] for v in f] for f in F])
    def frente(cx, z0, z1, marco, nombre, cop=()):
        a = aros([(.0008, CARC - FR - .001, .0115), (.0008, .0065, 0)], cx, z0, z1, .62, nombre, 3, True)
        b = aros([(0, CARC - FR - .001, .0175), (0, .0022, .0022), (.0022, 0, 0), (marco, 0, 0), (marco + .0045, .0065, 0)], cx, z0, z1, .66, nombre + '_marco', 1, False)
        for o in (a, b): P[o.name]['cop'] += cop
    frente(COL[0], Z0, Z1, .058, 'puerta', [reflejo(XB), reflejo(0)])
    hc = .150; hg = (Z1 - Z0 - hc - 2 * LUZ) / 2
    frente(COL[2], Z1 - hc, Z1, .036, 'cajon_chico')
    frente(COL[2], Z1 - hc - LUZ - hg, Z1 - hc - LUZ, .050, 'cajon', [Matrix.Translation((0, 0, -hg - LUZ))])

    # ---------- barrales de acero (vertical en puertas, horizontal en cajones) ----------
    yb, L = FR - .0235, .168; hx, hz = COL[0] + .196 - .029, Z1 - .058 - L / 2 - .012
    barra = K.cil(.0056, L, (hx, yb, hz - L / 2), inox, seg=8, b=0, nombre='barral', uv=1.2, detalle=1)
    alma = K.pieza([(hx - .0053, yb, hz - L / 2 + .001), (hx + .0053, yb, hz - L / 2 + .001), (hx + .0053, yb, hz + L / 2 - .001), (hx - .0053, yb, hz + L / 2 - .001)], [(0, 1, 2, 3)], inox, nombre='barral_lejos', uv=.6)
    pata = K.cano([(hx, yb, hz + L / 2 - .02), (hx, FR + .0005, hz + L / 2 - .02)], .0042, inox, seg=6, tapas=False, nombre='pata', detalle=0, uv=.8)
    acostar = lambda x, z: Matrix.Translation((x, 0, z)) @ Matrix.Rotation(pi / 2, 4, 'Y') @ Matrix.Translation((-hx, 0, -hz))
    dest = [reflejo(XB), reflejo(0), acostar(COL[2], Z1 - hc / 2)] + [acostar(COL[2], z - .025) for z in (Z1 - hc - LUZ, Z1 - hc - 2 * LUZ - hg)]
    P[barra.name]['cop'] += dest; P[alma.name]['cop'] += dest
    baja = Matrix.Translation((0, 0, -L + .04)); P[pata.name]['cop'] += [baja] + dest + [d @ baja for d in dest]

    # ---------- cuerpo: laterales con calce para el pie, fondo oscuro detrás de las luces, zócalo retirado ----------
    lat = [(.2985, 0), (.2985, .8695), (CARC, .8695), (CARC, .100), (-.195, .100), (-.195, 0)]
    K.espejo(K.pieza([(x, y, z) for x in (-.790, -.772) for y, z in lat], [(5, 4, 3, 2, 1, 0)] + [(i, i + 1, i + 7, i + 6) for i in (2, 3, 4)], mueble, nombre='lateral', uv=.34))
    K.pieza([(-.772, CARC, ZB), (.772, CARC, ZB), (.772, CARC, .100), (-.772, CARC, .100), (-.772, .2985, .100), (.772, .2985, .100)], [(3, 2, 1, 0), (4, 5, 2, 3)], oscuro, nombre='sombra', uv=.06)
    K.pieza([(-.79, .2998, 0), (.79, .2998, 0), (.79, .2998, 1.049), (-.79, .2998, 1.049)], [(3, 2, 1, 0)], mueble, nombre='trasera', uv=.1)
    K.pieza([(-.772, -.195, 0), (.772, -.195, 0), (.772, -.195, .100), (-.772, -.195, .100)], [(0, 1, 2, 3)], zocalo, nombre='zocalo', uv=.34)
    K.solo_relieve(K.caja((1.544, .004, .009), (0, -.1955, .0045), K.goma(), r=.0015, nombre='burlete'))

    # ---------- granito: contorno con canto pulido y boca de la bacha ----------
    XC = .03                                # corte invisible: dos paños de textura para que el grano salga más nítido
    def ext(i):
        p = rrect(1.6 - 2 * i, .6 - 2 * i, (.0001, .0001, .012 - min(i, .011), .012 - min(i, .011)), 2)
        k = next(q for q in range(len(p)) if p[q][0] > 0 > p[(q + 1) % len(p)][0]); p.insert(k + 1, (XC, p[k][1]))
        k = next(q for q in range(len(p)) if p[q][0] < 0 < p[(q + 1) % len(p)][0]); p.insert(k + 1, (XC, p[k][1])); return p
    # (retiro, z, recorrido desplegado)
    AE = [(.055, ZB, .087), (.0025, ZB, .0345), (0, ZB + .0025, .029), (0, ZM - .008, .0095), (.0024, ZM - .0024, .006), (.008, ZM, 0)]
    hueco = lambda i: [(XB + x, YB + y) for x, y in rrect(BW + 2 * i, BD + 2 * i, BR + i, 4)]
    AH = [(.005, ZM, 0), (.0015, ZM - .0015, .0035), (0, ZM - .005, .008), (0, ZB, .033)]
    V, U, F = [], [], []
    def aro(pts, z, exp, cx, cy, W, D):
        i0 = len(V)
        for x, y in pts:
            V.append((x, y, z)); dx = max(0, abs(x - cx) - (W / 2 - .014)) / .014; dy = max(0, abs(y - cy) - (D / 2 - .014)) / .014
            U.append((x + exp * (1 if x > cx else -1) * min(1, dx), y + exp * (1 if y > cy else -1) * min(1, dy)))
        return list(range(i0, len(V)))
    E = [aro(ext(i), z, c, 0, 0, 1.6 - 2 * i, .6 - 2 * i) for i, z, c in AE]
    def aroh(i, z, c):
        i0 = len(V); base = hueco(0)
        for (x, y), (a, b) in zip(hueco(i), hueco(-c + .005)): V.append((x, y, z)); U.append((a, b))
        return list(range(i0, len(V)))
    H = [aroh(*a) for a in AH]; ne, nh = len(E[0]), len(H[0])
    for a, b in zip(E, E[1:]):
        for q in range(ne):
            t = (q + 1) % ne
            if V[a[q]][1] > .25 and V[a[t]][1] > .25: continue      # contra la pared no se ve
            F.append((a[q], a[t], b[t], b[q]))
    for a, b in zip(H, H[1:]):
        for q in range(nh): t = (q + 1) % nh; F.append((a[q], a[t], b[t], b[q]))
    izq = [i for i in E[-1] if V[i][0] <= XC + 1e-6]; der = [i for i in E[-1] if V[i][0] >= XC - 1e-6]
    k = next(q for q in range(len(der)) if V[der[q]][0] > XC + .1 and V[der[q - 1]][0] < XC + .1); F.append(der[k:] + der[:k]); idx = izq + H[0]
    for t in mg.tessellate_polygon([[Vector((V[i][0], V[i][1], 0)) for i in L_] for L_ in (izq, H[0])]):
        a, b, c = (idx[i] for i in t); s = (V[b][0] - V[a][0]) * (V[c][1] - V[a][1]) - (V[c][0] - V[a][0]) * (V[b][1] - V[a][1]); F.append((a, b, c) if s > 0 else (a, c, b))
    lado = lambda f: 5 if sum(V[v][0] for v in f) / len(f) > XC + 1e-4 else 0
    K.pieza(V, F, granito, nombre='granito', suave=60, uvs=[[(U[v][0] + lado(f), U[v][1]) for v in f] for f in F])

    # ---------- bacha: pestaña, paredes con radio, fondo con caída a la sopapa ----------
    boca = lambda i, r: [(XB + x, YB + y) for x, y in rrect(BW - 2 * i, BD - 2 * i, r, 4)]
    YD = YB + .03; ZF = .715; RS = .044; AB = [(boca(-.002, .060), ZB - .0002), (boca(.005, .054), ZB - .0006), (boca(.0085, .052), ZB - .004), (boca(.014, .050), ZF + .030), (boca(.022, .046), ZF + .0085), (boca(.042, .036), ZF)]
    V, U, F = [], [], []; n = len(AB[0][0]); per = [0]
    for q in range(n): a, b = AB[1][0][q], AB[1][0][(q + 1) % n]; per.append(per[-1] + hypot(a[0] - b[0], a[1] - b[1]))
    alt = [0]
    for (p0, z0), (p1, z1) in zip(AB, AB[1:]): alt.append(alt[-1] + hypot(z1 - z0, (p1[2][1] - p0[2][1])))
    for p, z in AB: V += [(x, y, z) for x, y in p]
    ang = [atan2(y - YD, x - XB) for x, y in AB[-1][0]]; V += [(XB + RS * cos(a), YD + RS * sin(a), ZF - .004) for a in ang]
    corte = {q: q // 5 for q in range(n)}
    for k in range(len(AB) - 1):
        for q in range(n): t = (q + 1) % n; F.append((k * n + q, k * n + t, (k + 1) * n + t, (k + 1) * n + q)); o_ = (corte[q] * 5, corte[q] * .4); U.append([(per[q] + o_[0], -alt[k]), (per[q + 1] + o_[0], -alt[k]), (per[q + 1] + o_[0], -alt[k + 1]), (per[q] + o_[0], -alt[k + 1])])
    k = len(AB) - 1
    for q in range(n): t = (q + 1) % n; f = (k * n + q, k * n + t, (k + 1) * n + t, (k + 1) * n + q); F.append(f); U.append([(V[v][0] + 30, V[v][1]) for v in f])
    K.pieza(V, F, acero, nombre='bacha', suave=80, uvs=U, uv=.66, detalle=1)
    x, y, zs = BW / 2 - .0075, BD / 2 - .0075, ZF - .006; V = [(XB + a * x, YB + b * y, z) for z in (ZB - .001, zs) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    K.pieza(V, [(q, (q + 1) % 4, 4 + (q + 1) % 4, 4 + q) for q in range(4)] + [(4, 5, 6, 7)], acero, nombre='bacha_lejos', uv=.3) # detrás de la chapa
    # sopapa con rejilla y rebosadero
    K.torno([(RS + .001, -.003), (RS - .003, .0004), (.032, -.001), (.029, -.005), (0, -.0035)], (XB, YD, ZF - .002), cromo, 16, nombre='sopapa', uv=1.7, detalle=0)
    agujeros = [(0, 0)] + [(r * cos(2 * pi * i / m + f), r * sin(2 * pi * i / m + f)) for r, m, f in ((.0105, 6, 0), (.0205, 10, .3)) for i in range(m)]
    K.solo_relieve(*[K.cil(.0033, .0022, (XB + x, YD + y, ZF - .0067), oscuro, seg=8, b=0, nombre='agujero') for x, y in agujeros])
    yr = YB + BD / 2 - .0095
    K.solo_relieve(K.extruir(rrect(.078, .020, .0099, 5), .0035, (XB, yr + .0005, .828), cromo, eje='Y', r=.001, nombre='marco_reb'), K.extruir(rrect(.066, .009, .0044, 5), .004, (XB, yr - .0005, .828), oscuro, eje='Y', r=0, nombre='ranura_reb'))

    # ---------- monocomando cuello de cisne ----------
    fy, R, r = YB + BD / 2 + .062, .082, .0112; zc = 1.15 - r - R
    K.torno([(.0265, 0), (.0265, .0035), (.0245, .0055), (.0205, .0065), (.0205, .098), (.0185, .101), (r, .1025)], (XB, fy, ZM), cromo, 14, nombre='cuerpo_grif', detalle=1, uv=1.2, suave=35)
    arco = [(XB, fy, ZM + .10)] + [(XB, fy - R + R * cos(a), zc + R * sin(a)) for a in (radians(180 * i / 10) for i in range(11))] + [(XB, fy - 2 * R, zc - .012)]
    K.cano(arco, r, cromo, seg=10, tapas=False, nombre='cisne', uv=1.2, detalle=1)
    # silueta liviana para lejos, escondida dentro del caño y del cuerpo
    sec = [(.0088, -.0012), (-.0088, -.0012), (0, .0092)]; eje_ = [(fy, ZM, 0, 1.75), (fy, ZM + .098, 0, 1.75), (fy, ZM + .108, 0, 1)] + [(fy - R + R * cos(a), zc + R * sin(a), a, 1) for a in (radians(36 * i) for i in range(6))]
    K.loft([[(XB + a * e, y + b * e * cos(g), z + b * e * sin(g)) for a, b in sec] for y, z, g, e in eje_], cromo, tapas=False, nombre='grifo_lejos', uv=.8, suave=80)
    K.torno([(.0085, 0), (.0135, 0), (.0135, .021), (r, .0225)], (XB, fy - 2 * R, zc - .033), cromo, 12, nombre='aireador', uv=1.2, detalle=1)
    zl = ZM + .062
    K.torno([(.0165, 0), (.0165, .024), (.0145, .0265), (0, .0275)], (XB + .017, fy, zl), cromo, 12, rot=(0, 90, 0), nombre='cartucho', uv=1.2, detalle=1)
    K.cano([(XB + .036, fy, zl + .012), (XB + .040, fy - .006, zl + .035), (XB + .052, fy - .020, zl + .088)], .0042, cromo, seg=6, r2=.0054, nombre='palanca', uv=1.2, detalle=1)

    # ---------- zócalo de azulejo: un paño de 40 cm que se repite, con guardacanto de aluminio ----------
    hz_, yt = .150, .2885; f = [(0, 1, 2, 3)]
    pano = K.pieza([(-.2, yt, ZM - .001), (.2, yt, ZM - .001), (.2, yt, ZM + hz_), (-.2, yt, ZM + hz_)], f, K.liso(0xb9b4ab, .85), (.2, 0, 0), nombre='azulejo', uv=1.55, uvs=[[(0, 0), (.4, 0), (.4, .15), (0, .15)]]); K.copias(pano, [(.4 * i, 0, 0) for i in (-2, -1, 1)])
    esm = K.ceramica(0xf3f1ea)
    for fila, xs in ((0, (-.3, -.1, .1, .3)), (1, (-.2, 0, .2))):
        for x in xs: K.solo_relieve(K.caja((.1975, .004, .0715), (.2 + x, yt, ZM + .039 + .0745 * fila), esm, r=.0016, nombre='pieza_az'))
    K.solo_relieve(K.caja((.6, .005, .005), (.2, yt, ZM + .0015), K.liso(0xe9e7e2, .5), r=.0022, nombre='silicona'))
    sec = [(0, .300), (0, .2865), (.0015, .285), (.0060, .285), (.0072, .2885)]; V = []
    for x, z, sx, sz in ((-.8, ZM, 1, 0), (-.8, ZM + hz_, 1, -1), (.8, ZM + hz_, -1, -1), (.8, ZM, -1, 0)): V += [(x + sx * d, y, z + sz * d) for d, y in sec]
    m = len(sec); K.pieza(V, [(i * m + q, i * m + q + 1, i * m + m + q + 1, i * m + m + q) for i in range(3) for q in range(m - 1)], alu, nombre='guardacanto', suave=50, detalle=1)

    K.vista('bacha', (.35, -.75, 1.62), (XB + .02, .02, .90), 40)
    K.vista('griferia', (.02, -.42, 1.22), (XB, .10, .99), 42)
    K.vista('frentes', (.75, -1.35, .95), (.20, -.27, .60), 40)
    K.vista('pie', (-1.55, -1.15, .55), (-.55, -.1, .35), 42)
