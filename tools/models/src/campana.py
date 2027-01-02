# Campana extractora industrial de acero colgada: filtros en ángulo, luces, borde doblado y ducto de salida arriba.
from kit import *
from PIL import Image, ImageDraw, ImageFont
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def F(s): return ImageFont.truetype(FB, s)

def mueble(K, acero, cromo, negro, puertas=2, alto=.83):
    for sx in (-1, 1):
        for sy in (-1, 1):
            K.cil(.03, .12, (sx * .45, sy * .34, 0), cromo, seg=8, b=0, nombre="pata", uv=.4)
            K.cil(.045, .02, (sx * .45, sy * .34, 0), negro, seg=8, b=0, nombre="zapata", detalle=1)
    K.caja((.98, .74, .72), (0, 0, .12), acero, r=0, base=True, nombre="armario", uv=.5)
    K.caja((1.0, .76, .11), (0, 0, .84), acero, r=0, base=True, nombre="tapa", uv=.5)
    w = .94 / puertas
    for i in range(puertas):
        x = -.47 + w * (i + .5)
        K.caja((w - .02, .02, .60), (x, -.375, .18), acero, r=0, base=True, nombre="puerta", uv=.5)
        K.caja((.02, .03, .14), (x + (w / 2 - .06) * (1 if i % 2 == 0 else -1) * -1, -.385, .50), cromo, r=0, nombre="tirador", detalle=0)

def modelo(K):
    acero = K.metal("acero", eje="X"); cromo = K.metal("cromo"); negro = K.plastico(0x1c1e22)
    luzc = K.luz(0xfff0c8, 3)
    # cuerpo trapezoidal (perfil en X-Z, extruido en Y), elevado .02 para que los filtros cuelguen debajo
    K.extruir([(-1.0, .02), (1.0, .02), (1.0, .08), (.42, .44), (.42, .47), (-.42, .47), (-.42, .44), (-1.0, .08)], 1.0, en=(0, -.5, 0), mat=acero, eje="Y", r=0, nombre="cuerpo", uv=.5)
    K.caja((2.0, .05, .07), (0, -.475, 0), acero, r=.008, n=1, base=True, nombre="borde", uv=.5)
    K.caja((2.0, .05, .07), (0, .475, 0), acero, r=.008, n=1, base=True, nombre="bordet", detalle=0, uv=.5)
    K.caja((.70, .70, .13), (0, 0, .47), acero, r=.012, n=1, base=True, nombre="ducto", uv=.5)
    K.caja((.78, .78, .02), (0, 0, .47), acero, r=.006, n=1, base=True, nombre="brida", detalle=1, uv=.5)
    for i in range(4):
        x = -.75 + i * .5
        K.caja((.44, .40, .012), (x, .0, .008), negro, r=0, base=True, nombre="filtro", detalle=1, uv=.4)
        for sx in (-1, 1): K.caja((.02, .40, .02), (x + sx * .22, 0, 0), cromo, r=0, base=True, nombre="marco", detalle=1, uv=.4)
        for j in range(3): K.caja((.40, .02, .008), (x, -.12 + j * .12, 0), cromo, r=0, base=True, nombre="lama", detalle=0, uv=.4)
    for x in (-.6, 0, .6):
        K.cil(.07, .02, (x, -.40, 0), luzc, seg=10, b=0, nombre="luz", detalle=0)
    K.solo_relieve(*[K.caja((.012, .012, .002), (-.96 + i * .12, -.44, .073), cromo, r=0, nombre="remache") for i in range(17)])
    K.vista("abajo", (.6, -1.4, -.2), (0, 0, .1), 45) if False else K.vista("frente", (1.2, -1.6, .5), (0, 0, .2), 45)
    K.vista("arriba", (1.4, -1.4, 1.2), (0, 0, .3), 45)
    K.vista("abajo", (.8, -1.5, -.7), (0, 0, .1), 45)
