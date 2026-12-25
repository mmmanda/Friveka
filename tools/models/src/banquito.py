# Banquito de jardín de infantes: asiento redondo tapizado (zona de tinte) en cuatro paños con vivo y pespuntes,
# botón central, base negra, plancha triangular de madera atornillada y tres patas torneadas con regatón de goma.
from kit import *

ZB = .2525                    # base del asiento (la cúspide queda en 0,302)
R_AS = .1492                  # radio máximo del asiento
ZV = .2895                    # altura del vivo (costura del hombro)
SEG = 24                      # tramos del asiento
# canto de abajo hacia arriba: vuelta inferior, panza del acolchado, garganta y vivo redondo
CANTO = [(.1380, ZB), (.1482, .2610), (R_AS, .2745), (.1449, .2866), (.1478, ZV), (.1432, .2928)]
TOPE = [(.1432, .2928), (.1180, .2990), (.0640, .3018), (0, .3020)]
PLZ0 = ZB - .013              # cara de abajo de la plancha
R1, R2, ZTOP = .078, .1285, PLZ0 - .0006   # radio del eje de la pata arriba y en el piso
ANG = [270, 30, 150]          # una pata al frente (-Y)
RP, RFIN = .0152, .0120       # radio de la pata arriba y abajo
ZR = .028                     # alto del regatón

def eje(a, z):
    """punto sobre el eje de una pata (ángulo a en radianes) a la altura z"""
    r = R1 + (R2 - R1) * (ZTOP - z) / ZTOP; return Vector((r * cos(a), r * sin(a), z))

def revolver(K, perfil, mat, **kw):
    """pieza de revolución con UV polar continua: radio en la textura = distancia recorrida desde el centro (una sola isla, sin cortes)"""
    V, F, U = [], [], []; ids = []; D = [0]
    centro_primero = perfil[0][0] < 1e-5
    orden = perfil if centro_primero else perfil[::-1]   # del centro hacia afuera
    for p, q in zip(orden, orden[1:]): D.append(D[-1] + hypot(q[0] - p[0], q[1] - p[1]))
    if not centro_primero: D = D[::-1]
    for rr, z in perfil:
        if rr < 1e-5: ids.append([len(V)] * SEG); V.append((0, 0, z)); continue
        ids.append([len(V) + i for i in range(SEG)]); V += [(rr * cos(2 * pi * i / SEG), rr * sin(2 * pi * i / SEG), z) for i in range(SEG)]
    for q in range(len(perfil) - 1):
        for i in range(SEG):
            j = (i + 1) % SEG; c = [(ids[q][i], q, i), (ids[q][j], q, i + 1), (ids[q + 1][j], q + 1, i + 1), (ids[q + 1][i], q + 1, i)]; cara, u = [], []
            for vv, qq, ii in c:
                if vv in cara: continue
                cara.append(vv); u.append((D[qq] * cos(2 * pi * ii / SEG), D[qq] * sin(2 * pi * ii / SEG)))
            if len(cara) > 2: F.append(cara); U.append(u)
    return K.pieza(V, F, mat, uvs=U, **kw)

