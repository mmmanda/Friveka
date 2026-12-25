# Módulo de 1 m de ventana corrida de oficina, en aluminio pintado claro: vierteaguas con goterón, antepecho en chapa con panel embutido
# con juntas abiertas, umbral, paño fijo abajo, travesaño, hoja proyectante con manija, veneciana a medio bajar detrás del vidrio
# (pintada), dintel con rejilla de ventilación, babeta superior y montante con tapa ranurada en el costado izquierdo.
# Empalma por x=±0.5. Los tramos horizontales son media pieza reflejada (comparten textura) y el nivel lejano está hecho a mano.
from kit import *
from PIL import Image, ImageDraw, ImageFilter

M, AF, AH = .5, .08, 1.76                    # medio módulo, medio fondo (pared en y=+AF), alto
XM = -.446                                   # cara interior del montante
CX = (XM + M) / 2                            # centro del paño entre montantes
GY = -.018                                   # plano del vidrio
ZG0, ZG1 = .300, 1.548                       # vidrio (abajo, arriba)
ZT0, ZT1 = .668, .712                        # travesaño
PB = .040                                    # perfil de la hoja
LEJOS = Vector((4.0, 0, 0))

class Lugares(list):
    """lugares donde se exporta una pieza, reemplazando a la original (para hornear el nivel lejano apartado)"""
    def __iter__(s): return iter(())
    def __radd__(s, otra): return [s[i] for i in range(len(s))]
class Niveles(tuple):
    """detalle= con la lista exacta de niveles en que se ve la pieza"""
    def __ge__(s, n): return n in s
CERCA, CM, LEJANO, TODOS = Niveles((0,)), Niveles((0, 1)), Niveles((2,)), Niveles((0, 1, 2))
S = Matrix.Diagonal((-1, 1, 1, 1))

# perfiles (y, z) de abajo hacia arriba
PIE = [(AF, .012), (-.058, .012), (-.064, .000), (-.077, .000), (-.080, .004), (-.080, .022), (-.076, .028), (-.040, .046),   # vierteaguas
       (-.034, .048), (-.034, .058), (-.047, .058), (-.051, .062), (-.051, .232), (-.047, .236), (-.034, .236), (-.034, .246),   # antepecho
       (-.060, .246), (-.064, .251), (-.064, .287), (-.060, .292), (-.030, .301), (GY, .303)]                                   # umbral
CAB = [(GY, 1.545), (-.030, 1.547), (-.060, 1.552), (-.064, 1.557), (-.064, 1.588), (-.060, 1.593), (-.034, 1.593), (-.034, 1.605),   # marco superior
       (-.047, 1.605), (-.051, 1.609), (-.051, 1.705), (-.047, 1.709), (-.034, 1.709), (-.034, 1.718),                              # dintel
       (-.075, 1.718), (-.079, 1.722), (-.079, 1.736), (-.074, 1.742), (AF, 1.760)]                                                 # babeta

def barrido(K, perfil, estaciones, mat, nombre, inv=False, uv=1.0, det=CM, suave=38, comp=1.0):
    """une un perfil 2D pasando por estaciones (funciones punto2D -> 3D). Cada tramo tiene su isla de textura."""
    L = [0]
    for a, b in zip(perfil, perfil[1:]): L.append(L[-1] + hypot(b[0] - a[0], b[1] - a[1]))
    n = len(perfil); V = [e(p) for e in estaciones for p in perfil]; F, U = [], []
    for j in range(len(estaciones) - 1):
        eje = (Vector(V[(j + 1) * n]) - Vector(V[j * n])).normalized()
        for i in range(n - 1):
            a, b = j * n + i, (j + 1) * n + i
            f = (a, a + 1, b + 1, b) if inv else (a, b, b + 1, a + 1); F.append(f)
            U.append([(L[k % n] + j * .3, (Vector(V[k]) - Vector(V[j * n])).dot(eje) * comp) for k in f])
    return K.pieza(V, F, mat, uvs=U, nombre=nombre, suave=suave, detalle=det, uv=uv)

