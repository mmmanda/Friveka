# Sillón de dos cuerpos: bastidor tapizado, brazos enrollados, almohadones sueltos con vivo cosido y patas cónicas de madera.
# Se modela la mitad derecha y se espeja. Cada tapizado tiene una versión fina (arrugas, vivos, tensión de costuras) que solo se hornea.
from kit import *
from mathutils import noise

# ---------- utilidades de malla ----------
def mezclar(a, b, t): return a + (b - a) * t
def paso(a, b, x): t = max(0., min(1., (x - a) / (b - a))); return t * t * (3 - 2 * t)
def fino(L, n):
    """parte cada tramo de una lista de líneas en n"""
    return [mezclar(a, b, i / n) for a, b in zip(L, L[1:]) for i in range(n)] + [L[-1]]
def ru(x, y, z): return noise.noise(Vector((x, y, z)))
def cerca(L, valores, largo):
    """agrega líneas finas a los lados de cada costura (largo = metros que mide una unidad del parámetro)"""
    S = set(L) | {v + sg * d / largo for v in valores for d in (0, .0025, .005, .0075, .01, .0135, .018) for sg in (-1, 1)}
    out = []
    for v in sorted(S):
        if L[0] <= v <= L[-1] and (not out or v - out[-1] > .0008 / largo): out.append(v)
    out[-1] = L[-1]; return out

class Piel:
    """malla hecha de parches (grillas); cada parche es una isla de textura en metros, los bordes comunes se sueldan"""
    def __init__(s, entera=False): s.V, s.M, s.F, s.U, s.k, s.n, s.entera = [], [], [], [], {}, 0, entera
    def parche(s, f, us, vs, esc=1, quita=None):
        G = [[f(u, v) for u in us] for v in vs]; P = [[Vector(g[0]) for g in r] for r in G]; nu, nv = len(us), len(vs); X, Y = [0], [0]
        for i in range(1, nu): X.append(X[-1] + sum((P[j][i] - P[j][i - 1]).length for j in range(nv)) / nv)
        for j in range(1, nv): Y.append(Y[-1] + max((P[j][i] - P[j - 1][i]).length for i in range(nu)))
        I = []
        for r in G:
            fila = []
            for p, m in r:
                q = tuple(round(c * 2e4) for c in p)
                if q not in s.k: s.k[q] = len(s.V); s.V.append(tuple(p)); s.M.append(m)
                fila.append(s.k[q])
            I.append(fila)
        s.n += 1; o = 7 * s.n
        for j in range(nv - 1):
            for i in range(nu - 1):
                if quita and not s.entera and quita((P[j][i] + P[j + 1][i + 1] + P[j][i + 1] + P[j + 1][i]) / 4): continue
                c, u = [], []
                for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
                    if I[b][a] not in c: c.append(I[b][a]); u.append((X[a] * esc + o, Y[b] * esc))
                if len(c) > 2: s.F.append(c); s.U.append(u)
    def limpia(s):
        us = sorted({i for f in s.F for i in f}); n = {a: b for b, a in enumerate(us)}; s.V = [s.V[i] for i in us]; s.M = [s.M[i] for i in us]; s.F = [[n[i] for i in f] for f in s.F]
    def mover(s, d):
        """desplaza cada vértice d(m, p) metros sobre su normal"""
        me = bpy.data.meshes.new('t'); me.from_pydata(s.V, [], s.F); N = [v.normal.copy() for v in me.vertices]; bpy.data.meshes.remove(me); s.V = [tuple(Vector(p) + n * d(m, p)) for p, n, m in zip(s.V, N, s.M)]

def tapizar(K, arma, mat, arrugas, nombre, uv=1.0, n=(5, 5), costura=None):
    """arma(q, n, m) llena una Piel; devuelve la pieza de juego con su versión fina para hornear.
    costura(m, p) -> (distancia en m al vivo, distancia a la costura hundida)"""
    b = Piel(); arma(b, 1, 1); b.limpia(); o = K.pieza(b.V, b.F, mat, uvs=b.U, nombre=nombre, suave=80, uv=uv)
    a = Piel(True); arma(a, *n); a.limpia()
    D = [costura(m, p) if costura else (9, 9) for m, p in zip(a.M, a.V)]
    V = [math.exp(-(d / .0050) ** 2) for d, _ in D]; S = [min(1, math.exp(-((d - .0105) / .0042) ** 2) + math.exp(-(e / .0055) ** 2)) for d, e in D]
    P = {p: i for i, p in enumerate(a.V)}; liso_ = a.V[:]
    a.mover(lambda m, p: arrugas(m, p) + .0046 * V[P[tuple(p)]] - .0028 * S[P[tuple(p)]])
    f = K.pieza(a.V, a.F, mat, uvs=a.U, nombre=nombre + '_fina', suave=180)
    assert len(f.data.vertices) == len(V), (nombre, len(f.data.vertices), len(V))
    for nom, val in (('vivo', V), ('surco', S)): f.data.attributes.new(nom, 'FLOAT', 'POINT').data.foreach_set('value', val)
    K.version_alta(o, f); K.espejo(o); return o

