# Mesita de jardín de infantes: tapa de laminado con esquinas muy redondas (tinte), cuatro patas gorditas de madera clara
# torneadas apenas cónicas con regatón de goma, faldón de madera entre patas y escuadras de fijación bajo la tapa.
from kit import *

def modelo(K):
    W, D, H, E = 1.0, .70, .38, .030
    zb = H - E
    XL, YL = .385, .230          # centro de las patas y radio arriba
    clara = K.madera(0xc9a06a, eje='Z', veta=.8, brillo=.42)
    clara_x = K.madera(0xc9a06a, eje='X', veta=.8, brillo=.42)
    tapa = K.melamina(0xf2f0ea, brillo=.38, tinte=1)
    goma = K.goma(0x2a2b2e)

    # tapa: laminado grueso, esquinas muy redondas; canto con dos radios (4 anillos de perfil) en una sola malla
    def cont(d): return rrect(W - 2 * d, D - 2 * d, .15 - d, 7)
    perfil = [(.0055, E), (0, E - .0055), (0, .0055), (.0055, 0)]
    V, U, C = [], [], []; ns = len(cont(0)); EX = 1.0
    for d, h in perfil:
        for a_, b_ in cont(d): V.append((a_, b_, zb + h)); U.append((a_ * EX + .5, b_ * EX + .35))
    cp = [tuple(range(ns))] + [(i * ns + q, (i + 1) * ns + q, (i + 1) * ns + (q + 1) % ns, i * ns + (q + 1) % ns) for i in range(len(perfil) - 1) for q in range(ns)]
    cp.append(tuple((len(perfil) - 1) * ns + q for q in range(ns))[::-1])
    UF = [[U[i] for i in f] for f in cp]; UF[-1] = [(2.2 + (u - .5) * .35, (v - .35) * .35) for u, v in UF[-1]]   # cara de abajo: isla aparte
    K.pieza(V, cp, tapa, uvs=UF, suave=50, nombre='tapa', uv=1.3)

    # patas torneadas: levemente cónicas, hombro redondeado abajo
    pf = [(.0235, .006), (.0275, .0105), (.0350, .22), (.0390, zb + .002)]
    pata = K.torno(pf, (XL, YL, 0), clara, seg=10, nombre='pata', uv=3.2)
    K.copias(pata, [((-2 * XL, 0, 0), 0), ((0, -2 * YL, 0), 0), ((-2 * XL, -2 * YL, 0), 0)])
    # regatón de goma
    r1 = K.cil(.0245, .0064, (XL, YL, 0), goma, 'Z', 8, b=0, nombre='regaton', uv=.5, detalle=0)
    K.copias(r1, [((-2 * XL, 0, 0), 0), ((0, -2 * YL, 0), 0), ((-2 * XL, -2 * YL, 0), 0)])

    # faldón: bastidor de madera de 18 mm entre patas (un solo marco, las patas tapan las esquinas)
    ZA, HA = zb - .055, .055
    ext = rrect(2 * XL, 2 * YL, .012, 1); hue = rrect(2 * XL - .036, 2 * YL - .036, .004, 1)
    K.extruir(ext, HA, (0, 0, ZA), clara_x, huecos=[hue[::-1]], r=0, nombre='faldon', uv=2.2, detalle=1)
    # escuadras de fijación (bloque de madera en cada esquina bajo la tapa)
    for sx in (-1, 1):
        for sy in (-1, 1):
            K.caja((.07, .07, .014), (sx * (XL - .012), sy * (YL - .012), zb - .007), clara_x, r=0, nombre='escuadra', detalle=0, uv=.6)

    K.vista('pata', (.75, -.65, .22), (.40, -.23, .17), 32)
    K.vista('arriba', (.5, -1.2, 1.0), (0, 0, .30), 30)
    K.vista('bajo', (.9, -.7, .08), (0, 0, .30), 40)
