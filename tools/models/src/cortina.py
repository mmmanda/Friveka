# Barral de madera con dos paños recogidos a los costados (pliegues reales), cuelga de la pared (+Y).
from kit import *
from math import exp

ZB = 2.270   # eje del barral
YB = -.020   # eje del barral en Y (pared en y=+.08)
PAN = 1.0    # centro libre

def modelo(K):
    K.jaula = .022
    mad = K.madera(0x9a6a3c, eje='X', brillo=.5)
    met = K.metal('cromo')
    tela = K.tela(0xe6e1d6, trama=420, tinte=1, arrugas=.35)
    amar = K.tela(0xd2cab6, trama=300, tinte=1, arrugas=.1)

    K.cano([(-.852, YB, ZB), (.852, YB, ZB)], .0125, mad, seg=8, tapas=False, nombre='barral', uv=.8)
    # remate torneado (cuello + bola), apoyado en el extremo del barral
    perf = [(0, 0), (.0165, 0), (.0165, .006), (.0105, .010), (.0105, .015), (.027, .027), (.022, .045), (0, .054)]
    rem = K.torno(perf, (.846, YB, ZB), mad, seg=12, rot=(0, 90, 0), nombre='remate', detalle=1, uv=.7); K.espejo(rem)
    # anillas (toro) por donde cuelga el paño
    aro = [(0,0)]
    ani = K.cano([(0, YB + .0215 * cos(2 * pi * i / 6), ZB + .0215 * sin(2 * pi * i / 6)) for i in range(6)], .0035, met, seg=3, cerrado=True, nombre='anilla', detalle=0, uv=.3, en=(.560, 0, 0))
    K.copias(ani, [((.16, 0, 0), 0)]); K.espejo(ani)
    for x in (.80, 0):
        pl = K.cil(.026, .008, (x, .076, ZB), met, eje='Y', seg=8, nombre='placa', detalle=0, uv=.35)
        br = K.cano(curvar([(x, .075, ZB), (x, .028, ZB), (x, YB, ZB - .018)], .02, 1), .0075, met, seg=4, nombre='brazo', detalle=2, uv=.35)
        if x: K.espejo(pl); K.espejo(br)

    zt = ZB - .004; H = zt - .010
    def cint(v): return 1 - .30 * exp(-((v - .56) / .24) ** 2)
    def pano(u, v, dy=0):
        x0, x1 = PAN / 2 + .015, .84
        zz = zt - H * v
        cinta = cint(v); g = (1 - cinta) / .30
        amp = .046 + .040 * g + .012 * v
        fase = 2 * pi * 3 * u + .35 * sin(v * 3.0) + .5 * g * (u - .5)
        pr = (.5 - .5 * cos(fase))
        y = -.076 + amp * (pr ** .85) + dy
        ancho = (x1 - x0) * cinta
        x = x1 - ancho * (1 - u)
        z = zz + .010 * sin(fase + 1) * v * v * v
        return (x, y, z)
    VB = (0, .26, .52, .76, 1)
    baja = K.superficie(lambda u, t: pano(1 - u, VB[round(t * 4)]), 10, 4, tela, e=.003, nombre='pano', uv=1.8, suave=80)
    alta = K.superficie(lambda u, v: pano(1 - u, v), 120, 70, tela, nombre='pano_alta')
    K.version_alta(baja, alta)
    K.espejo(baja)
    # alzapaño: cinta que ciñe el paño recogido
    xc = .84 - .5 * (.84 - .515) * cint(.56); a_ = .5 * (.84 - .515) * cint(.56) + .012; zc = zt - H * .56
    ell = [(xc + a_ * cos(2 * pi * i / 6), -.0275 + .049 * sin(2 * pi * i / 6), zc) for i in range(6)]
    cin = K.cano(ell, .01, amar, cerrado=True, perfil=[(-.0018, -.017), (.0018, -.017), (.0018, .017), (-.0018, .017)], arriba=(0, 0, 1), nombre='alzapano', detalle=1, uv=.8)
    K.espejo(cin)

    K.vista('barral', (.0, -.8, 2.35), (.4, 0, 2.2), 38)
    K.vista('pliegues', (1.1, -.8, 1.3), (.7, 0, 1.2), 35)
    K.vista('remate', (1.3, -.5, 2.35), (.85, 0, 2.23), 30)
