# Planta en maceta: monstera con tutor de fibra de coco en maceta de terracota torneada con su plato.
# Hojas curvas de dos caras (corazón en la base, cortes en el borde), tres tamaños que se repiten compartiendo textura,
# pecíolos arqueados que salen de la tierra, nervaduras pintadas, sustrato con piedritas y trozos de corteza.
from kit import *
from PIL import Image, ImageDraw, ImageFilter
from mathutils import noise

ZT = .372   # nivel de la tierra

def quitar_tapas(o, cuales):
    bm = bmesh.new(); bm.from_mesh(o.data)
    tapas = [f for f in bm.faces if len(f.verts) > 4 and cuales(f.calc_center_median().z)]
    bmesh.ops.delete(bm, geom=tapas, context='FACES_ONLY'); bm.to_mesh(o.data); bm.free()

# ---------- contorno de la hoja: borde = (u a lo largo del nervio, ancho, corrimiento hacia la punta) ----------
CORTADA = [(0, .56, -.09), (.255, 1.0, .05), (.305, .93, .075), (.348, .55, -.004),
           (.366, .91, .035), (.43, .99, .07), (.548, .55, -.004), (.568, .82, .038), (.70, .69, .09),
           (.74, .45, 0), (.85, .50, .055), (1, 0, 0)]
ENTERA = [(0, .52, -.09), (.12, .90, -.035), (.3, 1.0, 0), (.58, .78, .025), (.82, .38, .018), (1, 0, 0)]
NERVIO = {'CORTADA': [0, .25, .6, 1], 'ENTERA': [0, .35, .7, 1]}
MED = .38   # columna intermedia (fracción del ancho)

def interp(tabla, x, k):
    for a, b in zip(tabla, tabla[1:]):
        if x <= b[0]: t = 0 if b[0] == a[0] else max(0, x - a[0]) / (b[0] - a[0]); return a[k] + (b[k] - a[k]) * t
    return tabla[-1][k]

def puntos_hoja(forma, nerv, L, W, cae, copa):
    """por lado (-1, +1): columnas nervio, media y borde; cada punto es (parámetro, posición)"""
    def P(u, w, du, lado):
        y = lado * w * W; q = w; uu = u + du
        # perfil: nervio hundido, alas levantadas y bordes que vuelven a caer; punta que cuelga
        return Vector((uu * L, y, copa * W * (1.5 * q - 1.05 * q * q) - cae * L * max(0, uu) ** 2))
    out = {}
    for lado in (-1, 1):
        med = []
        for i, u in enumerate(nerv):
            w = min(MED, interp(forma, u, 1) * .72); du = interp(forma, u, 2) * .4 if i else -.04
            med.append((u, P(u, w, du if u < 1 else 0, lado)))
        out[lado] = ([(u, P(u, 0, 0, lado)) for u in nerv], med, [(u, P(u, w, du, lado)) for u, w, du in forma])
    return out

def cierre(a, b):
    """triángulos entre dos columnas con distinta cantidad de puntos (índices (col, i))"""
    i = j = 0; T = []
    while i < len(a) - 1 or j < len(b) - 1:
        if j == len(b) - 1 or (i < len(a) - 1 and a[i + 1][0] <= b[j + 1][0]): T.append([(0, i), (1, j), (0, i + 1)]); i += 1
        else: T.append([(0, i), (1, j), (1, j + 1)]); j += 1
    return T

