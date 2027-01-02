# Cubo de goma eva con cantos muy redondos, costuras y una figura en relieve por cara (círculo, triángulo, estrella). Con tinte.
from kit import *

def estrella(R, r, n=5, rot=90):
    return [((R if i % 2 == 0 else r) * cos(radians(rot + 180 * i / n)), (R if i % 2 == 0 else r) * sin(radians(rot + 180 * i / n))) for i in range(2 * n)]
def triangulo(R, rot=90): return [(R * cos(radians(rot + 120 * i)), R * sin(radians(rot + 120 * i)) - R * .2) for i in range(3)]

def modelo(K):
    goma = K.pintura(0xf2c230, brillo=.28, tinte=1, desgaste=.15)
    rel = K.pintura(0xf2c230, brillo=.35, tinte=1, desgaste=.1)
    cost = K.goma(0x6b5312)
    K.caja((.58, .58, .58), (0, 0, .01), goma, r=.11, n=2, base=True, nombre='cuerpo', uv=.6)
    # costura: cinturón fino que sigue el contorno redondeado, a media altura
    K.extruir(rrect(.584, .584, .11, 2), .006, en=(0, 0, .297), mat=cost, eje='Z', r=0, huecos=[rrect(.566, .566, .104, 2)], nombre='costura', detalle=0, uv=.3)
    h = .012
    circulo = circ(.15, 12); tri = triangulo(.19); est = estrella(.19, .08)
    sh = lambda P, z0: [(x, y + z0) for x, y in P]
    zc = .30
    K.extruir([(x, z + zc) for x, z in circulo], h, en=(0, -.30, 0), mat=rel, eje='Y', r=0, nombre='fig', uv=.5)       # frente: círculo
    K.extruir([(x, z + zc) for x, z in tri], h, en=(0, .288, 0), mat=rel, eje='Y', r=0, nombre='fig', uv=.5)            # fondo: triángulo
    K.extruir([(y, z + zc) for y, z in est], h, en=(-.30, 0, 0), mat=rel, eje='X', r=0, nombre='fig', uv=.5)            # izquierda: estrella
    K.extruir([(y, z + zc) for y, z in circulo], h, en=(.288, 0, 0), mat=rel, eje='X', r=0, nombre='fig', uv=.5)        # derecha: círculo
    K.extruir(tri, h, en=(0, 0, .588), mat=rel, eje='Z', r=0, nombre='fig', uv=.5)                                      # arriba: triángulo
    K.extruir(est, h, en=(0, 0, 0), mat=rel, eje='Z', r=0, nombre='fig', detalle=1, uv=.5)                              # abajo: estrella
    K.vista('frente', (.6, -1.6, .9), (0, 0, .3), 40)
    K.vista('arriba', (.5, -.7, 1.4), (0, 0, .4), 40)
    K.vista('lado', (-1.5, -.5, .6), (0, 0, .3), 40)
