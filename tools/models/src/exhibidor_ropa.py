# Exhibidor de ropa de tienda deportiva: bastidor negro, estantes de madera clara, barrales con prendas en perchas, ropa doblada y zapatillas.
from kit import *

def modelo(K):
    negro = K.pintura(0x2a2c30, brillo=.38, desgaste=.6)
    mad = K.madera(0xc9a06a, eje='X', brillo=.45)
    goma = K.goma(0x202225)
    cromo = K.metal('cromo')
    X, Y, H = .68, .42, 2.0
    # bastidores laterales: dos montantes, patín y travesaño superior por lado
    for sx in (-1, 1):
        for sy in (-1, 1): K.caja((.04, .04, H), (sx * X, sy * Y, 0), negro, r=0, base=True, nombre='montante', uv=.5)
        K.caja((.04, .92, .05), (sx * X, 0, .0), negro, r=0, base=True, nombre='patin', uv=.5)
        K.caja((.04, .88, .04), (sx * X, 0, H - .04), negro, r=0, base=True, nombre='cabezal', uv=.5)
        K.caja((.04, .88, .03), (sx * X, 0, 1.05), negro, r=0, base=True, nombre='travesano', detalle=1, uv=.4)
    tapon = [K.caja((.05, .05, .01), (sx * X, sy * Y, H), goma, r=0, base=True, nombre='tapon') for sx in (-1, 1) for sy in (-1, 1)]; K.solo_relieve(*tapon)
    # estantes de madera (frente) y divisor central
    for z in (.28, .58, .88):
        K.caja((1.30, .40, .03), (0, -.22, z), mad, r=0, base=True, nombre='estante', uv=.5)
    K.caja((.025, .40, .88), (0, -.22, .05), mad, r=0, base=True, nombre='divisor', uv=.5)
    K.caja((1.30, .03, .88), (0, -.025, .05), mad, r=0, base=True, nombre='fondoest', detalle=1, uv=.5)
    K.caja((1.30, .40, .04), (0, -.22, 1.02), mad, r=0, base=True, nombre='tapaest', uv=.5)
    # barrales
    bar = K.cano([(-.66, .22, 1.70), (.66, .22, 1.70)], .015, cromo, seg=4, tapas=False, nombre='barral', uv=.4)
    K.copias(bar, [((0, 0, -.64), 0)]) if False else None
    bar2 = K.cano([(-.66, .22, 1.08), (.66, .22, 1.08)], .015, cromo, seg=4, tapas=False, nombre='barral2', uv=.4)
    K.cano([(-.66, -.02, 1.95), (.66, -.02, 1.95)], .012, cromo, seg=6, tapas=False, nombre='barral3', detalle=1, uv=.4) if False else None
    # prendas en perchas (prototipos por color, repetidos sin rotar)
    def prenda(col, ancho, alto, z_top, x, y, manga=.22, det=3, tela=True):
        m = K.pintura(col, brillo=.8, desgaste=.05, grano=.3)
        aros = []
        for fz, fw, fd in ((0, 1.02, .9), (.30, 1.0, 1.1), (.62, .96, 1.0), (.88, .62, .8), (1, .16, .4)):
            z = z_top - alto * (1 - fz); w = ancho * fw; d = .011 * fd
            A = [(w / 2 * cos(a) ** 1 if False else (w / 2) * (1 if cos(a) >= 0 else -1) * abs(cos(a)) ** .6, d * sin(a) * 1.0, z) for a in [2 * pi * k / 6 for k in range(6)]]
            aros.append(A)
        V = [q for a in aros for q in a]; F_ = []; n = 6
        for i in range(len(aros) - 1):
            for q in range(n): t = (q + 1) % n; F_.append((i * n + q, i * n + t, (i + 1) * n + t, (i + 1) * n + q))
        F_.append(tuple(range(n))[::-1]); F_.append(tuple((len(aros) - 1) * n + q for q in range(n)))
        body = K.pieza(V, F_, m, (x, y, 0), nombre='prenda', suave=70, detalle=det, uv=1.0)
        bm = bmesh.new(); bm.from_mesh(body.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(body.data); bm.free()
        ms = K.caja((manga, .022, alto * .36), (x - ancho / 2 + manga / 2 - .04, y, z_top - alto * .26), m, r=0, rot=(0, 0, 0), nombre='manga', detalle=0, uv=.9)
        ms2 = K.caja((manga, .022, alto * .36), (x + ancho / 2 - manga / 2 + .04, y, z_top - alto * .26), m, r=0, nombre='manga2', detalle=0, uv=.9)
        perc = K.cano(curvar([(x - .2, y, z_top - alto * .02), (x, y, z_top + .02), (x + .2, y, z_top - alto * .02)], .02, 2), .003, cromo, seg=3, tapas=False, nombre='percha', detalle=0, uv=.3)
        gan = K.cano([(x, y, z_top + .02), (x, y, z_top + .06), (x + .012, y, z_top + .075)], .003, cromo, seg=3, tapas=False, nombre='gancho', detalle=0, uv=.3)
        return body, ms, ms2, perc, gan
    cols = [0xd8282c, 0x2a5cb8, 0x2b2d31, 0xf0f0ee, 0x2f8a4a, 0xe8b020]
    paso = .13; proto = {}; ZT0, ZT1 = 1.66, 1.04
    for fila, zt in enumerate((ZT0, ZT1)):
        for k in range(8):
            if fila == 1 and k == 5: continue
            ci = (k + fila * 2) % 6; x = -.455 + k * paso; y = .22 + (k - 3.5) * .03 + (.012 if fila else 0)
            if ci not in proto:
                proto[ci] = (prenda(cols[ci], .40, .58, zt, x, y, manga=.08, det=1), (x, y, zt))
            else:
                piezas, (x0, y0, z0) = proto[ci]
                for q in piezas: K.copias(q, [((x - x0, y - y0, zt - z0), 0)])
    # ropa doblada en los estantes
    for i, z in enumerate((.31, .61, .91)):
        for k, (x, alt, col) in enumerate(((-.42, .10, cols[i]), (-.42, .20, cols[(i + 1) % 6]), (-.14, .16, cols[(i + 2) % 6]), (.14, .08, cols[(i + 3) % 6]), (.42, .18, cols[(i + 4) % 6]))):
            if i == 0 and k in (3, 4): continue
            m = K.tela(col, trama=300, arrugas=.4)
            K.caja((.24, .26, alt), (x if x < 0 else x, -.22, z), m, r=0, base=True, nombre='doblada', detalle=(1 if i == 2 else 0), uv=.8)
    # zapatillas en el estante inferior
    mz = K.plastico(0xf2f2ee, brillo=.45); sola = K.goma(0xd6d6d0); suel = K.plastico(0x2a5cb8, brillo=.4)
    for x in (.16, .42):
        aros = []
        for fy, fw, fz in ((-.15, .55, .35), (-.08, .95, .8), (.04, 1.0, 1.0), (.12, .8, 1.0), (.16, .5, .9)):
            w = .09 * fw; h = .11 * fz; aros.append([(x + w / 2 * cos(a), -.22 + fy + 0, .31 + .02 + h / 2 + h / 2 * sin(a) * (.35 if fy < 0 else 1)) for a in [2 * pi * k / 6 for k in range(6)]])
        V = [q for a in aros for q in a]; F_ = []; n = 6
        for i in range(len(aros) - 1):
            for q in range(n): t = (q + 1) % n; F_.append((i * n + q, i * n + t, (i + 1) * n + t, (i + 1) * n + q))
        F_.append(tuple(range(n))[::-1]); F_.append(tuple((len(aros) - 1) * n + q for q in range(n)))
        z_ = K.pieza(V, F_, mz, nombre='zapatilla', suave=70, detalle=0, uv=.5)
        K.caja((.10, .34, .02), (x, -.22, .31), sola, r=.004, n=1, base=True, nombre='suela', detalle=1, uv=.4) if False else None
    K.vista('prendas', (.8, .9, 1.6), (0, .2, 1.3), 42)
    K.vista('estantes', (.6, -1.1, .9), (0, -.2, .6), 42)
    K.vista('frente', (0, -2.2, 1.3), (0, 0, 1.0), 50)
