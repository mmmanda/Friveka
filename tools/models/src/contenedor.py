# Contenedor de reciclaje de carga lateral: cuba trapezoidal de plástico (con tinte) con nervaduras y reborde,
# tapa abombada gris con refuerzos, barra de manija y bisagras, muñones de izaje y cuatro ruedas con horquilla.
from kit import *
from PIL import Image, ImageDraw, ImageFont

Z0, Z1 = .27, 1.09                        # paredes inclinadas de la cuba
W0, W1, D0, D1 = 2.40, 2.62, 1.60, 1.84
def interp(a, b, z): return a + (b - a) * (z - Z0) / (Z1 - Z0)
def yc(z): return interp(D0, D1, z) / 2   # media profundidad de la pared a la altura z
def xc(z): return interp(W0, W1, z) / 2
AY = math.degrees(math.atan((D1 - D0) / 2 / (Z1 - Z0)))
AX = math.degrees(math.atan((W1 - W0) / 2 / (Z1 - Z0)))
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

def centrado(d, cx, cy, t, tam, col):
    d.text((cx, cy), t, font=ImageFont.truetype(F, tam), fill=col, anchor='mm')

def reciclaje(d, cx, cy, R, col, fondo):
    """tres flechas en triángulo (símbolo universal)"""
    P = [Vector((cx + R * cos(a), cy + R * sin(a))) for a in (-pi / 2, pi / 6, 5 * pi / 6)]
    g = R * .30
    for i in range(3):
        a, b, c = P[i], P[(i + 1) % 3], P[(i + 2) % 3]
        u = (b - a).normalized(); v = (c - b).normalized()
        p0 = a + u * R * .52; p1 = b - u * R * .28; p2 = b + v * R * .28
        pts = [tuple(p0)] + bezier([(p1.x, p1.y), (b.x, b.y), (p2.x, p2.y)], 10) + [tuple(b + v * R * .50)]
        pts = [(p[0], p[1]) for p in pts]
        d.line(pts, fill=col, width=int(g), joint='curve')
        e = b + v * R * .48; n = Vector((-v.y, v.x))
        d.polygon([tuple(e + n * g * 1.05), tuple(e + v * g * 1.35), tuple(e - n * g * 1.05)], fill=col)

def etiqueta():
    """pocas palabras y muy grandes: se lee con los ~250 px que le tocan en la textura"""
    W, H = 600, 400; im = Image.new('RGB', (W, H), (244, 244, 240)); d = ImageDraw.Draw(im)
    verde = (24, 108, 56)
    d.rounded_rectangle((6, 6, W - 7, H - 7), 30, outline=verde, width=14)
    reciclaje(d, W / 2, 130, 92, verde, (244, 244, 240))
    centrado(d, W / 2, 262, 'RECICLABLES', 76, verde)
    d.rounded_rectangle((26, 310, W - 27, H - 26), 16, fill=verde)
    centrado(d, W / 2, 342, 'PAPEL · PLÁSTICO · VIDRIO', 35, (255, 255, 255))
    return im

