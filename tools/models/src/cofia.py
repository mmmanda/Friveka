# Cofia de enfermería: blanca almidonada, pliegue frontal y cruz roja. Origen = centro de la bola.
from kit import *
from math import exp
ZB = .55; RX, RY, H = .31, .285, .34

def modelo(K):
    bl = K.tela(0xf8f7f2, trama=200, arrugas=.3)
    ro = K.pintura(0xc8202a, brillo=.4)
    def cuerpo(u, v):
        a = 2 * pi * u; ph = v * pi / 2
        f = 1 + .035 * exp(-((a - 1.5 * pi) / .42) ** 2) * cos(ph) ** 2      # pliegue abultado al frente (-Y)
        return (RX * f * cos(ph) ** .8 * cos(a), RY * f * cos(ph) ** .8 * sin(a), ZB + H * sin(ph) ** .8)
    K.superficie(cuerpo, 24, 9, bl, nombre='cuerpo', uv=.5)
    K.torno([(.290, ZB), (.298, ZB + .015), (.298, ZB + .07), (.285, ZB + .075), (.275, ZB + .03)], (0, 0, 0), bl, seg=24, nombre='banda', detalle=0, uv=.5)
    # cruz roja al frente
    K.caja((.09, .02, .03), (0, -.283, ZB + .115), ro, r=0, nombre='cruz', uv=.3)
    K.caja((.03, .02, .09), (0, -.283, ZB + .115), ro, r=0, nombre='cruz', uv=.3)
    # pliegue frontal marcado
    K.cano([(-.14, -.245, ZB + .16), (0, -.262, ZB + .17), (.14, -.245, ZB + .16)], .013, bl, seg=5, nombre='pliegue', detalle=0, uv=.4)
    K.vista('frente', (0, -2.2, 1.3), (0, 0, .75), 40)
    K.vista('lado', (2.2, 0, 1.0), (0, 0, .75), 40)
    K.vista('arriba', (0, -1.0, 2.2), (0, -.1, .8), 40)
