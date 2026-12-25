# Lapacho amarillo ornamental (árbol bajo de calle): tronco fino de corteza fisurada con raíces, horqueta,
# 4 ramas nudosas y ramitas; copa ancha, achatada y liviana: 20 ramilletes de flores de 5 pétalos en geometría
# (cáscaras huecas, se ve el cielo y las ramas entre ellas) y hojas palmadas. Una pieza de cada una, repetida.
# Cada nivel tiene su copa: medio = flores grandes; lejano = cuerpo liso achatado.
from kit import *
from PIL import Image, ImageDraw

AW, AH = 2048, 1536   # atlas: franja de racimo en 3 tonos (solo nivel lejano) + 3 flores de 512 + 1 hoja

def hexrgb(c): return ((c >> 16) & 255, (c >> 8) & 255, c & 255)
def tono(c, k): return tuple(max(0, min(255, int(v * k))) for v in c)
TONOS = [  # (pétalo, pétalo claro, garganta, fondo del racimo)
    (hexrgb(0xf7cb1c), hexrgb(0xffe25a), hexrgb(0xd98a0c), hexrgb(0x9a7a14)),   # luz (arriba)
    (hexrgb(0xf0bd14), hexrgb(0xfbd63c), hexrgb(0xcc7c0a), hexrgb(0x8c6d12)),   # medio
    (hexrgb(0xdda712), hexrgb(0xecc22c), hexrgb(0xb56c0a), hexrgb(0x735a12)),   # sombra (abajo)
]

def flor(d, cx, cy, R, ang, T, q, k=1.0):
    """flor de lapacho vista de frente: 5 pétalos ondulados con estrías rojizas en la garganta"""
    pet, claro, garg, _ = T
    for i in range(5):
        a = ang + 2 * pi * i / 5 + q.uniform(-.08, .08); rr = R * q.uniform(.9, 1.06)
        arco = []
        for j in range(15):
            f = -.68 + 1.36 * j / 14; m = rr * (1 - .20 * (f / .60) ** 2 - .08 * (f / .60) ** 6 + .04 * cos(17 * f + i))
            arco.append((cx + m * cos(a + f), cy + m * sin(a + f)))
        base = tono(pet, k * q.uniform(.93, 1.07))
        d.polygon([(cx, cy)] + arco, fill=base)
        d.line(arco[1:-1], fill=tono(claro, k), width=max(2, int(R * .09)), joint='curve')
        d.line([(cx, cy), arco[0]], fill=tono(base, .72), width=max(2, int(R * .05)))
        for f, l in ((-.2, .40), (0, .52), (.2, .40)):
            d.line([(cx + R * .12 * cos(a + f), cy + R * .12 * sin(a + f)), (cx + R * l * cos(a + f * .8), cy + R * l * sin(a + f * .8))], fill=tono(garg, k * 1.08), width=max(2, int(R * .03)))
    r = R * .17; d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=tono(garg, k * .9))
    r = R * .075; d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=tono(claro, k))

def hojita(d, cx, cy, largo, ancho, ang, col):
    c, s = cos(ang), sin(ang)
    P = [(0, 0), (.25, .42), (.55, .5), (.8, .3), (1, 0), (.8, -.3), (.55, -.5), (.25, -.42)]
    d.polygon([(cx + x * largo * c - y * ancho * s, cy + x * largo * s + y * ancho * c) for x, y in P], fill=col)
    d.line([(cx, cy), (cx + .92 * largo * c, cy + .92 * largo * s)], fill=tono(col, 1.35), width=max(2, int(ancho * .08)))

def atlas():
    q = random.Random(7); img = Image.new('RGB', (AW, AH), TONOS[1][3]); verde = hexrgb(0x5c8a2a)
    fr = Image.new('RGB', (AW, 1024), TONOS[1][3]); d = ImageDraw.Draw(fr)
    for t, T in enumerate(TONOS):
        for n_, (r0, r1, k) in enumerate(((60, 76, .86), (52, 70, 1.0))):
            for _ in range(70 if n_ else 90):
                flor(d, q.uniform(0, AW), q.uniform(t * 341, t * 341 + 341), q.uniform(r0, r1), q.uniform(0, 6.3), T, q, k)
    img.paste(fr, (0, 0))
    for t, T in enumerate(TONOS):
        fl = Image.new('RGB', (512, 512), tono(T[0], .80)); d = ImageDraw.Draw(fl); flor(d, 256, 256, 268, -pi / 2, T, random.Random(3 + t))
        img.paste(fl, (t * 512, 1024))
    ho = Image.new('RGB', (512, 512), tono(verde, .92)); d = ImageDraw.Draw(ho)
    d.polygon([(0, 256), (512, 256), (512, 512), (0, 512)], fill=tono(verde, .80))
    d.line([(0, 256), (512, 256)], fill=tono(verde, 1.4), width=18)
    for i in range(1, 7):
        for s in (-1, 1): d.line([(i * 70 - 30, 256), (i * 70 + 60, 256 + s * 190)], fill=tono(verde, 1.22), width=9)
    img.paste(ho, (1536, 1024)); return img

