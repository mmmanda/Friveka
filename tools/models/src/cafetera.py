# Cafetera espresso de dos grupos con portafiltros, vaporizadores, manómetros, tazas arriba y molinillo con tolva, sobre mueble con tapa de madera.
from kit import *
from PIL import Image, ImageDraw, ImageFont
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def F(s): return ImageFont.truetype(FB, s)

def mueble(K, acero, cromo, negro, puertas=2, alto=.83):
    for sx in (-1, 1):
        for sy in (-1, 1):
            K.cil(.03, .12, (sx * .45, sy * .34, 0), cromo, seg=10, b=0, nombre="pata", uv=.4)
            K.cil(.045, .02, (sx * .45, sy * .34, 0), negro, seg=10, b=0, nombre="zapata", detalle=1)
    K.caja((.98, .74, .72), (0, 0, .12), acero, r=.012, n=1, base=True, nombre="armario", uv=.5)
    K.caja((1.0, .78, .08), (0, .01, .84), acero, r=.012, n=1, base=True, nombre="tapa", uv=.5)
    w = .94 / puertas
    for i in range(puertas):
        x = -.47 + w * (i + .5)
        K.caja((w - .02, .02, .60), (x, -.375, .18), acero, r=0, base=True, nombre="puerta", uv=.5)
        K.caja((.02, .03, .14), (x + (w / 2 - .06) * (1 if i % 2 == 0 else -1) * -1, -.385, .50), cromo, r=0, nombre="tirador", detalle=0)

def modelo(K):
    acero = K.metal("acero", eje="X"); cromo = K.metal("cromo"); negro = K.plastico(0x1c1e22)
    mad = K.madera(0x8a5a30, eje="X", brillo=.4); taza = K.pintura(0xf2f2ef, brillo=.6); cafe = K.pintura(0x4a2a18, brillo=.3)
    rojo = K.pintura(0xa8161c, brillo=.5)
    mueble(K, acero, cromo, negro)
    K.caja((1.0, .78, .03), (0, .01, .92), mad, r=0, base=True, nombre="tapamad", uv=.5)
    # máquina
    K.caja((.62, .40, .34), (-.14, .12, .95), rojo, r=.03, n=2, base=True, nombre="cuerpo", uv=.5)
    K.caja((.64, .42, .05), (-.14, .12, 1.29), cromo, r=.01, n=1, base=True, nombre="cubierta", uv=.5)
    K.caja((.60, .26, .02), (-.14, .12, 1.34), cromo, r=.006, n=1, base=True, nombre="calientatazas", detalle=1, uv=.4)
    K.caja((.60, .02, .26), (-.14, -.075, 1.00), acero, r=.006, n=1, base=True, nombre="frente", uv=.5)
    for x in (-.28, .0):
        K.cil(.05, .03, (x, -.11, 1.10), cromo, eje="Y", seg=16, b=.004, nombre="grupo", detalle=1)
        K.cil(.045, .03, (x, -.14, 1.10), negro, eje="Y", seg=16, b=.004, nombre="portafiltro", detalle=1)
        K.cano([(x, -.16, 1.10), (x, -.28, 1.10), (x, -.34, 1.12)], .012, negro, seg=8, nombre="mango", detalle=0)
        K.cil(.03, .05, (x, -.12, .95), cromo, seg=8, b=0, nombre="pico", detalle=0) if False else None
        K.cil(.04, .05, (x, -.16, .96 + .0), taza, seg=12, b=.003, nombre="tazapiso", detalle=0)
    for x in (-.40, .12):
        K.cano([(x, -.075, 1.18), (x, -.20, 1.16), (x, -.22, 1.02)], .010, cromo, seg=8, nombre="vapor", detalle=1)
    for x in (-.14,):
        K.cil(.035, .015, (x, -.09, 1.20), negro, eje="Y", seg=16, b=.003, nombre="manometro", detalle=1)
    for x in (-.30, -.14, .02): K.cil(.04, .05, (x, .12, 1.36), taza, seg=12, b=.003, nombre="taza", detalle=0)
    # molinillo
    K.caja((.16, .20, .34), (.38, .12, .95), negro, r=.02, n=1, base=True, nombre="molino", uv=.5)
    K.cil(.09, .18, (.38, .12, 1.29), cafe, seg=14, b=.004, nombre="tolva", uv=.5)
    K.cil(.095, .02, (.38, .12, 1.47), negro, seg=14, b=.004, nombre="tapatolva", detalle=0)
    K.cil(.03, .08, (.38, .01, 1.02), cromo, eje="Y", seg=14, b=.004, nombre="bocamol", detalle=1)
    K.solo_relieve(*[K.caja((.012, .002, .20), (-.14 + x, -.076, 1.00), negro, r=0, nombre="junta") for x in (-.20, .20)])
    K.solo_relieve(*[K.caja((.18, .002, .012), (.38, .019, 1.12 + i * .03), acero, r=0, nombre="ranura") for i in range(3)])
    K.vista("maquina", (.6, -1.0, 1.5), (-.14, 0, 1.2), 42)
    K.vista("frente", (-.4, -1.1, 1.0), (0, 0, .95), 45)
    K.vista("atras", (-.9, 1.0, 1.5), (0, .2, 1.2), 45)
