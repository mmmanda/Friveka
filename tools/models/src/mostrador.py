# Mostrador de atención, módulo de 1 m. Se repite en fila: todo es simétrico respecto de X=0 (se modela medio módulo y se refleja),
# así el borde derecho de un módulo es idéntico al borde izquierdo del siguiente y la unión solo se lee como la junta real de la tapa.
from kit import *

ZT = 1.06            # cara de abajo de la tapa
YA = .44             # plano de atrás del mueble (la tapa vuela hasta .50)
CH = .0025           # canto matado
AN = .0625           # ancho de cada media caña (16 por módulo; la junta entre módulos cae en una canaleta)

def modelo(K):
    # --- materiales
    def laca(canas):
        """laqueado satinado, zona de tinte; en las cañas la canaleta es más oscura y mate (ahí no llega el reflejo)"""
        def f(N):
            a = lin(0xf3f3f1); r = N.ruido(5, 3, .5); col = N.mezcla(N.rango(r, .35, .7, 0, .05), a, mezcla(a, (0, 0, 0), .5)); rug = N.rango(r, .3, .7, .32, .38)
            if canas: x = N.mat('FRACT', N.mat('DIVIDE', N.xyz(N.pos())[0], AN)); d = N.mat('MULTIPLY', N.mat('ABSOLUTE', N.mat('SUBTRACT', x, .5)), 2); col = N.mezcla(N.rango(d, .62, 1, 0, .62), col, (0, 0, 0)); rug = N.mat('MAXIMUM', rug, N.rango(d, .55, .95, .34, .9))
            return dict(color=col, rug=rug, tinte=1)
        return K.material('laca%d' % canas, f)
    def mel(n, c, rug):
        a = lin(c); return K.material(n, lambda N: dict(color=N.mezcla(N.rango(N.ruido(4, 2, .5), .35, .7, 0, .05), a, mezcla(a, (0, 0, 0), .5)), rug=rug))
    def cuarzo(N):
        a = lin(0xe9e7e2); g = N.ruido(4, 4, .6); f = N.ruido(34, 3, .7); return dict(color=N.mezcla(N.rango(f, .54, .66, 0, .3), N.mezcla(N.rango(f, .46, .34, 0, .5), N.mezcla(N.rango(g, .35, .7, 0, .1), a, mezcla(a, (.4, .37, .33), .6)), lin(0xfbfaf8)), lin(0xb9b5ae)), rug=N.rango(g, .3, .7, .2, .28))
    lisa, acan = laca(0), laca(1); interior = mel('interior', 0xd9d7d1, .5); cajon = mel('cajon', 0xf1efea, .4); piedra = K.material('cuarzo', cuarzo)
    zocalo = K.pintura(0x2a2c30, brillo=.5, desgaste=.4, grano=.2); negro = K.pintura(0x2a2c30, brillo=.38, desgaste=.5, grano=.1); alu = K.metal('aluminio', eje='X'); cierre = K.liso(0x8d9196, .35)

    def moldura(linea, mat, punta=None, **kw):
        """perfil (y,z) abierto llevado de X=0 a X=.5 con UV desplegada y tapa en la punta. punta: perfil achicado de la cara x=.5 (canto matado)"""
        n = len(linea); L = [0]
        for a, b in zip(linea, linea[1:]): L.append(L[-1] + hypot(b[0] - a[0], b[1] - a[1]))
        A = [(0, linea), (.5 - (CH if punta else 0), linea)] + ([(.5, punta)] if punta else []); V = [(x, y, z) for x, l in A for y, z in l]; F, U = [], []
        for i in range(len(A) - 1):
            for q in range(n - 1): F.append((i * n + q, i * n + q + 1, (i + 1) * n + q + 1, (i + 1) * n + q)); U.append([(A[i][0], L[q]), (A[i][0], L[q + 1]), (A[i + 1][0], L[q + 1]), (A[i + 1][0], L[q])])
        F.append(tuple((len(A) - 1) * n + q for q in range(n))); U.append([(9 + V[t][1], V[t][2]) for t in F[-1]])
        return K.espejo(K.pieza(V, F, mat, uvs=U, **kw))

    # --- frente: medias cañas laqueadas; bajan rectas y se curvan hacia el zócalo
    base = [(-.436, 1.034), (-.436, .56)] + bezier([(-.436, .56), (-.436, .29), (-.318, .128)], 5)[1:]; m = len(base); nor = []
    for j in range(m): a, b = base[max(0, j - 1)], base[min(m - 1, j + 1)]; t = (b[0] - a[0], b[1] - a[1]); l = hypot(*t); nor.append((t[1] / l, -t[0] / l))
    nor[0] = nor[1] = (-1, 0); L = [0]
    for a, b in zip(base, base[1:]): L.append(L[-1] + hypot(b[0] - a[0], b[1] - a[1]))
    FL, S, HO = 4, 3, .014; R = ((AN / 2) ** 2 + HO ** 2) / (2 * HO); th = math.asin(AN / 2 / R)
    sec = [(k * AN + AN / 2 + R * sin(-th + 2 * th * s / S), R * cos(-th + 2 * th * s / S) - R * cos(th), 2 * th * R * (k + s / S)) for k in range(FL) for s in range(S)] + [(FL * AN, 0, FL * 2 * th * R)]
    def piel(filas, sec, hund, **kw):
        n = len(sec); V = [(x, base[j][0] + nor[j][0] * (h - hund), base[j][1] + nor[j][1] * (h - hund)) for j in filas for x, h, _ in sec]; F, U = [], []
        for q, (j, k) in enumerate(zip(filas, filas[1:])):
            for i in range(n - 1): F.append(((q + 1) * n + i, (q + 1) * n + i + 1, q * n + i + 1, q * n + i)); U.append([(sec[i][2], -L[k]), (sec[i + 1][2], -L[k]), (sec[i + 1][2], -L[j]), (sec[i][2], -L[j])])
        return K.copias(K.pieza(V, F, acan, uvs=U, suave=45, **kw), [(FL * AN * i, 0, 0) for i in (-2, -1, 1)])
    piel(range(m), sec, 0, nombre='canas', uv=1.3, detalle=0)
    # de lejos las reemplaza un panel liso (1 mm detrás de las canaletas) que recibe horneado el relieve, la sombra y el color de las cañas
    K.jaula = .021; piel((0, 1, 3, 4, m - 1), [(0, 0, 0), (FL * AN, 0, FL * AN)], .001, nombre='panel', uv=1.2)

    # --- molduras de aluminio que rematan las cañas arriba y abajo
    moldura([(-.456, ZT), (-.456, 1.024), (-.452, 1.02), (-.436, 1.02)], alu, nombre='moldura', suave=30, uv=1.1)
    moldura([(-.318, .134), (-.338, .1305), (-.3405, .127), (-.3375, .104), (-.333, .10), (-.318, .10)], alu, nombre='remate', suave=30, uv=1.1)

    # --- lateral plano en x = .5: sigue el perfil curvo del frente
    lat = [(-.436, ZT)] + list(base[1:]) + [(-.318, .10), (YA - CH, .10), (YA - CH, ZT)]; q = len(lat)
    K.espejo(K.pieza([(.5, y, z) for y, z in lat] + [(.5 - CH, YA, .10), (.5 - CH, YA, ZT)], [tuple(range(q)), (q - 2, q, q + 1, q - 1)], lisa, nombre='lateral', suave=30, uv=.7))

    # --- zócalo retirado
    for y, s in ((-.265, -1), (.385, 1)):
        a = [(0, y), (.497, y), (.5, y - s * .003), (.5, .06)]; K.espejo(K.pieza([(x, w, z) for z in (0, .0995) for x, w in a], [(i, i + 1, i + 5, i + 4) if s < 0 else (i + 1, i, i + 4, i + 5) for i in range(3)], zocalo, nombre='zocalo', suave=50, uv=.7))

    # --- tapa de cuarzo: vuela 5 cm, canto delantero redondeado; la punta lleva canto matado = junta entre módulos
    H = 1.10; r1, r2, r3 = .017, .010, .006
    arc = lambda cy, cz, r, a0, a1, n: [(cy + r * cos(radians(a0 + (a1 - a0) * i / n)), cz + r * sin(radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    pf = ([(-.43, ZT)] + arc(-.5 + r2, ZT + r2, r2, 270, 180, 2) + arc(-.5 + r1, H - r1, r1, 180, 90, 4) + arc(.5 - r3, H - r3, r3, 90, 0, 2) + arc(.5 - r3, ZT + r3, r3, 0, -90, 1) + [(.435, ZT)])[::-1]
    moldura(pf, piedra, [(max(-.5 + CH, min(.5 - CH, y)) if z > ZT + .001 else y, min(z, H - CH)) for y, z in pf], nombre='tapa', suave=40, uv=.95)

    # --- atrás: dos bocas de estante con fondo, y bastidor
    def aro(x0, x1, z0, z1, y): return [(x1, y, z0), (x0, y, z0), (x0, y, z1), (x1, y, z1)]
    b = (.012, .476, .122, .872); A = [aro(0, .5 - CH, .10, ZT, YA), aro(b[0] - CH, b[1] + CH, b[2] - CH, b[3] + CH, YA), aro(*b, YA - CH), aro(*b, .0)]
    def anillos(A, mat, **kw): return K.espejo(K.pieza([p for a in A for p in a], [(i * 4 + q, i * 4 + (q + 1) % 4, i * 4 + 4 + (q + 1) % 4, i * 4 + 4 + q) for i in range(len(A) - 1) for q in range(4)] + [tuple(len(A) * 4 - 4 + q for q in range(4))], mat, suave=30, **kw))
    anillos(A, interior, nombre='hueco', uv=.6)
    K.espejo(K.pieza([(x, y, z) for x in (b[0], b[1]) for y, z in ((0, .488), (.407, .488), (.41, .491), (.41, .507), (.407, .51), (0, .51))], [(i, i + 1, i + 7, i + 6) for i in range(5)], interior, nombre='estante', suave=50, uv=.6))

    # --- cajones con tirador y cerradura (horneada)
    c = (.004, .496, .887, 1.047); e = .003; anillos([aro(*c, YA), aro(*c, YA + .016), aro(c[0] + e, c[1] - e, c[2] + e, c[3] - e, YA + .019)], cajon, nombre='cajon', uv=.8)
    K.espejo(K.cano(curvar([(.16, YA + .018, .957), (.16, YA + .045, .957), (.34, YA + .045, .957), (.34, YA + .018, .957)], .014, 1), .0055, negro, seg=6, tapas=False, nombre='tirador', detalle=0, uv=.8))
    K.solo_relieve(K.cil(.010, .003, (.25, YA + .0175, 1.015), cierre, eje='Y', seg=16, b=.001, nombre='cerradura'))

    # --- forro interior: el sol del juego solo proyecta sombra con las caras de atrás; sin esto entra luz por las juntas del mueble
    fo = [aro(-.485, .485, .125, 1.045, .43), [(.485, -.28, .125), (-.485, -.28, .125), (-.485, -.41, 1.045), (.485, -.41, 1.045)]]
    K.pieza([p for a in fo for p in a], [(q, (q + 1) % 4, 4 + (q + 1) % 4, 4 + q) for q in range(4)] + [(4, 5, 6, 7)], K.liso(0x2a2c30, .9), nombre='forro', suave=30, uv=.08)

    K.vista('fila', (1.5, -2.3, 1.7), (0, 0, .6), 40)
    K.vista('atras', (.9, 2.0, 1.6), (0, .2, .55), 38)
    K.vista('canto', (.95, -.95, 1.3), (.4, -.4, 1.0), 30)
    K.vista('pie', (.9, -1.1, .5), (.35, -.35, .2), 35)
    if os.environ.get('FILA'):
        for p in list(K.P.values()): p['cop'] = p['cop'] + [Matrix.Translation((s, 0, 0)) @ M for s in (-1, 1) for M in [Matrix.Identity(4)] + p['cop']]