def aviso_lateral():
    W, H = 400, 240; im = Image.new('RGB', (W, H), (244, 244, 240)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((5, 5, W - 6, H - 6), 20, outline=(40, 42, 46), width=9)
    centrado(d, W / 2, 62, 'NO TIRAR', 62, (176, 36, 30))
    centrado(d, W / 2, 132, 'ESCOMBROS', 51, (176, 36, 30))
    d.line((34, 172, W - 34, 172), fill=(40, 42, 46), width=6)
    centrado(d, W / 2, 205, 'LIMPIO Y SECO', 40, (24, 108, 56))
    return im

def reflectivo():
    W, H = 256, 40; im = Image.new('RGB', (W, H), (236, 236, 230)); d = ImageDraw.Draw(im)
    for x in range(-H, W + H, 72): d.polygon([(x, H), (x + 36, H), (x + 36 + H, 0), (x + H, 0)], fill=(196, 40, 32))
    return im

def normales_afuera(o):
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o

RX, RY, RR = 1.00, .60, .118             # ruedas: posición y radio (el borde superior toca el piso de la cuba)

def nivel_lejano(G):
    """El simplificador del taller poda las ruedas en el nivel lejano (la cuba queda flotando) y atraviesa las etiquetas.
    Ese nivel se arma acá a mano (~240 triángulos) con vértices que ya existen en la malla: G = puntos clave del modelo."""
    import sys, itertools
    import numpy as np
    M = sys.modules.get('__main__')
    if not hasattr(M, 'simplificar') or not hasattr(M, 'mo'): return
    original = getattr(M.simplificar, 'original', M.simplificar)
    def simplificar(I, P, A, W, meta, error, op=0):
        if not op & M.mo.SIMPLIFY_PRUNE: return original(I, P, A, W, meta, error, op)
        P_ = np.asarray(P); uv = np.asarray(A)[:, 3:5]; Nor = np.asarray(A)[:, :3]; usados = np.unique(np.asarray(I)); salida = []; cache = {}
        def cand(q):
            q = (q[0], q[2], -q[1])            # Blender -> juego
            if q not in cache:
                d = ((P_[usados] - q) ** 2).sum(1); cache[q] = usados[d < max(d.min() * 1.001, 4e-7)][:6]
                if d.min() > 4e-4: print('  aviso: punto lejano sin vértice', q, d.min() ** .5)
            return cache[q]
        def tri(a, b, c, fuera):
            """fuera: dirección (Blender) hacia donde debe mirar. Entre vértices repetidos elige la combinación de UV más compacta"""
            def costo(t): return sum(float(((uv[t[i]] - uv[t[i - 1]]) ** 2).sum()) ** .5 for i in range(3))
            g = np.array((fuera[0], fuera[2], -fuera[1]), 'f4'); g /= np.linalg.norm(g)
            def mira(q):                       # descarta los vértices de otra superficie que comparten el punto (p. ej. el piso)
                C = cand(q); d = Nor[C] @ g; return C[d > min(.3, d.max() - 1e-3)]
            t = min(itertools.product(mira(a), mira(b), mira(c)), key=costo)
            n = np.cross(P_[t[1]] - P_[t[0]], P_[t[2]] - P_[t[0]])
            salida.append(t if np.dot(n, (fuera[0], fuera[2], -fuera[1])) > 0 else (t[0], t[2], t[1]))
        for tipo, pts, fuera in G:
            if tipo == 'q': tri(pts[0], pts[1], pts[2], fuera); tri(pts[0], pts[2], pts[3], fuera)
            else:
                for i in range(1, len(pts) - 1): tri(pts[0], pts[i], pts[i + 1], fuera)
        return np.array(salida, 'u4').ravel(), 0.
    simplificar.original = original; M.simplificar = simplificar

def faja_uv(K, o, filas, cerrar_col=False):
    """UV de un loft abierto como una sola faja: u = largo a lo largo de la sección, v = largo entre secciones"""
    me = o.data; uvl = me.uv_layers.new(name='UVMap'); n = len(me.vertices) // filas; co = [v.co.copy() for v in me.vertices]
    ref = max(range(filas), key=lambda f: sum((co[f * n + i] - co[f * n + i - 1]).length for i in range(1, n)))
    L = [0]
    for i in range(1, n): L.append(L[-1] + (co[ref * n + i] - co[ref * n + i - 1]).length)
    H = [0]
    for f in range(1, filas): H.append(H[-1] + sum((co[f * n + i] - co[(f - 1) * n + i]).length for i in range(n)) / n)
    for pol in me.polygons:
        for li in pol.loop_indices:
            v = me.loops[li].vertex_index; uvl.data[li].uv = (L[v % n], H[v // n])
    K.P[o.name]['uvok'] = True

def modelo(K):
    G = []                                     # caras del nivel lejano: ('q' | 'p', puntos, hacia dónde mira)
    def cuba(N):
        a = lin(0xeceeec); r = N.ruido(5, 4, .6); gr = N.ruido(170, 1, .5); z = N.xyz(N.pos())[2]
        bajo = N.mat('MULTIPLY', N.rango(z, .24, .55, 1, 0), N.rango(N.ruido(14, 4, .7), .35, .65, .25, 1))
        col = N.mezcla(N.rango(r, .35, .7, 0, .07), a, mezcla(a, (0, 0, 0), .4))
        col = N.mezcla(N.mat('MULTIPLY', bajo, .34), col, lin(0x77746c))
        col = N.mezcla(N.mat('MULTIPLY', N.borde(.008), .5), col, (1, 1, 1))
        return dict(color=col, rug=N.mat('ADD', N.rango(r, .3, .7, .38, .5), N.mat('MULTIPLY', bajo, .25)), tinte=1, relieve=gr, prof=.0003)
    plast = K.material('cuba', cuba)
    def gris(N):
        a = lin(0x50555c); r = N.ruido(4, 3, .55); g = N.ruido(200, 1, .5)
        col = N.mezcla(N.rango(r, .35, .7, 0, .025), a, mezcla(a, (0, 0, 0), .35))
        col = N.mezcla(N.mat('MULTIPLY', N.borde(.006), .16), col, mezcla(a, (1, 1, 1), .35))
        return dict(color=col, rug=.68, relieve=g, prof=.0002)
    tapa = K.material('tapa_gris', gris)
    negro = K.plastico(0x1f2124, brillo=.5)
    galva = K.metal('galvanizado')
    goma = K.goma()

    # ---------- cuba: media piel (frente + costado derecho) con nervaduras en la malla; la otra mitad es la misma girada 180° ----------
    def media(w, d, r, z, p):
        x2, y2 = w / 2, d / 2; base = rrect(w, d, r, 3); q = [base[i * 4:i * 4 + 4] for i in range(4)]
        def nerv(c, a): return [(c - a / 2, 0), (c - a / 2 + .024, p), (c + a / 2 - .024, p), (c + a / 2, 0)]
        pts = list(q[2])
        for c in (-.93, -.66, .66, .93): pts += [(u, -y2 - v) for u, v in nerv(c, .11)]
        pts += q[3]
        for c in (-.50, .50): pts += [(x2 + v, u) for u, v in nerv(c, .12)]
        pts += q[0][:1]
        return [(x, y, z) for x, y in pts]
    def anillo(z, p, r=.16): return media(interp(W0, W1, z), interp(D0, D1, z), r, z, p)
    cu = K.loft([media(W0 - .08, D0 - .08, .12, .235, 0), anillo(Z0 + .005, 0), anillo(.335, 0), anillo(.385, .030), anillo(1.115, .034, .17)],
                plast, nombre='cuba', suave=45, cerrado=False, tapas=False)
    # UV en dos fajas continuas: frente y costado
    me = cu.data; uvl = me.uv_layers.new(name='UVMap'); n = len(me.vertices) // 5; co = [v.co.copy() for v in me.vertices]; arr = co[-n:]; L = [0]
    for i in range(1, n): L.append(L[-1] + (arr[i] - arr[i - 1]).length)
    corte = 4 + 16 + 1
    for pol in me.polygons:
        q = min(me.loops[li].vertex_index % n for li in pol.loop_indices); sec = int(q >= corte)
        for li in pol.loop_indices:
            v = me.loops[li].vertex_index; uvl.data[li].uv = (L[v % n] - (L[corte] if sec else 0), co[v].z + sec * 1.0)
    K.P[cu.name]['uvok'] = True
    K.copias(cu, [((0, 0, 0), 180)])
    def octo(A):                               # 8 puntos de una sección: dos por esquina (frente-izq, frente-der, atrás-der, atrás-izq)
        der = [A[0], A[2], A[21], A[23], A[32]]
        return der[:4] + [(-x, -y, z) for x, y, z in der[:4]]
    def girar(o): return (-o[0], -o[1], o[2])
    abajo, arriba = octo(media(W0 - .08, D0 - .08, .12, .235, 0)), octo(anillo(1.115, .034, .17))
    lados = [(-1, -1, 0), (0, -1, 0), (1, -1, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0), (-1, 1, 0), (-1, 0, 0)]
    for i in range(8):
        j = (i + 1) % 8; G.append(('q', [abajo[i], abajo[j], arriba[j], arriba[i]], lados[i]))
    G.append(('p', abajo, (0, 0, -1)))

    # reborde: media vuelta repetida, sección con canto y labio inferior
    def borde(w, d, r, z):
        base = rrect(w, d, r, 3); q = [base[i * 4:i * 4 + 4] for i in range(4)]
        return [(x, y, z) for x, y in q[2] + q[3] + q[0][:1]]
    rb = K.loft([borde(W1, D1, .17, 1.100), borde(2.74, 1.94, .20, 1.112), borde(2.74, 1.94, .20, 1.176), borde(2.66, 1.86, .17, 1.194)],
                plast, nombre='reborde', suave=50, cerrado=False, tapas=False)
    faja_uv(K, rb, 4)
    K.copias(rb, [((0, 0, 0), 180)])
    def octr(w, d, r, z):
        A = borde(w, d, r, z); der = [A[0], A[3], A[4], A[7]]
        return der + [(-x, -y, z_) for x, y, z_ in der]
    r0, r1, r2 = octr(W1, D1, .17, 1.100), octr(2.74, 1.94, .20, 1.112), octr(2.66, 1.86, .17, 1.194)
    for i in range(8):
        j = (i + 1) % 8; G.append(('q', [r0[i], r0[j], r1[j], r1[i]], (0, 0, -1))); G.append(('q', [r1[i], r1[j], r2[j], r2[i]], lados[i]))

    # piso de la cuba (solo de cerca y medio)
    A = media(W0 - .08, D0 - .08, .12, .235, 0)[:-1]; pts = (A + [(-x, -y, z) for x, y, z in A])[::-1]   # mismo contorno que la cuba: sin rendijas
    K.pieza(pts, [tuple(range(len(pts)))], negro, nombre='fondo', uv=.1)

    # ---------- etiquetas (pegadas a la pared inclinada; atrás y el otro costado comparten textura) ----------
    z = .71
    e = K.cartel(etiqueta(), 1.02, .68, (0, -yc(z) - .011, z), (AY, 0, 0), rug=.35, uv=2.6, nombre='etiqueta')
    K.copias(e, [((0, 0, 0), 180)])
    z = .57
    av = K.cartel(aviso_lateral(), .62, .372, (xc(z) + .011, 0, z), (AX, 0, 90), rug=.35, uv=2.0, nombre='aviso')
    K.copias(av, [((0, 0, 0), 180)])
    for o in (e, av):                          # las etiquetas son láminas: se copian tal cual al nivel lejano
        me = o.data; mw = o.matrix_world
        pts = [tuple(mw @ v.co) for v in me.vertices]; nor = tuple(mw.to_3x3() @ Vector((0, -1, 0)))
        G.append(('q', pts, nor)); G.append(('q', [girar(q) for q in pts], girar(nor)))
    z = 1.045
    rf = K.cartel(reflectivo(), .34, .052, (.90, -yc(z) - .044, z), (AY, 0, 0), rug=.25, uv=1.6, nombre='reflectivo', detalle=1)
    K.espejo(rf, 'X'); K.espejo(rf, 'Y')

    # ---------- tapa abombada (media, reflejada) ----------
    PERFIL = [(-.950, 1.194), (-.954, 1.250), (-.925, 1.284), (-.855, 1.308), (-.62, 1.402), (-.32, 1.485), (0, 1.526), (.22, 1.532),
              (.47, 1.508), (.72, 1.440), (.895, 1.355), (.956, 1.296), (.962, 1.194)]
    def seccion(x, f, ins, nerv=0):
        return [(x, y * (1 - ins / .96), (1.255 + (z - 1.255) * f if z > 1.255 else z) + (nerv if 3 <= i <= 10 else 0)) for i, (y, z) in enumerate(PERFIL)]
    est = [(0, 1, 0, .018), (.055, 1, 0, .018), (.085, 1, 0, 0), (.715, 1, 0, 0), (.745, 1, 0, .018), (.855, 1, 0, .018), (.885, 1, 0, 0),
           (1.29, .98, 0, 0), (1.362, .85, .010, 0), (1.400, .45, .055, 0)]
    aros = [seccion(x, f, i, n) for x, f, i, n in est]
    t = K.loft(aros, tapa, nombre='tapa', suave=42, tapas=False)
    m = len(PERFIL)
    bm = bmesh.new(); bm.from_mesh(t.data); bm.verts.ensure_lookup_table()
    bm.faces.new([bm.verts[(len(aros) - 1) * m + i] for i in range(m)])
    bm.faces.ensure_lookup_table(); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.normal_update()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z < -.9], context='FACES_ONLY'); bm.to_mesh(t.data); bm.free()
    me = t.data; uvl = me.uv_layers.new(name='UVMap'); Lp = [0]
    for i in range(1, m): Lp.append(Lp[-1] + (Vector(aros[3][i]) - Vector(aros[3][i - 1])).length)
    for pol in me.polygons:
        tapa_fin = len(pol.vertices) > 4
        for li in pol.loop_indices:
            v = me.loops[li].vertex_index; c = me.vertices[v].co
            uvl.data[li].uv = (c.y + 1.0, c.z + 2.6) if tapa_fin else (est[v // m][0] + (.02 if v % m > 20 else 0), Lp[v % m])
    K.P[t.name]['uvok'] = True
    K.espejo(t, 'X')
    I = (0, 1, 3, 5, 7, 9, 11, 12); ST = [(-1.4, 9), (-1.29, 7), (-.085, 2), (.085, 2), (1.29, 7), (1.4, 9)]
    filas = [[((-1 if x < 0 else 1) * aros[k][i][0], aros[k][i][1], aros[k][i][2]) for i in I] for x, k in ST]
    for f0, f1 in zip(filas, filas[1:]):
        for i in range(len(I) - 1):
            G.append(('q', [f0[i], f0[i + 1], f1[i + 1], f1[i]], (0, (PERFIL[I[i]][0] + PERFIL[I[i + 1]][0]) * .5, .5)))
    G.append(('p', filas[0], (-1, 0, 0))); G.append(('p', filas[-1], (1, 0, 0)))
    bajo = [a[-1] for a in aros] + [a[0] for a in aros[::-1]]
    b = K.pieza(bajo, [tuple(range(len(bajo)))], negro, nombre='bajo_tapa', uv=.1, detalle=0)
    normales_afuera(b)
    if b.data.polygons[0].normal.z > 0: b.data.flip_normals()
    K.espejo(b, 'X')

    # ---------- barra de manija al frente y bisagras atrás ----------
    pts = curvar([(-.74, -.935, 1.232), (-.74, -.980, 1.232), (.74, -.980, 1.232), (.74, -.935, 1.232)], .032, 2)
    K.cano(pts, .020, galva, seg=6, nombre='manija', detalle=1, uv=.6)
    o = K.caja((.085, .030, .075), (.74, -.958, 1.232), negro, r=0, nombre='soporte', detalle=0, uv=.6); K.espejo(o)
    o = K.cil(.028, .26, (.55, .972, 1.190), negro, eje='X', seg=8, b=.005, nombre='bisagra', detalle=0, uv=.6); K.espejo(o)

    # ---------- muñones de izaje en los costados ----------
    z = .88; x = xc(z)
    o = K.caja((.028, .28, .27), (x + .004, 0, z), galva, r=.007, n=1, rot=(0, AX, 0), nombre='placa', uv=.8, detalle=1); K.espejo(o)
    o = K.cil(.040, 1.385 - x, (x + .006, 0, z), galva, eje='X', seg=8, b=0, nombre='perno', detalle=1, uv=.7); K.espejo(o)
    o = K.cil(.066, .022, (1.378, 0, z), galva, eje='X', seg=10, b=.006, nombre='cabeza', detalle=0, uv=.7); K.espejo(o)
    for dy in (-.095, .095):
        for dz in (-.09, .09):
            xx = xc(z + dz) + .004 + .014
            o = K.cil(.016, .006, (xx - .002, dy, z + dz), K.metal('hierro'), eje='X', seg=8, b=.002, nombre='bulon', uv=.4); K.solo_relieve(o); K.espejo(o)

    # ---------- ruedas giratorias: cubierta de goma con maza gris, horquilla y plato ----------
    X, Y, R = RX, RY, RR
    perfil = [(.052, -.042), (.096, -.042), (R, -.022), (R, .022), (.096, .042), (.052, .042)]
    o = K.torno(perfil, (X, Y, R), goma, seg=10, rot=(0, 90, 0), nombre='rueda', uv=.6, suave=50); K.espejo(o, 'X'); K.espejo(o, 'Y')
    o = K.cil(.058, .090, (X - .045, Y, R), galva, eje='X', seg=8, b=0, nombre='maza', detalle=0, uv=.8); K.espejo(o, 'X'); K.espejo(o, 'Y')
    for dx in (-.060, .048):
        o = K.extruir([(Y - .080, .238), (Y - .036, .100), (Y, .084), (Y + .036, .100), (Y + .080, .238)], .012, (X + dx, 0, 0), galva, eje='X', r=0,
                      nombre='horquilla', detalle=1, uv=.6); K.espejo(o, 'X'); K.espejo(o, 'Y')
    o = K.caja((.180, .190, .012), (X, Y, .236), galva, r=0, nombre='plato', detalle=0, uv=.6); K.espejo(o, 'X'); K.espejo(o, 'Y')

    for sx in (-1, 1):                         # ruedas de 6 lados en el nivel lejano
        for sy in (-1, 1):
            A0, A1 = ([(sx * X + dx, sy * Y + R * sin(radians(a)), R - R * cos(radians(a))) for a in (0, 72, 108, 180, 252, 288)] for dx in (-.022, .022))
            G.append(('p', A0, (-1, 0, 0))); G.append(('p', A1, (1, 0, 0)))
            for i, a in enumerate((36, 90, 144, 216, 270, 324)):
                j = (i + 1) % 6; G.append(('q', [A0[i], A0[j], A1[j], A1[i]], (0, sin(radians(a)), -cos(radians(a)))))
    nivel_lejano(G)

    # ---------- detalle horneado: cartelas bajo el reborde y tapón de desagüe ----------
    z = 1.065
    for u in (-.80, .80):
        o = K.caja((.030, .006, .085), (u, -yc(z) - .001, z), plast, r=.002, n=1, rot=(AY, 0, 0), nombre='cartela', uv=.3); K.solo_relieve(o); K.espejo(o, 'X'); K.espejo(o, 'Y')
    for u in (-.27, .27):
        o = K.caja((.006, .030, .085), (xc(z) + .001, u, z), plast, r=.002, n=1, rot=(0, AX, 0), nombre='cartela_lat', uv=.3); K.solo_relieve(o); K.espejo(o, 'X'); K.espejo(o, 'Y')
    z = .36
    o = K.cil(.045, .012, (xc(z) - .004, -.62, z), negro, eje='X', seg=8, b=.003, nombre='tapon', uv=.4, detalle=0); K.copias(o, [((0, 0, 0), 180)])

    K.vista('frente', (0, -5.2, 1.1), (0, 0, .75), 34)
    K.vista('perfil', (5.2, 0, 1.0), (0, 0, .75), 30)
    K.vista('rueda', (2.3, -1.9, .55), (1.1, -.65, .25), 30)
    K.vista('dorso', (-2.8, 3.4, 2.3), (0, .1, .8), 36)
