# Plancha a gas de cocina profesional: acero inoxidable con patas, armario inferior, superficie de hierro usada a z=.95, medallones, salpicadero, canaleta de grasa, perillas y espátula.
from kit import *

def modelo(K):
    acero = K.metal('acero', eje='X'); cromo = K.metal('cromo')
    hierro = K.metal('hierro')
    negro = K.plastico(0x1c1e22)
    carne = K.pintura(0x5a3420, brillo=.5, desgaste=.2)
    carne2 = K.pintura(0x3c2214, brillo=.4)
    # patas regulables
    for sx in (-1, 1):
        for sy in (-1, 1):
            K.cil(.03, .12, (sx * .45, sy * .34, 0), cromo, seg=10, b=0, nombre='pata', uv=.4)
            K.cil(.045, .02, (sx * .45, sy * .34, 0), negro, seg=10, b=0, nombre='zapata', detalle=1)
    # armario inferior con puerta y estante
    K.caja((.98, .72, .74), (0, .03, .12), acero, r=.012, n=2, base=True, nombre='armario', uv=.5)
    K.caja((.92, .02, .66), (0, -.335, .16), acero, r=0, base=True, nombre='puerta', uv=.5)
    K.caja((.70, .012, .05), (0, -.34, .78), negro, r=0, base=True, nombre='hueco', detalle=1, uv=.3)
    K.caja((.14, .03, .02), (.30, -.36, .55), cromo, r=0, nombre='tirador', detalle=0)
    K.caja((.14, .03, .02), (-.30, -.36, .55), cromo, r=0, nombre='tirador2', detalle=0)
    # caja de control con perillas
    K.caja((1.0, .74, .10), (0, .035, .86), acero, r=.012, n=2, base=True, nombre='control', uv=.5)
    K.caja((.98, .02, .10), (0, -.34, .86), negro, r=0, base=True, nombre='panelc', detalle=1, uv=.4)
    for x in (-.30, -.10, .10, .30):
        K.cil(.028, .04, (x, -.37, .91), negro, eje='Y', seg=12, b=.003, nombre='perilla', detalle=1, uv=.4)
        K.caja((.01, .02, .035), (x, -.393, .91), cromo, r=0, nombre='indice', detalle=0)
    # canaleta de grasa al frente y superficie de hierro (z=.95)
    K.caja((.96, .06, .012), (0, -.315, .94), negro, r=0, nombre='canaleta', detalle=1, uv=.4)
    K.caja((.96, .68, .012), (0, .03, .95 - .012), hierro, r=0, nombre='plancha', uv=.5)
    K.caja((.98, .04, .02), (0, -.33, .93), acero, r=0, nombre='labio', detalle=1, uv=.4)
    # salpicadero trasero y laterales bajos
    K.caja((1.0, .04, .20), (0, .38, .95), acero, r=0, base=True, nombre='salpic', uv=.5)
    for sx in (-1, 1): K.caja((.03, .70, .06), (sx * .485, .02, .95), acero, r=0, base=True, nombre='bordelat', detalle=1, uv=.4)
    # medallones cocinándose (sin rotar)
    m0 = K.cil(.065, .022, (-.30, -.08, .962), carne, seg=12, b=.004, nombre='medallon', detalle=0, uv=.6)
    offs = [(.20, 0), (.40, 0), (.60, 0), (.10, .20), (.30, .20), (.50, .20)]
    K.copias(m0, [((dx, dy, 0), 0) for dx, dy in offs])
    m1 = K.cil(.065, .022, (-.30, -.16, .962), carne2, seg=12, b=.004, nombre='medallon2', detalle=0, uv=.6)
    # espátula apoyada a un costado
    K.caja((.14, .16, .006), (.40, -.18, .975), cromo, r=0, nombre='espatula', detalle=0, uv=.3)
    K.cano([(.40, -.27, .976), (.40, -.34, .99), (.40, -.40, 1.0)], .011, negro, seg=6, nombre='mangoesp', detalle=0)
    K.vista('plancha', (.8, -1.0, 1.5), (0, 0, .95), 45)
    K.vista('frente', (-.6, -1.1, .9), (0, -.4, .75), 45)
    K.vista('atras', (-.9, 1.0, 1.5), (0, .2, .9), 45)
