# Aro de básquet de patio: columna acolchada en la base (y=+0.9), brazo hacia el frente (-Y), tablero blanco 2,0×1,1 con recuadro, aro naranja a z=3,05 y red.
from kit import *
from PIL import Image, ImageDraw

def tablero():
    W, H = 512, 282; im = Image.new('RGB', (W, H), (245, 245, 243)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W - 1, H - 1), outline=(200, 40, 40), width=10)
    x0, x1, y0, y1 = 180, 332, 129, 244; d.rectangle((x0, y0, x1, y1), outline=(200, 40, 40), width=8); return im

def modelo(K):
    acero = K.pintura(0x4a5058, brillo=.45, desgaste=.5)
    galv = K.metal('galvanizado')
    foam = K.pintura(0xc8252b, brillo=.35, desgaste=.3)
    blanco = K.pintura(0xf2f2ef, brillo=.5, desgaste=.3)
    naranja = K.pintura(0xf26a1c, brillo=.5, desgaste=.2)
    red = K.tela(0xf0f0ec, trama=200, arrugas=.1)
    CY = .90; BY = -.27; ZR = 3.05
    # base con placa y bulones, columna de acero, forro acolchado
    K.caja((.40, .40, .03), (0, CY, 0), acero, r=0, base=True, nombre='placa', uv=.5)
    for sx in (-1, 1):
        for sy in (-1, 1): K.cil(.018, .02, (sx * .15, CY + sy * .15, .03), galv, seg=6, b=0, nombre='bulon', detalle=0)
    K.cil(.07, 3.60, (0, CY, .03), acero, seg=14, b=0, nombre='columna', uv=.6)
    K.cil(.135, 1.70, (0, CY, .06), foam, seg=20, b=.004, nombre='forro', uv=.7)
    K.cil(.14, .03, (0, CY, 1.76), K.pintura(0x2a2d32, brillo=.4), seg=14, b=0, nombre='tapaforro', detalle=1)
    K.cil(.08, .06, (0, CY, 3.60), acero, seg=10, b=0, nombre='remate', detalle=1)
    # brazo horizontal + tirante diagonal hasta el tablero
    ZA = 3.40
    K.caja((.10, CY - BY + .0, .10), (0, (CY + BY + .03) / 2, ZA - .05), acero, r=0, nombre='brazo', uv=.5)
    K.cano([(0, CY - .08, 2.80), (0, (CY + BY) / 2 + .05, ZA - .05)], .030, acero, seg=6, nombre='tirante', uv=.5)
    K.caja((.16, .06, .22), (0, CY - .05, ZA - .16), acero, r=0, nombre='abraz', detalle=1, uv=.4)
    # tablero: panel trasero + frente con dibujo + marco
    K.caja((2.0, .05, 1.1), (0, BY, 2.90), blanco, r=.01, n=2, base=True, nombre='tablero', uv=.5)
    K.cartel(tablero(), 1.96, 1.06, (0, BY - .0265, 3.45), luz=.0, rug=.5, nombre='dibujo', uv=1.0)
    for sx in (-1, 1): K.caja((.05, .07, 1.1), (sx * .975, BY, 2.90), acero, r=0, base=True, nombre='marcolat', detalle=1, uv=.4)
    K.caja((2.0, .07, .05), (0, BY, 2.90), acero, r=0, base=True, nombre='marcoinf', detalle=1, uv=.4)
    K.caja((2.0, .07, .05), (0, BY, 3.95), acero, r=0, base=True, nombre='marcosup', detalle=1, uv=.4)
    # costillas traseras del tablero, bulones y escuadras de la placa
    for x in (-.6, -.2, .2, .6): K.caja((.05, .05, .95), (x, BY + .05, 2.95), acero, r=0, base=True, nombre='costilla', detalle=1, uv=.4)
    K.caja((1.9, .05, .05), (0, BY + .05, 3.45), acero, r=0, base=True, nombre='costillah', detalle=1, uv=.4)
    for sx in (-1, 1):
        for sy in (-1, 1): K.extruir([(0, 0), (.10, 0), (0, .30)], .02, en=(sx * .07 - (.02 if sx > 0 else 0), CY + sy * .0, .03), mat=acero, eje='X' if False else 'X', r=0, nombre='escuadra', detalle=1, uv=.4) if sy == 1 else None
    # aro (tubo circular) y soporte
    R = .225; RY = BY - .03 - .15 - R
    pts = [(R * cos(2 * pi * k / 28), RY + R * sin(2 * pi * k / 28), ZR) for k in range(28)]
    K.cano(pts, .011, naranja, seg=8, cerrado=True, nombre='aro', uv=.5)
    K.caja((.14, .15, .02), (0, BY - .03 - .075, ZR - .005), naranja, r=0, nombre='soporte', uv=.4)
    K.caja((.10, .03, .08), (0, BY - .03 - .01, ZR - .05), naranja, r=0, nombre='soporte2', detalle=1, uv=.4)
    # red: hilos entre aro y aro inferior + dos anillos
    for k in range(20):
        a = 2 * pi * k / 20; b = 2 * pi * (k + 1) / 20
        p1 = (R * cos(a), RY + R * sin(a), ZR - .005); p2 = (.11 * cos(b), RY + .11 * sin(b), ZR - .42)
        K.cano([p1, ((p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2, (p1[2] + p2[2]) / 2), p2], .004, red, seg=3, tapas=False, nombre='hilo', detalle=1)
    for z, rr in ((ZR - .10, .185), (ZR - .20, .16), (ZR - .30, .135)):
        K.cano([(rr * cos(2 * pi * k / 12), RY + rr * sin(2 * pi * k / 12), z) for k in range(12)], .004, red, seg=3, cerrado=True, nombre='anillored', detalle=1)
    K.vista('tablero', (1.3, -2.2, 3.2), (0, -.4, 3.3), 42)
    K.vista('aro', (.5, -1.9, 2.9), (0, -.8, 2.9), 40)
    K.vista('columna', (1.6, 2.4, 1.6), (0, .9, 1.5), 45)
