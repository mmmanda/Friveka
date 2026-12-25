# Sillón de dos cuerpos: bastidor tapizado, brazos de lomo redondo, almohadones sueltos con vivo cosido y patas cónicas de madera.
# Se modela la mitad derecha y se espeja. Cada tapizado tiene una versión fina (arrugas, tensión de costuras) que solo se hornea.
from kit import *
from mathutils import noise

# ---------- utilidades de malla ----------
def mezclar(a, b, t): return a + (b - a) * t
def paso(a, b, x): t = max(0., min(1., (x - a) / (b - a))); return t * t * (3 - 2 * t)
def fino(L, n):
    """parte cada tramo de una lista de líneas en n"""
    return [mezclar(a, b, i / n) for a, b in zip(L, L[1:]) for i in range(n)] + [L[-1]]
def ru(x, y, z): return noise.noise(Vector((x, y, z)))

class Piel:
    """malla hecha de parches (grillas); cada parche es una isla de textura en metros, los bordes comunes se sueldan"""
    def __init__(s): s.V, s.M, s.F, s.U, s.k, s.n = [], [], [], [], {}, 0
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
                if quita and quita((P[j][i] + P[j + 1][i + 1] + P[j][i + 1] + P[j + 1][i]) / 4): continue
                c, u = [], []
                for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
                    if I[b][a] not in c: c.append(I[b][a]); u.append((X[a] * esc + o, Y[b] * esc))
                if len(c) > 2: s.F.append(c); s.U.append(u)
    def limpia(s):
        us = sorted({i for f in s.F for i in f}); n = {a: b for b, a in enumerate(us)}; s.V = [s.V[i] for i in us]; s.M = [s.M[i] for i in us]; s.F = [[n[i] for i in f] for f in s.F]
    def mover(s, d):
        """desplaza cada vértice d(m, p) metros sobre su normal"""
        me = bpy.data.meshes.new('t'); me.from_pydata(s.V, [], s.F); N = [v.normal.copy() for v in me.vertices]; bpy.data.meshes.remove(me); s.V = [tuple(Vector(p) + n * d(m, p)) for p, n, m in zip(s.V, N, s.M)]

