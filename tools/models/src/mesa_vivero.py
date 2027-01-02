# Mesada de vivero: tablones gastados con borde, patas con tirantes cruzados y estante inferior de listones.
from kit import *

def modelo(K):
    mad = K.madera(0x7a5a3a, eje='X', veta=1.3, brillo=.55, listones=0)
    madc = K.madera(0x6a4d31, eje='Y', brillo=.55)
    mads = K.madera(0x8a6a45, eje='X', veta=1.2, brillo=.55)
    L, D = 3.6, 1.2
    ZT = .76
    # tablero: 5 tablones a lo largo de X con borde redondeado
    ancho = (D - 4 * .02) / 5
    t0 = K.caja((L, ancho, .04), (0, -D / 2 + ancho / 2, ZT), mad, r=0, base=True, nombre='tablon', uv=.6)
    K.copias(t0, [((0, (ancho + .02) * i, 0), 0) for i in range(1, 5)])
    # travesaños bajo el tablero (de lado a lado) y largueros
    for x in (-1.6, -.8, 0, .8, 1.6):
        K.caja((.08, D - .12, .06), (x, 0, ZT - .06), madc, r=0, base=True, nombre='travesano', detalle=0, uv=.5)
    for sy in (-1, 1):
        K.caja((L - .16, .07, .10), (0, sy * .50, ZT - .10), madc, r=0, base=True, nombre='larguero', uv=.5)
    # patas
    for sx in (-1, 1):
        for sy in (-1, 1):
            K.caja((.08, .08, ZT - .10), (sx * 1.66, sy * .50, 0), madc, r=0, base=True, nombre='pata', uv=.5)
    # tirantes: travesaño bajo en cada extremo, riostras cruzadas en X y en Y
    for sx in (-1, 1):
        x = sx * 1.66
        K.caja((.06, D - .22, .06), (x, 0, .16), madc, r=0, base=True, nombre='tirante', uv=.5)
        K.cano([(x, -.50, .20), (x, .50, .60)], .022, madc, seg=4, nombre='riostra', detalle=0, uv=.5)
        K.cano([(x, .50, .20), (x, -.50, .60)], .022, madc, seg=4, nombre='riostra', detalle=0, uv=.5)
    for sy in (-1, 1):
        K.cano([(-1.66, sy * .50, .22), (1.66, sy * .50, .22)], .028, madc, seg=4, nombre='riel_estante', detalle=1, uv=.5)
        K.caja((L - .32, .05, .05), (0, sy * .50, .62), madc, r=0, base=True, nombre='tirante_alto', detalle=0, uv=.5)
    # estante inferior: listones a lo largo de X
    n = 7; sep = (D - .24) / (n - 1)
    l0 = K.caja((L - .26, .08, .03), (0, -(D - .24) / 2, .22), mads, r=0, base=True, nombre='liston', detalle=1, uv=.5)
    K.copias(l0, [((0, sep * i, 0), 0) for i in range(1, n)])
    # tacos de apoyo bajo la mesada (pies)
    for sx in (-1, 1):
        for sy in (-1, 1):
            K.caja((.10, .10, .015), (sx * 1.66, sy * .50, 0), madc, r=0, base=True, nombre='taco', detalle=0, uv=.4)
    # clavos en cada tablón sobre los travesaños (solo cerca)
    for x in (-1.6, 0, 1.6):
        for i in range(5):
            K.cil(.009, .004, (x, -D / 2 + ancho / 2 + (ancho + .02) * i, ZT + .04), mads, eje='Z', seg=5, b=0, nombre='clavo', detalle=0)
    # cantoneras de pata en el estante (refuerzos) y remates de travesaño
    for sx in (-1, 1):
        for sy in (-1, 1):
            K.caja((.10, .10, .04), (sx * 1.66, sy * .50, .20), madc, r=.006, n=1, base=True, nombre='abrazadera', detalle=0, uv=.4)
    K.vista('frente', (0, -4.6, 1.6), (0, 0, .4), 42)
    K.vista('extremo', (4.2, -1.4, 1.3), (1.6, 0, .4), 42)
    K.vista('abajo', (-1.6, -2.4, .3), (.5, 0, .3), 45)