def modelo(K):
    K.fuerza_ao = .62

    # ================= materiales =================
    def barro(N):
        a = lin(0xb5643a); p = N.xyz(N.pos()); z = p[2]
        m = N.ruido(7, 4, .62); g = N.ruido(60, 3, .65); pc = N.ruido(190, 1, .5)
        col = N.mezcla(N.rango(m, .32, .7), mezcla(a, (0, 0, 0), .2), mezcla(a, (1, .78, .55), .16))
        col = N.mezcla(N.rango(g, .45, .72, 0, .3), col, mezcla(a, (0, 0, 0), .4))
        col = N.mezcla(N.rango(pc, .66, .74, 0, .55), col, mezcla(a, (1, .9, .75), .5))
        # salitre blanquecino que sube desde la base y humedad bajo el reborde
        sal = N.mat('MULTIPLY', N.rango(z, .045, .15, 1, 0), N.rango(N.ruido(19, 5, .7), .46, .66))
        col = N.mezcla(N.mat('MULTIPLY', sal, .55), col, lin(0xdcc3ad))
        col = N.mezcla(N.mat('MULTIPLY', N.mat('MULTIPLY', N.rango(z, .29, .334, 0, 1), N.rango(z, .336, .340, 1, 0)), .35), col, mezcla(a, (0, 0, 0), .5))
        # dos líneas incisas en el cuerpo
        inc = 0
        for zz in (.262, .284):
            d = N.mat('ABSOLUTE', N.mat('SUBTRACT', z, zz)); q = N.rango(d, .0018, .0042, 1, 0); inc = N.mat('ADD', inc, q)
        col = N.mezcla(N.mat('MULTIPLY', inc, .6, lim=True), col, mezcla(a, (0, 0, 0), .5))
        col = N.mezcla(N.mat('MULTIPLY', N.borde(.005), .45), col, mezcla(a, (1, .85, .65), .42))
        torno = N.mat('SINE', N.mat('ADD', N.mat('MULTIPLY', z, 520), N.mat('MULTIPLY', m, 5)))
        rel = N.mat('ADD', N.mat('ADD', N.mat('MULTIPLY', torno, .12), N.mat('MULTIPLY', g, .7)), N.mat('MULTIPLY', inc, -1.4))
        return dict(color=col, rug=N.rango(m, .3, .7, .74, .9), relieve=rel, prof=.0016)
    terracota = K.material('terracota', barro)

    def sustrato(N):
        a = lin(0x8a6445); g = N.ruido(30, 5, .72); c = N.celdas(62, sal='Color'); d = N.celdas(62)
        col = N.mezcla(N.rango(g, .32, .7), mezcla(a, (0, 0, 0), .55), mezcla(a, (1, .8, .6), .22))
        chip = N.rampa(c, [(.25, lin(0x6b4630)), (.5, lin(0x2e1f15)), (.7, lin(0x8a6644)), (.85, lin(0x3a2a1c))], 'CONSTANT')
        col = N.mezcla(N.rango(d, .3, .45, .85, 0), col, chip)
        perl = N.rango(N.celdas(85), .12, .2, 1, 0)  # perlita
        col = N.mezcla(N.mat('MULTIPLY', perl, .8), col, lin(0xd8d2c4))
        return dict(color=col, rug=.97, relieve=N.mat('ADD', g, N.rango(d, .1, .6, .8, 0)), prof=.012)
    suelo = K.material('sustrato', sustrato)

    # ---------- textura de las hojas: cuatro paneles (adulta haz/envés, joven haz/envés) ----------
    PX, PY = 512, 448
    def pintar_hoja(base, nervio, enves, semilla):
        r = random.Random(semilla); S = 2; w, h = PX * S, PY * S
        im = Image.new('RGB', (w, h), base); d = ImageDraw.Draw(im)
        # manchas de tono suaves
        man = Image.new('L', (w, h), 0); dm = ImageDraw.Draw(man)
        for _ in range(90):
            x, y, q = r.uniform(0, w), r.uniform(0, h), r.uniform(20, 80); dm.ellipse((x - q, y - q * .7, x + q, y + q * .7), fill=r.randint(30, 150))
        man = man.filter(ImageFilter.GaussianBlur(26))
        im = Image.composite(Image.new('RGB', (w, h), tuple(int(c * .74) for c in base)), im, man); d = ImageDraw.Draw(im)
        cy = h / 2; x0 = w * .09
        def X(u): return x0 + u * (w - x0)
        alt = Image.new('L', (w, h), 128); da = ImageDraw.Draw(alt)
        def trazo(pts, a0, a1, color):
            for i in range(len(pts) - 1):
                an = a0 + (a1 - a0) * i / (len(pts) - 1)
                d.line(pts[i:i + 2], fill=color, width=max(1, int(an * S)), joint='curve')
                da.line(pts[i:i + 2], fill=215 if enves else 60, width=max(1, int(an * S)))
        for lado in (-1, 1):
            for u0, u1, v1 in ((.0, -.06, .66), (.02, .12, .96), (.10, .30, .96), (.22, .48, .95), (.37, .64, .93), (.52, .77, .86), (.66, .88, .75), (.80, .95, .6)):
                P = [(X(u0), cy), (X(u0 + (u1 - u0) * .25), cy + lado * v1 * .45 * cy), (X(u1), cy + lado * v1 * cy)]
                pts = [(p[0], p[1]) for p in bezier([(a, b, 0) for a, b in P], 14)]
                trazo(pts, 5.5, 1.0, tuple(int(p * .7 + q * .3) for p, q in zip(nervio, base)))
        trazo([(x0 * .6, cy), (X(.5), cy), (X(.995), cy)], 12, 2.5, nervio)
        return im.resize((PX, PY), Image.LANCZOS), alt.filter(ImageFilter.GaussianBlur(3)).resize((PX, PY), Image.LANCZOS)
    hoja_img = Image.new('RGB', (2 * PX, 2 * PY)); alto_img = Image.new('L', (2 * PX, 2 * PY))
    for k, (base, ner, env) in enumerate((((40, 98, 44), (112, 160, 66), False), ((90, 134, 66), (150, 178, 96), True),
                                          ((82, 142, 46), (160, 192, 80), False), ((124, 164, 80), (170, 196, 108), True))):
        a, b = pintar_hoja(base, ner, env, 5 + k); xy = ((k % 2) * PX, (k // 2) * PY); hoja_img.paste(a, xy); alto_img.paste(b, xy)
    r1 = os.path.join(K.out, 'hoja_col.png'); r2 = os.path.join(K.out, 'hoja_alt.png'); hoja_img.save(r1); alto_img.save(r2)
    i_col = bpy.data.images.load(r1); i_alt = bpy.data.images.load(r2); i_alt.colorspace_settings.name = 'Non-Color'
    def follaje_mat(rug):
        def f(N):
            uv = N.uv(); col = N.imagen(i_col, uv, 'EXTEND')[0]; h = N.xyz(N.imagen(i_alt, uv, 'EXTEND')[0])[0]
            return dict(color=col, rug=rug, relieve=h, prof=.002)
        return f
    m_hoja = K.material('hoja_mon', follaje_mat(.46))

    # ================= maceta =================
    plato = K.torno([(.166, 0), (.190, .004), (.203, .038), (.197, .045), (.17, .03), (.14, .029)], mat=terracota, seg=22, nombre='plato', suave=38, uv=.8, detalle=1)
    quitar_tapas(plato, lambda z: True)
    pote = K.torno([(.152, .020), (.161, .031), (.205, .335), (.227, .340), (.230, .394), (.220, .406), (.201, .406), (.192, .372)], mat=terracota, seg=26, nombre='maceta', suave=62, uv=1.15)
    quitar_tapas(pote, lambda z: True)
    tierra = K.torno([(.192, ZT - .008), (.135, ZT + .004), (.065, ZT + .014), (0, ZT + .016)], mat=suelo, seg=14, nombre='tierra', suave=70, uv=.9, detalle=2)
    quitar_tapas(tierra, lambda z: z < ZT - .004)
    for v in tierra.data.vertices:
        rr = hypot(v.co.x, v.co.y)
        if rr < .18: v.co.z += noise.noise(v.co * 23) * .012
    q = random.Random(8)
    for i in range(16):   # trozos de corteza y piedritas sobre la tierra
        a = q.uniform(0, 2 * pi); rr = q.uniform(.06, .172); z = ZT + .016 - .016 * (rr / .19) ** 2
        p = K.esfera(q.uniform(.008, .015), (rr * cos(a), rr * sin(a), z - .003), K.liso((0x7a4f32, 0x97755a, 0x4a3122, 0xbdb4a4)[i % 4], rug=.95), seg=6, ani=4, esc=(1.5, .9, .5), nombre='piedrita', detalle=0, uv=.3)
        K.solo_relieve(p)

    # ================= tutor de fibra de coco =================
    fibra = K.material('coco', lambda N: (lambda g, h: dict(color=N.rampa(g, [(.34, lin(0x2c1b0e)), (.5, lin(0x664529)), (.68, lin(0xa47c4e))]), rug=.98, relieve=N.mat('ADD', g, h), prof=.006))(N.ruido(38, 5, .75, 1.5, N.coord((3, 3, 1))), N.ruido(150, 2, .6)))
    K.cano([(.005, .012, ZT - .01), (.008, .016, .62), (.004, .018, .80), (.006, .018, .905)], .024, fibra, seg=7, nombre='tutor', uv=.7)
    lazo = K.liso(0x3e6b32, rug=.7)
    for z in (.55, .76):
        K.solo_relieve(K.cano([(.007 + .0265 * cos(t), .0165 + .0265 * sin(t), z + .006 * cos(t)) for t in (2 * pi * i / 14 for i in range(14))], .004, lazo, seg=5, cerrado=True, nombre='atadura', detalle=0, uv=.3))

    # ================= hojas =================
    def pose(at, az, caida, giro):
        return Matrix.Translation(at) @ Euler((radians(giro), radians(caida), radians(az))).to_matrix().to_4x4()

    TIPOS = {   # forma, largo, semiancho, caída de la punta, copa, panel de textura
        'G': ('CORTADA', .305, .160, .20, .20, 0),
        'M': ('CORTADA', .262, .138, .17, .24, 0),
        'J': ('ENTERA', .200, .082, .12, .34, 1),
    }
    # (tipo, punto donde el pecíolo toca la hoja, azimut, caída, giro)
    HOJAS = [
        ('G', (.150, .000, .690), 4, 30, 14),
        ('G', (-.150, -.020, .640), 184, 36, -16),
        ('G', (-.020, -.150, .575), 262, 44, 8),
        ('G', (.030, .150, .720), 80, 34, -10),
        ('M', (.110, -.110, .800), 318, 30, 18),
        ('M', (-.105, -.095, .845), 222, 26, -12),
        ('M', (-.085, .105, .880), 128, 24, 12),
        ('M', (.105, .095, .590), 42, 46, -14),
        ('M', (.020, -.060, .945), 286, 14, -6),
        ('J', (.035, -.005, 1.005), 340, -34, 32),
        ('J', (-.065, -.020, .940), 232, 22, -30),
        ('J', (-.115, .070, .515), 148, 40, 10),
    ]
    LOC = {t: puntos_hoja(CORTADA if f == 'CORTADA' else ENTERA, NERVIO[f], L, W, cae, copa) for t, (f, L, W, cae, copa, _) in TIPOS.items()}

    # ajuste exacto a las medidas: las hojas extremas se corren para tocar ±0,40 y 1,10
    def mundo(i):
        t, at, az, ca, gi = HOJAS[i]; M = pose(at, az, ca, gi); return [M @ p for cols in LOC[t].values() for c in cols for _, p in c]
    def correr(i, eje, obj, signo):
        ext = max(signo * p[eje] for p in mundo(i)); at = list(HOJAS[i][1]); at[eje] += signo * (obj - ext); HOJAS[i] = (HOJAS[i][0], tuple(at), *HOJAS[i][2:])
    correr(0, 0, .400, 1); correr(1, 0, .400, -1); correr(2, 1, .400, -1); correr(3, 1, .400, 1); correr(9, 2, 1.100, 1)
    for i, h in enumerate(HOJAS):   # ninguna otra se pasa
        for eje, sg in ((0, 1), (0, -1), (1, 1), (1, -1)):
            if max(sg * p[eje] for p in mundo(i)) > .400: correr(i, eje, .400, sg)

    def malla_hoja(tipo, M, nombre, det=3):
        forma, L, W, _, _, panel = TIPOS[tipo]; V, F, U, C = [], [], [], []
        for cara, h in ((0, .0012), (1, -.0012)):
            ids = {}
            for lado in (-1, 1):
                nerv, med, borde = LOC[tipo][lado]
                for ca_, cb in ((nerv, borde),):
                    for tri in cierre(ca_, cb):
                        pts = [(ca_, cb)[c][i][1] for c, i in tri]
                        nz = (pts[1] - pts[0]).cross(pts[2] - pts[0]).z
                        if (nz < 0) == (cara == 0): pts = pts[::-1]
                        cr, us, cs = [], [], []
                        for p in pts:
                            clave = (round(p.x, 5), round(p.y, 5))
                            if clave not in ids: ids[clave] = len(V); V.append(tuple(p + Vector((0, 0, h))))
                            u = min(.997, max(.003, .09 + .91 * p.x / L)); v = min(.997, max(.003, .5 + .5 * p.y / W))
                            cr.append(ids[clave]); us.append((p.x + cara * (L * 1.3), p.y)); cs.append(((cara + u) / 2, 1 - (panel + 1 - v) / 2))
                        if len(set(cr)) == 3: F.append(cr); U.append(us); C.append(cs)
        en = M.translation; rot = [a * 180 / pi for a in M.to_euler()]
        return K.pieza(V, F, m_hoja, en, rot, nombre=nombre, suave=80, uvs=U, cartel=C, detalle=det, uv={'G': 1.0, 'M': 1.0, 'J': .9}[tipo])

    base = {}
    for i, (t, at, az, ca, gi) in enumerate(HOJAS):
        M = pose(at, az, ca, gi)
        if i == 9:   # hoja de la punta: pieza propia que también se ve de lejos
            malla_hoja(t, M, 'hoja_punta', 2)
        elif t not in base:
            base[t] = (malla_hoja(t, M, 'hoja_' + t, 3 if t == 'G' else 1), M)
        else:
            o, A = base[t]; D = M @ A.inverted()
            K.copias(o, [(tuple(D.translation), tuple(a * 180 / pi for a in D.to_euler()))])

    # ---------- pecíolos: salen juntos de la tierra, suben y se doblan hacia cada hoja ----------
    def tallo(N):
        a = lin(0x4d7f34); est = N.ruido(1, 3, .6, 0, N.coord((160, 160, 7)))
        return dict(color=N.mezcla(N.rango(est, .38, .66), mezcla(a, (0, 0, 0), .34), mezcla(a, (.8, .9, .3), .2)), rug=.55, relieve=est, prof=.0008)
    verde = K.material('peciolo', tallo)
    q = random.Random(21)
    for i, (t, at, az, ca, gi) in enumerate(HOJAS):
        M = pose(at, az, ca, gi); fin = M @ Vector((.004, 0, -.002)); d = Vector((cos(radians(az)), sin(radians(az)), 0))
        a0 = radians(az + q.uniform(-25, 25)); ini = Vector((.06 * cos(a0), .06 * sin(a0) + .008, ZT))
        alto = fin.z - ZT
        c1 = ini + Vector((d.x * .015, d.y * .015, alto * .6))
        c2 = fin - d * (.095 if t != 'J' else .03) + Vector((0, 0, .022 if ca > 0 else -.07))
        r0 = {'G': .0098, 'M': .0086, 'J': .0068}[t]
        K.cano(bezier([ini, c1, c2, fin], 4 if t != 'J' else 3), r0, verde, seg=4, r2=r0 * .55, tapas=False, nombre='peciolo', suave=80, uv=.55, detalle=2 if i == 9 else (1 if i in (0, 1, 2, 3) else 0))

    K.vista('frente', (0, -2.6, .75), (0, 0, .56), 28)
    K.vista('maceta', (.55, -.85, .62), (0, 0, .24), 34)
    K.vista('hoja', (.75, -.35, 1.15), (.2, 0, .66), 36)
    K.vista('arriba', (.05, -.55, 2.2), (0, 0, .6), 32)
