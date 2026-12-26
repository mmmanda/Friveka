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
    """vidrio esmerilado: interior con fondo y laterales en sombra, dos estantes y vajilla con volumen, desenfocada"""
    e = 1000; W_, H_ = int(ancho * e), int(alto * e); T = (W_, H_)
    px = lambda x, z: (x * e, H_ - z * e)
    def grad(c0, c1):                                   # degradé vertical
        g = Image.linear_gradient('L').resize(T); return Image.composite(Image.new('RGB', T, c1), Image.new('RGB', T, c0), g)
    img = grad((190, 204, 206), (168, 183, 186))
    def mascara(forma):
        m = Image.new('L', T, 0); forma(ImageDraw.Draw(m)); return m
    def velar(m, c, fuerza, blur):
        img.paste(Image.new('RGB', T, c), (0, 0), m.filter(ImageFilter.GaussianBlur(blur * e)).point(lambda v: int(v * fuerza)))
    def poli(pts): return mascara(lambda d: d.polygon([px(*p) for p in pts], fill=255))
    def caja_(x0, z0, x1, z1, r=.003): return mascara(lambda d: d.rounded_rectangle((*px(x0, z1), *px(x1, z0)), r * e, fill=255))
    def elip(cx, cz, rx, rz): return mascara(lambda d: d.ellipse((*px(cx - rx, cz + rz), *px(cx + rx, cz - rz)), fill=255))
    velar(caja_(-.02, -.02, .022, alto + .02), (104, 124, 130), .55, .006)          # costados del mueble
    velar(caja_(ancho - .016, -.02, ancho + .02, alto + .02), (232, 238, 236), .5, .005)
    Z = (.040, .226, .412)
    for z in Z[1:]: velar(caja_(-.02, z - .065, ancho + .02, z - .016), (86, 104, 112), .50, .014)   # sombra bajo cada estante
    velar(caja_(-.02, alto - .035, ancho + .02, alto + .02), (86, 104, 112), .55, .016)
    for z in Z:                                          # estantes: tapa vista y canto blanco
        velar(caja_(-.02, z - .002, ancho + .02, z + .010), (226, 232, 230), .85, .001)
        velar(caja_(-.02, z - .015, ancho + .02, z - .002), (244, 244, 240), 1, .0005)
        velar(caja_(-.02, z - .019, ancho + .02, z - .015), (92, 110, 116), .75, .001)
    def volumen(m, c, alfa=1.0, brillo=.55):
        """pinta una forma como sólido de revolución: luz desde la izquierda, borde oscuro y reflejo fino"""
        x0, y0, x1, y1 = m.getbbox(); an = x1 - x0
        fila = Image.new('RGB', (an, 1))
        for i in range(an):
            t = (i + .5) / an; k = 1.12 - .46 * t ** 1.6 - (.14 if t < .06 else 0); h = max(0, 1 - abs(t - .27) / .11) * brillo
            fila.putpixel((i, 0), tuple(int(min(255, v * k) * (1 - h) + 255 * h) for v in c))
        cap = Image.new('RGB', T); cap.paste(fila.resize((an, y1 - y0)), (x0, y0))
        img.paste(cap, (0, 0), m.point(lambda v: int(v * alfa)))
    def apoyo(x, z, rx): velar(elip(x + .006, z + .002, rx * 1.15, .007), (70, 88, 96), .6, .004)
    # --- abajo: pila de platos y dos tazones ---
    z = Z[0] + .004
    apoyo(.102, z, .070)
    for i in range(6):
        zz = z + .0115 * i
        volumen(poli([(.052, zz), (.152, zz), (.176, zz + .0095), (.028, zz + .0095)]), (240, 240, 234), brillo=.2)
        velar(caja_(.040, zz - .001, .164, zz + .0012, .001), (110, 128, 134), .55, .0006)
    volumen(elip(.102, z + .069, .074, .0075), (250, 250, 246), brillo=.1)
    for x, c in ((.243, (190, 96, 62)), (.335, (222, 202, 158))):
        apoyo(x, z, .030)
        volumen(poli([(x - .018, z), (x + .018, z), (x + .019, z + .010), (x + .033, z + .024), (x + .041, z + .045), (x + .043, z + .068), (x - .043, z + .068), (x - .041, z + .045), (x - .033, z + .024), (x - .019, z + .010)]), c)
        velar(elip(x, z + .068, .043, .0085), (248, 238, 222), 1, .0006); velar(elip(x, z + .067, .036, .0055), tuple(int(v * .7) for v in c), .9, .001)
    # --- medio: tres vasos y dos frascos con tapa de madera ---
    z = Z[1] + .004
    for x in (.052, .108, .164):
        apoyo(x, z, .024); m = poli([(x - .018, z), (x + .018, z), (x + .025, z + .100), (x - .025, z + .100)])
        volumen(m, (128, 176, 194), .82, .8); velar(elip(x, z + .100, .025, .0055), (236, 248, 250), .95, .0006); velar(elip(x, z + .100, .019, .0033), (132, 164, 178), .9, .0006)
        velar(caja_(x - .017, z + .002, x + .017, z + .010), (84, 130, 150), .6, .001)
    for x, rx, h, c, cont in ((.262, .034, .112, (176, 196, 190), (96, 128, 78)), (.338, .030, .082, (190, 196, 182), (206, 156, 70))):
        apoyo(x, z, rx)
        volumen(caja_(x - rx, z, x + rx, z + h, .014), c, .9, .5); volumen(caja_(x - rx + .005, z + .005, x + rx - .005, z + h * .72, .009), cont, .95, .25)
        volumen(caja_(x - rx * .72, z + h - .002, x + rx * .72, z + h + .022, .004), (156, 112, 72), 1, .2)
    # --- arriba: dos copas y sopera ---
    z = Z[2] + .004
    for x in (.062, .134):
        apoyo(x, z, .022)
        volumen(elip(x, z + .004, .024, .0055), (146, 182, 196), .9)
        volumen(caja_(x - .0038, z + .004, x + .0038, z + .058, .002), (146, 182, 196), .9, .7)
        cup = [(x + .031 * cos(a), z + .100 + .045 * sin(a)) for a in (pi + pi * i / 16 for i in range(17))] + [(x + .026, z + .126), (x - .026, z + .126)]
        volumen(poli(cup), (156, 194, 208), .78, .9); velar(elip(x, z + .126, .026, .005), (240, 250, 252), .95, .0006); velar(elip(x, z + .126, .020, .0028), (150, 180, 192), .9, .0006)
    x = .272; apoyo(x, z, .062)
    volumen(poli([(x - .040, z), (x + .040, z), (x + .036, z + .012), (x + .066, z + .030), (x + .076, z + .058), (x - .076, z + .058), (x - .066, z + .030), (x - .036, z + .012)]), (238, 232, 216))
    for sx in (-1, 1): volumen(elip(x + sx * .080, z + .047, .011, .007), (224, 218, 204), brillo=.2)
    volumen(poli([(x + .074 * cos(a), z + .060 + .036 * sin(a)) for a in (pi * i / 20 for i in range(21))]), (244, 240, 226))
    velar(caja_(x - .075, z + .056, x + .075, z + .061, .001), (84, 116, 146), .9, .0005)
    volumen(elip(x, z + .104, .014, .011), (84, 116, 146))
    img = img.filter(ImageFilter.GaussianBlur(.0025 * e))                          # esmerilado
    img = Image.blend(img, Image.new('RGB', T, (206, 220, 221)), .11)              # velo lechoso
    br = Image.new('L', T, 0); d = ImageDraw.Draw(br)                              # reflejo diagonal
    for x0, an, v in ((.015, .080, 64), (.135, .022, 46)):
        d.polygon([(x0 * e, H_), ((x0 + an) * e, H_), ((x0 + an + .25) * e, 0), ((x0 + .25) * e, 0)], fill=v)
    img = Image.composite(Image.new('RGB', T, (246, 251, 251)), img, br.filter(ImageFilter.GaussianBlur(.010 * e)))
    som = Image.new('L', T, 0); d = ImageDraw.Draw(som); d.rectangle((0, 0, W_, H_), outline=255, width=int(.011 * e))   # sombra del junquillo
    d.rectangle((0, 0, W_, int(.016 * e)), fill=255)
    img = Image.composite(Image.new('RGB', T, (100, 116, 122)), img, som.filter(ImageFilter.GaussianBlur(.006 * e)).point(lambda v: int(v * .7)))
    n = Image.effect_noise((W_ // 4, H_ // 4), 20).resize(T).convert('RGB')        # grano del esmerilado
    return Image.blend(img, n, .035)

def modelo(K):
    K.jaula = .009                          # el nivel lejano hornea el marco (6,5 mm) sobre la puerta lisa
    def laca(N, k=1):                       # la misma laca satinada del bajo mesada (k: media sombra del rebaje)
        a = mezcla((0, 0, 0), lin(0xf5f3ef), k); m = N.ruido(3, 3, .55); col = N.mezcla(N.rango(m, .35, .7, 0, .025), a, mezcla(a, (0, 0, 0), .5))
        return dict(color=N.mezcla(N.mat('MULTIPLY', N.borde(.003), .3), col, (1, 1, 1)), rug=N.rango(m, .3, .7, .33, .42), tinte=1)
    mueble = K.material('laca', laca)
    rebaje = K.material('laca_rebaje', lambda N: laca(N, .945))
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
    def aros(lista, cx, nombre, uv, det, cerrar, mat=mueble):
        V, U = [], []
        for i, y, cum in lista:
            for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1)): V.append((sx * (w / 2 - i), y, sz * (h / 2 - i))); U.append((sx * (w / 2 - i + cum), sz * (h / 2 - i + cum)))
        m = len(lista) - 1; F = [(k * 4 + q, k * 4 + (q + 1) % 4, k * 4 + 4 + (q + 1) % 4, k * 4 + 4 + q) for k in range(m) for q in range(4)] + ([(m * 4, m * 4 + 1, m * 4 + 2, m * 4 + 3)] if cerrar else [])
        return K.pieza(V, F, mat, (cx, FR, zc), nombre=nombre, suave=50, uv=uv, detalle=det, uvs=[[U[v] for v in f] for f in F])
    canto = [(0, atras, .0175), (0, .0022, .0022), (.0022, 0, 0), (MARCO, 0, 0)]
    liso = [(.0008, atras, .0115), (.0008, .0065, 0)]
    cx = AP + LUZ
    # puertas ciegas (izquierda y derecha comparten textura): tablero de fondo + marco
    a = aros(liso, -cx, 'puerta', .7, 3, True, rebaje)        # tablero apenas en sombra: el rebaje se lee de lejos
    b = aros(canto + [(MARCO + .0045, .0065, 0)], -cx, 'puerta_marco', .72, 1, False)
    for o in (a, b): K.espejo(o)            # reflejada: la sombra de la manija queda del lado correcto
    # puerta del medio: marco con junquillo y vidrio esmerilado
    HUECO = MARCO + .0105
    aros(liso + [(HUECO, .0065, -HUECO)], 0, 'vitrina', .6, 3, False)
    aros(canto + [(MARCO + .0025, .0025, 0), (MARCO + .0085, .0022, 0), (HUECO, .0065, 0)], 0, 'vitrina_marco', .72, 1, False)
    gw, gh = w - 2 * HUECO, h - 2 * HUECO
    K.cartel(esmerilado(gw, gh), gw, gh, (0, FR + .0065, zc), rug=.66, uv=1.3, nombre='vidrio')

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
    perfil = K.caja((.68, .040, .004), (.34, -.070, -.0008), alu, r=.0016, nombre='regleta')       # una sola regleta de 1,36 m
    dif = K.caja((.665, .022, .004), (.3325, -.070, -.0024), difusor, r=0, nombre='difusor')
    tapa = K.caja((.020, .044, .0045), (.687, -.070, -.001), K.plastico(0x9a9da1, tinte=0), r=.0018, nombre='tapa_regleta')
    uj = K.caja((.0022, FONDO - CARC - .006, .002), (X - .019, (CARC + FONDO) / 2, 0), junta, r=0, nombre='union_piso')
    ut = K.caja((.0022, FONDO - CARC - .006, .002), (X - .019, (CARC + FONDO) / 2, H), junta, r=0, nombre='union_techo')
    tt = [K.cil(.0065, .002, (X - .001, y, z), K.plastico(0xf1efea, tinte=1), eje='X', seg=10, b=.0008, nombre='tapatornillo') for y in (-.085, .130) for z in (.040, H - .040)]
    for o in [perfil, dif, tapa, uj, ut] + tt: K.espejo(o)
    K.solo_relieve(perfil, dif, tapa, uj, ut, *tt)

    K.vista('costado', (3.6, -2.0, 1.7), (.6, 0, .35), 22)
    K.vista('vitrina', (.45, -.95, .50), (.05, -.14, .30), 38)
    K.vista('abajo', (-.9, -.85, -.55), (0, 0, .12), 42)
    K.vista('manijas', (.62, -.62, .20), (.24, -.15, .14), 36)
