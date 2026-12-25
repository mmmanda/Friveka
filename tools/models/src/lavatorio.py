# Lavatorio de loza con columna. Cuenco y cuerpo en una sola malla (vientre, borde redondeado, repisa de grifería
# y pileta cóncava), columna entallada con pie, monocomando cromado, sopapa, rebosadero y pan de jabón. Pared en +Y.
from kit import *

def modelo(K):
    ZB = .850                                   # borde superior de la loza
    CY = -.035                                  # centro de la pileta
    K.fuerza_ao = .35                           # loza esmaltada: sombra propia suave

    def forrar(aros, mat, sectores, **kw):
        """piel entre aros con UV propia: desarrollo en tiras (largo de arco x largo de perfil), cortado en sectores"""
        n = len(aros[0]); m = len(aros); A = [[Vector(p) for p in a] for a in aros]
        V = [p for a in A for p in a]; F, U = [], []
        ref = max(range(m), key=lambda i: sum((A[i][(q + 1) % n] - A[i][q]).length for q in range(n)))
        us = [0]
        for q in range(n): us.append(us[-1] + (A[ref][(q + 1) % n] - A[ref][q]).length)
        vs = [0]
        for i in range(1, m): vs.append(vs[-1] + sum((A[i][q] - A[i - 1][q]).length for q in range(n)) / n)
        for i in range(m - 1):
            for q in range(n):
                t = (q + 1) % n; k = q * sectores // n; du = k * .05
                F.append((i * n + q, i * n + t, (i + 1) * n + t, (i + 1) * n + q))
                U.append([(us[q] + du, vs[i]), (us[q + 1] + du, vs[i]), (us[q + 1] + du, vs[i + 1]), (us[q] + du, vs[i + 1])])
        return K.pieza(V, F, mat, uvs=U, **kw)

    def loza(N):
        a = lin(0xf3f2ee); o = N.xyz(N.pos()); r = N.ruido(5, 3, .5)
        col = N.mezcla(N.rango(r, .4, .7, 0, .05), a, mezcla(a, (0, 0, 0), .3))
        # junta entre la pileta y la columna
        junta = N.rango(N.mat('ABSOLUTE', N.mat('SUBTRACT', o[2], .652)), .002, .006, 1, 0)
        col = N.mezcla(N.mat('MULTIPLY', junta, .5), col, lin(0x8c8a84))
        return dict(color=col, rug=.12)
    blanco = K.material('loza', loza)
    cromo = K.metal('cromo')

    # ángulos de las secciones: repartidos por largo de arco y curvatura del borde (contorno redondo sin facetas)
    def repartir(medio):
        P = []
        for i in range(721):
            g = radians(-90 + i * .25); c, sn = cos(g), sin(g); b, n = (.22, 5) if sn > 0 else (.26, 2.3)
            r = (abs(c / .30) ** n + abs(sn / b) ** n) ** (-1 / n); P.append(Vector((r * c, r * sn, 0)))
        T = [(P[i + 1] - P[i]) for i in range(720)]; L = [0]
        for i in range(720): L.append(L[-1] + T[i].length + .085 * (T[i].angle(T[i - 1]) if i else 0))
        return [-90 + .25 * min(range(721), key=lambda i: abs(L[i] - L[-1] * k / medio)) for k in range(medio + 1)]
    D = repartir(19)
    G = D + [180 - g for g in D[::-1][1:-1]]
    G = G[G.index(min(G, key=abs)):] + [g + 360 for g in G[:G.index(min(G, key=abs))]]
    def aro(z, a, yf, yb, cy, nf=2.3, nb=5):
        """sección: medio ancho a, frente yf, fondo yb (absolutos), centro cy; exponentes de superelipse delante/detrás"""
        out = []
        for g in G:
            c, s = cos(radians(g)), sin(radians(g)); b = (yb - cy) if s > 0 else (cy - yf); n = nb if s > 1e-6 else nf
            r = (abs(c / a) ** n + abs(s / b) ** n) ** (-1 / n); out.append((r * c, cy + r * s, z))
        return out

    # boca superior de la columna: la pileta arranca exactamente sobre este polígono (unión sin cruces)
    NC = [i * 22.5 for i in range(16)]
    GB = G; G = NC
    def col(z, a, yf, yb): return aro(z, a, yf, yb, .075, 2.6, 3.2)
    boca = col(.658, .103, -.034, .185); G = GB
    def sobre_boca(g):
        dx, dy = cos(radians(g)), sin(radians(g))
        for (ax, ay, z), (bx, by, _) in zip(boca, boca[1:] + boca[:1]):
            ex, ey = bx - ax, by - ay; den = dx * ey - dy * ex
            if abs(den) < 1e-12: continue
            t = (ax * ey - (ay - .075) * ex) / den; q = (ax * dy - (ay - .075) * dx) / den
            if t > 0 and -1e-6 <= q <= 1 + 1e-6: return (t * dx, .075 + t * dy, z)
    # ---------- pileta (una sola piel: vientre -> borde -> repisa -> cuenco) ----------
    cu = [
        [sobre_boca(g) for g in G],
        aro(.690, .150, -.104, .212, .055, 2.4, 3.7),
        aro(.752, .262, -.200, .236, .030, 2.3, 4.2),
        aro(.800, .292, -.229, .240, .020, 2.3, 4.6),
        aro(.844, .300, -.240, .240, .020),
        aro(ZB, .293, -.233, .236, .020),
        # borde interior de la pileta
        aro(ZB, .238, -.197, .108, CY, 2.3, 3.6),
        aro(.842, .229, -.189, .099, CY, 2.3, 3.4),
        aro(.800, .207, -.171, .082, CY, 2.3, 3),
        aro(.744, .150, -.135, .052, CY, 2.2, 2.4),
        aro(.722, .033, CY - .033, CY + .033, CY, 2, 2),
    ]
    forrar(cu[:7], blanco, 3, nombre='vientre', suave=55, uv=.9)
    forrar(cu[6:], blanco, 2, nombre='cuenco', suave=55, uv=1.1)

    # ---------- columna entallada con pie ----------
    G = NC
    forrar([col(0, .128, -.040, .190), col(.025, .124, -.036, .188), col(.060, .100, -.015, .174),
            col(.200, .083, -.003, .164), col(.420, .078, .000, .162), col(.575, .089, -.013, .173), [(x, y, z + .003) for x, y, z in boca]],
           blanco, 1, nombre='columna', suave=55, uv=.75)

    # ---------- sopapa: aro cromado, ranura oscura y tapón ----------
    negro = K.liso(0x1d2023, rug=.5)
    def aros_(n, perfil): return [[(r_ * cos(2 * pi * i / n), r_ * sin(2 * pi * i / n), z) for i in range(n)] for r_, z in perfil]
    K.loft(aros_(12, [(.037, .7218), (.031, .7266), (.023, .7240)]), cromo, tapas=False, en=(0, CY, 0), nombre='sopapa', suave=60, detalle=1, uv=1.6)
    K.loft(aros_(12, [(.023, .7240), (.0185, .7240)]), negro, tapas=False, en=(0, CY, 0), nombre='ranura', detalle=1, uv=2)
    K.torno([(.0185, .7240), (.016, .7285), (0, .7300)], (0, CY, 0), cromo, seg=10, nombre='tapon', suave=60, detalle=1, uv=1.4)
    for o_ in [q for q in K.P.values() if q['o'].name.startswith('tapon')]:
        import bmesh as bm_; b_ = bm_.new(); b_.from_mesh(o_['o'].data); b_.faces.ensure_lookup_table()
        bm_.ops.delete(b_, geom=[f for f in b_.faces if f.calc_center_median().z < .7245 and len(f.verts) > 4], context='FACES_ONLY'); b_.to_mesh(o_['o'].data); b_.free()

    # ---------- rebosadero: ojal cromado embutido en la pared trasera (geometría propia: nítido) ----------
    en_, rot_ = (0, .0872, .8155), (68, 0, 0)
    def ovalo(a, b, z): return [(a * cos(2 * pi * i / 10), b * sin(2 * pi * i / 10), z) for i in range(10)]
    K.loft([ovalo(.020, .0115, -.0005), ovalo(.0165, .0088, .0028), ovalo(.0125, .0055, .0014)], cromo, tapas=False, en=en_, rot=rot_, nombre='rebosadero', suave=60, detalle=1, uv=2.2)
    K.pieza(ovalo(.0125, .0055, .0014), [tuple(range(10))], negro, en_, rot_, nombre='rebosadero_hueco', detalle=1, uv=2)

    # ---------- monocomando ----------
    FY = .168
    K.torno([(.031, ZB - .001), (.0235, ZB + .009), (.0215, .930), (.0235, .934), (.0235, .962), (.018, .971), (0, .974)],
            (0, FY, 0), cromo, seg=12, nombre='grifo', suave=50, uv=1.1)
    pico = curvar([(0, FY - .012, .905), (0, .072, .937), (0, .050, .905)], .030, 2)
    K.cano(pico, .0135, cromo, seg=8, tapas=False, nombre='pico', suave=60, detalle=1, uv=1.1)
    d = (Vector(pico[-1]) - Vector(pico[-2])).normalized(); p = Vector(pico[-1])
    K.cano([p - d * .004, p + d * .012], .0150, cromo, seg=8, nombre='aireador', detalle=1, uv=.8)
    # palanca: paleta recta que nace en la tapa y sube hacia el frente
    def sec(y, z, w, h): return [(x, y + dz * -.45, z + dz) for x, dz in ((w, -h * .4), (w, h * .4), (w * .6, h), (-w * .6, h), (-w, h * .4), (-w, -h * .4), (-w * .6, -h), (w * .6, -h))]
    K.loft([sec(FY + .015, .977, .015, .008), sec(FY - .020, .993, .013, .0075), sec(.080, 1.036, .0170, .0065), sec(.070, 1.042, .012, .0045)],
           cromo, nombre='palanca', suave=50, uv=1.0)
    for sg, color, nom in ((-1, 0x1f62c4, 'frio'), (1, 0xc4281f, 'calor')):
        med = [(sg * .0075 * sin(pi * i / 4), FY - .0242 + .0014 * sin(pi * i / 4) ** 2, .948 + .0075 * cos(pi * i / 4)) for i in range(5)]
        K.pieza(med, [tuple(range(5))[::-sg]], K.liso(color, rug=.3), nombre=nom, detalle=1, uv=2)

    # ---------- jabón ----------
    jabon = K.material('jabon', lambda N: dict(color=N.mezcla(N.rango(N.ruido(22, 3, .6), .35, .68, 0, .5), lin(0x9fcfae), lin(0xc4e4cb)), rug=.38))
    def pan(z, a, b):
        out = []
        for i in range(8):
            g = 2 * pi * (i + .5) / 8; c, s = cos(g), sin(g); r = (abs(c / a) ** 2.8 + abs(s / b) ** 2.8) ** (-1 / 2.8)
            out.append((r * c, r * s, z))
        return out
    K.loft([pan(0, .037, .024), pan(.006, .042, .028), pan(.017, .042, .028), pan(.024, .032, .020)], jabon,
           en=(-.170, .165, ZB - .0005), rot=(0, 0, 14), nombre='jabon', suave=70, uv=1.0, detalle=1)

    K.vista('griferia', (.38, -.30, 1.22), (-.03, .12, .91), 32)
    K.vista('pileta', (0, -.55, 1.40), (0, -.01, .80), 38)
    K.vista('perfil', (2.0, -.05, .80), (0, 0, .55), 34)
    K.vista('bajo', (.75, -1.0, .35), (0, .04, .58), 36)
