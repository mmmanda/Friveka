# Lavatorio de loza con columna. Cuenco y cuerpo en una sola malla (vientre, borde redondeado, repisa de grifería
# y pileta cóncava), columna entallada con pie, monocomando cromado, sopapa, rebosadero y pan de jabón. Pared en +Y.
from kit import *

def modelo(K):
    ZB = .850                                   # borde superior de la loza
    CY = -.035                                  # centro de la pileta
    K.fuerza_ao = .55                           # loza esmaltada: sombra propia suave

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
        # rebosadero: ojal oscuro con arandela cromada en la pared trasera de la pileta (proyectado sobre X-Z)
        ex = N.mat('DIVIDE', o[0], .0165); ez = N.mat('DIVIDE', N.mat('SUBTRACT', o[2], .815), .0085)
        d = N.mat('SQRT', N.mat('ADD', N.mat('MULTIPLY', ex, ex), N.mat('MULTIPLY', ez, ez)))
        atras = N.mat('MULTIPLY', N.mat('GREATER_THAN', o[1], .03), N.mat('LESS_THAN', o[1], .125))
        aro = N.mat('MULTIPLY', N.rango(d, 1.35, 1.55, 1, 0), atras); hueco = N.mat('MULTIPLY', N.rango(d, .8, .95, 1, 0), atras)
        col = N.mezcla(aro, col, lin(0xaeb3b8)); col = N.mezcla(hueco, col, lin(0x202326))
        # junta entre la pileta y la columna
        junta = N.rango(N.mat('ABSOLUTE', N.mat('SUBTRACT', o[2], .652)), .002, .006, 1, 0)
        col = N.mezcla(N.mat('MULTIPLY', junta, .5), col, lin(0x8c8a84))
        cromado = N.mat('MULTIPLY', aro, N.mat('SUBTRACT', 1, hueco))
        return dict(color=col, rug=N.mat('ADD', .12, N.mat('MULTIPLY', hueco, .5)), metal=cromado)
    blanco = K.material('loza', loza)
    cromo = K.metal('cromo')

    # ángulos de las secciones: más juntos en las esquinas traseras
    G = [0, 6, 13, 22, 31, 38, 45, 54, 66, 78, 90]
    G = G + [180 - a for a in G[::-1][1:]] + [191, 202, 213, 224, 235, 247, 259, 270, 281, 293, 305, 316, 327, 338, 349]
    def aro(z, a, yf, yb, cy, nf=2.3, nb=7):
        """sección: medio ancho a, frente yf, fondo yb (absolutos), centro cy; exponentes de superelipse delante/detrás"""
        out = []
        for g in G:
            c, s = cos(radians(g)), sin(radians(g)); b = (yb - cy) if s > 0 else (cy - yf); n = nb if s > 1e-6 else nf
            r = (abs(c / a) ** n + abs(s / b) ** n) ** (-1 / n); out.append((r * c, cy + r * s, z))
        return out

    # boca superior de la columna: la pileta arranca exactamente sobre este polígono (unión sin cruces)
    GB = G; G = list(range(0, 360, 30))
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
        aro(.752, .262, -.200, .236, .030, 2.3, 5),
        aro(.795, .290, -.226, .240, .020, 2.3, 6),
        aro(.828, .299, -.238, .240, .020),
        aro(.844, .300, -.240, .240, .020),
        aro(ZB, .293, -.233, .236, .020),
        # borde interior de la pileta
        aro(ZB, .238, -.197, .108, CY, 2.3, 3.6),
        aro(.842, .229, -.189, .099, CY, 2.3, 3.4),
        aro(.800, .207, -.171, .082, CY, 2.3, 3),
        aro(.752, .163, -.141, .058, CY, 2.2, 2.6),
        aro(.729, .095, -.100, .022, CY, 2, 2),
        aro(.722, .033, CY - .033, CY + .033, CY, 2, 2),
    ]
    forrar(cu[:8], blanco, 3, nombre='vientre', suave=55, uv=.9)
    forrar(cu[7:], blanco, 2, nombre='cuenco', suave=55, uv=1.1)

    # ---------- columna entallada con pie ----------
    G = list(range(0, 360, 30))
    forrar([col(0, .128, -.040, .190), col(.022, .126, -.038, .189), col(.050, .104, -.018, .176),
            col(.200, .084, -.004, .165), col(.420, .078, .000, .162), col(.570, .088, -.012, .172), boca],
           blanco, 2, nombre='columna', suave=55, uv=.75)

    # ---------- sopapa ----------
    K.torno([(.037, .7224), (.032, .7272), (.024, .7230), (.019, .7260), (0, .7295)],
            (0, CY, 0), cromo, seg=10, nombre='sopapa', suave=60, detalle=1, uv=.9)

    # ---------- monocomando ----------
    FY = .168
    K.torno([(.031, ZB - .001), (.030, ZB + .006), (.0235, ZB + .009), (.0215, .930), (.0235, .934), (.0235, .962), (.018, .971), (0, .974)],
            (0, FY, 0), cromo, seg=12, nombre='grifo', suave=50, uv=1.1)
    pico = curvar([(0, FY - .012, .905), (0, .072, .937), (0, .050, .905)], .030, 2)
    K.cano(pico, .0135, cromo, seg=8, tapas=False, nombre='pico', suave=60, uv=1.1)
    d = (Vector(pico[-1]) - Vector(pico[-2])).normalized(); p = Vector(pico[-1])
    K.cano([p - d * .004, p + d * .012], .0150, cromo, seg=8, nombre='aireador', detalle=1, uv=.8)
    # palanca: paleta que nace en la tapa y sube hacia el frente
    def sec(y, z, w, h): return [(x, y + dz * -.45, z + dz) for x, dz in ((w, -h * .4), (w, h * .4), (w * .6, h), (-w * .6, h), (-w, h * .4), (-w, -h * .4), (-w * .6, -h), (w * .6, -h))]
    K.loft([sec(FY + .016, .976, .015, .008), sec(FY - .014, .989, .017, .0095), sec(.120, 1.012, .0135, .0070), sec(.080, 1.036, .0170, .0065), sec(.070, 1.042, .012, .0045)],
           cromo, nombre='palanca', suave=50, uv=1.0)
    punto = K.material('indicador', lambda N: dict(color=N.mezcla(N.rango(N.xyz(N.pos())[0], -.001, .001), lin(0x1f62c4), lin(0xc4281f)), rug=.3))
    K.solo_relieve(K.cil(.0075, .003, (0, FY - .0232, .948), punto, eje='Y', seg=10, b=0, nombre='punto'))

    # ---------- jabón ----------
    jabon = K.material('jabon', lambda N: dict(color=N.mezcla(N.rango(N.ruido(22, 3, .6), .35, .68, 0, .5), lin(0x9fcfae), lin(0xc4e4cb)), rug=.38))
    def pan(z, a, b):
        out = []
        for i in range(10):
            g = 2 * pi * (i + .5) / 10; c, s = cos(g), sin(g); r = (abs(c / a) ** 2.8 + abs(s / b) ** 2.8) ** (-1 / 2.8)
            out.append((r * c, r * s, z))
        return out
    K.loft([pan(0, .037, .024), pan(.006, .042, .028), pan(.017, .042, .028), pan(.024, .032, .020)], jabon,
           en=(-.170, .165, ZB - .0005), rot=(0, 0, 14), nombre='jabon', suave=70, uv=1.0, detalle=1)

    K.vista('griferia', (.38, -.30, 1.22), (-.03, .12, .91), 32)
    K.vista('pileta', (0, -.55, 1.40), (0, -.01, .80), 38)
    K.vista('perfil', (2.0, -.05, .80), (0, 0, .55), 34)
    K.vista('bajo', (.75, -1.0, .35), (0, .04, .58), 36)
