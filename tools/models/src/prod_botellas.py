# Fila de botellas para góndola o heladera: gaseosa cola 2,25 L, agua mineral 2 L, jugo de naranja 1 L y aceite de girasol 1,5 L.
# Cada producto tiene una botella de frente (muy cuidada) y una de fondo (simple), repetidas con copias. La piel entera
# (líquido, tapa, etiqueta, nervaduras) se dibuja con PIL en coordenadas reales: ángulo alrededor de la botella y altura.
from kit import *
from PIL import Image, ImageDraw, ImageFont, ImageFilter
PX = 3600 # píxeles por metro del dibujo
AUX = .036 # franja de arriba del dibujo: tapa vista desde arriba
D_ = '/usr/share/fonts/'; INTER = D_ + 'opentype/inter/Inter-%s.otf'
def fuente(n, mm): return ImageFont.truetype(INTER % n, max(6, int(mm * PX / 1000)))

class Piel:
    """dibujo desplegado de una botella: x = ángulo (0 = frente) en mm de contorno, z = altura en mm"""
    def __init__(s, R, H, color):
        s.R, s.H = R, H; s.W = int(2 * pi * R * PX); s.T = int((H + AUX) * PX); s.c = Image.new('RGB', (s.W, s.T), color); s.rug = Image.new('L', s.c.size, 40); s.alt = Image.new('L', s.c.size, 128)
        z = H + AUX - (np.arange(s.T) + .5) / PX; a = ((np.arange(s.W) + .5) / s.W - .5) * 360; s.A, s.Z = np.meshgrid(a, z)
    def p(s, x, z): return (s.W / 2 + x * PX / 1000, s.T - z * PX / 1000)
    def caja(s, x0, z0, x1, z1): a, b = s.p(x0, z1), s.p(x1, z0); return [a[0], a[1], b[0] - 1, b[1] - 1]
    def d(s): return ImageDraw.Draw(s.c)
    def sombrear(s, f, col):
        """mezcla un color con máscara f (numpy 0..1)"""
        a = np.asarray(s.c, 'f4'); f = np.clip(f, 0, 1)[..., None]; s.c = Image.fromarray((a * (1 - f) + np.array(col, 'f4') * f + .5).clip(0, 255).astype('u1'))
    def banda(s, im, z0, z1, **k):
        m = Image.new('L', s.c.size, 0); ImageDraw.Draw(m).rectangle([0, s.p(0, z1)[1], s.W, s.p(0, z0)[1]], fill=255); return m
    def relieve(s, f): a = np.asarray(s.alt, 'f4') + f; s.alt = Image.fromarray(a.clip(0, 255).astype('u1'))
    def rugosa(s, z0, z1, v): ImageDraw.Draw(s.rug).rectangle([0, s.p(0, z1)[1], s.W, s.p(0, z0)[1]], fill=int(v * 255))
    def etiqueta(s, img, z0, z1, rep=2):
        """pega la etiqueta envolvente; img cubre 1/rep del contorno y se repite"""
        y0, y1 = int(s.p(0, z1)[1]), int(s.p(0, z0)[1]); w = s.W // rep + 1; e = img.convert('RGB').resize((w, y1 - y0), Image.LANCZOS)
        for i in range(-1, rep + 1): s.c.paste(e, (s.W // 2 - w // 2 + i * (s.W // rep), y0))
        s.rugosa(z0, z1, .42); q = np.where((s.Z * 1000 > z0) & (s.Z * 1000 < z1), 26, 0); s.relieve(q)
        for z, k in ((z0, -1), (z1, 1)): s.sombrear(np.clip(1 - np.abs(s.Z * 1000 - z - k * .9) / 1.3, 0, 1) * .4, (0, 0, 0))
    def tapa(s, z0, col, r, col2=None):
        """tapa a rosca estriada, aro de seguridad y vista desde arriba"""
        z = s.Z * 1000; H = s.H * 1000; c = np.array(col, 'f4'); osc = tuple(c * .55); cla = tuple(c + (255 - c) * .45); m = (z >= z0); s.sombrear(m * 1., col); s.rugosa(z0, H + 99, .4)
        est = .5 + .5 * np.cos(np.radians(s.A) * 30); zona = (z > z0 + 4) & (z < H - 3); s.sombrear(zona * (1 - est) * .42, osc); s.relieve(zona * est * 34)
        s.sombrear(np.clip(1 - np.abs(z - z0 - 3.1) / .7, 0, 1) * .75, tuple(c * .3)); s.sombrear(np.clip(1 - np.abs(z - H + 2) / 1.6, 0, 1) * .5, cla)
        s.sombrear(np.clip(1 - np.abs(z - z0 + .6) / 1.4, 0, 1) * .55, (0, 0, 0))
        cx, cy = s.p(0, H + AUX * 500); q = AUX * 480 * PX / 1000; d = s.d(); d.ellipse([cx - q * .97, cy - q * .97, cx + q * .97, cy + q * .97], outline=tuple(int(v) for v in cla), width=9); q2 = q * .74; d.ellipse([cx - q2, cy - q2, cx + q2, cy + q2], outline=tuple(int(v) for v in osc), width=6)
        if col2: q2 = q * .5; d.ellipse([cx - q2, cy - q2, cx + q2, cy + q2], fill=col2)
    def material(s, K, nom):
        r = os.path.join(K.out, nom); s.c.save(r + '_c.png'); Image.merge('RGB', (s.rug, s.alt.filter(ImageFilter.GaussianBlur(1.6)), s.rug)).save(r + '_d.png'); a = bpy.data.images.load(r + '_c.png'); b = bpy.data.images.load(r + '_d.png'); b.colorspace_settings.name = 'Non-Color'
        def f(N): q = N.xyz(N.imagen(b, N.uv(), 'EXTEND')[0]); return dict(color=N.imagen(a, N.uv(), 'EXTEND')[0], rug=q[0], relieve=q[1], prof=.0042)
        return K.material(nom, f)

def centrado(d, x, y, t, f, fill, **k): d.text((x, y), t, font=f, fill=fill, anchor='mm', **k)
def lienzo(w, h, c): i = Image.new('RGB', (int(w * PX / 1000), int(h * PX / 1000)), c); return i, ImageDraw.Draw(i), PX / 1000
def arco(d, x, y, t, f, fill, R, paso=1.0):
    """texto en arco (sonrisa hacia arriba): letras rotadas pegadas de a una"""
    L = [f.getlength(c) * paso for c in t]; tot = sum(L); a = -tot / 2; im = d._image
    for c, l in zip(t, L):
        g = (a + l / 2) / R; q = Image.new('L', (int(f.size * 1.6),) * 2, 0); ImageDraw.Draw(q).text((q.width / 2, q.height / 2), c, font=f, fill=255, anchor='mm'); q = q.rotate(-math.degrees(g), Image.BICUBIC); im.paste(Image.new('RGB', q.size, fill), (int(x + R * sin(g) - q.width / 2), int(y + R * (1 - cos(g)) - q.height / 2)), q); a += l

# ---------- las cuatro pieles ----------
def cuerpo(s, claro, oscuro, z_nivel, vacio, H):
    """líquido visto a través del plástico: centro luminoso, bordes profundos, nivel y cámara de aire"""
    a = np.abs(s.A); z = s.Z * 1000; s.sombrear(np.clip((a - 18) / 72, 0, 1) ** 1.4, oscuro); s.sombrear(np.clip(1 - a / 45, 0, 1) * .55, claro)
    s.sombrear((z > z_nivel) * .85, vacio); s.sombrear(np.clip(1 - np.abs(z - z_nivel) / 1.1, 0, 1) * .6, tuple(v * .55 for v in oscuro))
    s.sombrear(np.clip(1 - z / 16, 0, 1) * .5, tuple(v * .45 for v in oscuro))
def brillos(s, z0, z1, f=.3, a0=-38, an=7):
    """reflejo vertical suave de tubo de luz"""
    z = s.Z * 1000; s.sombrear(np.exp(-((s.A - a0) / an) ** 2) * f * np.clip((z - z0) / 8, 0, 1) * np.clip((z1 - z) / 8, 0, 1), (255, 255, 255))

def piel_cola(R, H):
    s = Piel(R, H, (52, 22, 14)); cuerpo(s, (104, 44, 24), (40, 16, 11), 300, (92, 66, 54), H); brillos(s, 14, 296, .34); brillos(s, 14, 296, .16, 52, 5)
    a = np.radians(s.A); z = s.Z * 1000; s.relieve(-np.clip(1 - z / 34, 0, 1) * np.clip(np.cos(a * 5 + pi) - .35, 0, 1) * 90); s.sombrear(np.clip(1 - z / 34, 0, 1) * np.clip(np.cos(a * 5 + pi) - .35, 0, 1) * .8, (8, 3, 3))
    w, h = 2 * pi * R * 500, 92; e, d, u = lienzo(w, h, (200, 28, 36)); W, Hh = e.size
    d.polygon([(0, Hh * .70), (W, Hh * .52), (W, Hh), (0, Hh)], fill=(150, 14, 26)); d.polygon([(0, Hh * .70), (W, Hh * .52), (W, Hh * .555), (0, Hh * .735)], fill=(255, 196, 46))
    rn = random.Random(4)
    for _ in range(46): x, y, r = rn.uniform(0, W), rn.uniform(.02, .98) * Hh, rn.uniform(.5, 2.4) * u; d.ellipse([x - r, y - r, x + r, y + r], outline=(236, 96, 92) if y < Hh * .6 else (196, 44, 50), width=3)
    centrado(d, W / 2, Hh * .13, 'SABOR ORIGINAL', fuente('ExtraBold', 5.4), (255, 224, 150)); f = fuente('Black', 17); centrado(d, W / 2 + 1 * u, Hh * .37 + 1.1 * u, 'BURBUJA', f, (92, 6, 16)); centrado(d, W / 2, Hh * .37, 'BURBUJA', f, (255, 255, 255))
    centrado(d, W / 2 - 9 * u, Hh * .775, 'COLA', fuente('Black', 18.5), (255, 255, 255)); r = 10 * u; x, y = W / 2 + 29 * u, Hh * .815; d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 196, 46)); centrado(d, x, y - 2 * u, '2,25', fuente('Black', 8), (120, 10, 20)); centrado(d, x, y + 5 * u, 'LITROS', fuente('ExtraBold', 3.9), (120, 10, 20))
    s.etiqueta(e, 122, 214); s.tapa(H * 1000 - 21, (196, 26, 34), .0158); return s
