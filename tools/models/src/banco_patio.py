# Banco de patio sin respaldo: 3 tablones de madera clara atornillados sobre dos caballetes de hormigón premoldeado en arco.
from kit import *

W, D, H = 2.4, .5, .5
TE = .040           # espesor de tablón
TW, GAP = .150, .025
XS = .82            # posición de los apoyos
AP = .075           # espesor de cada apoyo (X)

def perfil_apoyo():
    """perfil (y,z) del caballete: patas anchas, arco inferior, travesaño superior, cantos suaves"""
    zt = H - TE
    arco = [(-.105 + .21 * i / 14, .05 + .20 * sin(pi * i / 14) ** .8) for i in range(15)]
    izq_sup = [(-.235, zt - .012), (-.226, zt - .004), (-.214, zt)]
    der_sup = [(.214, zt), (.226, zt - .004), (.235, zt - .012)]
    pts = [(-.225, 0), (-.105, 0), (-.105, .05)] + arco[1:-1] + [(.105, .05), (.105, 0), (.225, 0), (.232, .012)]
    pts += [(.232, .12), (.236, .30)] + der_sup + izq_sup[::-1][::-1]
    pts += [(-.236, .30), (-.232, .12), (-.232, .012)]
    return pts

def modelo(K):
    mad = K.madera(0xc9a06a, eje='X', brillo=.36, veta=1.3)
    hor = K.piedra('hormigon')
    acero = K.metal('galvanizado')

    # ---- caballetes de hormigón (perfil Y-Z extruido en X) ----
    zt = H - TE
    sup = [(-.105, 0), (-.105, .05)]
    arco = [(-.105 + .21 * i / 16, .05 + .205 * sin(pi * i / 16) ** .7) for i in range(1, 16)]
    pts = [(-.232, .006), (-.225, 0)] + sup + arco + [(.105, .05), (.105, 0), (.225, 0), (.232, .006),
           (.236, .28), (.232, zt - .012), (.222, zt - .003), (.21, zt), (-.21, zt), (-.222, zt - .003), (-.232, zt - .012), (-.236, .28)]
    ap = K.extruir(pts, AP, en=(XS - AP / 2, 0, 0), mat=hor, eje='X', r=.010, n=2, nombre='apoyo', uv=1.0)
    K.espejo(ap)

    # ---- tablones ----
    for i, y in enumerate((-(TW + GAP), 0, TW + GAP)):
        t = K.caja((W, TW, TE), (0, y, H - TE / 2), mad, r=.0045, n=2, nombre='tablon%d' % i, uv=1.0)
    # ---- tornillos (solo relieve): 2 por tablón y por apoyo ----
    tor = []
    for y in (-(TW + GAP), 0, TW + GAP):
        for dy in (-.04, .04):
            c = K.cil(.0065, .003, (XS - .0, y + dy, H), acero, seg=10, nombre='tornillo', detalle=0)
            tor.append(c)
    K.solo_relieve(*tor)
    K.vista('perfil', (.0, -2.0, .5), (0, 0, .25), 32)
    K.vista('apoyo', (1.5, -.9, .55), (.82, 0, .22), 32)
    K.vista('arriba', (.3, -.9, 1.1), (.4, 0, .45), 35)
