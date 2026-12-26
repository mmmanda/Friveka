# Mesa de trabajo de acero inoxidable para cocina profesional (2,0 x 0,8 x 0,9 m).
# Tapa de chapa plegada (canto frontal doblado hacia abajo, salpicadero trasero), bastidor interior,
# 4 patas de caño redondo con regatón regulable (vástago roscado, tuerca hexagonal, pie de goma),
# travesaños de caño y estante inferior de chapa con labios doblados.
from kit import *

def modelo(K):
    inox = K.metal('acero', eje='X')
    inoxz = K.metal('acero', eje='Z')
    galv = K.metal('galvanizado', eje='Z')
    goma = K.goma(0x26272a)

    # ---------- tapa: perfil (y,z) extruido a lo largo de X ----------
    perfil = [(-.400, .782), (-.400, .822), (.392, .822), (.392, .900), (.400, .900), (.400, .800),
              (.392, .800), (.392, .818), (-.396, .818), (-.396, .782)]
    def redondear(P, idx, r):
        out = []
        for i, q in enumerate(P):
            if i not in idx: out.append(q); continue
            a, b = P[i - 1], P[(i + 1) % len(P)]; u = Vector((a[0] - q[0], a[1] - q[1])).normalized(); v = Vector((b[0] - q[0], b[1] - q[1])).normalized()
            p0 = (q[0] + u.x * r, q[1] + u.y * r); p2 = (q[0] + v.x * r, q[1] + v.y * r); p1 = (q[0] + (u.x + v.x) * r * .3, q[1] + (u.y + v.y) * r * .3)
            out += [p0, p1, p2]
        return out
    perfil = redondear(perfil, (0, 1, 4, 5), .003)
    K.extruir(perfil, 2.0, (-1.0, 0, 0), inox, eje='X', r=0, nombre='tapa')

    # ---------- bastidor interior (ángulos) ----------
    rx = K.caja((1.838, .010, .034), (0, -.372, .799), inox, r=0, nombre='riel', detalle=0)
    K.copias(rx, [((0, .744, 0), 0)])

    # ---------- patas con regatón regulable (una + 3 copias) ----------
    X0, Y0 = .94, -.34
    K.cil(.021, .750, (X0, Y0, .066), inoxz, seg=10, b=0, nombre='pata')
    K.cil(.0075, .060, (X0, Y0, .012), galv, seg=8, b=0, nombre='varilla', detalle=0)
    K.cil(.013, .011, (X0, Y0, .048), galv, seg=6, b=0, nombre='tuerca', detalle=0)
    K.torno([(0, 0), (.028, 0), (.029, .006), (.013, .015), (0, .015)], (X0, Y0, 0), goma, seg=10, nombre='pie', detalle=1)
    pl = K.caja((.072, .072, .006), (X0, Y0, .812), inox, r=0, nombre='placa', detalle=1)
    # ---------- travesaños de caño ----------
    t1 = K.cil(.0125, 1.88, (-.94, Y0, .185), inox, eje='X', seg=8, b=0, nombre='trav_x', detalle=1)
    t2 = K.cil(.0125, .68, (X0, -.34, .185), inox, eje='Y', seg=8, b=0, nombre='trav_y', detalle=1)
    # ---------- estante inferior con labios doblados ----------
    e = .002
    est = [(-.360, .236), (-.358, .236), (-.358, .202), (.358, .202), (.358, .236), (.360, .236), (.360, .200), (-.360, .200)]
    K.extruir(est, 1.83, (-.915, 0, 0), inox, eje='X', r=0, nombre='estante')

    # copias: patas (todas las piezas de la pata comparten textura)
    for o in list(K.P):
        if K.P[o]['o'].name.startswith(('pata', 'varilla', 'tuerca', 'pie', 'placa')):
            K.copias(K.P[o]['o'], [((-2 * X0, 0, 0), 0), ((0, -2 * Y0, 0), 0), ((-2 * X0, -2 * Y0, 0), 0)])
    K.copias(t1, [((0, .68, 0), 0)])
    K.copias(t2, [((-1.88, 0, 0), 0)])

    # ---------- remaches/tornillos del salpicadero (relieve horneado) ----------
    for x in (-.85, -.45, -.05, .35, .75):
        r = K.cil(.007, .008, (x, .388, .86), galv, eje='Y', seg=8, b=0, nombre='tornillo', detalle=0)
        K.solo_relieve(r)

    K.vista('pie', (1.12, -.62, .16), (X0, Y0, .06), 32)
    K.vista('esquina', (1.2, -.75, .95), (.95, -.38, .8), 32)
    K.vista('salpicadero', (.5, -.5, 1.1), (.35, .39, .86), 32)