def piel_agua(R, H):
    s = Piel(R, H, (168, 208, 226)); cuerpo(s, (222, 240, 246), (84, 146, 184), 282, (214, 230, 236), H); z = s.Z * 1000
    for a, b, n in ((16, 92, 7), (208, 236, 3)):
        g = .5 + .5 * np.cos((z - a) / (b - a) * n * 2 * pi); m = 1.0 * ((z > a) & (z < b)); s.relieve(-m * (1 - g) * 60); s.sombrear(m * np.clip(.5 - g, 0, 1) * .8, (70, 132, 172)); s.sombrear(m * np.clip(g - .6, 0, 1) * 1.1, (246, 252, 254))
    brillos(s, 10, 278, .5); brillos(s, 10, 278, .25, 52, 5)
    w, h = 2 * pi * R * 500, 84; e, d, u = lienzo(w, h, (246, 250, 252)); W, Hh = e.size
    d.rectangle([0, 0, W, 12 * u], fill=(20, 78, 150)); centrado(d, W / 2, 6.2 * u, 'AGUA MINERAL NATURAL', fuente('ExtraBold', 5.6), (255, 255, 255))
    def sierra(P, c): d.polygon([(0, Hh)] + [(x * W, y * Hh) for x, y in P] + [(W, Hh)], fill=c)
    sierra([(0, .66), (.10, .56), (.2, .64), (.34, .50), (.42, .56), (.56, .44), (.70, .60), (.82, .50), (.92, .60), (1, .66)], (150, 196, 222)); sierra([(0, .78), (.14, .66), (.27, .76), (.5, .62), (.66, .74), (.8, .66), (1, .78)], (62, 132, 190)); sierra([(0, .84)] + [(i / 24, .82 + .022 * sin(i / 24 * 4 * pi)) for i in range(1, 24)] + [(1, .84)], (20, 78, 150))
    centrado(d, W / 2, Hh * .33, 'VERTIENTE', fuente('Black', 14), (16, 66, 136)); centrado(d, W / 2 - 14 * u, Hh * .915, 'SIN GAS', fuente('Black', 8.6), (255, 255, 255)); centrado(d, W / 2 + 27 * u, Hh * .915, '2 L', fuente('Black', 10), (190, 226, 246))
    s.etiqueta(e, 112, 196); s.tapa(H * 1000 - 19, (28, 96, 176), .0158); return s
