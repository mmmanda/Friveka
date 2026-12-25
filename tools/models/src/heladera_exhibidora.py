# Heladera exhibidora vertical de bebidas (módulo 0,90 m). Mueble blanco, frente grafito, visera luminosa curva.
# Interior a la vista: primera fila de envases modelada + un fondo impreso con la segunda fila (es lo que queda en los niveles medio y lejos).
from kit import *
from PIL import Image, ImageDraw, ImageFont, ImageFilter

INTER = '/usr/share/fonts/opentype/inter/'
def fuente(n, peso='Black'): return ImageFont.truetype(INTER + f'Inter-{peso}.otf', int(n))
def rgb(c): return (c >> 16 & 255, c >> 8 & 255, c & 255)
def tono(c, f): return tuple(int(max(0, min(255, v * f if f <= 1 else v + (255 - v) * (f - 1)))) for v in (rgb(c) if isinstance(c, int) else c))
ARCO = radians(184)     # los envases solo tienen el frente: nunca se les ve la espalda
ANCHO_UV = 1.15         # más píxeles a lo ancho de cada envase: es lo que limita la lectura del nombre

# ---------- envases: (alto, radio, perfil [(r, z)] relativo, arte) ----------
def centrado(d, t, cx, cy, ancho, alto, col, peso='Black', giro=None):
    """texto centrado de alto fijo; si no entra a lo ancho se condensa (sigue alto y legible en vez de achicarse)"""
    f = fuente(alto, peso); x0, y0, x1, y1 = d.textbbox((0, 0), t, font=f, anchor='mm'); m = Image.new('L', (int(x1 - x0) + 8, int(y1 - y0) + 8), 0)
    ImageDraw.Draw(m).text((4 - x0, 4 - y0), t, font=f, fill=255, anchor='mm')
    if m.width > ancho: m = m.resize((int(ancho), m.height), Image.LANCZOS)
    d.bitmap((int(cx - m.width / 2), int(cy - m.height / 2)), m, fill=col)

def brillo_vertical(im, f=.16, borde=.42):
    """reflejos verticales propios de un envase cilíndrico y oscurecido de los costados"""
    a = np.asarray(im, 'f4') / 255; u = np.linspace(-1, 1, a.shape[1])[None, :, None]; osc = 1 - borde * np.clip(np.abs(u) - .42, 0, 1) ** 1.3; luz = f * np.exp(-((u + .33) / .055) ** 2) + f * .5 * np.exp(-((u - .40) / .035) ** 2)
    return Image.fromarray((np.clip(a * osc + luz, 0, 1) * 255).astype('u1'))

