# Cruz latina de madera oscura con cantos trabajados (perfil con puntas ensanchadas + moldura central) y placa metálica en la unión. Cuelga de la pared (+Y).
from kit import *

def modelo(K):
    mad = K.madera(0x5b3d22, eje='Z', brillo=.4)
    madx = K.madera(0x5b3d22, eje='X', brillo=.4)
    lat = K.metal('dorado')
    acero = K.metal('acero')
    W, A, H = .09, .09, 2.8            # semiancho del palo, semialto del brazo, alto total
    ZA = 2.05                           # eje del brazo horizontal
    L = 1.0                             # semiancho total
    F = .05                            # ensanche de las puntas
    # perfil en (x, z): palo + brazo con puntas ensanchadas y chaflán
    pol = [(-W, 0), (W, 0), (W, ZA - A), (L - .16, ZA - A), (L - .16, ZA - A - F * .6), (L, ZA - A - F), (L, ZA + A + F), (L - .16, ZA + A + F * .6), (L - .16, ZA + A),
           (W, ZA + A), (W, H - .16), (W + F * .6, H - .16), (W + F, H), (-W - F, H), (-W - F * .6, H - .16), (-W, H - .16), (-W, ZA + A),
           (-L + .16, ZA + A), (-L + .16, ZA + A + F * .6), (-L, ZA + A + F), (-L, ZA - A - F), (-L + .16, ZA - A - F * .6), (-L + .16, ZA - A), (-W, ZA - A)]
    K.extruir(pol, .14, en=(0, -.04, 0), mat=mad, eje='Y', r=0, nombre='cruz', uv=.6)
    # moldura frontal: listones de realce que siguen los ejes (cantos trabajados)
    K.caja((.09, .04, H - .42), (0, -.055, .16), madx, r=0, detalle=1, base=True, nombre='realce_v', uv=.6)
    K.caja((2.0 - .5, .04, .09), (0, -.055, ZA - .045), madx, r=0, detalle=1, base=True, nombre='realce_h', uv=.6)
    # remates: cuatro botones tallados en las puntas
    for x, z in ((-L + .06, ZA), (L - .06, ZA), (0, H - .07)):
        K.esfera(.028, (x, -.055, z), lat, seg=8, ani=4, nombre='boton', detalle=0)
    K.esfera(.028, (0, -.07, .24), lat, seg=8, ani=4, nombre='boton', detalle=0)
    # placa metálica en la unión con cuatro tornillos
    K.caja((.24, .02, .24), (0, -.09, ZA - .12), lat, r=0, nombre='placa', uv=.4)
    for dx in (-.09, .09):
        for dz in (-.09, .09):
            K.cil(.012, .012, (dx, -.1, ZA + dz), acero, eje='Y', seg=6, b=0, nombre='tornillo', detalle=0)
    # tacos de montaje en la espalda
    for z in (.5, 1.2):
        K.caja((.08, .05, .16), (0, .07, z), madx, r=0, base=True, nombre='taco', detalle=1, uv=.4)
    K.vista('union', (.6, -1.3, 2.3), (0, 0, 2.05), 40)
    K.vista('punta', (1.1, -.8, 2.3), (.95, 0, 2.05), 38)
    K.vista('canto', (-1.2, -.9, 1.2), (0, 0, 1.0), 40)
