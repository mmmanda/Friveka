# Mesa de trabajo de acero inoxidable para cocina profesional (2,0 x 0,8 x 0,9 m).
# Tapa de chapa plegada (canto frontal doblado hacia abajo, salpicadero trasero), bastidor interior,
# 4 patas de caño redondo con regatón regulable (vástago roscado, tuerca hexagonal, pie de goma),
# travesaños de caño y estante inferior de chapa con labios doblados.
from kit import *

def modelo(K):
    def inx(eje):
        E = {'X': (2, 160, 160), 'Y': (160, 2, 160), 'Z': (160, 160, 2)}[eje]; a = lin(0xd6d3cc)
        def f(N):
            cep = N.ruido(1, 3, .6, 0, N.coord(E)); man = N.ruido(6, 4, .6)
            col = N.mezcla(N.rango(man, .3, .75, 0, .16), a, mezcla(a, (0, 0, 0), .35)); col = N.mezcla(N.rango(cep, .3, .7, 0, .2), col, mezcla(a, (0, 0, 0), .3))
            return dict(color=col, rug=N.mat('ADD', N.rango(man, .3, .7, .36, .46), N.rango(cep, .3, .7, 0, .1), lim=True), metal=.82, relieve=cep, prof=.00015)
        return K.material('inox_c' + eje, f)
    inox = inx('X')
    inoxz = inx('Z')
    galv = K.metal('galvanizado', eje='Z')
    goma = K.goma(0x26272a)

    # ---------- tapa: perfil (y,z) extruido a lo largo de X ----------
    perfil = [(-.400, .782), (-.400, .822), (.400, .822), (.400, .800),
              (.396, .800), (.396, .818), (-.396, .818), (-.396, .782)]
    def redondear(P, idx, r):
        out = []
        for i, q in enumerate(P):
            if i not in idx: out.append(q); continue
            a, b = P[i - 1], P[(i + 1) % len(P)]; u = Vector((a[0] - q[0], a[1] - q[1])).normalized(); v = Vector((b[0] - q[0], b[1] - q[1])).normalized()
            p0 = (q[0] + u.x * r, q[1] + u.y * r); p2 = (q[0] + v.x * r, q[1] + v.y * r); p1 = (q[0] + (u.x + v.x) * r * .3, q[1] + (u.y + v.y) * r * .3)
            out += [p0, p1, p2]
        return out
    perfil = redondear(perfil, (0, 1, 2, 3), .003)
    K.extruir(perfil, 2.0, (-1.0, 0, 0), inox, eje='X', r=0, nombre='tapa', uv=1.0)
    sp = [(.392, .822), (.400, .822), (.400, .896), (.398, .900), (.392, .900)]
    sp = redondear(sp, (2, 3), .0025)
    K.extruir(sp, 2.0, (-1.0, 0, 0), inox, eje='X', r=0, nombre='salpicadero', uv=1.0)

    # ---------- bastidor interior (ángulos) ----------
    def L(pts, nom, eje='X', h=1.84, en=(-.92, 0, 0)):
        return K.extruir(pts, h, en, inox, eje=eje, r=0, nombre=nom, detalle=1)
    L([(-.376, .766), (-.350, .766), (-.350, .768), (-.374, .768), (-.374, .800), (-.376, .800)], 'riel_f')
    L([(.376, .766), (.350, .766), (.350, .768), (.374, .768), (.374, .800), (.376, .800)][::-1], 'riel_t')
    rs = L([(.894, .766), (.868, .766), (.868, .768), (.892, .768), (.892, .800), (.894, .800)][::-1], 'riel_l', eje='Y', h=.74, en=(0, -.37, 0))
    K.espejo(rs, 'X')

    # ---------- patas con regatón regulable (una + 3 copias) ----------
    X0, Y0 = .94, -.34
    K.cil(.021, .750, (X0, Y0, .066), inoxz, seg=10, b=0, nombre='pata')
    K.cil(.0075, .060, (X0, Y0, .012), galv, seg=6, b=0, nombre='varilla', detalle=0)
    K.cil(.013, .011, (X0, Y0, .048), galv, seg=6, b=0, nombre='tuerca', detalle=0)
    K.torno([(0, 0), (.028, 0), (.029, .006), (.013, .015)], (X0, Y0, 0), goma, seg=8, nombre='pie', detalle=0)
    pl = K.caja((.072, .072, .006), (X0, Y0, .812), inox, r=0, nombre='placa', detalle=0)
    # ---------- travesaños de caño ----------
    t1 = K.cil(.0125, 1.88, (-.94, Y0, .185), inox, eje='X', seg=6, b=0, nombre='trav_x', detalle=1)
    t2 = K.cil(.0125, .68, (X0, -.34, .185), inox, eje='Y', seg=6, b=0, nombre='trav_y', detalle=1)
    # ---------- estante inferior con labios doblados ----------
    e = .002
    est = [(-.360, .236), (-.358, .236), (-.358, .202), (.358, .202), (.358, .236), (.360, .236), (.360, .200), (-.360, .200)]
    est = redondear(est, (6, 7), .003)
    K.extruir(est, 1.83, (-.915, 0, 0), inox, eje='X', r=0, nombre='estante')

    # copias: patas (todas las piezas de la pata comparten textura)
    for o in list(K.P):
        if K.P[o]['o'].name.startswith(('pata', 'varilla', 'tuerca', 'pie', 'placa')):
            K.copias(K.P[o]['o'], [((-2 * X0, 0, 0), 0), ((0, -2 * Y0, 0), 0), ((-2 * X0, -2 * Y0, 0), 0)])
    K.copias(t1, [((0, .68, 0), 0)])
    K.copias(t2, [((-1.88, 0, 0), 0)])

    # ---------- remaches/tornillos del salpicadero (relieve horneado) ----------
    for x in (-.75, -.25, .25, .75):
        K.cil(.016, .006, (x, .386, .862), galv, eje='Y', seg=6, b=0, nombre='tornillo', detalle=1)

    K.vista('pie', (1.12, -.62, .16), (X0, Y0, .06), 32)
    K.vista('esquina', (1.2, -.75, .95), (.95, -.38, .8), 32)
    K.vista('salpicadero', (.5, -.5, 1.1), (.35, .39, .86), 32)
