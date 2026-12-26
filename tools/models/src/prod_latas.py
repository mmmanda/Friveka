# Góndola de conservas: latas de tomate perita (d 94,5), frascos de mermelada (d 94,5) y frascos de café (d 70,8).
# Dos niveles de 126 mm separados por bandejas de cartón corrugado (bandeja = lo que se ve en cualquier súper: tapa baja de caja).
# Cada producto es UNA malla cilíndrica con su envoltura impresa (etiqueta + tapa) dibujada con PIL; todas las unidades son copias.
# Fila delantera de cada nivel = cilindro de 10 lados; filas de atrás (solo se ven de arriba) = 8 lados. Relieve (cordones de la lata,
# rosca de la tapa, anilla, filetes) horneado por el material, no por geometría.
from kit import *
from PIL import Image, ImageDraw, ImageFont, ImageFilter

E = 3000                                   # px por metro de los desplegados
def mm(v): return int(round(v * E / 1000))
_F = '/usr/share/fonts/opentype/inter/InterDisplay-%s.otf'
NEGRA, EXTRA, BOLD, SEMI, NEGRAIT = (_F % n for n in ('Black', 'ExtraBold', 'Bold', 'SemiBold', 'BlackItalic'))
MED, SEMIB = '/usr/share/fonts/opentype/inter/Inter-Medium.otf', '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
SERIF, SERIFIT = '/usr/share/fonts/truetype/crosextra/Caladea-Bold.ttf', '/usr/share/fonts/truetype/crosextra/Caladea-BoldItalic.ttf'
VERSION = 2

# ---------------------------------------------------------------- medidas
DT = .0945; DC = .0708; HU = .126            # diámetro lata/frasco ancho · diámetro frasco café · alto de envase
PX = .004; PL = .022; PE = .003               # grosor del piso de la bandeja · altura total del borde · espesor de pared
ZB = (PX, 2 * PX + HU)                         # z de apoyo de cada nivel (el piso de la bandeja de arriba descansa sobre las latas de abajo)
Z2 = PX + HU                                   # z de la bandeja de arriba
YF = -.145
NF = 14                                         # lados de los envases de adelante (tapas bien redondas)
NB = 8                                          # lados de la fila trasera (solo se ve de atrás o en los extremos)

# ---------------------------------------------------------------- lienzo doble: color + (metal, relieve, rugosidad)
class L2:
    def __init__(s, w, h, rug=140):
        s.c = Image.new('RGB', (mm(w), mm(h)), (255, 255, 255)); s.e = Image.new('RGB', s.c.size, (0, 128, rug)); s.w, s.h = w, h
    def vista(s): return s
def rect(L, x0, y0, x1, y1, col, ex=None, r=0):
    for img, c in ((L.c, col), (L.e, ex)):
        if c is None: continue
        d = ImageDraw.Draw(img); box = (mm(x0), mm(y0), mm(x1), mm(y1))
        if r: d.rounded_rectangle(box, mm(r), fill=c)
        else: d.rectangle(box, fill=c)
def elip(L, cx, cy, rx, ry, col, ex=None, borde=None, gb=0):
    for img, c in ((L.c, col), (L.e, ex)):
        if c is None: continue
        ImageDraw.Draw(img).ellipse((mm(cx - rx), mm(cy - ry), mm(cx + rx), mm(cy + ry)), fill=c, outline=(borde if img is L.c else None), width=mm(gb))
def poli(L, pts, col, ex=None):
    for img, c in ((L.c, col), (L.e, ex)):
        if c is not None: ImageDraw.Draw(img).polygon([(mm(x), mm(y)) for x, y in pts], fill=c)
def raya(L, pts, col, g, ex=None):
    for img, c in ((L.c, col), (L.e, ex)):
        if c is not None: ImageDraw.Draw(img).line([(mm(x), mm(y)) for x, y in pts], fill=c, width=max(1, mm(g)), joint='curve')
def degrade_v(L, x0, y0, x1, y1, c1, c2):
    a = np.linspace(0, 1, mm(y1 - y0))[:, None, None]; g = np.array(c1) * (1 - a) + np.array(c2) * a; L.c.paste(Image.fromarray(np.repeat(g, mm(x1 - x0), 1).astype('u1'), 'RGB'), (mm(x0), mm(y0)))
def rot(L, cx, cy, s, fuente, alto, col, ancho=None, esp=0, borde=0, cb=None, sombra=None):
    """texto centrado en (cx, cy) mm; alto = mayúsculas en mm; ancho = máximo en mm"""
    f = ImageFont.truetype(fuente, 100); b = f.getbbox('H'); tam = max(6, int(mm(alto) * 100 / (b[3] - b[1]))); f = ImageFont.truetype(fuente, tam)
    def largo(f): return f.getlength(s) + mm(esp) * (len(s) - 1)
    if ancho and largo(f) > mm(ancho): tam = int(tam * mm(ancho) / largo(f)); f = ImageFont.truetype(fuente, tam)
    Ln = largo(f); cap = f.getbbox('H'); x0 = mm(cx) - Ln / 2; yb = mm(cy) + (cap[3] - cap[1]) / 2; d = ImageDraw.Draw(L.c)
    def pinta(dx, dy, c, st, sc):
        if esp:
            x = x0
            for ch in s: d.text((x + dx, yb + dy), ch, font=f, fill=c, anchor='ls', stroke_width=st, stroke_fill=sc); x += f.getlength(ch) + mm(esp)
        else: d.text((x0 + dx, yb + dy), s, font=f, fill=c, anchor='ls', stroke_width=st, stroke_fill=sc)
    if sombra: pinta(mm(sombra[0]), mm(sombra[1]), sombra[2], mm(borde), sombra[2])
    pinta(0, 0, col, mm(borde), cb or col)
