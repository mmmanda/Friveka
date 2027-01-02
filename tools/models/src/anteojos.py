# Anteojos de armazón negro, marco redondo alrededor de los ojos sin taparlos, con puente y patillas. Origen = centro de la bola.
from kit import *
RS = .738                                   # radio de la superficie del armazón (bola .70 + holgura)
CX, CZ, R = .225, .225, .205

def sobre_bola(x, z, off=0):
    y2 = (RS + off) ** 2 - x * x - z * z
    return (x, -sqrt(max(y2, 0)), z)

def modelo(K):
    negro = K.pintura(0x0c0d10, brillo=.55, desgaste=.1)
    for s in (-1, 1):
        pts = [sobre_bola(s * CX + R * cos(2 * pi * k / 16), CZ + R * sin(2 * pi * k / 16)) for k in range(16)]
        K.cano(pts, .019, negro, seg=5, cerrado=True, nombre='aro', uv=.5)
        # patilla: del borde exterior hacia atrás, acompañando la esfera
        xo = s * (CX + R)
        pat = [sobre_bola(xo, CZ + .0), sobre_bola(xo, CZ + .0, 0)]
        pat = [(xo, -.50 + .0, CZ), (xo + s * .005, -.32, CZ + .0), (xo + s * .0, -.12, CZ + .0)]
        K.cano(pat, .017, negro, seg=6, nombre='patilla', detalle=1, uv=.5)
    # puente entre aros
    K.cano([sobre_bola(-CX + R, CZ + .02), sobre_bola(0, CZ + .05), sobre_bola(CX - R, CZ + .02)], .017, negro, seg=6, nombre='puente', detalle=1, uv=.5)
    # bisagras y almohadillas del puente (solo cerca)
    for s in (-1, 1):
        xo = s * (CX + R)
        K.caja((.035, .05, .04), (xo + s * .01, -.52, CZ), negro, r=.005, n=1, nombre='bisagra', detalle=0, uv=.3)
        px, pz = s * (CX - R + .02), CZ - .02
        K.esfera(.014, sobre_bola(px, pz, -.012), negro, seg=8, ani=4, nombre='almohadilla', detalle=0)
    K.vista('frente', (0, -2.0, .4), (0, -.6, .2), 38)
    K.vista('lado', (1.8, -.6, .3), (0, -.5, .2), 38)
    K.vista('arriba', (0, -1.2, 1.3), (0, -.4, .2), 38)
