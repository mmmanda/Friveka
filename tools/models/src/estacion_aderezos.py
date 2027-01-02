# Mesada refrigerada con cubetas gastronorm (lechuga, tomate, cebolla, pepino, queso) y mamaderas de mayonesa, mostaza y kétchup.
from kit import *
from PIL import Image, ImageDraw, ImageFont
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def F(s): return ImageFont.truetype(FB, s)

def mueble(K, acero, cromo, negro, puertas=2, alto=.83):
    for sx in (-1, 1):
        for sy in (-1, 1):
            K.cil(.03, .12, (sx * .45, sy * .34, 0), cromo, seg=10, b=0, nombre="pata", uv=.4)
            K.cil(.045, .02, (sx * .45, sy * .34, 0), negro, seg=10, b=0, nombre="zapata", detalle=1)
    K.caja((.98, .74, .72), (0, 0, .12), acero, r=.012, n=2, base=True, nombre="armario", uv=.5)
    K.caja((1.0, .76, .11), (0, 0, .84), acero, r=.012, n=1, base=True, nombre="tapa", uv=.5)
    w = .94 / puertas
    for i in range(puertas):
        x = -.47 + w * (i + .5)
        K.caja((w - .02, .02, .60), (x, -.375, .18), acero, r=0, base=True, nombre="puerta", uv=.5)
        K.caja((.02, .03, .14), (x + (w / 2 - .06) * (1 if i % 2 == 0 else -1) * -1, -.385, .50), cromo, r=0, nombre="tirador", detalle=0)

def modelo(K):
    acero = K.metal("acero", eje="X"); cromo = K.metal("cromo"); negro = K.plastico(0x1c1e22)
    mueble(K, acero, cromo, negro)
    # cubeta a cubeta: borde de acero, contenido coloreado
    cont = [(0x6fae3c, "lech"), (0xd93a2a, "tom"), (0xeee6cc, "ceb"), (0x9bc24a, "pep"), (0xf2b630, "que")]
    for i, (col, n) in enumerate(cont):
        x = -.40 + i * .20
        K.caja((.19, .40, .02), (x, -.08, .95), cromo, r=0, nombre="borde", detalle=1, uv=.4)
        K.caja((.16, .36, .014), (x, -.08, .96), negro, r=0, nombre="hueco", detalle=1, uv=.4)
        m = K.pintura(col, brillo=.5)
        K.esfera(1, (x, -.08, .962), m, seg=16, ani=3, esc=(.075, .16, .05), z0=0, nombre=n, detalle=1, uv=.7)
    t0 = K.cil(.032, .008, (-.20, -.14, 1.010), K.pintura(0xd93a2a, brillo=.5), seg=14, b=.002, nombre="rodaja", detalle=0)
    K.copias(t0, [((0, .06, 0), 0), ((0, .12, 0), 0), ((0, .18, 0), 0)])
    # tapa trasera con porciones y mamaderas
    K.caja((1.0, .04, .20), (0, .37, .95), acero, r=0, base=True, nombre="salpic", uv=.5) if False else None
    K.caja((.96, .22, .03), (0, .27, .95), acero, r=.006, n=1, base=True, nombre="estante", uv=.5)
    for i, col in enumerate((0xf4e7a6, 0xe0b020, 0xc8252b)):
        m = K.plastico(col, brillo=.5); x = -.20 + i * .20
        K.cil(.036, .14, (x, .27, .98), m, seg=16, b=.006, nombre="mamadera", detalle=1, uv=.5)
        K.cil(.012, .05, (x, .27, 1.12), m, seg=10, b=0, nombre="piquito", detalle=1)
    K.caja((.96, .04, .05), (0, .385, 1.0), cromo, r=0, nombre="guardapolvo", detalle=0, uv=.4)
    K.vista("cubetas", (.4, -.9, 1.5), (0, -.05, .95), 42)
    K.vista("frente", (-.5, -1.1, 1.0), (0, 0, .9), 45)
    K.vista("atras", (-.9, 1.0, 1.5), (0, .2, 1.0), 45)
