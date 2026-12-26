# Cantero de calle 2,4 x 2,4 m: muro de ladrillo a la vista terracota (zócalo de hormigón, hiladas con junta,
# cornisa de hormigón volada con goterón), tierra con corteza de mantillo y plantas hechas con hojas reales en geometría:
# laurel alto al centro, arbustos de hoja chica en las esquinas, geranios rosas y margaritas al borde.
from kit import *

def modelo(K):
    rng = random.Random(11)
    hormi = K.piedra('hormigon', 0xaaa59c)
    def ladr(N):
        a = lin(0x8a6b4a); v = N.uv(); xyz = N.xyz(v)
        vec = N.vec(xyz[0], xyz[1], 0)
        c1 = mezcla(a, (.9, .35, .2), .22); c2 = mezcla(a, (0, 0, 0), .18); c3 = mezcla(a, (1, .9, .7), .15)
        col, fac = N.ladrillo(2.0, c1, c2, lin(0xb8b2a4), fug=.022, bw=.5, rh=.13, vec=vec)
        col = N.mezcla(N.rango(N.ruido(6, 4, .6), .35, .7, 0, .35), col, c3)
        col = N.mezcla(N.rango(N.ruido(48, 3, .6), .4, .75, 0, .25), col, mezcla(a, (0, 0, 0), .4))
        col = N.mezcla(N.mat('MULTIPLY', N.borde(.004), .3), col, mezcla(a, (1, .9, .8), .3))
        return dict(color=col, rug=.9, relieve=N.mat('ADD', N.mat('MULTIPLY', fac, .9), N.ruido(60, 2, .5)), prof=.0035)
    ladrillo = K.material('ladrillo_cantero', ladr)
    mant = K.material('mantillo', lambda N: dict(color=N.mezcla(N.rango(N.ruido(55, 4, .6), .35, .7), lin(0x2c1f16), lin(0x5a4330)), rug=1, relieve=N.ruido(70, 4, .6), prof=.006))

    # ---------- estructura ----------
    ALTO = .46
    H = 1.2; DW = .03            # semilado exterior y retiro del muro respecto de la cornisa
    def anillo(perfil, mat, nombre, cartel=False, **kw):
        """anillo cuadrado de perfil (retiro, z) recorrido de abajo hacia arriba/adentro (normales hacia afuera, sin caras ocultas)"""
        V, F, C = [], [], []
        for d, z in perfil:
            h = H - d
            V += [(-h, -h, z), (h, -h, z), (h, h, z), (-h, h, z)]
        sw = 2 * (H - DW)
        for p in range(len(perfil) - 1):
            for i in range(4):
                j = (i + 1) % 4
                F.append((p * 4 + i, p * 4 + j, (p + 1) * 4 + j, (p + 1) * 4 + i))
                if cartel:
                    z0, z1 = perfil[p][1], perfil[p + 1][1]
                    C.append([(i * sw, z0), ((i + 1) * sw, z0), ((i + 1) * sw, z1), (i * sw, z1)])
        return K.pieza(V, F, mat, nombre=nombre, cartel=C if cartel else None, **kw)
    # zócalo de hormigón con arista biselada
    anillo([(0, 0), (0, .064), (.006, .07), (DW, .07)], hormi, 'zocalo', uv=.8)
    # muro de ladrillo: una sola tira continua (el aparejo da la vuelta a las esquinas sin junta)
    anillo([(DW, .07), (DW, ALTO)], ladrillo, 'muro', cartel=True, uv=20.0)
    # cornisa volada de hormigón con goterón (ranura) bajo el canto
    cor = anillo([(DW, ALTO), (.017, ALTO), (.017, ALTO + .008), (.009, ALTO + .008), (.009, ALTO), (0, ALTO), (0, ALTO + .034),
                  (.006, ALTO + .04), (.23, ALTO + .04), (.23, ALTO + .006)], hormi, 'cornisa', uv=1.0)
    # tierra con corteza de mantillo: solo la cara que se ve
    TZ = ALTO + .006
    K.pieza([(-.975, -.975, TZ), (.975, -.975, TZ), (.975, .975, TZ), (-.975, .975, TZ)], [(0, 1, 2, 3)], mant, nombre='tierra', uv=.3)

    # ---------- plantas ----------
    hv1 = K.hoja(0x4a8c38, 0x7aa83e); hv2 = K.hoja(0x3a7a3a, 0x62a044, veta=1.2); hv3 = K.hoja(0x5f9c42, 0x92b84c)

    def nuc(N):
        d = N.celdas(17, 'F1'); m = N.ruido(5, 3, .6)
        col = N.mezcla(N.rango(d, .18, .62), N.mezcla(N.rango(m, .3, .7), lin(0x6aa84a), lin(0x4a8c3c)), lin(0x2a5e2c))
        return dict(color=col, rug=.75, relieve=d, prof=.012)
    nucleo = K.material('nucleo_mata', nuc)
    def nucf(base_a, base_b, fl, dens, esc):
        def f(N):
            d = N.celdas(17, 'F1'); m = N.ruido(5, 3, .6)
            col = N.mezcla(N.rango(d, .18, .62), N.mezcla(N.rango(m, .3, .7), lin(base_a), lin(base_b)), lin(0x4a8c3c))
            if fl is not None:
                c2 = N.celdas(esc, 'F1')
                col = N.mezcla(N.rango(c2, dens, dens + .06, 1, 0), col, lin(fl))
            return dict(color=col, rug=.75, relieve=d, prof=.012)
        return f
    nu_lau = K.material('nucleo_laurel', nucf(0x8cc860, 0x5ea848, None, 0, 0))
    nu_arb = K.material('nucleo_arbusto', nucf(0xd0e860, 0x9cd060, None, 0, 0))
    nu_ger_r = K.material('nucleo_ger_r', nucf(0xb4e070, 0x86c05c, 0xff7aa8, .3, 8))
    nu_ger_o = K.material('nucleo_ger_o', nucf(0xb4e070, 0x86c05c, 0xff5a48, .3, 8))
    nu_mar = K.material('nucleo_mar', nucf(0xb8e478, 0x8cc860, 0xffffff, .3, 8))

    def unit(v): return Vector(v).normalized()
    def hojas(V, F, base, d, L, W, roll, pw=.42):
        """hoja plegada por la nervadura y caída en la punta (4 triángulos)"""
        up = Vector((0, 0, 1)); s = d.cross(up)
        if s.length < 1e-3: s = Vector((1, 0, 0))
        s.normalize(); n = s.cross(d).normalized()
        R = Matrix.Rotation(roll, 3, d); s = R @ s; n = R @ n
        m = base + d * L * pw + n * L * .03
        a = m + s * W * .5 + n * W * .17 - up * L * .02; b = m - s * W * .5 + n * W * .17 - up * L * .02
        t = base + d * L - up * L * .2
        i = len(V); V.extend([tuple(x) for x in (base, m, a, b, t)])
        F.extend([(i, i + 1, i + 2), (i, i + 3, i + 1), (i + 1, i + 4, i + 2), (i + 1, i + 3, i + 4)])
    def domo(cx, cy, rx, ry, h, zb, mat, seg=8, ani=3, lob=.14, nombre='nucleo', det=3):
        """volumen de la mata: media cúpula irregular (lóbulos + ruido), no una esfera lisa"""
        a1, a2, a3 = rng.uniform(0, 6.3), rng.uniform(0, 6.3), rng.uniform(0, 6.3)
        V, F = [], []
        for k in range(ani):
            ph = (pi / 2) * (k / ani) * .94
            for j in range(seg):
                th = 2 * pi * j / seg + (k % 2) * pi / seg
                f = 1 + lob * (sin(2 * th + a1) * .7 + sin(3 * th + a2) * .6 + sin(5 * th + a3) * .4) + rng.uniform(-.04, .04)
                V.append((cx + rx * cos(ph) * cos(th) * f, cy + ry * cos(ph) * sin(th) * f, zb + h * sin(ph) * (1 + .15 * (f - 1)) - (.02 if k == 0 else 0)))
        V.append((cx + rx * .04, cy + ry * .04, zb + h * 1.0)); top = len(V) - 1
        for k in range(ani - 1):
            for j in range(seg):
                j2 = (j + 1) % seg
                F.append((k * seg + j, k * seg + j2, (k + 1) * seg + j2, (k + 1) * seg + j))
        for j in range(seg): F.append(((ani - 1) * seg + j, (ani - 1) * seg + (j + 1) % seg, top))
        o = K.pieza(V, F, mat, nombre=nombre, suave=80, detalle=det, uv=.3)
        K.follaje(o, (cx, cy, zb + h * .2), .9)
        return o
    def mata(cx, cy, rx, ry, h, N, L, W, mat, nombre='mata', zb=ALTO + .01, sesgo=1.1, nu=True, lobulos=.16, det=3, dd=None, pw=.42, seg=8, ani=3, nu_mat=None):
        V, F = [], []
        ax, ay, az = max(.02, rx - L * .6), max(.02, ry - L * .6), max(.02, h - L * .7)
        a1, a2, a3 = rng.uniform(0, 6.3), rng.uniform(0, 6.3), rng.uniform(0, 6.3)
        for k in range(N):
            th = rng.uniform(0, 2 * pi); ph = (rng.random() ** sesgo) * (pi / 2 * .96)
            lob = 1 + lobulos * (sin(2 * th + a1) * .7 + sin(3 * th + a2) * .6 + sin(5 * th + a3) * .4) * cos(ph) ** .5
            f = rng.uniform(.82, 1.02) * lob
            p = Vector((cx + ax * cos(ph) * cos(th) * f, cy + ay * cos(ph) * sin(th) * f, zb + az * sin(ph) * f * (1 + .1 * lob)))
            nrm = unit((cos(ph) * cos(th) / ax, cos(ph) * sin(th) / ay, sin(ph) / az * .9))
            mer = unit((-sin(ph) * cos(th) * ax, -sin(ph) * sin(th) * ay, cos(ph) * az))
            d = unit(nrm * .4 + mer * .95 + Vector((rng.uniform(-.3, .3), rng.uniform(-.3, .3), rng.uniform(-.05, .25))))
            hojas(V, F, p, d, L * rng.uniform(.8, 1.2), W * rng.uniform(.85, 1.15), rng.uniform(-.7, .7), pw)
        o = K.pieza(V, F, mat, nombre=nombre, suave=70, detalle=det, uv=.4)
        K.follaje(o, (cx, cy, zb + h * .25), .8)
        if nu: domo(cx, cy, ax * .86, ay * .86, az * .86 + .02, zb, nu_mat or nucleo, seg=seg, ani=ani, lob=lobulos, det=3 if dd is None else dd)
        return o

    flr_rosa = K.plastico(0xd9477a, brillo=.5); flr_roja = K.plastico(0xc8302e, brillo=.5)
    flr_blanca = K.plastico(0xf4f1e8, brillo=.5); flr_cen = K.liso(0xe8b823, rug=.7)

    def estrella(V, F, c, nrm, r, giro, hund=.012, n=5):
        nrm = nrm.normalized(); a = nrm.cross(Vector((0, 0, 1)))
        if a.length < 1e-3: a = Vector((1, 0, 0))
        a.normalize(); b = nrm.cross(a); i = len(V); V.append(tuple(c + nrm * -hund))
        for k in range(2 * n):
            ang = giro + pi * k / n; rr = r if k % 2 == 0 else r * .55; V.append(tuple(c + (a * cos(ang) + b * sin(ang)) * rr + nrm * (hund * .3 if k % 2 == 0 else hund)))
        for k in range(2 * n): F.append((i, i + 1 + k, i + 1 + (k + 1) % (2 * n)))
    def flores(cx, cy, rx, ry, h, N, r, mat, centro=None, zb=ALTO + .01, nombre='flores', fuera=.0):
        V, F, V2, F2 = [], [], [], []
        for k in range(N):
            th = rng.uniform(0, 2 * pi); ph = .45 + rng.random() * .85
            p = Vector((cx + rx * cos(ph) * cos(th), cy + ry * cos(ph) * sin(th), zb + h * sin(ph)))
            nrm = unit((cos(ph) * cos(th) / rx, cos(ph) * sin(th) / ry, sin(ph) / h)); nrm = unit(nrm + Vector((0, 0, .5)))
            estrella(V, F, p, nrm, r * rng.uniform(.85, 1.15), rng.uniform(0, 6.3))
            if centro: estrella(V2, F2, p + nrm * .006, nrm, r * .25, rng.uniform(0, 6.3), hund=.003, n=3)
        K.pieza(V, F, mat, nombre=nombre, suave=70, detalle=0, uv=.25)
        if centro: K.pieza(V2, F2, centro, nombre=nombre + '_c', suave=70, detalle=0, uv=.3)

    # laurel alto al centro (llega a 1,20 m)
    mata(.05, .12, .62, .56, .70, 105, .31, .18, hv2, nu_mat=nu_lau, nombre='laurel', sesgo=1.1, lobulos=.12, det=1, seg=10, ani=4)
    # arbustos de hoja chica en las cuatro esquinas
    for (x, y, rx, ry, h) in ((-.68, -.66, .36, .34, .40), (.70, -.64, .34, .34, .33), (-.66, .70, .36, .34, .46), (.68, .70, .34, .34, .38)):
        mata(x, y, rx, ry, h, 40, .18, .125, hv3, nu_mat=nu_arb, nombre='arbusto', det=0, seg=8, ani=3)
    # geranios al frente y a los costados (hoja redonda)
    for (x, y, rx, ry, h, fm) in ((-.40, -.80, .30, .17, .24, flr_rosa), (.38, -.80, .30, .17, .22, flr_roja), (-.82, .02, .17, .30, .26, flr_roja), (.84, .0, .17, .30, .24, flr_rosa)):
        mata(x, y, rx, ry, h, 24, .16, .14, hv1, nu_mat=(nu_ger_r if fm is flr_rosa else nu_ger_o), nombre='geranio', det=0, pw=.55, dd=1, seg=7, ani=2)
        flores(x, y, rx * 1.02, ry * 1.02, h * 1.0, 11, .065, fm, nombre='geranio_fl')
    # margaritas entre el laurel y el fondo
    mata(-.12, .82, .45, .15, .30, 20, .14, .09, hv1, nu_mat=nu_mar, nombre='margarita', det=0, dd=1, seg=7, ani=2)
    flores(-.12, .82, .46, .16, .30, 11, .07, flr_blanca, centro=flr_cen, nombre='margarita_fl')

    K.vista('frente', (.0, -3.6, 1.6), (0, 0, .6), 32)
    K.vista('esquina_baja', (1.9, -1.8, .55), (1.1, -1.15, .38), 34)
    K.vista('flores', (-.9, -1.9, 1.0), (-.4, -.8, .6), 32)
    K.vista('alto', (2.2, 1.9, 1.5), (.7, .7, .6), 36)
