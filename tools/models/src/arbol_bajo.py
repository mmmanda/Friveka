# Lapacho amarillo ornamental (árbol bajo de calle): tronco fino de corteza fisurada con raíces, horqueta con cuello,
# 4 ramas nudosas y ramitas; copa ancha, achatada, hecha de 25 ramilletes (núcleos abollados con textura de racimo)
# cubiertos de flores de 5 pétalos en geometría y hojas palmadas, puestas solo donde se ven (una pieza de cada una, repetida).
# Nivel lejano: los 9 ramilletes grandes + tronco.
from kit import *
from PIL import Image, ImageDraw
from mathutils.bvhtree import BVHTree

AW, AH = 2048, 4096   # atlas: 3 franjas de racimo (2048×1024) + 3 flores de 512 + 1 hoja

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
    for t, T in enumerate(TONOS):
        fr = Image.new('RGB', (AW, 1024), T[3]); d = ImageDraw.Draw(fr)
        def reparto(paso):
            for j in range(int(1024 / paso) + 2):
                for i in range(int(AW / paso) + 2): yield (i + (j % 2) * .5) * paso + q.uniform(-.3, .3) * paso, j * paso * .9 + q.uniform(-.3, .3) * paso
        for x, y in reparto(88): flor(d, x, y, q.uniform(56, 68), q.uniform(0, 6.3), T, q, .80)          # capa de fondo, en sombra
        for _ in range(95):
            x, y = q.uniform(0, AW), q.uniform(0, 1024); a = q.uniform(0, 6.3)
            for da in (-.75, 0, .75): hojita(d, x, y, q.uniform(62, 84), q.uniform(30, 38), a + da, tono(verde, q.uniform(.75, 1.05)))
        for x, y in reparto(132):
            R = q.uniform(52, 70); d.ellipse((x - R * .9, y - R * .75, x + R * .9, y + R * 1.05), fill=tono(T[3], .92))   # sombra propia
            flor(d, x, y, R, q.uniform(0, 6.3), T, q, q.uniform(.96, 1.05))
        img.paste(fr, (0, t * 1024))
        fl = Image.new('RGB', (512, 512), tono(T[0], .70)); d = ImageDraw.Draw(fl); flor(d, 256, 256, 268, -pi / 2, T, random.Random(3 + t))
        img.paste(fl, (t * 512, 3072))
    ho = Image.new('RGB', (512, 512), tono(verde, .92)); d = ImageDraw.Draw(ho)
    d.polygon([(0, 256), (512, 256), (512, 512), (0, 512)], fill=tono(verde, .80))
    d.line([(0, 256), (512, 256)], fill=tono(verde, 1.4), width=18)
    for i in range(1, 7):
        for s in (-1, 1): d.line([(i * 70 - 30, 256), (i * 70 + 60, 256 + s * 190)], fill=tono(verde, 1.22), width=9)
    img.paste(ho, (1536, 3072)); return img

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

    # ====================== ramilletes: geometría en radio de referencia R0 ======================
    R0 = .5; lat = math.atan(.5); h_ = .866
    def sph(la, lo): return Vector((cos(la) * cos(lo), cos(la) * sin(lo), sin(la)))
    ICO = [sph(pi / 2, 0)] + [sph(lat, 2 * pi * i / 5) for i in range(5)] + [sph(-lat, 2 * pi * (i + .5) / 5) for i in range(5)] + [sph(-pi / 2, 0)]
    def nucleo(semilla, t, nombre, det):
        q = random.Random(semilla)
        V = [v * R0 * q.uniform(.86, 1.0) * (1.0 if det == 3 else .90) for v in ICO]; V = [Vector((v.x, v.y, v.z * (.90 if v.z > 0 else .80))) for v in V]   # casi redondo: las flores rompen el contorno
        U = lambda i: 1 + i % 5; L = lambda i: 6 + i % 5; F, uv, cuv = [], [], []
        for i in range(5):   # red desplegada del icosaedro: la textura sigue de una cara a la otra
            caras = [(0, U(i), U(i + 1)), (U(i), L(i), U(i + 1)), (U(i + 1), L(i), L(i + 1)), (L(i), 11, L(i + 1))]
            net = [[(i + .5, 2 * h_), (i, h_), (i + 1, h_)], [(i, h_), (i + .5, 0), (i + 1, h_)], [(i + 1, h_), (i + .5, 0), (i + 1.5, 0)], [(i + .5, 0), (i + 1, -h_), (i + 1.5, 0)]]
            for f, n_ in zip(caras, net):
                F.append(f); uv.append([(a * .42, b * .42) for a, b in n_]); cuv.append([uvpx(40 + a * 355, t * 1024 + 974 - (b + h_) * 355) for a, b in n_])
        o = K.pieza(V, F, mat, nombre=nombre, suave=80, detalle=1, uvs=uv, cartel=cuv, uv=1.15)
        return o, BVHTree.FromPolygons(V, F)

    def flor_unica(t):
        """flor de 5 pétalos en copa, mirando a +Z, radio 1"""
        V, F, UV, C = [(0, 0, -.30)], [], [], []
        for i in range(5):
            b = len(V); cuv = [uvpx(t * 512 + 256, 3072 + 256)]; uvl = [(0, 0)]
            for a in (2 * pi * i / 5 - .56, 2 * pi * i / 5 + .56):
                V.append((cos(a), sin(a), .06 if i % 2 else 0)); uvl.append((cos(a) * .16, sin(a) * .16))
                am = a + pi / 2; cuv.append(uvpx(t * 512 + 256 + 246 * cos(am), 3072 + 256 - 246 * sin(am)))
            F.append((0, b, b + 1)); UV.append(uvl); C.append(cuv)
        return K.pieza(V, F, mat, nombre='flor%d' % t, suave=80, detalle=0, uvs=UV, cartel=C, uv=1.5)
    def hojas_unicas():
        """hoja palmada: folíolos angostos que salen de un punto, en el plano XY"""
        V, F, UV, C = [], [], [], []; tx = lambda u, v: uvpx(1536 + 10 + u * 490, 3072 + 256 - v * 250)
        for j, da in enumerate((-1.05, 0, 1.05)):
            eje = Vector((cos(da), sin(da), .12)); lado = Vector((-sin(da), cos(da), 0)); L = 1.15 if j == 1 else .92; w = L * .19; b = len(V)
            V += [(0, 0, 0), tuple(eje * (L * .5) - lado * w), tuple(eje * L - Vector((0, 0, .1))), tuple(eje * (L * .5) + lado * w)]
            lp = [(0, j * .1), (.13, j * .1 - .045), (.26, j * .1), (.13, j * .1 + .045)]; cp = [tx(0, 0), tx(.5, -1), tx(1, 0), tx(.5, 1)]
            for tri in ((0, 1, 2), (0, 2, 3)): F.append(tuple(b + i for i in tri)); UV.append([lp[i] for i in tri]); C.append([cp[i] for i in tri])
        return K.pieza(V, F, mat, nombre='hojas', suave=80, detalle=0, uvs=UV, cartel=C, uv=1.2)
    def marco(p, x, z, s):
        x = (x - z * x.dot(z)).normalized(); y = z.cross(x)
        return Matrix(((x.x, y.x, z.x, p.x), (x.y, y.y, z.y, p.y), (x.z, y.z, z.z, p.z), (0, 0, 0, 1))) @ Matrix.Scale(s, 4)
    VARS, BVH = [], []
    for nombre, semilla, t, det in (('luz', 4, 0, 3), ('sombra', 11, 2, 3), ('medio', 8, 1, 1)):
        o, bv = nucleo(semilla, t, 'nucleo_' + nombre, det)
        VARS.append((o, t)); BVH.append(bv)

    # ====================== armado de la copa: (x, y, z, radio, variante) ======================
    def pol(az, r, z): return (r * cos(radians(az)), r * sin(radians(az)), z)
    PUFS = []
    def puf(az, r, z, rad, v): PUFS.append([Vector(pol(az, r, z)), rad, v])
    # los 9 grandes (variantes 0 y 1) se enciman entre sí: arman la silueta y son los únicos del nivel lejano
    puf(20, .06, 4.16, .74, 0); puf(48, .70, 3.82, .70, 0); puf(172, .74, 3.86, .72, 0); puf(284, .72, 3.76, .68, 0)
    puf(352, 1.12, 3.40, .64, 1); puf(108, 1.08, 3.40, .68, 1); puf(226, 1.10, 3.34, .68, 1); puf(150, .20, 3.52, .66, 1); puf(312, 1.02, 3.24, .62, 1)
    # relleno (variante 2), más chicos, rompen el contorno
    for az, r, z, rad in ((112, .72, 4.10, .43), (232, .70, 4.14, .41), (346, .82, 4.06, .40), (22, 1.40, 3.74, .36), (80, 1.38, 3.66, .38), (140, 1.28, 3.66, .37),
                          (200, 1.48, 3.60, .36), (262, 1.36, 3.70, .39), (328, 1.46, 3.66, .35), (285, 1.42, 3.24, .34), (8, 1.46, 3.42, .31), (207, 1.45, 3.34, .31)):
        puf(az, r, z, rad, 2)
    rot = [Matrix.Rotation(R.uniform(-.28, .28), 4, 'X') @ Matrix.Rotation(R.uniform(-.28, .28), 4, 'Y') @ Matrix.Rotation(R.uniform(0, 6.28), 4, 'Z') for _ in PUFS]
    for p in PUFS: p[1] *= .93
    VL = [[Vector(v.co) for v in o.data.vertices] for o, _ in VARS]
    def M_de(i): p, rad, v = PUFS[i]; a, h = (.99, .95) if v < 2 else (.90, .86); return Matrix.Translation(p) @ rot[i] @ Matrix.Diagonal((a * rad / R0, a * rad / R0, h * rad / R0, 1))
    def limites():
        P = np.array([tuple(M_de(i) @ v) for i in range(len(PUFS)) for v in VL[PUFS[i][2]]]); return P.min(0), P.max(0)
    W, D, H = K.ficha['medidas']; borde = .17   # lo que sobresalen las flores alrededor de los núcleos
    for _ in range(8):   # la copa entra justo en la medida de la ficha y queda centrada
        mn, mx = limites(); cx, cy = (mn[0] + mx[0]) / 2, (mn[1] + mx[1]) / 2; ex, ey = mx[0] - mn[0], mx[1] - mn[1]
        for p in PUFS:
            p[0].x = (p[0].x - cx) * (1 + (W - 2 * borde - ex) / ex * 1.1); p[0].y = (p[0].y - cy) * (1 + (D - 2 * borde - ey) / ey * 1.1); p[0].z += H - borde * .8 - mx[2]
    MATS = [M_de(i) for i in range(len(PUFS))]

    # flores y hojas: solo en la superficie que se ve (nunca enterradas dentro de otro ramillete), repartidas parejo
    INV = [M.inverted() for M in MATS]; centro = Vector((0, 0, 3.35)); cand = []
    for i, M in enumerate(MATS):
        nm = M.to_3x3().inverted().transposed(); bv = BVH[PUFS[i][2]]
        for k in range(150):
            z = 1 - 2 * (k + .5) / 150; a = k * 2.39996 + i; d = Vector((sqrt(1 - z * z) * cos(a), sqrt(1 - z * z) * sin(a), z))
            h = bv.ray_cast(d * 2, -d)[0]
            if h is None: continue
            p = M @ h; n = (nm @ d).normalized(); fuera = n.dot((p - centro).normalized())
            if fuera < -.15: continue
            q_ = p + n * .07
            if any((INV[j] @ q_).length < R0 * .86 for j in range(len(PUFS)) if j != i): continue
            cand.append((p, n, VARS[PUFS[i][2]][1], fuera))
    CP = np.array([tuple(c[0]) for c in cand])
    def repartir(n, peso, primero=0):
        el = [primero]; dist = np.linalg.norm(CP - CP[primero], axis=1) * peso
        while len(el) < n: j = int(np.argmax(dist)); el.append(j); dist = np.minimum(dist, np.linalg.norm(CP - CP[j], axis=1) * peso)
        return el
    N_FLOR, N_HOJA = 280, 46
    peso = np.array([.75 + .35 * max(0, c[3]) + .25 * max(0, -c[1].z) for c in cand])   # prioridad al contorno y a la panza (se mira desde abajo)
    sitios = repartir(N_FLOR, peso, max(range(len(cand)), key=lambda k: cand[k][0].z))
    q = random.Random(12); flores, hojas_p = [[], [], []], []
    for j in sitios:
        p, n, t, _ = cand[j]; n2 = (n + Vector((q.uniform(-.55, .55), q.uniform(-.55, .55), q.uniform(-.3, .55)))).normalized()
        x = n2.orthogonal().normalized(); x = Matrix.Rotation(q.uniform(0, 6.28), 3, n2) @ x
        flores[t].append(marco(p + n * q.uniform(.03, .065), x, n2, q.uniform(.125, .165)))
    libres = [j for j in range(len(cand)) if min(np.linalg.norm(CP[j] - CP[k]) for k in sitios) > .06 and cand[j][3] > .25 and cand[j][1].z > -.55]
    CP = CP[libres]
    for j in repartir(N_HOJA, np.ones(len(libres)), 7):
        p, n, _, _ = cand[libres[j]]; x = n.orthogonal().normalized(); x = Matrix.Rotation(q.uniform(0, 6.28), 3, n) @ x
        hojas_p.append(marco(p + n * .025, x + n * .4, (n - x * .4).normalized(), .21 * q.uniform(.9, 1.12)))

    # todo junto entra en la medida exacta (se corre la posición, no el tamaño de las piezas)
    FL = [flor_unica(t) for t in range(3)]; HO = hojas_unicas(); BF = [tuple(v.co) for v in FL[0].data.vertices]; BH = [tuple(v.co) for v in HO.data.vertices]
    sueltas = [(M, BF) for L in flores for M in L] + [(M, BH) for M in hojas_p] + [(M, VL[PUFS[i][2]]) for i, M in enumerate(MATS)]
    k = [1.0, 1.0]; t_ = Vector((0, 0, 0))
    def mover(M): N = M.copy(); p = M.translation; N.translation = Vector((p.x * k[0], p.y * k[1], p.z)) + t_; return N
    for _ in range(14):
        P = np.array([tuple(mover(M) @ Vector(v)) for M, L in sueltas for v in L]); mn, mx = P.min(0), P.max(0)
        for e, tot in enumerate((W, D)): k[e] *= 1 + (tot - (mx[e] - mn[e])) / (tot - .5); t_[e] -= (mn[e] + mx[e]) / 2
        t_.z += H - mx[2]
    MATS = [mover(M) for M in MATS]; flores = [[mover(M) for M in L] for L in flores]; hojas_p = [mover(M) for M in hojas_p]
    for i, p in enumerate(PUFS): p[0] = MATS[i].translation.copy()

    def repetir(o, lugares):
        M0 = lugares[0]; o.data.transform(M0); inv = M0.inverted(); K.P[o.name]['cop'] += [M @ inv for M in lugares[1:]]; K.follaje(o, (0, 0, 2.9), .84)
    for v, (o, t) in enumerate(VARS):
        L = sorted((i for i in range(len(PUFS)) if PUFS[i][2] == v), key=lambda i: -PUFS[i][0].z)   # hornea la copia más alta
        repetir(o, [MATS[i] for i in L])
    for t in range(3): repetir(FL[t], sorted(flores[t], key=lambda M: -M.translation.z))
    repetir(HO, sorted(hojas_p, key=lambda M: -M.translation.z))


    # ====================== domo: cuerpo liso de la copa (único que se ve de lejos; de cerca queda tapado por los ramilletes) ======================
    DK = .80
    def domo():
        PT = np.array([tuple(MATS[i] @ v) for i in range(len(PUFS)) for v in VL[PUFS[i][2]]]); zmax, zmin = PT[:, 2].max(), PT[:, 2].min(); NC = 12
        ang = np.arctan2(PT[:, 1], PT[:, 0]); anillos = []
        for f in (.14, .40, .64, .86):
            zj = zmax - f * (zmax - zmin); fila = []
            for i in range(NC):
                th = 2 * pi * i / NC; dth = np.abs((ang - th + pi) % (2 * pi) - pi); sel = (np.abs(PT[:, 2] - zj) < .24) & (dth < radians(17))
                fila.append(float(np.max(PT[sel, 0] * cos(th) + PT[sel, 1] * sin(th))) if sel.any() else .5)
            fila = [.5 * fila[i] + .25 * (fila[i - 1] + fila[(i + 1) % NC]) for i in range(NC)]; anillos.append((zj, [r * DK for r in fila]))
        zt, zb = zmax - .10, zmin + .60; V = [(0, 0, zt)]; F, UV, C = [], [], []
        for zj, fila in anillos:
            for i in range(NC): th = 2 * pi * i / NC; V.append((fila[i] * cos(th), fila[i] * sin(th), zj))
        V.append((0, 0, zb)); FAJA = [(0, 60), (0, 530), (1, 60), (2, 60), (2, 530)]   # (franja de tono, y): arriba luz, abajo sombra
        def cara(ids, i, r, pts):   # pts: (fracción en la columna, borde 0 arriba / 1 abajo)
            t, y0 = FAJA[r]; x0 = 100 + (i % 3) * 650; F.append(ids)
            UV.append([((i + f) * .8, (r + e) * .45) for f, e in pts]); C.append([uvpx(x0 + f * 620, t * 1024 + y0 + e * 420) for f, e in pts])
        R_ = lambda j, i: 1 + (j - 1) * NC + i % NC
        for i in range(NC):
            cara((0, R_(1, i), R_(1, i + 1)), i, 0, [(.5, 0), (0, 1), (1, 1)])
            for r, j in ((1, 1), (2, 2), (3, 3)):
                cara((R_(j, i), R_(j + 1, i), R_(j, i + 1)), i, r, [(0, 0), (0, 1), (1, 0)])
                cara((R_(j, i + 1), R_(j + 1, i), R_(j + 1, i + 1)), i, r, [(1, 0), (0, 1), (1, 1)])
            cara((R_(4, i), len(V) - 1, R_(4, i + 1)), i, 4, [(0, 0), (.5, 1), (1, 0)])
        o = K.pieza(V, F, mat, nombre='domo', suave=80, detalle=3, uvs=UV, cartel=C, uv=.45); K.follaje(o, (0, 0, 2.9), .84); return o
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
