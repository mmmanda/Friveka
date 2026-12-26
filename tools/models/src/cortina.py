# Barral de madera con dos paños recogidos a los costados (pliegues reales), cuelga de la pared (+Y).
from kit import *
from math import exp

ZB = 2.270   # eje del barral
YB = -.020   # eje del barral en Y (pared en y=+.08)
PAN = 1.0    # centro libre

def modelo(K):
    K.jaula = .022
    mad = K.madera(0x9a6a3c, eje='X', brillo=.5)
    met = K.metal('cromo')
    tela = K.tela(0xe6e1d6, trama=420, tinte=1, arrugas=.35)
    amar = K.tela(0xd9d2c0, trama=300, tinte=1, arrugas=.1)

    K.cano([(-.850, YB, ZB), (.850, YB, ZB)], .0125, mad, seg=8, nombre='barral', uv=.6)
    rem = K.esfera(.030, (.862, YB, ZB), mad, seg=8, ani=4, esc=(1.25, 1, 1), nombre='remate', uv=.5); K.espejo(rem)
    for x in (.80, 0):
        pl = K.cil(.026, .008, (x, .076, ZB), met, eje='Y', seg=8, nombre='placa', detalle=1, uv=.4)
        br = K.cano(curvar([(x, .075, ZB), (x, .028, ZB), (x, YB, ZB - .018)], .02, 3), .0075, met, seg=6, nombre='brazo', detalle=1, uv=.4)
        if x: K.espejo(pl); K.espejo(br)

    zt = ZB + .004; H = zt - .002
    def pano(u, v):
        x0, x1 = PAN / 2 + .015, .84
        zz = zt - H * v
        cinta = 1 - .38 * exp(-((v - .55) / .19) ** 2)       # alzapaño: el paño se junta a ~1,2 m
        amp = (.066 - .014 * (1 - cinta) / .38 + .010 * v)
        fase = 2 * pi * 3 * u + .35 * sin(v * 3.0)
        pr = (.5 - .5 * cos(fase))
        y = -.078 + amp * (pr ** .85)
        ancho = (x1 - x0) * cinta
        x = x1 - ancho * (1 - u)
        z = zz + .010 * sin(fase + 1) * v * v * v
        return (x, y, z)
    VB = (0, .28, .55, .78, 1)
    baja = K.superficie(lambda u, t: pano(u, VB[round(t * 4)]), 18, 4, tela, e=.003, nombre='pano', uv=1.0, suave=80)
    alta = K.superficie(pano, 120, 60, tela, e=.003, nombre='pano_alta')
    K.version_alta(baja, alta); K.espejo(baja)

    K.vista('barral', (.0, -.8, 2.35), (.4, 0, 2.2), 38)
    K.vista('pliegues', (1.1, -.8, 1.3), (.7, 0, 1.2), 35)
    K.vista('remate', (1.3, -.5, 2.35), (.85, 0, 2.23), 30)
