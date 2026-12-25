# Heladera de departamento con freezer arriba: gabinete blanco, dos puertas de frente curvo con burlete,
# manijas de aluminio arqueadas, bisagras, zócalo con rejilla y patas regulables, imanes y una lista de compras.
from kit import *
from PIL import Image, ImageDraw, ImageFont

XW, XC, YB = .400, .376, -.292        # medio ancho, fin de la curva del frente, dorso de las puertas
YE, COMBA, RL = -.3195, .0185, .024   # frente en los costados, comba central, radio lateral

def yf(x):
    """y del frente de la puerta en x"""
    return YE - COMBA * (1 - min(1, abs(x) / XC) ** 2)

def fuente(n, p='Bold'): return ImageFont.truetype(f'/usr/share/fonts/truetype/dejavu/DejaVuSans{"-" + p if p else ""}.ttf', n)

def nota():
    im = Image.new('RGB', (340, 420), (255, 236, 130)); d = ImageDraw.Draw(im); tinta = (28, 44, 96)
    d.rectangle([0, 0, 340, 8], fill=(232, 208, 96))
    d.text((170, 96), 'COMPRAS', font=fuente(54), fill=tinta, anchor='mm')
    d.line([(34, 134), (306, 130)], fill=(200, 60, 50), width=8)
    for i, t in enumerate(('leche', 'yerba', 'huevos', 'pan')):
        y = 184 + i * 62
        d.text((76, y), t, font=fuente(52), fill=tinta, anchor='lm'); d.ellipse([34, y - 11, 56, y + 11], fill=tinta)
    return im

def foto():
    W, H = 320, 230; im = Image.new('RGB', (W, H), (250, 250, 246)); d = ImageDraw.Draw(im)
    for y in range(14, 168): t = (y - 14) / 154; d.line([(14, y), (W - 15, y)], fill=(int(80 + 140 * t), int(160 + 70 * t), 232))
    d.ellipse([228, 34, 274, 80], fill=(255, 214, 70))
    d.polygon([(14, 150), (90, 62), (140, 116), (196, 74), (W - 15, 150), (W - 15, 168), (14, 168)], fill=(92, 104, 148))
    d.polygon([(70, 85), (90, 62), (112, 86), (96, 80), (86, 90)], fill=(244, 248, 252))
    d.rectangle([14, 140, W - 15, 168], fill=(52, 122, 74))
    d.text((W / 2, 199), 'BARILOCHE', font=fuente(36), fill=(40, 50, 66), anchor='mm')
    return im

def pizza():
    im = Image.new('RGB', (260, 200), (196, 46, 40)); d = ImageDraw.Draw(im)
    d.rectangle([8, 8, 251, 191], outline=(255, 244, 214), width=6)
    d.text((130, 62), 'PIZZAS', font=fuente(56), fill=(255, 255, 255), anchor='mm')
    d.text((130, 116), 'Don Tito', font=fuente(40), fill=(255, 214, 80), anchor='mm')
    d.text((130, 164), 'al molde', font=fuente(30, ''), fill=(255, 244, 214), anchor='mm')
    return im

def limon():
    im = Image.new('RGB', (160, 160), (250, 208, 40)); d = ImageDraw.Draw(im)
    d.ellipse([10, 10, 150, 150], fill=(255, 240, 160))
    for k in range(8):
        a = k * 45; d.pieslice([22, 22, 138, 138], a + 5, a + 40, fill=(246, 196, 24))
    d.ellipse([68, 68, 92, 92], fill=(255, 244, 190))
    return im

def marca():
    im = Image.new('RGB', (384, 80), (240, 239, 234)); d = ImageDraw.Draw(im)
    d.text((192, 42), 'NEVASUR', font=fuente(58), fill=(96, 104, 116), anchor='mm')
    return im

def dorso():
    # tapa del compresor y chapa de datos del dorso
    im = Image.new('RGB', (360, 150), (44, 46, 50)); d = ImageDraw.Draw(im)
    for x in range(30, 200, 24): d.rounded_rectangle([x, 28, x + 9, 122], 4, fill=(12, 13, 15))
    d.rectangle([232, 30, 336, 112], fill=(226, 224, 214))
    d.text((284, 71), '220V', font=fuente(28), fill=(30, 32, 36), anchor='mm')
    return im

def rejilla():
    im = Image.new('RGB', (512, 40), (58, 61, 66)); d = ImageDraw.Draw(im)
    for x in range(22, 470, 78):
        for y in (8, 24): d.rounded_rectangle([x, y, x + 62, y + 8], 4, fill=(8, 9, 10))
    return im