# ---------- caja blanda: a, b, c en -1..1; c = cara de apoyo del cuerpo ----------
class Blando:
    def __init__(s, centro, inc, h, r, forma): s.c = Vector(centro); t = radians(inc); s.B = (Vector((1, 0, 0)), Vector((0, cos(t), -sin(t))), Vector((0, sin(t), cos(t)))); s.h = h; s.r = r; s.f = forma
    def __call__(s, a, b, c):
        p = [a * s.h[0], b * s.h[1], c * s.h[2]]; q = [max(-(h - s.r), min(h - s.r, v)) for v, h in zip(p, s.h)]; d = Vector([x - y for x, y in zip(p, q)]); d = d.normalized() * s.r if d.length > 1e-9 else d; p = Vector(q) + d
        p += Vector(s.f(a, b, c)); return (s.c + s.B[0] * p.x + s.B[1] * p.y + s.B[2] * p.z, (a, b, c))
    def lineas(s, eje, n, desde=-1):
        """líneas de la grilla: dos por canto redondeado y n tramos en el paño"""
        e = 1 - s.r / s.h[eje]; m = 1 - s.r * .42 / s.h[eje]; i = [mezclar(-e if desde < 0 else 0, e, k / n) for k in range(n + 1)]; return ([-1, -m] if desde < 0 else []) + i + [m, 1]

