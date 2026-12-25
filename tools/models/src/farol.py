# Farol de calle: columna metálica con zócalo cilíndrico, tapa de registro, brazo curvo y luminaria LED vial.
from kit import *
from PIL import Image, ImageDraw, ImageFont

def interp(T, x):
    """tabla [(x, valor), …] -> valor por tramos rectos"""
    for a, b in zip(T, T[1:]):
        if x <= b[0]: t = max(0, (x - a[0]) / (b[0] - a[0])); return a[1] * (1 - t) + b[1] * t
    return T[-1][1]

def piel(K, aros, mat, comp=1., tapa0=False, tapa1=False, giro=0, **kw):
    """tubo cerrado de secciones simétricas cuya textura se dobla al medio (los dos costados usan los mismos píxeles)
    y se comprime 'comp' veces a lo largo: un caño pintado de 5 m no necesita detalle longitudinal."""
    s = len(aros[0]); m = len(aros); h = s // 2; V = [tuple(p) for a in aros for p in a]; F, U = [], []
    d = lambda a, b: sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))
    cen = [tuple(sum(p[i] for p in a) / s for i in range(3)) for a in aros]; L = [0]
    for i, (a, b) in enumerate(zip(cen, cen[1:])): L.append(L[-1] + max(d(a, b), .002) / (comp[i] if hasattr(comp, '__len__') else comp))
    def us(a):
        q = [0]
        for i in range(h): q.append(q[-1] + d(a[i], a[i + 1]))
        return q
    W = [us(a) for a in aros]; doble = lambda q: q if q <= h else s - q
    for i in range(m - 1):
        for q in range(s):
            t = (q + 1) % s; F.append((i * s + q, i * s + t, (i + 1) * s + t, (i + 1) * s + q)); U.append([(W[i][doble(q)], L[i]), (W[i][doble(t)], L[i]), (W[i + 1][doble(t)], L[i + 1]), (W[i + 1][doble(q)], L[i + 1])])
    for si, i, inv in ((tapa0, 0, 1), (tapa1, m - 1, 0)):
        if si:
            c = [i * s + q for q in range(s)]; c = c[::-1] if inv else c; o, e1 = Vector(V[c[0]]), (Vector(V[c[h]]) - Vector(V[c[0]])).normalized(); F.append(tuple(c)); U.append([((Vector(V[k]) - o).dot(e1) + 9 * (i + 1), (Vector(V[k]) - o - e1 * (Vector(V[k]) - o).dot(e1)).length + 9) for k in c])
    n_ = len(F) - tapa0 - tapa1; sg = 0 # orientar las caras hacia afuera
    for k in range(n_):
        f = F[k]; A, B, C, D = (Vector(V[i]) for i in f); m_ = (Vector(cen[f[0] // s]) + Vector(cen[f[2] // s])) / 2; sg += (C - A).cross(D - B).dot((A + B + C + D) / 4 - m_)
    if sg < 0: F = [f[::-1] for f in F]; U = [u[::-1] for u in U]
    return K.pieza(V, F, mat, uvs=U, **kw)

class Solo:
    """niveles de detalle exactos en los que se ve una pieza (el taller solo pregunta 'detalle >= nivel')"""
    def __init__(s, *n): s.n = n
    def __ge__(s, l): return l in s.n

def aro(r, z, n, a0=-pi / 2): return [(r * cos(a0 + 2 * pi * i / n), r * sin(a0 + 2 * pi * i / n), z) for i in range(n)]

def modelo(K):
    # El nivel lejano va dibujado a mano (148 triángulos): simplificar un caño tan fino lo deja torcido y de sección cuadrada.
    # Esas piezas quedan apenas por dentro de las reales y con la jaula ancha toman de ellas el color y la sombra.
    CERCA, LEJOS = Solo(0, 1), Solo(2); K.jaula = .012
    def poste(N):
        # pintura horneada para un caño largo (la textura va comprimida 12 veces): manchado amplio y suave, sin grano
        a = lin(0x4c5158); o = N.xyz(N.pos()); m = N.ruido(2.2, 3, .55, 0, N.pos())
        col = N.mezcla(N.rango(m, .35, .7, 0, .10), a, mezcla(a, (0, 0, 0), .5))
        polvo = N.mat('MULTIPLY', N.rango(o[2], .22, .02, 0, 1), N.rango(N.ruido(22, 4, .65, 0, N.pos()), .40, .66, .04, .22))  # apenas un salpicado de vereda al pie
        col = N.mezcla(polvo, col, lin(0x85827b))
        return dict(color=col, rug=N.mat('ADD', N.rango(m, .35, .7, .37, .47), N.mat('MULTIPLY', polvo, .4)))
    gris = K.material('poste', poste)
    fundido = K.pintura(0x7c8187, brillo=.46, desgaste=.5, grano=.8)
    junta = K.liso(0x1b1d20, .7); zinc = K.metal('galvanizado'); negro = K.plastico(0x2a2d31, .5)

    # ---------------- base ----------------
    b, e = .105, .016
    K.loft([[(x, y, z) for x, y in rrect(2 * b - 2 * i, 2 * b - 2 * i, .020 - i, 3)] for z, i in ((0, 0), (e - .003, 0), (e, .003))], gris, tapas=False, nombre='placa_borde', uv=.8, detalle=CERCA)
    K.pieza([(x, y, e) for x, y in rrect(2 * b - .006, 2 * b - .006, .017, 3)], [tuple(range(16))], gris, nombre='placa', uv=1.1, detalle=CERCA)
    # columna de una pieza: zócalo cilíndrico, reducción y fuste cónico (el fuste se comprime 12 veces en la textura)
    RZ, N = .070, 16
    piel(K, [aro(r, z, N) for r, z in ((RZ, e - .006), (RZ, 1.058), (.0682, 1.074), (.0565, 1.128), (.0395, 5.09))], gris, nombre='columna', detalle=CERCA, uv=.62, comp=(1.6, 1, 1, 12))
    piel(K, [aro(.0800, e - .001, N), aro(.0775, e + .0045, N), aro(RZ - .0005, e + .0095, N)], gris, nombre='cordon', uv=.5, detalle=0)
    # cartelas soldadas entre zócalo y placa (sin las caras ocultas)
    c = K.extruir([(-.0995, e - .001), (-.0995, e + .012), (-.0745, e + .088), (-.066, e + .088), (-.066, e - .001)], .008, (-.004, 0, 0), gris, eje='X', r=0, nombre='cartela', detalle=1, uv=.8)
    bm = bmesh.new(); bm.from_mesh(c.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.y > .9 or f.normal.z < -.9], context='FACES'); bm.to_mesh(c.data); bm.free(); K.biselar(c, .0018, 1, 50)
    K.copias(c, [((0, 0, 0), a) for a in (90, 180, 270)])
    # pernos de anclaje: arandela (relieve), tuerca hexagonal y espárrago
    p = .079; giros = [((0, 0, 0), a) for a in (90, 180, 270)]
    en = lambda A: [[(x + p, y - p, z + e) for x, y, z in a] for a in A]
    t = piel(K, en([aro(.0158, 0, 6), aro(.0158, .0118, 6), aro(.0132, .0142, 6)]), zinc, tapa1=True, nombre='tuerca', detalle=0, uv=1, suave=25); K.copias(t, giros)
    q = piel(K, en([aro(.0085, .0138, 6, 0), aro(.0085, .0310, 6, 0), aro(.0060, .0330, 6, 0)]), zinc, tapa1=True, nombre='esparrago', detalle=0, uv=1); K.copias(q, giros)
    for sx in (-1, 1):
        for sy in (-1, 1): K.solo_relieve(K.cil(.0205, .003, (sx * p, sy * p, e), zinc, seg=20, b=.0008, nombre='arandela'))

    # ---------------- tapa de registro (al frente) ----------------
    z0, z1, am = .44, .75, .046
    def cilz(x, z, r): a = x / RZ; return (r * sin(a), -r * cos(a), z)
    filas = [(0, .012), (.0035, .0035), (.012, 0), (.298, 0), (.3065, .0035), (.31, .012)]; nc = 4; R1 = RZ + .0042; V, F = [], []
    for z, m in filas:
        for i in range(nc + 1): V.append(cilz((2 * i / nc - 1) * (am - m), z0 + z, R1))
    for j in range(len(filas) - 1):
        for i in range(nc): k = j * (nc + 1) + i; F.append((k, k + 1, k + nc + 2, k + nc + 1))
    bor = [i for i in range(nc + 1)] + [j * (nc + 1) + nc for j in range(1, 6)] + [5 * (nc + 1) + i for i in range(nc - 1, -1, -1)] + [j * (nc + 1) for j in range(4, 0, -1)]; n0 = len(V)
    for k in bor:
        z, m = filas[k // (nc + 1)]; x = (2 * (k % (nc + 1)) / nc - 1) * (am - m); cx, cz = (1 + .0022 / am), z0 + z + (-.0018 if k < nc + 1 else .0018 if k >= 5 * (nc + 1) else 0); V.append(cilz(x * cx, cz, RZ - .0012))
    for i in range(len(bor)): j = (i + 1) % len(bor); F.append((bor[j], bor[i], n0 + i, n0 + j))
    K.pieza(V, F, gris, nombre='tapa', detalle=1, uv=2.2, suave=45)
    # junta oscura alrededor de la tapa (luz entre tapa y caño), horneada sobre el zócalo
    def marco_tapa(m, dz): return [(-am - m, z0 - dz), (am + m, z0 - dz), (am + m, z1 + dz), (-am - m, z1 + dz)]
    a_, b_ = marco_tapa(.0052, .0052), marco_tapa(.0006, .0006); V, F = [], []
    for i in range(4):
        j = (i + 1) % 4; n_ = 6; k0 = len(V)
        for t in range(n_ + 1):
            for P_ in (a_, b_): V.append(cilz(P_[i][0] + (P_[j][0] - P_[i][0]) * t / n_, P_[i][1] + (P_[j][1] - P_[i][1]) * t / n_, RZ + .0006))
        F += [(k0 + 2 * t, k0 + 2 * t + 2, k0 + 2 * t + 3, k0 + 2 * t + 1) for t in range(n_)]
    K.solo_relieve(K.pieza(V, F, junta, nombre='junta_tapa'))
    # número de columna (chapita adhesiva de mantenimiento)
    num = Image.new('RGB', (256, 160), (236, 234, 226)); dn = ImageDraw.Draw(num); dn.rectangle((5, 5, 250, 154), outline=(22, 24, 28), width=9)
    fnt = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 108); dn.text((128, 82), '047', font=fnt, fill=(22, 24, 28), anchor='mm')
    def etiqueta(img, nombre, zc, H, ancho_en, nf, nx, rug=.45):
        lam = K.lamina(img, rug=rug); V, F, C = [], [], []
        for j in range(nf + 1):
            for i in range(nx + 1): v = j / nf; u = (i / nx - .5) * ancho_en(v); V.append(cilz(u, zc + v * H, R1 + .0016)); C.append((i / nx, v) if ancho_en(0) == ancho_en(1) else (u / ancho_en(0) + .5, v))
        for j in range(nf):
            for i in range(nx): k = j * (nx + 1) + i; F.append((k, k + 1, k + nx + 2, k + nx + 1))
        K.solo_relieve(K.pieza(V, F, lam, nombre=nombre, cartel=[[C[k] for k in f] for f in F]))
    etiqueta(num, 'numero', z0 + .196, .046, lambda v: .072, 2, 6)
    # cerraduras de la tapa: cabeza embutida con hueco triangular
    for z in (z0 + .030, z1 - .030):
        en = (0, -R1 - .0002, z); K.solo_relieve(K.cil(.0125, .0022, (0, -R1 + .001, z), zinc, eje='Y', seg=24, b=.0008, nombre='cerradura', rot=(90, 0, 0)))
        K.solo_relieve(K.extruir([(.0068 * cos(pi / 2 + 2 * pi * i / 3), z + .0068 * sin(pi / 2 + 2 * pi * i / 3)) for i in range(3)], .0018, (0, -R1 - .0030, 0), junta, eje='Y', r=0, nombre='llave'))
    # calco de riesgo eléctrico
    n = 512; im = Image.new('RGB', (n, n), (244, 190, 30)); d = ImageDraw.Draw(im); H = .058; W = .066
    P = lambda x, y: (x * n, y * n); d.polygon([P(.5, .0), P(1, 1), P(0, 1)], fill=(24, 24, 26)); d.polygon([P(.5, .17), P(.885, .93), P(.115, .93)], fill=(246, 192, 28))
    d.polygon([P(.545, .33), P(.40, .63), P(.505, .62), P(.445, .80), P(.40, .775), P(.455, .91), P(.565, .815), P(.515, .81), P(.61, .555), P(.50, .565), P(.60, .36)], fill=(24, 24, 26))
    etiqueta(im, 'calco', z0 + .112, .062, lambda v: .070 * (1 - v * .97), 10, 8)

    # ---------------- brazo curvo ----------------
    INC = 5; X0, Z0 = .771, 6.047; ci, si = cos(radians(INC)), sin(radians(INC))
    mundo = lambda s, y, h: (X0 + s * ci - h * si, y, Z0 + s * si + h * ci)
    fin = mundo(.05, 0, .040); eje = bezier([(0, 0, 5.10), (0, 0, 5.72), (.30, 0, fin[2] - .52 * si / ci), fin], 15); nb = 8; A = []
    for i, c in enumerate(eje):
        a = Vector(eje[max(0, i - 1)]); g = Vector(eje[min(len(eje) - 1, i + 1)]); T = (g - a).normalized(); T = Vector((0, 0, 1)) if i == 0 else Vector((ci, 0, si)) if i == len(eje) - 1 else T; Xn = Vector((T.z, 0, -T.x)); r = .0315 - .003 * i / (len(eje) - 1)
        A.append([tuple(Vector(c) + Xn * (r * cos(2 * pi * q / nb)) + Vector((0, 1, 0)) * (r * sin(2 * pi * q / nb))) for q in range(nb)])
    piel(K, A, gris, comp=3, nombre='brazo', detalle=CERCA, uv=.42, suave=60)
    # manguito que une columna y brazo, con prisioneros
    piel(K, [aro(r, z, 12) for r, z in ((.0395, 5.044), (.0465, 5.051), (.0465, 5.166), (.0425, 5.174), (.0305, 5.182))], gris, nombre='manguito', uv=.7, detalle=1)
    for z in (5.075, 5.140):
        for a in (-pi / 2, pi / 2):
            K.solo_relieve(K.cil(.008, .0035, (0, (.0465 - .0012) * sin(a), z), zinc, eje='Y', seg=12, b=.0008, nombre='prisionero', rot=(90 if a < 0 else -90, 0, 0)))

    # ---------------- luminaria LED ----------------
    WT = [(0, .040), (.045, .042), (.095, .070), (.15, .124), (.205, .157), (.26, .167), (.51, .167), (.540, .1625), (.563, .150), (.581, .131), (.594, .105), (.600, .072)]
    HT = [(0, .080), (.045, .081), (.095, .087), (.15, .090), (.205, .088), (.26, .076), (.51, .052), (.540, .0485), (.563, .045), (.581, .041), (.594, .037), (.600, .032)]
    def seccion(s):
        w, h = interp(WT, s), interp(HT, s); k = max(0, min(1, (s - .03) / .11)); k = k * k * (3 - 2 * k); f = max(0, (s - .575) / .025); e_ = .022 - .006 * f; z_ = .005 * f
        cu = [(0, z_), (w - .012, z_), (w, .009 + z_), (w - .0015, e_ + .004), (w * .90, e_ + (h - e_) * .66), (w * .55, e_ + (h - e_) * .97), (0, h)]; ro = [(.040 * sin(pi * i / 6), .040 - .040 * cos(pi * i / 6)) for i in range(7)]
        return [(ro[i][0] * (1 - k) + cu[i][0] * k, ro[i][1] * (1 - k) + cu[i][1] * k) for i in range(7)]
    AR = []
    for s, _ in WT: m = seccion(s); AR.append([mundo(s, -y, h) for y, h in m] + [mundo(s, y, h) for y, h in m[5:0:-1]])
    piel(K, AR, fundido, tapa0=True, tapa1=True, nombre='cuerpo', detalle=CERCA, uv=1.25, suave=42)
    def arriba(s, y):
        """altura de la piel superior en (s, y)"""
        a = max(i for i in range(len(WT) - 1) if WT[i][0] <= s); s0, s1 = WT[a][0], WT[a + 1][0]; t = (s - s0) / (s1 - s0); m = [(p[0] * (1 - t) + q[0] * t, p[1] * (1 - t) + q[1] * t) for p, q in zip(seccion(s0), seccion(s1))]; return interp([(m[i][0], m[i][1]) for i in (6, 5, 4, 3)], abs(y))
    # aletas de disipación sobre el módulo LED: cinco cuchillas reales (se leen de costado y desde arriba)
    for y in (-.094, -.047, 0, .047, .094):
        V, F = [], []; est = ((.268, 0), (.292, 1), (.488, 1), (.520, 0))
        for x, k in est:
            for dy, dh in ((.0085, 0), (.0035, 1), (-.0035, 1), (-.0085, 0)):
                V.append(mundo(x, y + dy, arriba(x, y + dy) - .0012 + dh * (.0012 + .0125 * k)))
        for i in range(len(est) - 1):
            for q in range(3): k = i * 4 + q; F.append((k, k + 1, k + 5, k + 4))
        K.pieza(V, F, fundido, nombre='aleta', detalle=0, uv=.9, suave=35)
    # corte de la tapa del equipo
    def raya(s, ab, mat=junta, y1=.145): return K.solo_relieve(K.loft([[mundo(s - ab / 2, y, arriba(s - ab / 2, y) + .0006), mundo(s + ab / 2, y, arriba(s + ab / 2, y) + .0006)] for y in [y1 * (i / 20 * 2 - 1) for i in range(21)]], mat, cerrado=False, nombre='raya'))
    raya(.232, .0045)
    # cara inferior: marco, vidrio con lentes y tapa del equipo
    def placa(cx, lx, ly, r, z, h, mat, hueco=None, **kw):
        o = K.extruir(rrect(lx, ly, r, 5, cx, 0), h, (0, 0, 0), mat, r=0, huecos=[hueco] if hueco else (), **kw); o.data.transform(Matrix.Translation((0, 0, z))); o.matrix_world = Matrix.Translation((X0, 0, Z0)) @ Matrix.Rotation(-radians(INC), 4, 'Y'); return o
    K.solo_relieve(placa(.390, .312, .282, .040, -.0025, .0025, junta, nombre='marco'))
    K.solo_relieve(placa(.205, .0040, .245, .001, -.0006, .001, junta, nombre='corte'))
    for y in (-.075, .075): K.solo_relieve(placa(.186, .012, .012, .0058, -.0025, .003, zinc, nombre='tornillo'))
    def lentes(N):
        o = N.xyz(N.pos()); paso = .0345; f = lambda v, d: N.mat('SUBTRACT', N.mat('FRACT', N.mat('ADD', N.mat('DIVIDE', v, paso), d)), .5); a, c_ = f(N.mat('SUBTRACT', o[0], X0 + .390 * ci), 0.), f(o[1], 0.); r = N.mat('SQRT', N.mat('ADD', N.mat('MULTIPLY', a, a), N.mat('MULTIPLY', c_, c_)))
        return dict(color=N.rampa(r, [(.0, lin(0xfffdf2)), (.25, lin(0xfff4cc)), (.36, lin(0xcfae62)), (.5, lin(0xe6cd8c))]), rug=.25, luz=.8)
    luzm = K.material('lentes', lentes); an = [rrect(.286 - 2 * i, .256 - 2 * i, .030 - i, 3, .390, 0) for i in (0, .009)]; V = [mundo(x, -y, z) for ps, z in zip(an, (.002, -.0085)) for x, y in ps]; m = 16; F = [(i * m + q, i * m + (q + 1) % m, (i + 1) * m + (q + 1) % m, (i + 1) * m + q) for i in range(1) for q in range(m)] + [tuple(m + q for q in range(m))]
    K.pieza(V, F, luzm, nombre='difusor', detalle=CERCA, uv=1.7, suave=50)
    # fotocélula
    s = .150; h = interp(HT, s); o = piel(K, [aro(r, z, 12) for r, z in ((.040, -.006), (.039, .009), (.0335, .0105), (.0335, .044), (.030, .0505), (.019, .0535))], negro, tapa1=True, nombre='fotocelula', detalle=1, uv=1.1); o.matrix_world = Matrix.Translation(mundo(s, 0, h)) @ Matrix.Rotation(-radians(INC), 4, 'Y')

    # ---------------- nivel lejano ----------------
    q = b - .002; K.pieza([(x * q, y * q, z) for z in (0, e - .001) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], gris, nombre='placa_l', detalle=LEJOS, uv=.35)
    # caño hexagonal: los vértices del brazo se corren un poco hacia afuera de la curva para que las cuerdas no queden hundidas
    def fuera(i):
        T = (Vector(eje[min(len(eje) - 1, i + 1)]) - Vector(eje[i - 1])).normalized(); return tuple(Vector(eje[i]) + Vector((-T.z, 0, T.x)) * (.005 if i < len(eje) - 1 else 0))
    curva = [(0, 0, 5.10)] + [fuera(i) for i in (3, 6, 9, 12)] + [fin]
    A = [aro(r, z, 6, -pi / 3) for r, z in ((.0735, .010), (.0720, 1.060), (.0575, 1.128))]
    for i, c in enumerate(curva):
        T = Vector((0, 0, 1)) if i == 0 else Vector((ci, 0, si)) if i == len(curva) - 1 else (Vector(curva[i + 1]) - Vector(curva[i - 1])).normalized(); Xn = Vector((T.z, 0, -T.x)); r = .0390 if i == 0 else .0312
        A.append([tuple(Vector(c) + Xn * (r * cos(a)) + Vector((0, 1, 0)) * (r * sin(a))) for a in [-pi / 3 + 2 * pi * q / 6 for q in range(6)]])
    piel(K, A, gris, comp=(1.5, 3, 12, 3, 3, 3, 3, 3), nombre='columna_l', detalle=LEJOS, uv=.3, suave=65)
    AR = []
    for s in (.035, .215, .535, .599):
        m = seccion(s); m = [m[1], m[3], m[5]]; AR.append([mundo(s, -y * .99, h * .985 + .0008) for y, h in m] + [mundo(s, y * .99, h * .985 + .0008) for y, h in m[::-1]])
    piel(K, AR, fundido, tapa1=True, nombre='cuerpo_l', detalle=LEJOS, uv=.75, suave=50)
    K.pieza([mundo(x, y, -.0075) for x, y in ((.251, .124), (.529, .124), (.529, -.124), (.251, -.124))], [(0, 1, 2, 3)], luzm, nombre='difusor_l', detalle=LEJOS, uv=.35)
    # Las piezas del nivel lejano no deben entrar al horneado como superficies "reales" (manchaban de negro el brazo y el fuste):
    # su versión de alta es un triangulito escondido dentro del zócalo, así toman color y sombra de las piezas de verdad.
    for n_ in [n_ for n_, p_ in K.P.items() if p_['det'] is LEJOS]:
        K.version_alta(K.P[n_]['o'], K.pieza([(0, 0, .5), (.001, 0, .5), (0, .001, .5)], [(0, 1, 2)], junta, nombre='nada'))

    K.vista('base', (.62, -.85, .62), (0, 0, .36), 48)
    K.vista('pernos', (.28, -.36, .30), (0, 0, .05), 36)
    K.vista('luminaria abajo', (1.75, -1.15, 5.15), (.95, 0, 6.06), 38)
    K.vista('luminaria arriba', (1.55, -1.0, 6.85), (.85, 0, 6.05), 42)