def tapizar(K, arma, mat, arrugas, nombre, uv=1.0, n=(5, 5)):
    """arma(q, fina) llena una Piel; devuelve la pieza de juego con su versión fina para hornear"""
    b = Piel(); arma(b, 1, 1); b.limpia(); o = K.pieza(b.V, b.F, mat, uvs=b.U, nombre=nombre, suave=80, uv=uv)
    a = Piel(); arma(a, *n); a.limpia(); a.mover(arrugas); K.version_alta(o, K.pieza(a.V, a.F, mat, uvs=a.U, nombre=nombre + '_fina', suave=180)); K.espejo(o); return o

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
    K.jaula = .011
    def lino(N, a=lin(0xf4f3f0)):
        """tejido liso de tapicería: hilos cruzados irregulares, mezcla suave y pelusa"""
        h1 = N.ruido(1, 2, .6, 0, N.coord((26, 210, 210))); h2 = N.ruido(1, 2, .6, 0, N.coord((210, 26, 26))); m = N.ruido(4, 3, .55); h = N.mat('ADD', h1, h2)
        col = N.mezcla(N.rango(h, .78, 1.2, .34, 0), a, mezcla(a, (0, 0, 0), .55)); col = N.mezcla(N.rango(m, .35, .7, 0, .12), col, mezcla(a, (0, 0, 0), .4)); return dict(color=col, rug=N.rango(m, .3, .7, .86, .95), tinte=1, relieve=h, prof=.0012)
    tela = K.material('lino', lino); vivo = K.material('vivo', lambda N: lino(N, lin(0xd9d8d5)))
    madera = K.madera(0x9a6a3c, eje='Z', brillo=.38); negro = K.liso(0x17181a, .95)

    # --- brazos: sección de lomo redondo que corre de adelante hacia atrás, con frente de paño recto y vivo
    YF, YB, ZB, ZR, ALTO, XC, R = -.442, .402, .135, .515, .640, .9905, .026
    def seccion(s, d):
        """s 0..1: abajo adentro -> lomo -> abajo afuera; d = cuánto se achica hacia adentro"""
        q = abs(2 * s - 1); lado = -1 if s < .5 else 1; w = .1
        if q > .36: t = (1 - q) / .64; return XC + lado * (w - d - .006 * (1 - t) + .0085 * sin(t * pi / 2)), ZB + (ZR - ZB) * t
        a = q / .36 * pi / 2; e = 2 / 2.25; return XC + lado * (w - d + .0085) * abs(sin(a)) ** e, ZR + (ALTO - ZR - d) * abs(cos(a)) ** e
    def armar_brazo(p, n, m):
        S = fino([0, .19, .32, .355, .39, .425, .46, .5, .54, .575, .61, .645, .68, .81, 1], n); T = fino([0, .5, 1], n); Y = fino([YF + R, -.34, -.12, .10, .28, YB - R], m * 3)
        E = [(YF + R * (1 - cos(t * pi / 2)), R * (1 - sin(t * pi / 2)), 1 - t) for t in T] + [(y, 0, 0) for y in Y[1:-1]] + [(YB - R * (1 - cos(t * pi / 2)), R * (1 - sin(t * pi / 2)), 1 - t) for t in T[::-1]]
        def f(s, i): y, d, e = E[i]; x, z = seccion(s, d); return (x, y, z + .007 * paso(.4, .56, z) * (1 - (y / .43) ** 2)), (s, y, e)
        p.parche(f, S, range(len(E)), 1, lambda c: c.x < .93 and c.z < .35 and c.y > -.34)
        M = len(S) // 2
        for y, sg, esc in ((YF, 1, 1), (YB, -1, .55)):
            def g(u, j):
                a, b = f(S[j], 0 if sg > 0 else len(E) - 1)[0], f(S[len(S) - 1 - j], 0 if sg > 0 else len(E) - 1)[0]; q = u if sg > 0 else 1 - u; h = sin(pi * q) * sin(pi * min(1, (a[2] - ZB) / (ALTO - ZB)) ** .8) * .008
                return (mezclar(a[0], b[0], q), y - sg * h, a[2]), (q, y, 9)
            p.parche(g, fino([0, .5, 1], n), range(M + 1), esc)
    def arruga_brazo(m, p):
        x, y, z = p; e = min(y - YF, YB - y); lomo = paso(.45, .6, z)
        if m[2] == 9: return .0016 * ru(x * 9, z * 7, 3)
        q = .0045 * ru(x * 5, y * 5, z * 5) + .0060 * lomo * ru(x * 3, y * 13, z * 3 + 5) * paso(0, .08, e)
        return q + .0050 * math.exp(-e / .045) * paso(0, .012, e) * ru(m[0] * 34, y * 6, 8) + .003 * math.exp(-max(0, .31 - y) / .05) * lomo * ru(x * 22, y * 9, 1)
    tapizar(K, armar_brazo, tela, arruga_brazo, 'brazo', n=(4, 4))
    borde = []
    for i in range(61): s = mezclar(.0, 1, i / 60); x, z = seccion(s, R * .293); borde.append((x, YF + R * .293, z + .003 * paso(.4, .56, z)))
    vv = K.cano([(x - (x - XC) * .02, y + .0022, z - .002) for x, y, z in borde], .0078, vivo, seg=8, nombre='vivo_brazo'); K.solo_relieve(vv)
    lomo = [seccion(s, 0) for s in (.715,)][0]; K.solo_relieve(K.cano([(lomo[0] - .0016, y, lomo[1]) for y in fino([YF + R, YB - R], 12)], .0042, vivo, seg=8, nombre='costura_brazo'))

    # --- bastidor del respaldo: panel acolchado que asoma detrás de los almohadones y muere dentro de los brazos
    def f_resp(a, b, c): k = (1 - a ** 4) * (1 - b ** 4); return (0, max(0, b) * (.010 * (1 - a * a) - .050 * max(0, (a - .80) / .20) ** 2), (.006 if c < 0 else -.004) * -k if abs(c) > .3 else 0)
    resp = Blando((0, .3535, .517), 88 - 180 + 0, (1.012, .382, .078), .046, f_resp)
    resp.B = (Vector((1, 0, 0)), Vector((0, sin(radians(2.6)), cos(radians(2.6)))), Vector((0, -cos(radians(2.6)), sin(radians(2.6)))))
    def armar_resp(p, n, m):
        A, B, C = fino(sorted(resp.lineas(0, 3, 0) + [.86]), n), fino(resp.lineas(1, 3), n), fino([-1, -.75, -.41, .41, .75, 1], n)
        cam = [(b, 1) for b in B if b > -.2] + [(1, c) for c in C[::-1][1:]] + [(b, -1) for b in B[::-1][1:]]
        p.parche(lambda a, j: resp(a, *cam[j]), A, range(len(cam)), .75, lambda q: q.y < .345 and q.x < .80 and q.z < .70)
        p.parche(lambda b, c: resp(1, b, c), B, C, .75, lambda q: q.z < .54 and q.y < .39)
    tapizar(K, armar_resp, tela, lambda m, p: .0026 * ru(p[0] * 4, p[1] * 4, p[2] * 4) + .0018 * math.exp(-abs(1 - m[1]) * .38 / .05) * ru(p[0] * 24, 3, p[2] * 5), 'respaldo', uv=.72, n=(4, 4))
    L = fino(resp.lineas(0, 4, 0), 3); D = [resp(1, b, -1)[0] for b in fino(resp.lineas(1, 4), 2)] + [resp(a, 1, -1)[0] for a in L[::-1][1:]]; K.solo_relieve(K.cano([Vector(d) + Vector((-.002, -.0022, -.002)) for d in D], .0078, vivo, seg=8, nombre='vivo_resp'))

    # --- zócalo delantero entre brazos y fondo oscuro
    Zs = [(-.392, .135), (-.404, .1375), (-.412, .147), (-.416, .20), (-.413, .262), (-.400, .296)]
    def armar_zocalo(p, n, m):
        Q = suave([(0, y, z) for y, z in Zs], n) if n > 1 else [(0, y, z) for y, z in Zs]
        p.parche(lambda x, j: ((x, Q[j][1], Q[j][2]), (x, j, 0)), fino([0, .31, .62, .93], n * 3), range(len(Q)))
    tapizar(K, armar_zocalo, tela, lambda m, p: .0024 * ru(p[0] * 6, 1, p[2] * 9) + .0014 * ru(p[0] * 26, 5, p[2] * 5) * paso(.2, .28, p[2]), 'zocalo', n=(4, 4))
    K.pieza([(-1.082, -.404, .141), (1.082, -.404, .141), (1.082, .418, .141), (-1.082, .418, .141)], [(0, 3, 2, 1)], negro, nombre='fondo', uv=.1, uvs=[[(0, 0), (0, .8), (2.1, .8), (2.1, 0)]])
    lecho = [(-.401, .294), (.262, .325), (.302, .76)] # tela oscura bajo los almohadones: es lo que se ve por las juntas
    K.pieza([(x, y, z) for y, z in lecho for x in (-.92, .92)], [(0, 1, 3, 2), (2, 3, 5, 4)], K.liso(0x9a9995, .95, tinte=1), nombre='lecho', uv=.12)

    # --- almohadones: paño de arriba abombado, faja lateral y vivo en la costura
    def abombe(a, b, e=2.4, k=.72): return (max(0, 1 - abs(a) ** e) * max(0, 1 - abs(b) ** e)) ** k
    def f_asiento(a, b, c):
        up = max(0, c); z = up * (.054 * abombe(a, b, 2.4, .62) - .026 * math.exp(-(a * a / .22 + (b + .02) ** 2 / .26))); g = 1 - .45 * c * c
        return (.006 * a * abs(a) ** 3 * (1 - b * b) * g, .012 * b * abs(b) ** 3 * (1 - a * a) * g, z)
    asi = Blando((.4435, -.135, .371), 0, (.4365, .295, .083), .046, f_asiento)
    def f_cojin(a, b, c):
        up = max(0, c); lum = 1 + .30 * math.exp(-((b + .45) / .38) ** 2); z = up * (.070 * abombe(a, b, 2.3, .60) * lum - .010 * math.exp(-(a * a / .22 + (b - .25) ** 2 / .10))); g = 1 - .4 * c * c
        return (.006 * a * abs(a) ** 3 * (1 - b * b) * g, .017 * b * abs(b) ** 3 * (1 - a * a) * g - .008 * paso(.5, 1, abs(a)) * paso(.5, 1, b), z - (.02 * abombe(a, b) if c < -.5 else 0))
    coj = Blando((.4435, .2225, .7125), 0, (.4365, .2715, .072), .050, f_cojin); T = radians(11); coj.B = (Vector((1, 0, 0)), Vector((0, sin(T), cos(T))), Vector((0, -cos(T), sin(T))))
    def armar_asiento(p, n, m):
        A, B, C = fino(asi.lineas(0, 7), n), fino(asi.lineas(1, 5), n), fino([-1, -.77, -.42, .42, .77, 1], n); cam = [(-1, c) for c in C] + [(b, 1) for b in B[1:]] # frente y tapa: un solo paño de textura
        p.parche(lambda a, j: asi(a, *cam[j]), A, range(len(cam)), 1, lambda q: q.y > .12)
        for l in (-1, 1): p.parche(lambda b, c: asi(l, b * l, c), B, C, .8, lambda q: q.y > .12 or (q.y > -.36 and q.z < .41))
    def armar_cojin(p, n, m):
        A, B, C = fino(coj.lineas(0, 7), n), fino(coj.lineas(1, 5), n), fino([-1, -.70, -.30, .30, .70, 1], n)
        cam = [(-1, c) for c in C if c > .29] + [(b, 1) for b in B[1:]] + [(1, c) for c in C[::-1][1:]] + [(b, -1) for b in B[::-1][1:] if b > .0]
        p.parche(lambda a, j: coj(a, *cam[j]), A, range(len(cam)))
        for l in (-1, 1): p.parche(lambda b, c: coj(l, b * l, c), B, C, .85, lambda q: q.z < .50 or (q.y > .33 and q.z < .86))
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
    tapizar(K, armar_asiento, tela, arrugar(asi.h, 1.7, lambda a, b, x, y: ru(x * 5 + 3, y * 13 + 2.5 * x * x, 2) * paso(1, .3, abs(a))), 'asiento', uv=1.2, n=(5, 5))
    tapizar(K, armar_cojin, tela, arrugar(coj.h, 4.1, lambda a, b, x, y: 1.5 * ru(x * 3.2 + 9, y * 15 - 9 * x * x, 6) * paso(.5, -.6, b)), 'cojin', uv=1.15, n=(5, 5))
    def vivos(q, c, lados, r=.0080):
        dentro = lambda a, b: q(a, b, c)[0] - (q.B[0] * a * (abs(a) == 1) + q.B[1] * b * (abs(b) == 1) + q.B[2] * c).normalized() * .0036
        A, B = fino(q.lineas(0, 7), 4), fino(q.lineas(1, 5), 4); C = {'i': [(-1, b) for b in B[::-1]], 'f': [(a, -1) for a in A], 'd': [(1, b) for b in B], 't': [(a, 1) for a in A[::-1]]}; K.solo_relieve(K.cano([dentro(a, b) for l in lados for a, b in C[l]], r, vivo, seg=8, nombre='vivo'))
    vivos(asi, 1, 'ifd'); vivos(asi, -1, 'f'); vivos(coj, 1, 'dti'); vivos(coj, -1, 'dti')

    # --- patas cónicas de madera, apenas abiertas, con regatón
    def aro(z, r, n=9): t = z / .145; return [(.965 + .022 * (1 - t) + r * cos(2 * pi * i / n), -.335 - .022 * (1 - t) + r * sin(2 * pi * i / n), z) for i in range(n)]
    pa = K.loft([aro(.004, .0145), aro(.007, .0165), aro(.146, .033)], madera, nombre='pata', suave=50, uv=1.1); K.espejo(pa, 'X'); K.espejo(pa, 'Y')
    rg = K.loft([aro(0, .012, 8), aro(.0045, .012, 8)], negro, nombre='regaton', uv=.4, detalle=0); K.espejo(rg, 'X'); K.espejo(rg, 'Y')

    K.vista('jugador', (1.5, -2.3, 1.7), (0, 0, .45), 40)
    K.vista('brazo', (1.75, -1.25, .95), (.75, -.2, .45), 38)
    K.vista('almohadones', (.25, -1.35, 1.25), (.15, .05, .55), 45)
    K.vista('atras', (1.7, 2.2, 1.5), (0, 0, .5), 40)