def piel_jugo(R, H):
    s = Piel(R, H, (246, 146, 22)); cuerpo(s, (255, 176, 48), (206, 92, 6), 212, (248, 196, 116), H); brillos(s, 8, 208, .42); brillos(s, 8, 208, .16, 52, 5); z = s.Z * 1000; s.sombrear(np.clip((40 - z) / 40, 0, 1) * .25, (190, 76, 0))
    w, h = 2 * pi * R * 500, 104; e, d, u = lienzo(w, h, (38, 122, 62)); W, Hh = e.size
    x, y, r = W / 2, Hh * .80, 35 * u; d.ellipse([x - r, y - r, x + r, y + r], fill=(240, 120, 10)); r = 32 * u; d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 236, 196)); r = 29.5 * u
    for i in range(10): d.pieslice([x - r + 1.4 * u * cos((i + .5) * pi / 5), y - r + 1.4 * u * sin((i + .5) * pi / 5), x + r + 1.4 * u * cos((i + .5) * pi / 5), y + r + 1.4 * u * sin((i + .5) * pi / 5)], i * 36 + 3, i * 36 + 33, fill=(250, 156, 28))
    for sx in (-1, 1): d.polygon([(x + sx * 24 * u, Hh * .60), (x + sx * 40 * u, Hh * .50), (x + sx * 58 * u, Hh * .53), (x + sx * 52 * u, Hh * .64), (x + sx * 36 * u, Hh * .68)], fill=(120, 186, 60))
    centrado(d, x, Hh * .10, 'LA HUERTA', fuente('ExtraBold', 8.2), (255, 220, 110)); centrado(d, x, Hh * .275, 'NARANJA', fuente('Black', 16), (255, 255, 255)); centrado(d, x, Hh * .42, '100% EXPRIMIDO', fuente('ExtraBold', 6.4), (255, 220, 110))
    d.rounded_rectangle([x - 21 * u, Hh * .85, x + 21 * u, Hh * .965], 5 * u, fill=(38, 122, 62)); centrado(d, x, Hh * .907, 'JUGO 1 L', fuente('Black', 7.6), (255, 255, 255))
    s.etiqueta(e, 42, 146); s.tapa(H * 1000 - 19, (44, 140, 70), .02); return s
