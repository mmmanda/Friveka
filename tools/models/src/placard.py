# Placard de melamina: casco símil madera clara con zócalo retirado, dos cajones blancos y dos hojas corredizas
# en dos carriles (blancas con franja de madera), marcos de aluminio y tiradores embutidos.
from kit import *

def modelo(K):
    base = lin(0xc9a06a)
    def veta(eje):
        """símil madera legible a 64-90 px/m: bandas de 2 a 12 cm a lo largo de eje, contraste moderado"""
        def f(N):
            v = N.coord({'X': (.6, 15, 15), 'Z': (15, 15, .6)}[eje])
            g = N.ruido(1.1, 3, .55, .3, v); raya = N.ruido(2.4, 2, .5, .15, v)
            col = N.rampa(g, [(.34, mezcla(base, (0, 0, 0), .27)), (.47, mezcla(base, (0, 0, 0), .06)), (.55, base), (.68, mezcla(base, (1, .86, .62), .11))])
            col = N.mezcla(N.rango(raya, .56, .66, 0, .5), col, mezcla(base, (0, 0, 0), .36))
            col = N.mezcla(N.mat('MULTIPLY', N.borde(.003), .35), col, mezcla(base, (1, .9, .72), .45))
            return dict(color=col, rug=N.rango(g, .3, .7, .4, .55), relieve=raya, prof=.0004)
        return K.material('veta' + eje, f)
    lat, hor = veta('Z'), veta('X')
    def fb(N):
        # melamina blanca lisa, apenas más clara arriba que abajo (sin moteado: a baja densidad se veía sucia)
        z = N.xyz(N.pos())[2]
        return dict(color=N.rampa(N.rango(z, .1, 2.05, 0, 1), [(0, lin(0xeae8e3)), (1, lin(0xf4f2ed))]), rug=.34)
    blanco = K.material('blanco_placard', fb)

    def con_tirador(nombre, fondo, cx, cz, w, h):
        """mismo material con la marca oscura del tirador pintada debajo: de cerca la tapa el aro; de lejos sigue leyéndose"""
        def f(N):
            x, y, z = N.xyz(N.pos())
            def dentro(v, c, m): return N.rango(N.mat('ABSOLUTE', N.mat('SUBTRACT', v, c)), m / 2 - .003, m / 2 + .003, 1, 0)
            if fondo == blanco: col = lin(0xeeece7); d = dict(rug=.34)
            else:
                v = N.coord((.6, 15, 15)); g = N.ruido(1.1, 3, .55, .3, v); col = N.rampa(g, [(.34, mezcla(base, (0, 0, 0), .27)), (.47, mezcla(base, (0, 0, 0), .06)), (.55, base), (.68, mezcla(base, (1, .86, .62), .11))]); d = dict(rug=.48)
            d['color'] = N.mezcla(N.mat('MULTIPLY', dentro(x, cx, w), dentro(z, cz, h)), col, lin(0x45484d)); return d
        return K.material(nombre, f)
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
    K.espejo(izq)
    # cara interior de los laterales: solo la tira que se ve delante de las hojas
    y0, y1 = -.295, -.238
    K.espejo(plano([(-XI, y0, 0), (-XI, y1, 0), (-XI, y1, 2.062), (-XI, y0, 2.062)], lat, nombre='canto_izq', uv=.4))
    tabla(-XI, XI, 2.062, 2.1, -.3, -.24, hor, lados='B', nombre='techo')
    plano([(-XI, -.296, 2.1), (XI, -.296, 2.1), (XI, .3, 2.1), (-XI, .3, 2.1)], hor, nombre='tapa', uv=.22)
    tabla(-XI, XI, .070, .095, -.3, -.24, hor, lados='BT', nombre='piso')
    tabla(-XI, XI, .380, .412, -.3, -.24, hor, lados='BT', nombre='estante')
    tabla(-XI, XI, 0, .070, -.262, -.245, hor, c=.003, lados='', nombre='zocalo')
    # fondo oscuro que se adivina en las juntas
    K.pieza([(-XI, -.238, .08), (XI, -.238, .08), (XI, -.238, 2.07), (-XI, -.238, 2.07)], [(0, 1, 2, 3)], oscuro, nombre='fondo', uv=.2)

    # ---------- cajones (frentes) ----------
    ccx, ccz = (-XI + .005 - .0035) / 2, .305
    cj = tabla(-XI + .005, -.0035, .100, .375, -.297, -.270, con_tirador('frente_cajon', blanco, ccx, ccz, .192, .038), c=.004, nombre='cajon', uv=.8)
    K.copias(cj, [(XI - .0015, 0, 0)])
    # junta oscura entre los dos cajones
    plano([(-.0042, -.2974, .100), (.0012, -.2974, .100), (.0012, -.2974, .375), (-.0042, -.2974, .375)], oscuro, nombre='junta', uv=.5, detalle=1)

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
        if n == 'franja': mat = con_tirador('franja_t', hor, X0 + M + .048, (A + B) / 2, .038, .192)
        p = tabla(X0 + M - .002, X0 + W - M + .002, z0, z1, YF, YF + .02, mat, c=0, lados='', nombre=n, uv=1.0 if n == 'franja' else .45)
        # la franja de la segunda hoja va girada 180° sobre su centro: la sombra horneada del tirador cae bajo su tirador
        K.copias(p, [((2 * X0 + W + DX, DY, A + B), (0, 180, 0))] if n == 'franja' else hojas)
    for z in (A, B):
        K.copias(tabla(X0 + M - .001, X0 + W - M + .001, z - .007, z + .007, YF - .003, YF + .002, alu, c=.0025, lados='BT', nombre='travesaño', detalle=1, uv=1.2), hojas)
    # perfiles horizontales del marco de cada hoja (zócalo de la hoja más alto, como el real con rodamientos)
    for z0, z1, n in ((Z0, Z0 + .030, 'perfil_inf'), (Z1 - .018, Z1, 'perfil_sup')):
        K.copias(tabla(X0 + M - .001, X0 + W - M + .001, z0, z1, YF - .004, YF + .002, alu, c=.003, lados='BT', nombre=n, uv=1.0), hojas)
    par = tabla(X0, X0 + M, Z0, Z1, YF - .006, YF + .020, alu, c=.004, lados='LR', nombre='parante', uv=.7)
    K.copias(par, [(W - M, 0, 0), (DX, DY, 0), (DX + W - M, DY, 0)])

    # ---------- tiradores embutidos: aro de aluminio y cazoleta oscura ----------
    def estadio(w, h, y, cx, cz, n=6):
        r = w / 2; d = h / 2 - r
        return [(cx + r * cos(a), y, cz + s * d + r * sin(a)) for s, a0 in ((1, 0), (-1, pi)) for a in (a0 + pi * i / n for i in range(n + 1))]
    def fc(N):
        # cazoleta: sombra arriba y reflejo abajo, para que se lea hundida
        z = N.xyz(N.pos())[2]; zm = N.mat('MODULO', z, 10)
        return dict(color=N.rampa(N.rango(zm, .22, 1.34, 0, 1), [(0, lin(0x565a60)), (1, lin(0x44474c))]), rug=.4, metal=.7)
    cazoleta = K.material('cazoleta', fc)
    def aro(cx, cz, yb, w, h, nombre):
        """aro (se apoya en la cara y=yb) + fondo de la cazoleta; devuelve las dos piezas"""
        aros = [estadio(w, h, yb + .001, cx, cz), estadio(w - .006, h - .006, yb - .005, cx, cz),
                estadio(w - .016, h - .016, yb - .005, cx, cz), estadio(w - .022, h - .022, yb - .0008, cx, cz)]
        a = K.loft(aros, alu, tapas=False, nombre=nombre, detalle=1, suave=50, uv=1.1)
        m = len(aros[3])
        f = K.pieza(aros[3], [tuple(range(m))], cazoleta, nombre=nombre + '_fondo', detalle=1, uv=1.0)
        return a, f
    # hojas: verticales, cerca del canto exterior de cada una
    xt, zt = X0 + M + .048, (A + B) / 2
    for p in aro(xt, zt, YF, .046, .200, 'tirador'):
        K.copias(p, [(DX + W - 2 * xt + 2 * X0, DY, 0)])
    # cajones: horizontales, arriba al centro
    cx, cz = ccx, ccz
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
