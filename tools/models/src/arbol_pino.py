# Pino (conífera de vereda, tipo abeto): tronco corto con raíces y corteza en placas, 8 pisos de ramas que caen
# (cada rama = tejado de agujas con dientes + envés + brotes sueltos), un faldón interior por piso (única copa del
# nivel lejano), guía de punta y piñas colgando arriba. Las ramas se repiten compartiendo textura pintada con PIL.
from kit import *
from PIL import Image, ImageDraw, ImageFilter

# paneles del atlas (columna, fila desde abajo) y su rango en coordenadas de la pieza
PAN = dict(A=(0, 1), B=(1, 1), env=(2, 1), brote=(0, 0), falda=(1, 0), envB=(2, 0))
RANGO = dict(A=(-.04, 1.08, -.42, .42), B=(-.04, 1.08, -.42, .42), env=(-.04, 1.08, -.42, .42), envB=(-.04, 1.08, -.42, .42),
             brote=(-.04, 1.04, -.5, .5), falda=(-1.05, 1.05, -1.05, 1.05))
PW, PH = 512, 384

# contorno de cada variante (t, semiancho): núcleo de la rama y puntas de los dientes barridos hacia adelante
NUCLEO = [(.05, .070), (.27, .215), (.50, .262), (.72, .220), (.89, .115)]
DIENTES = [(.34, .305), (.57, .360), (.79, .300), (.955, .180)]
LOMO = [.02, .62]
# caída de cada variante (u·t − d·t² + c·t⁴): A pisos de abajo (colgantes), B medios, C de arriba (levantadas)
CAIDA = dict(A=(.02, .66, .22), B=(.22, .66, .22))

def variante(nombre):
    q = random.Random('rama' + nombre); lados = []
    for lado in (0, 1):
        lados.append(([(t + q.uniform(-.015, .015), w * q.uniform(.90, 1.10)) for t, w in NUCLEO],
                      [(t + q.uniform(-.030, .030), w * q.uniform(.86, 1.12)) for t, w in DIENTES]))
    return lados

def z_rama(v, t, w=0):
    u, d, c = CAIDA[v]; return u * t - d * t * t + c * t ** 4 - .34 * abs(w)

