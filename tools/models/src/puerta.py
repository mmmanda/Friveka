# Puerta de entrada de departamento: marco de madera con contramarcos ingleteados + hoja de cuatro tableros moldurados.
# La hoja va cerrada en su lugar y abre hacia +Y girando sobre el eje de bisagras (x=-0.47, y=0).
# Prueba de apertura: PUERTA_ABIERTA=90 TALLER=<otra carpeta> bash hacer.sh puerta
from kit import *
from PIL import Image, ImageDraw, ImageFilter

LUZ, ALTO = .47, 2.04                       # media luz libre del marco (0,94 m) = eje de bisagras; alto libre
Z0, Z1 = .008, 2.037                        # la hoja: 8 mm de luz abajo, 3 mm arriba
HX = .467                                   # media hoja: 3 mm de juego por lado
E = .0225; YC = -.0195                      # media hoja de espesor (45 mm) y su plano medio
MX, SX = .056, .352                         # medio montante central y borde interior de los largueros
ZB, ZM0, ZM1, ZT = .235, .815, .965, 1.915  # travesaños: abajo, medio (dos bordes) y arriba
HXC, HZ = .409, 1.045                       # eje del picaporte
LEJOS = Vector((0, 3, 0)); SUELTA = Vector((2, 3, 0)) # la hoja se hornea separada del marco (ver colocar)
MARCO_LEJOS = Vector((-3.5, 0, 0))

class Lugares(list):
    """Lugares donde se exporta una pieza. A diferencia de copias(), reemplaza a la original: así la hoja se hornea lejos del
    marco y el canto y el rebaje no quedan negros (sombra de la puerta cerrada) cuando el juego la abre."""
    def __iter__(s): return iter(())        # no hacen sombra al hornear
    def __radd__(s, otra): return [s[i] for i in range(len(s))]
class Niveles(tuple):
    """detalle= con la lista exacta de niveles en que se ve la pieza: permite dibujar a mano el nivel lejano"""
    def __ge__(s, n): return n in s
CERCA, CERCA_MEDIO, MEDIO_LEJOS, LEJANO = Niveles((0,)), Niveles((0, 1)), Niveles((1, 2)), Niveles((2,))

def yf(h): return YC - E + h                # cara de adelante; h = hundido
def orientar(o, centro):
    """todas las caras mirando hacia afuera de 'centro'"""
    c = Vector(centro); me = o.data
    if sum(p.area * p.normal.dot(p.center - c) for p in me.polygons) < 0: me.flip_normals()
    return o

def veta(K, nombre, c, eje, tinte=0, sombra=None, brillo=.4):
    """madera lustrada de veta fina y continua. sombra(N) = factor que oscurece rincones y juntas"""
    def f(N):
        a = lin(c); osc = mezcla(a, (.16, .07, .03) if tinte else (0, 0, 0), .42); cla = mezcla(a, (1, .9, .74), .10 if not tinte else .5); E_ = {'X': (.7, 13, 13), 'Z': (13, 13, .7)}[eje]; v = N.coord(E_)
        g = N.ruido(1.25, 4, .55, 1.1, v); fi = N.ruido(6, 3, .6, .3, v); po = N.ruido(11, 2, .6, 0, v)
        col = N.rampa(g, [(.26, mezcla(a, osc, .8)), (.45, mezcla(a, osc, .25)), (.58, a), (.75, cla)]); col = N.mezcla(N.rango(fi, .42, .66, .5, 0), col, osc); col = N.mezcla(N.rango(po, .6, .74, 0, .4), col, osc)
        if sombra is not None: col = N.mezcla(1, col, sombra(N), 'MULTIPLY')
        return dict(color=col, rug=N.rango(fi, .3, .7, brillo + .1, brillo - .04), tinte=tinte, relieve=fi, prof=.0004)
    return K.material('veta' + nombre, f)

