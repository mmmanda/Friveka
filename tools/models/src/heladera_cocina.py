# Heladera vertical de acero de dos puertas con manijas embutidas, termómetro digital, rejilla superior y ruedas.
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
    acero = K.metal("acero", eje="Y"); cromo = K.metal("cromo"); negro = K.plastico(0x1c1e22)
    goma = K.goma(0x202225)
    for sx in (-1, 1):
        for sy in (-1, 1):
            K.cil(.04, .08, (sx * .42, sy * .30, 0), goma, seg=14, b=.004, nombre="rueda", uv=.4)
            K.cil(.012, .02, (sx * .42, sy * .30, .08), cromo, seg=8, b=0, nombre="eje", detalle=0)
    K.caja((.94, .74, .06), (0, 0, .08), negro, r=.006, n=1, base=True, nombre="zocalo", uv=.4)
    K.caja((1.0, .76, 1.77), (0, .02, .14), acero, r=.012, n=2, base=True, nombre="cuerpo", uv=.5)
    for i, x in enumerate((-.25, .25)):
        K.caja((.47, .02, 1.64), (x, -.375, .20), acero, r=.008, n=1, base=True, nombre="puerta", uv=.5)
        m = -1 if i == 0 else 1
        xm = x + m * -.19
        K.cil(.013, .50, (xm, -.400, .90), cromo, seg=12, b=.003, nombre="manija", uv=.4)
        for z in (.92, 1.36): K.caja((.02, .02, .02), (xm, -.387, z), cromo, r=0, nombre="soporte", detalle=0)
    K.caja((.22, .02, .09), (.25, -.385, 1.60), negro, r=.004, n=1, nombre="display", detalle=1, uv=.4)
    K.cartel(_term(), .18, .06, (.25, -.397, 1.60), rug=.3, luz=.6, nombre="digital", detalle=1, uv=2)
    K.caja((.012, .012, 1.62), (0, -.382, .20), negro, r=0, base=True, nombre="burlete", detalle=1, uv=.4)
    K.caja((.80, .012, .02), (0, -.385, .205), cromo, r=0, base=True, nombre="guardapie", detalle=0, uv=.4)
    K.caja((.80, .30, .04), (0, .22, 1.91), negro, r=0, nombre="rejilla", detalle=1, uv=.4)
    for i in range(4): K.caja((.80, .01, .03), (0, .08 + i * .09, 1.915), cromo, r=0, nombre="lama", detalle=0)
    K.solo_relieve(*[K.caja((.60, .002, .012), (0, .391, .30 + i * .04), negro, r=0, nombre="ventila") for i in range(6)])
    K.solo_relieve(K.caja((.006, .002, 1.60), (0, -.386, .95), negro, r=0, nombre="junta"))
    K.vista("frente", (.5, -1.4, 1.5), (0, 0, 1.1), 42)
    K.vista("arriba", (.6, -.9, 2.3), (0, .1, 1.8), 45)
    K.vista("lado", (1.6, -.3, 1.2), (0, 0, .9), 45)

def _term():
    im = Image.new("RGB", (160, 50), (10, 20, 14)); d = ImageDraw.Draw(im); d.text((80, 25), "4.0 C", font=F(34), fill=(120, 255, 150), anchor="mm"); return im
