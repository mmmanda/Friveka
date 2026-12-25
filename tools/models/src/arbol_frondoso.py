# Árbol frondoso de vereda (fresno joven): tronco con raíces y 4 ramas, copa irregular de lóbulos cubiertos de hojas
# compuestas, con folíolos sueltos (geometría) que rompen la silueta. Lóbulos y folíolos se repiten compartiendo textura.
from kit import *
from mathutils.bvhtree import BVHTree
from mathutils.interpolate import poly_3d_calc

def modelo(K):
    R = random.Random(41); K.jaula = .045; K.ao = .12; K.fuerza_ao = 0   # la sombra propia se pinta a mano: la horneada manchaba las copias
    hojas = K.material('hojas', lambda N: dict(color=N.n('Attribute', attribute_name='hcol').outputs['Vector'], rug=.68, tinte=1))
    def _corteza(N):
        a = lin(0x7a6450); v = N.n('Attribute', attribute_name='fibra').outputs['Vector']; z = N.xyz(N.pos())[2]
        def m(e): q = N.n('Mapping'); N.put(q.inputs['Vector'], v); q.inputs['Scale'].default_value = e; return q.outputs[0]
        placas = N.celdas(1, 'DISTANCE_TO_EDGE', m((22, 22, 5))); g = N.ruido(1, 5, .65, .6, m((18, 18, 3.6))); f = N.ruido(1, 3, .6, 0, m((60, 60, 16))); man = N.ruido(1, 3, .5, 0, m((4, 4, 2.4)))
        surco = N.mat('MULTIPLY', N.rango(placas, 0, .17), N.rango(g, .30, .52)); h = N.mat('ADD', surco, N.mat('MULTIPLY', f, .3))
        col = N.mezcla(surco, mezcla(a, (0, 0, 0), .66), mezcla(a, (1, .93, .82), .08)); col = N.mezcla(N.rango(f, .45, .7, 0, .5), col, mezcla(a, (1, .93, .82), .28)); col = N.mezcla(N.rango(man, .48, .68, 0, .55), col, lin(0x8c8a76))
        col = N.mezcla(N.rango(z, 1.9, 2.9, 0, .45), col, mezcla(a, (0, 0, 0), .78)); col = N.mezcla(N.rango(z, .02, .22, .45, 0), col, lin(0x3d3228))
        return dict(color=col, rug=.93, relieve=h, prof=.012)
    corteza = K.material('corteza_fresno', _corteza)
    def pintar(o, col):
        a = o.data.attributes.new('hcol', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', [float(c) for f in col for c in f[:3]]); return o
    A, B, C = lin(0x35692c), lin(0x508b39), lin(0x8db451)
    def verde(t): t = max(0, min(1, t)); return mezcla(A, B, t * 2) if t < .5 else mezcla(B, C, t * 2 - 1)

    # ================= madera: tronco y ramas =================
    def tubo(ejes, seg, lobulos=None, corte=99, **kw):
        """tubo orgánico: ejes = [(x, y, z, radio)…]; lobulos(i, ángulo) = factor de radio; corte = anillo donde se parte la textura"""
        P = [Vector(e[:3]) for e in ejes]; n = len(P); V, F, U, fib = [], [], [], []; X = Vector((1, 0, 0)); L = 0
        for i in range(n):
            t = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized(); X = (X - t * X.dot(t)).normalized(); Y = t.cross(X); L += (P[i] - P[i - 1]).length if i else 0
            for q in range(seg): a = 2 * pi * q / seg; r = ejes[i][3] * (lobulos(i, a) if lobulos else 1); V.append(P[i] + X * (r * cos(a)) + Y * (r * sin(a))); fib.append((ejes[0][3] * cos(a) * .8 + r * cos(a) * .2, ejes[0][3] * sin(a) * .8 + r * sin(a) * .2, L))
        Ls = [0]
        for i in range(1, n): Ls.append(Ls[-1] + (P[i] - P[i - 1]).length)
        for i in range(n - 1):
            for q in range(seg): t = (q + 1) % seg; F.append((i * seg + q, i * seg + t, (i + 1) * seg + t, (i + 1) * seg + q)); w = [2 * pi / seg * ejes[j][3] for j in (i, i + 1)]; m = seg / 2 - (0 if i < corte else 40); U.append([((q - m) * w[0], Ls[i]), ((q + 1 - m) * w[0], Ls[i]), ((q + 1 - m) * w[1], Ls[i + 1]), ((q - m) * w[1], Ls[i + 1])])
        o = K.pieza(V, F, corteza, uvs=U, suave=80, **kw); a = o.data.attributes.new('fibra', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', [c for f in fib for c in f]); return o
    raiz = lambda i, a: 1 + (.20, .10, .035, .015)[min(i, 3)] * cos(3 * a + .6) + (.13, .08, .03, .025)[min(i, 3)] * cos(2 * a + 1)
    tubo([(0, 0, 0, .215), (.0, .0, .09, .156), (.004, 0, .30, .126), (.022, .006, .85, .112), (.032, .012, 1.45, .104), (.012, .012, 1.92, .108), (-.02, .0, 2.35, .096), (-.06, -.02, 2.95, .080), (-.03, -.01, 3.7, .048)], 10, raiz, corte=4, nombre='tronco', uv=.95)
    rama = tubo([(-.01, 0, 1.82, .080), (.12, 0, 2.08, .064), (.36, .01, 2.40, .052), (.66, .0, 2.78, .042), (1.05, .03, 3.45, .026)], 7, nombre='rama', uv=.5, detalle=1)
    def giro(ang, dz, s=1, inc=0): return Matrix.Translation((0, 0, 1.93 + dz)) @ Matrix.Rotation(radians(ang), 4, 'Z') @ Matrix.Rotation(radians(inc), 4, 'Y') @ Matrix.Scale(s, 4) @ Matrix.Translation((0, 0, -1.93))
    rama.matrix_world = giro(-12, -.02); K.P[rama.name]['cop'] += [giro(a, dz, s, inc) @ rama.matrix_world.inverted() for a, dz, s, inc in ((97, .26, .92, 3), (181, .02, 1.05, 7), (263, .16, .96, -3))]

    # una cicatriz de poda chica, horneada en el tronco
    leno, labio = K.madera(0x8a725a, eje='Z', veta=.4), K.pintura(0x6e5b49, brillo=.85)
    x, y, z, e = .030, -.102, 1.34, .62
    K.solo_relieve(K.torno([(0, .004), (.026 * e, .005), (.029 * e, .009)], (x, y, z), leno, 14, rot=(90, 0, 0), nombre='poda'), K.torno([(.025 * e, .004), (.033 * e, .013), (.043 * e, .009), (.054 * e, -.012)], (x, y, z), labio, 16, rot=(90, 0, 0), nombre='labio'))

    # ================= lóbulos (icosaedro deforme, radio 1) con las hojas horneadas =================
    lat = math.atan(.5)
    def sph(la, lo): return Vector((cos(la) * cos(lo), cos(la) * sin(lo), sin(la)))
    def lobulo(nombre, semilla, tono, uv, n=92, detalle=3):
        q = random.Random(semilla)
        V = [sph(pi / 2, 0)] + [sph(lat, 2 * pi * i / 5) for i in range(5)] + [sph(-lat, 2 * pi * (i + .5) / 5) for i in range(5)] + [sph(-pi / 2, 0)]
        V = [v * q.uniform(.86, 1.06) for v in V]; U = lambda i: 1 + i % 5; L = lambda i: 6 + i % 5; h = .9; F, UV = [], []
        for i in range(5):
            caras = [(0, U(i), U(i + 1)), (U(i), L(i), U(i + 1)), (U(i + 1), L(i), L(i + 1)), (L(i), 11, L(i + 1))]
            net = [[(i + .5, 2 * h), (i, h), (i + 1, h)], [(i, h), (i + .5, 0), (i + 1, h)], [(i + 1, h), (i + .5, 0), (i + 1.5, 0)], [(i + .5, 0), (i + 1, -h), (i + 1.5, 0)]]
            for f, uvf in zip(caras, net): # cada cara se abomba con un punto en el centro: silueta redonda y con bultos
                m = len(V); V.append((V[f[0]] + V[f[1]] + V[f[2]]).normalized() * q.uniform(.95, 1.13)); cu = (sum(u for u, v in uvf) / 3, sum(v for u, v in uvf) / 3)
                du, dv = (-3.0, -3.0) if i >= 3 else (0, 0)
                for e in range(3): F.append((f[e], f[(e + 1) % 3], m)); UV.append([(u + du, v + dv) for u, v in (uvf[e], uvf[(e + 1) % 3], cu)])
        o = K.pieza(V, F, hojas, uvs=UV, nombre=nombre, suave=80, uv=uv, detalle=detalle); bv = BVHTree.FromPolygons(V, F)
        def sup(d): d = d.normalized(); return bv.ray_cast(d * 3, -d)[0]
        W, FW, col = [], [], []
        def hoja(ap, x, y, hh, ang, l, w, t, sube):
            c, s = cos(ang), sin(ang); b = len(W)
            for lado in (1, -1):
                for tt, qq in ((0, 0), (.5, 0), (1, 0), (.68, .74), (.34, 1), (.1, .55)):
                    dx, dy = tt * l, lado * qq * w / 2; W.append(ap(x + dx * c - dy * s, y + dx * s + dy * c, hh + sube * tt * (1.25 - tt * .6) + qq * w * .2)); k = (1.3 if qq == 0 else .92) * (1.07 if lado > 0 else .88); col.append([min(1, e * k) for e in verde(t)])
                for j, inv in ((0, 0), (6, 1)):
                    for f in ((0, 1, 4, 5), (1, 2, 3, 4)): g = [b + j + e for e in f]; FW.append(g[::-1] if inv else g)
        for k in range(n):
            zz = 1 - 2 * (k + .5) / n; a = k * 2.39996 + q.uniform(-.2, .2); d = Vector((sqrt(1 - zz * zz) * cos(a), sqrt(1 - zz * zz) * sin(a), zz))
            e1 = d.orthogonal().normalized(); e2 = d.cross(e1); capa = q.random()
            def ap(x, y, hh, d=d, e1=e1, e2=e2): v = (d + e1 * x + e2 * y).normalized(); p = sup(v); return tuple(p + v * hh)
            ang = q.uniform(0, 6.28); Lr = q.uniform(.42, .54); curva = q.uniform(-.35, .35); t0 = tono + .42 * capa + .20 * d.z - .20
            for i in range(4):
                t = i / 3; ad = ang + curva * t; px, py = Lr * (t - .5) * cos(ang + curva * t / 2), Lr * (t - .5) * sin(ang + curva * t / 2); hh = -.008 + .045 * capa
                for lado in ((1, -1) if i < 3 else (0,)): hoja(ap, px, py, hh + q.uniform(-.003, .003), ad + lado * q.uniform(.8, 1.1), .275 * q.uniform(.85, 1.12), .140 * q.uniform(.88, 1.12), t0 + q.uniform(-.10, .10) + .08 * t, q.uniform(-.002, .016))
        b = len(W); W += [tuple(v * .962) for v in V]; FW += [[b + e for e in f] for f in F]; col += [verde(tono - .44 + .12 * v.z) for v in V]   # fondo más oscuro: cada hoja se recorta
        al = pintar(K.pieza(W, FW, hojas, nombre=nombre + '_alta'), col)
        K.version_alta(o, al); o['fondo'] = len(W) - len(V); return o
    lob = lobulo('lob', 5, .54, .92, n=86)
    chico = lobulo('lob_chico', 9, .50, .55, n=64, detalle=1)

    # ================= armado de la copa: (x, y, z, radio, achatado) =================
    LOB = [(.30, .05, 5.68, .80, .86), (-.72, -.20, 5.20, .92, .84), (.96, .26, 4.98, .86, .82), (-1.52, .12, 4.25, .78, .80), (-.80, -.90, 3.92, .86, .80),
           (1.56, -.08, 3.82, .78, .78), (.82, .84, 3.75, .86, .80), (-.72, .88, 3.66, .86, .80), (.10, -.05, 4.22, 1.28, .96)]
    CHICOS = [(.74, -.90, 4.08, .82, .80), (.22, -.76, 4.92, .84, .80), (-.18, .76, 5.00, .86, .82), (-1.12, -.28, 3.20, .62, .76), (.82, -.22, 3.10, .58, .76)]
    TODOS = LOB + CHICOS
    def M_lob(l, a): return Matrix.Translation(l[:3]) @ Matrix.Rotation(R.uniform(-.3, .3), 4, 'X') @ Matrix.Rotation(R.uniform(-.3, .3), 4, 'Y') @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Diagonal((l[3], l[3], l[3] * l[4], 1))
    ML = [M_lob(l, R.uniform(0, 6.28)) for l in LOB]; MC = [M_lob(l, R.uniform(0, 6.28)) for l in CHICOS]
    def dentro(p, j, k=1.0): l = TODOS[j]; d = p - Vector(l[:3]); return sqrt(d.x ** 2 + d.y ** 2 + (d.z / l[4]) ** 2) / l[3] < k

    # ================= folíolos sueltos (geometría): tres tonos + los del nivel medio =================
    LL, WW = .28, .135
    PERF = ((0, 0, 0), (.22, .40, .014), (.55, .49, .010), (1, 0, -.028))   # (largo, semiancho, caída)
    def ancho(t): return float(np.interp(t, [p[0] for p in PERF], [p[1] for p in PERF])) * WW
    def alto_h(t): return float(np.interp(t, [p[0] for p in PERF], [p[2] for p in PERF]))
    def foliolo(nombre, tono, detalle, uv):
        V = [(0, 0, 0)] + [(LL * t, lado * w * WW, h) for lado in (1, -1) for t, w, h in PERF[1:3]] + [(LL, 0, PERF[3][2])]   # 0, I1, I2, D1, D2, punta
        F = [(0, 3, 1), (1, 3, 4), (1, 4, 2), (2, 4, 5)]
        o = K.pieza(V, F, hojas, uvs=[[(V[i][0], V[i][1]) for i in f] for f in F], nombre=nombre, suave=80, detalle=detalle, uv=uv)
        # versión de horneado: nervio central claro, nervaduras y borde
        W, FW, col = [], [], []; qs = (-1.06, -.6, -.09, 0, .09, .6, 1.06); ts = (0, .07, .15, .22, .30, .38, .46, .55, .63, .71, .79, .86, .93, 1)
        nt = len(ts) - 1
        for i, t in enumerate(ts):
            for q in qs:
                W.append((LL * t, q * ancho(t), alto_h(t) - (1 - abs(min(1, abs(q)))) * .006))
                ner = .14 if (i - int(abs(q) * 3)) % 3 == 0 and abs(q) > .1 else 0
                e = verde(tono + .10 * t + ner - (.10 if abs(q) > 1 else 0)); k = (1.4 if abs(q) < .05 else 1.0) * (1.05 if q > 0 else .9); col.append([min(1, c * k) for c in e])
        m = len(qs)
        for i in range(nt):
            for j in range(m - 1): a = i * m + j; FW.append((a, a + m, a + m + 1, a + 1))
        al = pintar(K.pieza(W, FW, hojas, nombre=nombre + '_alta'), col); K.version_alta(o, al); return o
    FOL = [foliolo('fol_claro', .66, 0, 2.0), foliolo('fol_medio', .50, 0, 2.0), foliolo('fol_oscuro', .28, 0, 2.0), foliolo('fol_nivel1', .52, 1, 1.4)]

    # puntos de apoyo: superficie exterior de la unión de lóbulos, repartidos parejo
    cand = []
    piel = [(M, BVHTree.FromPolygons([v.co.copy() for v in o.data.vertices], [list(q.vertices) for q in o.data.polygons])) for o, L in ((lob, ML), (chico, MC)) for M in L]
    for i, (M, bv) in enumerate(piel):
        for k in range(260):
            z = 1 - 2 * (k + .5) / 260; a = k * 2.39996 + i; d = Vector((sqrt(1 - z * z) * cos(a), sqrt(1 - z * z) * sin(a), z))
            p = M @ bv.ray_cast(d * 3, -d)[0]
            if any(dentro(p, j, .93) for j in range(len(TODOS)) if j != i): continue
            cand.append((p, (M.to_3x3().inverted().transposed() @ d).normalized()))
    R.shuffle(cand)
    def repartir(n, c):
        el = [c[0]]; dist = [(p - c[0][0]).length for p, _ in c]
        while len(el) < n: j = max(range(len(c)), key=lambda t: dist[t]); el.append(c[j]); q = c[j][0]; dist = [min(e, (p - q).length) for e, (p, _) in zip(dist, c)]
        return el
    N_RAM, N_MED = 116, 22
    ramas = repartir(N_RAM + N_MED, cand); R.shuffle(ramas)
    lugares = [[], [], [], []]
    def marco(p, x, n, roll, s):
        x = x.normalized(); z = (n - x * n.dot(x)).normalized(); z = Matrix.Rotation(roll, 3, x) @ z; y = z.cross(x)
        return Matrix(((x.x, y.x, z.x, p.x), (x.y, y.y, z.y, p.y), (x.z, y.z, z.z, p.z), (0, 0, 0, 1))) @ Matrix.Scale(s, 4)
    for k, (p, n) in enumerate(ramas):
        abajo = Vector((0, 0, -1)) - n * (-n.z); abajo = abajo.normalized() if abajo.length > .2 else n.orthogonal().normalized()
        t = Matrix.Rotation(R.uniform(-1.9, 1.9), 3, n) @ abajo; el = R.uniform(.20, .80) + .30 * max(0, n.z - .4); eje = t * cos(el) + n * sin(el)
        base = p + n * R.uniform(-.03, .025) - eje * .05
        if k >= N_RAM: # nivel medio: dos folíolos grandes
            for lado in (1, -1): lugares[3].append(marco(base, Matrix.Rotation(lado * R.uniform(.45, .75), 3, n) @ eje, n, R.uniform(-.5, .5), R.uniform(.95, 1.2)))
            continue
        luz = n.z * .55 + (p.z - 4.3) * .28 + R.uniform(-.55, .55); g = 0 if luz > .28 else 1 if luz > -.38 else 2
        s = R.uniform(.82, 1.12)
        for j, (lado, av) in enumerate(((0, .10), (1, .02), (-1, .05))):
            d = Matrix.Rotation(lado * R.uniform(.80, 1.15), 3, n) @ eje
            lugares[g].append(marco(base + eje * av, d, n, R.uniform(-.6, .6), s * (1.08 if j == 0 else .92)))

    def normales_de_horneado(o, al):
        '''la versión de horneado lleva normales redondeadas (no las de cada cara): el relieve horneado borra las facetas del lóbulo'''
        me = o.data; me.update(); P = [v.co.copy() for v in me.vertices]; F = [list(q.vertices) for q in me.polygons]; vn = [Vector(v.normal) for v in me.vertices]; bv = BVHTree.FromPolygons(P, F); N = []
        for i, v in enumerate(al.data.vertices):
            co, _, f, _ = bv.find_nearest(v.co); n = sum((vn[j] * q for j, q in zip(F[f], poly_3d_calc([P[j] for j in F[f]], co))), Vector()).normalized(); a = (i // 12) * 2.39996   # leve inclinación distinta por hoja
            N.append((n + Vector((cos(a), sin(a), cos(2.7 * a))) * (.09 if i < o['fondo'] else 0)).normalized())
        al.data.polygons.foreach_set('use_smooth', [True] * len(al.data.polygons)); al.data.normals_split_custom_set_from_vertices(N)

    # ajuste fino: la copa entra justo en 4,6 × 4,0 m y termina en 6,4 m
    grupos = [(lob, ML), (chico, MC)] + list(zip(FOL, lugares))
    pts = np.array([tuple(M @ v.co) for o, L in grupos for M in L for v in o.data.vertices]); mn, mx = pts.min(0), pts.max(0); W, D, H = K.ficha['medidas']; sx, sy = W / (mx[0] - mn[0]), D / (mx[1] - mn[1]); z0 = 2.30; sz = (H - z0) / (mx[2] - mn[2])
    AJ = Matrix.Translation((-(mn[0] + mx[0]) / 2 * sx, -(mn[1] + mx[1]) / 2 * sy, z0 - mn[2] * sz)) @ Matrix.Diagonal((sx, sy, sz, 1)); print('ajuste copa', round(sx, 3), round(sy, 3), round(sz, 3), [len(L) for o, L in grupos])
    # la copia que se hornea de cada pieza tiene que estar despejada: lóbulos arriba y al costado, folíolos lejos de ambos
    grupos = [(o, [AJ @ M for M in L]) for o, L in grupos]
    grupos[0][1].sort(key=lambda M: -M.translation.z); grupos[1][1].sort(key=lambda M: M.translation.z)
    libres = [grupos[0][1][0], grupos[1][1][0]]; usados = []
    for o, L in grupos[2:]:
        def aire(M):
            c = M @ Vector((LL / 2, 0, 0)); d = min((c - Q.translation).length - Q.to_scale().x * 1.15 for Q in libres)
            return min([d] + [(c - u).length - .35 for u in usados]) + .08 * c.z
        j = max(range(len(L)), key=lambda i: aire(L[i])); L.insert(0, L.pop(j)); usados.append(L[0] @ Vector((LL / 2, 0, 0)))
    for o, L in grupos:
        W0 = L[0]; o.data.transform(W0)   # en la malla y no en el objeto: un objeto no admite el sesgo del ajuste
        if K.P[o.name]['alta']: K.P[o.name]['alta'].data.transform(W0)
        if o.name.startswith('lob'): normales_de_horneado(o, K.P[o.name]['alta'])
        inv = W0.inverted(); K.P[o.name]['cop'] += [M @ inv for M in L[1:]]; K.follaje(o, (0, 0, 3.3), .55)
    K.vista('desde abajo', (1.5, -2.6, 1.5), (0, 0, 3.1), 60)
    K.vista('copa de cerca', (2.6, -4.2, 3.4), (.5, 0, 4.1), 32)
    K.vista('tronco', (.9, -2.2, 1.5), (0, 0, 1.05), 48)
    K.vista('a 15 m', (5, -14, 1.7), (0, 0, 3.2), 30)