def modelo(K):
    madera_pl = K.madera(0xb98d56, eje='X', veta=.8, brillo=.5)
    metal = K.metal('galvanizado')

    # ---------- tapizado: tela vinílica con grano, vivo, pespuntes, costuras de los paños y botón ----------
    def tapiz(N):
        claro = lin(0xeeeeec); oscuro = lin(0x8c8c8a)
        o = N.xyz(N.pos()); x, y, z = o[0], o[1], o[2]
        r = N.mat('SQRT', N.mat('ADD', N.mat('MULTIPLY', x, x), N.mat('MULTIPLY', y, y)))
        th = N.mat('ARCTAN2', y, x)
        def entre(v, a, b, s): return N.mat('MULTIPLY', N.rango(v, a - s, a + s, 0, 1), N.rango(v, b - s, b + s, 1, 0))
        grano = N.ruido(150, 2, .6); man = N.ruido(14, 3, .6)
        col = N.mezcla(N.rango(grano, .35, .68, 0, .16), claro, oscuro)
        col = N.mezcla(N.rango(man, .35, .7, 0, .16), col, oscuro)
        # sombra suave hacia el borde de la tapa y centro apenas gastado (más claro)
        col = N.mezcla(entre(r, .100, .146, .025), col, lin(0xd4d4d2))
        # vivo (ribete) marcado, con su garganta oscura arriba y abajo
        vivo = entre(z, .2872, .2922, .0008)
        col = N.mezcla(vivo, col, lin(0xbdbdbb))
        garg = N.mat('ADD', entre(z, .2845, .2872, .0008), entre(z, .2922, .2950, .0008), lim=True)
        col = N.mezcla(N.mat('MULTIPLY', garg, .6), col, lin(0x5e5e5c))
        # pespuntes: en la tapa (radio .132) y en el canto bajo el vivo
        dash = N.rango(N.mat('SINE', N.mat('MULTIPLY', th, 64)), -.55, -.15, 0, 1)
        p1 = N.mat('MULTIPLY', entre(r, .1288, .1315, .0008), N.rango(z, .294, .2945, 0, 1))
        p2 = entre(z, .2785, .2810, .0006)
        # en el canto, a la resolución del juego, el punteado se veía dentado: va como hilo casi continuo y tenue
        punto = N.mat('ADD', N.mat('MULTIPLY', p1, dash), N.mat('MULTIPLY', p2, N.rango(dash, 0, 1, .35, .6)), lim=True)
        col = N.mezcla(N.mat('MULTIPLY', punto, .5), col, lin(0x767674))
        # costuras verticales entre los cuatro paños del canto (a 45°)
        d45 = N.mat('ABSOLUTE', N.mat('SINE', N.mat('MULTIPLY', N.mat('SUBTRACT', th, pi / 4), 2)))
        cost = N.mat('MULTIPLY', N.rango(d45, .03, .065, 1, 0), N.rango(z, .284, .2845, 1, 0))
        col = N.mezcla(N.mat('MULTIPLY', cost, .5), col, lin(0x646462))
        # botón forrado en el centro, con hoyuelo alrededor
        boton = N.rango(r, .0105, .0135, 1, 0); hoyo = entre(r, .0125, .0185, .004)
        col = N.mezcla(boton, col, N.mezcla(N.rango(y, -.006, .007, 0, 1), lin(0xfafaf8), lin(0xa8a8a6)))
        col = N.mezcla(N.mat('MULTIPLY', hoyo, .5), col, lin(0x6c6c6a))
        h = N.mat('ADD', N.mat('MULTIPLY', grano, .35), N.mat('MULTIPLY', N.ruido(22, 2, .5), .5))
        h = N.mat('ADD', h, N.mat('MULTIPLY', boton, 1.2)); h = N.mat('SUBTRACT', h, N.mat('ADD', N.mat('MULTIPLY', hoyo, .9), N.mat('ADD', punto, cost)))
        return dict(color=col, rug=N.rango(man, .3, .7, .55, .68), tinte=1, relieve=h, prof=.0014)
    tela = K.material('tapiz_banquito', tapiz)
    revolver(K, CANTO + TOPE[1:], tela, nombre='asiento', suave=80)
    revolver(K, [(0, ZB), (.1380, ZB)], K.liso(0x46484e, rug=.9, tinte=1), nombre='tapa', uv=.3)

    # ---------- plancha triangular de madera bajo el asiento ----------
    RC = .030; pts = []
    for ang in ANG:
        a = radians(ang)
        for t in (-1, 0, 1):
            b = a + t * radians(55); pts.append((R1 * cos(a) + RC * cos(b), R1 * sin(a) + RC * sin(b)))
    pts.sort(key=lambda p: atan2(p[1], p[0]))
    n = len(pts); V = [(x, y, PLZ0) for x, y in pts] + [(x, y, ZB) for x, y in pts]
    F = [tuple(range(n))[::-1]] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
    K.pieza(V, F, madera_pl, nombre='plancha', suave=50, uv=.75, detalle=1)
    tor = []
    for ang in ANG:
        b = radians(ang + 60); tor.append(K.cil(.0062, .002, (.040 * cos(b), .040 * sin(b), PLZ0 - .0018), metal, b=.0006, seg=10, nombre='tornillo', detalle=0, uv=.5))
    K.solo_relieve(*tor)

    # ---------- patas: madera torneada + regatón de goma en una sola pieza (así el regatón llega a todos los niveles) ----------
    def pata_mat(N):
        z = N.xyz(N.pos())[2]; a = lin(0xcda470)
        q = N.n('Mapping'); N.put(q.inputs['Vector'], N.coord()); q.inputs['Scale'].default_value = (38, 38, 3.2)
        g = N.ruido(1, 3, .6, 1.2, q.outputs[0])
        col = N.rampa(g, [(.30, mezcla(a, (0, 0, 0), .40)), (.45, mezcla(a, (0, 0, 0), .12)), (.56, a), (.72, mezcla(a, (1, .9, .7), .22))])
        goma = N.rango(z, ZR, ZR + .001, 1, 0)
        col = N.mezcla(goma, col, lin(0x232427))
        return dict(color=col, rug=N.rango(goma, 0, 1, .46, .85), relieve=N.mat('MULTIPLY', g, N.mat('SUBTRACT', 1, goma)), prof=.0005)
    mp = K.material('pata_banquito', pata_mat)
    a = radians(ANG[0]); top = eje(a, ZTOP); d = (eje(a, 0) - top).normalized()
    ex = Vector((1, 0, 0)); ey = ex.cross(d).normalized()
    NS = 6; aros, us, L = [], [], 0
    #           altura, radio, plano (horizontal, para apoyar en el piso)
    for z, rr, plano in ((0, .0122, True), (ZR - .0006, .0138, False), (ZR + .0006, RFIN, False), (ZTOP, RP, True)):       # el corte de arriba es horizontal: asienta contra la plancha sin meterse en ella
        cen = eje(a, z)
        aros.append([cen + (Vector((cos(t), sin(t), 0)) if plano else ex * cos(t) + ey * sin(t)) * rr for t in (2 * pi * i / NS for i in range(NS))])
    V = [tuple(p) for ar in aros for p in ar]; F, U = [], []
    Lz = [0, ZR - .0006, ZR + .0036, ZTOP + .0036]   # el quiebre del regatón con algo más de textura
    for k in range(len(aros) - 1):
        for i in range(NS):
            j = (i + 1) % NS; f = (k * NS + i, k * NS + j, (k + 1) * NS + j, (k + 1) * NS + i)
            u = [(i * .0115, Lz[k]), ((i + 1) * .0115, Lz[k]), ((i + 1) * .0115, Lz[k + 1]), (i * .0115, Lz[k + 1])]
            n = (Vector(V[f[1]]) - Vector(V[f[0]])).cross(Vector(V[f[3]]) - Vector(V[f[0]])); fuera = Vector(V[f[0]]) - eje(a, V[f[0]][2])
            if n.dot(fuera) < 0: f = f[::-1]; u = u[::-1]
            F.append(f); U.append(u)
    # cara de apoyo del regatón: no se ve, pero cierra la pata y evita que en el nivel lejano termine en punta
    F.append(tuple(range(NS))[::-1]); U.append([(.09 + .006 * cos(2 * pi * i / NS), .006 * sin(2 * pi * i / NS)) for i in range(NS)][::-1])
    pata = K.pieza(V, F, mp, uvs=U, nombre='pata', suave=62, uv=1.0)
    K.copias(pata, [((0, 0, 0), 120), ((0, 0, 0), 240)])

    K.vista('perfil', (.75, -.35, .16), (0, 0, .15), 34)
    K.vista('costura', (.12, -.38, .38), (0, -.08, .28), 30)
    K.vista('abajo', (.38, -.5, -.05), (0, 0, .22), 42)
    K.vista('encima', (.1, -.4, .75), (0, 0, .25), 30)