# ---------------------------------------------------------------- textura de agujas
def pintar_atlas(ruta):
    """ramitas plumosas de agujas finas sobre fondo de agujas, con huecos de sombra entre ramitas"""
    S = 2; W, H = PW * 3 * S, PH * 2 * S
    FONDO, SOMBRA = (38, 84, 54), (27, 62, 43)
    img = Image.new('RGB', (W, H), FONDO)
    OSC, MED, CLA, NUE = (43, 93, 61), (59, 121, 70), (90, 150, 78), (142, 186, 92)
    def mez(a, b, t): return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))
    def tono(t):
        t = max(0, min(1, t)); E = (OSC, MED, CLA, NUE); k = min(2, int(t * 3)); return mez(E[k], E[k + 1], t * 3 - k)
    for nombre, (col, fil) in PAN.items():
        x0, x1, y0, y1 = RANGO[nombre]; q = random.Random('pan' + nombre); w_, h_ = PW * S, PH * S; env = nombre in ('env', 'envB')
        pan = Image.new('RGB', (w_, h_), FONDO if not env else (46, 88, 60)); d = ImageDraw.Draw(pan)
        def P(x, y): return ((x - x0) / (x1 - x0) * w_, (y1 - y) / (y1 - y0) * h_)
        def aguja(x, y, a, l, ancho, c):   # hoja acicular: huso puntiagudo
            ca, sa = cos(a), sin(a); m = l * .45
            d.polygon([P(x, y), P(x + ca * m - sa * ancho, y + sa * m + ca * ancho), P(x + ca * l, y + sa * l), P(x + ca * m + sa * ancho, y + sa * m - ca * ancho)], fill=c)
        def ramita(a, b, t0, t1, largo, paso=None, sombra=True, palo=True):
            ax, ay = a; bx, by = b; L = hypot(bx - ax, by - ay); ux, uy = (bx - ax) / L, (by - ay) / L; base = atan2(uy, ux); paso = paso or largo * .23; n = max(3, int(L / paso))
            if sombra:
                nx, ny = -uy, ux; s = largo * .95
                d.polygon([P(ax + nx * s * .4, ay + ny * s * .4), P(ax + ux * L * .5 + nx * s, ay + uy * L * .5 + ny * s), P(bx + ux * largo * .7, by + uy * largo * .7),
                           P(ax + ux * L * .5 - nx * s, ay + uy * L * .5 - ny * s), P(ax - nx * s * .4, ay - ny * s * .4)], fill=SOMBRA if not env else (33, 66, 47))
            if palo: d.line([P(*a), P(*b)], fill=(80, 74, 50) if not env else (112, 92, 64), width=int((3 if not env else 4) * S))
            for i in range(n + 1):
                f = i / n; px, py = ax + ux * L * f, ay + uy * L * f
                for lado in (1, -1, 0):
                    if lado == 0 and i % 2: continue
                    ang = base + lado * q.uniform(.45, 1.0) + q.uniform(-.12, .12); l = largo * q.uniform(.75, 1.25) * (1 - .25 * f * f)
                    c = tono(t0 + (t1 - t0) * f + q.uniform(-.14, .14) + (.08 if lado > 0 else -.04))
                    aguja(px + q.uniform(-.006, .006), py + q.uniform(-.006, .006), ang, l, largo * .12, c)
            for k in range(7):
                aguja(bx - ux * largo * .3, by - uy * largo * .3, base + (k - 3) * .27 + q.uniform(-.1, .1), largo * q.uniform(.9, 1.3), largo * .12, tono(t1 + q.uniform(.02, .22)))
        def fondo(n, rx, ry, l, t0, t1, ang):
            for i in range(n):
                x, y = rx(), ry(); a = ang(x, y)
                for k in range(3): aguja(x, y, a + (k - 1) * .5 + q.uniform(-.25, .25), l * q.uniform(.8, 1.3), l * .12, tono(q.uniform(t0, t1)))
        if nombre in ('A', 'B', 'env', 'envB'):
            L1, L2 = variante('B' if nombre in ('B', 'envB') else 'A' if env else nombre)
            fondo(330, lambda: q.uniform(0, 1.0), lambda: q.uniform(-.34, .34), .060, .05, .46, lambda x, y: q.uniform(.3, .9) * (1 if y > 0 else -1))
            d.line([P(0, 0), P(.8, 0)], fill=(90, 74, 50), width=int((7 if env else 5) * S))
            piezas = []
            for lado, (_, bordes) in ((1, L1), (-1, L2)):
                for t, w in bordes:   # una ramita lateral hacia cada diente
                    piezas.append(((max(.03, t - .27), 0), (t - .02, lado * w * .90)))
                for t in (.14, .40):
                    piezas.append(((t - .05, 0), (t + .09, lado * q.uniform(.08, .12))))
            piezas.sort(key=lambda p: p[1][0])
            for a, b in piezas:
                k = b[0]
                if env: ramita(a, b, .16, .40 + .22 * k, .066)
                else: ramita(a, b, .14 + .22 * k, .42 + .46 * k, .066)
            ramita((.55, 0), (1.01, 0), .34 if not env else .22, .90 if not env else .62, .068, palo=False)
            # sombra propia pintada: más oscuro hacia el tronco
            g = Image.new('L', (256, 1)); g.putdata([int(255 * (.84 + .16 * min(1, max(0, (x0 + (x1 - x0) * i / 255) / .62)))) for i in range(256)])
            g = g.resize((w_, h_)); pan = Image.composite(pan, Image.new('RGB', (w_, h_), (16, 36, 26)), g)
        elif nombre == 'brote':
            fondo(36, lambda: q.uniform(0, .9), lambda: q.uniform(-.4, .4), .17, .2, .5, lambda x, y: q.uniform(-.6, .6))
            for b in ((.44, .42), (.32, -.40)): ramita((0, 0), b, .35, .76, .15)
            ramita((0, 0), (.96, 0), .35, .90, .18)
        else:   # faldón: ramitas radiales, sombra hacia el eje
            rad = lambda: sqrt(q.random())
            for i in range(600):
                a = q.uniform(0, 6.283); r = rad(); x, y = r * cos(a), r * sin(a)
                for k in range(3): aguja(x, y, a + (k - 1) * .5 + q.uniform(-.3, .3), q.uniform(.09, .15), .014, tono(q.uniform(.05, .45)))
            for i in range(42):
                a = 2 * pi * (i % 14) / 14 + q.uniform(-.16, .16); r0 = .10 + .28 * (i // 14) + q.uniform(-.05, .05); r1 = r0 + q.uniform(.30, .42)
                if i % 2: r1 *= .9
                ramita((r0 * cos(a), r0 * sin(a)), (min(r1, .97) * cos(a), min(r1, .97) * sin(a)), .14 + .2 * (i // 14), .38 + .24 * (i // 14), .125)
            yy, xx = np.mgrid[0:h_, 0:w_]; r = np.hypot(x0 + (x1 - x0) * xx / w_, y1 - (y1 - y0) * yy / h_)
            f = np.clip(.88 + .2 * r, 0, 1)[..., None]; pan = Image.fromarray((np.asarray(pan, 'f4') * f + np.array((16, 38, 27), 'f4') * (1 - f)).astype('u1'))
        img.paste(pan, (col * w_, H - (fil + 1) * h_))
    img.resize((PW * 3, PH * 2), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 2)).save(ruta)

def uv_atlas(pan, x, y):
    col, fil = PAN[pan]; x0, x1, y0, y1 = RANGO[pan]
    u = min(.997, max(.003, (x - x0) / (x1 - x0))); v = min(.997, max(.003, (y - y0) / (y1 - y0))); return ((col + u) / 3, (fil + v) / 2)

# ---------------------------------------------------------------- modelo
def modelo(K):
    R = random.Random(7); K.ao = .2; K.fuerza_ao = 0   # la sombra propia va pintada: la horneada manchaba las copias
    ruta = os.path.join(K.out, 'agujas.png'); pintar_atlas(ruta); atlas = bpy.data.images.load(ruta)
    def _agujas(N):
        tx = N.imagen(atlas, N.uv(), 'EXTEND')[0]; g = N.xyz(tx)[1]
        return dict(color=tx, rug=.82, tinte=1, relieve=g, prof=.012)
    agujas = K.material('agujas', _agujas)

    def malla(nombre, tris, detalle, uv, suave_=80):
        """tris = [(3 puntos, 3 uv de horneado, 3 uv de atlas)]; suelda vértices iguales"""
        V, idx, F, U, C = [], {}, [], [], []
        for pts, us, cs in tris:
            f = []
            for p, c in zip(pts, cs):
                k = tuple(round(a, 5) for a in p) + (round(c[0], 3), round(c[1], 3))
                if k not in idx: idx[k] = len(V); V.append(p)
                f.append(idx[k])
            F.append(f); U.append(us); C.append(cs)
        return K.pieza(V, F, agujas, uvs=U, cartel=C, nombre=nombre, detalle=detalle, uv=uv, suave=suave_)

    def cara(tris, pts, pan, arriba, despl=(0, 0), planos=None):
        """agrega un triángulo orientado hacia arriba (o abajo); planos = coordenadas 2D para las UV"""
        P = list(pts); Q = list(planos or [(p[0], p[1]) for p in P])
        area = (Q[1][0] - Q[0][0]) * (Q[2][1] - Q[0][1]) - (Q[1][1] - Q[0][1]) * (Q[2][0] - Q[0][0])
        if (area > 0) != arriba: P = [P[0], P[2], P[1]]; Q = [Q[0], Q[2], Q[1]]
        e = 1 if arriba or pan != 'falda' else .45
        us = [((x if arriba else -x) * e + despl[0], y * e + despl[1]) for x, y in Q]
        tris.append((P, us, [uv_atlas(pan, x, y) for x, y in Q]))

    # ================= tres ramas tipo: haz (dientes), envés y brotes sueltos =================
    ramas = {}; brotes = []
    for v in 'AB':
        haz, env, die = [], [], []
        for lado, (nucleo_, puntas) in zip((1, -1), variante(v)):
            S = [(t, 0, z_rama(v, t) + .030 * sin(pi * min(1, t / .9))) for t in LOMO]
            C = [(t, lado * w, z_rama(v, t, w) + .016) for t, w in nucleo_]; punta = (1.02, 0, z_rama(v, 1.02) + .012)
            D = [(t, lado * w, z_rama(v, t, w) - .036) for t, w in puntas]
            for tri in ((S[0], C[0], C[1]), (S[0], C[1], C[2]), (S[0], C[2], S[1]), (S[1], C[2], C[3]), (S[1], C[3], C[4]), (S[1], C[4], punta)):
                cara(haz, tri, v, True)
            for k in range(4):
                if k in (1, 2):   # dientes grandes en horqueta (el borde deja de ser una recta)
                    m_ = tuple((a + b) / 2 for a, b in zip(C[k], C[k + 1])); d2 = tuple(a + (b - a) * .68 for a, b in zip(m_, D[k])); d2 = (d2[0] - .045, d2[1], d2[2])
                    cara(die, (C[k], d2, m_), v, True); cara(die, (m_, D[k], C[k + 1]), v, True)
                else: cara(die, (C[k], D[k], C[k + 1]), v, True)
            Si = [(t, 0, z_rama(v, t) - .075) for t in (.02, .55)]
            Ei = [C[0], D[1], C[2], D[2], punta]
            for i, a, b in ((0, 0, 1), (0, 1, -1), (1, 1, 2), (1, 2, 3), (1, 3, 4)):
                cara(env, (Si[i], Ei[a], Ei[b] if b >= 0 else Si[-b]), 'env' if v == 'A' else 'envB', False)
        ramas[v] = [malla('haz_' + v, haz, 1, 1.0), malla('dientes_' + v, die, 0, 1.0), malla('env_' + v, env, 0, .26)]

    # ================= brote suelto (uno solo, repetido): largo 1 hacia +X, con un diente lateral =================
    Pl = [(0, 0), (.36, -.44), (.56, -.09), (1, 0), (.50, .46)]; bro = []
    pb = [(a, b, z) for (a, b), z in zip(Pl, (.04, -.16, -.02, -.15, -.15))]
    for trio in ((0, 1, 2), (1, 3, 2), (0, 2, 4)):
        P3 = [pb[i] for i in trio]; pl = [Pl[i] for i in trio]
        cara(bro, P3, 'brote', True, (0, 0), pl); cara(bro, P3, 'brote', False, (0, 1.3), pl)
    brote = malla('brote', bro, 0, .6)

    # ================= faldones (relleno de cada piso; a lo lejos son la copa) =================
    def falda(nombre, zl, semilla, uv):
        q = random.Random(semilla); tris = []; n = 7; E = []
        for k in range(2 * n):
            a = pi * k / n + q.uniform(-.07, .07); r = q.uniform(.94, 1.06) if k % 2 == 0 else q.uniform(.58, .70)
            E.append((r * cos(a), r * sin(a), (zl if k % 2 == 0 else zl * .36) + q.uniform(-.025, .025)))
        for k in range(2 * n):
            a, b = E[k], E[(k + 1) % (2 * n)]
            cara(tris, ((0, 0, .46), a, b), 'falda', True)
            cara(tris, ((0, 0, -.05), a, b), 'falda', False, (2.3, 0))
        return malla(nombre, tris, 3, uv, 50)
    fal = falda('falda', -.27, 3, .22)

    # ================= disposición: 8 pisos irregulares =================
    #        z     largo  n  variante
    PISOS = [(1.60, 1.88, 7, 'A'), (2.31, 1.74, 7, 'A'), (3.03, 1.58, 7, 'A'), (3.73, 1.40, 6, 'B'),
             (4.42, 1.20, 6, 'B'), (5.07, 1.01, 6, 'B'), (5.69, .80, 5, 'C'), (6.27, .60, 5, 'C')]
    def T(x, y, z): return Matrix.Translation((x, y, z))
    def Rz(a): return Matrix.Rotation(a, 4, 'Z')
    def Esc(a, b, c): return Matrix.Diagonal((a, b, c, 1))
    L_rama = {v: [] for v in 'AB'}; L_fal = []; pinas = []
    giro = .3
    for i, (z, largo, n, v) in enumerate(PISOS):
        giro += 2 * pi / n * .5 + R.uniform(-.2, .2)
        L_fal.append(T(0, 0, z) @ Rz(giro) @ Esc(largo * .90, largo * .90, largo * (1.30, 1.28, 1.22, 1.02, 1.0, 1.08, 1.32, 1.45)[i]))
        corto = R.randrange(n)
        for k in range(n):
            az = giro + 2 * pi * k / n + R.uniform(-.11, .11)
            l = largo * (R.uniform(.82, .90) if k == corto else R.uniform(.93, 1.05))
            dz = (.075 if k % 2 else -.02) * largo + R.uniform(-.035, .035)
            M = T(0, 0, z + dz) @ Rz(az) @ Matrix.Rotation(radians(R.uniform(-5, 5)), 4, 'Y') @ Matrix.Rotation(radians(R.uniform(-9, 9)), 4, 'X') @ Esc(l, l * R.uniform(.92, 1.10) * (1.12 if i > 5 else 1) * R.choice((1, -1)), l)
            w_ = 'A' if v == 'A' else 'B'
            if v == 'C': M = M @ Matrix.Rotation(radians(-15), 4, 'Y')
            L_rama[w_].append(M)
            lado = R.choice((1, -1))
            for t, y, ang, lg in ((.88, 0, R.uniform(-.25, .25), R.uniform(.20, .27)), (R.uniform(.34, .66), lado * R.uniform(.18, .21), lado * R.uniform(.75, .95), R.uniform(.20, .27))):
                brotes.append(M @ T(t, y, z_rama(w_, t, y) + .014) @ Rz(ang) @ Esc(lg, lg * R.choice((1, -1)), lg))
            t = R.uniform(.34, .50)   # mata montada sobre la rama: capas, no una chapa lisa
            brotes.append(M @ T(t, R.uniform(-.06, .06), z_rama(w_, t) + .074) @ Rz(R.uniform(-.35, .35)) @ Matrix.Rotation(radians(R.uniform(24, 30) if w_ == 'A' else R.uniform(14, 20)), 4, 'Y') @ Esc(.34, .36 * R.choice((1, -1)), .34))
            if i in (4, 5, 6) and k % 2 == 0 and len(pinas) < 7:
                p = M @ Vector((.82 + R.uniform(-.04, .04), .10 * R.choice((1, -1)), z_rama(w_, .82, .10) - .004)); pinas.append(p)
    # guía: el faldón alto estirado hacia arriba y tres ramitas paradas
    L_fal.append(T(0, 0, 6.78) @ Rz(1.1) @ Esc(.29, .29, 1.05))
    for k in range(3):
        M = T(0, 0, 6.70 - .06 * (k % 2)) @ Rz(.8 + k * 2 * pi / 3) @ Matrix.Rotation(radians(-38), 4, 'Y') @ Esc(.44, .46, .44); L_rama['B'].append(M)
        brotes.append(M @ T(.86, 0, z_rama('B', .86)) @ Esc(.30, .30, .30))
    # punta: dos hojas paradas en cruz y dos coronas de brotes
    for k in range(2): brotes.append(T(0, 0, 7.10) @ Rz(.6 + k * pi / 2) @ Matrix.Rotation(radians(-90), 4, 'Y') @ Esc(.50, .26, .26))
    for z, a, incl, l in ((6.86, .2, 18, .34), (6.84, 2.6, 26, .32), (6.88, 4.0, 14, .30), (6.90, 5.6, 30, .33), (7.12, 1.2, 46, .25), (6.96, 1.9, 32, .34), (6.98, 4.6, 40, .32), (7.00, 3.3, 36, .30), (7.20, .5, 52, .28), (7.22, 3.0, 56, .27), (7.24, 5.2, 54, .25)):
        brotes.append(T(0, 0, z) @ Rz(a) @ Matrix.Rotation(radians(-incl), 4, 'Y') @ Esc(l, l, l))

    # ================= tronco: raíces que abren, corteza en placas =================
    def _corteza(N):
        a = lin(0x75533c); v = N.n('Attribute', attribute_name='fibra').outputs['Vector']; z = N.xyz(N.pos())[2]
        def m(e): q = N.n('Mapping'); N.put(q.inputs['Vector'], v); q.inputs['Scale'].default_value = e; return q.outputs[0]
        placas = N.celdas(1, 'DISTANCE_TO_EDGE', m((19, 19, 7))); g = N.ruido(1, 4, .65, .4, m((26, 26, 6))); man = N.ruido(1, 3, .5, 0, m((7, 7, 4)))
        surco = N.rango(placas, .01, .14)
        col = N.mezcla(surco, mezcla(a, (0, 0, 0), .74), a); col = N.mezcla(N.rango(g, .46, .70, 0, .55), col, mezcla(a, (1, .86, .72), .34)); col = N.mezcla(N.rango(man, .46, .70, 0, .5), col, lin(0x7d776c))
        col = N.mezcla(N.rango(z, .02, .20, .55, 0), col, lin(0x33261c)); col = N.mezcla(N.rango(z, .62, 1.25, 0, .72), col, lin(0x1d140e))
        return dict(color=col, rug=.93, relieve=N.mat('ADD', surco, N.mat('MULTIPLY', g, .4)), prof=.016)
    corteza = K.material('corteza_pino', _corteza)
    def tronco(nombre, SEG, A, uv):
        V, F, U, fib = [], [], [], []
        for i, (z, r) in enumerate(A):
            for q in range(SEG):
                a = 2 * pi * q / SEG; m = 1 + ((.20, .09, .025)[i] * cos(3 * a + .5) + (.10, .06, .02)[i] * cos(2 * a + 2) if i < 3 and A[0][0] == 0 else 0); rr = r * m
                V.append(Vector((rr * cos(a), rr * sin(a), z))); fib.append((.16 * cos(a), .16 * sin(a), z))
        for i in range(len(A) - 1):
            for q in range(SEG):
                t = (q + 1) % SEG; F.append((i * SEG + q, i * SEG + t, (i + 1) * SEG + t, (i + 1) * SEG + q)); w = 2 * pi / SEG * .16
                U.append([(q * w, A[i][0]), ((q + 1) * w, A[i][0]), ((q + 1) * w, A[i + 1][0]), (q * w, A[i + 1][0])])
        o = K.pieza(V, F, corteza, uvs=U, suave=80, nombre=nombre, uv=uv)
        at = o.data.attributes.new('fibra', 'FLOAT_VECTOR', 'POINT'); at.data.foreach_set('vector', [c for f in fib for c in f]); return o
    troncos = [tronco('tronco', 12, [(0, .262), (.07, .192), (.24, .160), (.75, .140), (1.75, .112)], .36),
              tronco('guia', 5, [(1.75, .112), (4.4, .068), (7.08, .018)], .10)]

    troncos[1].name; K.P[troncos[1].name]['det'] = 1   # la guía queda tapada por el faldón: no hace falta de lejos

    # ================= piñas colgantes =================
    def _pina(N):
        a = lin(0x96704a); borde = N.n('TexVoronoi', feature='DISTANCE_TO_EDGE'); N.put(borde.inputs['Vector'], N.coord((36, 36, 34))); borde.inputs['Scale'].default_value = 1; borde.inputs['Randomness'].default_value = .35
        esc = N.rango(borde.outputs['Distance'], .02, .28)   # escamas parejas
        return dict(color=N.mezcla(esc, mezcla(a, (0, 0, 0), .68), mezcla(a, (1, .9, .7), .20)), rug=.75, relieve=esc, prof=.012)
    mpina = K.material('pina', _pina)
    pina = K.torno([(0, -.205), (.050, -.100), (.030, -.012), (0, .012)], (0, 0, 0), mpina, 5, nombre='pina', detalle=0, uv=.55, suave=60)

    # ================= armado: ajuste a la medida exacta y copias =================
    grupos = []
    for v in 'AB': grupos += [(o, L_rama[v]) for o in ramas[v]]
    grupos.append((brote, brotes))
    grupos.append((fal, L_fal))
    pts = np.array([tuple(M @ v.co) for o, L in grupos for M in L for v in o.data.vertices]); mn, mx = pts.min(0), pts.max(0)
    W, D, H = K.ficha['medidas']; sx, sy, sz = W / (mx[0] - mn[0]), D / (mx[1] - mn[1]), H / mx[2]
    AJ = Matrix.Translation((-(mn[0] + mx[0]) / 2 * sx, -(mn[1] + mx[1]) / 2 * sy, 0)) @ Matrix.Diagonal((sx, sy, sz, 1))
    print('ajuste copa', round(sx, 3), round(sy, 3), round(sz, 3), 'piso bajo', round(mn[2] * sz, 2))
    for o in troncos: o.data.transform(AJ)
    grupos.append((pina, [T(*p) @ Rz(R.uniform(0, 6)) @ Esc(*(R.uniform(.9, 1.15),) * 3) for p in pinas]))
    for o, L in grupos:
        L = [AJ @ M for M in L]
        L.sort(key=lambda M: M.determinant() < 0)   # la que se hornea, sin reflejar
        W0 = L[0]; o.data.transform(W0); inv = W0.inverted(); K.P[o.name]['cop'] += [M @ inv for M in L[1:]]
        if o is not pina: K.follaje(o, (0, 0, -1.2), .42)

    K.vista('desde abajo', (1.9, -2.9, .9), (0, 0, 2.5), 62)
    K.vista('ramas de cerca', (2.3, -3.9, 4.4), (.35, -.2, 3.6), 34)
    K.vista('tronco', (1.3, -3.0, 1.1), (0, 0, .85), 38)
    K.vista('a 15 m', (5, -14, 1.7), (0, 0, 3.8), 32)
