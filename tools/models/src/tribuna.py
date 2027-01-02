# Módulo de tribuna de 2 m, 6 filas que suben hacia +Y: estructura galvanizada, tablones de asiento con tinte, pisos de chapa y laterales planos en x=±1.
from kit import *
from PIL import Image, ImageDraw, ImageFont
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def F(s): return ImageFont.truetype(FB, s)

def numero(n):
    W, H = 128, 128; im = Image.new('RGB', (W, H), (240, 240, 236)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W - 1, H - 1), outline=(43, 58, 90), width=8); d.text((W // 2, H // 2), str(n), font=F(88), fill=(43, 58, 90), anchor='mm'); return im

def modelo(K):
    gal = K.metal('galvanizado'); galv2 = K.metal('galvanizado', eje='Y')
    tin = K.pintura(0xeeeeee, brillo=.35, tinte=1, desgaste=.5)
    negro = K.plastico(0x1c1e22)
    P = 1.1; Y0 = -3.3; DZ = .33; Z0 = .30
    zf = lambda i: Z0 + DZ * i
    yc = lambda i: Y0 + P * (i + .5)
    # laterales planos en x=±1 con perfil escalonado
    pol = [(Y0, 0), (-Y0, 0), (-Y0, zf(5))]
    for i in (5, 4, 3, 2, 1, 0):
        pol.append((Y0 + P * i, zf(i)))
        if i: pol.append((Y0 + P * i, zf(i - 1)))
    pol.append((Y0, 0))
    K.extruir(pol, 2.0, en=(-1.0, 0, 0), mat=gal, eje='X', r=0, nombre='cuerpo', uv=.5)
    s0 = K.caja((1.92, .30, .045), (0, yc(0) + .20, zf(0) + .35), tin, r=0, base=True, nombre='asiento', uv=.6)
    K.copias(s0, [((0, P * i, DZ * i), 0) for i in range(1, 6)])
    p0 = K.caja((.05, .05, .35), (-.90, yc(0) + .20, zf(0)), gal, r=0, base=True, nombre='soporte', detalle=1, uv=.4)
    K.copias(p0, [((x + .90, P * i, DZ * i), 0) for i in range(6) for x in (-.90, 0, .90) if (i, x) != (0, -.90)])
    # contrahuellas de chapa y nervaduras antideslizantes
    n0 = K.caja((1.7, .02, .008), (0, yc(0) - .35, zf(0)), gal, r=0, nombre='nervadura', detalle=0, uv=.4)
    K.copias(n0, [((0, .085 * j + P * i, DZ * i), 0) for i in range(6) for j in range(8) if (i, j) != (0, 0)])
    # baranda trasera y frontal
    ZT = zf(5)
    for x in (-.96, -.32, .32, .96): K.caja((.05, .05, .80), (x, Y0 + P * 6 - .06, ZT), gal, r=0, base=True, nombre='posteb', detalle=1, uv=.4)
    for z in (ZT + .38, ZT + .75): K.caja((1.96, .04, .04), (0, Y0 + P * 6 - .06, z - .04), gal, r=0, base=True, nombre='rielb', detalle=1, uv=.4)
    for x in (-.96, -.32, .32, .96): K.caja((.05, .05, .90), (x, Y0 + .06, zf(0)), gal, r=0, base=True, nombre='postef', detalle=1, uv=.4)
    K.caja((1.96, .04, .04), (0, Y0 + .06, zf(0) + .86), gal, r=0, base=True, nombre='rielf', detalle=1, uv=.4)
    K.caja((1.96, .04, .04), (0, Y0 + .06, zf(0) + .45), gal, r=0, base=True, nombre='rielf2', detalle=0, uv=.4)
    # numeración de filas en el lateral
    for i in range(6):
        K.cartel(numero(i + 1), .16, .16, (-.9795 if False else -.979, yc(i) - .30, zf(i) + .18), rot=(0, 0, 90), rug=.5, nombre='num', detalle=1, uv=2)
    K.solo_relieve(*[K.caja((.01, .03, zf(5) * .9), (sx * 1.0, Y0 + P * k, zf(5) * .45), gal, r=0, nombre='costura') for sx in (-1, 1) for k in range(1, 6)])
    K.vista('filas', (1.8, -4.6, 1.6), (0, -2.4, .9), 48)
    K.vista('asientos', (.6, 1.0, 2.6), (0, 1.5, 1.6), 50)
    K.vista('lado', (5.5, 0, 2.5), (0, 0, 1.4), 52)
