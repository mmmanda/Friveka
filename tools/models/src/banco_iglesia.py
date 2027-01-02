# Banco de capilla de madera oscura: laterales con perfil tallado curvo, respaldo inclinado y reclinatorio acolchado.
from kit import *

def arco(c, r, a0, a1, n):
    return [(c[0] + r * cos(radians(a0 + (a1 - a0) * k / n)), c[1] + r * sin(radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]

def modelo(K):
    mad = K.madera(0x7a4a24, eje='X', brillo=.4)
    madl = K.madera(0x7a4a24, eje='Y', brillo=.4)
    tela = K.tela(0x6a1620, trama=260, arrugas=.3)
    oro = K.metal('dorado')
    # perfil lateral (y, z): pie delantero, arco inferior, respaldo inclinado con coronamiento, asiento, escalón del reclinatorio
    pol = [(-.40, 0), (-.30, 0)]
    pol += [(-.27, .06), (-.20, .10), (-.05, .12), (.08, .10), (.17, .06), (.22, 0)]
    pol += [(.40, 0), (.40, .10), (.395, .50), (.405, .88)]
    pol += [(.395, .93), (.37, .95), (.33, .95), (.29, .94), (.27, .90)]
    pol += [(.22, .74), (.16, .58), (.12, .50), (.02, .47), (-.10, .47), (-.14, .44), (-.17, .34), (-.22, .22), (-.30, .16), (-.40, .14)]
    hu = [[(.31 + a, .62 + b) for a, b in circ(.04, 6)]]
    K.extruir(pol, .05, en=(-1.0, 0, 0), mat=mad, eje='X', r=0, nombre='lateral', huecos=hu, uv=.6)
    K.extruir(pol, .05, en=(.95, 0, 0), mat=mad, eje='X', r=0, nombre='lateral', huecos=hu, uv=.6)
    # asiento, travesaños, respaldo inclinado (dos tablas) y reclinatorio
    K.caja((1.90, .29, .045), (0, -.01, .45), madl, r=.012, n=2, base=True, nombre='asiento', uv=.6)
    for z, y in ((.22, .24), (.30, -.08)): K.caja((1.90, .05, .06), (0, y, z), mad, r=0, base=True, nombre='travesano', detalle=1, uv=.5)
    TB = 19.6
    K.caja((1.90, .045, .19), (0, .18 + .0, .78), madl, r=.005, n=1, rot=(-TB, 0, 0), nombre='respaldo', uv=.6)
    K.caja((1.90, .045, .17), (0, .225, .88 + .0), madl, r=.005, n=1, rot=(-TB, 0, 0), nombre='respaldo2', uv=.6) if False else None
    K.caja((1.90, .045, .13), (0, .24, .66 - .22), madl, r=0, rot=(-TB, 0, 0), nombre='tabla', detalle=1, uv=.6)
    K.caja((1.90, .06, .07), (0, .275, .92), mad, r=.005, n=1, rot=(-TB, 0, 0), nombre='cornisa', detalle=1, uv=.6)
    K.caja((1.90, .26, .045), (0, -.26, .14), madl, r=0, base=True, nombre='tablareclina', uv=.6)
    K.almohadon((1.70, .20, .06), (0, -.26, .19), tela, r=.02, inflado=.2, n=1, nombre='almohadon', uv=.8)
    # remates: bolas doradas y molduras
    for sx in (-1, 1):
        K.esfera(.035, (sx * .962, .33, .96 - .035), oro, seg=14, ani=8, nombre='remate', detalle=1)
    # molduras de cerca (detalle=0): filetes en respaldo, cornisa y laterales
    for dz in (-.06, .06): K.caja((1.84, .012, .012), (0, .20 - .03 + (dz * sin(radians(TB))) * -1, .78 + dz * cos(radians(TB))), oro, r=0, rot=(-TB, 0, 0), nombre='filete', detalle=0, uv=.4)
    K.vista('frente', (1.6, -1.6, 1.3), (0, 0, .5), 45)
    K.vista('lado', (3.0, 0, 1.0), (.8, 0, .5), 40)
    K.vista('espalda', (-1.5, 1.6, 1.4), (0, .2, .6), 45)
