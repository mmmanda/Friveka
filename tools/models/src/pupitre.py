# Pupitre escolar biplaza: tapa de melamina símil madera con canto de ABS azul, dos bastidores de caño redondo gris
# (rectángulo doblado cerrado, patines de plástico), chapas de fijación, rejilla portalibros de varilla soldada entre
# los bastidores y un gancho de mochila de varilla en cada costado. Libre arriba; la silla va aparte del lado +Y.
from kit import *

def modelo(K):
    W, D, H, E = 1.0, .5, .77, .018          # ancho, fondo, alto, espesor de tapa
    zb = H - E                                # cara de abajo de la tapa
    XF, YF, R = .43, .20, .0135               # x del bastidor, semi-fondo del bastidor, radio del caño
    z0, z1 = .0215, zb - .004 - R             # centro del caño abajo y arriba (arriba: chapa de 4 mm hasta la tapa)
    gris = K.pintura(0x8d9196, brillo=.42, desgaste=.55)
    negro = K.plastico(0x1f2124, brillo=.4)
    acero = K.metal('galvanizado', eje='X')

    # ---------- tapa: cara de melamina, canto azul y fondo claro, todo en un solo material por normal ----------
    tapa = K.madera(0xc99a64, eje='X', veta=.5, brillo=.4)
    m = K.M[tapa]; N = m['N']; g = N.n('NewGeometry'); nz = N.xyz(g.outputs['True Normal'])[2]; p = N.xyz(N.pos()); y = p[1]
    c = m['d']['color']
    c = N.mezcla(N.rango(nz, .80, .60), c, lin(0x2f62a6))          # canto y bisel azules
    uso = N.mat('MULTIPLY', N.mat('MULTIPLY', N.rango(y, .06, .20), N.rango(nz, .8, .95)), N.rango(N.ruido(9, 4, .6), .35, .75))
    c = N.mezcla(N.mat('MULTIPLY', uso, .22), c, lin(0xe2c597))     # roce suave del lado del alumno
    m['d']['rug'] = N.mat('SUBTRACT', m['d']['rug'], N.mat('MULTIPLY', uso, .12))
    surco = N.mat('MULTIPLY', N.mat('MULTIPLY', N.rango(y, -.19, -.185), N.rango(y, -.155, -.16)), N.mat('MULTIPLY', N.rango(p[0], -.41, -.40), N.rango(p[0], .41, .40)))   # surco portalápiz
    c = N.mezcla(N.mat('MULTIPLY', surco, .85), c, lin(0x7a5330)); m['d']['rug'] = N.mat('ADD', m['d']['rug'], N.mat('MULTIPLY', surco, .12), lim=True)
    m['d']['relieve'] = N.mat('SUBTRACT', m['d']['relieve'], N.mat('MULTIPLY', surco, .9)); m['d']['prof'] = .0012
    m['d']['color'] = N.mezcla(N.rango(nz, -.6, -.8), c, lin(0xe0d5bf))   # cara inferior: melamina clara lisa
    def cont(d, n=4): return rrect(W - 2 * d, D - 2 * d, max(.002, .035 - d), n)
    perfil = [(.003, 0), (0, .0035), (0, E - .0035), (.003, E)]; EX, AC = .40, 2.4
    def largo_(P): return [0] + [sum(hypot(P[j + 1][0] - P[j][0], P[j + 1][1] - P[j][1]) for j in range(i + 1)) for i in range(len(P) - 1)]
    V, U = [], []; L_ = largo_(perfil)
    for (d, h), l in zip(perfil, L_): V += [(a, b, H - h) for a, b in cont(d)]; U += [(a * EX, b * .78) for a, b in cont(perfil[0][0] - l * AC)]
    s_ = len(cont(0)); C = [tuple(range(s_))] + [(i * s_ + q, (i + 1) * s_ + q, (i + 1) * s_ + (q + 1) % s_, i * s_ + (q + 1) % s_) for i in range(len(perfil) - 1) for q in range(s_)]
    UF = [[U[i] for i in f] for f in C]
    ult = len(perfil) - 1; C.append(tuple(ult * s_ + q for q in range(s_))[::-1]); UF.append([(3 + a * EX * .3, b * .25) for a, b in [cont(perfil[-1][0])[q] for q in range(s_)][::-1]])   # cara inferior: isla chica aparte
    K.pieza(V, C, tapa, uvs=UF, suave=50, nombre='tapa', uv=2.1)

    # ---------- bastidor lateral: un caño doblado en rectángulo cerrado (soldado arriba) ----------
    def rect(x): return [(x, -YF, z0), (x, YF, z0), (x, YF, z1), (x, -YF, z1)]
    fr = K.cano(curvar(rect(XF), .05, 3, True), R, gris, seg=7, cerrado=True, nombre='bastidor', uv=1.3)
    # larguero intermedio que sostiene la rejilla, soldado a las dos patas
    ZR = .60
    K.cano([(XF, -YF, ZR), (XF, YF, ZR)], .0105, gris, seg=8, tapas=False, nombre='larguero', uv=.5, detalle=1)
    # chapa de fijación a la tapa (por debajo del caño) y sus tornillos horneados
    K.caja((.056, .17, .004), (XF, 0, zb - .002), gris, r=0, nombre='chapa', uv=1.0, detalle=1)
    for i, (a, b) in enumerate((a, b) for a in (-.0195, .0195) for b in (-.062, .062)):
        K.solo_relieve(K.cil(.0062, .0042, (XF + a, b, zb - .0061), acero, 'Z', 6, nombre='tornillo%d' % i, b=.0012))
    # patines de plástico bajo el caño de piso
    pat = K.cil(.019, .0085, (XF, -.155, 0), negro, 'Z', 6, b=0, nombre='patin', uv=.6, detalle=1); K.copias(pat, [((0, .31, 0), 0)])
    # gancho de mochila: varilla soldada al larguero, sale al costado y sube en curva
    gan = K.cano(curvar([(XF + .006, .115, ZR), (XF + .058, .115, ZR), (XF + .058, .115, ZR + .070), (XF + .030, .115, ZR + .070)], .020, 2), .0042, acero, seg=6, tapas=True, nombre='gancho', uv=1.4, detalle=0)
    K.espejo(fr)
    for o in list(K.P):
        if o not in ('tapa',) and not K.P[o]['horno'] and not K.P[o]['cop']: K.espejo(K.P[o]['o'])
    for o in list(K.P):
        if K.P[o]['horno'] and not K.P[o]['cop']: K.espejo(K.P[o]['o'])

    # ---------- travesaño delantero entre bastidores ----------
    K.cano([(-XF, -YF, .30), (XF, -YF, .30)], .0105, gris, seg=8, tapas=False, nombre='travesano', uv=.5)

    # ---------- rejilla portalibros: varillas cruzadas apoyadas en los largueros, labio delantero ----------
    r = .0028; zc = ZR + .0105 + r; zl = zc + 2 * r
    cx = K.cano([(-XF, -.19, zc), (XF, -.19, zc)], r, acero, seg=4, tapas=False, nombre='varilla_x', uv=1.4, detalle=3)
    K.copias(cx, [((0, .38 * i / 4, 0), 0) for i in range(1, 5)])
    ly = K.cano([(-.40, -.19, zl), (-.40, .19, zl)], r, acero, seg=4, tapas=False, nombre='varilla_y', uv=1.4, detalle=1)
    K.copias(ly, [((.1333 * i, 0, 0), 0) for i in range(1, 7)])
    K.cano([(-XF, -.19, zl + .045), (XF, -.19, zl + .045)], r, acero, seg=4, tapas=False, nombre='labio', uv=1.4, detalle=1)
    v = K.cano([(-.40, -.19, zl), (-.40, -.19, zl + .045)], r, acero, seg=5, tapas=False, nombre='labio_v', uv=1.4, detalle=0)
    K.copias(v, [((.40 * i, 0, 0), 0) for i in range(1, 3)])

    K.vista('rejilla', (.55, 1.0, .55), (0, 0, .50), 40)
    K.vista('gancho', (1.0, .55, .62), (.45, .1, .60), 30)
    K.vista('union', (.9, -.7, .55), (.43, -.1, .65), 30)
    K.vista('perfil', (2.1, 0, .6), (0, 0, .4), 28)