def cara(K, pts, mat, mira, nombre, uv=1.0, det=CM, cartel=None):
    """polígono plano suelto, orientado hacia la dirección 'mira'"""
    a = Vector(mira); n = Vector((0, 0, 0))
    for p, q in zip(pts, pts[1:] + pts[:1]): n += Vector(p).cross(Vector(q))
    if n.dot(a) < 0: pts = pts[::-1]; cartel = cartel[::-1] if cartel else None
    e = max(range(3), key=lambda i: abs(a[i])); i, j = [k for k in range(3) if k != e]
    return K.pieza(pts, [tuple(range(len(pts)))], mat, uvs=[[(p[i], p[j]) for p in pts]], cartel=[cartel] if cartel else None, nombre=nombre, detalle=det, uv=uv, suave=30)

# ---------- materiales (mismo aluminio pintado que la ventana corrediza) ----------
def pintado(K, nombre, c, rug=.34, lineas=None, var=.07):
    def f(N):
        a = lin(c); r = N.ruido(5, 3, .6); col = N.mezcla(N.rango(r, .35, .7, 0, var), a, mezcla(a, (0, 0, 0), .4))
        if lineas: col = N.mezcla(N.mat('MINIMUM', lineas(N, N.xyz(N.pos())), 1), col, mezcla(a, (0, 0, 0), .62))
        return dict(color=col, rug=N.rango(r, .3, .7, rug - .04, rug + .08))
    return K.material(nombre, f)
def cerca_de(N, v, a, h): return N.rango(N.mat('ABSOLUTE', N.mat('SUBTRACT', v, a)), h * .6, h * 1.4, 1, 0)
def y_(N, *m):
    q = m[0]
    for x in m[1:]: q = N.mat('MULTIPLY', q, x)
    return q
def o_(N, *m):
    q = m[0]
    for x in m[1:]: q = N.mat('MAXIMUM', q, x)
    return q
def entre(N, v, a, b, s=.002): return y_(N, N.rango(v, a - s, a + s, 0, 1), N.rango(v, b - s, b + s, 1, 0))
def punto(N, p, x, z, r): return N.rango(N.mat('SQRT', N.mat('ADD', N.mat('POWER', N.mat('SUBTRACT', p[0], x), 2), N.mat('POWER', N.mat('SUBTRACT', p[2], z), 2))), r * .7, r * 1.2, 1, 0)