def piel_aceite(R, H):
    s = Piel(R, H, (232, 176, 34)); cuerpo(s, (250, 208, 78), (176, 112, 8), 258, (238, 212, 128), H); z = s.Z * 1000
    for zc in (172, 180, 188, 196): g = np.exp(-((z - zc) / 1.6) ** 2); s.relieve(-g * 60); s.sombrear(g * .5, (160, 98, 4)); s.sombrear(np.exp(-((z - zc - 3) / 1.4) ** 2) * .4, (255, 236, 160))
    brillos(s, 8, 254, .42, -40, 5); brillos(s, 8, 254, .2, 48, 4)
    w, h = 2 * pi * R * 500, 112; e, d, u = lienzo(w, h, (250, 244, 224)); W, Hh = e.size; x = W / 2
    d.rectangle([0, 0, W, Hh * .40], fill=(24, 84, 58)); d.rectangle([0, Hh * .40, W, Hh * .42], fill=(236, 176, 30)); centrado(d, x, Hh * .115, 'ACEITE DE', fuente('ExtraBold', 7.2), (255, 224, 130)); centrado(d, x, Hh * .265, 'GIRASOL', fuente('Black', 15.5), (255, 255, 255))
    y = Hh * .66; 
    for k, (L, c) in enumerate(((23, (232, 150, 10)), (20.5, (255, 200, 40)))):
        for i in range(16): t = 2 * pi * (i + k * .5) / 16; d.polygon([(x + a * u * cos(t + b), y + a * u * sin(t + b)) for a, b in ((8, -.2), (L * .72, -.17), (L, 0), (L * .72, .17), (8, .2))], fill=c)
    r = 10.5 * u; d.ellipse([x - r, y - r, x + r, y + r], fill=(92, 52, 20)); r = 6 * u; d.ellipse([x - r, y - r, x + r, y + r], fill=(132, 82, 34))
    centrado(d, x, Hh * .925, 'CAMPO CLARO', fuente('Black', 8), (24, 84, 58)); centrado(d, x + 29 * u, Hh * .52, '1,5', fuente('Black', 9), (24, 84, 58)); centrado(d, x + 29 * u, Hh * .585, 'LITROS', fuente('ExtraBold', 4), (24, 84, 58)); centrado(d, x - 28 * u, Hh * .53, 'PURO', fuente('Black', 6.4), (24, 84, 58))
    s.etiqueta(e, 34, 146); s.tapa(H * 1000 - 20, (240, 178, 24), .0158); return s

