# Hoja vidriada de local: marco de aluminio anodizado oscuro, contravidrio, burlete, zócalo de acero, barral pasante cromado y franja esmerilada.
# Todo es simétrico respecto del eje de la hoja (sin textos) porque el juego la refleja para armar la otra hoja.
from kit import *

XB, XC = -.596, .5965            # canto de bisagras y canto de cierre (el burlete llega a .600)
Z0, Z1 = .008, 2.700             # luz de 8 mm al piso, tapada por la felpa
H = .021                         # media profundidad del marco
A, AZ = .050, .212               # ancho de parantes y travesaño superior / alto del travesaño inferior

def seccion(ancho):
    """media sección del perfil: (distancia desde el canto exterior, profundidad). Nariz redondeada, cara, buña y contravidrio curvo"""
    a = ancho
    return [(0, 0), (0, -.0145), (.0021, -.0190), (.0068, -H), (a - .0125, -H), (a - .0105, -.0185), (a - .0035, -.0172), (a - .0003, -.0132), (a, -.0040)]

def modelo(K):
    K.jaula = .0014 # corta: así las piezas apoyadas (zócalo, bocallave) no se imprimen borrosas sobre el marco de atrás
    alu = K.metal('aluminio', c=0x484b50, eje='Z', brillo=.38); alux = K.metal('aluminio', c=0x484b50, eje='X', brillo=.38)
    acero = K.metal('acero', c=0xd3d5d7, eje='X', brillo=.34); cromo = K.metal('cromo'); satin = K.metal('acero', c=0xb4b8bc, eje='Z')
    goma = K.goma(0x17181a); negro = K.liso(0x08090a, .8)

    for m_, q_ in ((alu, .55), (alux, .55), (acero, .65)): K.M[m_]['d']['metal'] = q_ # anodizado: capa mate sobre el metal

    def reflejos(N): # cromo del barral: franjas verticales claras y oscuras, como refleja un caño pulido
        g = N.xyz(N.n('NewGeometry').outputs['Normal'])[0]
        return dict(color=N.rampa(N.rango(g, -1, 1), [(0, lin(0x8b9096)), (.13, lin(0xe6e9ec)), (.24, lin(0x6b7076)), (.33, lin(0xd3d7db)), (.52, lin(0xf4f6f8)), (.70, lin(0xdde0e4)), (.80, lin(0x5d6268)), (.88, lin(0xe2e5e8)), (1, lin(0x8b9096))]), rug=.13, metal=.9)
    espejado = K.material('cromo_barral', reflejos)

    def perfil(sec, P, largo, mat, compr=8, tapa=False, uv=1, **kw):
        """barra recta: sec 2D llevada a 3D con P(d, y, s), s en 0..1. La textura se comprime a lo largo porque el color es parejo"""
        n = len(sec); f = .002 / largo; V = [P(d, y, s) for s in (0, 1 - (f if tapa else 0)) for d, y in sec]; L = [0]
        for a, b in zip(sec, sec[1:]): L.append(L[-1] + hypot(b[0] - a[0], b[1] - a[1]))
        F = [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]; U = [[(L[i], 0), (L[i + 1], 0), (L[i + 1], largo / compr), (L[i], largo / compr)] for i in range(n - 1)]
        if tapa: # punta superior con canto matado de 2 mm
            w = sec[-1][0]; V += [P(.002 + d * (w - .002) / w, y * .9, 1) for d, y in sec] + [P(w, 0, 1)]; k = largo / compr
            F += [(n + i, n + i + 1, 2 * n + i + 1, 2 * n + i) for i in range(n - 1)] + [tuple(range(2 * n, 3 * n + 1))]; U += [[(L[i], k), (L[i + 1], k), (L[i + 1], k + .004), (L[i], k + .004)] for i in range(n - 1)] + [[(d + 1, y) for d, y in sec] + [(w + 1, 0)]]
        a, b, c = (Vector(V[q]) for q in F[3][:3]) if n > 4 else (Vector(V[q]) for q in F[0][:3])
        if (b - a).cross(c - a).y > 0: F = [f[::-1] for f in F]; U = [u[::-1] for u in U]
        return K.pieza(V, F, mat, uvs=U, uv=uv, **kw)
    def sin_base(o, *cuales):
        """saca las tapas que quedan escondidas contra otra pieza"""
        bm = bmesh.new(); bm.from_mesh(o.data); zz = [v.co.z for v in bm.verts]; q = [min(zz), max(zz)]; bmesh.ops.delete(bm, geom=[f for f in bm.faces if any(all(abs(v.co.z - q[c]) < 1e-5 for v in f.verts) for c in cuales)], context='FACES'); bm.to_mesh(o.data); bm.free(); return o
    def atras(o): K.P[o.name]['cop'].append(Matrix.Diagonal((1, -1, 1, 1))); return o

    # --- marco: dos parantes de piso a dintel y dos travesaños que mueren contra ellos
    S = seccion(A); xi, xd = XB + A, XC - A
    for x0, sg in ((XB, 1), (XC, -1)): atras(perfil(S, lambda d, y, s: (x0 + sg * d, y, Z0 + (Z1 - Z0) * s), Z1 - Z0, alu, tapa=True, nombre='parante', suave=50))
    ta, tb = xi - .0105, xd + .0105
    atras(perfil(S, lambda d, y, s: (ta + (tb - ta) * s, y, Z1 - d), tb - ta, alux, nombre='travesano_sup', suave=50))
    atras(perfil(seccion(AZ), lambda d, y, s: (ta + (tb - ta) * s, y, Z0 + d), tb - ta, alux, compr=8, uv=.6, nombre='travesano_inf', suave=50))

    # --- vidrio de 8 mm con burlete de goma en todo el contorno
    zi, zs = Z0 + AZ, Z1 - A; cx, cz, vw, vh = (xi + xd) / 2, (zi + zs) / 2, xd - xi, zs - zi
    def marco2(x, z, m): return [(xi + m, zi + m), (xd - m, zi + m), (xd - m, zs - m), (xi + m, zs - m)]
    V = [(x, -.0100, z) for x, z in marco2(0, 0, -.001)] + [(x, -.0040, z) for x, z in marco2(0, 0, .0050)]
    F = [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)]; U = [[(0, i * .02), (.2, i * .02), (.2, i * .02 + .008), (0, i * .02 + .008)] for i in range(4)]
    atras(K.pieza(V, F, goma, uvs=U, uv=.6, nombre='burlete', detalle=1))
    V = [(x, y, z) for y in (-.0040, .0040) for x, z in marco2(0, 0, .0050)] # canto interno: cierra la ranura que se vería a través del vidrio
    K.pieza(V, F, goma, uvs=U, uv=.4, nombre='canto_burlete', detalle=1)
    def lamina_v(x0, x1, z0, z1, y, mat, nombre): atras(K.pieza([(x0, -y, z0), (x1, -y, z0), (x1, -y, z1), (x0, -y, z1)], [(0, 1, 2, 3)], mat, nombre=nombre))
    lamina_v(xi, xd, zi, zs, .0040, K.vidrio(0xb9d6d8, .17), 'vidrio')
    esm = K.vidrio(0xf4f8f8, .8)
    for a, b in ((1.120, 1.320), (1.084, 1.100), (1.340, 1.356)): lamina_v(xi + .005, xd - .005, a, b, .0043, esm, 'esmerilado')

    # --- zócalo de acero cepillado atornillado sobre el travesaño inferior
    zw, zh, zc = tb - ta - .036, .150, Z0 + .101; B = rrect(zw, zh, .015, 2, cx, zc); C = rrect(zw - .003, zh - .003, .0136, 2, cx, zc); m = len(B)
    V = [(x, -H + .0002, z) for x, z in B] + [(x, -H - .0018, z) for x, z in C]; F = [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)] + [tuple(range(m, 2 * m))]
    e = .5; U = [[(V[q][0] * e, V[q][2] + (0 if q >= m else (-.002 if V[q][2] < zc else .002))) for q in f] for f in F]
    atras(K.pieza(V, F, acero, uvs=U, nombre='zocalo', suave=25))
    # tornillos: disco mínimo de 6 triángulos con la cabeza abombada horneada
    pt = (cx - zw / 2 + .020, -H - .0026, zc - zh / 2 + .020); t = K.pieza([(x, 0, z) for x, z in circ(.0068, 8)], [tuple(range(8))], satin, pt, nombre='tornillo', detalle=0, uv=5)
    K.version_alta(t, K.torno([(.0070, -.0002), (.0062, .0003), (.0045, .0007), (.0022, .0009), (0, .0010)], pt, satin, 24, rot=(90, 0, 0), nombre='tornillo_alto', suave=70))
    for g in (0, 90): K.solo_relieve(K.caja((.0062, .0012, .0014), (pt[0], pt[1] - .0006, pt[2]), negro, r=0, rot=(0, g + 20, 0)))
    dx, dz = zw - .040, zh - .040; ds = [(i * dx / 2, 0, j * dz) for i in range(3) for j in range(2)]
    c = K.P[t.name]['cop']; c += [Matrix.Translation(d) for d in ds[1:]]; c += [Matrix.Diagonal((1, -1, 1, 1)) @ q for q in [Matrix.Identity(4)] + list(c)]

    # --- barral cromado de los dos lados, pasante en el vidrio con rosetas
    bx, by, r = .462, -.0385, .0115; b0, b1 = .780, 1.980
    b = K.torno([(r - .003, 0), (r, .003), (r, b1 - b0 - .003), (r - .003, b1 - b0)], (bx, by, b0), espejado, 12, nombre='barral', uv=.9)
    for q in b.data.uv_layers['UVMap'].data: q.uv.y = q.uv.y / 14 if q.uv.y < 5 else q.uv.y
    atras(b)
    for pf, sg, uv, det, base in (([(.0185, 0), (.0175, .0042)], 10, 1.6, 1, ()), ([(.0070, .0040), (.0070, .0290)], 6, 1, 1, (0, 1))):
        p = sin_base(K.torno(pf, (bx, -.0040, .930), cromo, sg, rot=(90, 0, 0), nombre='roseta', detalle=det, uv=uv, suave=55), *base)
        c = K.P[p.name]['cop']; c += [Matrix.Translation((0, 0, .900))]; c += [Matrix.Diagonal((1, -1, 1, 1)) @ q for q in [Matrix.Identity(4)] + list(c)]

    # --- cerradura en el parante de cierre: bocallave ovalada y cilindro
    lx, lz = XC - .0222, 1.030
    B = rrect(.0250, .074, .01249, 2, lx, lz); C = rrect(.0226, .0716, .01129, 2, lx, lz); m = len(B); V = [(x, -H + .0002, z) for x, z in B] + [(x, -H - .0022, z) for x, z in C]
    atras(K.pieza(V, [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)] + [tuple(range(m, 2 * m))], satin, nombre='bocallave', detalle=0, uv=2.4, suave=30))
    # la misma cerradura en 2 triángulos: queda escondida de cerca y la reemplaza en los niveles medio y lejano
    q = [(lx + a * .0122, -H - .0011, lz + b * .0365) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; atras(K.pieza(q, [(0, 1, 2, 3)], alu, nombre='bocallave_lejos', uv=2))
    atras(sin_base(K.torno([(.0086, 0), (.0080, .0032)], (lx, -H - .0020, lz + .012), cromo, 9, rot=(90, 0, 0), nombre='cilindro', detalle=0, uv=4, suave=30), 0))
    K.solo_relieve(K.caja((.0022, .002, .0085), (lx, -H - .0052, lz + .012), negro, r=0))

    # --- bisagras a pivote sobre el eje de giro, burlete de cierre y felpa de piso
    h = K.torno([(0, 0), (.0075, .0012), (.0075, .1088), (0, .11)], (-.600, 0, .300), satin, 4, ang=240, rot=(0, 0, 60), nombre='bisagra', detalle=0, uv=1.2, suave=50); K.copias(h, [(0, 0, 1.0), (0, 0, 2.0)])
    for z in (.337, .373): K.solo_relieve(K.cil(.0079, .0022, (-.600, 0, z - .0011), negro, seg=16, b=0))
    perfil([(0, .0055), (-.0032, .0032), (-.0032, -.0032), (0, -.0055)], lambda d, y, s: (XC - d - .0003, -y, Z0 + .004 + (Z1 - Z0 - .008) * s), 2.68, goma, compr=20, uv=.5, nombre='burlete_cierre', detalle=1)
    atras(K.pieza([(XB + .01, -.004, 0), (XC - .01, -.004, 0), (XC - .01, -.004, Z0 + .002), (XB + .01, -.004, Z0 + .002)], [(0, 1, 2, 3)], goma, uvs=[[(0, 0), (.1, 0), (.1, .01), (0, .01)]], uv=.6, nombre='felpa', detalle=1))

    K.vista('barral y cerradura', (.95, -.75, 1.35), (.47, 0, 1.12), 34)
    K.vista('zócalo', (-.35, -.42, .36), (-.47, 0, .12), 34)
    K.vista('esquina superior y bisagra', (-.95, -.62, 2.75), (-.50, 0, 2.50), 34)
    K.vista('jugador', (.9, -2.4, 1.7), (0, 0, 1.25), 55)
