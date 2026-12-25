# Alacena de pared de 1,60 m, compañera del bajo mesada: laca con tinte, tres puertas enmarcadas (la del medio
# con vidrio esmerilado y vajilla apenas adivinada detrás), barrales de acero abajo y regleta de luz bajo el mueble.
from kit import *
from PIL import Image, ImageDraw, ImageFilter

W, H = 1.60, .70
FR, CARC, FONDO = -.1459, -.127, .175          # cara de las puertas, frente del cuerpo, pared
LUZ = .003; AP = (W - 2 * LUZ) / 3             # junta entre puertas y ancho de cada una
Z0, Z1 = 0, H
MARCO = .058

def esmerilado(ancho, alto):
    """vidrio esmerilado: dos estantes y la vajilla desenfocada detrás"""
    e = 900; W_, H_ = int(ancho * e), int(alto * e)
    img = Image.new('RGB', (W_, H_)); d = ImageDraw.Draw(img)
    for y in range(H_): t = y / H_; d.line([(0, y), (W_, y)], fill=(int(206 - 24 * t), int(219 - 22 * t), int(220 - 20 * t)))
    atras = Image.new('RGBA', (W_, H_)); d = ImageDraw.Draw(atras)
    def R(x0, y0, x1, y1, c, r=.006): d.rounded_rectangle((x0 * e, H_ - y1 * e, x1 * e, H_ - y0 * e), r * e, fill=c)
    for z in (.028, .218, .408):                                   # estantes
        R(-.02, z - .018, ancho + .02, z, (112, 132, 136, 230), .002)
    def E(cx, z, rx, rz, c): d.ellipse(((cx - rx) * e, H_ - (z + rz) * e, (cx + rx) * e, H_ - (z - rz) * e), fill=c)
    def P_(pts, c): d.polygon([(x * e, H_ - z * e) for x, z in pts], fill=c)
    for i in range(5): E(.108, .037 + .0125 * i, .078, .009, (150, 166, 170, 235)); E(.108, .040 + .0125 * i, .076, .0075, (246, 247, 242, 240))   # pila de platos
    for x, z, c in ((.262, .028, (194, 110, 78, 240)), (.340, .028, (214, 196, 160, 240))):   # tazones
        d.pieslice(((x - .037) * e, H_ - (z + .098) * e, (x + .037) * e, H_ - (z + .006) * e), 0, 180, fill=c)
        R(x - .018, z, x + .018, z + .012, c, .003); E(x, z + .052, .037, .007, (240, 224, 206, 240))
    for x in (.050, .110, .170):                                   # vasos
        P_([(x - .019, .218), (x + .019, .218), (x + .026, .322), (x - .026, .322)], (126, 168, 182, 200)); E(x, .322, .026, .006, (232, 244, 246, 230))
    R(.237, .218, .305, .340, (110, 140, 94, 225), .020); R(.249, .336, .293, .364, (96, 92, 82, 235))     # frascos
    R(.318, .218, .378, .305, (208, 164, 88, 225), .018); R(.328, .302, .368, .326, (96, 92, 82, 235))
    for x in (.065, .140):                                         # copas
        d.pieslice(((x - .030) * e, H_ - (.530) * e, (x + .030) * e, H_ - (.450) * e), 0, 180, fill=(142, 176, 188, 210)); P_([(x - .030, .490), (x + .030, .490), (x + .024, .528), (x - .024, .528)], (156, 188, 198, 190))
        R(x - .004, .410, x + .004, .455, (132, 164, 176, 210), .002); E(x, .412, .023, .005, (132, 164, 176, 220))
    E(.290, .450, .068, .042, (236, 232, 222, 235)); P_([(.215, .450), (.365, .450), (.340, .410), (.240, .410)], (236, 232, 222, 235)); E(.290, .496, .013, .010, (176, 172, 162, 235))   # sopera
    img.paste(atras, (0, 0), atras.filter(ImageFilter.GaussianBlur(.0075 * e)))
    img = img.filter(ImageFilter.GaussianBlur(.002 * e))
    img = Image.blend(img, Image.new('RGB', (W_, H_), (212, 224, 224)), .16)      # velo lechoso
    br = Image.new('L', (W_, H_), 0); d = ImageDraw.Draw(br)       # reflejo diagonal
    for x0, an, v in ((.02, .085, 80), (.145, .025, 55)):
        d.polygon([(x0 * e, H_), ((x0 + an) * e, H_), ((x0 + an + .25) * e, 0), ((x0 + .25) * e, 0)], fill=v)
    img = Image.composite(Image.new('RGB', (W_, H_), (248, 252, 252)), img, br.filter(ImageFilter.GaussianBlur(.012 * e)))
    som = Image.new('L', (W_, H_), 0); d = ImageDraw.Draw(som); d.rectangle((0, 0, W_, H_), outline=255, width=int(.012 * e))   # sombra del junquillo
    img = Image.composite(Image.new('RGB', (W_, H_), (118, 134, 138)), img, som.filter(ImageFilter.GaussianBlur(.006 * e)).point(lambda v: int(v * .7)))
    n = Image.effect_noise((W_ // 3, H_ // 3), 24).resize((W_, H_)).convert('RGB')   # grano del esmerilado
    return Image.blend(img, n, .045)

def modelo(K):
    K.jaula = .009                          # el nivel lejano hornea el marco (6,5 mm) sobre la puerta lisa
    def laca(N):                            # la misma laca satinada del bajo mesada
        a = lin(0xf5f3ef); m = N.ruido(3, 3, .55); col = N.mezcla(N.rango(m, .35, .7, 0, .05), a, mezcla(a, (0, 0, 0), .5))
        return dict(color=N.mezcla(N.mat('MULTIPLY', N.borde(.003), .3), col, (1, 1, 1)), rug=N.rango(m, .3, .7, .33, .42), tinte=1)
    mueble = K.material('laca', laca)
    oscuro = K.liso(0x222326, .9, tinte=1)
    junta = K.liso(0x8c8b88, .7, tinte=1)
    inox = K.liso(0xdcdee0, .34, metal=.75)
    alu = K.liso(0xc9ccd0, .38, metal=.7)
    difusor = K.liso(0xfdf8ea, .3, luz=.18)
    P = K.P

    # ---------- cuerpo: dos mitades espejadas (piso, costado y techo) con los cantos redondeados ----------
    def tira(perfil, nombre, uv, suave=50):
        V = [(x, y, z) for y in (CARC - .0012, FONDO) for x, z in perfil]; m = len(perfil); U, L = [], [0]      # solapa 1 mm con las puertas: sin rendija chispeante
        for a, b in zip(perfil, perfil[1:]): L.append(L[-1] + hypot(b[0] - a[0], b[1] - a[1]))
        F = [(i, i + 1, m + i + 1, m + i) for i in range(m - 1)]
        U = [[(0, L[i]), (0, L[i + 1]), (FONDO - CARC, L[i + 1]), (FONDO - CARC, L[i])] for i in range(m - 1)]
        o = K.pieza(V, F, mueble, nombre=nombre, uv=uv, suave=suave, uvs=U); return K.espejo(o)
    c = .0025; X = W / 2
    # (orden del perfil: las normales miran hacia afuera)
    tira([(X - c, 0), (0, 0)], 'piso', .85)
    tira([(X, H - c), (X, c), (X - c, 0)], 'lateral', .95)
    tira([(0, H), (X - c, H), (X, H - c)], 'techo', .4)
    K.pieza([(-X + .004, CARC + .004, .004), (X - .004, CARC + .004, .004), (X - .004, CARC + .004, H - .004), (-X + .004, CARC + .004, H - .004)], [(0, 1, 2, 3)], oscuro, nombre='sombra', uv=.06)

    # ---------- puertas: marco y panel rebajado, como los frentes del bajo mesada ----------
    w, h = AP, Z1 - Z0; zc = (Z0 + Z1) / 2; atras = CARC - FR
    def aros(lista, cx, nombre, uv, det, cerrar):
        V, U = [], []
        for i, y, cum in lista:
            for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1)): V.append((sx * (w / 2 - i), y, sz * (h / 2 - i))); U.append((sx * (w / 2 - i + cum), sz * (h / 2 - i + cum)))
        m = len(lista) - 1; F = [(k * 4 + q, k * 4 + (q + 1) % 4, k * 4 + 4 + (q + 1) % 4, k * 4 + 4 + q) for k in range(m) for q in range(4)] + ([(m * 4, m * 4 + 1, m * 4 + 2, m * 4 + 3)] if cerrar else [])
        return K.pieza(V, F, mueble, (cx, FR, zc), nombre=nombre, suave=50, uv=uv, detalle=det, uvs=[[U[v] for v in f] for f in F])
    canto = [(0, atras, .0175), (0, .0022, .0022), (.0022, 0, 0), (MARCO, 0, 0)]
    liso = [(.0008, atras, .0115), (.0008, .0065, 0)]
    cx = AP + LUZ
    # puertas ciegas (izquierda y derecha comparten textura): tablero de fondo + marco
    a = aros(liso, -cx, 'puerta', .7, 3, True)
    b = aros(canto + [(MARCO + .0045, .0065, 0)], -cx, 'puerta_marco', .72, 1, False)
    for o in (a, b): K.espejo(o)            # reflejada: la sombra de la manija queda del lado correcto
    # puerta del medio: marco con junquillo y vidrio esmerilado
    HUECO = MARCO + .0105
    aros(liso + [(HUECO, .0065, -HUECO)], 0, 'vitrina', .6, 3, False)
    aros(canto + [(MARCO + .0025, .0025, 0), (MARCO + .0085, .0022, 0), (HUECO, .0065, 0)], 0, 'vitrina_marco', .72, 1, False)
    gw, gh = w - 2 * HUECO, h - 2 * HUECO
    K.cartel(esmerilado(gw, gh), gw, gh, (0, FR + .0065, zc), rug=.33, uv=1.05, nombre='vidrio')

    # ---------- barrales de acero verticales, abajo (misma manija que el bajo mesada) ----------
    yb, L, r = FR - .0235, .168, .0056; z0 = Z0 + .046; hz = z0 + L / 2
    hx = -cx + w / 2 - .029
    otros = [(cx, 0, 0), (2 * cx + (-w + .058), 0, 0)]      # medio: a la derecha; derecha: a la izquierda (hace par)
    barra = K.cil(r, L, (hx, yb, z0), inox, seg=10, b=.0012, nombre='barral', uv=1.3, detalle=1)
    alma = K.pieza([(hx - r + .0003, yb, z0 + .002), (hx + r - .0003, yb, z0 + .002), (hx + r - .0003, yb, z0 + L - .002), (hx - r + .0003, yb, z0 + L - .002)], [(0, 1, 2, 3)], inox, nombre='barral_lejos', uv=.8)
    K.copias(barra, otros); K.copias(alma, otros)
    for dz, nom in ((.020, 'pata_b'), (L - .020, 'pata_a')):
        p = K.cano([(hx, yb, z0 + dz), (hx, FR + .0004, z0 + dz)], .0042, inox, seg=6, tapas=False, nombre=nom, detalle=0, uv=.8)
        K.copias(p, otros)
        ros = K.cil(.0068, .002, (hx, FR + .0002, z0 + dz), inox, eje='Y', rot=(90, 0, 0), seg=8, b=0, nombre='roseta_' + nom, detalle=0, uv=.8)
        K.copias(ros, otros)

    # ---------- debajo: regleta de luz de aluminio, unión del piso con los costados y tapitas ----------
    perfil = K.caja((.62, .040, .004), (.37, -.070, -.0008), alu, r=.0016, nombre='regleta')
    dif = K.caja((.585, .022, .004), (.37, -.070, -.0024), difusor, r=.0016, nombre='difusor')
    tapa = K.caja((.018, .044, .0045), (.687, -.070, -.001), K.plastico(0x9a9da1, tinte=0), r=.0018, nombre='tapa_regleta')
    uj = K.caja((.0022, FONDO - CARC - .006, .002), (X - .019, (CARC + FONDO) / 2, 0), junta, r=0, nombre='union_piso')
    ut = K.caja((.0022, FONDO - CARC - .006, .002), (X - .019, (CARC + FONDO) / 2, H), junta, r=0, nombre='union_techo')
    tt = [K.cil(.0065, .002, (X - .001, y, z), K.plastico(0xf1efea, tinte=1), eje='X', seg=10, b=.0008, nombre='tapatornillo') for y in (-.085, .130) for z in (.040, H - .040)]
    for o in [perfil, dif, tapa, uj, ut] + tt: K.espejo(o)
    K.solo_relieve(perfil, dif, tapa, uj, ut, *tt)

    K.vista('costado', (3.6, -2.0, 1.7), (.6, 0, .35), 22)
    K.vista('vitrina', (.45, -.95, .50), (.05, -.14, .30), 38)
    K.vista('abajo', (-.9, -.85, -.55), (0, 0, .12), 42)
    K.vista('manijas', (.62, -.62, .20), (.24, -.15, .14), 36)