def txt(L, x, cy, s, fuente, alto, col, ancho=None, ali='i'):
    f = ImageFont.truetype(fuente, 100); b = f.getbbox('H'); tam = max(5, int(mm(alto) * 100 / (b[3] - b[1]))); f = ImageFont.truetype(fuente, tam)
    if ancho and f.getlength(s) > mm(ancho): tam = max(5, int(tam * mm(ancho) / f.getlength(s))); f = ImageFont.truetype(fuente, tam)
    Ln = f.getlength(s); cap = f.getbbox('H'); x0 = mm(x) - (Ln if ali == 'd' else Ln / 2 if ali == 'c' else 0)
    if alto < 3.0:                                                   # letra de menos de ~1 texel: se dibuja como renglón de texto (nítido, sin parpadeo)
        ov = Image.new('RGBA', L.c.size, (0, 0, 0, 0)); h_ = max(1, mm(alto * .62)); ImageDraw.Draw(ov).rounded_rectangle((x0, mm(cy) - h_ / 2, x0 + Ln, mm(cy) + h_ / 2), h_ / 2, fill=(*col, 170)); L.c.paste(ov, (0, 0), ov); return
    ImageDraw.Draw(L.c).text((x0, mm(cy) + (cap[3] - cap[1]) / 2), s, font=f, fill=col, anchor='ls')
def parr(L, x, y, ancho, s, fuente, alto, col, paso=1.7, ali='i'):
    f = ImageFont.truetype(fuente, 100); b = f.getbbox('H'); tam = max(5, int(mm(alto) * 100 / (b[3] - b[1]))); f = ImageFont.truetype(fuente, tam); linea = ''; lin_ = []
    for w_ in s.split():
        t = (linea + ' ' + w_).strip()
        if f.getlength(t) > mm(ancho) and linea: lin_.append(linea); linea = w_
        else: linea = t
    lin_.append(linea)
    for i, l_ in enumerate(lin_): txt(L, x if ali == 'i' else x + ancho / 2, y + alto / 2 + i * alto * paso, l_, fuente, alto, col, ali=ali)
    return y + len(lin_) * alto * paso
def barras(L, x, y, w, h, sem=1):
    rect(L, x, y, x + w, y + h, (255, 255, 255), r=1.2); d = ImageDraw.Draw(L.c); r = random.Random(sem); u = mm(x + 2.5)
    while u < mm(x + w - 2.5):
        g = r.choice((mm(.5), mm(.8), mm(1.3))); d.rectangle((u, mm(y + 2), u + g - 1, mm(y + h - 4.5)), fill=(20, 20, 22)); u += g + r.choice((mm(.5), mm(.9)))
    txt(L, x + w / 2, y + h - 2.3, '7 790001 ' + str(10000 + sem * 137)[-5:], MED, 1.7, (20, 20, 22), ali='c')

