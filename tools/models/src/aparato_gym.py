# Banco de press: estructura de caño negro, tapizado rojo, soportes con ganchos y barra olímpica con discos (barra a lo largo de X, 1,0 m).
from kit import *

def modelo(K):
    negro = K.pintura(0x22252a, brillo=.4, desgaste=.5)
    rojo = K.tela(0xe63946, trama=300, arrugas=.2)
    goma = K.goma(0x1a1b1e); cromo = K.metal('cromo'); acero = K.metal('acero', eje='X')
    disco = K.pintura(0x1e2024, brillo=.45, desgaste=.3); disco2 = K.pintura(0x3a3f4a, brillo=.45)
    amarillo = K.pintura(0xe8b820, brillo=.5)
    YB = .30  # altura del tubo central
    # tubo central y patas en T (delantera y trasera)
    K.caja((.08, 1.84, .08), (0, 0, YB), negro, r=0, base=True, nombre='viga', uv=.5)
    K.caja((.60, .08, .08), (0, -.96, 0), negro, r=0, base=True, nombre='pie', uv=.5)
    K.caja((.80, .08, .08), (0, .96, 0), negro, r=0, base=True, nombre='pie', uv=.5)
    for y in (-.96, .96):
        for sx in (-1, 1): K.caja((.06, .10, .02), (sx * (.30 if y < 0 else .40), y, 0), goma, r=0, base=True, nombre='tacon', detalle=1, uv=.3)
    K.caja((.08, .08, .26), (0, -.96, .08), negro, r=0, base=True, nombre='montante', uv=.4)
    K.caja((.08, .08, .26), (0, .96, .08), negro, r=0, base=True, nombre='montante2', uv=.4)
    K.cano([(0, -.96, .06), (0, -.70, YB + .04)], .030, negro, seg=6, nombre='tornapunta', detalle=0)
    # soportes del asiento y tapizado (rojo)
    for y in (-.50, 0, .45): K.caja((.10, .05, .06), (0, y, YB + .08), negro, r=0, base=True, nombre='sopasiento', detalle=1, uv=.4)
    K.almohadon((.30, 1.22, .11), (0, -.02, .46), rojo, r=.04, inflado=.18, n=2, nombre='banco', uv=1.0)
    K.caja((.32, 1.24, .02), (0, -.02, .43), negro, r=0, nombre='chapa', detalle=1, uv=.4)
    # parantes del rack hacia la cabecera
    YR = .62
    for sx in (-1, 1):
        K.caja((.06, .06, 1.30), (sx * .24, YR, 0), negro, r=0, base=True, nombre='paranterack', uv=.5)
        K.caja((.06, .60, .06), (sx * .24, YR + .10, 0), negro, r=0, base=True, nombre='patarack', detalle=1, uv=.5) if False else None
        K.caja((.06, .60, .06), (sx * .24, YR - .08, .0), negro, r=0, base=True, nombre='patarack', detalle=1, uv=.5)
        K.cano([(sx * .24, YR, .40), (sx * .24, YR + .26, .02)], .020, negro, seg=5, nombre='refuerzo', detalle=0)
        K.caja((.05, .10, .03), (sx * .24, YR - .07, 1.00), acero, r=0, nombre='gancho', detalle=1, uv=.4)
        K.caja((.05, .05, .08), (sx * .24, YR - .12, 1.00), acero, r=0, nombre='gancho2', detalle=1, uv=.4)
        K.caja((.05, .10, .03), (sx * .24, YR - .07, .60), amarillo, r=0, nombre='seguro', detalle=1, uv=.4)
        K.caja((.08, .02, .02), (sx * .24, YR - .031, 1.22), amarillo, r=0, nombre='marca', detalle=0) if False else None
    K.caja((.54, .06, .06), (0, YR, 1.24), negro, r=0, base=True, nombre='travesano', uv=.5)
    K.caja((.54, .06, .06), (0, YR + .0, .20), negro, r=0, base=True, nombre='travesano2', detalle=0, uv=.5)
    # barra olímpica con discos (a lo largo de X)
    ZB = 1.035; Y = YR - .07
    K.cil(.014, 1.00, (-.50, Y, ZB), cromo, eje='X', seg=14, b=0, nombre='barra', uv=.6)
    for sx in (-1, 1):
        K.cil(.026, .12, (sx * .44 - .06 if sx < 0 else .38, Y, ZB), cromo, eje='X', seg=10, b=0, nombre='manguito', detalle=1, uv=.5) if False else None
    d0 = K.extruir(circ(.215, 28), .035, en=(.285, Y, ZB), mat=disco, eje='X', r=0, huecos=[circ(.026, 8)], nombre='disco', uv=.7)
    d1 = K.extruir(circ(.17, 24), .035, en=(.325, Y, ZB), mat=disco2, eje='X', r=0, huecos=[circ(.026, 8)], nombre='disco2', detalle=1, uv=.7)
    d2 = K.extruir(circ(.11, 14), .03, en=(.365, Y, ZB), mat=disco, eje='X', r=0, huecos=[circ(.026, 8)], nombre='disco3', detalle=1, uv=.7)
    K.cil(.034, .04, (.41, Y, ZB), cromo, eje='X', seg=10, b=0, nombre='collar', detalle=1, uv=.5)
    for o, nom in ((d0, 'disco'), (d1, 'disco2'), (d2, 'disco3')): pass
    K.copias(d0, [((-.635, 0, 0), 0)]); K.copias(d1, [((-.635, 0, 0), 0)]); K.copias(d2, [((-.625, 0, 0), 0)])
    K.cil(.034, .04, (-.45, Y, ZB), cromo, eje='X', seg=10, b=0, nombre='collar2', detalle=1, uv=.5)
    for sx in (-1, 1):
        for y in (-.96, .96):
            K.cil(.012, .012, (sx * (.24 if y < 0 else .30), y, .08), cromo, seg=8, b=0, nombre='perno', detalle=0)
    K.cil(.013, .02, (.0, YR + .0 - .07, 1.30 - .30), cromo, seg=8, b=0, nombre='perno2', detalle=0)
    K.solo_relieve(*[K.caja((.012, .03, .03), (-.30 + i * .03, Y, ZB), negro, r=0, nombre='moleteado') for i in range(8)])
    K.vista('banco', (1.6, -1.8, 1.1), (0, 0, .5), 46)
    K.vista('rack', (.9, -.6, 1.5), (0, .5, 1.0), 42)
    K.vista('pie', (-1.0, 1.7, .6), (0, .6, .3), 42)