# ---------- geometría ----------
A7 = [-116, -83, -50, -17, 17, 50, 83, 116]; A6 = [-116, -77, -39, 0, 39, 77, 116]; A4 = [-120, -60, 0, 60, 120]; C7 = [-128, -62, -46, -28, 28, 46, 62, 128]; F4 = [-112, -56, 0, 56, 112]; F3 = [-100, -33, 33, 100]; RO = [-180, -120, -60, 0, 60, 120, 180]
def punto(t, r, n):
    a = radians(t); q = r / (abs(sin(a)) ** n + abs(cos(a)) ** n) ** (1 / n); return Vector((q * sin(a), -q * cos(a)))
def en_piel(aros, z, t):
    """punto de la piel (con sus facetas reales) a la altura z y ángulo t"""
    def faceta(k):
        _, r, T, n = aros[k]; j = max(0, min(len(T) - 2, next((i for i, q in enumerate(T) if q >= t), 1) - 1)); a, b = punto(T[j], r, n), punto(T[j + 1], r, n); d = Vector((sin(radians(t)), -cos(radians(t)))); e = b - a; return d * ((a.x * e.y - a.y * e.x) / (d.x * e.y - d.y * e.x))
    k = max(0, min(len(aros) - 2, next((i for i, q in enumerate(aros) if q[0] >= z), 1) - 1)); w = (z - aros[k][0]) / (aros[k + 1][0] - aros[k][0]); return faceta(k).lerp(faceta(k + 1), w)
def botella(K, aros, R, H, mat, nombre, arriba=(), **kw):
    """aros: [(z, radio, ángulos, cuadratura)] o [(z, [puntos xy], ángulos)] de abajo hacia arriba. Solo se modela el arco visible (la parte de atrás la tapa la fila siguiente). arriba: ángulos de la tapa plana"""
    V, F, U, C, id_ = [], [], [], [], {}; P = [[Vector(q) for q in a[1]] if len(a) == 3 else [punto(t, a[1], a[3]) for t in a[2]] for a in aros]; m = lambda k: max(q.length for q in P[k]); s = [0]
    for k in range(len(aros) - 1): s.append(s[-1] + hypot(m(k + 1) - m(k), aros[k + 1][0] - aros[k][0]))
    def u(t): g = abs(t); g = min(g, 60) + max(0, min(g, 128) - 60) * .72 + max(0, g - 128) * .5; return math.copysign(radians(g) * m(0), t)
    def vert(i, j):
        t = aros[i][2][j]; k = (i, t if t > -180 else 180)
        if k not in id_: id_[k] = len(V); V.append((*P[i][j], aros[i][0]))
        return id_[k], (u(t), s[i]), ((t + 180) / 360, aros[i][0] / (H + AUX))
    def cara(L): F.append([q[0] for q in L]); U.append([q[1] for q in L]); C.append([q[2] for q in L])
    for i in range(len(aros) - 1):
        A, B = aros[i][2], aros[i + 1][2]; a = b = 0
        while a < len(A) - 1 or b < len(B) - 1:
            if len(A) == len(B): cara([vert(i, a), vert(i, a + 1), vert(i + 1, b + 1), vert(i + 1, b)]); a += 1; b += 1
            elif b >= len(B) - 1 or (a < len(A) - 1 and A[a + 1] + A[a] <= B[b + 1] + B[b]): cara([vert(i, a), vert(i, a + 1), vert(i + 1, b)]); a += 1
            else: cara([vert(i, a), vert(i + 1, b + 1), vert(i + 1, b)]); b += 1
    if arriba:
        n = len(aros) - 1; r = aros[n][1]; L = []
        for t in arriba:
            k = (n, t); q = punto(t, r, 2)
            if k not in id_: id_[k] = len(V); V.append((*q, aros[n][0]))
            L.append((id_[k], (q.x + 9, q.y + 9), (.5 + AUX * .47 * q.x / r / (2 * pi * R), (H + AUX * .5 + AUX * .47 * q.y / r) / (H + AUX))))
        cara(L)
    return K.pieza(V, F, mat, uvs=U, cartel=C, nombre=nombre, suave=62, **kw)

