# Panera y tostadora: bandejas con panes de hamburguesa con sésamo y pan de lomito, tostadora de cinta y pinzas.
from kit import *
from PIL import Image, ImageDraw, ImageFont
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def F(s): return ImageFont.truetype(FB, s)

def mueble(K, acero, cromo, negro, puertas=2, alto=.83):
    for sx in (-1, 1):
        for sy in (-1, 1):
            K.cil(.03, .12, (sx * .45, sy * .34, 0), cromo, seg=12, b=.004, nombre="pata", uv=.4)
            K.cil(.045, .02, (sx * .45, sy * .34, 0), negro, seg=12, b=.004, nombre="zapata", detalle=1)
    K.caja((.98, .74, .72), (0, 0, .12), acero, r=.012, n=1, base=True, nombre="armario", uv=.5)
    K.caja((1.0, .76, .11), (0, 0, .84), acero, r=.012, n=1, base=True, nombre="tapa", uv=.5)
    w = .94 / puertas
    for i in range(puertas):
        x = -.47 + w * (i + .5)
        K.caja((w - .02, .02, .60), (x, -.375, .18), acero, r=0, base=True, nombre="puerta", uv=.5)
        K.caja((.02, .03, .14), (x + (w / 2 - .06) * (1 if i % 2 == 0 else -1) * -1, -.385, .50), cromo, r=0, nombre="tirador", detalle=0)

def modelo(K):
    acero = K.metal("acero", eje="X"); cromo = K.metal("cromo"); negro = K.plastico(0x1c1e22)
    pan = K.pintura(0xd9a04a, brillo=.6, desgaste=.15); ses = K.pintura(0xf4e3b0, brillo=.5)
    mueble(K, acero, cromo, negro)
    # dos bandejas con panes
    for i, x in enumerate((-.30, .02)):
        K.caja((.30, .42, .02), (x, -.12, .95), cromo, r=0, nombre="bandeja", uv=.4)
        for s in (-1, 1): K.caja((.015, .42, .05), (x + s * .15, -.12, .95), cromo, r=0, nombre="borde", detalle=1, uv=.4)
    p0 = K.esfera(1, (-.37, -.27, .97), pan, seg=12, ani=3, esc=(.065, .065, .04), z0=0, nombre="pan", detalle=1, uv=.6)
    K.copias(p0, [((dx, dy, 0), 0) for dx, dy in ((.14, 0), (0, .13), (.14, .13), (0, .26), (.14, .26))])
    l0 = K.esfera(1, (.02, -.28, .97), pan, seg=12, ani=3, esc=(.11, .042, .04), z0=0, nombre="lomito", detalle=1, uv=.6)
    K.copias(l0, [((0, .10, 0), 0), ((0, .20, 0), 0), ((0, .30, 0), 0)])
    K.solo_relieve(*[K.caja((.012, .008, .002), (-.37 + cx + .022 * a, -.27 + cy + .018 * b, (1.009 if (a, b) == (0, 0) else 1.003)), ses, r=0, nombre="sesamo") for cx in (0, .14) for cy in (0, .13, .26) for a, b in ((-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1))])
    # tostadora de cinta
    K.caja((.42, .44, .26), (.38, .02, .95), acero, r=.01, n=1, base=True, nombre="tostadora", uv=.5) if False else K.caja((.30, .44, .26), (.33, .05, .95), acero, r=.012, n=2, base=True, nombre="tostadora", uv=.5)
    K.caja((.30, .02, .14), (.33, -.18, 1.02), negro, r=0, nombre="entrada", detalle=1)
    K.caja((.28, .18, .02), (.33, -.29, 1.04), cromo, r=0, nombre="cinta", detalle=1, uv=.4)
    K.caja((.30, .20, .14), (.33, .06, 1.21), acero, r=0, base=True, nombre="salida", detalle=1, uv=.5)
    for x in (.24, .33, .42): K.cil(.018, .02, (x, -.19, 1.18), negro, eje="Y", seg=10, b=.003, nombre="perilla", detalle=0)
    K.cano([(.33, -.25, .98), (.33, -.33, 1.0)], .008, cromo, seg=5, nombre="pinza", detalle=0)
    # estante superior de panes + salpicadero
    K.caja((1.0, .04, .50), (0, .38, .95), acero, r=0, base=True, nombre="salpic", uv=.5)
    K.caja((.96, .16, .03), (0, .29, 1.22), cromo, r=0, nombre="estante", detalle=1, uv=.4)
    K.caja((.94, .12, .22), (0, .30, 1.25), pan, r=0, base=True, nombre="panesalto", detalle=1, uv=.6) if False else K.esfera(1, (-.30, .30, 1.25), pan, seg=10, ani=3, esc=(.15, .07, .06), z0=0, nombre="stockpan", detalle=1, uv=.6)
    K.solo_relieve(*[K.caja((.26, .008, .002), (.33, -.33 + i * .035, 1.052), negro, r=0, nombre="cintaraya") for i in range(4)])
    K.solo_relieve(*[K.caja((.22, .002, .008), (.33, -.2395, 1.24 + i * .03), negro, r=0, nombre="ventila") for i in range(3)])
    K.vista("panes", (.2, -.9, 1.5), (-.15, -.1, .98), 42)
    K.vista("frente", (.5, -1.1, 1.0), (.1, 0, .95), 45)
    K.vista("atras", (-.9, 1.0, 1.5), (0, .2, 1.1), 45)
