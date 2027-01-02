# Atril de promoción: marco de aluminio de esquinas redondeadas, panel blanco para la promo (cara en y=-0,05), columna y base pesada.
from kit import *

def modelo(K):
    alu = K.metal('aluminio', eje='X')
    alu2 = K.metal('aluminio', eje='Z')
    negro = K.pintura(0x2a2c30, brillo=.38, desgaste=.6)
    goma = K.goma(0x17181a)
    panel = K.liso(0xf6f6f4, rug=.5)
    cromo = K.metal('cromo')
    ZC, W, H = 1.5, 1.6, 1.4
    # marco (perfil de 7 cm de ancho, 10 cm de fondo) con cantos redondeados
    K.extruir(rrect(W, H, .10, 3, 0, 0), .10, en=(0, -.07, ZC), mat=alu, eje='Y', r=0, huecos=[rrect(1.46, 1.26, .05, 2, 0, 0)], nombre='marco', uv=.5)
    # panel liso (la promo se pega encima), cara en y=-0,05
    a, b = .725, .60
    K.pieza([(-a, -.05, ZC - b), (a, -.05, ZC - b), (a, -.05, ZC + b), (-a, -.05, ZC + b)], [(0, 1, 2, 3)], panel, nombre='panel', uvs=[[(-a, -b), (a, -b), (a, b), (-a, b)]], uv=.4)
    # respaldo del panel (chapa negra, solo por atrás)
    K.caja((1.48, .012, 1.28), (0, .035, ZC), negro, r=0, nombre='respaldo', detalle=1, uv=.4)
    # columna y escuadras
    K.caja((.12, .08, 1.62), (0, .075, .10), negro, r=.012, n=2, base=True, nombre='columna', uv=.5, detalle=2)
    for sx in (-1, 1): K.caja((.05, .09, .05), (sx * .20, .05, ZC - .55), negro, r=0, nombre='escuadra', detalle=0, uv=.4)
    K.caja((.5, .09, .04), (0, .05, ZC - .55), negro, r=0, nombre='viga', detalle=0, uv=.4)
    K.caja((.5, .09, .04), (0, .05, ZC + .55), negro, r=0, nombre='viga2', detalle=0, uv=.4)
    # base pesada redondeada con escalón y regatones
    K.extruir(rrect(.96, .50, .09, 3), .10, en=(0, 0, .02), mat=negro, r=0, nombre='base', uv=.5, detalle=2)
    K.extruir(rrect(.30, .20, .05, 3), .035, en=(0, .075, .12), mat=negro, r=0, nombre='cuello', detalle=0, uv=.4)
    pie = K.cil(.035, .02, (-.40, -.18, 0), goma, seg=8, b=0, nombre='pie', detalle=0, uv=.4)
    K.copias(pie, [((.80, 0, 0), 0), ((0, .36, 0), 0), ((.80, .36, 0), 0)])
    tor = [K.cil(.012, .005, (sx * .36, sy * .17, .12), cromo, seg=8, b=0, nombre='bulon') for sx in (-1, 1) for sy in (-1, 1)]; K.solo_relieve(*tor)
    tm = [K.cil(.008, .004, (sx * .68, ZC + sz * .62, -.02 + -.07 + .1 + 0), cromo, eje='Y', seg=6, b=0, nombre='tornillom') for sx in (-1, 1) for sz in (-1, 1)]; K.solo_relieve(*tm)
    K.vista('marco', (-1.3, -1.2, 2.3), (-.6, 0, 2.0), 35)
    K.vista('base', (1.0, -1.0, .6), (0, 0, .2), 40)
    K.vista('atras', (.9, 1.2, 1.4), (0, .05, 1.2), 40)