# ---------- imagen del vidrio ----------
EP = 340
VX0, VX1 = XM, M
def vidrio_img():
    """cielo y enfrente reflejados, veneciana a medio bajar y oficina en penumbra. Los bordes izquierdo y derecho se repiten."""
    W, H = round((VX1 - VX0) * EP), round((ZG1 - ZG0) * EP); X = lambda x: (x - VX0) * EP; Y = lambda z: H - (z - ZG0) * EP
    def capa(): c = Image.new('RGBA', (W, H), 0); return c, ImageDraw.Draw(c)
    paradas = [(0, (30, 42, 54)), (.3, (40, 58, 76)), (.65, (70, 102, 132)), (1, (144, 178, 208))]
    col = Image.new('RGB', (1, H))
    for j in range(H):
        t = 1 - j / (H - 1)
        for (a, ca), (b, cb) in zip(paradas, paradas[1:]):
            if a <= t <= b: col.putpixel((0, j), tuple(round(ca[k] + (cb[k] - ca[k]) * (t - a) / (b - a)) for k in range(3))); break
    im = col.resize((W, H)).convert('RGBA')
    # oficina en penumbra: respaldos y monitores apenas insinuados
    c, d = capa()
    for x, w, z in ((-.30, .20, .50), (.19, .15, .47)):
        d.rounded_rectangle((X(x), Y(z), X(x + w), Y(z - .12)), 8, fill=(12, 18, 24, 150)); d.rectangle((X(x + w / 2 - .012), Y(z - .11), X(x + w / 2 + .012), H), fill=(12, 18, 24, 150))
    d.rectangle((0, Y(.355), W, H), fill=(78, 74, 66, 80))
    im = Image.alpha_composite(im, c.filter(ImageFilter.GaussianBlur(2.2)))
    # veneciana: cabezal, lamas de 50 mm, zócalo y cintas
    zb = 1.040; paso = .064; c, d = capa()
    d.rectangle((0, Y(ZG1), W, Y(zb)), fill=(24, 32, 42, 205))
    z = 1.486
    while z > zb + .050:
        y = Y(z); h = .046 * EP
        d.rectangle((0, y, W, y + h * .55), fill=(214, 216, 208, 255)); d.rectangle((0, y + h * .55, W, y + h), fill=(156, 160, 158, 255))
        z -= paso
    d.rectangle((0, Y(zb + .024), W, Y(zb)), fill=(170, 172, 168, 255)); d.line((0, Y(zb), W, Y(zb)), fill=(96, 100, 100, 255), width=2)
    d.rectangle((0, Y(ZG1), W, Y(1.492)), fill=(178, 180, 176, 255))
    for x in (-.24, .30):
        d.rectangle((X(x) - 3, Y(1.49), X(x) + 3, Y(zb)), fill=(88, 90, 88, 255))
    # varilla para orientar las lamas
    d.line((X(.405), Y(1.49), X(.412), Y(.86)), fill=(178, 190, 196, 230), width=3); d.line((X(.412), Y(.88), X(.413), Y(.80)), fill=(90, 98, 104, 240), width=5)
    im = Image.alpha_composite(im, c)
    # tinte del vidrio sobre lo de adentro
    im = Image.alpha_composite(im, Image.new('RGBA', (W, H), (52, 92, 126, 44)))
    # edificios de enfrente reflejados abajo (empiezan y terminan a la misma altura)
    c, d = capa(); x = VX0
    for w, h in ((.11, .50), (.15, .58), (.19, .44), (.12, .54), (.22, .41), (.09, .52), (.066, .50)):
        d.rectangle((X(x), Y(h), X(x + w) + 1, H), fill=(14, 22, 30, 80)); x += w
    im = Image.alpha_composite(im, c.filter(ImageFilter.GaussianBlur(1.6)))
    c, d = capa()                                             # ventanas de los edificios de enfrente
    x = VX0
    for w, h in ((.11, .50), (.15, .58), (.19, .44), (.12, .54), (.22, .41), (.09, .52), (.066, .50)):
        z = h - .045
        while z > .33:
            u = x + .022
            while u + .026 < x + w:
                d.rectangle((X(u), Y(z), X(u + .026), Y(z - .034)), fill=(132, 168, 196, 46)); u += .048
            z -= .068
        x += w
    for x0 in (-.34, .09):                                    # tubos de luz adentro
        d.rectangle((X(x0), Y(.645), X(x0 + .22), Y(.625)), fill=(226, 232, 214, 70))
    im = Image.alpha_composite(im, c.filter(ImageFilter.GaussianBlur(1.2)))
    # reflejos en diagonal y nubes
    c, d = capa()
    d.polygon([(X(-.40), Y(.30)), (X(-.02), Y(1.548)), (X(.17), Y(1.548)), (X(-.21), Y(.30))], fill=(208, 230, 246, 34))
    d.polygon([(X(-.14), Y(.30)), (X(.24), Y(1.548)), (X(.28), Y(1.548)), (X(-.10), Y(.30))], fill=(220, 238, 252, 34))
    d.polygon([(X(.22), Y(.30)), (X(.44), Y(1.02)), (X(.44), Y(.80)), (X(.29), Y(.30))], fill=(200, 224, 242, 22))
    im = Image.alpha_composite(im, c.filter(ImageFilter.GaussianBlur(2.5)))
    c, d = capa()
    for cx, cz, rx, rz, al in ((-.17, .93, .15, .034, 40), (-.07, .955, .09, .040, 34), (.22, .80, .13, .028, 28)):
        d.ellipse((X(cx - rx), Y(cz + rz), X(cx + rx), Y(cz - rz)), fill=(190, 210, 228, al))
    im = Image.alpha_composite(im, c.filter(ImageFilter.GaussianBlur(8)))
    # burletes y sombra que tiran los perfiles sobre el vidrio
    c, d = capa()
    for z in (ZG1 - PB, ZT0): d.rectangle((0, Y(z), W, Y(z - .03)), fill=(2, 6, 10, 130))
    d.rectangle((0, 0, X(XM + PB + .018), Y(ZT1)), fill=(2, 6, 10, 80)); d.rectangle((0, Y(ZT0), X(XM + .02), H), fill=(2, 6, 10, 90))
    im = Image.alpha_composite(im, c.filter(ImageFilter.GaussianBlur(3)))
    d = ImageDraw.Draw(im); g = (20, 23, 27, 255)
    d.rectangle((X(XM + PB) - 3, Y(ZG1 - PB) - 3, X(M - PB) + 3, Y(ZT1 + PB) + 3), outline=g, width=6)
    for z in (ZT0, ZG0 + .007): d.line((0, Y(z), W, Y(z)), fill=g, width=6)
    d.line((X(XM) + 2, Y(ZT0), X(XM) + 2, H), fill=g, width=6)
    return im.convert('RGB')

