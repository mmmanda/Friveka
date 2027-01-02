# Módulo de baranda de 1 m: pasamanos de madera (corte plano en x=±.5), parantes y barrotes verticales de hierro negro, zócalo inferior.
from kit import *

def modelo(K):
    mad = K.madera(0x6b4526, eje='X', brillo=.45)
    hie = K.metal('hierro')
    negro = K.pintura(0x1d1e20, brillo=.4)
    # pasamanos: perfil redondeado extruido a lo largo de X, cortes planos en los extremos
    K.extruir([(y, z + .975) for y, z in rrect(.06, .05, .022, 2)], 1.0, en=(-.5, 0, 0), mat=mad, eje='X', r=0, nombre='pasamanos', uv=.6)
    # parantes (con base y remate)
    for sx in (-1, 1):
        x = sx * .455
        K.caja((.05, .05, .95), (x, 0, 0), hie, r=0, base=True, nombre='parante', uv=.4)
        K.caja((.06, .06, .02), (x, 0, 0), negro, r=0, base=True, nombre='placa', detalle=0, uv=.3)
    # travesaños
    K.caja((.86, .03, .035), (0, 0, .07), hie, r=0, base=True, nombre='riel_bajo', uv=.4)
    K.caja((.86, .03, .03), (0, 0, .90), hie, r=0, base=True, nombre='riel_alto', uv=.4)
    # barrotes verticales y nudos
    b0 = K.caja((.02, .02, .80), (-.40, 0, .10), hie, r=0, base=True, nombre='barrote', uv=.4)
    K.copias(b0, [((.10 * i, 0, 0), 0) for i in range(1, 9)])
    n0 = K.cil(.021, .03, (-.40, 0, .465), hie, eje='Z', seg=8, b=0, nombre='nudo', detalle=0)
    K.copias(n0, [((.10 * i, 0, 0), 0) for i in range(1, 9)])
    for sx in (-1, 1):
        K.esfera(.030, (sx * .455, 0, .955), hie, seg=8, ani=4, nombre='bola', detalle=0)
        K.caja((.065, .065, .012), (sx * .455, 0, .935), negro, r=0, nombre='collar', detalle=0, uv=.3)
    K.vista('perfil', (1.2, -.8, .8), (0, 0, .6), 42)
    K.vista('extremo', (.9, -.35, 1.05), (.45, 0, .85), 38)
    K.vista('base', (.5, -.7, .3), (0, 0, .1), 40)