def uvpx(x, y): return (x / AW, 1 - y / AH)

def modelo(K):
    R = random.Random(23); K.fuerza_ao = 0; K.ao = .12   # la sombra propia va pintada: la horneada manchaba las copias
    img = atlas()
    mat = K.lamina(img, rug=.74, tinte=1)

    def _corteza(N):
        a = lin(0x8d765f); v = N.n('Attribute', attribute_name='fibra').outputs['Vector']; z = N.xyz(N.pos())[2]
        def m(e): q = N.n('Mapping'); N.put(q.inputs['Vector'], v); q.inputs['Scale'].default_value = e; return q.outputs[0]
        placas = N.celdas(1, 'DISTANCE_TO_EDGE', m((34, 34, 4.2))); g = N.ruido(1, 4, .6, .5, m((26, 26, 4))); f = N.ruido(1, 3, .6, 0, m((80, 80, 22))); man = N.ruido(1, 3, .5, 0, m((7, 7, 4)))
        surco = N.mat('MULTIPLY', N.rango(placas, 0, .2, .25, 1), N.rango(g, .28, .55, .2, 1))
        col = N.mezcla(surco, mezcla(a, (0, 0, 0), .68), mezcla(a, (1, .94, .85), .12)); col = N.mezcla(N.rango(f, .45, .72, 0, .45), col, mezcla(a, (1, .94, .85), .3))
        col = N.mezcla(N.rango(man, .52, .68, 0, .6), col, lin(0x9a9a88))                          # líquenes claros
        col = N.mezcla(N.rango(z, 2.4, 3.4, 0, .18), col, mezcla(a, (0, 0, 0), .6)); col = N.mezcla(N.rango(z, .02, .26, .5, 0), col, lin(0x3b3027))
        return dict(color=col, rug=.93, relieve=N.mat('ADD', surco, N.mat('MULTIPLY', f, .3)), prof=.016)
    corteza = K.material('corteza_lapacho', _corteza)

    # ====================== copa: ramilletes de flores sueltas, con aire entre ellos (sin cuerpos macizos de cerca) ======================
    class Solo:
        """pieza que existe en UN solo nivel (hacer.py pregunta det >= nivel)"""
        def __init__(s, n): s.n = n
        def __ge__(s, lod): return lod == s.n

    def flor_unica(t, det=0, nombre='flor', ancho=.53, uv=4.0):
        """flor de 5 pétalos en copa, mirando a +Z, radio 1"""
        V, F, UV, C = [(0, 0, -.34)], [], [], []
        for i in range(5):
            b = len(V); cuv = [uvpx(t * 512 + 256, 1024 + 256)]; uvl = [(0, 0)]
            for a in (2 * pi * i / 5 - ancho, 2 * pi * i / 5 + ancho):
                r_ = 1.0 if a < 2 * pi * i / 5 else .90; V.append((r_ * cos(a), r_ * sin(a), .10 if i % 2 else -.02)); uvl.append((cos(a) * .16, sin(a) * .16))
                am = a + pi / 2; cuv.append(uvpx(t * 512 + 256 + 246 * cos(am), 1024 + 256 - 246 * sin(am)))
            F.append((0, b, b + 1)); UV.append(uvl); C.append(cuv)
        return K.pieza(V, F, mat, nombre='%s%d' % (nombre, t), suave=80, detalle=det, uvs=UV, cartel=C, uv=uv)
    def hojas_unicas():
        """hoja palmada: folíolos angostos que salen de un punto, en el plano XY"""
        V, F, UV, C = [], [], [], []; tx = lambda u, v: uvpx(1536 + 10 + u * 490, 1024 + 256 - v * 250)
        for j, da in enumerate((-1.05, 0, 1.05)):
            eje = Vector((cos(da), sin(da), .12)); lado = Vector((-sin(da), cos(da), 0)); L = 1.15 if j == 1 else .92; w = L * .19; b = len(V)
            V += [(0, 0, 0), tuple(eje * (L * .5) - lado * w), tuple(eje * L - Vector((0, 0, .1))), tuple(eje * (L * .5) + lado * w)]
            lp = [(0, j * .1), (.13, j * .1 - .045), (.26, j * .1), (.13, j * .1 + .045)]; cp = [tx(0, 0), tx(.5, -1), tx(1, 0), tx(.5, 1)]
            for tri in ((0, 1, 2), (0, 2, 3)): F.append(tuple(b + i for i in tri)); UV.append([lp[i] for i in tri]); C.append([cp[i] for i in tri])
        return K.pieza(V, F, mat, nombre='hojas', suave=80, detalle=0, uvs=UV, cartel=C, uv=2.5)
    def marco(p, x, z, s):
        x = (x - z * x.dot(z)).normalized(); y = z.cross(x)
        return Matrix(((x.x, y.x, z.x, p.x), (x.y, y.y, z.y, p.y), (x.z, y.z, z.z, p.z), (0, 0, 0, 1))) @ Matrix.Scale(s, 4)
    q = random.Random(12)
    def girado(p, n, s):
        x = n.orthogonal().normalized(); x = Matrix.Rotation(q.uniform(0, 6.28), 3, n) @ x; return marco(p, x, n, s)
    def azar(a, b, c=None): return Vector((q.uniform(a, b), q.uniform(a, b), q.uniform(*(c or (a, b)))))

    # ramilletes: (azimut, radio en planta, altura, radio propio)
    def pol(az, r, z): return Vector((r * cos(radians(az)), r * sin(radians(az)), z))
    PUFS = [[pol(az, r, z), rad, 0] for az, r, z, rad in (
        (20, .10, 4.30, .50), (95, .72, 4.10, .46), (215, .72, 4.16, .47), (335, .76, 4.06, .46),
        (48, 1.08, 3.78, .44), (140, 1.02, 3.84, .46), (182, .55, 3.90, .40), (262, 1.00, 3.82, .45), (300, .40, 3.88, .38),
        (12, 1.45, 3.48, .40), (78, 1.40, 3.40, .42), (118, 1.36, 3.54, .38), (170, 1.46, 3.38, .42), (225, 1.42, 3.46, .42), (290, 1.40, 3.36, .41), (342, 1.28, 3.62, .36),
        (48, .62, 3.36, .36), (155, .60, 3.30, .36), (255, .70, 3.28, .38), (345, .66, 3.34, .34))]
    W, D, H = K.ficha['medidas']; centro = Vector((0, 0, 3.25))

    # flores de cada ramillete: sobre una cáscara achatada, mirando hacia afuera; nada hacia el interior de la copa salvo la panza
    N_FLOR = 388
    peso = [r * r for _, r, _ in PUFS]; FLO = []   # (ramillete, dirección, escala de radio)
    for i, (p, rad, _) in enumerate(PUFS):
        n = round(N_FLOR * peso[i] / sum(peso)); fuera = (p - centro).normalized(); M = int(n * 1.3) + 2; ds = []
        for k in range(M):
            z = 1 - 1.9 * (k + .5) / M; a = k * 2.39996 + i * 1.7; d = Vector((sqrt(1 - z * z) * cos(a), sqrt(1 - z * z) * sin(a), z))
            ds.append((d.dot(fuera) + .55 * abs(d.z) + (.45 if d.z < -.3 else 0) + q.uniform(-.25, .25), d))
        ds.sort(key=lambda c: -c[0])
        FLO += [(i, d, q.uniform(.78, 1.08)) for _, d in ds[:n]]
    matas = []   # [ramillete, desplazamiento respecto del centro, normal, radio, tono]
    for i, d, e in FLO:
        rad = PUFS[i][1]; off = Vector((d.x, d.y, d.z * .68)) * rad * e
        n = (d + azar(-.4, .4, (-.6, .05) if d.z < -.15 else (-.2, .5))).normalized()
        matas.append([i, off, n, (q.uniform(.15, .19) if d.z < -.15 else q.uniform(.13, .17)), 0 if d.z > .35 else 2 if d.z < -.3 else 1])
    hojas_l = []
    for k in q.sample(range(len(matas)), 40):
        i, off, n, _, _ = matas[k]; x = n.orthogonal().normalized(); x = Matrix.Rotation(q.uniform(0, 6.28), 3, n) @ x
        hojas_l.append([i, off * .96, x, n, .19 * q.uniform(.9, 1.15)])

    FL = [flor_unica(t) for t in range(3)]; HO = hojas_unicas(); BF = [Vector(v.co) for v in FL[0].data.vertices]; BH = [Vector(v.co) for v in HO.data.vertices]
    # la copa entra exacta en la medida de la ficha (se corre la posición de los ramilletes, no el tamaño de las flores)
    def M_flor(m): i, off, n, s, _ = m; x = n.orthogonal().normalized(); return marco(PUFS[i][0] + off, Matrix.Rotation((off.x + off.z) * 40, 3, n) @ x, n, s)
    def M_hoja(h): i, off, x, n, s = h; return marco(PUFS[i][0] + off, x + n * .4, (n - x * .4).normalized(), s)
    for _ in range(14):
        P = np.array([tuple(M @ v) for M, L in [(M_flor(m), BF) for m in matas] + [(M_hoja(h), BH) for h in hojas_l] for v in L]); mn, mx = P.min(0), P.max(0)
        cx, cy = (mn[0] + mx[0]) / 2, (mn[1] + mx[1]) / 2; kx = 1 + (W - (mx[0] - mn[0])) / (W - .6); ky = 1 + (D - (mx[1] - mn[1])) / (D - .6)
        for p in PUFS: p[0].x = (p[0].x - cx) * kx; p[0].y = (p[0].y - cy) * ky; p[0].z += H - mx[2]

    def repetir(o, lugares, esf=True):
        M0 = lugares[0]; o.data.transform(M0); inv = M0.inverted(); K.P[o.name]['cop'] += [M @ inv for M in lugares[1:]]
        if esf: K.follaje(o, (0, 0, 2.9), .84)
    for t in range(3): repetir(FL[t], [M_flor(m) for m in matas if m[4] == t])
    repetir(HO, [M_hoja(h) for h in hojas_l])

    # nivel medio: menos flores y más grandes, en los mismos ramilletes
    medias = [[], [], []]
    for i, (p, rad, _) in enumerate(PUFS):
        fuera = (p - centro); fuera.z *= .5; fuera.normalize(); lado = fuera.cross(Vector((0, 0, 1))).normalized()
        for k, d in enumerate((fuera, Vector((fuera.x * .3, fuera.y * .3, 1)), Vector((fuera.x * .4, fuera.y * .4, -1)), lado + fuera * .3 + Vector((0, 0, .3)), -lado + fuera * .3)):
            d = d.normalized(); pp = p + Vector((d.x, d.y, d.z * .68)) * rad * .68; pp.x = max(-1.55, min(1.55, pp.x)); pp.y = max(-1.55, min(1.55, pp.y))
            medias[(1, 0, 2, 1, 1)[k]].append(girado(pp, (d + azar(-.25, .25)).normalized(), min(rad * .68, .30)))
    def mata(t):   # contorno de 5 pétalos anchos con textura de racimo entero: de lejos se lee como un puñado de flores
        V, F, UV, C = [(0, 0, -.22)], [], [], []; x0, y0 = 300 + t * 600, t * 341 + 170
        for i in range(5):
            b_ = len(V)
            for a in (2 * pi * i / 5 - .60, 2 * pi * i / 5 + .60): V.append((cos(a), sin(a), .05 if i % 2 else 0))
            F.append((0, b_, b_ + 1)); UV.append([(V[j][0] * .2, V[j][1] * .2) for j in F[-1]]); C.append([uvpx(x0 + V[j][0] * 150, y0 - V[j][1] * 150) for j in F[-1]])
        return K.pieza(V, F, mat, nombre='mata%d' % t, suave=80, detalle=Solo(1), uvs=UV, cartel=C, uv=1.6)
    for t in range(3): repetir(mata(t), medias[t])

    # nivel lejano: cuerpo liso y achatado, de contorno irregular (no existe de cerca)
    def domo():
        NC = 11; V = [(0, 0, H - .12)]; F, UV, C = [], [], []
        for j, (z, r) in enumerate(((4.38, .92), (3.98, 1.52), (3.52, 1.66), (3.16, 1.12))):
            for i in range(NC):
                th = 2 * pi * (i + .5 * (j % 2)) / NC; rr = r * q.uniform(.86, 1.08); V.append((rr * cos(th), rr * sin(th), z + q.uniform(-.12, .12)))
        V.append((0, 0, 3.02)); R_ = lambda j, i: 1 + j * NC + i % NC
        perfil = (0, .95, 1.60, 2.10, 2.55, 3.60)   # largo del perfil (m) en el vértice de arriba, cada anillo y el de abajo
        def cara(ids, us, vs):   # desplegado cilíndrico continuo: us en columnas, vs = anillo
            uvm = [(u * .85, perfil[v]) for u, v in zip(us, vs)]; F.append(ids); UV.append(uvm); C.append([uvpx(20 + u * 185, 10 + v * 275) for u, v in uvm])
        for i in range(NC):
            cara((0, R_(0, i), R_(0, i + 1)), (i + .5, i, i + 1), (0, 1, 1))
            for j in range(3):   # anillos alternados media columna
                a, b = R_(j, i), R_(j, i + 1); h = .5 * (j % 2)
                if j % 2 == 0: c, d = R_(j + 1, i), R_(j + 1, i + 1); cara((a, c, b), (i, i + .5, i + 1), (j + 1, j + 2, j + 1)); cara((b, c, d), (i + 1, i + .5, i + 1.5), (j + 1, j + 2, j + 2))
                else: c, d = R_(j + 1, i), R_(j + 1, i + 1); cara((a, d, b), (i + .5, i + 1, i + 1.5), (j + 1, j + 2, j + 1)); cara((a, c, d), (i + .5, i, i + 1), (j + 1, j + 2, j + 2))
            cara((R_(3, i), len(V) - 1, R_(3, i + 1)), (i + .5, i + 1, i + 1.5), (4, 5, 4))
        K.pieza(V, F, mat, nombre='domo', suave=80, detalle=Solo(2), uvs=UV, cartel=C, uv=.62)
    domo()

    # ====================== madera ======================
    def tubo(ejes, seg, lobulos=None, **kw):
        P = [Vector(e[:3]) for e in ejes]; n = len(P); V, F, U, fib = [], [], [], []; X = Vector((1, 0, 0)); Ls = [0]
        for i in range(1, n): Ls.append(Ls[-1] + (P[i] - P[i - 1]).length)
        for i in range(n):
            t = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized()
            if abs(X.dot(t)) > .95: X = Vector((0, 1, 0))
            X = (X - t * X.dot(t)).normalized(); Y = t.cross(X)
            for q in range(seg):
                a = 2 * pi * q / seg; r = ejes[i][3] * (lobulos(i, a) if lobulos else 1); V.append(P[i] + X * (r * cos(a)) + Y * (r * sin(a))); r0 = ejes[0][3] * .6 + r * .4; fib.append((r0 * cos(a), r0 * sin(a), Ls[i] + ejes[0][0] * 7))
        for i in range(n - 1):
            isla = i // 2; du = isla * (2 * pi * ejes[0][3] + .03); dv = -Ls[isla * 2]   # la textura va en tramos lado a lado
            for q in range(seg):
                t = (q + 1) % seg; F.append((i * seg + q, i * seg + t, (i + 1) * seg + t, (i + 1) * seg + q)); w = [2 * pi / seg * ejes[j][3] for j in (i, i + 1)]; m = seg / 2
                U.append([(du + (q - m) * w[0], dv + Ls[i]), (du + (q + 1 - m) * w[0], dv + Ls[i]), (du + (q + 1 - m) * w[1], dv + Ls[i + 1]), (du + (q - m) * w[1], dv + Ls[i + 1])])
        o = K.pieza(V, F, corteza, uvs=U, suave=80, **kw); a = o.data.attributes.new('fibra', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', [c for f in fib for c in f]); return o
    raiz = lambda i, a: 1 + (.20, .08, .01)[min(i, 2)] * cos(3 * a + .5) + (.12, .05, .01)[min(i, 2)] * cos(2 * a + 1.3)
    TR = [(0, 0, 0, .175), (.0, .0, .10, .122), (.016, .004, .72, .106), (.004, .012, 1.34, .097), (-.012, .004, 1.76, .100), (-.045, -.01, 2.45, .066), (-.01, .0, 3.15, .045), (.03, .02, 3.75, .024)]
    tubo(TR, 7, raiz, nombre='tronco', uv=.85)

    # 4 ramas madre hacia los cuadrantes, cada una con su codo
    RAMAS = []
    for az, z0, alc, ztop, r0 in ((28, 1.68, 1.30, 3.50, .066), (112, 1.82, 1.20, 3.42, .058), (208, 1.60, 1.36, 3.52, .068), (298, 1.90, 1.18, 3.48, .056)):
        c, s = cos(radians(az)), sin(radians(az))
        pts = [(0, z0 - .12, r0), (.13, z0 + .18, r0 * 1.10), (.27, z0 + .50, r0 * .76), (.42, z0 + .84, r0 * .78), (.82, z0 + 1.20, r0 * .52), (alc, ztop + .10, r0 * .24)]
        giro = [0, .02, .07, -.07, .05, .0]
        ejes = [(c * d - s * g, s * d + c * g, z, r) for (d, z, r), g in zip(pts, giro)]
        RAMAS.append(ejes)
        tubo(ejes, 6, nombre='rama%d' % az, uv=.62, detalle=1)

    # ramitas: cada ramillete se une a la rama (o tronco) más cercana por debajo (una ramita curva repetida)
    apoyos = []
    for ejes in RAMAS + [TR[4:]]:
        for a, b in zip(ejes, ejes[1:]):
            for k in range(6): t = k / 6; apoyos.append((Vector(a[:3]).lerp(Vector(b[:3]), t), a[3] + (b[3] - a[3]) * t))
    marcos = []
    for p, rad, v in PUFS:
        if min((p - a).length for a, _ in apoyos) < rad * .55: continue
        cands = [(a, r) for a, r in apoyos if a.z < p.z - .18 and a.z > 2.0] or apoyos
        a, r = min(cands, key=lambda c: (c[0] - p).length + max(0, .5 - (p.z - c[0].z)) * .5)
        d = p - Vector((0, 0, rad * .12)) - a; L = d.length; z = d / L
        x = Vector((0, 0, -1)) - z * (-z.z); x = x.normalized() if x.length > .1 else z.orthogonal().normalized(); y = z.cross(x); r = min(.030, r * .8)
        marcos.append(Matrix(((x.x * r, y.x * r, z.x * L, a.x), (x.y * r, y.y * r, z.y * L, a.y), (x.z * r, y.z * r, z.z * L, a.z), (0, 0, 0, 1))))
    # unitaria: largo 1, radio 1; el codo (hacia abajo) va en el eje X
    U_ = [Vector((0, 0, 0)), Vector((1.9, 0, .52)), Vector((0, 0, 1))]; V, F, UV, fib = [], [], [], []
    for i, (c, r) in enumerate(zip(U_, (1.0, .70, .38))):
        for q_ in range(3): a = 2 * pi * q_ / 3; V.append(c + Vector((r * cos(a), r * sin(a), 0))); fib.append((.024 * cos(a), .024 * sin(a), i * .45))
    for i in range(2):
        for q_ in range(3): t = (q_ + 1) % 3; F.append((i * 3 + q_, i * 3 + t, i * 3 + 3 + t, i * 3 + 3 + q_)); UV.append([(q_ * .05, i * .4), (q_ * .05 + .05, i * .4), (q_ * .05 + .05, i * .4 + .4), (q_ * .05, i * .4 + .4)])
    o = K.pieza(V, F, corteza, uvs=UV, nombre='ramita', suave=80, detalle=0, uv=.6); at = o.data.attributes.new('fibra', 'FLOAT_VECTOR', 'POINT'); at.data.foreach_set('vector', [c for f in fib for c in f])
    M0 = marcos[0]; o.data.transform(M0); inv = M0.inverted(); K.P[o.name]['cop'] += [M @ inv for M in marcos[1:]]

    K.vista('desde abajo', (1.3, -2.4, 1.3), (0, 0, 3.1), 62)
    K.vista('copa de cerca', (1.9, -4.0, 3.9), (.35, 0, 3.6), 32)
    K.vista('tronco y horqueta', (1.0, -2.9, 1.5), (0, 0, 1.45), 44)
    K.vista('a 15 m', (5, -14, 1.7), (0, 0, 2.5), 24)