def modelo(K):
    def prod(N, *f):
        q = f[0]
        for x in f[1:]: q = N.mat('MULTIPLY', q, x)
        return q
    def s_hoja(N): # rincón contra el tope del marco y canto de la hoja
        p = N.xyz(N.pos()); x = N.mat('ABSOLUTE', p[0]); return prod(N, N.rango(x, .435, .458, 1, .82), N.rango(p[2], 2.0, 2.028, 1, .82), N.rango(x, HX - .003, HX - .0005, 1, .7))
    def s_trav(N): p = N.xyz(N.pos()); x = N.mat('ABSOLUTE', p[0]); return prod(N, s_hoja(N), N.rango(x, SX - .005, SX - .001, 1, .68))
    def s_tab(N): h = N.mat('SUBTRACT', N.xyz(N.pos())[1], LEJOS.y + yf(0)); return prod(N, N.rango(h, .004, .0122, 1, .66), N.rango(h, .0126, .0136, 1, .78))
    def s_marco(N): # el rebaje donde cierra la hoja queda en penumbra
        p = N.xyz(N.pos()); d = N.mat('MAXIMUM', N.mat('SUBTRACT', N.mat('ABSOLUTE', p[0]), LUZ), N.mat('SUBTRACT', p[2], ALTO)); dentro = N.rango(d, .0002, .0012, 1, 0); reb = N.mat('MULTIPLY', dentro, N.rango(p[1], -.0445, -.0425, 0, 1)); tope = N.mat('MULTIPLY', N.rango(d, -.0108, -.0118, 0, 1), N.rango(p[1], -.0650, -.0620, 0, 1))  # el canto del tope no brilla como chapa
        return prod(N, N.mat('SUBTRACT', 1, N.mat('MULTIPLY', reb, .5)), N.mat('SUBTRACT', 1, N.mat('MULTIPLY', tope, .3)))
    CL, CM = 0xf6f1e8, 0x70401f
    zl, zt, zm = veta(K, 'larguero', CL, 'Z', 1, s_hoja), veta(K, 'tablero', CL, 'Z', 1, s_tab), veta(K, 'montante', CL, 'Z', 1); xt = veta(K, 'travesano', CL, 'X', 1, s_trav); mz, mx = veta(K, 'jamba', CM, 'Z', 0, s_marco), veta(K, 'cabezal', CM, 'X', 0, s_marco)
    acero = K.metal('acero', eje='Z', brillo=.3, c=0xcbc7bd); lev = K.metal('acero', eje='X', brillo=.24, c=0xd3cfc5); negro = K.liso(0x101113, rug=.7); lente = K.vidrio_opaco(0x0c1218); goma = K.goma(0x2a2624)

    # ================= MARCO =================
    # sección de la jamba: (d = distancia desde la luz hacia afuera, y). Contramarco moldurado adelante y atrás, tope y rebaje
    SEC = [(0, -.0436), (0, .0010), (.0030, .0040), (.0155, .0040), (.0170, .0105), (.0225, .0120), (.0300, .0105), (.0440, .0120), (.0525, .0160), (.0560, .0190), (.0770, .0190), (.0800, .0160),
           (.0800, -.0790), (.0770, -.0820), (.0560, -.0820), (.0525, -.0790), (.0440, -.0750), (.0300, -.0735), (.0225, -.0750), (.0170, -.0735), (.0155, -.0670), (-.0090, -.0670), (-.0120, -.0640), (-.0120, -.0436)]
    LEJ = [(0, -.0436), (0, .0040), (.0160, .0060), (.0540, .0120), (.0560, .0190), (.0800, .0190), (.0800, -.0820), (.0560, -.0820), (.0540, -.0750), (.0160, -.0670), (-.0120, -.0670), (-.0120, -.0436)]
    def tira(sec, p0, p1, mat, nombre, centro, det=3, uv=1.0, comp=.55):
        """moldura que une la sección en p0(d,y) con la de p1(d,y); la textura se comprime a lo largo de la veta"""
        L = [0]
        for a, b in zip(sec, sec[1:]): L.append(L[-1] + hypot(b[0] - a[0], b[1] - a[1]))
        n = len(sec); V = [p0(*q) for q in sec] + [p1(*q) for q in sec]; F = [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]; w = (lambda p: p[0]) if nombre[0] == 'c' else (lambda p: p[2])
        return orientar(K.pieza(V, F, mat, uvs=[[(L[j % n], w(V[j]) * comp) for j in f] for f in F], nombre=nombre, suave=38, detalle=det, uv=uv), centro)
    piso = lambda d, y: (-LUZ - d, y, 0); izq = lambda d, y: (-LUZ - d, y, ALTO + d); der = lambda d, y: (LUZ + d, y, ALTO + d); CJ, CC = (-LUZ - .03, -.035, 1), (0, -.035, ALTO + .03)
    for sec, det, uv in ((SEC, CERCA_MEDIO, 1), (LEJ, LEJANO, .5)):
        K.espejo(tira(sec, piso, izq, mz, 'jamba', CJ, det, uv)); tira(sec, izq, der, mx, 'cabezal', CC, det, uv)
    # burlete de goma en el tope
    B = [(-.0120, -.0436), (0, -.0436)]
    K.espejo(tira(B, piso, izq, goma, 'burlete', (-LUZ, -1, 1), CERCA, .4, .3)); tira(B, izq, der, goma, 'cburlete', (0, -1, ALTO), CERCA, .4, .3)

    # --- bisagras: nudillo con remates torneados sobre el eje de giro, y planchuelas embutidas
    ZBI = (.22, 1.02, 1.80); base = []
    b = K.torno([(0, -.053), (.0068, -.045), (.0068, .045), (0, .053)], (-LUZ, .0005, ZBI[0]), acero, 7, nombre='nudillo', detalle=CERCA, uv=1.6)
    o = placa(K, [(y + YC, z + ZBI[0]) for y, z in rrect(.030, .090, .006, 2)], lambda a, b: (-LUZ + .0008, a, b), acero, (-1, YC, ZBI[0]), 'planchuela', CERCA); base.append((o, [(0, 0, z - ZBI[0]) for z in ZBI]))
    # --- cerradero en la jamba del otro lado
    base.append((placa(K, [(y + YC, z + 1.02) for y, z in rrect(.026, .200, .006, 2)], lambda a, b: (LUZ - .0008, a, b), acero, (1, YC, 1.02), 'cerradero', CERCA, 1.5), [(0, 0, 0)]))
    for z, h in ((1.075, .026), (.965, .034)): base.append((placa(K, [(y + YC, q + z) for y, q in rrect(.013, h, .003, 1)], lambda a, b: (LUZ - .0014, a, b), negro, (1, YC, z), 'boca', CERCA, .5), [(0, 0, 0)]))
    base.append((b, [(0, 0, z - ZBI[0]) for z in ZBI]))
    for i, (o, L) in enumerate(base): D = SUELTA + Vector((.6 * i, -.8, 0)); o.matrix_world = Matrix.Translation(D) @ o.matrix_world; K.P[o.name]['cop'] = Lugares(Matrix.Translation(Vector(p) - D) for p in L)

    # ================= HOJA =================
    K.parte('hoja'); lug = {}
    # --- larguero: cara, canto redondeado y media cara lateral, de una pieza
    P = [(SX, 0), (HX - .0035, 0), (HX - .001, .001), (HX, .0035), (HX, E)]; L = [0]
    for a, b in zip(P, P[1:]): L.append(L[-1] + hypot(b[0] - a[0], b[1] - a[1]))
    ZS = [Z0, ZB, ZM0, ZM1, ZT, Z1]; V = [(-x, yf(h), z) for z in ZS for x, h in P]; n = len(P); F = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(len(ZS) - 1) for i in range(n - 1)]
    o = K.pieza(V, F, zl, uvs=[[(L[k % n], V[k][2] * .55) for k in f] for f in F], nombre='larguero', suave=50, detalle=CERCA_MEDIO); lug[orientar(o, (0, 1, 1)).name] = 'cuatro'
    # --- travesaños (veta horizontal) y montantes centrales
    for z0, z1 in ((Z0, ZB), (ZM0, ZM1), (ZT, Z1)):
        cols = [-SX, -MX, MX, SX]; filas = [(z0, 0), (z1, 0)] if z1 < Z1 else [(z0, 0), (z1 - .003, 0), (z1, .003), (z1, E)]; V = [(x, yf(h), z) for z, h in filas for x in cols]; F = [(j * 4 + i, j * 4 + i + 1, j * 4 + i + 5, j * 4 + i + 4) for j in range(len(filas) - 1) for i in range(3)]
        o = K.pieza(V, F, xt, uvs=[[(V[k][0] * .6, V[k][2] + V[k][1]) for k in f] for f in F], nombre='travesano', detalle=CERCA_MEDIO); lug[orientar(o, (0, 1, 1)).name] = 'ambos'
    for z0, z1 in ((ZB, ZM0), (ZM1, ZT)):
        V = [(-MX, yf(0), z0), (MX, yf(0), z0), (MX, yf(0), z1), (-MX, yf(0), z1)]; o = K.pieza(V, [(0, 1, 2, 3)], zm, uvs=[[(a[0], a[2] * .6) for a in V]], nombre='montante', detalle=CERCA_MEDIO); lug[o.name] = 'ambos'
    # --- tableros: media caña que baja, canaleta, bisel ancho que sube y campo plano
    PERF = [(0, 0), (.004, .0040), (.013, .0070), (.019, .0135), (.026, .0138), (.064, .0040)]
    for z0, z1 in ((ZB, ZM0), (ZM1, ZT)):
        V = []
        for t, h in PERF: V += [(-SX + t, yf(h), z0 + t), (-MX - t, yf(h), z0 + t), (-MX - t, yf(h), z1 - t), (-SX + t, yf(h), z1 - t)]
        F = [(j * 4 + i, j * 4 + (i + 1) % 4, j * 4 + 4 + (i + 1) % 4, j * 4 + 4 + i) for j in range(len(PERF) - 1) for i in range(4)] + [tuple(range(len(V) - 4, len(V)))]
        o = K.pieza(V, F, zt, uvs=[[(V[k][0], V[k][2] * .7) for k in f] for f in F], nombre='tablero', suave=32, uv=1.25, detalle=CERCA_MEDIO); lug[orientar(o, (-.2, 1, (z0 + z1) / 2)).name] = 'cuatro'
    # --- hoja lejana: un paño por cuarto, con las molduras pintadas
    im = molduras(); ruta = os.path.join(K.out, 'molduras.png'); im.save(ruta); bi = bpy.data.images.load(ruta)
    lj = veta(K, 'lejos', CL, 'Z', 1, lambda N: N.imagen(bi, N.uv(), 'EXTEND')[0]); V = [(-x, yf(h), z) for z in (Z0, ALTO + .012) for x, h in ((0, 0), (LUZ + .012, 0), (LUZ + .012, E))]; F = [(0, 1, 4, 3), (1, 2, 5, 4)]
    o = K.pieza(V, F, lj, uvs=[[(-V[k][0] + V[k][1], V[k][2] * .8) for k in f] for f in F], cartel=[[(min(.985, -V[k][0] / HX), (V[k][2] - Z0) / (Z1 - Z0)) for k in f] for f in F], nombre='lejos', detalle=LEJANO, uv=.55, suave=30); lug[orientar(o, (0, 1, 1)).name] = 'cuatro'

    # ---- herrajes ----
    o = escudo(K, HXC, .985, .044, .232, .012, acero, 'chapa', 2, 2.2, CERCA); lug[o.name] = 'ambos'
    o = plana(K, HXC, .985, .044, .232, .010, acero, 'chapa_m', 1.2); lug[o.name] = 'ambos'
    # manija: cuello y palanca que dobla y vuelve apenas hacia la hoja
    EJ = suave([(HXC, .003, HZ), (HXC, .026, HZ), (HXC - .007, .0425, HZ + .0003), (HXC - .026, .0502, HZ + .001), (HXC - .066, .0508, HZ + .0015), (HXC - .104, .0488, HZ - .0005), (HXC - .126, .0440, HZ - .003)], 2)
    MED = suave([(.0105, .0105), (.0088, .0088), (.0085, .0092), (.0072, .0100), (.0066, .0104), (.0062, .0098), (.0055, .0082)], 2)
    for idx, lados, det, uv in (([0, 2, 4, 5, 6, 8, 11, 12], 8, CERCA_MEDIO, 2), ([0, 4, 6, 12], 4, LEJANO, 1)):
        R = []
        for i in idx:
            p, a, b = EJ[i], EJ[max(0, i - 1)], EJ[min(len(EJ) - 1, i + 1)]; tx, tn = b[0] - a[0], b[1] - a[1]; q = hypot(tx, tn); nx, nn = -tn / q, tx / q; rn, rz = MED[i][0], MED[i][1]; f0 = pi / 4 if lados == 4 else 0; k_ = 1.25 if lados == 4 else 1
            R.append([(p[0] + nx * rn * k_ * cos(f0 + 2 * pi * k / lados), yf(-min(.0575, p[1] + nn * rn * k_ * cos(f0 + 2 * pi * k / lados))), p[2] + rz * k_ * sin(f0 + 2 * pi * k / lados)) for k in range(lados)])
        if lados > 4: c = [sum(p[k] for p in R[-1]) / lados for k in range(3)]; R.append([tuple(c[k] + (p[k] - c[k]) * .55 + (-.0035 if k == 0 else 0) for k in range(3)) for p in R[-1]])
        V = [p for r in R for p in r]; m = len(R); s = lados; F = [(i * s + q, i * s + (q + 1) % s, i * s + s + (q + 1) % s, i * s + s + q) for i in range(m - 1) for q in range(s)] + [tuple((m - 1) * s + q for q in range(s))]
        o = K.pieza(V, F, lev, nombre='manija', suave=60, uv=uv, detalle=det); lug[o.name] = 'ambos'; volumen(o)
    # roseta donde nace la manija
    o = K.torno([(.0150, .0036), (.0128, .0090)], (HXC, yf(0), HZ), acero, 9, rot=(90, 0, 0), nombre='roseta', detalle=CERCA, uv=2); abierta(o); lug[o.name] = 'ambos'
    # bocallave: tambor torneado con ojo de cerradura
    o = K.torno([(.0128, .003), (.0120, .0064), (.0104, .0072)], (HXC, yf(0), .925), acero, 9, rot=(90, 0, 0), nombre='tambor', detalle=CERCA, uv=2.2); abierta(o); lug[o.name] = 'ambos'
    ojo = [(-.0018, -.0080), (.0018, -.0080), (.0012, -.0005)] + circ(.0032, 6, 0, .0025, -.9, pi + .9) + [(-.0012, -.0005)]
    o = placa(K, [(HXC + a, .925 + b) for a, b in ojo], lambda a, b: (a, yf(-.0076), b), negro, (HXC, 1, .925), 'ojo', CERCA, .6); lug[o.name] = 'ambos'
    # tornillo de la chapa
    o = placa(K, circ(.0042, 6, HXC, .886), lambda a, b: (a, yf(-.0046), b), K.metal('acero', eje='X', brillo=.5, c=0x8f9396), (HXC, 1, .886), 'tornillo', CERCA, 2); lug[o.name] = 'ambos'; K.copias(o, [(0, 0, 1.085 - .886)]); torn = o.name
    # mirilla con aro torneado y lente oscura
    o = K.torno([(.0170, 0), (.0150, .0044), (.0090, .0016)], (0, yf(0), 1.50), acero, 12, rot=(90, 0, 0), nombre='mirilla', detalle=CERCA, uv=2); abierta(o, True); lug[o.name] = 'ambos'
    o = K.torno([(.0094, .0012), (0, .0036)], (0, yf(0), 1.50), lente, 10, rot=(90, 0, 0), nombre='lente', detalle=CERCA, uv=1); abierta(o); lug[o.name] = 'ambos'
    o = placa(K, circ(.0165, 8, 0, 1.50), lambda a, b: (a, yf(-.004), b), acero, (0, 1, 1.5), 'mirilla_m', MEDIO_LEJOS); lug[o.name] = 'ambos'
    # placa del número, lisa (el juego puede escribir encima)
    o = escudo(K, 0, 1.615, .092, .060, .009, grabado(K), 'numero', 1, 4.5, CERCA); lug[o.name] = 'suelta'
    o = plana(K, 0, 1.615, .092, .060, .009, acero, 'numero_m', 1.2); lug[o.name] = 'suelta'
    # canto: frente de cerradura con pestillo y cerrojo, y planchuelas de bisagra
    o = placa(K, [(y + YC, z + 1.02) for y, z in rrect(.022, .200, .005, 2)], lambda a, b: (HX + .0006, a, b), acero, (0, YC, 1.02), 'frente_cerradura', CERCA, 1.5); lug[o.name] = 'suelta'
    o = placa(K, [(y + YC, z + .965) for y, z in rrect(.011, .030, .003, 1)], lambda a, b: (HX + .0011, a, b), lev, (0, YC, .965), 'cerrojo', CERCA, 1.5); lug[o.name] = 'suelta'
    q = [(HX + .0006, YC + a, 1.075 + b) for a, b in ((-.0055, -.013), (.0055, -.013), (.0055, .013), (-.0055, .013))]; o = K.pieza(q + [(HX + .0026, YC - .0055, 1.063), (HX + .0026, YC - .0055, 1.087)], [(0, 1, 4), (1, 2, 5, 4), (2, 3, 5), (3, 0, 4, 5)], lev, nombre='pestillo', detalle=CERCA, uv=2); lug[orientar(o, (HX, YC, 1.075)).name] = 'suelta'
    for z in ZBI: o = placa(K, [(y + YC, q + z) for y, q in rrect(.030, .090, .006, 2)], lambda a, b: (-HX - .0008, a, b), acero, (0, YC, z), 'planchuela_hoja', CERCA); lug[o.name] = 'suelta'
    # el marco lejano también se hornea aparte: superpuesto al de cerca se tapaban entre sí y salían negros los dos
    for n, q in list(K.P.items()):
        if q['sub'] == 'base' and q['det'] == LEJANO:
            q['o'].matrix_world = Matrix.Translation(MARCO_LEJOS) @ q['o'].matrix_world
            q['cop'] = Lugares(m @ Matrix.Translation(-MARCO_LEJOS) for m in [Matrix.Identity(4)] + list(q['cop']))
    colocar(K, lug)

    K.ao = .10; K.fuerza_ao = .9
    if os.environ.get('PUERTA_ABIERTA'): K.vista('abierta', (1.7, -1.9, 1.7), (-.1, .3, 1.05), 50); K.vista('canto', (-.05, 1.80, 1.35), (-.45, .93, 1.02), 30); K.vista('bisagra', (.35, -.75, 1.25), (-.45, .1, 1.05), 32); K.vista('cerradero', (-.25, .55, 1.35), (.47, -.03, 1.02), 36)
    else: K.vista('herrajes', (.05, -.75, 1.30), (.33, -.05, 1.05), 38); K.vista('atrás', (-.75, 1.9, 1.6), (.0, 0, 1.12), 50); K.vista('esquina', (-.05, -.85, 1.75), (-.36, -.03, 1.93), 38); K.vista('mirilla', (.18, -.6, 1.62), (0, -.03, 1.55), 38)

