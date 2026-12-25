# Puerta de entrada de edificio: marco cajón de hierro negro, paño fijo lateral, luz superior y hoja de hierro y vidrio
# con barral dorado de los dos lados. La hoja gira sobre el eje x=-0.72, y=0 (0..90° hacia +Y).
from kit import *
from PIL import Image, ImageDraw, ImageFont

# --- medidas (m). Planos en Y: frente del marco F, frente de la hoja HF, cara interior de la hoja y del marco HI, fondo del cajón B
F, HF, HI, B = -.075, -.046, -.008, .072
X0, X1, Z1 = -.8, .8, 2.5
JX, MX0, MX1, JD = -.724, .234, .296, .724           # canto de la jamba izq., parante central, canto de la jamba der.
TZ0, TZ1, ZOC = 2.116, 2.180, .272                    # travesaño de la luz superior y alto del zócalo
HX0, HX1, HZ0, HZ1 = -.719, .229, .012, 2.112         # contorno de la hoja
VX0, VX1, VZ0, VZ1 = -.636, .117, ZOC, 2.024          # hueco del vidrio de la hoja
YH = (HF + HI) / 2; XB, XC, ZC = .150, .194, 1.06     # eje de la hoja, columna del barral, columna y alto de la cerradura

def arco(c, r, a0, a1, n):
    return [(c[0] + r * cos(radians(a0 + (a1 - a0) * i / n)), c[1] + r * sin(radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]

def piel(K, G, fuera, mat, cam_cerrado, perf_cerrado, tramo=2.6, ocultas=(), tapas=False, **kw):
    """perfil a inglete: G[i][j] = punto 3D del perfil j en el vértice i del camino. fuera(i, j) = hacia dónde mira esa cara.
    Los tramos largos se parten y cada uno va como isla propia, para que la textura no quede limitada por el largo"""
    ni, nj = len(G), len(G[0]); V, Fc, U = [], [], []; seg = ni if cam_cerrado else ni - 1; lados = nj if perf_cerrado else nj - 1; isla = 0
    for i in range(seg):
        A = [Vector(p) for p in G[i]]; C = [Vector(p) for p in G[(i + 1) % ni]]; L = max((c - a).length for a, c in zip(A, C)); n = max(1, math.ceil(L / tramo)); d = max(((c - a) for a, c in zip(A, C)), key=lambda v: v.length).normalized()
        u = [0]
        for j in range(lados): q = A[(j + 1) % nj] - A[j]; u.append(u[-1] + (q - d * q.dot(d)).length)
        for t in range(n):
            isla += 1; b0 = len(V); P = [a.lerp(c, t / n) for a, c in zip(A, C)] + [a.lerp(c, (t + 1) / n) for a, c in zip(A, C)]; V += [tuple(p) for p in P]
            for j in range(lados):
                j2 = (j + 1) % nj; f = [j, j2, nj + j2, nj + j]; w = [(u[j], P[j]), (u[j + 1], P[j2]), (u[j + 1], P[nj + j2]), (u[j], P[nj + j])]
                if (P[f[1]] - P[f[0]]).cross(P[f[3]] - P[f[0]]).dot(Vector(fuera(i, j))) < 0: f = f[::-1]; w = w[::-1]
                e, dx = (.12, 40 * (j + 1)) if j in ocultas else (1, 0)
                Fc.append([b0 + a for a in f]); U.append([(e * a + 7 * isla + dx, e * p.dot(d)) for a, p in w])
        if tapas and not cam_cerrado:
            for on, base in ((i == 0, len(V) - nj * 2 * n), (i == seg - 1, len(V) - nj)):
                if on:
                    f = [base + j for j in range(nj)]; q = [Vector(V[a]) for a in f]; nn = sum(((q[a] - q[0]).cross(q[a + 1] - q[0]) for a in range(1, nj - 1)), Vector())
                    if nn.dot(d if i == seg - 1 and base == len(V) - nj else -d) < 0: f = f[::-1]
                    isla += 1; Fc.append(f); U.append([(V[a][0] * .5 + V[a][2] * .5 + 7 * isla, V[a][1] * .5) for a in f])
    o = K.pieza(V, Fc, mat, uvs=U, **kw); m = bmesh.new(); m.from_mesh(o.data); bmesh.ops.remove_doubles(m, verts=m.verts, dist=1e-6); m.to_mesh(o.data); m.free(); return o

def barrido(K, camino, perfil, mat, cerrado=False, perf_cerrado=True, **kw):
    """moldura por un camino (x,z); perfil (d, y): d = distancia hacia la izquierda del avance. El afuera queda a la derecha del recorrido del perfil"""
    P = [Vector(p) for p in camino]; n = len(P); D = [(P[(i + 1) % n] - P[i]).normalized() for i in range(n)]; N = [Vector((-d.y, d.x)) for d in D]; G = []
    for i in range(n):
        a, b = (N[i - 1], N[i]) if cerrado or 0 < i < n - 1 else (N[0], N[0]) if i == 0 else (N[n - 2], N[n - 2]); m = (a + b) / (1 + a.dot(b)); G.append([(P[i].x + m.x * d, y, P[i].y + m.y * d) for d, y in perfil])
    def fuera(i, j): a, b = perfil[j], perfil[(j + 1) % len(perfil)]; nd, ny = b[1] - a[1], -(b[0] - a[0]); return (N[i].x * nd, ny, N[i].y * nd)
    return piel(K, G, fuera, mat, cerrado, perf_cerrado, **kw)

def rect(x0, x1, z0, z1): return [(x0, z0), (x0, z1), (x1, z1), (x1, z0)][::-1]   # antihorario visto de frente: la izquierda del avance es adentro

def junquillo(K, x0, x1, z0, z1, y0, y1, mat, **kw):
    """contravidrio de media caña: de la cara (y0) al vidrio (y1), por adentro del hueco"""
    s = 1 if y1 > y0 else -1; q = [(0, y0), (.006, y0), (.012, y0 + s * .004), (.014, y0 + s * .010), (.014, y1), (.004, y1)]   # la última cara, contra el vidrio, se ve desde el otro lado
    return barrido(K, rect(x0, x1, z0, z1), q if s > 0 else q[::-1], mat, True, False, **{'uv': .7, 'suave': 60, 'detalle': 1, **kw})

def tablero(K, x0, x1, z0, z1, y, mat, s=1):
    """solo horneado (0 triángulos): copia achatada de la moldura (para el nivel lejano, donde la moldura no está)
    y el bisel del tablero realzado del medio. s = 1 cara de calle, -1 cara de adentro"""
    for nom, perf in (('moldura_h', [(0, 0), (.003, .0024), (.012, .0024), (.015, 0)]), ('tablero_h', [(.030, 0), (.043, .0024), (.047, .0024), (.050, 0)])):
        q = [(d, y - s * h) for d, h in perf]
        K.solo_relieve(barrido(K, rect(x0, x1, z0, z1), q if s > 0 else q[::-1], mat, True, False, nombre=nom))

def sin_tapa(K, o, *cuales):
    """saca las tapas que quedan contra otra pieza (nunca se ven). cuales: 0 = la de abajo en Z propia, 1 = la de arriba"""
    m = bmesh.new(); m.from_mesh(o.data); t = sorted((f for f in m.faces if len(f.verts) > 4), key=lambda f: f.calc_center_median().z); bmesh.ops.delete(m, geom=[t[-1] if c else t[0] for c in cuales], context='FACES_ONLY'); m.to_mesh(o.data); m.free(); return o

def vidrio(K, x0, x1, z0, z1, y, mat):
    m = .004; x0 -= m; x1 += m; z0 -= m; z1 += m; e = .003
    K.pieza([(x0, y - e, z0), (x1, y - e, z0), (x1, y - e, z1), (x0, y - e, z1), (x0, y + e, z0), (x1, y + e, z0), (x1, y + e, z1), (x0, y + e, z1)], [(0, 1, 2, 3), (5, 4, 7, 6)], mat, nombre='vidrio')

def chapita(t):
    """chapa de bronce grabada de 96×30 mm: canto biselado, letras grabadas y dos tornillos ranurados"""
    S = 8; W, H = 96, 30; im = Image.new('RGB', (W * S, H * S), (212, 170, 86)); d = ImageDraw.Draw(im); f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', int(14.5 * S))
    for y in range(H * S): k = 1 + .14 * cos(y / (H * S) * 2.6 * pi); d.line((0, y, W * S, y), tuple(min(255, int(c * k)) for c in (208, 166, 84)))
    d.rectangle((0, 0, W * S, 1.6 * S), (250, 224, 150)); d.rectangle((0, (H - 1.8) * S, W * S, H * S), (112, 80, 32))
    d.text((W / 2 * S, 15.9 * S), t, (255, 228, 160), f, 'mm'); d.text((W / 2 * S, 15.1 * S), t, (34, 24, 10), f, 'mm')
    for x in (6, W - 6):
        d.ellipse(((x - 2.4) * S, 12.6 * S, (x + 2.4) * S, 17.4 * S), (110, 78, 30)); d.ellipse(((x - 1.9) * S, 13 * S, (x + 1.6) * S, 16.5 * S), (240, 204, 124))
        d.line(((x - 1.7) * S, 16.2 * S, (x + 1.7) * S, 13.8 * S), (60, 42, 16), int(.8 * S))
    return im

def frente(bocas):
    """chapa de cerradura de 24×200 mm con dos tornillos; bocas: (centro, alto, color) en mm"""
    S = 6; im = Image.new('RGB', (24 * S, 200 * S), (214, 172, 92)); d = ImageDraw.Draw(im)
    for y in (13, 187): d.ellipse((8 * S, (y - 4) * S, 16 * S, (y + 4) * S), (120, 88, 38)); d.line((9 * S, (y + 2) * S, 15 * S, (y - 2) * S), (50, 36, 16), S)
    for c, h, col in bocas: d.rectangle((5 * S, (c - h / 2 - 1) * S, 19 * S, (c + h / 2 + 1) * S), (40, 30, 16)); d.rectangle((6 * S, (c - h / 2) * S, 18 * S, (c + h / 2) * S), col)
    return im

def laca(N, realce=0):
    """hierro pintado negro satinado. La luz va un poco horneada según hacia dónde mira cada cara, para que molduras,
    escalones y cantos se sigan leyendo en negro y de lejos; polvo y roces suaves abajo (zona de pies).
    realce = 1 en molduras y tableros: más contraste para que el zócalo no se vea liso a la distancia"""
    a = lin(0x33363b); n = N.n('NewGeometry').outputs['Normal']; nx, ny, nz = N.xyz(n)
    r = N.ruido(7, 4, .6); col = N.mezcla(N.rango(r, .35, .7, 0, .12), a, mezcla(a, (0, 0, 0), .5))
    col = N.mezcla(N.mat('MULTIPLY', N.rango(nz, .2, .75, 0, .6), N.rango(nz, .93, .995, 1, .3)), col, lin(0x61656d))   # biseles que miran arriba: reflejan el cielo (las tapas planas, apenas)
    col = N.mezcla(N.rango(nz, -.85, -.2, .7, 0), col, lin(0x131416))       # caras que miran abajo: en sombra
    col = N.mezcla(N.rango(nx, -.9, -.25, .45, 0), col, lin(0x5a5e66)); col = N.mezcla(N.rango(nx, .25, .9, 0, .45), col, lin(0x1a1b1e))
    if realce:
        col = N.mezcla(N.rango(nz, .15, .7, 0, .55), col, lin(0x8b909a)); col = N.mezcla(N.rango(nz, -.7, -.15, .5, 0), col, lin(0x08090a))
        col = N.mezcla(N.rango(nx, -.7, -.15, .45, 0), col, lin(0x737882)); col = N.mezcla(N.rango(nx, .15, .7, 0, .4), col, lin(0x0c0d0f))
    # sin desgaste de canto con N.borde(): a 6 mm por texel salía como puntitos; los cantos ya los marca la normal
    z = N.xyz(N.pos())[2]; roce = N.mat('MULTIPLY', N.rango(z, .02, .09, 1, 0), N.rango(N.ruido(45, 4, .7, 0, N.coord((1, 1, 3))), .54, .74))
    col = N.mezcla(N.mat('MULTIPLY', roce, .3), col, lin(0x6e6a62))
    return dict(color=col, rug=N.mat('ADD', N.rango(r, .3, .7, .24, .4), N.mat('MULTIPLY', roce, .3), lim=True), relieve=N.ruido(60, 2, .5), prof=.00012)

def laton(N):
    """dorado pulido: el reflejo (franja clara y costados oscuros) va horneado según la normal; sin él se lee como pintura ocre"""
    nx, ny, nz = N.xyz(N.n('NewGeometry').outputs['Normal'])
    luz_ = N.mat('ADD', N.mat('ADD', N.mat('MULTIPLY', nx, -.5), N.mat('MULTIPLY', N.mat('ABSOLUTE', ny), .83)), N.mat('MULTIPLY', nz, .26))
    col = N.rampa(luz_, [(.0, lin(0xa8741c)), (.3, lin(0xdca534)), (.6, lin(0xf2bc44)), (.82, lin(0xffd364)), (.94, lin(0xfff0b4)), (1.0, lin(0xffd56c))])
    col = N.mezcla(N.rango(N.ruido(5, 3, .6), .4, .68, 0, .14), col, lin(0xc99a3c))
    return dict(color=col, rug=.33, metal=.8)

def modelo(K):
    K.jaula = .0028; K.fuerza_ao = .55; K.ao = .3
    negro = K.material('laca_herreria', laca); realce = K.material('laca_molduras', lambda N: laca(N, 1))
    oro = K.material('laton_pulido', laton)
    acero = K.metal('aluminio', 0xd6d9dc, eje='X', brillo=.5)
    hueco = K.liso(0x0b0b0c, .8)
    vid = K.vidrio(0xbfe0ee, .2)
    rot180 = lambda x, y: [((2 * x, 2 * y, 0), 180)]

    # ============ CUERPO FIJO ============
    # marco cajón: sección escalonada; el escalón de adentro queda al ras de la hoja y el cajón viste el espesor de la pared
    s = JX - X0
    pf = [(0, B), (0, F)] + arco((s - .005, F + .005), .005, -90, 0, 2) + arco((s - .003, HI - .003), .003, 0, 90, 1) + [(.034, HI)] + arco((.031, B - .003), .003, 0, 90, 1)
    barrido(K, [(X1, 0), (X1, Z1), (X0, Z1), (X0, 0)], pf, negro, nombre='marco', uv=.8, ocultas=(0,))
    # filete rebajado en la cara del marco (horneado): perfil de herrería, no un tablón liso
    K.solo_relieve(barrido(K, [(X1, 0), (X1, Z1), (X0, Z1), (X0, 0)], [(s - .034, F), (s - .031, F - .0024), (s - .021, F - .0024), (s - .018, F)], realce, perf_cerrado=False, nombre='filete'))
    # travesaño y parante central: tubo con cantos redondeados
    def tubo(w, y0=F + .0006, r=.005): return arco((.003, HI - .003), .003, 90, 180, 1) + arco((r, y0 + r), r, 180, 270, 2) + arco((w - r, y0 + r), r, 270, 360, 2) + arco((w - .003, HI - .003), .003, 0, 90, 1)   # los dos arcos de atrás llegan a d=0 y d=w: sin rendija contra el contravidrio
    barrido(K, [(X0 + s - .005, TZ0), (JD + .005, TZ0)], tubo(TZ1 - TZ0), negro, nombre='travesano', uv=.8)
    barrido(K, [(MX1, 0), (MX1, TZ0 + .005)], tubo(MX1 - MX0), negro, nombre='parante', uv=.8)
    # zócalo del paño fijo, alineado con el de la hoja
    yv = YH - .008; zf = yv - .021
    K.pieza([(MX1 - .004, zf, 0), (JD + .004, zf, 0), (JD + .004, zf, ZOC), (MX1 - .004, zf, ZOC), (MX1 - .004, 2 * yv - zf, 0), (JD + .004, 2 * yv - zf, 0), (JD + .004, 2 * yv - zf, ZOC), (MX1 - .004, 2 * yv - zf, ZOC)], [(0, 1, 2, 3), (5, 4, 7, 6), (3, 2, 6, 7)], negro, nombre='zocalo_fijo', uv=.8)
    def moldura(x0, x1, z0, z1, y, **kw):
        return barrido(K, rect(x0, x1, z0, z1), [(0, y), (.003, y - .005), (.009, y - .005), (.015, y)], realce, True, False, uv=.7, suave=70, detalle=1, nombre='moldura', **kw)
    cx = (MX1 + JD) / 2; K.copias(moldura(MX1 + .05, JD - .05, .062, ZOC - .05, zf), rot180(cx, yv))
    tablero(K, MX1 + .05, JD - .05, .062, ZOC - .05, zf, realce); tablero(K, MX1 + .05, JD - .05, .062, ZOC - .05, 2 * yv - zf, realce, -1)
    # contravidrios y vidrios fijos
    K.copias(junquillo(K, MX1, JD, ZOC, TZ0, zf, yv - .003, negro, nombre='junq_lateral'), rot180(cx, yv)); vidrio(K, MX1 + .012, JD - .012, ZOC + .012, TZ0 - .012, yv, vid)
    K.copias(junquillo(K, JX, JD, TZ1, Z1 - s, zf, yv - .003, negro, nombre='junq_superior'), rot180(0, yv)); vidrio(K, JX + .012, JD - .012, TZ1 + .012, Z1 - s - .012, yv, vid)
    # batiente: tope de la hoja del lado de la calle
    barrido(K, [(MX0, 0), (MX0, TZ0), (JX, TZ0), (JX, 0)], [(0, F + .009), (.010, F + .009), (.014, F + .013), (.014, HF - .0035), (0, HF - .0035)], negro, perf_cerrado=False, detalle=1, nombre='batiente', uv=.7)
    # umbral de acero con estrías
    K.caja((MX0 - JX + .004, HI - F - .004, .007), ((MX0 + JX) / 2, (HI + F) / 2, 0), acero, r=.0025, n=1, base=True, nombre='umbral', uv=.8, detalle=1)
    for k in range(4): K.solo_relieve(K.caja((MX0 - JX - .03, .003, .003), ((MX0 + JX) / 2, -.040 + .008 * k, .0072), hueco, r=0, nombre='estria'))
    # cerradero en el parante
    K.cartel(frente([(80, 30, (14, 13, 12)), (135, 46, (14, 13, 12))]), .024, .20, (MX0 - .0008, YH, ZC), rot=(0, 0, -90), rug=.32, metal=.8, uv=2.6, detalle=1, nombre='cerradero')
    # bisagras pomela: mitad de abajo soldada al marco
    ZB = (.26, 1.06, 1.88); XE = -.72
    b = sin_tapa(K, K.torno([(0, 0), (.0055, .0012), (.009, .006), (.009, .058)], (XE, 0, ZB[0] - .06), negro, 10, nombre='pomela_fija', uv=.7, detalle=0), 0); K.copias(b, [((0, 0, z - ZB[0]), 0) for z in ZB[1:]])

    # ============ HOJA ============
    K.parte('hoja')
    W = .05; r = .004; O, I = (HX0, HX1, HZ0, HZ1), (VX0, VX1, VZ0, VZ1)
    def est(R, e): return [(R[0] + e, R[2] + e), (R[1] - e, R[2] + e), (R[1] - e, R[3] - e), (R[0] + e, R[3] - e)]
    A = [(e, y, O) for e, y in arco((r, HI - r), r, 90, 180, 2) + arco((r, HF + r), r, 180, 270, 2)] + [(e - W, y, I) for e, y in arco((W - .003, HF + .003), .003, 270, 360, 1) + arco((W - .003, HI - .003), .003, 0, 90, 1)]
    G = [[(est(R, e)[i][0], y, est(R, e)[i][1]) for e, y, R in A] for i in range(4)]; dentro = [(0, 1), (-1, 0), (0, -1), (1, 0)]
    def fuera(i, j):
        a, b_ = A[j], A[(j + 1) % len(A)]; da, db = (q[0] + (W if q[2] is I else 0) for q in (a, b_)); nd, ny = b_[1] - a[1], -(db - da); return (dentro[i][0] * nd, ny, dentro[i][1] * nd)
    piel(K, G, fuera, negro, True, True, nombre='bastidor', uv=.8)
    hx = (HX0 + HX1) / 2; vx = (VX0 + VX1) / 2
    K.copias(moldura(HX0 + .055, HX1 - .055, HZ0 + .05, ZOC - .05, HF), rot180(hx, YH))
    tablero(K, HX0 + .055, HX1 - .055, HZ0 + .05, ZOC - .05, HF, realce); tablero(K, HX0 + .055, HX1 - .055, HZ0 + .05, ZOC - .05, HI, realce, -1)
    K.copias(junquillo(K, *I, HF + .003, YH - .003, negro, nombre='junq_hoja'), rot180(vx, YH)); vidrio(K, VX0 + .012, VX1 - .012, VZ0 + .012, VZ1 - .012, YH, vid)
    # barral: caño con remates torneados y dos soportes con roseta, igual de los dos lados
    yb, zb, lb, rb = HF - .0485, .50, 1.16, .0135
    K.copias(sin_tapa(K, K.torno([(rb, .02), (rb, lb - .02)], (XB, yb, zb), oro, 12, nombre='barral', uv=1.4), 0, 1), rot180(XB, YH))
    t = sin_tapa(K, K.torno([(0, 0), (.0100, .0014), (.0150, .0075), (.0150, .0200), (rb - .0006, .0225)], (XB, yb, zb), oro, 12, nombre='remate', uv=1.7, suave=60, detalle=1), 1); K.copias(t, [((0, 2 * yb, 2 * zb + lb), (180, 0, 0)), ((2 * XB, 2 * YH, 0), 180), ((2 * XB, 2 * YH - 2 * yb, 2 * zb + lb), (180, 0, 180))])
    sop = sin_tapa(K, K.torno([(.0220, -.0015), (.0200, .0050), (.0088, .0095), (.0088, .042)], (XB, HF, zb + .16), oro, 16, rot=(90, 0, 0), nombre='soporte', uv=1.7, suave=60, detalle=1), 0, 1); K.copias(sop, [((0, 0, lb - .32), 0)] + [((2 * XB, 2 * YH, z), 180) for z in (0, lb - .32)])
    # cerradura: bocallave ovalada con cilindro
    aro = lambda w, h, y: [(XC + a, y, ZC + b) for a, b in rrect(w, h, w / 2 - .0002, 4)]
    q = K.loft([aro(.031, .078, HF + .0015), aro(.031, .078, HF - .0035), aro(.028, .075, HF - .005)], oro, nombre='bocallave', uv=3, detalle=1); m = bmesh.new(); m.from_mesh(q.data); bmesh.ops.delete(m, geom=[max(m.faces, key=lambda f: f.calc_center_median().y)], context='FACES'); bmesh.ops.recalc_face_normals(m, faces=m.faces); c0 = max(m.faces, key=lambda f: len(f.verts)); c0.normal_update()
    if c0.normal.y > 0: bmesh.ops.reverse_faces(m, faces=m.faces)
    m.to_mesh(q.data); m.free(); K.copias(q, rot180(XC, YH))
    K.copias(sin_tapa(K, K.cil(.0088, .0055, (XC, HF - .004, ZC + .014), oro, rot=(90, 0, 0), seg=12, b=.001, nombre='cilindro', uv=3, detalle=0), 0), rot180(XC, YH))
    K.solo_relieve(K.caja((.0022, .003, .009), (XC, HF - .0095, ZC + .014), hueco, r=0, nombre='ranura'))
    # lo mismo horneado en el bastidor: es lo que queda a la vista en el nivel lejano
    for y, g in ((HF, 90), (HI, -90)):
        K.solo_relieve(K.extruir(rrect(.027, .073, .0133, 4), .0006, (XC, y, ZC), oro, r=0, rot=(g, 0, 0), nombre='bocallave_lejos'))
        for z in (zb + .16, zb + lb - .16): K.solo_relieve(K.cil(.018, .0006, (XB, y, z), oro, rot=(g, 0, 0), b=0, seg=16, nombre='roseta_lejos'))
    # frente de cerradura en el canto, con pestillo y cerrojo
    K.cartel(frente([(80, 26, (176, 178, 180)), (135, 40, (176, 178, 180))]), .024, .20, (HX1 + .0008, YH, ZC), rot=(0, 0, 90), rug=.32, metal=.8, uv=2.6, detalle=1, nombre='frente_cerradura')
    # pestillo biselado asomando del canto (la cara inclinada mira hacia donde se cierra); cerrada, entra en el parante
    zp = ZC + .02; V = [(x, y, z) for z in (zp - .011, zp + .011) for x, y in ((HX1 - .001, YH - .007), (HX1 + .009, YH + .001), (HX1 + .009, YH + .006), (HX1 - .001, YH + .006))]
    K.pieza(V, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (4, 5, 6, 7), (3, 2, 1, 0)], acero, nombre='pestillo', uv=2.5, detalle=0, suave=30)
    # chapitas grabadas
    K.cartel(chapita('EMPUJE'), .090, .028, (.167, HF - .0034, 1.735), rug=.3, metal=.7, uv=5, detalle=1, nombre='empuje')
    K.cartel(chapita('TIRE'), .090, .028, (.167, HI + .0034, 1.735), rot=(0, 0, 180), rug=.3, metal=.7, uv=5, detalle=1, nombre='tire')
    # bisagras: mitad de arriba soldada a la hoja
    b = sin_tapa(K, K.torno([(.009, .002), (.009, .054), (.0055, .0588), (0, .06)], (XE, 0, ZB[0]), negro, 10, nombre='pomela_hoja', uv=.7, detalle=0), 0); K.copias(b, [((0, 0, z - ZB[0]), 0) for z in ZB[1:]])
    a = K.torno([(.0085, -.0022), (.0102, -.0012), (.0102, .0012), (.0085, .0022)], (XE, 0, ZB[0]), oro, 8, nombre='arandela', uv=1.5, detalle=0, suave=60); sin_tapa(K, a, 0, 1); K.copias(a, [((0, 0, z - ZB[0]), 0) for z in ZB[1:]])

    K.vista('chapita', (.42, -.40, 1.80), (.167, -.048, 1.73), 30)
    K.vista('zocalo', (.55, -1.6, .75), (0, -.05, .2), 40)
    K.vista('herrajes', (.66, -1.05, 1.62), (.14, -.06, 1.40), 38)
    K.vista('desde adentro', (-.25, .80, 1.75), (.14, .0, 1.62), 36)
