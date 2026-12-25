# Placard de melamina: casco símil madera clara con zócalo retirado, dos cajones blancos y dos hojas corredizas
# en dos carriles (blancas con franja de madera), marcos de aluminio y tiradores embutidos.
from kit import *

def modelo(K):
    lat = K.madera(0xc9a06a, eje='Z', veta=.8)
    hor = K.madera(0xc9a06a, eje='X', veta=.8)
    blanco = K.melamina(0xf1efea)
    alu = K.metal('aluminio', eje='Z', c=0xbfc3c7, brillo=.38)
    oscuro = K.liso(0x4a4038, rug=.8)
    hueco = K.liso(0x62666b, rug=.45, metal=.7)
    K.fuerza_ao = .7

    def tabla(x0, x1, z0, z1, yf, yb, mat, c=.004, lados='BRTL', **kw):
        """tabla con canto redondeado al frente; solo las caras que se ven (sin dorso)"""
        V = []
        for d, y in ((c, yf), (0, yf + c), (0, yb)):
            V += [(x0 + d, y, z0 + d), (x1 - d, y, z0 + d), (x1 - d, y, z1 - d), (x0 + d, y, z1 - d)]
        F = [(0, 1, 2, 3)]
        for i, n in enumerate('BRTL'):
            j = (i + 1) % 4
            F.append((4 + i, 4 + j, j, i))
            if n in lados: F.append((8 + i, 8 + j, 4 + j, 4 + i))
        return K.pieza(V, F, mat, suave=55, **kw)

    # ---------- casco ----------
    XI = .775  # cara interior de los laterales
    def plano(V, mat, **kw): return K.pieza(V, [(0, 1, 2, 3)], mat, **kw)
    izq = tabla(-.8, -XI, 0, 2.1, -.3, .3, lat, c=.005, lados='LT', nombre='lateral_izq')
    der = tabla(XI, .8, 0, 2.1, -.3, .3, lat, c=.005, lados='TR', nombre='lateral_der')
    # cara interior de los laterales: solo la tira que se ve delante de las hojas
    y0, y1 = -.295, -.238
    plano([(-XI, y0, 0), (-XI, y1, 0), (-XI, y1, 2.062), (-XI, y0, 2.062)], lat, nombre='canto_izq', uv=.6)
    plano([(XI, y1, 0), (XI, y0, 0), (XI, y0, 2.062), (XI, y1, 2.062)], lat, nombre='canto_der', uv=.6)
    tabla(-XI, XI, 2.062, 2.1, -.3, -.24, hor, lados='B', nombre='techo')
    plano([(-XI, -.296, 2.1), (XI, -.296, 2.1), (XI, .3, 2.1), (-XI, .3, 2.1)], hor, nombre='tapa', uv=.3)
    tabla(-XI, XI, .070, .095, -.3, -.24, hor, lados='BT', nombre='piso')
    tabla(-XI, XI, .380, .412, -.3, -.24, hor, lados='BT', nombre='estante')
    tabla(-XI, XI, 0, .070, -.262, -.245, hor, c=.003, lados='', nombre='zocalo')
    # fondo oscuro que se adivina en las juntas
    K.pieza([(-XI, -.238, .08), (XI, -.238, .08), (XI, -.238, 2.07), (-XI, -.238, 2.07)], [(0, 1, 2, 3)], oscuro, nombre='fondo', uv=.2)

    # ---------- cajones (frentes) ----------
    cj = tabla(-XI + .005, -.0035, .100, .375, -.297, -.270, blanco, c=.004, nombre='cajon')
    K.copias(cj, [(XI - .0015, 0, 0)])

    # ---------- carriles de aluminio ----------
    tabla(-XI, XI, .412, .422, -.296, -.243, alu, c=.003, lados='T', nombre='carril_inf', uv=.6)
    tabla(-XI, XI, 2.042, 2.062, -.296, -.243, alu, c=.003, lados='B', nombre='carril_sup', uv=.6)

    # ---------- hojas corredizas: la izquierda va por el carril de adelante ----------
    Z0, Z1, A, B = .415, 2.041, .930, 1.330   # alto de la hoja y franja de madera
    W, M = .795, .020                          # ancho de hoja y de parante
    YF, DY = -.290, .025                       # frente de la hoja delantera y salto al carril de atrás
    X0, DX = -XI, 2 * XI - W                   # borde izquierdo y corrimiento de la segunda hoja
    hojas = [(DX, DY, 0)]
    for z0, z1, mat, n in ((Z0, A, blanco, 'paño_bajo'), (A, B, hor, 'franja'), (B, Z1, blanco, 'paño_alto')):
        p = tabla(X0 + M - .002, X0 + W - M + .002, z0, z1, YF, YF + .02, mat, c=0, lados='', nombre=n)
        # la franja de la segunda hoja va girada 180° sobre su centro: la sombra horneada del tirador cae bajo su tirador
        K.copias(p, [((2 * X0 + W + DX, DY, A + B), (0, 180, 0))] if n == 'franja' else hojas)
    for z in (A, B):
        K.copias(tabla(X0 + M - .001, X0 + W - M + .001, z - .007, z + .007, YF - .003, YF + .002, alu, c=.0025, lados='BT', nombre='travesaño', detalle=1, uv=.7), hojas)
    par = tabla(X0, X0 + M, Z0, Z1, YF - .006, YF + .020, alu, c=.004, lados='LR', nombre='parante', uv=.7)
    K.copias(par, [(W - M, 0, 0), (DX, DY, 0), (DX + W - M, DY, 0)])

    # ---------- tiradores embutidos: aro de aluminio y cazoleta oscura ----------
    def estadio(w, h, y, cx, cz, n=6):
        r = w / 2; d = h / 2 - r
        return [(cx + r * cos(a), y, cz + s * d + r * sin(a)) for s, a0 in ((1, 0), (-1, pi)) for a in (a0 + pi * i / n for i in range(n + 1))]
    def aro(cx, cz, yb, w, h, nombre):
        """aro (se apoya en la cara y=yb) + fondo de la cazoleta; devuelve las dos piezas"""
        aros = [estadio(w, h, yb + .001, cx, cz), estadio(w - .006, h - .006, yb - .005, cx, cz),
                estadio(w - .016, h - .016, yb - .005, cx, cz), estadio(w - .022, h - .022, yb - .0008, cx, cz)]
        a = K.loft(aros, alu, tapas=False, nombre=nombre, detalle=1, suave=50, uv=1.1)
        m = len(aros[3])
        f = K.pieza(aros[3], [tuple(range(m))], hueco, nombre=nombre + '_fondo', detalle=1, uv=1.0)
        return a, f
    # hojas: verticales, cerca del canto exterior de cada una
    xt, zt = X0 + M + .048, (A + B) / 2
    for p in aro(xt, zt, YF, .046, .200, 'tirador'):
        K.copias(p, [(DX + W - 2 * xt + 2 * X0, DY, 0)])
    # cajones: horizontales, arriba al centro
    cx, cz = (-XI + .005 - .0035) / 2, .305
    for p in aro(cx, cz, -.297, .046, .200, 'tirador_cajon'):
        # se gira 90° sobre su propio centro (en la misma pieza, para que la veta del metal siga)
        for v in p.data.vertices:
            x, z = v.co.x - cx, v.co.z - cz; v.co.x, v.co.z = cx + z, cz - x
        p.data.update()
        K.copias(p, [(XI - .0015, 0, 0)])

    K.vista('arriba', (.9, -1.1, 2.45), (.55, -.28, 1.99), 36)
    K.vista('tiradores', (-1.15, -1.25, 1.35), (-.45, -.29, .95), 36)
    K.vista('cajones', (.75, -1.35, .80), (.15, -.29, .28), 34)
    K.vista('cruce', (.55, -1.0, 1.75), (.02, -.28, 1.30), 34)
