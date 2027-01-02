# Moño de tela con pliegues y nudo, con tinte, pegado al frente de la bola (centro en y≈-0.68, z=-0.266). Origen = centro de la bola.
from kit import *
CY, CZ = -.68, -.266

def modelo(K):
    tela = K.tela(0xd5321f, trama=220, arrugas=.35, tinte=1)
    def ala(s):
        aros = []
        for i in range(6):
            t = i / 5; x = s * (.045 + .185 * t)
            h = .045 + .095 * sin(pi * min(1, t * .95 + .05) ** .6) ** .7 if t < .97 else .10
            h = .045 + .123 * (t ** .55) * (1 - .25 * t ** 3)
            th = .05 + .05 * sin(pi * t) ** .8                      # espesor (y)
            ring = []
            for k in range(8):
                a = 2 * pi * k / 8
                ring.append((x, CY + th * cos(a) * (1 + .12 * sin(5 * a)), CZ + h * sin(a)))
            aros.append(ring)
        return aros
    K.espejo(K.loft(ala(1), tela, cerrado=True, tapas=True, nombre='ala', uv=.5))
    K.esfera(.058, (0, CY - .005, CZ), tela, seg=8, ani=4, esc=(1, 1.2, 1.15), nombre='nudo', detalle=1, uv=.5)
    # colas colgantes
    for s in (-1, 1):
        K.caja((.075, .035, .135), (s * .05, CY - .01, -.389), tela, r=0, base=True, rot=(0, -s * 14, 0), nombre='cola', detalle=1, uv=.5)
    # pliegues finos sobre las alas y hebra del nudo (solo cerca)
    K.caja((.05, .006, .05), (0, CY - .066, CZ), tela, r=.004, n=1, nombre='hebra', detalle=0, uv=.3)
    K.vista('frente', (0, -1.8, -.2), (0, -.68, -.26), 38)
    K.vista('lado', (1.6, -.7, -.25), (0, -.68, -.26), 38)
    K.vista('arriba', (0, -1.3, .5), (0, -.68, -.26), 38)
