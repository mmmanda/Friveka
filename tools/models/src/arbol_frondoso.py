# Árbol frondoso de vereda (fresno joven): tronco con raíces y horqueta, copa de lóbulos cubiertos por penachos de hojas compuestas.
# Las hojas (miles) se modelan de verdad y se hornean sobre lóbulos y penachos; todo se repite compartiendo textura.
from kit import *
from mathutils.bvhtree import BVHTree

def modelo(K):
    R = random.Random(41); K.jaula = .05; K.ao = .16; K.fuerza_ao = .62
    hojas = K.material('hojas', lambda N: dict(color=N.n('Attribute', attribute_name='hcol').outputs['Vector'], rug=.66, tinte=1))
    def _corteza(N):
        a = lin(0x75604b); v = N.n('Attribute', attribute_name='fibra').outputs['Vector']
        def m(e): q = N.n('Mapping'); N.put(q.inputs['Vector'], v); q.inputs['Scale'].default_value = e; return q.outputs[0]
        placas = N.celdas(1, 'DISTANCE_TO_EDGE', m((26, 26, 5.2))); g = N.ruido(1, 5, .65, .6, m((20, 20, 3.4))); f = N.ruido(1, 3, .6, 0, m((70, 70, 14))); man = N.ruido(1, 3, .5, 0, m((3, 3, 2)))
        surco = N.mat('MULTIPLY', N.rango(placas, 0, .16), N.rango(g, .30, .52)); h = N.mat('ADD', surco, N.mat('MULTIPLY', f, .35))
        col = N.mezcla(surco, mezcla(a, (0, 0, 0), .60), a); col = N.mezcla(N.rango(f, .42, .7, 0, .55), col, mezcla(a, (1, .93, .82), .28)); col = N.mezcla(N.rango(man, .45, .72, 0, .35), col, lin(0x7d7a62)); return dict(color=col, rug=.93, relieve=h, prof=.011)
    corteza = K.material('corteza_fresno', _corteza)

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
    raiz = lambda i, a: 1 + (.17, .09, .035, .015)[min(i, 3)] * cos(3 * a + .6) + (.12, .07, .03, .025)[min(i, 3)] * cos(2 * a + 1)
    tronco = tubo([(0, 0, 0, .205), (.0, .0, .09, .152), (.004, 0, .30, .122), (.022, .006, .85, .108), (.03, .012, 1.45, .100), (.012, .012, 1.95, .104), (-.01, .0, 2.25, .098), (-.03, -.02, 2.60, .074), (-.02, -.01, 3.05, .055)], 10, raiz, corte=4, nombre='tronco')
    rama = tubo([(-.02, 0, 1.93, .080), (.075, 0, 2.10, .070), (.21, .01, 2.36, .056), (.42, .02, 2.72, .046), (.74, 0, 3.25, .030)], 7, nombre='rama', detalle=1, uv=.9)
    def giro(ang, dz, s=1, inc=0): return Matrix.Translation((-.0, 0, 1.93 + dz)) @ Matrix.Rotation(radians(ang), 4, 'Z') @ Matrix.Rotation(radians(inc), 4, 'Y') @ Matrix.Scale(s, 4) @ Matrix.Translation((0, 0, -1.93))
    rama.matrix_world = giro(-52, .02); K.P[rama.name]['cop'] += [giro(a, dz, s, inc) @ rama.matrix_world.inverted() for a, dz, s, inc in ((74, .16, .95, 6), (196, -.10, 1.04, 3), (292 - 30, .30, .82, -6))]

    # cicatrices de poda horneadas en el tronco
    leno, labio = K.madera(0xa98c66, eje='Z', veta=.6), K.pintura(0x6b5846, brillo=.85)
    for x, y, z, rz, e in ((.028, -.090, 1.36, 0, 1), (.105, .04, 1.02, 100, .8)): K.solo_relieve(K.torno([(0, .004), (.026 * e, .005), (.029 * e, .010)], (x, y, z), leno, 16, rot=(90, 0, rz), nombre='poda'), K.torno([(.025 * e, .004), (.030 * e, .015), (.038 * e, .016), (.047 * e, .008), (.054 * e, -.012)], (x, y, z), labio, 18, rot=(90, 0, rz), nombre='labio'))

    # ================= hojas: se dibujan en un plano (u, v, altura) y se apoyan sobre la pieza baja =================
    A, B, C = lin(0x32652b), lin(0x508a3a), lin(0x8ab350)
    def follaje_alto(apoyo, ramitas, fondo, luzb=0):
        V, F, col = [], [], []
        def hoja(x, y, h, ang, l, w, tono, sube):
            c, s = cos(ang), sin(ang); b = len(V); cc = mezcla(A, B, min(1, tono * 2)) if tono < .5 else mezcla(B, C, min(1, tono * 2 - 1))
            # dos mitades plegadas sobre la nervadura
            for lado in (1, -1):
                for t, q in ((0, 0), (.5, 0), (1, 0), (.68, .74), (.34, 1), (.1, .55)):
                    dx, dy = t * l, lado * q * w / 2; V.append(apoyo(x + dx * c - dy * s, y + dx * s + dy * c, h + sube * t * (1.25 - t * .6) + q * w * .20)); k = (.80 if q == 0 else 1.0) * (1.06 if lado > 0 else .92); col.append([min(1, e * k) for e in cc])
            for j, inv in ((0, 0), (6, 1)):
                for f in ((0, 1, 4, 5), (1, 2, 3, 4)): g = [b + j + e for e in f]; F.append(g[::-1] if inv else g)
        for x, y, ang, L, pares, l, w, h, tono in ramitas: # hoja compuesta: raquis con pares de folíolos y uno terminal
            curva = R.uniform(-.35, .35)
            for i in range(pares + 1):
                t = i / pares; a = ang + curva * t; px, py = x + L * t * cos(ang + curva * t / 2), y + L * t * sin(ang + curva * t / 2); hh = h + .012 * sin(pi * t) ; k = 1 - .25 * abs(t - .45)
                for lado in ((1, -1) if i < pares else (0,)): hoja(px, py, hh + R.uniform(-.003, .003), a + lado * R.uniform(.75, 1.05) + R.uniform(-.12, .12), l * k * R.uniform(.88, 1.1), w * R.uniform(.88, 1.1), max(0, min(1, tono + R.uniform(-.16, .16) + .12 * t)), R.uniform(-.002, .014))
        b = len(V); V += [apoyo(x, y, -.022) for x, y in fondo[0]]; F += [[b + e for e in f] for f in fondo[1]]; col += [mezcla(A, (0, 0, 0), .45)] * len(fondo[0])
        o = K.pieza(V, F, hojas, nombre='hojas_alta'); a = o.data.attributes.new('hcol', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', [c for f in col for c in f[:3]]); return o
    def disco(r, n=28, m=9):
        P = [(0, 0)] + [(r * j / m * cos(2 * pi * i / n), r * j / m * sin(2 * pi * i / n)) for j in range(1, m + 1) for i in range(n)]
        return P, [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [(1 + (j - 1) * n + i, 1 + j * n + i, 1 + j * n + (i + 1) % n, 1 + (j - 1) * n + (i + 1) % n) for j in range(1, m) for i in range(n)]

    # ---- lóbulo: cúpula de borde irregular (radio 1), siempre visible
    n = 5; T1, T2 = .82, 1.62; r_ = [1.0, .95, 1.03, .97, 1.02]; r2 = [.98, 1.04, .94, 1.0, 1.05]
    def pol(t, a, r=1): return Vector((sin(t) * cos(a), sin(t) * sin(a), cos(t))) * r
    V = [pol(0, 0, .98)] + [pol(T1, 2 * pi * i / n, r_[i]) for i in range(n)] + [pol(T2, 2 * pi * (i + .5) / n, r2[i]) for i in range(n)]
    F = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [f for i in range(n) for f in ((1 + i, 1 + n + i, 1 + (i + 1) % n), (1 + (i + 1) % n, 1 + n + i, 1 + n + (i + 1) % n))]
    def pl(v): t = v.normalized().angle(Vector((0, 0, 1)), 0); a = atan2(v.y, v.x); return (t * cos(a), t * sin(a))
    lob = K.pieza(V, F, hojas, uvs=[[pl(V[i]) for i in f] for f in F], nombre='lobulo', suave=80, uv=.5); bl = BVHTree.FromPolygons(V, F)
    def ap_l(x, y, h):
        t = min(hypot(x, y), 2.2); d = pol(t, atan2(y, x)); q = None; tt = t
        while q is None: e = pol(tt, atan2(y, x)); q = bl.ray_cast(e * 3, -e)[0]; tt -= .03
        return tuple(d * (q.length + h))
    rl = []
    for k in range(230):
        t = 1.74 * sqrt((k + .5) / 230); a = k * 2.39996 + R.uniform(-.2, .2); capa = R.random(); rl.append((t * cos(a), t * sin(a), a + R.uniform(-.8, .8), R.uniform(.24, .32), 3, .165, .080, -.012 + .034 * capa, .20 + .60 * capa))
    rl.sort(key=lambda q: q[7]); K.version_alta(lob, follaje_alto(ap_l, rl, disco(1.9)))

    # ---- penachos: estrellas plegadas de hojas (cada punta es una hoja compuesta)
    def penacho(nombre, puntas, rad, tono, detalle, semilla, uv):
        q = random.Random(semilla); m = len(puntas); a0 = [2 * pi * (i + q.uniform(-.13, .13)) / m for i in range(m)]; V = [Vector((0, 0, .15 * rad))]; ang = []
        for i in range(m):
            b = a0[(i + 1) % m] + (2 * pi if i == m - 1 else 0); V.append(Vector((rad * puntas[i] * cos(a0[i]), rad * puntas[i] * sin(a0[i]), -rad * q.uniform(.24, .36)))); c = (a0[i] + b) / 2; V.append(Vector((rad * .57 * cos(c), rad * .57 * sin(c), -rad * .30)))
        F = [(0, 1 + i, 1 + (i + 1) % (2 * m)) for i in range(2 * m)]; o = K.pieza(V, F, hojas, uvs=[[(V[i].x, V[i].y) for i in f] for f in F], nombre=nombre, suave=80, detalle=detalle, uv=uv); bv = BVHTree.FromPolygons(V, F)
        def ap(x, y, h):
            z = bv.ray_cast(Vector((x, y, 2)), Vector((0, 0, -1)))[0]
            if z is None: z = bv.find_nearest(Vector((x, y, -.2 * rad)))[0]
            return (x, y, z.z + h)
        L = []
        for i in range(m): # abajo rellenos en los valles, arriba una hoja compuesta por punta y un cogollo claro
            c = (a0[i] + a0[(i + 1) % m] + (2 * pi if i == m - 1 else 0)) / 2
            L += [(.10 * rad * cos(c), .10 * rad * sin(c), c + q.uniform(-.2, .2), rad * .46, 3, .125, .060, -.006, tono - .22)]
        for i in range(m): L += [(.10 * rad * cos(a0[i]), .10 * rad * sin(a0[i]), a0[i], rad * (puntas[i] - .10) - .09, 4 if puntas[i] > .85 else 3, .140, .066, .008, tono + q.uniform(-.06, .1))]
        for i in range(4): a = i * pi / 2 + q.uniform(-.4, .4); L += [(0, 0, a, rad * .26, 2, .095, .050, .026, tono + .2)]
        K.version_alta(o, follaje_alto(ap, L, disco(rad * 1.1))); return o
    PM = [penacho('penacho_m1', (1, .84, .95, .8, .9), .50, .56, 1, 3, 1.0), penacho('penacho_m2', (.95, .8, 1, .86, .82), .50, .30, 1, 8, .9)]
    PC = [penacho('penacho_c1', (1, .82, .92, .78), .40, .60, 0, 5, 1.1), penacho('penacho_c2', (.84, 1, .8, .95), .40, .32, 0, 11, 1.0)]

    # ================= armado de la copa =================
    LOB = [(.15, .05, 5.42, .98), (-1.0, -.20, 5.00, .95), (.05, -.82, 4.95, .92), (1.02, .10, 4.78, 1.0), (-.10, .82, 4.88, .95), (-1.42, .30, 4.02, .92), (-.70, -1.0, 3.85, .92), (.74, -.95, 3.95, .93), (1.40, .32, 3.78, .87), (.10, 1.10, 3.90, .93)]
    centro = Vector((0, 0, 4.15)); LC = [(Vector(l[:3]), l[3]) for l in LOB]
    def orientar(p, d, rollo, s): return Matrix.Translation(p) @ Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix().to_4x4() @ Matrix.Rotation(rollo, 4, 'Z') @ Matrix.Diagonal((*s, 1))
    ML = [orientar(c, (c - centro) + Vector((0, 0, .25 if c.z > 4.4 else -.38)), R.uniform(0, 6.28), (r, r * R.uniform(.94, 1.06), r)) for c, r in LC]
    ML += [orientar(Vector((0, 0, 3.75)), Vector((.05, 0, -1)), .4, (1.95, 1.68, 1.02)), orientar(Vector((0, 0, 3.9)), Vector((0, 0, 1)), 1.1, (1.92, 1.62, 1.72))] # panza y corazón: cierran los huecos entre lóbulos
    ejes = [(M.to_3x3() @ Vector((0, 0, 1))).normalized() for M in ML]
    # puntos de apoyo: superficie exterior de la unión de lóbulos, repartidos parejo
    cand = []
    for i, (c, r) in enumerate(LC):
        for k in range(420):
            z = 1 - 2 * (k + .5) / 420; a = k * 2.39996 + i; d = Vector((sqrt(1 - z * z) * cos(a), sqrt(1 - z * z) * sin(a), z)); p = c + d * r
            if any((p - c2).length < r2_ * .99 for j, (c2, r2_) in enumerate(LC) if j != i) or d.angle(ejes[i]) > 1.42: continue
            hueco = min((p - c2).length - r2_ for j, (c2, r2_) in enumerate(LC) if j != i); cand.append((p, (d + (p - centro).normalized() * .3).normalized(), hueco))
    for k in range(260): # panza
        t = 1.35 * sqrt((k + .5) / 260); a = k * 2.39996; v = pol(t, a); p = ML[-2] @ v
        if all((p - c2).length > r2_ * .97 for c2, r2_ in LC): cand.append((p, (ML[-2].to_3x3().inverted().transposed() @ v).normalized(), .15))
    R.shuffle(cand); elegidos = [cand[0]]; dist = [(p - cand[0][0]).length for p, _, _ in cand]
    NM, NC = 44, 236
    while len(elegidos) < min(NM + NC, len(cand)):
        j = max(range(len(cand)), key=lambda t: dist[t] * (1 if cand[t][1].z > -.35 else .75)); elegidos.append(cand[j]); q = cand[j][0]; dist = [min(e, (p - q).length) for e, (p, _, _) in zip(dist, cand)]
    lugares = {o.name: [] for o in PM + PC}
    for k, (p, d, hueco) in enumerate(elegidos): # claros en lo alto de cada lóbulo, oscuros en los huecos y abajo
        g = k < NM; sombra = (d.z * .5 + (p.z - 4.2) * .22 + min(hueco, .5) * 1.7 - .52 + R.uniform(-.18, .18)) < 0; o = (PM if g else PC)[1 if sombra else 0]; e = (R.uniform(1.0, 1.35) if g else R.uniform(.8, 1.2)); dd = d + Vector((R.gauss(0, .26), R.gauss(0, .26), R.gauss(0, .2)))
        lugares[o.name].append(orientar(p + d * (R.uniform(-.12, .0) if g else R.uniform(-.08, .08)), dd, R.uniform(0, 6.28), (e, e, e * R.uniform(.9, 1.3))))
    grupos = [(lob, ML)] + [(o, lugares[o.name]) for o in PM + PC]
    # ajuste fino: la copa entra justo en 4,6 × 4,0 m y termina en 6,4 m
    pts = np.array([tuple(M @ v.co) for o, L in grupos for M in L for v in o.data.vertices]); mn, mx = pts.min(0), pts.max(0); W, D, H = K.ficha['medidas']; sx, sy = W / (mx[0] - mn[0]), D / (mx[1] - mn[1]); z0 = 2.38; sz = (H - z0) / (mx[2] - mn[2])
    AJ = Matrix.Translation((-(mn[0] + mx[0]) / 2 * sx, -(mn[1] + mx[1]) / 2 * sy, z0 - mn[2] * sz)) @ Matrix.Diagonal((sx, sy, sz, 1)); print('ajuste copa', round(sx, 3), round(sy, 3), round(sz, 3), {o.name: len(L) for o, L in grupos})
    for o, L in grupos:
        W0 = AJ @ L[0]; K.P[o.name]['alta'].matrix_world = W0; o.matrix_world = W0; inv = W0.inverted(); K.P[o.name]['cop'] += [AJ @ M @ inv for M in L[1:]]; K.follaje(o, (0, 0, 4.0), .45)
    K.vista('desde abajo', (1.5, -2.6, 1.5), (0, 0, 3.1), 60)
    K.vista('copa de cerca', (2.6, -4.2, 3.4), (.5, 0, 4.1), 32)
    K.vista('tronco', (.9, -2.2, 1.5), (0, 0, 1.05), 48)
    K.vista('a 15 m', (5, -14, 1.7), (0, 0, 3.2), 30)
