# Dispenser de gaseosas: torre con 6 picos y botones luminosos, rejilla de goteo, hielo y torres de vasos sobre mueble de acero.
from kit import *
from PIL import Image, ImageDraw, ImageFont
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def F(s): return ImageFont.truetype(FB, s)

def mueble(K, acero, cromo, negro, puertas=2, alto=.83):
    for sx in (-1, 1):
        for sy in (-1, 1):
            K.cil(.03, .12, (sx * .45, sy * .34, 0), cromo, seg=12, b=.004, nombre="pata", uv=.4)
            K.cil(.045, .02, (sx * .45, sy * .34, 0), negro, seg=12, b=.004, nombre="zapata", detalle=1)
    K.caja((.98, .74, .72), (0, 0, .12), acero, r=.012, n=2, base=True, nombre="armario", uv=.5)
    K.caja((1.0, .76, .11), (0, 0, .84), acero, r=.012, n=2, base=True, nombre="tapa", uv=.5)
    w = .94 / puertas
    for i in range(puertas):
        x = -.47 + w * (i + .5)
        K.caja((w - .02, .02, .60), (x, -.375, .18), acero, r=0, base=True, nombre="puerta", uv=.5)
        K.caja((.02, .03, .14), (x + (w / 2 - .06) * (1 if i % 2 == 0 else -1) * -1, -.385, .50), cromo, r=0, nombre="tirador", detalle=0)

def modelo(K):
    acero = K.metal("acero", eje="X"); cromo = K.metal("cromo"); negro = K.plastico(0x1c1e22)
    vaso = K.pintura(0xf2f2ef, brillo=.5); rojo = K.pintura(0xc8252b, brillo=.4)
    mueble(K, acero, cromo, negro)
    # torre trasera
    K.caja((.60, .24, .66), (-.12, .26, .95), acero, r=.012, n=2, base=True, nombre="torre", uv=.5)
    K.caja((.60, .02, .14), (-.12, .13, 1.40), negro, r=0, nombre="frentepicos", uv=.4)
    K.caja((.62, .26, .05), (-.12, .26, 1.61), negro, r=.008, n=2, base=True, nombre="cabeza", uv=.4)
    cols = [0xd7282f, 0xf0a020, 0x3aa84a, 0x7a3f9a, 0x2a7fd0, 0x8a5a2a]
    nom = ["COLA", "NARA", "LIMA", "UVA", "SODA", "ROOT"]
    for i in range(6):
        x = -.12 - .25 + i * .10
        K.cil(.018, .07, (x, .085, 1.30), cromo, eje="Y", seg=14, b=.004, nombre="pico", detalle=1)
        c = K.luz(cols[i], 2)
        K.caja((.05, .01, .05), (x, .118, 1.50), c, r=0, nombre="boton", detalle=1)
    K.caja((.62, .26, .012), (-.12, .055, .95), cromo, r=0, nombre="reja", uv=.4) if False else None
    K.caja((.62, .22, .014), (-.12, -.03, .955), negro, r=0, nombre="rejilla", uv=.4)
    K.caja((.60, .20, .02), (-.12, -.03, .95), cromo, r=0, nombre="goteo", detalle=1, uv=.4)
    # dispensador de hielo
    K.caja((.24, .20, .30), (.34, .26, .95), acero, r=.01, n=2, base=True, nombre="hielo", uv=.5)
    K.caja((.14, .02, .12), (.34, .15, 1.10), negro, r=0, nombre="bocahielo", detalle=1)
    K.caja((.08, .04, .03), (.34, .14, 1.04), rojo, r=0, nombre="palhielo", detalle=0)
    # torres de vasos
    for x, h in ((.36, .24), (.36 + .0, .0)):
        pass
    K.cil(.05, .26, (-.42, -.18, .95), vaso, seg=16, b=.004, nombre="vasos", detalle=1, uv=.5)
    K.cil(.05, .20, (-.30, -.18, .95), vaso, seg=16, b=.004, nombre="vasos2", detalle=1, uv=.5)
    for z in (.10, .18): K.cil(.052, .008, (-.42, -.18, .95 + z), rojo, seg=16, b=0, nombre="anillo", detalle=0)
    K.solo_relieve(*[K.caja((.54, .02, .002), (-.12, -.08 + i * .05, .969), cromo, r=0, nombre="ranura") for i in range(3)])
    K.solo_relieve(*[K.caja((.40, .002, .012), (-.12, .139, 1.02 + i * .05), negro, r=0, nombre="rendija") for i in range(4)])
    K.solo_relieve(*[K.caja((.012, .002, .50), (-.12 + sx * .29, .139, 1.14), negro, r=0, nombre="junta") for sx in (-1, 1)])
    K.solo_relieve(*[K.caja((.012, .002, .56), (-.12 + sx * .20, -.386, .45), acero, r=0, nombre="junta2") for sx in (-1, 1)])
    K.vista("picos", (.5, -.9, 1.6), (-.12, .1, 1.35), 42)
    K.vista("frente", (-.5, -1.1, 1.0), (0, 0, .9), 45)
    K.vista("atras", (-.9, 1.0, 1.5), (0, .2, 1.2), 45)