def modelo(K):
    claro = 0xe9e9e6
    # chapa del antepecho y dintel: junta entre módulos, tornillos, rejilla y desagües del umbral
    def l_chapa(N, p):
        ax = N.mat('ABSOLUTE', N.mat('SUBTRACT', p[0], CX))
        return o_(N, N.rango(ax, .4695, .471, 0, 1),
                  punto(N, (ax, p[1], p[2]), .430, .082, .0065), punto(N, (ax, p[1], p[2]), .430, .212, .0065),
                  punto(N, (ax, p[1], p[2]), .430, 1.627, .0065), punto(N, (ax, p[1], p[2]), .430, 1.687, .0065),
                  y_(N, N.rango(ax, .165, .170, 1, 0), o_(N, cerca_de(N, p[2], 1.640, .0075), cerca_de(N, p[2], 1.672, .0075))))
    def chapa(N):
        a = lin(claro); p = N.xyz(N.pos()); ru = N.ruido(5, 3, .6); col = N.mezcla(N.rango(ru, .35, .7, 0, .07), a, mezcla(a, (0, 0, 0), .4))
        sombra = o_(N, y_(N, N.rango(p[2], .200, .236, 0, 1), N.rango(p[2], .24, .245, 1, 0)), y_(N, N.rango(p[2], 1.672, 1.709, 0, 1), N.rango(p[2], 1.712, 1.715, 1, 0)))
        col = N.mezcla(N.mat('MULTIPLY', sombra, .3), col, mezcla(a, (0, 0, 0), .6))
        chorro = y_(N, N.rango(N.ruido(1, 3, .6, 0, N.coord((28, 28, 2.5))), .52, .72), N.rango(p[2], .08, .23, .1, 1), N.rango(p[2], .24, .26, 1, 0))
        col = N.mezcla(N.mat('MULTIPLY', chorro, .28), col, lin(0x9c998f))
        col = N.mezcla(N.mat('MINIMUM', l_chapa(N, p), 1), col, mezcla(a, (0, 0, 0), .62))
        labio = y_(N, N.rango(N.mat('ABSOLUTE', N.mat('SUBTRACT', p[0], CX)), .165, .170, 1, 0), o_(N, cerca_de(N, p[2], 1.654, .006), cerca_de(N, p[2], 1.686, .006)))
        col = N.mezcla(labio, col, (1, 1, 1))                  # labio de cada persiana de la rejilla, que toma luz
        return dict(color=col, rug=N.rango(ru, .3, .7, .32, .44))
    al_base = K.material('alu_chapa', chapa)
    al_marco = pintado(K, 'alu_marco', 0xdededc, .3, lineas=lambda N, p: N.rango(N.mat('ABSOLUTE', p[0]), .4965, .498, 0, 1))
    def l_hoja(N, p):
        x, z = p[0], p[2]; q = []
        for xc, sx in ((XM, 1), (M, -1)):
            for zc, sz in ((ZT1, 1), (ZG1, -1)):
                dx = N.mat('MULTIPLY', N.mat('SUBTRACT', x, xc), sx); dz = N.mat('MULTIPLY', N.mat('SUBTRACT', z, zc), sz)
                q.append(y_(N, cerca_de(N, N.mat('SUBTRACT', dx, dz), 0, .0028), N.rango(dx, PB, PB + .002, 1, 0), N.rango(dz, PB, PB + .002, 1, 0)))
        return o_(N, *q)
    al_hoja = pintado(K, 'alu_hoja', claro, .3, lineas=l_hoja)
    al_mont = pintado(K, 'alu_montante', 0xd9d9d6, .34, lineas=lambda N, p: entre(N, p[0], -.4775, -.4685, .0008))
    herraje = K.liso(0x3a3d41, rug=.45); gris = K.liso(0x9a9ea3, rug=.35, metal=.6)

    def tramo(perfil, mat, nom, x0=XM, x1=CX, uv=1.0, det=CM):
        """media pieza entre x0 y x1, reflejada respecto de x1: lo que tapa el montante no existe"""
        o = barrido(K, perfil, [lambda p: (x0, p[0], p[1]), lambda p: (x1, p[0], p[1])], mat, nom, inv=False, uv=uv, det=det, suave=40)
        K.P[o.name]['cop'].append(Matrix.Translation((2 * x1, 0, 0)) @ S); return o
    barrido(K, PIE[:8], [lambda p: (-M, p[0], p[1]), lambda p: (M, p[0], p[1])], al_marco, 'vierteaguas', uv=.8, suave=40)
    tramo(PIE[7:17], al_base, 'antepecho', uv=1.15)
    boton(K, (CX, -.051, .147), .790, .122, .009, al_base, 'panel', ch=.011, det=CM, uv=1.0)
    tramo(PIE[16:], al_marco, 'umbral')
    tramo(CAB[:8], al_marco, 'marco_sup')
    tramo(CAB[7:14], al_base, 'dintel')
    tramo(CAB[13:], al_marco, 'babeta', -M, 0)
    PT = [(GY, ZT0), (-.050, ZT0), (-.055, ZT0 + .005), (-.055, ZT1 - .012), (-.048, ZT1 - .006), (GY, ZT1)]
    tramo(PT, al_marco, 'travesano')

    # costados (cierran el módulo cuando queda en la punta de la tira)
    cara(K, [(M, y, z) for y, z in PIE + CAB], al_marco, (1, 0, 0), 'costado_d', uv=.3)
    izq = [(AF, .012), (-.064, .000), (-.080, .004), (-.080, .022), (-.076, .028), (-.069, .0315), (-.069, 1.718), (-.079, 1.722), (-.079, 1.736), (-.074, 1.742), (AF, 1.760)]
    cara(K, [(-M, y, z) for y, z in izq], al_marco, (-1, 0, 0), 'costado_i', uv=.3)
    o = cara(K, [(-M, y, z) for y, z in PT], al_marco, (-1, 0, 0), 'punta_trav', uv=.5, det=CERCA); o.data.transform(Matrix.Translation((2 * M, 0, 0))); o.data.flip_normals()

    # ================= MONTANTE (tapa ranurada) =================
    zs = lambda y: .046 + (y + .040) * .5                       # apoya sobre la pendiente del vierteaguas
    PMo = [(-M, -.069), (-.496, -.073), (-.479, -.073), (-.477, -.068), (-.469, -.068), (-.467, -.073), (-.451, -.073), (XM, -.069), (XM, GY)]
    barrido(K, PMo, [lambda p: (p[0], p[1], max(.028, min(zs(p[1]), .046))), lambda p: (p[0], p[1], 1.718)], al_mont, 'montante', inv=True, uv=1.0, det=CM, suave=40, comp=.5)

    # ================= HOJA PROYECTANTE (marco a inglete) =================
    a, b = XM, M
    PH = [(0, GY), (0, -.044), (.004, -.048), (PB - .008, -.048), (PB - .002, -.038), (PB, GY)]
    barrido(K, PH, [lambda p: (a + p[0], p[1], ZT1 + p[0]), lambda p: (a + p[0], p[1], ZG1 - p[0]), lambda p: (b - p[0], p[1], ZG1 - p[0]),
                    lambda p: (b - p[0], p[1], ZT1 + p[0]), lambda p: (a + p[0], p[1], ZT1 + p[0])], al_hoja, 'hoja', inv=True, uv=1.0, comp=.5)
    # manija en el travesaño bajo de la hoja
    xc = (a + b) / 2
    boton(K, (xc, -.048, ZT1 + .020), .046, .030, .008, herraje, 'base_manija')
    boton(K, (xc + .038, -.056, ZT1 + .020), .110, .017, .012, gris, 'manija')

    # tapas de desagüe del umbral
    for k, x in enumerate((CX - .27, CX + .27)):
        boton(K, (x, -.064, .268), .060, .016, .005, gris, 'desague%d' % k)

    # ================= VIDRIOS =================
    vid = K.lamina(vidrio_img(), rug=.07)
    uvc = lambda x, z: ((x - VX0) / (VX1 - VX0), (z - ZG0) / (ZG1 - ZG0))
    for nom, x0, x1, z0, z1 in (('vidrio_bajo', XM, M, ZG0, ZT0), ('vidrio_alto', XM + PB - .001, M - PB + .001, ZT1 + PB - .001, ZG1 - PB + .001)):
        q = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
        cara(K, [(x, GY, z) for x, z in q], vid, (0, -1, 0), nom, uv=1.18 if nom == 'vidrio_alto' else .7, det=TODOS, cartel=[uvc(x, z) for x, z in q])

    lejos = pintado(K, 'alu_lejos', 0xdcdcda, .34)
    def l_lejos(N, p):                                        # panel del antepecho y rejilla insinuados (las piezas lejanas están corridas en LEJOS)
        ax = N.mat('ABSOLUTE', N.mat('SUBTRACT', p[0], LEJOS.x + CX))
        return N.mat('MULTIPLY', o_(N, y_(N, N.rango(ax, .39, .40, 1, 0), o_(N, cerca_de(N, p[2], .090, .008), cerca_de(N, p[2], .206, .006))),
                                    y_(N, N.rango(ax, .165, .175, 1, 0), o_(N, cerca_de(N, p[2], 1.642, .008), cerca_de(N, p[2], 1.674, .008)))), .55)
    lejano(K, pintado(K, 'alu_lejos_chapa', 0xdcdcda, .34, lineas=l_lejos), lejos, lejos, lejos)

    K.ao = .07; K.fuerza_ao = .85
    K.vista('pie', (-1.15, -.85, .55), (-.30, 0, .17), 30)
    K.vista('cabeza', (-1.0, -.95, 1.35), (-.28, 0, 1.62), 30)
    K.vista('hoja', (.45, -1.15, .95), (-.02, 0, .82), 32)
    K.vista('frente', (0, -3.6, .88), (0, 0, .88), 30)

