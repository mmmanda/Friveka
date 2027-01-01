# Reja de calabozo, módulo de 1 m: 2 montantes de caño cuadrado, 8 barrotes redondos que atraviesan
# tres travesaños planos (pie, medio, cabeza), soldaduras y placas de anclaje al piso.
from kit import *

W, H = 1.0, 2.55

def modelo(K):
    pin = K.pintura(0x2b2d31, brillo=.42, desgaste=1, grano=.9)
    pin2 = K.pintura(0x2b2d31, brillo=.42, desgaste=1, grano=1)
    acero = K.metal('galvanizado', c=0x6b6e72, brillo=.5)

    TQ = .030                      # montante cuadrado 30x30
    RB = .0115                     # barrote de 23 mm
    N = 8
    xs = [-W / 2 + (i + 1) * W / (N + 1) for i in range(N)]
    rieles = [(.065, .050), (1.27, .050), (H - .030, .060)]   # (z centro, alto) travesaños planos
    ER = .012                      # espesor de travesaño

    # montantes laterales: caño cuadrado con cantos redondeados, 5 mm de juego para encajar con el vecino
    xm = W / 2 - TQ / 2 - .002
    m = K.caja((TQ, TQ, H - .006), (-xm, 0, .006), pin, r=.004, n=2, base=True, nombre='montante', uv=1.6)
    K.espejo(m)
    # placas de anclaje y tapa del caño
    pl = K.caja((.032, .100, .006), (-xm, 0, 0), pin2, r=.002, base=True, nombre='placa', detalle=1, uv=1); K.espejo(pl)
    tp = K.caja((TQ - .002, TQ - .002, .004), (-xm, 0, H - .004), pin2, r=.0015, base=True, nombre='tapa', detalle=1, uv=.4); K.espejo(tp)

    # travesaños planos entre montantes
    largo = 2 * xm - TQ + .004
    for z, h in rieles:
        K.caja((largo, ER, h), (0, 0, z), pin, r=.0025, n=2, nombre='riel', uv=1.6)

    # barrotes: cilindro con canto suave, de piso a cabeza, atraviesan los rieles
    b = K.cil(RB, H - .030, (xs[0], 0, .010), pin, seg=12, b=.003, nombre='barrote', uv=1.8)
    K.copias(b, [((x - xs[0], 0, 0), 0) for x in xs[1:]])

    # remates de barrote sobre el riel superior y regatón al piso: ya incluidos en el cilindro;
    # soldaduras (solo relieve): cordón alrededor de cada barrote en cada cara de travesaño
    sold = []
    for z, h in rieles:
        for sy in (-1, 1):
            for x in xs:
                s = K.esfera(.0135, (x, sy * (ER / 2 + .001), z), pin, seg=10, ani=6, esc=(1, .33, 1.1), nombre='soldadura')
                sold.append(s)
    K.solo_relieve(*sold)

    # soldaduras montante-riel (relieve)
    s2 = []
    for z, h in rieles:
        for sx in (-1, 1):
            for sy in (-1, 1):
                s2.append(K.esfera(.012, (sx * (xm - TQ / 2 - .001), sy * (ER / 2 + .001), z + h / 2 - .005), pin, seg=8, ani=5, esc=(.5, .4, 1), nombre='sold2'))
    K.solo_relieve(*s2)

    K.vista('frente', (0, -2.2, 1.3), (0, 0, 1.2), 40)
    K.vista('pie', (.5, -.6, .25), (.2, 0, .1), 40)
    K.vista('cabeza', (-.5, -.6, 2.35), (-.3, 0, 2.45), 40)
    K.vista('medio', (.3, -.7, 1.4), (.1, 0, 1.27), 35)