def grabado(K):
    """acero de la placa del número: filete hundido a 7 mm del borde y dos tornillos; el centro queda libre"""
    def f(N):
        p = N.xyz(N.pos()); x = N.mat('ABSOLUTE', N.mat('SUBTRACT', p[0], SUELTA.x)); z = N.mat('ABSOLUTE', N.mat('SUBTRACT', p[2], 1.615))
        d = N.mat('MAXIMUM', N.mat('SUBTRACT', x, .039), N.mat('SUBTRACT', z, .023))       # <0 dentro del filete
        filete = N.rango(N.mat('ABSOLUTE', d), .0010, .0030, .75, 0)
        tor = N.rango(N.mat('SQRT', N.mat('ADD', N.mat('POWER', N.mat('SUBTRACT', x, .030), 2), N.mat('POWER', z, 2))), .0030, .0050, 1, 0)
        col = N.mezcla(N.rango(N.ruido(1, 3, .6, 0, N.coord((160, 160, 2))), .3, .7, 0, .18), lin(0xd6d1c4), lin(0x9b978d)); col = N.mezcla(N.mat('MAXIMUM', filete, tor, lim=True), col, lin(0x6a665e))
        return dict(color=col, rug=.3, metal=1)
    return K.material('grabado', f)

def molduras():
    """sombra pintada de los tableros para la hoja lejana (media hoja, x desde el eje hacia el larguero)"""
    e = 300; W, H = round(HX * e), round((Z1 - Z0) * e); im = Image.new('L', (W, H), 255); d = ImageDraw.Draw(im); Y = lambda z: H - (z - Z0) * e
    for z0, z1 in ((ZB, ZM0), (ZM1, ZT)):
        def marco(t, u, arr, lad, aba):
            a, b, c, f, g, h, i, j = (MX + t) * e, Y(z1 - t), (SX - t) * e, Y(z0 + t), (MX + u) * e, Y(z1 - u), (SX - u) * e, Y(z0 + u)
            for P, v in (((a, b, c, b, i, h, g, h), arr), ((a, f, c, f, i, j, g, j), aba), ((a, b, g, h, g, j, a, f), lad), ((c, b, i, h, i, j, c, f), lad)): d.polygon(P, fill=v)
        marco(0, .013, 205, 215, 250); marco(.013, .028, 135, 145, 165); marco(.028, .064, 225, 235, 215)
    d.line((SX * e, 0, SX * e, H), fill=225, width=1)
    return im.filter(ImageFilter.GaussianBlur(1.2)).convert('RGB')