def arte_botella(liquido, tapa, etiqueta, letra, nombre, sub, W, H, banda=None, zona=(.22, .60), claro=0):
    im = Image.new('RGB', (W, H), rgb(liquido)); d = ImageDraw.Draw(im); Y = lambda z: int(H * (1 - z))
    for y in range(H):                                   # líquido: más claro arriba, donde el envase es más angosto
        t = 1 - y / H; d.line([(0, y), (W, y)], fill=tono(liquido, .82 + .3 * t + claro * .2))
    d.rectangle([0, Y(.858), W, Y(.80)], fill=tono(liquido, 1.38))      # aire sobre el líquido
    for k in range(9): x = W * (k + .5) / 9; d.line([(x, Y(.0)), (x, Y(.11))], fill=tono(liquido, .62), width=max(2, W // 60))   # base petaloide
    a, b = zona; d.rectangle([0, Y(b), W, Y(a)], fill=rgb(etiqueta)); g = max(2, H // 90); m = Y((a + b) / 2) - int(H * .022)
    an = .50 if len(nombre) < 6 else .59          # los nombres largos usan más etiqueta para no quedar finitos
    if banda is not None:
        d.rectangle([0, Y(b), W, Y(b) + g * 2], fill=rgb(banda)); d.rectangle([0, Y(a) - g * 4, W, Y(a)], fill=rgb(banda))
        d.rounded_rectangle([W * (.46 - an / 2), m - H * .10, W * (.54 + an / 2), m + H * .09], H * .075, fill=rgb(banda))
    d.line([(0, Y(b) - g), (W, Y(b) - g)], fill=tono(liquido, .55), width=g); d.line([(0, Y(a) + g), (W, Y(a) + g)], fill=tono(liquido, .55), width=g)
    centrado(d, nombre, W / 2, m - H * .006, W * an, H * .160, rgb(letra)); centrado(d, sub, W / 2, Y(a) - int(H * .068), W * .42, H * .070, rgb(letra if sum(rgb(etiqueta)) < 560 else 0x1c2430), 'ExtraBold')
    d.rectangle([0, 0, W, Y(.897)], fill=rgb(tapa)); d.rectangle([0, Y(.905), W, Y(.888)], fill=tono(tapa, .62))
    for k in range(26): x = W * k / 26; d.line([(x, Y(.985)), (x, Y(.912))], fill=tono(tapa, .8), width=max(1, W // 130))
    return brillo_vertical(im)

def arte_lata(fondo, franja, letra, nombre, sub, W, H):
    im = Image.new('RGB', (W, H), rgb(fondo)); d = ImageDraw.Draw(im); Y = lambda z: int(H * (1 - z))
    d.polygon([(0, Y(.16)), (W, Y(.42)), (W, Y(.24)), (0, Y(.0))], fill=rgb(franja)); d.polygon([(0, Y(.86)), (W, Y(.92)), (W, Y(.86)), (0, Y(.78))], fill=rgb(franja))
    d.rectangle([0, Y(.76), W, Y(.45)], fill=rgb(fondo)); centrado(d, nombre, W / 2, Y(.605), W * .51, H * .28, rgb(letra)); centrado(d, sub, W / 2, Y(.37), W * .46, H * .12, rgb(letra), 'ExtraBold')
    d.rectangle([0, 0, W, Y(.925)], fill=(214, 218, 222)); d.rectangle([0, Y(.93), W, Y(.91)], fill=(132, 137, 142)); d.rectangle([0, Y(.02), W, H], fill=(178, 182, 187)); return brillo_vertical(im, .2)

def arte_caja(fondo, base, nombre, fruta, hoja, W, H):
    """cartón de jugo desplegado: costado | frente | costado (un tercio cada uno)"""
    im = Image.new('RGB', (W, H), rgb(fondo)); d = ImageDraw.Draw(im); Y = lambda z: int(H * (1 - z)); t = W / 3
    d.rectangle([0, 0, W, Y(.765)], fill=tono(fondo, .84)); d.rectangle([0, 0, W, Y(.93)], fill=rgb(base))
    for cx in (.5, 1.5, 2.5):
        x = t * cx; d.ellipse([x - t * .62, Y(.36), x + t * .62, Y(-.12)], fill=rgb(0xfffaf0)) if cx == 1.5 else None
        r = t * .30; y = Y(.185); d.ellipse([x - r, y - r, x + r, y + r], fill=rgb(fruta), outline=tono(fruta, .74), width=5); d.ellipse([x - r * .6, y - r * .66, x - r * .1, y - r * .2], fill=tono(fruta, 1.55)); d.polygon([(x, y - r * .88), (x + r * .85, y - r * 1.6), (x + r * .6, y - r * .8)], fill=rgb(hoja))
        d.rectangle([x - t * .5, Y(.55), x + t * .5, Y(.40)], fill=tono(fondo, .55))
        if cx == 1.5: centrado(d, 'JUGO', x, Y(.645), t * .84, H * .19, (255, 255, 255)); centrado(d, nombre, x, Y(.475), t * .86, H * .135, (255, 255, 255), 'ExtraBold')
    a = np.asarray(im, 'f4').copy()
    for q in (0, 2): a[:, int(t * q):int(t * (q + 1))] *= .80
    return Image.fromarray(a.astype('u1'))

BOT = [(1, 0), (1, .60), (.87, .735), (.36, .893), (.36, 1)]; BOT2 = [(1, 0), (1, .66), (.80, .785), (.40, .888), (.40, 1)]; LATA = [(1, 0), (1, .895), (.82, 1)]
def envases():
    E = {}
    def bot(id, h, r, pf, seg, uv, *a, **k): E[id] = dict(h=h, r=r, pf=pf, seg=seg, uv=uv, im=arte_botella(*a, 420, int(420 * h / (ARCO * r)), **k))
    bot('cola', .328, .0525, BOT, 7, 1.3, 0x35180e, 0xc3202a, 0xc3202a, 0xffffff, 'COLA', '2,25 L', banda=0x7d1018)
    bot('naranja', .328, .0525, BOT, 7, 1.3, 0xf08a1c, 0x2d7d3a, 0xf7f3ea, 0xffffff, 'NARANJA', '2,25 L', banda=0xe2600f)
    bot('lima', .300, .0455, BOT, 7, 1.38, 0x79b85a, 0x1d7a3c, 0x17803f, 0xffffff, 'LIMA', '1,5 L', banda=0x0f5a2b)
    bot('agua', .300, .0455, BOT2, 7, 1.38, 0xb9dbea, 0x1f66b8, 0x2f7fd0, 0xffffff, 'AGUA', '1,5 L', banda=0x174f97, zona=(.24, .63), claro=1)
    bot('pomelo', .236, .0335, BOT, 6, 1.6, 0xf3cf55, 0xe9b400, 0xffe26a, 0xffffff, 'POMELO', '500 ml', banda=0xd2452c)
    bot('cola5', .236, .0335, BOT, 6, 1.6, 0x35180e, 0xc3202a, 0xc3202a, 0xffffff, 'COLA', '500 ml', banda=0x7d1018)
    bot('sport', .236, .0335, BOT2, 6, 1.6, 0x2b8fd6, 0xf26a1b, 0x14243c, 0xffffff, 'SPORT', '500 ml', banda=0xf26a1b, zona=(.22, .60))
    for id, a in dict(l_cola=(0xc3202a, 0x8c121b, 0xffffff, 'COLA', '473 ml'), l_lima=(0x1f8c46, 0xb9d63a, 0xffffff, 'LIMA', '473 ml'), l_anana=(0xf6c21c, 0x2f7a34, 0x3a2406, 'ANANÁ', '473 ml')).items(): E[id] = dict(h=.165, r=.033, pf=LATA, seg=6, uv=1.65, im=arte_lata(*a, 420, int(420 * .165 / (ARCO * .033))))
    for id, a in dict(j_nar=(0xf08a1a, 0xc9560c, 'NARANJA', 0xf7941d, 0x2f8a38), j_man=(0x6fae34, 0x3f7a1f, 'MANZANA', 0xcf2f2a, 0x2f8a38)).items(): E[id] = dict(h=.262, r=.0365, pf=None, seg=0, uv=1.45, im=arte_caja(*a, 660, int(660 * .262 / .219)))
    return E

# estantes: (altura del piso del estante, [envases de izquierda a derecha])
X0 = .388                                                   # medio ancho interior
FILAS = [(.318, ['cola'] * 4 + ['naranja'] * 3), (.667, ['lima'] * 4 + ['agua'] * 4), (1.012, ['cola5'] * 4 + ['sport'] * 3 + ['pomelo'] * 3), (1.297, ['l_anana'] * 3 + ['l_cola'] * 4 + ['l_lima'] * 3), (1.517, ['j_nar'] * 5 + ['j_man'] * 4)]
Z0, Z1 = .27, 1.868; Y_FILA, Y_FONDO = -.372, -.250           # frente de los envases y lámina del fondo
def lugares(n): p = 2 * X0 / n; return [-X0 + p * (i + .5) for i in range(n)]

def frontal(e, esc):
    """el envase visto de frente, en píxeles, para imprimir la segunda fila en el fondo"""
    A = np.asarray(e['im'], 'f4'); h, w = int(e['h'] * esc * 1.04), int(2 * e['r'] * esc * 1.07); out = np.zeros((h, w, 4), 'f4'); X = (np.arange(w) + .5) / w * 2 - 1
    for y in range(h):
        z = 1 - (y + .5) / h; fila = A[min(len(A) - 1, int((1 - z) * len(A)))]
        if e['pf']:
            r = np.interp(z, [p[1] for p in e['pf']], [p[0] for p in e['pf']]); s = X / r; ok = np.abs(s) < 1; u = np.arcsin(np.clip(s, -1, 1)) / ARCO + .5
        else: u = X / 6 + .5; ok = np.abs(X) <= 1
        out[y, :, :3] = fila[np.clip((u * A.shape[1]).astype(int), 0, A.shape[1] - 1)]; out[y, :, 3] = ok
        if e['pf']: out[y, :, :3] *= (1 - .45 * np.clip(np.abs(X / r), 0, 1)[:, None] ** 4)
    return out

def arte_fondo(E):
    esc = 700; W, H = int(2 * (X0 + .004) * esc), int((Z1 - Z0) * esc); im = np.zeros((H, W, 3), 'f4'); im[:] = (208, 216, 223); py = lambda z: int((Z1 - z) * esc)
    for k, (z, L) in enumerate(FILAS):
        zt = FILAS[k + 1][0] - .016 if k + 1 < len(FILAS) else Z1; a, b = py(zt), py(z); g = np.linspace(0, 1, b - a)[:, None, None]; im[a:b] *= .74 + .26 * np.clip(g * 3.2, 0, 1)   # sombra del estante de arriba
        for x, t in zip(lugares(len(L)), L):
            f = frontal(E[t], esc); h, w = f.shape[:2]; x0 = int((x + X0 + .004) * esc - w / 2); y0 = b - h; m = f[..., 3:]; im[y0:b, x0:x0 + w] = im[y0:b, x0:x0 + w] * (1 - m) + f[..., :3] * m
        im[b:b + int(.030 * esc)] = (238, 240, 241)
    return Image.fromarray(np.clip(im, 0, 255).astype('u1'))

def arte_visera(W=1500, H=430):
    a = np.zeros((H, W, 3), 'f4'); y = np.linspace(0, 1, H)[:, None, None]; x = np.linspace(-1, 1, W)[None, :, None]; a[:] = np.array((14, 96, 178)) * (1 - y) + np.array((44, 172, 226)) * y; a += 46 * np.exp(-(x / .75) ** 2) * np.exp(-((y - .5) / .5) ** 2); im = Image.fromarray(np.clip(a, 0, 255).astype('u1')); d = ImageDraw.Draw(im)
    o1 = [(W * i / 80, H * (.80 + .07 * sin(i / 80 * 2 * pi + .5))) for i in range(81)]; d.polygon(o1 + [(W, H), (0, H)], fill=(196, 233, 247)); o2 = [(W * i / 80, H * (.885 + .055 * sin(i / 80 * 2 * pi + 2.4))) for i in range(81)]; d.polygon(o2 + [(W, H), (0, H)], fill=(250, 253, 255))
    def copo(cx, cy, r, g):
        for k in range(6):
            t = pi / 3 * k + pi / 6; q = lambda s, da=0, l=0: (cx + r * s * cos(t) + l * cos(t + da), cy + r * s * sin(t) + l * sin(t + da)); d.line([(cx, cy), q(1)], fill='white', width=g)
            for s, l in ((.45, .30), (.72, .24)):
                for da in (.9, -.9): d.line([q(s), q(s, da, r * l)], fill='white', width=max(2, int(g * .8)))
    copo(W * .088, H * .42, H * .235, 14); copo(W * .912, H * .42, H * .235, 14); s = Image.new('L', (W, H), 0); ImageDraw.Draw(s).text((W / 2 + 4, H * .425 + 7), 'BIEN FRÍAS', font=fuente(172), fill=120, anchor='mm'); im.paste((6, 56, 112), (0, 0), s.filter(ImageFilter.GaussianBlur(6))); d = ImageDraw.Draw(im); d.text((W / 2, H * .425), 'BIEN FRÍAS', font=fuente(172), fill='white', anchor='mm'); return im

def arte_precios(precios, W=1560, H=64):
    im = Image.new('RGB', (W, H), (236, 238, 239)); d = ImageDraw.Draw(im); d.rectangle([0, 0, W, 5], fill=(205, 208, 211)); d.rectangle([0, H - 6, W, H], fill=(190, 194, 198))
    for k, (t, c) in enumerate(precios): x = W * (k + .5) / 5; d.rounded_rectangle([x - 86, 6, x + 86, H - 7], 8, fill=rgb(c), outline=(150, 154, 158), width=2); d.text((x, H / 2 + 1), t, font=fuente(52), fill=(200, 28, 34) if c != 0xffffff else (30, 32, 36), anchor='mm')
    return im

def arte_visor(W=300, H=130):
    im = Image.new('RGB', (W, H), (10, 13, 17)); d = ImageDraw.Draw(im); d.rounded_rectangle([5, 5, W - 6, H - 6], 14, outline=(58, 64, 72), width=4); d.text((W / 2, H / 2), '3,5°C', font=fuente(82, 'Bold'), fill=(120, 226, 255), anchor='mm'); return im

# ---------- piezas propias ----------
def envase(K, e, x, y, z, nombre):
    m = K.lamina(e['im'], rug=.24, luz=.20); V, F, U, C = [], [], [], []
    if e['pf']:
        n, R, H = e['seg'], e['r'], e['h']; A = [-ARCO / 2 + ARCO * i / n for i in range(n + 1)]
        for r, t in e['pf']: V += [(R * r * sin(a), -R * r * cos(a), H * t) for a in A]
        q = n + 1
        for j in range(len(e['pf']) - 1):
            for i in range(n): F.append((j * q + i, j * q + i + 1, (j + 1) * q + i + 1, (j + 1) * q + i)); c = [(i / n, e['pf'][j][1]), ((i + 1) / n, e['pf'][j][1]), ((i + 1) / n, e['pf'][j + 1][1]), (i / n, e['pf'][j + 1][1])]; C.append(c); U.append([(a * ARCO * R * ANCHO_UV, b * H) for a, b in c])
        b0 = (len(e['pf']) - 1) * q; F.append(tuple(b0 + i for i in range(q))); U.append([(V[t][0] * ANCHO_UV + .5, V[t][1]) for t in F[-1]]); C.append([(.3 + .4 * i / n, .994) for i in range(q)])
    else:                                                 # cartón con techo a dos aguas y pestaña
        a, H = e['r'], e['h']; h1, h2 = .77, .925; V = [(-a, a, 0), (-a, -a, 0), (a, -a, 0), (a, a, 0), (-a, a, H * h1), (-a, -a, H * h1), (a, -a, H * h1), (a, a, H * h1), (-a, -.003, H * h2), (a, -.003, H * h2), (-a, -.003, H), (a, -.003, H)]; t = 1 / 3
        for f, c in (((0, 1, 5, 4), [(0, 0), (t, 0), (t, h1), (0, h1)]), ((1, 2, 6, 5), [(t, 0), (2 * t, 0), (2 * t, h1), (t, h1)]), ((2, 3, 7, 6), [(2 * t, 0), (1, 0), (1, h1), (2 * t, h1)]), ((5, 6, 9, 8), [(t, h1), (2 * t, h1), (2 * t, h2), (t, h2)]), ((8, 9, 11, 10), [(t, h2), (2 * t, h2), (2 * t, 1), (t, 1)]), ((4, 5, 8), [(0, h1), (t, h1), (t * .5, h2)]), ((6, 7, 9), [(2 * t, h1), (1, h1), (1 - t * .5, h2)])): F.append(f); C.append(c); U.append([(u * 6 * a * ANCHO_UV, v * H) for u, v in c])
    return K.pieza(V, F, m, (x, y, z), nombre=nombre, uvs=U, cartel=C, uv=e['uv'], detalle=1, suave=50)

def marco(K, a, z0, z1, anillos, mat, n=3, lados=1, panza=0, **kw):
    """medio marco redondeado (se espeja). anillos = [(cuánto entra, y, radio de esquina, cuánto sigue la panza)] de atrás-afuera a atrás-adentro"""
    cz, b = (z0 + z1) / 2, (z1 - z0) / 2; V, F = [], []
    for d, y, r, s in anillos:
        A, B = a - d, b - d; r = r if n else 0; E = [(A - r + r * sin(pi / 2 * i / n), B - r + r * cos(pi / 2 * i / n)) for i in range(n + 1)] if n else [(A, B)]
        P = [(0, B)] + E + [(A, (B - r) * (1 - 2 * i / lados)) for i in range(1, lados)] + [(x, -z) for x, z in E[::-1]] + [(0, -B)]
        V += [(x, y - s * panza * (1 - (z / b) ** 2), cz + z) for x, z in P]; q = len(P)
    for j in range(len(anillos) - 1):
        for i in range(q - 1): F.append((j * q + i, (j + 1) * q + i, (j + 1) * q + i + 1, j * q + i + 1))
    o = K.pieza(V, F, mat, **kw); return K.espejo(o)

def modelo(K):
    K.ao = .22; K.fuerza_ao = .62; K.jaula = .005
    blanco = K.pintura(0xf1f2f0, brillo=.32, desgaste=.35); grafito = K.pintura(0x2a2c30, brillo=.40, desgaste=.15, grano=.25); negro = K.plastico(0x1f2124, brillo=.5); goma = K.goma(0x26272a); acero = K.metal('acero', eje='Z'); gris = K.pintura(0xb4babf, brillo=.45, desgaste=.2)
    interior = K.liso(0xe6ecef, rug=.45, luz=.22)
    # --- mueble: laterales de chapa plegada, lisos para poner varias en fila
    r = .008; pl = [(.380, -.400)] + [(.449 - r + r * sin(pi / 2 * i / 2) + .001, -.400 + r - r * cos(pi / 2 * i / 2)) for i in range(3)] + [(.450, .492), (.442, .500)]
    q = len(pl)
    for nom, aros, mt, du in (('zocalo', [(.042, 0), (.232, 0)], grafito, .5), ('lateral', [(.232, 0), (2.193, 0), (2.199, .006)], blanco, .24)):
        V = [(x - d, y + (d if y < 0 else -d), z) for z, d in aros for x, y in pl]; F = [(j * q + i, j * q + i + 1, (j + 1) * q + i + 1, (j + 1) * q + i) for j in range(len(aros) - 1) for i in range(q - 1)]; K.espejo(K.pieza(V, F, mt, nombre=nom, uv=du, suave=50))
    K.solo_relieve(*[K.caja((.006, .46, .012), (.45, .14, .082 + .027 * i), K.liso(0x08090a, rug=.8), r=0) for i in range(5)], *[K.caja((.006, .46, .007), (.45, .14, .0925 + .027 * i), K.liso(0x4a4f56, rug=.4), r=0) for i in range(5)])
    K.espejo(K.pieza([(0, -.40, 2.199), (.444, -.394, 2.199), (.436, .494, 2.199), (0, .494, 2.199)], [(0, 1, 2, 3)], blanco, nombre='techo', uv=.18))
    K.pieza([(.442, .5, .042), (-.442, .5, .042), (-.442, .5, 2.193), (.442, .5, 2.193), (-.436, .494, 2.199), (.436, .494, 2.199)], [(0, 1, 2, 3), (3, 2, 4, 5)], gris, nombre='espalda', uv=.3)
    K.solo_relieve(*[K.caja((.62, .008, .012), (0, .5, .13 + .034 * i), negro, r=0) for i in range(9)])
    for z0, z1 in ((.20, .29), (1.85, 1.95)): K.pieza([(-.39, -.4005, z0), (.39, -.4005, z0), (.39, -.4005, z1), (-.39, -.4005, z1)], [(0, 1, 2, 3)], goma, nombre='travesano', uv=.2)
    # --- espalda: tapa de servicio atornillada, chapa de datos y cable recogido (todo horneado)
    etq = Image.new('RGB', (320, 200), (232, 233, 230)); d = ImageDraw.Draw(etq); d.rectangle([0, 0, 319, 44], fill=(40, 44, 50)); d.text((160, 23), 'EXHIBIDORA 400 L', font=fuente(28, 'Bold'), fill='white', anchor='mm')
    for k, t in enumerate(('220 V ~ 50 Hz   340 W', 'GAS R290   75 g', 'INDUSTRIA ARGENTINA')): d.text((16, 70 + 36 * k), t, font=fuente(23, 'Bold'), fill=(30, 32, 36), anchor='lm')
    for k in range(46): d.rectangle([20 + 6 * k, 170, 20 + 6 * k + 1 + k * 7 % 3, 194], fill=(20, 20, 22))
    K.cartel(etq, .24, .15, (-.20, .5012, .72), rot=(0, 0, 180), rug=.5, nombre='chapa_datos', uv=.85, detalle=0)
    K.solo_relieve(*[K.caja((w, .004, h), (x, .501, z), gris, r=0) for x, z, w, h in ((0, .50, .74, .007), (0, .09, .74, .007), (-.37, .295, .007, .417), (.37, .295, .007, .417), (0, 1.90, .80, .006))],
        *[K.cil(.008, .003, (x, .500, z), acero, seg=8, rot=(-90, 0, 0)) for x in (-.405, .405) for z in (.09, .50, 1.20, 1.90, 2.15)],
        K.cano(curvar([(.30, .501, .16), (.34, .501, .16), (.34, .501, 1.02), (.27, .501, 1.02), (.27, .501, .62)], .03, 3), .0038, negro, seg=6), K.caja((.030, .004, .046), (.27, .501, .60), negro, r=0))
    # --- patas niveladoras
    h = [(cos(2 * pi * i / 5), sin(2 * pi * i / 5)) for i in range(5)]   # sin tapas: nunca se ven
    p = K.pieza([(r_ * a, r_ * b, z) for r_, z in ((.024, 0), (.015, .044)) for a, b in h], [(i, (i + 1) % 5, (i + 1) % 5 + 5, i + 5) for i in range(5)], negro, (.385, -.33, 0), nombre='pata', uv=.5, detalle=1); K.copias(p, [((0, .76, 0), 0)]); K.espejo(p)
    # --- rejilla inferior: marco y persianas inclinadas
    marco(K, .447, .048, .226, [(0, -.400, .010, 0), (0, -.443, .010, 0), (.006, -.449, .008, 0), (.015, -.449, .006, 0), (.018, -.425, .005, 0)], grafito, n=1, nombre='marco_rejilla', uv=.4, detalle=0)
    marco(K, .447, .048, .226, [(.0015, -.399, 0, 0), (.0035, -.4455, 0, 0), (.0165, -.4455, 0, 0), (.0195, -.4235, 0, 0)], grafito, n=0, nombre='alma_rejilla', uv=.3)
    K.pieza([(-.43, -.4232, .066), (.43, -.4232, .066), (.43, -.4232, .208), (-.43, -.4232, .208)], [(0, 1, 2, 3)], grafito, nombre='fondo_rejilla', uv=.35)
    pf = [(-.424, .064)]; nl = 6; paso = (.210 - .064) / nl
    for i in range(nl): z = .064 + paso * i; pf += [(-.446, z + .003), (-.424, z + paso)]
    K.pieza([(x, y, z) for x in (-.432, .432) for y, z in pf], [(i, i + len(pf), i + len(pf) + 1, i + 1) for i in range(len(pf) - 1)], K.pintura(0x404349, brillo=.34, desgaste=.6, grano=.25), nombre='persianas', suave=20, uv=.42, detalle=1)
    K.caja((.118, .012, .058), (.300, -.4465, .137), negro, r=0, nombre='caja_visor', detalle=1); K.cartel(arte_visor(), .100, .0433, (.300, -.4528, .137), luz=.7, rug=.2, nombre='visor', detalle=1, uv=1.3)
    # --- puerta: marco redondeado, burlete y vidrio
    marco(K, .447, .237, 1.894, [(0, -.409, .030, 0), (0, -.446, .030, 0), (.009, -.455, .026, 0), (.047, -.455, .034, 0), (.055, -.447, .028, 0), (.055, -.402, .028, 0)], grafito, n=3, nombre='marco_puerta', uv=.38, detalle=0)
    marco(K, .447, .237, 1.894, [(.0015, -.408, .031, 0), (.005, -.4505, .028, 0), (.050, -.4505, .018, 0), (.0555, -.402, .016, 0)], grafito, n=1, nombre='alma_puerta', uv=.3)
    K.espejo(K.pieza([(.443, -.412, .25), (.443, -.396, .25), (.443, -.396, 1.88), (.443, -.412, 1.88)], [(0, 1, 2, 3)], goma, nombre='burlete', uv=.4))
    K.pieza([(-.398, -.437, .286), (.398, -.437, .286), (.398, -.437, 1.845), (-.398, -.437, 1.845)], [(0, 1, 2, 3)], K.vidrio(0xd4e8f0, .16), nombre='vidrio')
    brillo = K.vidrio(0xffffff, .12)
    for x0, an in ((-.10, .085), (.035, .028)):
        K.pieza([(x0, -.4378, .287), (x0 + an, -.4378, .287), (x0 + an + .29, -.4378, 1.844), (x0 + .29, -.4378, 1.844)], [(0, 1, 2, 3)], brillo, nombre='reflejo', detalle=0)
    # --- manija de caño, cerradura y bisagras
    K.cano(curvar([(-.421, -.450, .84), (-.421, -.4885, .84), (-.421, -.4885, 1.42), (-.421, -.450, 1.42)], .026, 3), .0112, acero, seg=7, tapas=False, nombre='manija', uv=.8, detalle=1); K.pieza([(-.429, -.484, .85), (-.429, -.493, .85), (-.413, -.493, .85), (-.429, -.484, 1.41), (-.429, -.493, 1.41), (-.413, -.493, 1.41)], [(0, 1, 4, 3), (1, 2, 5, 4)], acero, nombre='alma_manija', uv=.4)
    K.solo_relieve(*[K.cil(.0185, .004, (-.421, -.4545, z), acero, eje='Y', rot=(90, 0, 0), seg=20) for z in (.84, 1.42)], K.cil(.010, .003, (-.421, -.4545, .70), acero, eje='Y', rot=(90, 0, 0), seg=20))
    # pivotes de la puerta (del lado opuesto a la manija), asomados en las juntas
    for z in (.2315, 1.8995): K.caja((.062, .030, .011), (.400, -.433, z), acero, r=0, nombre='pivote', uv=.6, detalle=0)
    # --- visera luminosa: caja curva con marco
    marco(K, .449, 1.905, 2.200, [(0, -.399, .012, 0), (0, -.444, .012, 1), (.007, -.451, .010, 1), (.018, -.451, .008, 1), (.021, -.445, .006, 1)], grafito, n=2, lados=4, panza=.018, nombre='marco_visera', uv=.55, detalle=0)
    marco(K, .449, 1.905, 2.200, [(.0015, -.397, 0, 0), (.0035, -.4465, 0, 1), (.0205, -.4465, 0, 1)], grafito, n=0, lados=2, panza=.018, nombre='alma_visera', uv=.3)
    cz, b = 2.0525, .1475; A, B = .429, .1275; ns = 4; zs = [-B + 2 * B * i / ns for i in range(ns + 1)]
    K.pieza([(x, -.4455 - .018 * (1 - (z / b) ** 2), cz + z) for z in zs for x in (-A, A)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(ns)], K.lamina(arte_visera(), rug=.3, luz=.55), nombre='visera', uv=.88, uvs=[[(-A, zs[i]), (A, zs[i]), (A, zs[i + 1]), (-A, zs[i + 1])] for i in range(ns)], cartel=[[(0, i / ns), (1, i / ns), (1, (i + 1) / ns), (0, (i + 1) / ns)] for i in range(ns)])
    # --- interior: costados, techo, tubos de luz
    X = .392; K.espejo(K.pieza([(X, -.403, Z0), (X, Y_FONDO, Z0), (X, Y_FONDO, Z1), (X, -.403, Z1)], [(0, 3, 2, 1)], interior, nombre='costado_int', uv=.4))
    K.pieza([(-X, -.403, Z1 - .012), (X, -.403, Z1 - .012), (X, Y_FONDO, Z1 - .012), (-X, Y_FONDO, Z1 - .012)], [(3, 2, 1, 0)], interior, nombre='techo_int', uv=.3)
    K.espejo(K.pieza([(X - .001, -.400, .30), (X - .010, -.392, .30), (X - .001, -.378, .30), (X - .001, -.400, 1.84), (X - .010, -.392, 1.84), (X - .001, -.378, 1.84)], [(0, 3, 4, 1), (1, 4, 5, 2)], K.luz(0xf6fbff, .9), nombre='tubo_led', uv=.3, detalle=1))
    # --- estantes con riel de precios (una sola pieza repetida)
    z = FILAS[0][0]; dz = [((0, 0, f[0] - z), 0) for f in FILAS[1:]]
    for nom, filas, precios in (('riel', (0, 2, 4), (('$3200', 0xffd83a), ('$3200', 0xffffff), ('$2900', 0xffffff), ('$2600', 0xffd83a), ('$2600', 0xffffff))),
                                ('riel_b', (1, 3), (('$1400', 0xffffff), ('$1400', 0xffffff), ('$1100', 0xffd83a), ('$1100', 0xffffff), ('$1250', 0xffffff)))):
        zr = FILAS[filas[0]][0]
        riel = K.pieza([(-X, -.386, -.014), (X, -.386, -.014), (X, -.392, .016), (-X, -.392, .016)], [(0, 1, 2, 3)], K.lamina(arte_precios(precios), rug=.35, luz=.15), (0, 0, zr), nombre=nom, uv=1.25, uvs=[[(0, 0), (.784, 0), (.784, .0306), (0, .0306)]], cartel=[[(0, 0), (1, 0), (1, 1), (0, 1)]])
        K.copias(riel, [((0, 0, FILAS[i][0] - zr), 0) for i in filas[1:]])
    est = K.pieza([(x, y, h) for x in (-X, X) for y, h in ((Y_FONDO, -.014), (-.386, -.014), (-.392, .016), (Y_FONDO, 0))], [(0, 4, 5, 1), (2, 6, 7, 3)], interior, (0, 0, z), nombre='estante', uv=.4, suave=20); K.copias(est, dz)
    # --- envases: primera fila en volumen, segunda fila impresa en el fondo
    E = envases(); usados = {}
    for zf, L in FILAS:
        for x, t in zip(lugares(len(L)), L):
            e = E[t]; en = (x, Y_FILA + e['r'], zf + .0005)
            if t not in usados: usados[t] = (envase(K, e, *en, t), en)
            else: o, p0 = usados[t]; K.copias(o, [((en[0] - p0[0], en[1] - p0[1], en[2] - p0[2]), 0)])
    w = X0 + .004; K.pieza([(-w, Y_FONDO, Z0), (w, Y_FONDO, Z0), (w, Y_FONDO, Z1), (-w, Y_FONDO, Z1)], [(0, 1, 2, 3)], K.lamina(arte_fondo(E), rug=.4, luz=.3), nombre='fondo', uv=.46, uvs=[[(0, 0), (2 * w, 0), (2 * w, Z1 - Z0), (0, Z1 - Z0)]], cartel=[[(0, 0), (1, 0), (1, 1), (0, 1)]])
    K.vista('puerta de cerca', (.55, -1.75, 1.45), (.02, -.40, 1.12), 38); K.vista('visera y estantes de arriba', (-.62, -1.35, 1.75), (-.04, -.42, 1.80), 40); K.vista('abajo: rejilla y botellas', (.75, -1.35, .95), (.08, -.42, .34), 38); K.vista('atrás', (-.9, 2.1, 1.3), (-.05, .5, .62), 36)
