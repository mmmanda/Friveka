# Maceta con flores: geranio de flor en umbela (flores con tinte) en la misma maceta de terracota torneada con plato.
# Hojas redondeadas con borde lobulado y zona oscura, pecíolos desde la tierra, umbelas de flores de cinco pétalos en cúpula.
from kit import *
from PIL import Image, ImageDraw, ImageFilter
from mathutils import noise

ZT = .372   # nivel de la tierra

def quitar_tapas(o, cuales):
    bm = bmesh.new(); bm.from_mesh(o.data)
    tapas = [f for f in bm.faces if len(f.verts) > 4 and cuales(f.calc_center_median().z)]
    bmesh.ops.delete(bm, geom=tapas, context='FACES_ONLY'); bm.to_mesh(o.data); bm.free()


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


    # ---------- texturas: hoja (haz) y pétalo ----------
    import math as _m
    def img_hoja():
        S = 512; r = random.Random(3); im = Image.new('RGB', (S, S), (86, 142, 58)); d = ImageDraw.Draw(im)
        man = Image.new('L', (S, S), 0); dm = ImageDraw.Draw(man)
        for _ in range(60): x, y, q = r.uniform(0, S), r.uniform(0, S), r.uniform(15, 60); dm.ellipse((x - q, y - q, x + q, y + q), fill=r.randint(30, 120))
        man = man.filter(ImageFilter.GaussianBlur(20)); im = Image.composite(Image.new('RGB', (S, S), (62, 108, 44)), im, man); d = ImageDraw.Draw(im)
        zona = Image.new('L', (S, S), 0); dz = ImageDraw.Draw(zona); dz.ellipse((S * .5 - S * .27, S * .5 - S * .27, S * .5 + S * .27, S * .5 + S * .27), outline=150, width=int(S * .09)); zona = zona.filter(ImageFilter.GaussianBlur(12))
        im = Image.composite(Image.new('RGB', (S, S), (52, 92, 40)), im, zona); d = ImageDraw.Draw(im)
        c = S / 2
        for k in range(9):
            a = _m.radians(-130 + k * 32.5) + _m.pi; 
        for k in range(9):
            a = _m.radians(k * 40 + 10)
            d.line([(c, c), (c + c * .98 * _m.cos(a), c + c * .98 * _m.sin(a))], fill=(138, 178, 96), width=4 if k % 2 else 6)
            for t in (.4, .65):
                a2 = a + (.35 if k % 2 else -.35); x0, y0 = c + c * t * _m.cos(a), c + c * t * _m.sin(a); d.line([(x0, y0), (x0 + c * .25 * _m.cos(a2), y0 + c * .25 * _m.sin(a2))], fill=(120, 165, 84), width=2)
        return im.filter(ImageFilter.GaussianBlur(1.1))
    def img_petalo():
        S = 256; im = Image.new('RGB', (S, S), (238, 238, 238)); d = ImageDraw.Draw(im); c = S / 2
        for k in range(5):
            a = _m.radians(k * 72 + 90)
            for off in (-.18, 0, .18):
                b = a + off; d.line([(c, c), (c + c * .85 * _m.cos(b), c + c * .85 * _m.sin(b))], fill=(205, 205, 205), width=3)
        d.ellipse((c - 22, c - 22, c + 22, c + 22), fill=(176, 176, 176)); d.ellipse((c - 9, c - 9, c + 9, c + 9), fill=(255, 255, 255))
        return im.filter(ImageFilter.GaussianBlur(1.2))
    ih = os.path.join(K.out, 'gh.png'); ip = os.path.join(K.out, 'gp.png'); img_hoja().save(ih); img_petalo().save(ip)
    i_h = bpy.data.images.load(ih); i_p = bpy.data.images.load(ip)
    m_hoja = K.material('hoja_ger', lambda N: dict(color=N.imagen(i_h, N.uv(), 'EXTEND')[0], rug=.55, relieve=N.ruido(40, 3, .6), prof=.0015))
    m_pet = K.material('petalo', lambda N: dict(color=N.imagen(i_p, N.uv(), 'EXTEND')[0], rug=.5, tinte=1, relieve=N.ruido(70, 2, .5), prof=.0004))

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


    # ================= hojas redondeadas =================
    def malla_hoja(R, M, nombre, det=3):
        n = 12; rn = .30 * R; cx = rn; V, F, U, C = [], [], [], []
        pts = []
        for i in range(n):
            th = _m.pi + 2 * _m.pi * i / n; r = rn if i == 0 else R * (1.0 if i % 2 == 0 else .88); pts.append((cx + r * _m.cos(th), r * _m.sin(th)))
        def alt(x, y, i=None): d = hypot(x - cx, y) / R; return .05 * R * 2.2 * d * d - (.006 if i is not None and i % 2 else 0)
        for cara, h in ((0, .0010), (1, -.0010)):
            base = len(V); V.append((cx, 0, alt(cx, 0) + h)); [V.append((x, y, alt(x, y, i) + h)) for i, (x, y) in enumerate(pts)]
            for i in range(n):
                a, b = 1 + i, 1 + (i + 1) % n; tri = [0, a, b] if cara == 0 else [0, b, a]; F.append([base + t for t in tri])
                uvp = [(cx, 0)] + [pts[i], pts[(i + 1) % n]] if cara == 0 else [(cx, 0), pts[(i + 1) % n], pts[i]]
                U.append([(p[0] + cara * 2, p[1]) for p in uvp]); C.append([(.5 + (p[0] - cx) / (2.15 * R), .5 - p[1] / (2.15 * R)) for p in uvp])
        en = M.translation; rot = [a * 180 / pi for a in M.to_euler()]
        return K.pieza(V, F, m_hoja, en, rot, nombre=nombre, suave=80, uvs=U, cartel=C, detalle=det, uv=1.35)
    def pose(at, az, caida, giro): return Matrix.Translation(at) @ Euler((radians(giro), radians(caida), radians(az))).to_matrix().to_4x4()

    # (tamaño, punto de unión con el pecíolo, azimut, caída, giro)
    HOJAS = [
        ('G', (.205, .000, .500), 0, 34, 6), ('G', (.145, .145, .470), 45, 40, -8), ('G', (.000, .205, .490), 90, 36, 8), ('G', (-.145, .145, .500), 135, 38, -6),
        ('G', (-.205, .000, .480), 180, 36, 6), ('G', (-.145, -.145, .510), 225, 40, -8), ('G', (.000, -.205, .490), 270, 34, 8), ('G', (.145, -.145, .500), 315, 40, -6),
        ('P', (.100, .060, .640), 20, 26, 10), ('P', (-.040, .105, .660), 105, 22, -10), ('P', (-.105, -.020, .630), 190, 28, 8), ('P', (.010, -.110, .650), 280, 26, -8),
        ('P', (.060, -.085, .735), 335, 20, 6), ('P', (-.070, .070, .745), 150, 18, -6),
    ]
    RL = {'G': .112, 'P': .082}
    def mundo(i):
        t, at, az, ca, gi = HOJAS[i]; M = pose(at, az, ca, gi); R = RL[t]; return [M @ Vector((x, y, 0)) for x, y in ((0, 0), (1.3 * R, 0), (R * .3, R), (R * .3, -R))]
    def correr(i, eje, obj, signo):
        ext = max(signo * p[eje] for p in mundo(i)); at = list(HOJAS[i][1]); at[eje] += signo * (obj - ext); HOJAS[i] = (HOJAS[i][0], tuple(at), *HOJAS[i][2:])
    for i, eje, sg in ((0, 0, 1), (4, 0, -1), (2, 1, 1), (6, 1, -1)): correr(i, eje, .400, sg)
    for i in range(len(HOJAS)):
        for eje, sg in ((0, 1), (0, -1), (1, 1), (1, -1)):
            if max(sg * p[eje] for p in mundo(i)) > .400: correr(i, eje, .400, sg)
    base = {}
    for i, (t, at, az, ca, gi) in enumerate(HOJAS):
        M = pose(at, az, ca, gi)
        if t not in base: base[t] = (malla_hoja(RL[t], M, 'hoja_' + t, 2 if t == 'G' else 1), M)
        else: o, A = base[t]; D = M @ A.inverted(); K.copias(o, [(tuple(D.translation), tuple(a * 180 / pi for a in D.to_euler()))])

    def tallo(N):
        a = lin(0x4d7f34); est = N.ruido(1, 3, .6, 0, N.coord((160, 160, 7)))
        return dict(color=N.mezcla(N.rango(est, .38, .66), mezcla(a, (0, 0, 0), .34), mezcla(a, (.8, .9, .3), .2)), rug=.55, relieve=est, prof=.0008)
    verde = K.material('peciolo', tallo)
    q = random.Random(21)
    for i, (t, at, az, ca, gi) in enumerate(HOJAS):
        fin = pose(at, az, ca, gi) @ Vector((.003, 0, 0)); d = Vector((cos(radians(az)), sin(radians(az)), 0))
        a0 = radians(az + q.uniform(-40, 40)); ini = Vector((.05 * cos(a0), .05 * sin(a0), ZT)); alto = fin.z - ZT
        c1 = ini + Vector((d.x * .01, d.y * .01, alto * .75)); c2 = fin - d * .035 + Vector((0, 0, .03))
        K.cano(bezier([ini, c1, c2, fin], 3), .0062 if t == 'G' else .0052, verde, seg=3, r2=.0035, tapas=False, nombre='peciolo', suave=80, uv=.5, detalle=1 if t == 'G' else 0)

    # ================= umbelas =================
    RD, RF = .050, .040
    def umbela():
        V, F, C = [], [], []; rr = random.Random(5)
        dirs = [(0, 0)] + [(40, 60 * k + 10) for k in range(6)] + [(78, 72 * k + 40) for k in range(5)]
        for ai, (pol, azi) in enumerate(dirs):
            p, a = radians(pol), radians(azi); nrm = Vector((sin(p) * cos(a), sin(p) * sin(a), cos(p))); ux = nrm.cross(Vector((0, 0, 1)) if abs(nrm.z) < .95 else Vector((1, 0, 0))).normalized(); uy = nrm.cross(ux)
            sp = rr.uniform(0, 6.28); cen = nrm * RD; f0 = len(V); V.append(tuple(cen - nrm * .008))
            R = RF * (1.0 if ai == 0 else .92 if ai < 7 else .84)
            for k in range(10):
                th = sp + 2 * pi * k / 10; r = R if k % 2 == 0 else R * .6; z = 0 if k % 2 == 0 else -.003
                V.append(tuple(cen + (ux * cos(th) + uy * sin(th)) * r + nrm * z))
            for k in range(10):
                F.append([f0, f0 + 1 + k, f0 + 1 + (k + 1) % 10]); u = [(.5, .5)] + [(.5 + .5 * (R if j % 2 == 0 else R * .6) / R * cos(2 * pi * j / 10), .5 + .5 * (R if j % 2 == 0 else R * .6) / R * sin(2 * pi * j / 10)) for j in (k, (k + 1) % 10)]; C.append(u)
        return V, F, C
    UV_, UF_, UC_ = umbela()
    # (radio, azimut, altura de la cabeza, inclinación hacia afuera)
    CABEZAS = [(.000, 0, .800, 8), (.175, 25, .680, 28), (.185, 115, .640, 30), (.170, 205, .700, 26), (.180, 295, .660, 30)]
    def pose_c(r, az, z, inc): return Matrix.Translation((r * cos(radians(az)), r * sin(radians(az)), z)) @ Euler((0, radians(inc), radians(az))).to_matrix().to_4x4()
    def tope(i): M = pose_c(*CABEZAS[i]); return max((M @ Vector(v)).z for v in UV_)
    c0 = list(CABEZAS[0]); c0[2] += .900 - tope(0); CABEZAS[0] = tuple(c0)
    for i in range(1, len(CABEZAS)):
        if tope(i) > .86: c = list(CABEZAS[i]); c[2] -= tope(i) - .86; CABEZAS[i] = tuple(c)
    A0 = pose_c(*CABEZAS[0])
    flor = K.pieza(UV_, UF_, m_pet, A0.translation, [a * 180 / pi for a in A0.to_euler()], nombre='umbela', suave=80, uvs=[[(p[0], p[1]) for p in u] for u in UC_], cartel=UC_, detalle=3, uv=1.0)
    nucleo = K.esfera(RD * .84, A0.translation, m_pet, seg=7, ani=3, nombre='nucleo', rot=[a * 180 / pi for a in A0.to_euler()], detalle=3, uv=.5)
    D = [(pose_c(*c) @ A0.inverted()) for c in CABEZAS[1:]]
    for o in (flor, nucleo): K.copias(o, [(tuple(m.translation), tuple(a * 180 / pi for a in m.to_euler())) for m in D])
    q = random.Random(9)
    for c in CABEZAS:
        M = pose_c(*c); fin = M @ Vector((0, 0, .015)); axis = (M.to_3x3() @ Vector((0, 0, 1)))
        a0 = radians(c[1] + 180 + q.uniform(-30, 30)); ini = Vector((.035 * cos(a0), .035 * sin(a0), ZT)); alto = fin.z - ZT
        c1 = ini + Vector((0, 0, alto * .55)); c2 = fin - axis * .12
        K.cano(bezier([ini, c1, c2, fin], 4), .0058, verde, seg=5, r2=.0042, tapas=False, nombre='pedunculo', suave=80, uv=.5, detalle=3)

    K.vista('frente', (0, -2.4, .55), (0, 0, .5), 30)
    K.vista('maceta', (.55, -.85, .62), (0, 0, .35), 34)
    K.vista('flores', (.6, -.55, 1.2), (0, 0, .72), 34)
    K.vista('arriba', (.05, -.55, 2.0), (0, 0, .6), 32)