def colocar(K, lug):
    """la hoja se arma y hornea a 3 m del marco y se exporta en su lugar, reflejada en el dorso y/o en el otro lado.
    'suelta' = pieza única que además se hornea sola, para no dejar su sombra en las que comparten textura"""
    X = Matrix.Diagonal((-1, 1, 1, 1)); Y = Matrix.Translation((0, 2 * YC, 0)) @ Matrix.Diagonal((1, -1, 1, 1)); I = Matrix.Identity(4); G = I
    a = float(os.environ.get('PUERTA_ABIERTA', 0))
    if a: B = Matrix.Translation((-LUZ, 0, 0)); G = B @ Matrix.Rotation(radians(a), 4, 'Z') @ B.inverted()
    for n, t in lug.items():
        q = K.P[n]; o = q['o']; D = SUELTA if t == 'suelta' or q['det'] in (MEDIO_LEJOS, LEJANO) else LEJOS; o.matrix_world = Matrix.Translation(D) @ o.matrix_world
        if D is SUELTA: K.P[n]['o'].matrix_world = Matrix.Translation((0, .5 * (list(lug).index(n)), 0)) @ o.matrix_world; D = D + Vector((0, .5 * (list(lug).index(n)), 0))
        q['cop'] = Lugares(G @ m @ Matrix.Translation(-D) for m in {'suelta': [I], 'ambos': [I, Y], 'cuatro': [I, X, Y, X @ Y]}[t])

