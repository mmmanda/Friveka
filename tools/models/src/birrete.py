# Birrete de graduación: casquete negro, tablero cuadrado con canto y botón, borla dorada colgando. Origen = centro de la bola.
from kit import *
ZB = .52

def modelo(K):
    negro = K.tela(0x17181c, trama=200, arrugas=.15)
    oro = K.metal('dorado')
    K.torno([(.37, ZB), (.375, ZB + .10), (.345, ZB + .20), (.30, ZB + .255), (.0, ZB + .26)], (0, 0, 0), negro, seg=24, nombre='casquete', uv=.5)
    K.caja((.92, .92, .03), (0, 0, ZB + .255), negro, r=0, base=True, nombre='tablero', uv=.5)
    K.torno([(.33, ZB + .20), (.335, ZB + .21), (.335, ZB + .235), (.33, ZB + .245)], (0, 0, 0), negro, seg=28, nombre='pliegue', detalle=0, uv=.5)
    K.esfera(.03, (0, 0, ZB + .285), negro, seg=8, ani=4, esc=(1, 1, .8), nombre='boton', uv=.5)
    # cordón y borla dorada
    K.cano([(0, 0, ZB + .30), (.20, 0, ZB + .292), (.40, 0, ZB + .28), (.41, 0, ZB + .25), (.41, 0, ZB + .15)], .012, oro, seg=4, nombre='cordon', detalle=1, uv=.4)
    K.cil(.03, .07, (.41, 0, ZB + .08), oro, seg=8, r2=.05, b=0, nombre='borla', uv=.4)
    K.cil(.05, .09, (.41, 0, ZB - .005), oro, seg=8, r2=.025, b=0, nombre='flecos', detalle=1, uv=.4)
    # hebras de la borla (solo cerca)
    for k in range(8):
        ang = 2 * pi * k / 8
        K.cil(.005, .05, (.41 + .022 * cos(ang), .022 * sin(ang), ZB - .005), oro, seg=4, b=0, nombre='hebra', detalle=0, uv=.3)
    K.vista('frente', (0, -2.2, 1.3), (0, 0, .75), 40)
    K.vista('lado', (2.2, 0, 1.0), (0, 0, .75), 40)
    K.vista('arriba', (0, -1.0, 2.2), (0, -.1, .8), 40)
