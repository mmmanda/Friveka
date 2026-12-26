# Cantero de calle 2,4 x 2,4 m: muro de ladrillo a la vista terracota (zócalo de hormigón, hiladas con junta,
# cornisa de hormigón volada con goterón), tierra con corteza de mantillo y plantas hechas con hojas reales en geometría:
# laurel alto al centro, arbustos de hoja chica en las esquinas, geranios rosas y margaritas al borde.
from kit import *

def modelo(K):
    rng = random.Random(11)
    hormi = K.piedra('hormigon', 0xaaa59c)
    def ladr(N):
        a = lin(0x8a6b4a); v = N.coord(); xyz = N.xyz(v)
        vec = N.vec(xyz[0], xyz[2], 0)
        c1 = mezcla(a, (.9, .35, .2), .22); c2 = mezcla(a, (0, 0, 0), .18); c3 = mezcla(a, (1, .9, .7), .15)
        col, fac = N.ladrillo(2.0, c1, c2, lin(0xb8b2a4), fug=.022, bw=.5, rh=.13, vec=vec)
        col = N.mezcla(N.rango(N.ruido(6, 4, .6), .35, .7, 0, .35), col, c3)
        col = N.mezcla(N.rango(N.ruido(48, 3, .6), .4, .75, 0, .25), col, mezcla(a, (0, 0, 0), .4))
        col = N.mezcla(N.mat('MULTIPLY', N.borde(.004), .3), col, mezcla(a, (1, .9, .8), .3))
        return dict(color=col, rug=.9, relieve=N.mat('ADD', N.mat('MULTIPLY', fac, .9), N.ruido(60, 2, .5)), prof=.0035)
    ladrillo = K.material('ladrillo_cantero', ladr)
    mant = K.material('mantillo', lambda N: dict(color=N.mezcla(N.rango(N.ruido(55, 4, .6), .35, .7), lin(0x2c1f16), lin(0x5a4330)), rug=1, relieve=N.ruido(70, 4, .6), prof=.006))

    # ---------- estructura ----------
    ALTO, E = .46, .20
    zoc = K.extruir(rrect(2.4, 2.4, .01, 1), .07, (0, 0, 0), hormi, eje='Z', r=0, n=1, huecos=[rrect(2.0, 2.0, 0, 1)], nombre='zocalo')
    pared = []
    # cuatro paños (cada uno con sus coordenadas locales: hiladas en X-Z)
    p1 = K.caja((2.34, E, ALTO - .07), (0, -1.2 + E / 2 + .03, .07 + (ALTO - .07) / 2), ladrillo, r=.003, n=1, nombre='pano', uv=3.0)
    K.copias(p1, [((0, 2.4 - E - .06, 0), 0)])
    p2 = K.caja((1.94, E, ALTO - .07), (-1.2 + E / 2 + .03, 0, .07 + (ALTO - .07) / 2), ladrillo, r=.003, n=1, rot=(0, 0, 90), nombre='pano', uv=3.0)
    K.copias(p2, [((2.4 - E - .06, 0, 0), 0)])
    # cornisa volada (hormigón) con goterón por abajo
    cor = K.extruir(rrect(2.4, 2.4, .012, 1), .04, (0, 0, ALTO), hormi, eje='Z', r=.005, n=1, huecos=[rrect(1.94, 1.94, 0, 1)], nombre='cornisa')
    # tierra y mantillo
    K.caja((1.98, 1.98, .08), (0, 0, ALTO - .08), mant, r=.01, nombre='tierra', base=True, uv=.3)
    K.caja((1.94, 1.94, .01), (0, 0, ALTO - .004), mant, r=.004, nombre='mantillo', base=True, uv=.3, detalle=3)

    # ---------- plantas ----------
    hv1 = K.hoja(0x4a8c38, 0x7aa83e); hv2 = K.hoja(0x3a7a3a, 0x62a044, veta=1.2); hv3 = K.hoja(0x5f9c42, 0x92b84c); nucleo = K.hoja(0x35703a, 0x4c8a40, veta=1.4)

    def unit(v): return Vector(v).normalized()
    def hojas(V, F, base, d, L, W, roll):
        up = Vector((0, 0, 1)); s = d.cross(up)
        if s.length < 1e-3: s = Vector((1, 0, 0))
        s.normalize(); n = s.cross(d).normalized()
        R = Matrix.Rotation(roll, 3, d); s = R @ s; n = R @ n
        c = base + d * L * .42; lm = c + s * W * .5 + n * W * .16; rm = c - s * W * .5 + n * W * .16
        t = base + d * L - up * L * .14
        i = len(V); V.extend([tuple(x) for x in (base, lm, rm, t)])
        F.extend([(i, i + 3, i + 1), (i, i + 2, i + 3)])
    def mata(cx, cy, rx, ry, h, N, L, W, mat, nombre='mata', zb=ALTO + .01, sesgo=.9, nu=True, lobulos=.16, det=3):
        V, F = [], []
        ax, ay, az = max(.02, rx - L * .75), max(.02, ry - L * .75), max(.02, h - L * .8)
        a1, a2, a3 = rng.uniform(0, 6.3), rng.uniform(0, 6.3), rng.uniform(0, 6.3)
        for k in range(N):
            th = rng.uniform(0, 2 * pi); ph = (rng.random() ** sesgo) * (pi / 2 * .96)
            lob = 1 + lobulos * (sin(2 * th + a1) * .7 + sin(3 * th + a2) * .6 + sin(5 * th + a3) * .4) * cos(ph) ** .5
            f = rng.uniform(.8, 1.0) * lob
            p = Vector((cx + ax * cos(ph) * cos(th) * f, cy + ay * cos(ph) * sin(th) * f, zb + az * sin(ph) * f * (1 + .1 * lob)))
            nrm = unit((cos(ph) * cos(th) / ax, cos(ph) * sin(th) / ay, sin(ph) / az * .9))
            d = unit(nrm + Vector((rng.uniform(-.35, .35), rng.uniform(-.35, .35), rng.uniform(-.1, .4))))
            hojas(V, F, p, d, L * rng.uniform(.8, 1.2), W * rng.uniform(.85, 1.15), rng.uniform(-.6, .6))
        o = K.pieza(V, F, mat, nombre=nombre, suave=70, detalle=det)
        K.follaje(o, (cx, cy, zb + h * .25), .8)
        if nu: K.esfera(1, (cx, cy, zb), nucleo, seg=7, ani=3, z0=0, esc=(rx * .8, ry * .8, h * .78), nombre='nucleo', suave=80, uv=.15)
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
        K.pieza(V, F, mat, nombre=nombre, suave=70, detalle=0)
        if centro: K.pieza(V2, F2, centro, nombre=nombre + '_c', suave=70, detalle=0)

    # laurel alto al centro (llega a 1,20 m)
    mata(.05, .12, .62, .56, .63, 130, .30, .17, hv2, nombre='laurel', sesgo=.8, lobulos=.12, det=1)
    # arbustos de hoja chica en las cuatro esquinas
    for (x, y, rx, ry, h) in ((-.68, -.66, .36, .34, .40), (.70, -.64, .34, .34, .33), (-.66, .70, .36, .34, .46), (.68, .70, .34, .34, .38)):
        mata(x, y, rx, ry, h, 55, .17, .10, hv3, nombre='arbusto', det=0)
    # geranios al frente y a los costados
    for (x, y, rx, ry, h, fm) in ((-.40, -.80, .30, .17, .24, flr_rosa), (.38, -.80, .30, .17, .22, flr_roja), (-.82, .02, .17, .30, .26, flr_roja), (.84, .0, .17, .30, .24, flr_rosa)):
        mata(x, y, rx, ry, h, 30, .17, .11, hv1, nombre='geranio', det=0)
        flores(x, y, rx * 1.02, ry * 1.02, h * 1.0, 11, .065, fm, nombre='geranio_fl')
    # margaritas entre el laurel y el fondo
    mata(-.12, .82, .45, .15, .30, 26, .14, .08, hv1, nombre='margarita', det=0)
    flores(-.12, .82, .46, .16, .30, 11, .07, flr_blanca, centro=flr_cen, nombre='margarita_fl')

    K.vista('frente', (.0, -3.6, 1.6), (0, 0, .6), 32)
    K.vista('muro', (1.4, -1.9, .65), (.8, -1.2, .35), 30)
    K.vista('flores', (-.9, -1.9, 1.0), (-.4, -.8, .6), 32)
    K.vista('esquina', (2.2, 1.9, 1.5), (.7, .7, .6), 36)