def modelo(K):
    K.ao = .16; K.fuerza_ao = .3
    # producto: piel, radio, alto, aros de la piel de cerca, (base y radio de la tapa), altura y ángulos del hombro del cuerpo simple, (hombro del de fondo)
    P = dict(
        cola=(piel_cola, .0525, .34, [(0, .0455, A7, 2), (.011, .0522, A7, 2), (.222, .0525, A7, 2), (.258, .0465, A7, 2), (.288, .0295, A6, 2), (.306, .0140, A4, 2), (.321, .0138, A4, 2)], (.3185, .0158), (.238, [-95, -48, 0, 48, 95]), (.236, .0495, 2)),
        agua=(piel_agua, .0485, .318, [(0, .043, A7, 2), (.009, .0484, A7, 2), (.054, .0452, A7, 2), (.102, .0485, A7, 2), (.204, .0485, A7, 2), (.256, .0355, A6, 2), (.284, .0140, A4, 2), (.301, .0138, A4, 2)], (.299, .0158), (.212, [-95, -48, 0, 48, 95]), (.208, .0475, 2)),
        jugo=(piel_jugo, .0435, .25, [(0, .038, A7, 2), (.008, .0434, A7, 2), (.156, .0435, A7, 2), (.187, .0375, A6, 2), (.214, .0190, A6, 2), (.233, .0185, A6, 2)], (.231, .0205), (.170, [-98, -33, 33, 98]), (.166, .0425, 2)),
        aceite=(piel_aceite, .042, .30, [(0, .037, C7, 4), (.009, .042, C7, 4.5), (.156, .042, C7, 4.5), (.184, .0378, C7, 4), (.212, .0408, C7, 4), (.250, .0275, A6, 2.4), (.268, .0140, A4, 2), (.282, .0138, A4, 2)], (.280, .0158), (.216, [-126, -45, 45, 126]), (.214, .040, 4)))
    # --- acomodo en el estante: (x, y, giro). La primera de cada lista es la pieza original
    frente = dict(cola=[(-.4375, -.0925, 24), (-.3290, -.0905, -5), (-.2205, -.0925, 7)], agua=[(-.1160, -.0965, -4), (-.0155, -.0930, 9), (.0850, -.0965, -2)], jugo=[(.1810, -.1000, 3), (.2705, .0010, -9)], aceite=[(.3605, -.1010, -2), (.4475, -.0990, 0)])
    fila2 = dict(cola=[(-.4370, .0150, 30), (-.3300, .0165, -6), (-.2220, .0140, 5)], agua=[(-.1150, .0060, 6), (-.0150, .0090, -8), (.0855, .0060, 3)], jugo=[(.1815, -.0080, -8)], aceite=[(.3600, -.0110, 3), (.4470, -.0090, 0)])
    fila3 = dict(agua=[(-.1140, .1220, 0), (-.0160, .1210, 0), (.0850, .1230, 8)], jugo=[(.1830, .0860, 4), (.2715, .0930, 0)], aceite=[(.4460, .0790, 0)])
    def poner(o, Q): M = [Matrix.Translation((x, y, 0)) @ Matrix.Rotation(radians(g), 4, 'Z') for x, y, g in Q]; o.matrix_world = M[0]; K.P[o.name]['cop'] = [m @ M[0].inverted() for m in M[1:]]
    for n, (piel, R, H, aros, (zt, rt), (zh, ah), (zf, rf, q)) in P.items():
        m = piel(R, H).material(K, n)
        poner(botella(K, aros, R, H, m, n, detalle=0), frente[n])
        poner(botella(K, [(zt, rt, RO, 2), (H, rt * .97, RO, 2)], R, H, m, n + '_tapa', RO[1:], detalle=1), frente[n])
        # cuerpo simple: es lo que queda en el nivel lejano; de cerca va dentro de la botella
        nucleo = [(z, [en_piel(aros, z, t) * .985 for t in ah], ah) for z in (.005, zh)] + [(z, [(-r, 0), (r, 0)], [-90, 90]) for z, r in ((aros[-1][0] - .004, .0125 * rt / .0158), (H - .0015, rt * .82))]
        poner(botella(K, nucleo, R, H, m, n + '_lejos', uv=.4), frente[n])
        fondo = [(0, R, F4, q), (zf, rf, F4, q), (zt, rt * .92, F3, 2), (H, rt, F3, 2)]
        poner(botella(K, fondo, R, H, m, n + '_fila2', F3 + [180], uv=.45, detalle=1), fila2[n])
        if n in fila3: poner(botella(K, fondo, R, H, m, n + '_fila3', F3 + [180], uv=.3, detalle=0), fila3[n])
    K.vista('jugador', (.35, -1.5, .75), (0, 0, .13), 34); K.vista('etiquetas', (-.2, -.62, .2), (-.2, 0, .165), 50); K.vista('derecha', (.32, -.55, .33), (.27, 0, .13), 50); K.vista('punta', (-1.0, -.55, .4), (-.3, 0, .15), 34)
