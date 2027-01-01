# Carrito de supermercado: canasto de varillas, chasis de caño, manija y asiento plásticos teñidos, 4 ruedas giratorias. Frente angosto -Y.
from kit import *

def modelo(K):
    alam = K.metal('cromo'); alam2 = K.metal('galvanizado', eje='Z')
    tin = K.plastico(0xf2f2f2, brillo=.4, tinte=1)
    goma = K.goma(0x1a1b1d); negro = K.plastico(0x26282b)
    R0 = .0028
    def P(t, sx, s):
        x = sx * (.19 + .075 * t); yb = -.30 + .58 * s; yt = -.44 + .94 * s
        return (x, yb + (yt - yb) * t, .38 + .48 * t)
    def rod(a, b, m=alam, r=R0, det=3, n='varilla'): return K.cano([a, b], r, m, seg=3, tapas=False, nombre=n, detalle=det, uv=.3)
    # aros del canasto
    for t, rr in ((1, .006), (0, .0045)):
        pts = [P(t, 1, 0), P(t, 1, 1), P(t, -1, 1), P(t, -1, 0)]
        K.cano(curvar(pts + [pts[0], pts[1]], .03, 3)[3:-1] if False else curvar([P(t, 1, 0), P(t, 1, 1), P(t, -1, 1), P(t, -1, 0), P(t, 1, 0), P(t, 1, 1)], .03, 3), rr, alam, seg=4, tapas=False, nombre='aro') if False else None
        pts = curvar([P(t, 1, 0.5), P(t, 1, 1), P(t, -1, 1), P(t, -1, 0), P(t, 1, 0), P(t, 1, 0.5)], .03, 3)
        K.cano(pts, rr, alam, seg=4, tapas=False, nombre='aro', uv=.3, detalle=3 if t else 1)
    # paredes laterales
    for sx in (-1, 1):
        for s in (0, .2, .4, .6, .8, 1): rod(P(0, sx, s), P(1, sx, s), det=3 if s in (0, 1) else 1 if s in (.4,) else 0)
        for t in (.33, .66): rod(P(t, sx, 0), P(t, sx, 1), det=1 if t > .5 else 0)
    for s in (0, 1):
        for u in (-1, -.6, -.2, .2, .6, 1): rod(P(0, u, s) if False else (u * .19, P(0, 1, s)[1], .38), (u * .265, P(1, 1, s)[1], .86), det=3 if abs(u) == 1 else 1 if abs(u) == .2 else 0)
        for t in (.33, .66): rod(P(t, -1, s), P(t, 1, s), det=1 if t > .5 else 0)
    # piso
    for x in (-.17, -.11, -.055, 0, .055, .11, .17): rod((x, -.30, .38), (x, .28, .38), det=1 if x in (-.17, 0, .17) else 0)
    for y in (-.22, -.06, .10, .26): rod((-.19, y, .38), (.19, y, .38), n='piso', det=0)
    # chasis
    fr = curvar([(.2, -.36, .17), (.2, .30, .17), (-.2, .30, .17), (-.2, -.36, .17), (.2, -.36, .17), (.2, .30, .17)], .04, 3)
    K.cano(fr, .007, alam2, seg=3, tapas=False, nombre='chasis', uv=.3)
    for sx in (-1, 1):
        for y, yt in ((-.36, -.30), (.30, .28)):
            rod((sx * .2, y, .17), (sx * .19, yt, .38), alam2, .007, n='pata', det=3 if y > 0 else 1)
    # ruedas
    for sx in (-1, 1):
        for y in (-.36, .28):
            x = sx * .2
            K.cil(.016, .012, (x, y, .118), negro, seg=8, b=0, nombre='pivote', detalle=1)
            K.caja((.05, .05, .006), (x, y, .112), negro, r=0, nombre='plato', detalle=1)
            K.cil(.058, .026, (x - .013, y, .058), goma, eje='X', seg=6, b=0, nombre='rueda')
            for dx in (-.02, .02): K.caja((.005, .022, .075), (x + dx, y, .075), alam2, r=0, nombre='horquilla', detalle=1)
    # manija
    h = curvar([(-.25, .49, .85), (-.25, .55, .935), (.25, .55, .935), (.25, .49, .85)], .035, 4)
    K.cano(h, .0165, tin, seg=6, tapas=True, nombre='manija')
    for sx in (-1, 1): rod((sx * .25, .50, .86), (sx * .25, .5, .80), alam, .005, n='tallo', det=1)
    # asiento rebatible (plegado contra la pared trasera)
    K.caja((.38, .012, .17), (0, .40, .70), tin, r=.004, n=1, nombre='asiento', detalle=1)
    K.caja((.32, .014, .012), (0, .405, .60), alam, r=0, nombre='bisagra', detalle=0)
    K.caja((.10, .014, .03), (0, .406, .755), negro, r=.003, n=1, nombre='traba', detalle=0)
    for q in K.P.values(): q['o'].matrix_world = Matrix.Translation((0, -.06, 0)) @ q['o'].matrix_world
    K.vista('canasto', (1.0, -1.0, .9), (0, 0, .55), 40)
    K.vista('ruedas', (.5, -.7, .25), (.1, -.2, .1), 40)
    K.vista('manija', (.7, 1.0, 1.1), (0, .45, .8), 35)
