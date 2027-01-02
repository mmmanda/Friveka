# Módulo de lockers de 1 m: 3 columnas × 2 puertas de chapa azul con rejillas, manijas, numeritos y zócalo. Frente a -Y.
from kit import *
from PIL import Image, ImageDraw, ImageFont
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def F(s): return ImageFont.truetype(FB, s)

def num(n):
    W, H = 128, 64; im = Image.new('RGB', (W, H), (236, 236, 228)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W - 1, H - 1), outline=(60, 60, 60), width=5); d.text((W // 2, H // 2), '%02d' % n, font=F(44), fill=(30, 30, 30), anchor='mm'); return im

def modelo(K):
    azul = K.pintura(0x4a6fa5, brillo=.5, desgaste=.5)
    azul2 = K.pintura(0x3d5d8e, brillo=.5, desgaste=.5)
    negro = K.plastico(0x1c1e22); cromo = K.metal('cromo'); acero = K.metal('acero', eje='X')
    # zócalo, cuerpo y techo inclinado
    K.caja((1.0, .46, .10), (0, .01, 0), negro, r=0, base=True, nombre='zocalo', uv=.4)
    K.caja((1.0, .46, 1.83), (0, .01, .10), azul2, r=0, base=True, nombre='cuerpo', uv=.5)
    K.extruir([(-.22, 1.93), (.24, 1.90), (.24, 2.0), (-.22, 2.0)], 1.0, en=(-.5, 0, 0), mat=azul2, eje='X', r=0, nombre='techo', uv=.5)
    # puertas (proto columna 0 fila inferior) y copias
    DW, DH = .325, .88
    d0 = K.caja((DW, .02, DH), (-.333, -.23, .13), azul, r=0, base=True, nombre='puerta', uv=.5)
    K.copias(d0, [((.333 * c, 0, .905 * f), 0) for c in range(3) for f in range(2) if (c, f) != (0, 0)])
    # rejillas (ranuras) en cada puerta: superior e inferior, como relieve
    sl = K.caja((.18, .006, .012), (-.333, -.2415, .13 + .74), negro, r=0, nombre='ranura', detalle=0)
    offs = [(.333 * c, 0, .905 * f + .03 * k) for c in range(3) for f in range(2) for k in range(3)] + [(.333 * c, 0, .905 * f + .03 * k - .66) for c in range(3) for f in range(2) for k in range(3)]
    K.copias(sl, [(o, 0) for o in offs if o != (0, 0, 0)])
    bi = K.caja((.012, .012, .10), (-.333 - .150, -.2405, .13 + .12), negro, r=0, nombre='bisagra', detalle=0)
    K.copias(bi, [((.333 * c, 0, .905 * f + .64 * q), 0) for c in range(3) for f in range(2) for q in (0, 1) if (c, f, q) != (0, 0, 0)])
    # manijas, cerraduras y números
    h0 = K.caja((.03, .012, .12), (-.333 + .10, -.246, .13 + .48), cromo, r=0, nombre='manija', detalle=1, uv=.3)
    K.copias(h0, [((.333 * c, 0, .905 * f), 0) for c in range(3) for f in range(2) if (c, f) != (0, 0)])
    l0 = K.cil(.014, .012, (-.333 + .10, -.238, .13 + .36), negro, eje='Y', seg=8, b=0, nombre='cerradura', detalle=0)
    K.copias(l0, [((.333 * c, 0, .905 * f), 0) for c in range(3) for f in range(2) if (c, f) != (0, 0)])
    n = 1
    for f in (1, 0):
        for c in range(3):
            K.cartel(num(n), .07, .035, (-.333 + .333 * c - .06, -.2405, .13 + .905 * f + .78), rug=.5, nombre='num', detalle=1, uv=2); n += 1
    # lados con etiquetas y patas
    for sx in (-1, 1): K.caja((.02, .40, .02), (sx * .49, 0, .10), negro, r=0, base=True, nombre='rebaje', detalle=0) if False else None
    K.vista('puertas', (.5, -1.2, 1.5), (0, 0, 1.3), 42)
    K.vista('detalle', (-.4, -.7, .9), (-.2, -.25, .7), 40)
    K.vista('lado', (1.8, -1.0, 1.5), (0, 0, 1.0), 45)