# ---------------------------------------------------------------- ilustraciones
def sup(L, cx, cy, w, h, dibujar, escala=3):
    """dibuja en una capa RGBA ampliada y la pega suavizada"""
    W, H = max(2, mm(w)) * escala, max(2, mm(h)) * escala; im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dibujar(ImageDraw.Draw(im), W, H); im = im.resize((W // escala, H // escala), Image.LANCZOS)
    L.c.paste(im, (mm(cx) - im.width // 2, mm(cy) - im.height // 2), im)
def sombrear(L, cx, cy, w, h, mascara, claro, medio, oscuro, luz=(-.4, -.45)):
    """pinta una forma (mascara 'L' de tamaño w×h mm) con relieve de esfera mate"""
    pw, ph = mask_size = (mm(w), mm(h)); m = mascara.resize((pw, ph), Image.LANCZOS); a = np.array(m, 'f4') / 255
    X, Y = np.meshgrid(np.linspace(-1, 1, pw), np.linspace(-1, 1, ph)); d = np.sqrt((X - luz[0]) ** 2 + (Y - luz[1]) ** 2) / 1.25; t = np.clip(d, 0, 1)[..., None]
    col = np.where(t < .5, np.array(claro) * (1 - t * 2) + np.array(medio) * t * 2, np.array(medio) * (1 - (t - .5) * 2) + np.array(oscuro) * (t - .5) * 2)
    im = Image.fromarray(np.dstack([col, a * 255]).astype('u1'), 'RGBA'); L.c.paste(im, (mm(cx) - pw // 2, mm(cy) - ph // 2), im)
def tomate(L, cx, cy, r, giro=0):
    w, h = 2 * r + 1, 2 * r * .9 + 3; m = Image.new('L', (mm(w) * 3, mm(h) * 3), 0); ImageDraw.Draw(m).ellipse((mm(.5) * 3, mm(2.6) * 3, mm(w - .5) * 3, mm(h - .4) * 3), fill=255)
    sombrear(L, cx, cy + .3, w, h, m, (255, 136, 100), (214, 38, 26), (112, 12, 14))
    def caliz(d, W, H):
        c = (W / 2, H * .22); pts = []
        for i in range(10):
            a = 2 * pi * i / 10 + radians(giro); rr = (W * .30 if i % 2 == 0 else W * .1); pts.append((c[0] + rr * cos(a), c[1] + rr * .62 * sin(a)))
        d.polygon(pts, fill=(52, 134, 56, 255)); d.ellipse((c[0] - W * .06, c[1] - W * .045, c[0] + W * .06, c[1] + W * .045), fill=(36, 98, 42, 255))
    sup(L, cx, cy - r * .62, w, r * .8, caliz)
def fresa(L, cx, cy, r, giro=0):
    w, h = 2 * r, 2.4 * r; m = Image.new('L', (mm(w) * 3, mm(h) * 3), 0); d = ImageDraw.Draw(m); pts = []
    for i in range(41):
        t = i / 40; y = t; ww = (sin(pi * min(1, t * 1.05) ** .62) * (1 - .35 * t ** 2.2)) * .5; pts.append((.5 + ww, y))
    pts = pts[:-1] + [(.5 - x + .5, y) for x, y in pts[::-1]]; d.polygon([(x * mm(w) * 3, y * mm(h) * 3) for x, y in pts], fill=255)
    sombrear(L, cx, cy, w, h, m, (255, 98, 92), (214, 30, 50), (122, 10, 30)); rr = random.Random(int(r * 100))
    def semillas(dd, W, H):
        for i in range(5):
            for j in range(4):
                x = W * (.24 + .13 * j + (.065 if i % 2 else 0)); y = H * (.28 + .13 * i); dd.ellipse((x - W * .018, y - H * .014, x + W * .018, y + H * .014), fill=(255, 226, 140, 230))
    sup(L, cx, cy, w, h, semillas)
    def hojas(dd, W, H):
        for a in (-60, -30, 0, 30, 60, 90, 120, 150, 210, 240):
            q = radians(a + giro); dd.polygon([(W / 2, H * .14), (W / 2 + cos(q) * W * .5, H * .14 + sin(q) * H * .09 - H * .02), (W / 2 + cos(q + .35) * W * .25, H * .14 + sin(q + .35) * H * .055)], fill=(54, 140, 60, 255))
    sup(L, cx, cy - h * .36, w * 1.1, h * .4, hojas)
def grano(L, cx, cy, rx, ry, ang):
    W, H = mm(2 * rx + 2) * 3, mm(2 * ry + 2) * 3; im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((W * .05, H * .05, W * .95, H * .95), fill=(88, 48, 22, 255)); d.ellipse((W * .16, H * .13, W * .66, H * .42), fill=(122, 74, 38, 150))
    pts = [(W / 2 + (t - .5) * W * .8, H / 2 + sin(t * 2 * pi) * H * .12) for t in [i / 24 for i in range(25)]]; d.line(pts, fill=(34, 16, 8, 255), width=max(2, int(W * .035)), joint='curve')
    im = im.rotate(ang, Image.BICUBIC, expand=True).resize((mm(2 * rx + 2) * im.width // W, mm(2 * ry + 2) * im.height // H), Image.LANCZOS) if False else im.rotate(ang, Image.BICUBIC, expand=True)
    k = mm(2 * rx + 2) / W; im = im.resize((max(2, int(im.width * k)), max(2, int(im.height * k))), Image.LANCZOS); L.c.paste(im, (mm(cx) - im.width // 2, mm(cy) - im.height // 2), im)

ACERO, ACERO2 = (190, 190, 192), (152, 153, 157)
def banda_lata(L, y0, y1, bordes=True):
    """tapa o fondo de lata: acero con dos cordones"""
    rect(L, 0, y0, L.w, y1, ACERO, ex=(140, 128, 112))
    if bordes:
        for k in (-1.8, 0, 1.8): raya(L, [(0, (y0 + y1) / 2 + k), (L.w, (y0 + y1) / 2 + k)], ACERO2 if k else (205, 208, 214), 1.1, ex=(140, 200 if k >= 0 else 70, 105))

# ---------------------------------------------------------------- diseños (envoltura del lateral: W = circunferencia, H = alto; tapa: círculo de d mm)
def lateral_tomate(W, H):
    L = L2(W, H, 150); rojo, rojo2, verde, crema, oro = (204, 36, 30), (158, 22, 22), (22, 98, 54), (255, 244, 214), (236, 188, 70); cx = W / 2
    degrade_v(L, 0, 0, W, H, rojo, rojo2); L.e.paste((0, 128, 150), (0, 0, *L.e.size))
    # fondo: pequeñas hojas y puntitos a los costados para que no sea liso
    r_ = random.Random(3)
    for _ in range(90):
        x = r_.uniform(0, W); y = r_.uniform(12, H - 12)
        if abs(x - cx) > 52: elip(L, x, y, .9, .9, (228, 70, 52))
    # banda superior verde con marca
    rect(L, 0, 10, W, 28, verde); raya(L, [(0, 28.7), (W, 28.7)], oro, 1.1); raya(L, [(0, 10.5), (W, 10.5)], oro, .8)
    rot(L, cx, 19.2, 'LA HUERTA', EXTRA, 8.2, crema, ancho=60, esp=.6)
    for s in (-1, 1): raya(L, [(cx + s * 37, 19.2), (cx + s * 46, 19.2)], oro, .8); elip(L, cx + s * 49, 19.2, 1.1, 1.1, oro)
    rot(L, cx, 44, 'Tomate', NEGRAIT, 19, (255, 255, 255), ancho=66, borde=1.1, cb=(118, 16, 16), sombra=(.8, 1.8, (104, 12, 14)))
    rect(L, cx - 33, 56, cx + 33, 67.5, (255, 208, 40), r=6); rot(L, cx, 61.8, 'PERITA ENTERO', NEGRA, 5, (112, 40, 6), ancho=56)
    # tomates: dos enteros, uno atrás, hojas
    tomate(L, cx - 4, 90, 13, 10); tomate(L, cx + 11, 93, 10, -20); tomate(L, cx - 18, 96, 8, 30)
    def hoja(d, W_, H_):
        d.polygon([(W_ * .5, H_ * .9), (W_ * .08, H_ * .46), (W_ * .5, H_ * .02), (W_ * .92, H_ * .46)], fill=(60, 150, 62, 255)); d.line([(W_ * .5, H_ * .9), (W_ * .5, H_ * .1)], fill=(120, 200, 110, 255), width=max(2, int(W_ * .05)))
    sup(L, cx + 22, 90, 9, 16, hoja)
    elip(L, cx + 31, 100, 8, 8, (255, 255, 255)); elip(L, cx + 31, 100, 6.9, 6.9, (255, 255, 255), borde=verde, gb=.5)
    rot(L, cx + 31, 98.4, '400', NEGRA, 4.4, rojo, ancho=10.5); rot(L, cx + 31, 103.2, 'g', BOLD, 2.8, verde)
    # lados y dorso
    for s in (-1, 1):
        x = cx + s * 76
        raya(L, [(x - s * 20, 36), (x - s * 20, 106)], oro, .5); rot(L, x + s * 5, 44, 'INGREDIENTES', EXTRA, 2.6, crema, ancho=40)
        parr(L, x - 20 + (0 if s > 0 else 0), 50, 40, 'Tomates perita, jugo de tomate, sal y ácido cítrico. Sin conservantes.', MED, 2.4, crema)
    for s in (-1, 1):
        barras(L, cx + s * 116 - 18, 62, 36, 26, 5 + s)
        txt(L, cx + s * 116, 96, 'Industria Argentina', MED, 2.6, crema, ali='c'); txt(L, cx + s * 116, 101, 'Lote T2150 · Cons. pref. ver tapa', MED, 2.2, crema, ali='c')
    # cordones de acero arriba y abajo
    banda_lata(L, 0, 10); banda_lata(L, H - 10, H)
    return L
def tapa_lata(D, brillo=(192, 192, 194)):
    L = L2(D, D, 135); L.c.paste(brillo, (0, 0, *L.c.size)); L.e.paste((125, 128, 135), (0, 0, *L.e.size)); c = D / 2; r = D / 2
    elip(L, c, c, r, r, (152, 153, 157), ex=(150, 150, 105)); elip(L, c, c, r - 3.6, r - 3.6, brillo, ex=(150, 215, 100)); elip(L, c, c, r - 4.8, r - 4.8, (172, 173, 177), ex=(150, 60, 120))
    elip(L, c, c, r - 8.0, r - 8.0, brillo, ex=(150, 118, 105))
    for i, rr in enumerate((r - 14, r - 22)): elip(L, c, c, rr, rr, None, ex=None, borde=(165, 170, 178), gb=.4)
    # arco de apertura (marca del abre-fácil)
    raya(L, [(c + (r - 9.5) * cos(radians(a)), c + (r - 9.5) * sin(radians(a))) for a in range(-30, 211, 6)], (140, 145, 152), .9, ex=(150, 70, 110))
    # anilla: óvalo con agujero + remache
    rect(L, c - 23, c - 9.5, c + 23, c + 9.5, (104, 106, 112), ex=(150, 60, 120), r=9.5)                                       # sombra/hundido bajo la anilla
    rect(L, c - 21, c - 8, c + 21, c + 8, (206, 209, 216), ex=(150, 225, 95), r=8); rect(L, c - 21, c - 8, c + 21, c + 8, None, r=8)
    rect(L, c - 15.5, c - 4.6, c + 15.5, c + 4.6, (58, 59, 64), ex=(150, 30, 120), r=4.6)                                  # agujero para el dedo
    raya(L, [(c - 19, c - 6.8), (c + 19, c - 6.8)], (236, 238, 242), .9, ex=(150, 240, 95))
    elip(L, c + 20, c, 2.8, 2.8, (96, 98, 104), ex=(150, 40, 115)); elip(L, c + 20, c, 1.7, 1.7, (170, 174, 182), ex=(150, 230, 100))
    return L
def lateral_mermelada(W, H):
    L = L2(W, H, 60); crema, rojo, rojo2, oro, verde = (252, 244, 224), (196, 28, 48), (112, 10, 28), (216, 170, 58), (46, 120, 56); cx = W / 2
    # vidrio con mermelada adentro
    degrade_v(L, 0, 0, W, H, (122, 12, 30), (90, 6, 22)); L.e.paste((0, 128, 40), (0, 0, *L.e.size))
    # tapa dorada (z 108–126) con rosca vertical
    rect(L, 0, 0, W, 19, oro, ex=(215, 128, 95)); degrade_v(L, 0, 0, W, 19, (226, 184, 72), (188, 142, 40))
    x = 0.0
    while x < W: rect(L, x, 0, x + .9, 16.5, None, ex=(215, 190, 95)); x += 1.9
    rect(L, 0, 16.5, W, 19.2, (160, 118, 30), ex=(215, 70, 100)); rect(L, 0, 19.2, W, 22, (96, 8, 22), ex=(0, 150, 40))
    # etiqueta de papel (z 27–100)
    y0, y1 = 28, 99; rect(L, 0, y0, W, y1, crema, ex=(0, 128, 150))
    def cuadro(y_a, y_b):
        n = int(W / 3.6) + 1
        for i in range(n):
            for j, yy in enumerate(np.arange(y_a, y_b, 3.6)):
                if (i + j) % 2 == 0: rect(L, i * 3.6, yy, i * 3.6 + 3.6, min(yy + 3.6, y_b), (222, 60, 70))
                rect(L, 0, 0, 0, 0, None)
    cuadro(y0, y0 + 7.2); cuadro(y1 - 7.2, y1); raya(L, [(0, y0 + 7.2), (W, y0 + 7.2)], (170, 40, 50), .5); raya(L, [(0, y1 - 7.2), (W, y1 - 7.2)], (170, 40, 50), .5)
    rot(L, cx, 51, 'Dulce Sol', SERIFIT, 11.5, rojo2, ancho=58); rot(L, cx, 61.5, 'MERMELADA', EXTRA, 4.2, rojo, ancho=46, esp=.8); rot(L, cx, 69, 'de frutilla', SERIFIT, 6.2, rojo2, ancho=42)
    raya(L, [(cx - 28, 76), (cx + 28, 76)], oro, .6)
    fresa(L, cx - 34, 60, 7.4, -15); fresa(L, cx + 34, 60, 7.4, 15); fresa(L, cx - 27, 71, 5.8, 10); fresa(L, cx + 27, 71, 5.8, -10)
    rect(L, cx - 21, y1 - 5.9, cx + 21, y1 - 1.3, (255, 255, 255), r=2.3); rot(L, cx, y1 - 3.6, 'NETO 454 g', EXTRA, 2.6, rojo2, ancho=36)
    rot(L, cx, 82.5, 'Sin conservantes', SERIFIT, 3.8, (120, 40, 50), ancho=40)
    for s in (-1, 1):
        x = cx + s * 80; txt(L, x, 47, 'INGREDIENTES', EXTRA, 2.4, rojo2, ali='c'); parr(L, x - 17, 51, 34, 'Frutilla, azúcar y jugo de limón. 55 % de fruta. Conservar en heladera una vez abierto.', MED, 2.3, (90, 30, 40))
        barras(L, cx + s * 122 - 16, 52, 32, 24, 7 + s)
    return L
def tapa_mermelada(D):
    L = L2(D, D, 70); oro = (214, 168, 56); L.c.paste(oro, (0, 0, *L.c.size)); L.e.paste((215, 128, 95), (0, 0, *L.e.size)); c = D / 2; r = D / 2
    elip(L, c, c, r, r, (166, 122, 32), ex=(215, 190, 95)); elip(L, c, c, r - 2.4, r - 2.4, oro, ex=(215, 160, 90)); elip(L, c, c, r - 6.8, r - 6.8, (200, 154, 46), ex=(215, 95, 85))
    elip(L, c, c, r - 8.2, r - 8.2, (226, 182, 74), ex=(215, 125, 90))
    rot(L, c, c - 4, 'Dulce Sol', SERIFIT, 7.5, (112, 10, 28), ancho=44); rot(L, c, c + 6, 'FRUTILLA', EXTRA, 3, (112, 10, 28), ancho=30, esp=.8)
    return L
def lateral_cafe(W, H):
    L = L2(W, H, 60); crema, granate, oro, negro = (250, 238, 210), (116, 22, 22), (218, 172, 60), (30, 28, 30); cx = W / 2
    degrade_v(L, 0, 0, W, H, (122, 70, 30), (84, 44, 18)); L.e.paste((0, 128, 40), (0, 0, *L.e.size))
    rect(L, 0, 0, W, 21, negro, ex=(0, 128, 90)); x = 0.0
    while x < W: rect(L, x, 0, x + .8, 18, None, ex=(0, 190, 90)); x += 1.7
    rect(L, 0, 21, W, 22.8, (190, 150, 56), ex=(150, 128, 70)); rect(L, 0, 22.8, W, 24, (70, 36, 14), ex=(0, 140, 40))
    y0, y1 = 32, 100; rect(L, 0, y0, W, y1, granate, ex=(0, 128, 150)); degrade_v(L, 0, y0, W, y1, (132, 28, 24), (98, 16, 18))
    rect(L, 0, y0 + 1.8, W, y0 + 2.5, oro); rect(L, 0, y1 - 2.5, W, y1 - 1.8, oro)
    rot(L, cx, 47, 'BRASA', NEGRA, 11, crema, ancho=50, esp=.9, borde=.35, cb=crema); raya(L, [(cx - 22, 55.5), (cx + 22, 55.5)], oro, .6)
    rot(L, cx, 63, 'Café instantáneo', SERIFIT, 5.6, crema, ancho=52)
    grano(L, cx - 15, 75.5, 4.6, 3.1, 25); grano(L, cx + 15, 75.5, 4.6, 3.1, -25); grano(L, cx - 5, 79, 4.6, 3.1, -12); grano(L, cx + 6, 78, 4.6, 3.1, 40); rot(L, cx, 87, 'INTENSO', EXTRA, 3.6, oro, ancho=30, esp=.7)
    rect(L, cx - 12, y1 - 5.6, cx + 12, y1 - 1.6, crema, r=2); rot(L, cx, y1 - 3.6, '170 g', EXTRA, 2.4, granate, ancho=20)
    for s in (-1, 1):
        x = cx + s * 56; txt(L, x, 47, 'INGREDIENTES', EXTRA, 2.2, crema, ali='c'); parr(L, x - 12, 51, 24, 'Café tostado y molido. Contiene cafeína.', MED, 2.1, crema)
    barras(L, cx + 87 - 12, 52, 24, 20, 9); txt(L, cx + 87, 80, 'Ind. Argentina', MED, 2.2, crema, ali='c')
    return L
def tapa_cafe(D):
    L = L2(D, D, 80); L.c.paste((34, 32, 36), (0, 0, *L.c.size)); L.e.paste((0, 128, 90), (0, 0, *L.e.size)); c = D / 2; r = D / 2
    elip(L, c, c, r, r, (24, 22, 26), ex=(0, 160, 90)); elip(L, c, c, r - 2.0, r - 2.0, (40, 38, 42), ex=(0, 128, 85)); elip(L, c, c, r - 5.5, r - 5.5, (46, 44, 48), ex=(0, 110, 85))
    rot(L, c, c - 2, 'BRASA', NEGRA, 5.5, (218, 172, 60), ancho=28, esp=.8); rot(L, c, c + 5, 'café', SERIFIT, 3.6, (218, 172, 60))
    return L

# ---------------------------------------------------------------- geometría del envase (un cilindro con su envoltura)
class Envase:
    def __init__(s, K, nom, d, h, lateral, tapa):
        s.K = K; s.nom = nom; s.d = d; s.h = h; s.r = d / 2; s.circ = pi * d; W, T = lateral(s.circ * 1000, h * 1000), tapa(d * 1000)
        s.Wn = mm(s.circ * 1000); s.Hw = mm(h * 1000); s.Dn = T.c.width; s.Hn = s.Hw + mm(2) + s.Dn
        net = Image.new('RGB', (s.Wn, s.Hn), (255, 255, 255)); ex = Image.new('RGB', (s.Wn, s.Hn), (0, 128, 140)); net.paste(W.c, (0, 0)); ex.paste(W.e, (0, 0)); net.paste(T.c, (0, s.Hw + mm(2))); ex.paste(T.e, (0, s.Hw + mm(2))); s.tapa_c, s.tapa_e = T.c, T.e
        p1 = os.path.join(K.out, f'net_{nom}_v{VERSION}.png'); p2 = os.path.join(K.out, f'ex_{nom}_v{VERSION}.png'); net.save(p1); ex.save(p2)
        i1 = bpy.data.images.load(p1); i2 = bpy.data.images.load(p2); i2.colorspace_settings.name = 'Non-Color'
        def mat(N):
            col = N.imagen(i1, N.uv(), 'EXTEND')[0]; m = N.xyz(N.imagen(i2, N.uv(), 'EXTEND')[0])
            return dict(color=col, rug=N.mat('MULTIPLY', m[2], 1 / 255 * 1.0 if False else 1.0), metal=m[0], relieve=m[1], prof=.0016)
        s.mat = K.material('env_' + nom, mat)
    def malla(s, n, nombre, detalle=3, uvd=1.0, suave=60, tapa=True):
        """cilindro de n lados sin fondo (apoya sobre la bandeja); origen en el centro de la base"""
        r, h = s.r, s.h; V = []
        for z in (0, h):
            for k in range(n):
                a = radians(-270 + 360 * k / n); V.append((r * cos(a), r * sin(a), z))
        F, UV, CA = [], [], []
        for k in range(n):
            k2 = (k + 1) % n; F.append((k, k2, n + k2, n + k)); u0, u1 = k / n * s.Wn, (k + 1) / n * s.Wn; fc = abs((k + .5) / n - .5); kd = 1.0 if fc <= .25 else .3
            q = [(u0, 0), (u1, 0), (u1, h), (u0, h)]; CA.append([(u / s.Wn, 1 - (s.Hw - z * E) / s.Hn) for u, z in q]); UV.append([(u / E * kd, (s.Hn - (s.Hw - z * E)) / E * kd) for u, z in q])
        if tapa:                                                                     # sin tapa: los del nivel de abajo tienen la bandeja de arriba encima
            F.append(tuple(range(n, 2 * n))); cx, cy = s.Dn / 2, s.Hw + mm(2) + s.Dn / 2; pts = []
            for k in range(n): X, Y, _ = V[n + k]; pts.append((cx + X * E, cy - Y * E))
            CA.append([(x / s.Wn, 1 - y / s.Hn) for x, y in pts]); UV.append([(x / E, (s.Hn - y) / E) for x, y in pts])
        return s.K.pieza(V, F, s.mat, (0, 0, 0), nombre=nombre, suave=suave, uvs=UV, cartel=CA, detalle=detalle, uv=uvd)

def bandeja(K, mat):
    """bandeja de cartón corrugado: borde de 22 mm, piso de 4 mm, esquinas rectas, sin fondo; la pared de adelante (impresa) tiene tres islas de textura"""
    A, B = .49, .145; n = 4
    def contorno(a, b): return [(-a, -b), (a, -b), (a, b), (-a, b)]
    O, I = contorno(A, B), contorno(A - PE, B - PE)
    V = [(x, y, 0) for x, y in O] + [(x, y, PL) for x, y in O] + [(x, y, PL) for x, y in I] + [(x, y, PX) for x, y in I]; F = []; UV = []
    xs = (-A, -.1633, .1633, A); nb = len(V)
    for x in xs[1:3]: V += [(x, -B, 0), (x, -B, PL)]
    for i in range(n):
        j = (i + 1) % n; L = hypot(O[j][0] - O[i][0], O[j][1] - O[i][1]); Li = hypot(I[j][0] - I[i][0], I[j][1] - I[i][1]); k1 = .4 if i in (1, 3) else .2; k2 = .3; k3 = .3
        if i == 0:
            idx = [(0, n)] + [(nb + 2 * q, nb + 2 * q + 1) for q in range(2)] + [(1, n + 1)]
            for q in range(3):
                (b0, t0), (b1, t1) = idx[q], idx[q + 1]; F.append((b0, b1, t1, t0)); w = xs[q + 1] - xs[q]; UV.append([(20 + 3 * q, 0), (20 + 3 * q + w * .62, 0), (20 + 3 * q + w * .62, PL * .62), (20 + 3 * q, PL * .62)])
        else: F.append((i, j, n + j, n + i)); UV.append([(0, 0), (L * k1, 0), (L * k1, PL * k1), (0, PL * k1)])
        F += [(n + i, n + j, 2 * n + j, 2 * n + i), (2 * n + i, 2 * n + j, 3 * n + j, 3 * n + i)]
        UV += [[(0, 3), (L * k2, 3), (Li * k2, 3 + PE * k2), (0, 3 + PE * k2)], [(0, 6), (Li * k3, 6), (Li * k3, 6 + (PL - PX) * k3), (0, 6 + (PL - PX) * k3)]]
    F.append(tuple(range(3 * n, 4 * n))); UV.append([(.1 + I[k][0] * .22, 10 + I[k][1] * .22) for k in range(n)])
    return K.pieza(V, F, mat, (0, 0, 0), nombre='bandeja', suave=50, uvs=UV, uv=.5)

def cartel_bandeja(grupos):
    W, H = 970, 14; im = Image.new('RGB', (mm(W), mm(H)), (196, 150, 94)); a = np.array(im, 'f4'); ruido = np.random.default_rng(2).normal(0, 4.5, (im.height, im.width, 1)); im = Image.fromarray(np.clip(a + ruido, 0, 255).astype('u1'), 'RGB')
    L = L2(W, H); L.c = im
    for x0, x1, col, col2, icono in grupos:
        a_, b_ = (x0 + .49) * 1000 + 1.2, (x1 + .49) * 1000 - 1.2; rect(L, a_, 1.4, b_, H - 1.4, col, r=1.6); rect(L, a_ + 1.2, 2.6, b_ - 1.2, H - 2.6, None, r=1.2); raya(L, [(a_ + 1.6, 2.4), (b_ - 1.6, 2.4)], col2, .5); raya(L, [(a_ + 1.6, H - 2.4), (b_ - 1.6, H - 2.4)], col2, .5)
        icono(L, a_ + 8, H / 2); rect(L, a_ + 15, 4.4, a_ + 15 + (b_ - a_) * .36, 6.0, col2, r=.8); rect(L, a_ + 15, 8.0, a_ + 15 + (b_ - a_) * .24, 9.4, col2, r=.7)
    return L.c

def donde(orig, nuevo, rz=0):
    """(desplazamiento, giro) para K.copias: lleva la pieza centrada en orig a nuevo, girada rz sobre sí misma"""
    p = Matrix.Rotation(radians(rz), 3, 'Z') @ Vector((orig[0], orig[1], 0)); return ((nuevo[0] - p.x, nuevo[1] - p.y, nuevo[2] - orig[2]), rz)

def modelo(K):
    K.ao = .07; K.fuerza_ao = .6; K.jaula = .004
    tom = Envase(K, 'tomate', DT, HU, lateral_tomate, tapa_lata)
    mer = Envase(K, 'mermelada', DT, HU, lateral_mermelada, tapa_mermelada)
    caf = Envase(K, 'cafe', DC, HU, lateral_cafe, tapa_cafe)
    kraft = K.material('kraft', lambda N: dict(color=N.mezcla(N.rango(N.ruido(260, 3, .6), .35, .65), lin(0xb98a52), lin(0xcfa468)), rug=.86, relieve=N.mat('MULTIPLY', N.ruido(520, 2, .6), .6), prof=.0006))
    # ---- grupos en la fila (x del centro de cada columna), de izquierda a derecha ----
    ancho_int = .98 - 2 * PE; usado = 4 * DT + 3 * DT + 4 * DC; hueco = (ancho_int - usado - .0072) / 2; x = -ancho_int / 2 + .0036; G = {}
    for nom, n, d in (('T', 4, DT), ('M', 3, DT), ('C', 4, DC)):
        G[nom] = (x, [x + d * (i + .5) for i in range(n)], d); x += n * d + hueco
    filas = {'T': 3, 'M': 3, 'C': 4}; ENV = {'T': tom, 'M': mer, 'C': caf}
    yfila = lambda g, i: YF + PE + G[g][2] * (i + .5)
    rnd = random.Random(7)
    # ---- piezas originales: se crean en el origen de cada producto y se copian a todas partes ----
    orig = {}
    for g in 'TMC':
        e = ENV[g]; fr = e.malla(NF, 'f_' + g, uvd=1.0); fl = e.malla(NF, 'fl_' + g, uvd=1.0, tapa=False); rr = e.malla(NB, 'r_' + g, detalle=1, uvd=.4)
        cx0, cy0 = G[g][1][0], yfila(g, 0); ult = filas[g] - 1
        fr.matrix_world = Matrix.Translation((cx0, cy0, ZB[1])); orig[g] = (cx0, cy0, ZB[1])                  # original de arriba (con tapa)
        fl.matrix_world = Matrix.Translation((cx0, cy0, ZB[0])); orig[g + 'l'] = (cx0, cy0, ZB[0])            # original de abajo (sin tapa: la bandeja la tapa)
        rr.matrix_world = Matrix.Translation((cx0, yfila(g, ult), ZB[1])); orig[g + 'r'] = (cx0, yfila(g, ult), ZB[1])
        copF, copL, copR = [], [], []
        for niv in (0, 1):
            for i, xc in enumerate(G[g][1]):
                if i == 0 and niv == 1: continue                                    # el original (arriba: así el horneado de sombras lo encuentra libre)
                if i == 0 and niv == 0: continue
                if niv == 1 and g == 'C' and i == 1: continue                       # ya se llevaron este frasco: se ve el de atrás
                ang = rnd.uniform(-7, 7); dx = 0
                if niv == 0 and g == 'M' and i == 1: ang = 19; dx = -.0025          # frasco corrido y girado
                if niv == 1 and g == 'T' and i == 2: ang = -11; dx = .0022
                (copF if niv else copL).append(donde(orig[g if niv else g + 'l'], (xc + dx, yfila(g, 0), ZB[niv]), ang))
        for i, xc in enumerate(G[g][1]):                                            # fila de atrás de arriba (solo se ve de arriba y desde atrás)
            if i: copR.append(donde(orig[g + 'r'], (xc, yfila(g, ult), ZB[1]), rnd.uniform(-60, 60)))
        K.copias(fr, copF); K.copias(fl, copL); K.copias(rr, copR)
        if ult > 1:                                                                 # filas del medio: solo de cerca (de lejos no se distinguen)
            rm = e.malla(NB, 'rm_' + g, detalle=1, uvd=.3); o_ = (cx0, yfila(g, 1), ZB[1]); rm.matrix_world = Matrix.Translation(o_)
            K.copias(rm, [donde(o_, (xc, yfila(g, row), ZB[1]), rnd.uniform(-60, 60)) for row in range(1, ult) for i, xc in enumerate(G[g][1]) if row > 1 or i])

        ext = {'T': 0, 'C': 3}.get(g)                                               # abajo, atrás: solo los de los extremos (se ven de costado); sin tapa
        if ext is not None:
            rl = e.malla(NB, 'rl_' + g, detalle=1, uvd=.4, tapa=False); rl.matrix_world = Matrix.Translation((G[g][1][ext], yfila(g, 1), ZB[0])); o_ = (G[g][1][ext], yfila(g, 1), ZB[0])
            K.copias(rl, [donde(o_, (G[g][1][ext], yfila(g, row), ZB[0]), rnd.uniform(-60, 60)) for row in range(2, ult + 1)])
    # ---- el nivel de abajo también tiene gente atrás (se ve de costado en los extremos) ----
    # ---- bandejas de cartón (la de arriba descansa sobre las latas de abajo) ----
    b = bandeja(K, kraft); K.copias(b, [((0, 0, Z2), 0)])
    K.caja((.974, .003, HU), (0, .1435, PX + HU / 2), kraft, r=0, nombre='respaldo', uv=.12, detalle=1)     # contrafrente del nivel de abajo: cierra la vista desde atrás
    ic_t = lambda L, x, y: tomate(L, x, y, 4.6); ic_m = lambda L, x, y: fresa(L, x, y + .5, 3.2); ic_c = lambda L, x, y: grano(L, x, y, 3.6, 2.5, 30)
    gr = []
    for g, c1, c2, ic in (('T', (190, 36, 30), (250, 226, 160), ic_t), ('M', (150, 20, 40), (250, 232, 200), ic_m), ('C', (96, 30, 22), (226, 180, 70), ic_c)):
        gr.append((G[g][1][0] - G[g][2] / 2, G[g][1][-1] + G[g][2] / 2, c1, c2, ic))
    p = K.cartel(cartel_bandeja(gr), .970, .014, (0, YF - .0007, .011), rot=(0, 0, 0)); K.solo_relieve(p)
    K.vista('frente', (0, -.95, .30), (0, 0, .13), 42)
    K.vista('centro', (-.22, -.50, .20), (-.2, -.1, .12), 36)
    K.vista('arriba', (.1, -.55, .85), (0, -.02, .14), 52)
    K.vista('tapas', (-.15, -.32, .52), (-.18, -.02, .27), 36)
