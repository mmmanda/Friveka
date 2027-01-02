# Estantería de empaque: bolsas de papel madera, cajitas de hamburguesa, vasos, tapas y servilletas sobre mesada a z=.95 con estante alto.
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

def etiqueta(t, col, fondo=(245, 240, 228)):
    W, H = 256, 128; im = Image.new("RGB", (W, H), fondo); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 30), fill=col); d.text((W // 2, 80), t, font=F(38), fill=col, anchor="mm"); return im

def modelo(K):
    acero = K.metal("acero", eje="X"); cromo = K.metal("cromo"); negro = K.plastico(0x1c1e22)
    kraft = K.pintura(0xb98a55, brillo=.8, desgaste=.1); kraft2 = K.pintura(0xa87a48, brillo=.8)
    blanco = K.pintura(0xf2efe8, brillo=.6); rojo = K.pintura(0xc8252b, brillo=.5)
    vaso = K.pintura(0xf6f3ec, brillo=.5); tapa = K.plastico(0xe8e8e4, brillo=.5)
    serv = K.pintura(0xf8f8f4, brillo=.9)
    mueble(K, acero, cromo, negro)
    # estante alto: 4 postes traseros y 2 estantes
    for sx in (-1, 1):
        for y in (.17, .38): K.caja((.03, .03, .55), (sx * .475, y, .95), cromo, r=0, base=True, nombre="poste", uv=.4)
    for z in (1.12, 1.33): K.caja((.98, .24, .02), (0, .275, z), acero, r=0, base=True, nombre="estante", uv=.5)
    K.caja((.98, .02, .08), (0, .39, 1.40), acero, r=0, nombre="tope", detalle=1, uv=.4)
    # --- mesada: pilas de bolsas kraft (izq) ---
    for i, x in enumerate((-.38, -.24)):
        K.caja((.12, .07, .25), (x, -.10, .95), kraft, r=.004, n=1, base=True, nombre="bolsa", uv=.6)
        K.caja((.10, .005, .12), (x, -.138, 1.02), kraft2, r=0, nombre="pliegue", detalle=0) if False else None
    K.cartel(etiqueta("BOLSAS", (120, 70, 30)), .09, .045, (-.38, -.136, 1.12), rug=.7, nombre="etq", detalle=1, uv=2)
    K.cartel(etiqueta("BOLSAS", (120, 70, 30)), .09, .045, (-.24, -.136, 1.12), rug=.7, nombre="etq", detalle=1, uv=2)
    K.caja((.12, .07, .16), (-.10, -.10, .95), kraft, r=0, base=True, nombre="bolsa2", detalle=1, uv=.6)
    # cajitas de hamburguesa (pila de 3) y cajas grandes
    cb = K.caja((.15, .15, .075), (.10, -.12, .95), blanco, r=.004, n=1, base=True, nombre="cajita", detalle=1, uv=.6)
    K.copias(cb, [((0, 0, .08), 0), ((0, 0, .16), 0)])
    K.caja((.15, .15, .02), (.10, -.12, 1.19), rojo, r=0, nombre="tapacaja", detalle=0) if False else None
    K.cartel(etiqueta("BURGER", (200, 37, 43)), .10, .05, (.10, -.196, 1.0), rug=.6, nombre="etq2", detalle=1, uv=2)
    # vasos en torres + tapas
    t0 = K.cil(.04, .22, (.30, -.12, .95), vaso, seg=12, b=0, nombre="vasos", uv=.5)
    K.copias(t0, [((.10, 0, 0), 0), ((.05, -.09, 0), 0)])
    K.cil(.042, .012, (.30, -.12, 1.17), rojo, seg=14, b=0, nombre="aro", detalle=0)
    p0 = K.cil(.045, .07, (.33, .05, .95), tapa, seg=14, b=0, nombre="tapas", detalle=1, uv=.5)
    K.copias(p0, [((.10, 0, 0), 0)])
    # servilletero
    K.caja((.14, .10, .13), (.40, .07, .95), cromo, r=0, base=True, nombre="servilletero", detalle=1, uv=.4)
    K.caja((.12, .02, .06), (.40, .04, 1.08), serv, r=0, nombre="servilletas", detalle=0)
    # --- estante 1: cajas de cartón de cajitas + rollos de bolsas ---
    for i, x in enumerate((-.34, -.08)):
        K.caja((.24, .20, .20), (x, .275, 1.14), kraft, r=0, base=True, nombre="carton", detalle=1, uv=.6)
    K.cartel(etiqueta("CAJITAS", (120, 70, 30)), .12, .06, (-.34, .174, 1.22), rug=.7, nombre="etq3", detalle=1, uv=2)
    K.cartel(etiqueta("TAPAS", (60, 100, 150)), .12, .06, (-.08, .174, 1.22), rug=.7, nombre="etq4", detalle=1, uv=2)
    b0 = K.cil(.03, .16, (.22, .275, 1.14), kraft2, seg=12, b=0, nombre="rollo", detalle=1, uv=.5)
    K.copias(b0, [((.07, 0, 0), 0), ((.14, 0, 0), 0), ((.035, 0, .16), 0)] if False else [((.07, 0, 0), 0), ((.14, 0, 0), 0)])
    # --- estante 2: mangas de vasos y servilletas ---
    s0 = K.cil(.04, .15, (-.36, .275, 1.34), vaso, seg=12, b=0, nombre="manga", detalle=1, uv=.5)
    K.copias(s0, [((.10, 0, 0), 0), ((.20, 0, 0), 0)])
    for x in (.12, .34): K.caja((.18, .16, .13), (x, .275, 1.34), blanco, r=0, base=True, nombre="cajaserv", detalle=1, uv=.6)
    for x in (.12, .34): K.cartel(etiqueta("SERVILLETAS", (90, 90, 90)), .13, .06, (x, .194, 1.39), rug=.6, nombre="etq5", rot=(0, 0, 0), detalle=1, uv=2)
    for x in (-.38, -.24): K.caja((.12, .075, .02), (x, -.10, 1.16), kraft2, r=0, nombre="dobladillo", detalle=0)
    K.vista("mesada", (.4, -.9, 1.5), (0, 0, 1.05), 45)
    K.vista("estante", (.5, -.4, 1.6), (0, .28, 1.25), 45)
    K.vista("atras", (-.9, 1.0, 1.4), (0, .2, 1.1), 45)