def lejano(K, al_base, al_marco, al_hoja, al_mont):
    """nivel de lejos dibujado a mano: comparte los vidrios y agrega planos"""
    def aparte(o, espejo=False):
        o.matrix_world = Matrix.Translation(LEJOS) @ o.matrix_world
        K.P[o.name]['cop'] = Lugares([Matrix.Translation(-LEJOS)] + ([S @ Matrix.Translation(-LEJOS)] if espejo else []))
    def tira(perfil, mat, nom, uv=.4):
        aparte(barrido(K, perfil, [lambda p: (-M, p[0], p[1]), lambda p: (M, p[0], p[1])], mat, nom, inv=False, uv=uv, det=LEJANO, suave=30))
    pie = [(-.064, .000), (-.080, .004), (-.040, .046)]
    tira(pie, al_marco, 'l_vierteaguas')
    tira([(-.040, .046), (-.051, .062), (-.051, .236), (-.051, .246)], al_base, 'l_antepecho')
    tira([(-.051, .246), (-.064, .251), (-.064, .292), (GY, .303)], al_marco, 'l_umbral')
    tira([(GY, ZT0), (-.055, ZT0), (-.055, ZT1), (GY, ZT1)], al_marco, 'l_trav')
    tira([(GY, 1.545), (-.064, 1.557), (-.064, 1.593)], al_marco, 'l_marco_sup')
    tira([(-.064, 1.593), (-.051, 1.605), (-.051, 1.718)], al_base, 'l_dintel')
    tira([(-.051, 1.718), (-.079, 1.722), (-.079, 1.740), (AF, 1.760)], al_marco, 'l_babeta')
    # montante: costado, frente y vuelta
    aparte(barrido(K, [(-M, -.036), (-M, -.073), (XM, -.073), (XM, GY)], [lambda p: (p[0], p[1], .036), lambda p: (p[0], p[1], 1.718)], al_mont, 'l_montante', inv=True, uv=.4, det=LEJANO, suave=30))
    # parantes y travesaños de la hoja
    for nom, x0, x1, z0, z1 in (('l_hoja_i', XM, XM + PB, ZT1, ZG1 - .003), ('l_hoja_d', M - PB, M, ZT1, ZG1 - .003), ('l_hoja_b', XM + PB, M - PB, ZT1, ZT1 + PB), ('l_hoja_a', XM + PB, M - PB, ZG1 - PB, ZG1 - .003)):
        aparte(cara(K, [(x0, -.046, z0), (x1, -.046, z0), (x1, -.046, z1), (x0, -.046, z1)], al_hoja, (0, -1, 0), nom, uv=.4, det=LEJANO))
    lado = [(AF, .012), (-.064, .000), (-.080, .004), (-.040, .046), (-.064, .292), (GY, .303), (GY, 1.545), (-.064, 1.593), (-.079, 1.740), (AF, 1.760)]
    aparte(cara(K, [(-M, y, z) for y, z in lado], al_marco, (-1, 0, 0), 'l_costado', uv=.3, det=LEJANO), True)

def boton(K, en, w, h, f, mat, nombre, ch=None, det=CERCA, uv=.9):
    """pieza chica apoyada en una cara que mira al frente: frente achaflanado y cuatro cantos (10 triángulos)"""
    x, y, z = en; a, b, c = w / 2, h / 2, ch or min(w * .22, h * .3, .004)
    V = [(x - a, y, z - b), (x + a, y, z - b), (x + a, y, z + b), (x - a, y, z + b), (x - a + c, y - f, z - b + c), (x + a - c, y - f, z - b + c), (x + a - c, y - f, z + b - c), (x - a + c, y - f, z + b - c)]
    F = [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return K.pieza(V, F, mat, uvs=[[(V[k][0], V[k][2] + V[k][1]) for k in fa] for fa in F], nombre=nombre, detalle=det, uv=uv, suave=30)