def modelo(K):
    K.jaula = .012; K.fuerza_ao = .72
    def lino(N, a=lin(0xffffff)):
        """tejido de tapicería jaspeado: hilos cruzados irregulares, pelusa y el vivo cosido de las costuras"""
        h1 = N.ruido(1, 2, .6, 0, N.coord((24, 135, 135))); h2 = N.ruido(1, 2, .6, 0, N.coord((135, 24, 24))); j = N.ruido(75, 1, .5); m = N.ruido(4.5, 3, .55); h = N.mat('ADD', h1, h2)
        col = N.mezcla(N.rango(h, .80, 1.18, .32, 0), a, mezcla(a, (0, 0, 0), .55)); col = N.mezcla(N.rango(j, .56, .70, 0, .17), col, mezcla(a, (0, 0, 0), .55)); col = N.mezcla(N.rango(m, .35, .7, 0, .08), col, mezcla(a, (0, 0, 0), .4))
        def atr(nom): q = N.n('Attribute', attribute_name=nom); return q.outputs['Fac' if 'Fac' in q.outputs else 'Factor']
        col = N.mezcla(N.mat('MULTIPLY', atr('vivo'), .85), col, (1, 1, 1)); col = N.mezcla(N.mat('MULTIPLY', atr('surco'), .40), col, mezcla(a, (0, 0, 0), .7))
        return dict(color=col, rug=N.rango(m, .3, .7, .86, .95), tinte=1, relieve=h, prof=.0013)
    tela = K.material('lino', lino)
    madera = K.madera(0x9a6a3c, eje='Z', brillo=.38); negro = K.liso(0x17181a, .95)

    # --- brazos enrollados: paño recto, cuello y rollo que sobresale, de adelante hacia atrás
    YF, YB, ZB, ALTO, XC, R = -.442, .402, .135, .640, .9905, .026
    DENTRO = [(.0970, ZB), (.0968, .298), (.0962, .448), (.0915, .490), (.1000, .513), (.1046, .550), (.1015, .592), (.0870, .624), (.0500, .6375)]
    FUERA = [(.0850, ZB), (.0856, .298), (.0852, .442), (.0790, .488), (.0955, .510), (.1086, .548), (.1052, .592), (.0870, .624), (.0500, .6375)]
    PERF = [(XC - x, 0, z) for x, z in DENTRO] + [(XC, 0, ALTO)] + [(XC + x, 0, z) for x, z in FUERA[::-1]]
    NP = len(PERF); TOPE = NP - 1; CUELLO = (3, TOPE - 3); FC = suave(PERF, 16)
    def seccion(s, d):
        """s 0..TOPE: abajo adentro -> rollo -> abajo afuera; d = cuánto se achica hacia adentro"""
        k = max(0, min(len(FC) - 1, s * 16)); i = min(int(k), len(FC) - 2); t = k - i; x, _, z = (mezclar(FC[i][q], FC[i + 1][q], t) for q in range(3))
        tx, _, tz = (FC[min(len(FC) - 1, i + 3)][q] - FC[max(0, i - 2)][q] for q in range(3)); l = hypot(tx, tz)
        if d: x += tz / l * d; z -= tx / l * d
        return x, max(ZB, z)
    def corona(y, z): return .007 * paso(.4, .56, z) * (1 - (y / .43) ** 2)
    def armar_brazo(p, n, m):
        S = fino(list(range(NP)), n); T = fino([0, .5, 1], n); Y = fino([YF + R, -.24, .03, .27, YB - R], m * (1 if m == 1 else 2))
        if n > 1: S = cerca(cerca(S, CUELLO, .042), [.135, TOPE - .135], .163); T = cerca(T, [.5], R * pi / 2)
        E = [(YF + R * (1 - cos(t * pi / 2)), R * (1 - sin(t * pi / 2)), 1 - t) for t in T] + [(y, 0, 0) for y in Y[1:-1]] + [(YB - R * (1 - cos(t * pi / 2)), R * (1 - sin(t * pi / 2)), 1 - t) for t in T[::-1]]
        def f(s, i): y, d, e = E[i]; x, z = seccion(s, d); return (x, y, z + corona(y, z)), (s, y, e)
        p.parche(f, S, range(len(E)), 1, lambda c: c.x < .93 and c.z < .29 and c.y > -.34)
        medio = [s for s in S if s <= TOPE / 2 + 1e-6]
        for y, sg, esc in ((YF, 1, 1), (YB, -1, .55)):
            def g(u, j):
                i = 0 if sg > 0 else len(E) - 1; a, b = f(medio[j], i)[0], f(TOPE - medio[j], i)[0]; q = u if sg > 0 else 1 - u; z = mezclar(a[2], b[2], q)
                h = sin(pi * q) * sin(pi * max(0, min(1, (z - ZB) / (ALTO - ZB))) ** .8) * .009 * min(1, abs(b[0] - a[0]) / .09) # sin panza donde las dos orillas se juntan
                return (mezclar(a[0], b[0], q), y - sg * h, z), (q, y, 9)
            p.parche(g, fino([0, .5, 1], n), range(len(medio)), esc)
    def arruga_brazo(m, p):
        x, y, z = p; e = min(y - YF, YB - y); lomo = paso(.49, .6, z)
        if m[2] == 9: return .0015 * ru(x * 9, z * 7, 3)
        q = .0035 * ru(x * 5, y * 5, z * 5) + .0050 * lomo * ru(x * 3, y * 13, z * 3 + 5) * paso(0, .08, e)
        return q + .0045 * math.exp(-e / .045) * paso(.02, .04, e) * ru(m[0] * 3, y * 6, 8) + .003 * math.exp(-max(0, .31 - y) / .05) * lomo * ru(x * 22, y * 9, 1)
    def cose_brazo(m, p):
        s, y, e = m
        if e == 9: return 9, 9
        dv = min(abs(e - .5) * R * pi / 2 if e > 0 else 9, abs(p[2] - .157))
        ds = min(abs(s - c) for c in CUELLO) * .042 if min(y - YF, YB - y) > .012 else 9
        return dv, ds
    tapizar(K, armar_brazo, tela, arruga_brazo, 'brazo', n=(6, 8), costura=cose_brazo)

    # --- bastidor del respaldo: panel acolchado que asoma detrás de los almohadones y muere dentro de los brazos
    def f_resp(a, b, c): k = (1 - a ** 4) * (1 - b ** 4); return (0, max(0, b) * (.010 * (1 - a * a) - .050 * max(0, (a - .80) / .20) ** 2), (.006 if c < 0 else -.004) * -k if abs(c) > .3 else 0)
    resp = Blando((0, .3535, .517), 0, (1.012, .382, .078), .062, f_resp)
    resp.B = (Vector((1, 0, 0)), Vector((0, sin(radians(2.6)), cos(radians(2.6)))), Vector((0, -cos(radians(2.6)), sin(radians(2.6)))))
    def armar_resp(p, n, m):
        A, B, C = fino(sorted(resp.lineas(0, 3, 0) + [.86]), n), fino(resp.lineas(1, 3), n), fino([-1, -.6, .6, 1], n)
        if n > 1: A = cerca(A, [1], 1.012); B = cerca(B, [-.935, 1], .382); C = cerca(C, [-1], .078)
        cam = [(b, 1) for b in B if b > -.2] + [(1, c) for c in C[::-1][1:]] + [(b, -1) for b in B[::-1][1:]]
        p.parche(lambda a, j: resp(a, *cam[j]), A, range(len(cam)), .75, lambda q: q.y < .345 and q.x < .70 and q.z < .70)
        p.parche(lambda b, c: resp(1, b, c), B, C, .75, lambda q: q.z < .3 and q.y < .39)
    def cose_resp(m, p):
        a, b, c = m
        if c < -.999: return min((1 - abs(a)) * 1.012, (1 - b) * .382 if b > 0 else 9, abs(p[2] - .157)), 9
        if a > .999 or b > .999: return (1 + c) * .078, 9
        return 9, 9
    tapizar(K, armar_resp, tela, lambda m, p: .0026 * ru(p[0] * 4, p[1] * 4, p[2] * 4) + .0018 * math.exp(-abs(1 - m[1]) * .38 / .05) * ru(p[0] * 24, 3, p[2] * 5), 'respaldo', uv=.72, n=(5, 5), costura=cose_resp)

    # --- zócalo delantero entre brazos y fondo oscuro
    Zs = [(-.392, .135), (-.404, .1375), (-.412, .147), (-.416, .20), (-.413, .262), (-.400, .296)]
    def armar_zocalo(p, n, m):
        Q = suave([(0, y, z) for y, z in Zs], n) if n > 1 else [(0, y, z) for y, z in Zs]
        if n > 1: Q = sorted(Q + [(0, mezclar(-.404, -.414, k / 8), .139 + .034 * k / 8) for k in range(9)], key=lambda q: q[2])
        p.parche(lambda x, j: ((x, Q[j][1], Q[j][2]), (x, j, 0)), fino([0, .31, .62, .93], n * 3), range(len(Q)))
    tapizar(K, armar_zocalo, tela, lambda m, p: .0024 * ru(p[0] * 6, 1, p[2] * 9) + .0014 * ru(p[0] * 26, 5, p[2] * 5) * paso(.2, .28, p[2]), 'zocalo', n=(4, 4), costura=lambda m, p: (abs(p[2] - .157), 9))
    K.pieza([(-1.082, -.404, .141), (1.082, -.404, .141), (1.082, .418, .141), (-1.082, .418, .141)], [(0, 3, 2, 1)], negro, nombre='fondo', uv=.1, uvs=[[(0, 0), (0, .8), (2.1, .8), (2.1, 0)]])
    lecho = [(-.401, .294), (.262, .325), (.302, .76)] # tela oscura bajo los almohadones: es lo que se ve por las juntas
    K.pieza([(x, y, z) for y, z in lecho for x in (-.92, .92)], [(0, 1, 3, 2), (2, 3, 5, 4)], K.liso(0xc4c3bf, .95, tinte=1), nombre='lecho', uv=.12)

    # --- almohadones: paño de arriba abombado, faja lateral y vivo en la costura
    def abombe(a, b, e=2.4, k=.72): return (max(0, 1 - abs(a) ** e) * max(0, 1 - abs(b) ** e)) ** k
    def f_asiento(a, b, c):
        up = max(0, c); z = up * (.054 * abombe(a, b, 2.4, .62) * (1 - .55 * paso(.25, .8, b)) - .026 * math.exp(-(a * a / .22 + (b + .18) ** 2 / .18))); g = 1 - .45 * c * c
        return (.006 * min(0, a) * abs(a) ** 3 * (1 - b * b) * g, .012 * b * abs(b) ** 3 * (1 - a * a) * g, z)
    asi = Blando((.4548, -.135, .371), 0, (.4532, .295, .083), .034, f_asiento)
    def f_cojin(a, b, c):
        up = max(0, c); lum = 1 + .30 * math.exp(-((b + .45) / .38) ** 2); z = up * (.070 * abombe(a, b, 2.3, .60) * lum - .010 * math.exp(-(a * a / .22 + (b - .25) ** 2 / .10))); g = 1 - .4 * c * c
        return (.006 * min(0, a) * abs(a) ** 3 * (1 - b * b) * g, .017 * b * abs(b) ** 3 * (1 - a * a) * g - .008 * paso(.5, 1, abs(a)) * paso(.5, 1, b), z - (.02 * abombe(a, b) if c < -.5 else 0))
    coj = Blando((.4548, .2225, .7030), 0, (.4532, .2810, .072), .038, f_cojin); T = radians(11); coj.B = (Vector((1, 0, 0)), Vector((0, sin(T), cos(T))), Vector((0, -cos(T), sin(T))))
    def armar_asiento(p, n, m):
        A, B, C = fino(asi.lineas(0, 4), n), fino(asi.lineas(1, 3), n), fino([-1, -.6, .6, 1], n)
        if n > 1: A = cerca(A, [-1, 1], .4532); B = cerca(B, [-1, 1], .295); C = cerca(C, [-1, 1], .083)
        cam = [(-1, c) for c in C] + [(b, 1) for b in B[1:]] # frente y tapa: un solo paño de textura
        p.parche(lambda a, j: asi(a, *cam[j]), A, range(len(cam)), 1, lambda q: q.y > .2)
        p.parche(lambda b, c: asi(-1, -b, c), B, C, .8, lambda q: q.y > .2 or (q.y > -.36 and q.z < .36))
    def armar_cojin(p, n, m):
        A, B, C = fino(coj.lineas(0, 4), n), fino(coj.lineas(1, 4), n), fino([-1, -.55, .55, 1], n)
        if n > 1: A = cerca(A, [-1, 1], .4532); B = cerca(B, [-1, 1], .281); C = cerca(C, [-1, 1], .072)
        cam = [(-1, c) for c in C if c > -.6] + [(b, 1) for b in B[1:]] + [(1, c) for c in C[::-1][1:]] + [(b, -1) for b in B[::-1][1:] if b > .0]
        p.parche(lambda a, j: coj(a, *cam[j]), A, range(len(cam)))
        for l in (-1, 1): p.parche(lambda b, c: coj(l, b * l, c), B, C, .85, lambda q: q.z < .44 or (q.y > .33 and q.z < .80))
    def cose(h):
        def d(m, p):
            a, b, c = m
            if abs(c) > .999: return min((1 - abs(a)) * h[0], (1 - abs(b)) * h[1]), 9
            return (1 - abs(c)) * h[2], 9
        return d
    def arrugar(h, sem, plano, fuerza=1):
        """tensión en las costuras, abanico de pliegues en las esquinas y ondas del relleno"""
        def d(m, p):
            a, b, c = m; dx, dy = (1 - abs(a)) * h[0], (1 - abs(b)) * h[1]; e = min(dx, dy); x, y = a * h[0], b * h[1]; q = .0060 * ru(x * 6 + sem, y * 6, c * 2)
            if c > .97:
                o = max(0, e - .006); q += .0062 * fuerza * paso(0, .02, o) * math.exp(-o / .042) * ru((x if dy < dx else y) * 27 + sem, o * 9, 7 * (dy < dx))
                r = hypot(dx, dy); an = atan2(dy, dx); q += .0100 * fuerza * math.exp(-r / .085) * paso(.012, .05, r) * sin(an * 9 + 2.2 * ru(x * 9, y * 9, sem) + sem)
                q += .0085 * fuerza * plano(a, b, x, y) * paso(0, .06, e)
            else: q += .0030 * fuerza * (1 - c * c) * ru((x if dy < dx else y) * 22 + sem, 4, c * .8)
            return q
        return d
    # el asiento se marca hacia el centro (uso); el respaldo hace pliegues en arco abajo, donde apoya
    tapizar(K, armar_asiento, tela, arrugar(asi.h, 1.7, lambda a, b, x, y: ru(x * 5 + 3, y * 13 + 2.5 * x * x, 2) * paso(1, .3, abs(a))), 'asiento', uv=1.2, n=(5, 5), costura=cose(asi.h))
    tapizar(K, armar_cojin, tela, arrugar(coj.h, 4.1, lambda a, b, x, y: 1.5 * ru(x * 3.2 + 9, y * 15 - 9 * x * x, 6) * paso(.5, -.6, b)), 'cojin', uv=1.15, n=(5, 5), costura=cose(coj.h))
    # --- patas cónicas de madera, abiertas hacia las esquinas
    def aro(z, r, n=10): t = z / .146; return [(.958 + .034 * (1 - t) + r * cos(2 * pi * i / n), -.328 - .034 * (1 - t) + r * sin(2 * pi * i / n), z) for i in range(n)]
    pa = K.loft([aro(0, .017), aro(.146, .038)], madera, tapas=False, nombre='pata', suave=50, uv=1.1); K.espejo(pa, 'X'); K.espejo(pa, 'Y')

    K.vista('jugador', (1.5, -2.3, 1.7), (0, 0, .45), 40)
    K.vista('brazo', (1.9, -1.3, .85), (.85, -.2, .42), 36)
    K.vista('almohadones', (.25, -1.35, 1.25), (.15, .05, .55), 45)
    K.vista('atras', (1.7, 2.2, 1.5), (0, 0, .5), 40)
