# Tobogán de jardín de infantes: plataforma amarilla con baranda roja, escalerita, tobogán celeste de bordes altos que cae suave hacia +X y túnel bajo la plataforma.
from kit import *

ZP = .95                # altura de la plataforma
XP0, XP1 = -1.25, .45   # plataforma en x
YP = .62                # media profundidad de la plataforma
XT = -.40               # eje del túnel (corre a lo largo de Y)

def arco_tunel(r, z0, n, rin):
    """perfil U invertido (x,z): pared recta de z0, media circunferencia de radio r, espesor r-rin"""
    ext = [(-r, 0), (-r, z0)] + [(r * cos(pi - pi * k / n), z0 + r * sin(pi - pi * k / n)) for k in range(1, n)] + [(r, z0), (r, 0)]
    inn = [(rin, 0), (rin, z0)] + [(rin * cos(pi * k / n), z0 + rin * sin(pi * k / n)) for k in range(1, n)] + [(-rin, z0), (-rin, 0)]
    return ext + inn

def modelo(K):
    am = K.plastico(0xf2c230, brillo=.5)
    ro = K.plastico(0xe63946, brillo=.5)
    az = K.plastico(0x4aa3df, brillo=.6)
    ve = K.plastico(0x5fb84a, brillo=.5)
    # plataforma de bordes muy redondeados
    K.caja((XP1 - XP0, 2 * YP, .10), ((XP0 + XP1) / 2, 0, ZP - .10), am, r=.04, n=1, base=True, nombre='plataforma', uv=.5)
    # patas
    for x in (XP0 + .08, XP1 - .08):
        for y in (-YP + .08, YP - .08):
            K.cil(.06, ZP - .10, (x, y, 0), am, eje='Z', seg=6, b=0, nombre='pata', uv=.5)
    # túnel bajo la plataforma (a lo largo de Y, ±1.6)
    K.extruir(arco_tunel(.50, .30, 6, .44), 3.2, en=(XT, -1.6, 0), mat=ve, eje='Y', r=0, nombre='tunel', uv=.5)
    for y in (-1.6, 1.6 - .07):
        K.extruir(arco_tunel(.53, .30, 6, .44), .07, en=(XT, y, 0), mat=am, eje='Y', r=0, nombre='aro', detalle=0, uv=.5)
    for y in (-.8, 0, .8):
        K.extruir(arco_tunel(.525, .30, 8, .44), .05, en=(XT, y, 0), mat=am, eje='Y', r=0, nombre='faja', detalle=0, uv=.5)
    # baranda roja en los dos lados largos: parantes, pasamanos y barrotes
    for sy in (-1, 1):
        y = sy * (YP - .05)
        for x in (XP0 + .05, (XP0 + XP1) / 2, XP1 - .05):
            K.cil(.04, .56, (x, y, ZP), ro, eje='Z', seg=6, b=0, nombre='parante', detalle=1, uv=.5)
            K.esfera(.05, (x, y, ZP + .575), ro, seg=10, ani=5, nombre='bola', detalle=0)
        K.cil(.035, XP1 - XP0 - .1, (XP0 + .05, y, ZP + .55), ro, eje='X', seg=6, b=0, nombre='pasamanos', detalle=1, uv=.5)
        K.cil(.025, XP1 - XP0 - .1, (XP0 + .05, y, ZP + .22), ro, eje='X', seg=6, b=0, nombre='riel', detalle=0, uv=.5)
        for i in range(1, 6):
            x = XP0 + .05 + (XP1 - XP0 - .1) * i / 6
            K.cil(.018, .38, (x, y, ZP + .22), ro, eje='Z', seg=6, b=0, nombre='barrote', detalle=0, uv=.4)
    # escalerita del lado -X
    Lx0, Lx1 = XP0 - 1.05, XP0 + .05
    for sy in (-1, 1):
        K.cano([(Lx0, sy * .36, .04), (Lx1, sy * .36, ZP)], .035, ro, seg=8, nombre='larguero', uv=.5)
    n = 5
    for i in range(1, n + 1):
        t = i / (n + 1); K.cil(.04, .64, (Lx0 + (Lx1 - Lx0) * t, -.32, ZP * t - .02), am, eje='Y', seg=6, b=0, nombre='escalon', detalle=1, uv=.5)
    # tobogán celeste: canal de bordes altos que cae suave hacia +X
    xs = [XP1 - .02 + (2.3 - XP1 + .02) * k / 14 for k in range(15)]
    def zc(x):
        t = (x - XP1) / (2.3 - XP1); t = max(0, min(1, t)); s = t * t * (3 - 2 * t)
        return ZP + .02 - (ZP - .16) * (.55 * t + .45 * s)
    aros = []
    for x in xs:
        dz = (zc(x + .01) - zc(x - .01)) / .02; th = atan2(-dz, 1); sn, cs = sin(th), cos(th)
        ring = []
        for y, v in [(-.40, .16), (-.40, .04), (-.36, .0), (.36, .0), (.40, .04), (.40, .16), (.35, .16), (.35, .05), (.33, .035), (-.33, .035), (-.35, .05), (-.35, .16)]:
            ring.append((x + v * sn, y, zc(x) + v * cs))
        aros.append(ring)
    K.loft(aros, az, cerrado=True, tapas=True, nombre='tobogan', uv=.5)
    # tope de llegada y base amarilla del canal
    K.caja((.10, .86, .10), (2.3 - .05, 0, 0), am, r=.03, n=1, base=True, nombre='tope', detalle=1, uv=.5)
    # tornillos en la plataforma, ranuras antideslizantes en escalones y remates del tope (solo cerca)
    for x in (XP0 + .12, XP1 - .12):
        for y in (-YP + .12, YP - .12):
            K.cil(.02, .008, (x, y, ZP + .002), ro, eje='Z', seg=8, b=0, nombre='tornillo', detalle=0)
    K.vista('frente', (0, -5.5, 2.2), (0, 0, .8), 42)
    K.vista('lado', (6.0, -1.0, 1.6), (.2, 0, .7), 42)
    K.vista('escalera', (-3.5, -2.0, 1.5), (-1.3, 0, .6), 42)
