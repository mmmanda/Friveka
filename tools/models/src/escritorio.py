# Escritorio de oficina pública: dos tableros de madera a tope sobre tres patas metálicas de columna con pie arqueado,
# faldón al frente (-Y, público), cajonera del lado del empleado (+Y), pasacables. Libre arriba.
from kit import *

def largo(P): return [0] + [sum((Vector(P[j + 1]) - Vector(P[j])).length for j in range(i + 1)) for i in range(len(P) - 1)]

def modelo(K):
    W, F, H, E = 1.7, .6, .78, .030                       # medio ancho, medio fondo, alto, espesor de tapa
    K.ao = .32; K.fuerza_ao = .7                          # sombra de contacto local: debajo de la tapa no queda "sucio"
    zt = H - E; COL = -.17; X0 = 1.47                     # bajo de la tapa · y de las columnas · x de las patas de los extremos
    tapa = K.madera(0x96754e, eje='X', veta=.65, brillo=.42)
    frente = K.madera(0xa47c54, eje='X', veta=.55, brillo=.46)   # verticales: algo más cálido, a la sombra se iba al verde oliva
    for n_, c_, t in ((tapa, 0x96754e, .28), (frente, 0xa47c54, .42)):   # melamina símil madera: veta pareja, sin manchones
        d_ = K.M[n_]['d']; d_['color'] = K.M[n_]['N'].mezcla(t, d_['color'], lin(c_))
    grafito = K.pintura(0x3a3d42, brillo=.46, desgaste=.6)
    K.M[grafito]['d']['rug'] = .5                          # pintura en polvo pareja, sin manchas de brillo
    acero = K.metal('acero', eje='X')
    negro = K.plastico(0x1f2124, brillo=.45)
    fondo = K.liso(0x4a3a28, .8)
    # canto de ABS: los costados de la tapa van en un tono más oscuro que la cara; junta fina entre los dos tableros
    m = K.M[tapa]; N = m['N']; g = N.n('NewGeometry'); nz = N.xyz(g.outputs['True Normal'])[2]; x = N.xyz(N.pos())[0]
    c = N.mezcla(N.rango(nz, .80, .60), m['d']['color'], N.mezcla(.85, m['d']['color'], lin(0x5e442b)))
    y = N.xyz(N.pos())[1]; roce = N.mat('MULTIPLY', N.mat('MULTIPLY', N.rango(y, .42, .59), N.rango(nz, .8, .95)), N.rango(N.ruido(9, 4, .6), .35, .75))   # roce satinado donde apoya los brazos el empleado
    c = N.mezcla(N.mat('MULTIPLY', roce, .28), c, lin(0xc9ab84)); m['d']['rug'] = N.mat('SUBTRACT', m['d']['rug'], N.mat('MULTIPLY', roce, .14))
    m['d']['color'] = N.mezcla(N.rango(x, .006, .001, 0, .45), c, lin(0x2a1c10))

    # ---- piezas de una sola isla de textura (la veta y los cantos siguen sin cortes y los niveles lejanos quedan limpios)
    def placa(cont, perfil, lleva, mat, ex=1, alto_canto=1, **kw):
        """alto_canto = cuánto más textura recibe el canto (si no, 3 cm son 4 píxeles y se ve borroso).
        cont(d) = contorno 2D metido d hacia adentro; perfil = [(d, hondo)] del centro hacia el borde; lleva(a, b, hondo) -> punto 3D. ex = compresión de textura a lo largo de la veta"""
        L = largo([(d, h, 0) for d, h in perfil]); V, U = [], []
        for (d, h), l in zip(perfil, L): V += [lleva(a, b, h) for a, b in cont(d)]; U += [(a * ex, b) for a, b in cont(perfil[0][0] - l * alto_canto)]
        s = len(cont(0)); ab = kw.pop('abierto', False); C = [tuple(range(s))] + [(i * s + q, (i + 1) * s + q, (i + 1) * s + (q + 1) % s, i * s + (q + 1) % s) for i in range(len(perfil) - 1) for q in range(s - 1 if ab else s)]
        o = K.pieza(V, C, mat, uvs=[[U[i] for i in f] for f in C], suave=50, **kw); return o
    def piel(aros, mat, cerrado=False, **kw):
        """tira que une secciones, desenrollada entera"""
        s = len(aros[0]); A = max(aros, key=lambda a: largo(a)[-1]); S = largo(list(A) + ([A[0]] if cerrado else [])); M = largo([sum((Vector(p) for p in a), Vector()) / s for a in aros]); n = s if cerrado else s - 1
        C = [(i * s + q, i * s + (q + 1) % s, (i + 1) * s + (q + 1) % s, (i + 1) * s + q) for i in range(len(aros) - 1) for q in range(n)]; U = [[(S[q], M[i]), (S[q + 1], M[i]), (S[q + 1], M[i + 1]), (S[q], M[i + 1])] for i in range(len(aros) - 1) for q in range(n)]
        return K.pieza([p for a in aros for p in a], C, mat, uvs=U, suave=50, **kw)

    # --- tapa: tablero derecho con esquinas exteriores redondas; el izquierdo es su espejo (veta a libro)
    def cont(d, R=.055, n=5):
        r = R - d; a = [(0, -(F - d))]
        for sy, a0 in ((-1, -pi / 2), (1, 0)): a += [(W - R + r * cos(a0 + pi / 2 * i / n), sy * (F - R) + r * sin(a0 + pi / 2 * i / n)) for i in range(n + 1)]
        return a + [(0, F - d)]
    K.espejo(placa(cont, [(.007, 0), (.0022, .0022), (0, .007), (0, E - .004), (.004, E)], lambda a, b, h: (a, b, H - h), tapa, .66, 2.2, nombre='tapa', abierto=True))
    b = [(*p, zt) for p in cont(.004)]; K.espejo(K.pieza(b, [tuple(range(len(b)))[::-1]], fondo, nombre='bajo_tapa', uv=.15))

    # --- patas: pie arqueado + columna portacables + ménsula. La del extremo derecho es la original
    est = [(-.500, .044, .0115, .0125), (-.495, .056, .0115, .028), (-.480, .061, .012, .036), (-.33, .066, .020, .050), (COL - .085, .072, .026, .072), (COL + .085, .072, .028, .072), (.12, .066, .026, .054), (.480, .061, .012, .036), (.495, .056, .0115, .028), (.500, .044, .0115, .0125)]
    def sec(y, w, z0, z1): h = w / 2; c = min(.011, (z1 - z0) * .6); return [(-h, y, z0), (-h, y, z1 - c), (-h + .012, y, z1), (h - .012, y, z1), (h, y, z1 - c), (h, y, z0)]
    otras = [(-X0, 0, 0), (-2 * X0, 0, 0)]
    K.copias(piel([sec(*e) for e in est], grafito, en=(X0, 0, 0), nombre='pie', uv=.9), otras)
    K.copias(piel([[(a, b, z) for a, b in rrect(.050 + g, .150 + g, .023 + g / 2, 2)] for z, g in ((.069, .008), (.080, .008), (.085, 0), (zt - .034, 0))], grafito, True, en=(X0, COL, 0), nombre='columna', uv=.8), otras)
    for i, a in enumerate((-.011, .011)): K.solo_relieve(K.caja((.0025, .0016, zt - .16), (X0 + a, COL + .0755, (zt + .08) / 2), negro, r=0, nombre='canal%d' % i))   # tapa del canal de cables
    K.solo_relieve(K.caja((.0016, .0025, zt - .16), (X0 + .0255, COL, (zt + .08) / 2), negro, r=0, nombre='canal_lado'))
    K.copias(piel([[(-.03, y, zt), (-.03, y, z), (.03, y, z), (.03, y, zt)] for y, z in ((-.5001, zt - .001), (-.50, zt - .018), (COL - .1, zt - .040), (COL + .1, zt - .040), (.50, zt - .018), (.5001, zt - .001))], grafito, en=(X0, 0, 0), nombre='mensula', uv=.35, detalle=0), otras)
    niv = K.torno([(.022, 0), (.022, .013)], (X0, -.45, 0), negro, 7, nombre='nivelador', detalle=0, uv=.6); K.copias(niv, [(0, .90, 0)] + [(a[0], d, 0) for a in otras for d in (0, .90)])
    K.espejo(piel([[(x_, COL + a, zt - .0325 + b_) for a, b_ in ((-.015, -.03), (.015, -.03), (.015, .03), (-.015, .03))] for x_ in (.02, X0 - .02)], grafito, True, nombre='viga', uv=.8, detalle=0))

    # --- faldón: dos paneles atornillados a las columnas, esquinas inferiores exteriores redondas
    yf = COL - .075 - .018; L = X0 + .075; ZF, ZB = zt - .040, .300
    def cf(d, n=3):
        R = .05; r = R - d; a = [(.004 + d, ZF - d), (.004 + d, ZB + d)]
        return a + [(L - R + r * cos(-pi / 2 + pi / 2 * i / n), ZB + R + r * sin(-pi / 2 + pi / 2 * i / n)) for i in range(n + 1)] + [(L - d, ZF - d)]
    K.espejo(placa(cf, [(.004, 0), (.0012, .0012), (0, .004), (0, .018)], lambda a, b, h: (a, yf + h, b), frente, .66, 2.2, nombre='faldon', uv=1.05))
    q = cf(0); K.espejo(K.pieza([(a, yf + .018, b) for a, b in q], [tuple(range(len(q)))[::-1]], frente, nombre='faldon_atras', uv=.35))
    for i, (a, b) in enumerate((a, b) for a in (.015, X0) for b in (ZF - .045, ZB + .075)):   # tornillos a las columnas (horneados: el panel espejado los comparte)
        K.solo_relieve(K.torno([(.0165, -.001), (.0165, .0006), (0, .0007)], (a, yf, b), negro, 14, rot=(90, 0, 0), nombre='arandela%d' % i),
                       K.torno([(.011, .0006), (.009, .0036), (0, .0046)], (a, yf, b), acero, 14, rot=(90, 0, 0), nombre='tornillo%d' % i))

    # --- cajonera del lado del empleado: cuerpo de chapa, zócalo retirado, tres frentes de madera con manija de arco
    cx, cw, y0, y1, z0 = 1.17, .43, -.02, .50, .055
    ct = lambda r, s: [(a, b_) for a, b_ in rrect(cw - 2 * s, y1 - y0 - 2 * s, r, 2, cx, (y0 + y1) / 2)]
    K.pieza(*(lambda o: (o, [tuple(range(len(o)))[::-1]]))([(a, b_, z0) for a, b_ in ct(.012, 0)]), negro, nombre='piso_cajonera', uv=.2, detalle=0)
    piel([[(a, b_, z) for a, b_ in ct(.012, 0)] for z in (z0, zt)], grafito, True, nombre='cajonera', uv=.6)
    piel([[(a, b_, z) for a, b_ in rrect(cw - .05, y1 - y0 - .06, .01, 1, cx, (y0 + y1) / 2)] for z in (0, z0)], negro, True, nombre='zocalo', uv=.4, detalle=1)
    z = zt - .010; man = None
    for i, h in enumerate((.150, .200, .315)):
        cq = lambda d: [(a, b_) for a, b_ in rrect(cw - .014 - 2 * d, h - 2 * d, max(.0004, .0035 - d), 1, 0, z - h / 2)]
        placa(cq, [(.0035, 0), (.001, .001), (0, .0035), (0, .018)], lambda a, b_, k: (cx - a, y1 + .018 - k, b_), frente, .72, nombre='cajon%d' % i, uv=(1.25, 1.15, 1.05)[i])
        zm = z - .078
        if i == 0:
            man = K.cano(curvar([(cx - .080, y1 + .016, zm), (cx - .070, y1 + .046, zm), (cx + .070, y1 + .046, zm), (cx + .080, y1 + .016, zm)], .022, 2), .0058, acero, seg=6, tapas=False, nombre='manija', detalle=1, uv=1.5); zm0 = zm
            K.solo_relieve(K.cil(.0095, .003, (cx + .165, y1 + .0175, z - .034), acero, 'Y', 16, nombre='cerradura'), K.caja((.0022, .002, .010), (cx + .165, y1 + .0212, z - .034), negro, r=0, nombre='ojo'))
        else: K.copias(man, [(0, 0, zm - zm0)])
        z -= h + .004

    # --- pasacables (uno por tablero, lejos del empleado y por detrás del faldón, así el cable baja escondido)
    pc = K.torno([(.041, 0), (.0385, .0030), (0, .0030)], (.86, -.09, H), negro, 16, nombre='pasacables', detalle=0, uv=3); K.espejo(pc)
    oscuro = K.liso(0x060607, .9); A = [(a, b_, 0) for r in (.0318, .0292) for a, b_ in circ(r, 24)]
    K.solo_relieve(K.pieza(A, [(i, (i + 1) % 24, 24 + (i + 1) % 24, 24 + i) for i in range(24)], oscuro, (.86, -.09, H + .0036), nombre='ranura_tapa'),
                   K.extruir(rrect(.020, .026, .008, 4), .0006, (.86, -.09 + .018, H + .0032), oscuro, r=0, nombre='paso_cable'))

    # --- chapita de inventario
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new('RGB', (420, 180), (214, 216, 214)); q = ImageDraw.Draw(im); f = lambda n: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', n)
    q.rectangle((0, 0, 419, 66), fill=(40, 44, 50)); q.text((210, 34), 'INVENTARIO', font=f(50), fill=(240, 240, 238), anchor='mm'); q.text((210, 122), 'N° 04187', font=f(78), fill=(30, 32, 36), anchor='mm')
    K.cartel(im, .077, .033, (cx - cw / 2 - .0006, .41, .600), rot=(0, 0, -90), nombre='chapita', detalle=0, uv=4, rug=.4)

    K.vista('empleado', (.1, 2.3, 1.6), (.7, .1, .42), 42)
    K.vista('cajonera', (.55, 1.25, 1.0), (1.12, .42, .42), 38)
    K.vista("pata y canto", (2.0, -.95, .72), (1.45, -.25, .68), 30)
    K.vista("columna y pie", (2.35, .55, .62), (1.45, -.2, .2), 34)