def placa(K, poli, f, mat, adentro, nombre, detalle, uv=1.0):
    """lámina plana de contorno libre"""
    o = K.pieza([f(a, b) for a, b in poli], [tuple(range(len(poli)))], mat, uvs=[[tuple(p) for p in poli]], nombre=nombre, detalle=detalle, uv=uv); return orientar(o, adentro)
def plana(K, x, z, w, h, r, mat, nombre, uv): return placa(K, rrect(w, h, r, 1, x, z), lambda a, b: (a, yf(-.0038), b), mat, (x, 1, z), nombre, MEDIO_LEJOS, uv)

def escudo(K, x, z, w, h, r, mat, nombre, n, uv, detalle):
    """chapa de herraje: contorno redondeado, canto abombado y cara plana, sin dorso"""
    A = [(0, 0), (.0004, .0022), (.0026, .0040)]; V = []; U = []
    for t, e in A: a = rrect(w - 2 * t, h - 2 * t, r - t, n, x, z); V += [(p[0], yf(-e), p[1]) for p in a]; U += [tuple(p) for p in rrect(w - 2 * t + 2 * (.0036 - e), h - 2 * t + 2 * (.0036 - e), r, n, x, z)]
    m = len(a); F = [(i * m + q, i * m + (q + 1) % m, i * m + m + (q + 1) % m, i * m + m + q) for i in range(len(A) - 1) for q in range(m)] + [tuple(range(len(V) - m, len(V)))]
    o = K.pieza(V, F, mat, uvs=[[U[k] for k in f] for f in F], nombre=nombre, suave=60, detalle=detalle, uv=uv); return orientar(o, (x, 1, z))

def volumen(o):
    me = o.data; c = Vector((0, 0, 0))
    for v in me.vertices: c += v.co / len(me.vertices)
    if sum(p.area * p.normal.dot(p.center - c) for p in me.polygons) < 0: me.flip_normals()

def abierta(o, las_dos=False):
    """saca la tapa apoyada contra la hoja (no se ve)"""
    bm = bmesh.new(); bm.from_mesh(o.data); b = min(v.co.z for v in bm.verts); n = max(len(f.verts) for f in bm.faces)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if len(f.verts) == n and n > 4 and (las_dos or f.calc_center_median().z < b + 1e-5)], context='FACES_ONLY'); bm.to_mesh(o.data); bm.free()