def modelo(K):
    # esmalte blanco parejo: sin manchas de ruido (a esta densidad se leerían como suciedad), apenas un reflejo en los cantos
    blanco = K.material('esmalte', lambda N: dict(color=N.mezcla(N.mat('MULTIPLY', N.borde(.004), .25), lin(0xeeede9), (1, 1, 1)), rug=.27))
    burlete = K.plastico(0x80858b, brillo=.6)
    gris = K.plastico(0x9ea3a9, brillo=.45)
    negro = K.plastico(0x2a2c30, brillo=.5)
    alu = K.metal('acero', eje='Z', brillo=.27)
    K.fuerza_ao = .7; K.ao = .12

    # ---------- gabinete: cantos verticales y superiores redondeados ----------
    K.caja((.796, .642, 1.657), (0, .039, .028), blanco, r=.014, n=2, base=True, nombre='gabinete', uv=.55, suave=50)

    # ---------- puertas: planta curva barrida en Z con canto redondeado arriba y abajo ----------
    def planta(ins):
        xl, xc = XW - ins, XC
        P = [(-xl, YB)]
        ys = yf(XC) + RL * .9
        for i in range(4):                     # esquina izquierda (curva cuadrática)
            t = i / 3; a, b, c = Vector((-xl, ys)), Vector((-xl, yf(XC) + ins)), Vector((-xc + ins * .4, yf(XC) + ins))
            q = a.lerp(b, t).lerp(b.lerp(c, t), t); P.append((q.x, q.y))
        for x in (-.30, -.20, -.10, 0, .10, .20, .30): P.append((x, yf(x) + ins))
        P += [(-x, y) for x, y in P[4:0:-1]] + [(xl, YB)]
        return P
    def puerta(z0, z1, nombre):
        r = .009
        anillos = [(z0, r), (z0 + r * .3, r * .3), (z0 + r, 0), (z1 - r, 0), (z1 - r * .3, r * .3), (z1, r)]
        A = [[(x, y, z) for x, y in planta(i)] for z, i in anillos]; n = len(A[0]); V = [p for a in A for p in a]; F = []
        for j in range(len(A) - 1):
            for i in range(n - 1): F.append((j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i))
        F.append(tuple(range(n))[::-1]); F.append(tuple((len(A) - 1) * n + i for i in range(n)))
        return K.pieza(V, F, blanco, nombre=nombre, suave=55, uv=1.0)
    ZF0, ZF1, ZZ0, ZZ1 = .085, 1.190, 1.208, 1.682
    puerta(ZF0, ZF1, 'puerta'); puerta(ZZ0, ZZ1, 'freezer')
    for z0, z1 in ((ZF0, ZF1), (ZZ0, ZZ1)):
        K.caja((.772, .018, z1 - z0 - .016), (0, -.287, (z0 + z1) / 2), burlete, r=0, nombre='burlete', detalle=1, uv=.35)

    # ---------- manijas arqueadas de aluminio (del lado opuesto a las bisagras) ----------
    XM = -.315
    ys, yt = yf(XM), -.3495
    seccion = [(.0145 * cos(2 * pi * i / 6), .0110 * sin(2 * pi * i / 6)) for i in range(6)]
    for z0, z1 in ((.800, 1.160), (1.238, 1.510)):
        camino = curvar([(XM, ys + .004, z0), (XM, yt, z0 + .022), (XM, yt, z1 - .022), (XM, ys + .004, z1)], .03, 2)
        K.cano(camino, .012, alu, perfil=seccion, tapas=False, arriba=(1, 0, 0), nombre='manija', uv=1.0, suave=60)
        for z in (z0, z1):
            K.caja((.036, .006, .040), (XM, ys - .001, z), gris, r=.0025, n=1, nombre='base_manija', detalle=0, uv=.8)

    # ---------- bisagras ----------
    tapa = K.extruir(rrect(.085, .075, (.012, .012, .028, .028), 3), .017, (.338, -.292, 1.683), gris, r=.004, n=1, nombre='bisagra_sup', detalle=1, uv=.8)
    K.cil(.011, .022, (.362, -.310, 1.188), gris, seg=10, nombre='perno', detalle=0, uv=.8)
    K.caja((.070, .034, .012), (.350, -.296, 1.199), gris, r=.003, n=1, nombre='bisagra_media', detalle=1, uv=.8)
    K.caja((.060, .040, .013), (.350, -.299, .0775), gris, r=.003, n=1, nombre='bisagra_inf', detalle=0, uv=.6)

    # ---------- zócalo con rejilla y patas regulables ----------
    K.caja((.700, .012, .050), (0, -.284, .049), negro, r=0, nombre='zocalo', detalle=3, uv=.5)
    K.cartel(rejilla(), .66, .040, (0, -.2912, .049), nombre='rejilla', detalle=3, uv=1.6, rug=.6)
    pata = K.torno([(.025, 0), (.025, .007), (.013, .030)], (-.345, -.262, 0), negro, seg=8, nombre='pata', detalle=1, uv=.6, suave=50)
    K.copias(pata, [(.69, 0, 0), (0, .575, 0), (.69, .575, 0)])

    K.cartel(dorso(), .66, .27, (0, .3606, .205), rot=(0, 0, 180), nombre='dorso', detalle=1, uv=.9, rug=.6)

    # ---------- imanes, foto y nota: láminas que copian la curva de la puerta ----------
    def pegado(img, cx, cz, w, h, giro, sep, nu, nombre, uv, det=1, canto=None):
        c, s = cos(radians(giro)), sin(radians(giro))
        def p(u, v, d):
            a, b = (u - .5) * w, (v - .5) * h; x = cx + a * c - b * s
            return (x, yf(x) - d, cz + a * s + b * c)
        V = [p(i / nu, j, sep) for j in (0, 1) for i in range(nu + 1)]; F, U, C = [], [], []
        for i in range(nu):
            F.append((i, i + 1, nu + 2 + i, nu + 1 + i)); q = [(i / nu, 0), ((i + 1) / nu, 0), ((i + 1) / nu, 1), (i / nu, 1)]
            C.append(q); U.append([(a * w, b * h) for a, b in q])
        K.pieza(V, F, K.lamina(img, rug=.55), nombre=nombre, uvs=U, cartel=C, uv=uv, detalle=det, suave=60)
        if canto:                            # espesor del imán: solo se ve de cerca
            borde = [p(i / nu, 0, sep) for i in range(nu + 1)] + [p(i / nu, 1, sep) for i in range(nu, -1, -1)]
            fondo = [p(i / nu, 0, 0) for i in range(nu + 1)] + [p(i / nu, 1, 0) for i in range(nu, -1, -1)]
            n = len(borde)
            K.pieza(fondo + borde, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], canto, nombre=nombre + '_c', detalle=0, uv=.4, suave=30)

    pegado(nota(), .095, .965, .165, .205, -4, .0022, 3, 'nota', 4.6, det=3)
    pegado(foto(), -.130, 1.040, .135, .097, 5, .0065, 3, 'foto', 3.6, det=3, canto=K.liso(0xe6e4de, .5))
    pegado(pizza(), .235, 1.420, .120, .092, 7, .0065, 2, 'pizza', 3.4, det=3, canto=K.liso(0x8c1f1c, .5))
    pegado(marca(), 0, 1.610, .150, .031, 0, .0015, 4, 'marca', 3.2, det=3)

    def redondo(x, z, r, h, color, nombre, img=None):
        # canto (solo cerca y medio) + cara plana que queda en todos los niveles: de lejos tapa la sombra horneada
        y = yf(x) - .0022; n = 10
        aro = [(cos(2 * pi * i / n), sin(2 * pi * i / n)) for i in range(n)]
        V = [(x + r * a, y + .002, z + r * b) for a, b in aro] + [(x + r * a, y + .002 - h, z + r * b) for a, b in aro]
        K.pieza(V, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], K.pintura(color, brillo=.25), nombre=nombre, detalle=1, uv=1.0, suave=40)
        if img is None: img = Image.new('RGB', (16, 16), ((color >> 16) & 255, (color >> 8) & 255, color & 255))
        q = [(.5 + .5 * a, .5 + .5 * b) for a, b in aro]
        K.pieza(V[n:], [tuple(range(n))], K.lamina(img, rug=.3), nombre=nombre + '_cara', uvs=[[(a * 2 * r, b * 2 * r) for a, b in q]], cartel=[q], uv=3.2, detalle=3)
    redondo(.103, 1.062, .022, .014, 0xc8342c, 'iman_nota')
    redondo(-.155, .885, .033, .011, 0xf2c11d, 'iman_limon', limon())
    redondo(-.045, .895, .019, .012, 0x2f7fb8, 'iman_azul')
    redondo(.205, 1.300, .020, .012, 0x3f8a4a, 'iman_verde')

    K.vista('notas', (-.25, -1.35, 1.22), (.03, -.33, 1.10), 34)
    K.vista('manija', (-1.05, -1.0, 1.45), (-.30, -.33, 1.17), 30)
    K.vista('perfil', (-3.0, -.9, 1.0), (0, 0, .95), 34)
    K.vista('zocalo', (.75, -1.25, .42), (.05, -.3, .12), 34)
