# Cama de una plaza: cabecera curva tapizada en canaletas, bastidor de madera, acolchado matelassé que cae a los costados,
# doblez de sábana y almohada. El acolchado, la sábana, la almohada y la cabecera hornean su relieve desde una versión fina.
from kit import *
from mathutils import noise as _ns

def ru(x, y, z=0.): return _ns.noise(Vector((x, y, z)))          # ruido suave -1..1, siempre igual
def esc(a, b, x): t = max(0., min(1., (x - a) / (b - a))); return t * t * (3 - 2 * t)

# ---- medidas ----
TOP, HW, PIE, CAB, RC = .578, .424, -.912, .305, .052   # acolchado: altura, medio ancho plano, borde plano al pie, borde en la cabeza, radio del canto
ZC = .546                                               # cara superior del colchón

def modelo(K):
    K.jaula = .011; LR = .150                           # LR: lado del rombo del matelassé
    mad = dict(c=0x9a6a3c, brillo=.42)
    mx, mz, my = K.madera(eje='X', **mad), K.madera(eje='Z', **mad), K.madera(eje='Y', **mad)

    # ---- telas a medida: a esta densidad la trama no se ve, se sugiere con un punteado fino ----
    def atr(N): return N.xyz(N.n('Attribute', attribute_name='marca').outputs['Vector'])   # x = costura, y = ribete/vivo
    def algodon(N, c, sombra, claro, rel, **kw):
        a = lin(c); m = N.ruido(4, 4, .6); g = N.ruido(170, 2, .6); col = N.mezcla(N.rango(m, .34, .7, 0, .10), a, mezcla(a, sombra, .5)); col = N.mezcla(N.rango(g, .35, .68, 0, .16), col, mezcla(a, claro, .5))
        return dict(color=col, rug=.93, relieve=N.mat('ADD', N.mat('MULTIPLY', N.ruido(13, 3, .5, 1.1), rel), N.mat('MULTIPLY', g, .22)), prof=.0024, **kw)
    def f_acol(N):
        d = algodon(N, 0xf0f0ee, (0, 0, 0), (0, 0, 0), .7, tinte=1); t = atr(N); q = N.xyz(N.n('Attribute', attribute_name='plano').outputs['Vector'])
        def linea(v): f = N.mat('ABSOLUTE', N.mat('SUBTRACT', v, N.mat('ROUND', v))); return N.rango(N.mat('MULTIPLY', f, LR), .0014, .0052, 1, 0)
        cost = N.mat('MULTIPLY', N.mat('MAXIMUM', linea(q[0]), linea(q[1])), N.rango(q[2], .040, .041)); cost = N.mat('MAXIMUM', cost, N.rango(N.mat('ABSOLUTE', N.mat('SUBTRACT', q[2], .040)), .0014, .0052, 1, 0))
        c = N.mezcla(N.mat('MULTIPLY', t[0], .30), d['color'], (.16, .16, .17)); c = N.mezcla(N.mat('MULTIPLY', t[1], .22), c, (.16, .16, .17)); d['color'] = N.mezcla(N.mat('MULTIPLY', cost, .45), c, (.08, .08, .09)); return d
    def f_sab(N):
        d = algodon(N, 0xf3f1ec, (.35, .38, .45), (.6, .62, .68), 1.0); t = atr(N); d['tinte'] = t[1]; d['color'] = N.mezcla(N.mat('MULTIPLY', t[0], .3), d['color'], (.3, .3, .33)); return d
    acol, saba = K.material('acolchado', f_acol), K.material('sabana', f_sab)
    lino = K.material('lino', lambda N: (lambda d, t: dict(d, color=N.mezcla(N.mat('MULTIPLY', t[0], .5), d['color'], lin(0x5e5445))))(algodon(N, 0xc9bda8, (.25, .19, .12), (1, .95, .85), .35), atr(N)))

    def armar(V, F, U, mat, M=None, **kw):
        """malla con UV propia (en metros de tela) y marcas de costura por vértice"""
        o = K.pieza(V, F, mat, uvs=[[U[i] for i in f] for f in F], **{'suave': 75, **kw})
        if M: a = o.data.attributes.new('marca', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', [q for m in M for q in (*m, 0.)])
        return o
    def rejilla(us, vs, f, mat, **kw):
        V, U, M, F = [], [], [], []; s = len(us)
        for v in vs:
            for u in us: p, t, m = f(u, v); V.append(p); U.append(t); M.append(m)
        F = [(j * s + i, j * s + i + 1, (j + 1) * s + i + 1, (j + 1) * s + i) for j in range(len(vs) - 1) for i in range(s - 1)]
        return armar(V, F, U, mat, M, **kw)
    def lins(a, b, n): return [a + (b - a) * i / n for i in range(n + 1)]
    def fino(L, k): return [a + (b - a) * i / k for a, b in zip(L, L[1:]) for i in range(k)] + [L[-1]]

    # ================= ACOLCHADO =================
    def pliegue(w):
        """onda de la caída según el recorrido w por el borde (0 = centro del pie; + derecha, - izquierda)"""
        f = 2 * pi * w / .205 + 1.0 * sin(w * 4.3 + (1.1 if w > 0 else 2.7)) + .7 * sin(w * 9.7); a = .62 + .38 * sin(w * 6.1 + (0 if w > 0 else 2)); lado = esc(.42, .66, abs(w)); return (sin(f) + .22 * sin(2 * f + .7)) * a * (.12 + .88 * lado)
    def ruedo(w): return .247 + .009 * sin(w * 7.3 + 1) + .011 * pliegue(w) + (.06 * (1 - esc(.40, .56, abs(w))))
    def alto(x, y): return TOP + .010 * (1 - (x / HW) ** 2) + .007 * ru(x * 3.1, y * 2.6, 4) + .004 * ru(x * 7, y * 6, 9)
    def rombo(a, b): return (a + b * .8) / LR / 1.281, (a - b * .8) / LR / 1.281
    def relleno(a, b, borde):
        """matelassé en rombos: d = distancia a la costura más cercana; borde = distancia al ruedo"""
        p, q = rombo(a, b); d = min(abs(p - round(p)), abs(q - round(q))) * LR; e = abs(borde - .040); fuera = borde < .040
        if fuera: d = 9
        d = min(d, e); dr = hypot(d, .009) - .009; h = (1 - math.exp(-dr / .020)); fr = .0020 * sin((p * 13 if abs(p - round(p)) > abs(q - round(q)) else q * 13) * pi) * math.exp(-d / .012) * (0 if fuera else 1)
        return -.0105 + .0175 * h + fr + (-.004 if fuera else 0), math.exp(-(d / .013) ** 2), 1. if fuera else 0.
    r0 = .022
    def lado(v): # v 0..1: del medio de la esquina hasta la cabeza -> punto (x,y), normal, recorrido
        largo = r0 * pi / 4; T = CAB - (PIE + r0); s = v * (largo + T)
        if s < largo: a = -pi / 4 + s / r0; return (HW - r0 + r0 * cos(a), PIE + r0 + r0 * sin(a)), (cos(a), sin(a)), HW - r0 + largo + s
        return (HW, PIE + r0 + s - largo), (1., 0.), HW - r0 + largo + s
    def pie(u): # u 0..1: del centro al medio de la esquina derecha
        largo = r0 * pi / 4; T = HW - r0; s = u * (largo + T)
        if s <= T: return (s, PIE), (0., -1.), s
        a = -pi / 2 + (s - T) / r0; return (HW - r0 + r0 * cos(a), PIE + r0 + r0 * sin(a)), (cos(a), sin(a)), s
    esq = lado(0)[0]
    def colcha(us, vs, filas, fina, **kw):
        """us: 0..1 (medio pie), vs: 0..1 (lado), filas: 0..1 arco del canto, 1..2 caída, 2..3 ruedo enrollado hacia adentro"""
        US = [-u for u in us[::-1]][:-1] + us; m, n = len(US) - 1, len(vs) - 1; V, U, M, F, PL_ = [], [], [], [], []
        def punto(P, nr, sup, dz, off, fl, borde, w=0):
            a, b = P[0] + nr[0] * fl, P[1] + nr[1] * fl; c, r = 0, 0; z = dz; x, y = P[0] + nr[0] * off, P[1] + nr[1] * off
            if fina: h, c, r = relleno(a, b, borde); x += nr[0] * h * (1 - sup); y += nr[1] * h * (1 - sup); z += h * sup
            V.append((x, y, z)); U.append((a, b)); M.append((c, r)); PL_.append((*rombo(a, b), borde))
        for j, v in enumerate(vs):
            (lx, ly), _, _ = lado(v)
            for i, u in enumerate(US):
                (px, py), _, _ = pie(abs(u)); s = -1 if u < 0 else 1; y = ly + (py - esq[1]) * (1 - v); x = s * (abs(px) + (lx - esq[0]) * abs(u)); punto((x, y), (0, 0), 1, alto(x, y), 0, 0, 1)
        for j in range(n):
            for i in range(m): q = j * (m + 1) + i; F.append((q, q + 1, q + m + 2, q + m + 1))
        per = [(-1, 'l', v, j * (m + 1)) for j, v in list(enumerate(vs))[:0:-1]] + [(-1 if u < 0 else 1, 'p', abs(u), i) for i, u in enumerate(US)] + [(1, 'l', v, j * (m + 1) + m) for j, v in list(enumerate(vs))[1:]]
        ant = [p[3] for p in per]
        for fl in filas:
            fila = []
            for s, t, q, _ in per:
                P, nr, w = lado(q) if t == 'l' else pie(q); P, nr, w = (s * P[0], P[1]), (s * nr[0], nr[1]), s * w; z0 = alto(*P); zr = ruedo(w); hr = .009; zb = zr + hr; caida = z0 - RC - zb; LA = RC * pi / 2
                pl = pliegue(w); vuelo = (.007 + .0145 * pl) * (.25 + .75 * esc(.42, .60, abs(w)))
                if fl <= 1: g = fl * pi / 2; off, z, sup, a = RC * sin(g), z0 - RC * (1 - cos(g)), cos(g), LA * fl; off += .0015 * pl * fl
                elif fl <= 2: g = fl - 1; off, z, sup, a = RC + .0015 * pl + vuelo * g + .004 * sin(pi * g), z0 - RC - caida * g, 0, LA + caida * g
                else: g = (fl - 2) * pi; off, z, sup, a = RC + .0015 * pl + vuelo - hr * (1 - cos(g)), zb - hr * sin(g), 0, LA + caida + hr * g
                fila.append(len(V)); punto(P, nr, sup, z, off, a, LA + caida + hr * 1.5 - a)
            for i in range(len(fila) - 1): F.append((ant[i], fila[i], fila[i + 1], ant[i + 1]))
            ant = fila
        o = armar(V, F, U, acol, M, nombre='acolchado', **kw); at = o.data.attributes.new('plano', 'FLOAT_VECTOR', 'POINT'); at.data.foreach_set('vector', [q for m_ in PL_ for q in m_]); return o
    us, vs, fl = [0, .3, .62, .90, 1], [0, .014] + lins(.035, 1, 27), [.5, 1, 1.5, 2, 2.6]
    baja = colcha(us, vs, fl, False)
    alta = colcha(lins(0, 1, 70), [0, .004, .008] + lins(.012, 1, 210), lins(.1, 1, 10) + lins(1.02, 2, 46) + [2.25, 2.5, 2.75, 3], True); K.version_alta(baja, alta)

    # ================= DOBLEZ DE LA SÁBANA =================
    LA = RC * pi / 2
    def sobre(a, y, h):
        """punto sobre el acolchado: a = recorrido a lo ancho desde el centro, h = separación"""
        s = -1 if a < 0 else 1; q = abs(a); w = s * (HW - r0 + r0 * pi / 2 + (y - PIE - r0)); z0 = alto(s * min(q, HW), y); pl = pliegue(w)
        if q <= HW: return (a, y, z0 + h)
        if q <= HW + LA: g = (q - HW) / RC; return (s * (HW + (RC + h) * sin(g) + .0015 * pl * g), y, z0 - RC + (RC + h) * cos(g))
        zb = ruedo(w) + .009; c = z0 - RC - zb; g = (q - HW - LA) / .235 * (1 + .012 / c); return (s * (HW + RC + .0015 * pl + (.007 + .0145 * pl) * min(1, g) + .004 * sin(pi * min(1, g)) + h), y, z0 - RC - c * g)
    AS = HW + LA + .235; Y0, Y1 = .275, .497
    PERF = [(0, -.006), (-.004, .006), (.005, .0135), (.10, .0145), (Y1 - Y0 - .02, .0135), (Y1 - Y0 + .004, .005), (Y1 - Y0 + .012, -.014), (Y1 - Y0 + .011, -.030)]
    lp = [0]
    for a, b in zip(PERF, PERF[1:]): lp.append(lp[-1] + hypot(b[0] - a[0], b[1] - a[1]))
    cs = [HW * .34, HW * .72, HW, HW + LA * .5, HW + LA, HW + LA + .08, HW + LA + .16, AS * .984, AS]; cs = [-c / AS for c in cs[::-1]] + [0] + [c / AS for c in cs]; onda_ = [.009 * ru(c * AS * 4, 1.3) + .004 * sin(c * AS * 9) for c in cs]
    def onda(u): i = max(0, min(len(cs) - 2, sum(c <= u for c in cs) - 1)); t = (u - cs[i]) / (cs[i + 1] - cs[i]); return onda_[i] * (1 - t) + onda_[i + 1] * t
    def sab(fina):
        def f(u, t):
            i = min(int(t), len(PERF) - 2); k = t - i; b = PERF[i][0] * (1 - k) + PERF[i + 1][0] * k; h = PERF[i][1] * (1 - k) + PERF[i + 1][1] * k; l = lp[i] * (1 - k) + lp[i + 1] * k; a = u * AS
            fr = 1 - esc(.02, .2, b); y = Y0 + b + fr * onda(u); c = r = 0
            if fina and 1 < t < 5.5:
                e = max(0, min(1, (AS - abs(a)) / .03)); h += (.0030 * ru(a * 9 + y * 5, y * 26, 2) + .0022 * ru(a * 22, y * 9, 5)) * e; r = 1. if .028 < b < .042 else 0.; c = math.exp(-((b - .020) / .003) ** 2)
            if abs(u) > .985: h = min(h, .004)
            return sobre(a, y, h), (a, l), (c, r)
        if fina: return rejilla(fino(cs, 14), fino(list(range(len(PERF))), 12), f, saba, nombre='sabana')
        return rejilla(cs, list(range(len(PERF))), f, saba, nombre='sabana', uv=1.05)
    K.version_alta(sab(False), sab(True))

    # ================= COLCHÓN (solo la cabeza asoma) =================
    o = K.caja((.874, .52, .30), (0, .695, ZC - .15), saba, r=.045, n=2, nombre='colchon', uv=.8, suave=80); K._aplicar(o); bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z < -.3 or f.normal.y < -.3 or f.normal.y > .95], context='FACES'); bm.to_mesh(o.data); bm.free()   # sin caras tapadas

    # ================= ALMOHADA =================
    PL, PW, PH = .335, .215, .112
    def almohada(fina):
        def forma(u, v, cara):
            au, av = abs(u), abs(v); x = PL * u * (1 - .055 * (1 - v * v) * au ** 4); y = PW * v * (1 - .075 * (1 - u * u) * av ** 4); q = max(0, (1 - au ** 2.5) * (1 - av ** 2.5)); c = r = 0
            if cara > 0:
                z = PH * q ** .44 * (1 + .12 * ru(u * 1.6, v * 1.4, 3)) - .020 * math.exp(-((u - .06) / .42) ** 2 - ((v + .08) / .5) ** 2)
                if fina:
                    dx, dy = PL * (1 - au), PW * (1 - av); d = hypot(dx, dy); g = atan2(dy, dx + 1e-6); e = min(dx, dy); viva = esc(0, .02, e); s = (1 if u > 0 else -1) + (3 if v > 0 else 0)
                    z += viva * (.0062 * sin(g * 11 + s * 2 + 2.5 * ru(u * 3, v * 3, s)) * math.exp(-d / .085) + .0030 * sin((x if dy < dx else y) * 2 * pi / .047 + 3 * ru(x * 14, y * 14)) * math.exp(-e / .022) + .0085 * ru(x * 6 + y * 5, y * 17 - x * 4, 7) + .002 * ru(x * 25, y * 25, 1)); c = math.exp(-((e - .010) / .004) ** 2)
            else: z = -.072 * q ** .46
            z -= .030 * au ** 5 * av ** 5; return (x, y, z), (x * 1.03, y * 1.06 + (0 if cara > 0 else .6)), (c, 0)
        us = [0, .3, .58, .80, .93, 1]; us = [-u for u in us[:0:-1]] + us; vs = [0, .38, .72, .92, 1]; vs = [-v for v in vs[:0:-1]] + vs
        if fina: us, vs = fino(us, 14), fino(vs, 14)
        o = rejilla(us, vs, lambda u, v: forma(u, v, 1), saba, nombre='almohada', uv=1.1)
        # borde inferior: una vuelta que se mete contra el colchón
        k = len(us); per = [(u, -1) for u in us[:-1]] + [(1, v) for v in vs[:-1]] + [(u, 1) for u in us[:0:-1]] + [(-1, v) for v in vs[:0:-1]]; V = [forma(u, v, -1) for u, v in per] + [forma(u * .80, v * .72, -1) for u, v in per]; n = len(per)
        F = [(i + k, i + n + k, (i + 1) % n + n + k, (i + 1) % n + k) for k in (0,) for i in range(n)]; b = armar([q[0] for q in V], F, [q[1] for q in V], saba, nombre='almohada_abajo', uv=.7); return o, b
    a, b = almohada(True); K.P.pop(b.name); bpy.data.objects.remove(b)
    p, b = almohada(False); K.version_alta(p, a); M = Matrix.Translation((.012, .738, ZC + .074)) @ Euler((radians(10.5), 0, radians(-2.5))).to_matrix().to_4x4()
    for o in (p, a, b): o.matrix_world = M

    # ================= CABECERA =================
    SN = 2.6
    def arco(ax, h, t, z0=.80): # superelipse: t 0..pi, de izquierda a derecha
        c, s = cos(pi - t), sin(pi - t); return (ax * (1 if c > 0 else -1) * abs(c) ** (2 / SN), z0 + h * max(0, s) ** (2 / SN))
    def techo(x, ax, h): return .80 + h * max(0, 1 - (abs(x) / ax) ** SN) ** (1 / SN)
    # travesaño curvo superior
    eje_ = [arco(.474, .224, pi / 2 * i / 300) for i in range(301)]; eje_ = [q for q in eje_ if q[1] < .8001 or q[1] > .826]; L = [0]
    for k in range(1, len(eje_)): # más tramos donde más curva hay
        q, r = eje_[k - 1], eje_[k]; g = 0
        if 1 < k: o_ = eje_[k - 2]; g = abs(atan2(r[1] - q[1], r[0] - q[0]) - atan2(q[1] - o_[1], q[0] - o_[0]))
        L.append(L[-1] + hypot(r[0] - q[0], r[1] - q[1]) * .9 + g)
    NC = 11; pts = [(eje_[0][0], 1.005, .80)] + [(eje_[k][0], 1.005, eje_[k][1]) for k in (min(range(len(L)), key=lambda j: abs(L[j] - (L[1] + (L[-1] - L[1]) * i / NC))) for i in range(NC + 1))]; pts[-1] = (0, 1.005, eje_[-1][1])
    sec = [(.018, -.020), (.026, -.013), (.026, .013), (.018, .020), (-.026, .020), (-.026, -.020)]
    K.espejo(K.cano(pts, 0, mx, perfil=sec, arriba=(0, 1, 0), nombre='arco', suave=50, tapas=False))
    def pata(x, y, aros, nombre, **kw):
        """parante de sección rectangular redondeada: aros [(z, ancho, fondo, corrimiento x)]"""
        o = K.loft([[(x + dx + a, y + b, z) for a, b in rrect(w, d, .006, 1)] for z, w, d, dx in aros], mz, nombre=nombre, suave=50, **kw); return K.espejo(o)
    pata(.473, 1.005, [(0, .036, .032, .006), (.15, .054, .040, 0), (.7985, .054, .040, 0), (.8, .050, .037, 0)], 'parante')
    # tapizado en canaletas verticales
    NCH = 7; AX, HX = .4505, .2005; CH = 2 * AX / NCH
    def panel(fina):
        def f(u, v):
            x = u * AX * .999; zt = max(.80 if abs(u) > .999 else 0, techo(x, AX, HX)); z = .29 + (zt - .29) * v; e = min(zt - z, (1 - abs(u)) * AX); c = (x + AX) / CH; d = abs(c - round(c)) * CH; k = sqrt(max(0, 1 - (1 - min(1, d / (CH / 2))) ** 2.4)); orilla = sqrt(max(0, 1 - (1 - min(1, max(0, e) / .045)) ** 2))
            y = .992 - (.011 + .019 * k) * (.25 + .75 * orilla)
            if fina: y -= .0012 * ru(x * 9, z * 16) * k
            return (x, y, z), (x, z), (math.exp(-(d / .0035) ** 2) if 0 < round(c) < NCH else 0, 0)
        if fina: return rejilla(lins(0, 1, NCH * 12), lins(0, .85, 20) + lins(.86, 1, 24), f, lino, nombre='tapizado')
        return rejilla([0] + [(-1 + 2 * (i + k) / NCH) for i in range(3, NCH) for k in (0, .16, .5, .84) if i > 3 or k > .5] + [1], [0, .60, .925, 1], f, lino, nombre='tapizado', suave=60)
    pn = panel(False); K.version_alta(pn, panel(True)); K.espejo(pn)
    # respaldo trasero de terciado y travesaño inferior
    tr = [arco(.452, .202, pi * i / 14) for i in range(15)]; tr = [(-.452, .32)] + tr + [(.452, .32)]
    K.pieza([(x, 1.018, z) for x, z in tr], [tuple(range(len(tr)))], mx, nombre='trasera', uv=.45)

    # ================= BASTIDOR Y PIECERA =================
    o = K.caja((.026, 1.964, .130), (.442, .005, .210), my, r=.005, n=1, nombre='larguero', uv=.8); K.espejo(o)
    pata(.473, -.999, [(0, .036, .034, .006), (.15, .054, .052, 0), (.437, .054, .052, 0), (.447, .046, .044, 0), (.450, .032, .030, 0)], 'pata')
    pz = [(-.457, .195), (-.30, .207), (0, .213), (.30, .207), (.457, .195)] + [(x, .418 + .052 * cos(pi / 2 * x / .457) ** 1.2) for x in lins(.457, -.457, 12)]
    K.extruir(pz, .026, (0, -1.014, 0), mx, eje='Y', r=.007, n=2, nombre='piecera')

    K.vista('almohada', (.95, -.35, 1.35), (.05, .62, .60), 38)
    K.vista('pie', (1.15, -1.95, .95), (.18, -.85, .38), 34)
    K.vista('caida', (1.9, -.25, .75), (.45, .05, .38), 36)
    K.vista('jugador', (1.9, -2.3, 1.7), (0, 0, .45), 42)
