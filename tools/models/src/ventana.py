# Ventana de departamento: marco de aluminio blanco a inglete, dos hojas corredizas en dos rieles con travesaño fino,
# burletes, cortina de enrollar de PVC a medio levantar (tablillas curvas, ranuras, zócalo y topes), cajón de persiana y
# alféizar y mochetas de revoque (alféizar moldurado con goterón). Se repite cientos de veces: casi todo es media pieza reflejada (comparte textura)
# y el nivel lejano está dibujado a mano (comparte los vidrios).
from kit import *
from PIL import Image, ImageDraw, ImageFilter

AW, AF, AH = .845, .10, 1.80                 # medio alféizar, medio fondo, alto total (la pared está en y=+AF)
MW, Z0 = .780, .150                          # medio marco y su base
ZC = 1.637                                   # bajo del cajón
FM = -.016                                   # cara de adelante del marco
HI, ZH0 = .725, .205                         # luz interior del marco (hojas)
HA, DY = .740, .026                          # ancho de cada hoja y distancia entre rieles
HX0, HY = -HI, .016                          # borde izquierdo y cara de la hoja delantera
CX = HX0 + HA / 2                            # centro de la hoja izquierda
PB = .050                                    # ancho de perfil de la hoja
ZT = 1.053                                   # travesaño (40 % del vidrio desde arriba)
PW, PZ = .737, 1.433                         # media cortina y apoyo de las tablillas en el zócalo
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
def T(x, y=0, z=0): return Matrix.Translation((x, y, z))

def barrido(K, perfil, estaciones, mat, nombre, inv=False, uv=1.0, det=CM, suave=38, cartel=None, comp=1.0):
    """une un perfil 2D pasando por estaciones (funciones punto2D -> 3D). Cada tramo tiene su isla de textura."""
    L = [0]
    for a, b in zip(perfil, perfil[1:]): L.append(L[-1] + hypot(b[0] - a[0], b[1] - a[1]))
    n = len(perfil); V = [e(p) for e in estaciones for p in perfil]; F, U, C = [], [], []; va = 0
    for j in range(len(estaciones) - 1):
        for i in range(n - 1):
            a, b = j * n + i, (j + 1) * n + i
            f = (a, a + 1, b + 1, b) if inv else (a, b, b + 1, a + 1); F.append(f)
            uvs = []
            for k in f:
                q, e = k % n, k // n; q0, q1 = Vector(V[j * n + q]), Vector(V[(j + 1) * n + q])
                eje = (Vector(V[(j + 1) * n]) - Vector(V[j * n])).normalized()
                uvs.append((L[q] + j * .3, (Vector(V[k]) - Vector(V[j * n])).dot(eje) * comp))
            U.append(uvs)
            if cartel: C.append([cartel(V[k]) for k in f])
    return K.pieza(V, F, mat, uvs=U, cartel=C if cartel else None, nombre=nombre, suave=suave, detalle=det, uv=uv)

def plano(K, pts, mat, nombre, uv=1.0, det=CM, cartel=None, uvs=None):
    """polígono suelto (en el orden que mira hacia afuera)"""
    u = uvs or [(p[0] + p[1], p[2] + p[1]) for p in pts]
    return K.pieza(pts, [tuple(range(len(pts)))], mat, uvs=[u], cartel=[[cartel(p) for p in pts]] if cartel else None, nombre=nombre, detalle=det, uv=uv)

# ---------- materiales ----------
def pintado(K, nombre, c, rug=.34, lineas=None, var=.07):
    """aluminio o PVC pintado; lineas(N, p) devuelve la máscara 0..1 de juntas, tornillos, etc."""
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
def punto(N, p, x, z, r): return N.rango(N.mat('SQRT', N.mat('ADD', N.mat('POWER', N.mat('SUBTRACT', p[0], x), 2), N.mat('POWER', N.mat('SUBTRACT', p[2], z), 2))), r * .7, r * 1.2, 1, 0)

def inglete(N, p, x, z, sz=1, ancho=.056):
    """corte a 45° en la esquina (x,z) de un perfil que va hacia +x y hacia sz"""
    dx = N.mat('SUBTRACT', p[0], x); dz = N.mat('MULTIPLY', N.mat('SUBTRACT', p[2], z), sz)
    return y_(N, cerca_de(N, N.mat('SUBTRACT', dx, dz), 0, .0022), N.rango(dx, ancho, ancho + .002, 1, 0), N.rango(dz, ancho, ancho + .002, 1, 0))

def revoque(K):
    def f(N):
        a = lin(0xe4e2dc); p = N.xyz(N.pos()); m = N.ruido(4, 5, .65); g = N.ruido(70, 3, .7); x = N.mat('ABSOLUTE', p[0])
        col = N.mezcla(N.rango(m, .32, .72, 0, .11), a, mezcla(a, (.05, .04, .02), .5)); col = N.mezcla(N.rango(g, .45, .75, 0, .05), col, mezcla(a, (0, 0, 0), .45))
        # junta entre piezas, ranura del goterón y marcas de agua que bajan desde los extremos
        junta = cerca_de(N, x, .43, .0022)
        got = y_(N, cerca_de(N, p[1], -.082, .0045), N.rango(p[2], .104, .100, 0, 1), N.rango(p[2], .090, .095, 0, 1))
        chorro = y_(N, N.rango(N.ruido(1, 3, .6, 0, N.coord((26, 26, 2.2))), .5, .72), N.rango(x, .62, .80), N.rango(p[2], .100, .085, 0, 1))
        col = N.mezcla(N.mat('MULTIPLY', chorro, .45), col, lin(0x9a968b)); col = N.mezcla(N.mat('MULTIPLY', o_(N, junta, got), .75), col, lin(0x8f8c83))
        col = N.mezcla(N.mat('MULTIPLY', N.borde(.005), .3), col, mezcla(a, (1, 1, 1), .45))
        # sombra bajo la nariz y bajo cada escalón de la moldura, y sellador donde apoya el marco
        bajo = y_(N, N.rango(p[2], .097, .103, 1, 0), N.rango(p[2], .040, .100, .5, 1)); fino = N.rango(p[2], .020, .036, 1, 0)
        col = N.mezcla(N.mat('MULTIPLY', bajo, .55), col, lin(0x77736a))
        col = N.mezcla(N.mat('MULTIPLY', y_(N, cerca_de(N, p[2], .099, .007), N.rango(p[1], -.075, -.065, 0, 1)), .5), col, lin(0x615e57))
        # la piedra del alféizar es un poco más cálida y moteada que el aluminio
        col = N.mezcla(N.mat('MULTIPLY', N.rango(p[2], .148, .160, 1, 0), N.rango(N.ruido(22, 3, .6), .35, .68, .18, .46)), col, lin(0xaea48f)); col = N.mezcla(N.mat('MULTIPLY', fino, .3), col, mezcla(a, (1, 1, 1), .5))
        sello = y_(N, cerca_de(N, p[2], .150, .005), cerca_de(N, p[1], -.022, .012), N.rango(x, .775, .790, 1, 0))
        col = N.mezcla(N.mat('MULTIPLY', sello, .8), col, lin(0x6d6b66))
        return dict(color=col, rug=.85, relieve=N.mat('ADD', g, m), prof=.0009)
    return K.material('alfeizar', f)

# ---------- imágenes ----------
EP = 340                                     # px por metro
def vidrio_img():
    """reflejo del cielo y de la vereda de enfrente, y cortinas claras adentro (todo el paño, x=±HI, z=ZH0..ZC)"""
    W, H = round(2 * HI * EP), round((ZC - ZH0) * EP); X = lambda x: (x + HI) * EP; Y = lambda z: H - (z - ZH0) * EP
    paradas = [(0, (38, 52, 66)), (.34, (44, 63, 82)), (.62, (72, 104, 134)), (1, (146, 180, 208))]
    col = Image.new('RGB', (1, H))
    for j in range(H):
        t = 1 - j / (H - 1)
        for (a, ca), (b, cb) in zip(paradas, paradas[1:]):
            if a <= t <= b: col.putpixel((0, j), tuple(round(ca[k] + (cb[k] - ca[k]) * (t - a) / (b - a)) for k in range(3))); break
    im = col.resize((W, H)).convert('RGBA')
    # cortinas recogidas a los costados: pliegues verticales
    capa = Image.new('RGBA', (W, H), 0); d = ImageDraw.Draw(capa)
    for lado in (-1, 1):
        for i in range(int(.23 * EP) if lado < 0 else int(.17 * EP)):
            u = i / EP; pl = .5 + .5 * cos(u * 2 * pi / .058 + (.8 if lado > 0 else 0)); xx = X(lado * (HI - .03 - u))
            borde = .17 if lado > 0 else .23
            # caen rectas arriba y se ciñen a media altura
            for j in range(0, H, 3):
                z = ZH0 + (H - j) / EP; cin = 1 - .36 * math.exp(-((z - .66) / .22) ** 2)
                if u < borde * cin:
                    k = .55 + .45 * pl; d.line((xx, j, xx, j + 3), fill=(int(206 * k), int(198 * k), int(180 * k), int((160 - 60 * (u / borde) ** 3) * min(1, (borde * cin - u) / .025 + .25))))
        # alzapaño que ciñe la cortina
        xa, xb = sorted((X(lado * (HI - .03)), X(lado * (HI - .03 - borde * .66))))
        d.rounded_rectangle((xa, Y(.682), xb, Y(.652)), 4, fill=(128, 124, 112, 170))
    im = Image.alpha_composite(im, capa.filter(ImageFilter.GaussianBlur(1.0)))
    # sombra del interior abajo y reflejo en diagonal
    capa = Image.new('RGBA', (W, H), 0); d = ImageDraw.Draw(capa)
    d.polygon([(X(-.70), Y(.50)), (X(-.14), Y(1.60)), (X(.12), Y(1.60)), (X(-.52), Y(.30))], fill=(205, 228, 245, 42))
    d.polygon([(X(-.44), Y(.24)), (X(.24), Y(1.60)), (X(.30), Y(1.60)), (X(-.39), Y(.24))], fill=(215, 235, 250, 34))
    d.polygon([(X(.10), Y(.20)), (X(.72), Y(1.42)), (X(.72), Y(1.18)), (X(.22), Y(.20))], fill=(195, 220, 240, 26))
    im = Image.alpha_composite(im, capa.filter(ImageFilter.GaussianBlur(3)))
    # nubes difusas reflejadas arriba
    capa = Image.new('RGBA', (W, H), 0); d = ImageDraw.Draw(capa)
    for cx, cz, rx, rz, al in ((-.30, 1.20, .20, .042, 40), (-.17, 1.232, .12, .048, 38), (-.44, 1.172, .11, .03, 30), (.36, 1.02, .17, .034, 30), (.47, 1.048, .10, .038, 26)):
        d.ellipse((X(cx - rx), Y(cz + rz), X(cx + rx), Y(cz - rz)), fill=(196, 214, 230, al))
    im = Image.alpha_composite(im, capa.filter(ImageFilter.GaussianBlur(9)))
    # silueta difusa de los techos de enfrente reflejada abajo
    capa = Image.new('RGBA', (W, H), 0); d = ImageDraw.Draw(capa); x = -HI
    for w, h in ((.21, .46), (.13, .55), (.26, .38), (.17, .50), (.12, .43), (.30, .52), (.26, .40)):
        d.rectangle((X(x), Y(h), X(x + w), H), fill=(16, 24, 32, 88)); x += w
    im = Image.alpha_composite(im, capa.filter(ImageFilter.GaussianBlur(4)))
    s = Image.new('RGBA', (W, H), 0); d = ImageDraw.Draw(s)  # sombra que tira la cortina de enrollar
    for j in range(int(Y(1.39)) - 4, int(Y(1.29))): d.line((0, j, W, j), fill=(4, 8, 14, int(125 * min(1, max(0, (Y(1.29) - j) / (Y(1.29) - Y(1.39)))) ** 1.2)))
    return Image.alpha_composite(im.convert('RGBA'), s).convert('RGB')

def sombra_vidrio(im, x0, x1, z0, z1):
    """recorta el paño de una hoja y le pinta el burlete y la sombra del perfil"""
    Hh = im.height; c = im.crop((round((x0 + HI) * EP), round(Hh - (z1 - ZH0) * EP), round((x1 + HI) * EP), round(Hh - (z0 - ZH0) * EP))).convert('RGBA')
    s = Image.new('RGBA', c.size, 0); d = ImageDraw.Draw(s); w, h = c.size
    d.rectangle((0, 0, w, int(.022 * EP)), fill=(0, 0, 0, 110)); d.rectangle((0, 0, int(.014 * EP), h), fill=(0, 0, 0, 70))
    c = Image.alpha_composite(c, s.filter(ImageFilter.GaussianBlur(3))); ImageDraw.Draw(c).rectangle((0, 0, w - 1, h - 1), outline=(22, 24, 27), width=max(2, int(.008 * EP)))
    return c.convert('RGB')

def persiana_img():
    """una tablilla cada 40 mm: brillo arriba, sombra en el encastre y ranuras de luz en los dos de abajo"""
    e = 700; W, H = round(2 * PW * e), round(.204 * e); im = Image.new('RGB', (W, H)); d = ImageDraw.Draw(im); base = (226, 224, 215)
    paso = H / 5
    for k in range(5):
        y = k * paso
        for j in range(int(paso) + 1):
            t = j / paso; f = 1.035 if t < .28 else 1 - .09 * max(0, t - .55) / .45
            d.line((0, y + j, W, y + j), fill=tuple(min(255, int(c * f)) for c in base))
        d.rectangle((0, y + paso - 5, W, y + paso + 1), fill=(132, 130, 123))
        if k == 3:  # la última junta quedó apenas abierta: ranuras de ventilación
            x = 40
            while x < W - 80:
                d.rounded_rectangle((x, y + paso - 7, x + 52, y + paso + 2), 4, fill=(104, 104, 101)); x += 104
    return boca(im, e)

def boca(im, e):
    """sombra que tira el cajón sobre las primeras tablillas"""
    s = Image.new('RGBA', im.size, 0); d = ImageDraw.Draw(s); n = int(.040 * e)
    for j in range(n): d.line((0, j, im.width, j), fill=(20, 22, 26, int(150 * (1 - j / n) ** 1.3)))
    return Image.alpha_composite(im.convert('RGBA'), s).convert('RGB')

def lejana_img():
    """cortina y zócalo para verlos de lejos: juntas suaves (sin ranuras que titilen)"""
    e = 200; W, H = round(2 * PW * e), round((ZC - 1.390) * e); im = Image.new('RGB', (W, H)); d = ImageDraw.Draw(im); alto = (ZC - PZ) * e
    for j in range(H):
        if j < alto: t = (j / (alto / 5)) % 1; c = (230, 228, 220) if t < .50 else (198, 196, 189) if t < .72 else (142, 141, 135)
        else: c = (214, 214, 208) if j < H - 2 else (110, 112, 112)
        d.line((0, j, W, j), fill=c)
    return boca(im, e)

def modelo(K):
    blanco = 0xf4f4f2
    al_marco = pintado(K, 'alu_marco', blanco, lineas=lambda N, p: o_(N, inglete(N, p, -MW, Z0), y_(N, cerca_de(N, p[0], -(PW + .007), .0055), N.rango(p[2], Z0 + .05, Z0 + .06, 0, 1)), y_(N, cerca_de(N, p[0], -.26, .019), cerca_de(N, p[2], Z0 + .021, .0035))))
    al_hoja = pintado(K, 'alu_hoja', blanco, .3, lineas=lambda N, p: o_(N, inglete(N, p, HX0, ZH0, 1, PB + .001), inglete(N, p, HX0, ZC, -1, PB + .001), cerca_de(N, p[0], LEJOS.x + HX0 + HA, .0075)))
    al_cajon = pintado(K, 'alu_cajon', blanco, .36, lineas=lambda N, p: o_(N, y_(N, cerca_de(N, p[2], 1.668, .004), N.rango(p[0], -.744, -.740, 0, 1)),
        punto(N, p, -.700, 1.652, .0065), punto(N, p, -.24, 1.652, .0065)))
    al_trav = pintado(K, 'alu_trav', blanco, .3)
    al_zoc = pintado(K, 'alu_zocalo', 0xd4d4ce, .38, lineas=lambda N, p: o_(N, cerca_de(N, p[2], 1.409, .0028), cerca_de(N, p[2], .1665, .0038)))
    goma = K.goma(0x24262a); piedra = revoque(K)
    vid = vidrio_img()

    # ================= ALFÉIZAR (media pieza + reflejo) =================
    P = [(AF, .1500, AW), (-.019, .1495, AW), (-.088, .1415, AW), (-.0965, .1375, AW), (-AF, .1290, AW), (-AF, .1110, AW), (-.0955, .1035, AW), (-.086, .1000, .838), (-.070, .1000, .826),
         (-.066, .0860, .820), (-.056, .0700, .812), (-.038, .0600, .804), (-.032, .0480, .800), (-.032, .0140, .800), (-.024, .0000, .793), (AF, .0000, .793)]
    o = barrido(K, P, [lambda p: (-p[2], p[0], p[1]), lambda p: (0, p[0], p[1])], piedra, 'alfeizar', inv=True, uv=.85, suave=48); K.espejo(o)
    V = [(-h, y, z) for y, z, h in P] + [(-h, AF, z) for y, z, h in P]; n = len(P)
    F = [(i, n + i, n + i + 1, i + 1) for i in range(1, n - 2)] + [(0, n + 1, 1), (n - 2, 2 * n - 2, n - 1)]
    o = K.pieza(V, F, piedra, uvs=[[(V[k][1], V[k][2]) for k in f] for f in F], nombre='testa', suave=48, detalle=CM, uv=.85); K.espejo(o)

    # ================= MARCO (jamba + medio umbral, a inglete) =================
    jamba = [lambda p: (-MW + p[0], p[1], ZC + .002), lambda p: (-MW + p[0], p[1], Z0 + p[0]), lambda p: (0, p[1], Z0 + p[0])]
    o = barrido(K, [(0, AF), (0, FM + .004)], jamba, piedra, 'mocheta', uv=.7, comp=.8); K.espejo(o)
    PM = [(0, FM + .004), (.004, FM), (.039, FM), (.043, FM + .004), (.043, .006), (.055, .006), (.055, .070)]
    o = barrido(K, PM, jamba, al_marco, 'marco', uv=1.05, comp=.8); K.espejo(o)

    # ================= HOJAS (un cuarto de textura: media hoja reflejada y repetida en el riel de atrás) =================
    lugares_hoja = [T(2 * CX) @ S, T(HA - .030, DY), T(0, DY) @ S]
    def media_hoja(o): K.P[o.name]['cop'] += lugares_hoja; return o
    x0 = HX0
    PH = [(0, HY + .022), (0, HY + .003), (.003, HY), (PB - .006, HY), (PB - .003, HY + .0025), (PB, HY + .012)]
    media_hoja(barrido(K, PH, [lambda p: (CX, p[1], ZC - p[0]), lambda p: (x0 + p[0], p[1], ZC - p[0]), lambda p: (x0 + p[0], p[1], ZH0 + p[0]), lambda p: (CX, p[1], ZH0 + p[0])], al_hoja, 'hoja', uv=1.0, comp=.8))
    # burlete de goma alrededor del vidrio
    PG = [(PB - .001, HY + .0095), (PB + .004, HY + .006), (PB + .010, HY + .011)]
    media_hoja(barrido(K, PG, [lambda p: (x0 + p[0], p[1], ZC - p[0]), lambda p: (x0 + p[0], p[1], ZH0 + p[0]), lambda p: (CX, p[1], ZH0 + p[0])], goma, 'burlete', det=CERCA, uv=.3, suave=60))
    # travesaño fino
    PT = [(HY + .012, .016), (HY + .0045, .016), (HY + .002, .0128), (HY + .002, -.0128), (HY + .0045, -.016), (HY + .012, -.016)]
    media_hoja(barrido(K, PT, [lambda p: (x0 + PB - .001, p[0], ZT + p[1]), lambda p: (CX, p[0], ZT + p[1])], al_trav, 'travesano', inv=True, uv=.8))
    # vidrios (un paño distinto por hoja: el reflejo sigue de una a la otra)
    gz0, gz1 = ZH0 + PB - .002, ZC - PB + .002
    for k, (xa, y) in enumerate(((HX0, HY + .012), (HX0 + HA - .030, HY + DY + .012))):
        a, b = xa + PB - .002, xa + HA - PB + .002; im = sombra_vidrio(vid, a, b, gz0, gz1)
        K.pieza([(a, y, gz0), (b, y, gz0), (b, y, gz1), (a, y, gz1)], [(0, 1, 2, 3)], K.lamina(im, rug=.06), uvs=[[(0, 0), (b - a, 0), (b - a, gz1 - gz0), (0, gz1 - gz0)]], cartel=[[(0, 0), (1, 0), (1, 1), (0, 1)]], nombre='vidrio%d' % k, detalle=TODOS, uv=.72)

    # cierre lateral (cuerpo y palanca) en el cruce, y uñeros en los parantes de afuera
    herraje = K.liso(0x3a3d41, rug=.45); gris = K.liso(0x9a9ea3, rug=.35, metal=.6)
    boton(K, (HX0 + HA - .026, HY, .80), .026, .120, .010, herraje, 'cierre')
    boton(K, (HX0 + HA - .026, HY - .010, .775), .013, .075, .008, gris, 'palanca')
    o = boton(K, (HX0 + .026, HY, .80), .018, .110, .004, herraje, 'unero'); K.copias(o, [(-2 * (HX0 + .026), DY, 0)])

    # ================= CORTINA DE ENROLLAR =================
    mp = K.lamina(persiana_img(), rug=.45)
    PP = []
    for k in range(5):
        z = ZC + .001 - k * .0408
        PP += [(.0030, z), (-.0050, z - .0085), (-.0070, z - .0240), (-.0030, z - .0365)]
    PP.append((.0030, PZ))
    o = barrido(K, PP, [lambda p: (-PW, p[0], p[1]), lambda p: (0, p[0], p[1])], mp, 'persiana', inv=True, uv=1.45, suave=50, cartel=lambda v: ((v[0] + PW) / (2 * PW), (v[2] - PZ) / (ZC + .001 - PZ))); K.espejo(o)
    # zócalo de aluminio con sus dos topes de goma
    PZc = [(.004, PZ + .001), (-.0100, PZ - .001), (-.0130, PZ - .005), (-.0130, 1.394), (-.0090, 1.390), (.006, 1.390)]
    o = barrido(K, PZc, [lambda p: (-PW, p[0], p[1]), lambda p: (0, p[0], p[1])], al_zoc, 'zocalo', inv=True, uv=.75); K.espejo(o)
    o = K.torno([(.0075, 0), (.0075, .005), (.0048, .008)], (-.60, -.012, 1.406), K.liso(0x7d8187, rug=.55), 8, rot=(90, 0, 0), nombre='tope', detalle=CERCA, uv=.8); sin_base(o); K.espejo(o)
    # tapas de desagüe del umbral
    y = FM
    V = [(-.292, y, .163), (-.228, y, .163), (-.228, y, .178), (-.292, y, .178), (-.286, y - .006, .165), (-.234, y - .006, .165), (-.236, y - .006, .174), (-.284, y - .006, .174)]
    F = [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    o = K.pieza(V, F, al_zoc, uvs=[[(V[k][0], V[k][2] + V[k][1]) for k in f] for f in F], nombre='desague', detalle=CERCA, uv=.9, suave=30); K.espejo(o)

    # ================= CAJÓN DE LA PERSIANA =================
    XT = .742  # el cuerpo llega hasta los testeros, que sobresalen 4 mm
    PC = [(-.030, AH), (-.0385, AH - .0018), (-.041, AH - .0065), (-.041, ZC + .0075), (-.0395, ZC + .0028), (-.035, ZC + .001), (AF, ZC + .001)]
    o = barrido(K, [(AF, AH)] + PC, [lambda p: (-XT, p[0], p[1]), lambda p: (0, p[0], p[1])], al_cajon, 'cajon', inv=True, uv=.95, suave=50); K.espejo(o)
    PE = [(AF, AH), (-.038, AH), (-.045, AH - .007), (-.045, ZC + .007), (-.038, ZC), (AF, ZC)]
    o = barrido(K, PE, [lambda p: (-MW, p[0], p[1]), lambda p: (-XT, p[0], p[1])], al_cajon, 'testero', inv=True, uv=.95, suave=40); K.espejo(o)
    for x, nom, giro in ((-MW, 'testa_fuera', False), (-XT, 'testa_dentro', True)):
        V = [(x, y_, z) for y_, z in PE]; F = [tuple(range(len(V)))]
        o = K.pieza(V, F, al_cajon, uvs=[[(V[k][1], V[k][2]) for k in f] for f in F], nombre=nom, detalle=CM if not giro else CERCA, uv=.8); orientar(o, (x + (1 if not giro else -1), 0, 1.7)); K.espejo(o)

    # ================= NIVEL LEJANO (armado aparte) =================
    lejano(K, piedra, al_marco, al_cajon, al_hoja)

    K.ao = .09; K.fuerza_ao = .85
    K.vista('cajon', (-1.45, -1.25, 1.30), (-.52, 0, 1.55), 30)
    K.vista('alfeizar', (-1.35, -1.20, -.20), (-.55, 0, .16), 30)
    K.vista('hojas', (.55, -1.55, 1.25), (-.02, 0, .95), 34)
    K.vista('costado', (1.9, -.95, .95), (.55, 0, .80), 40)

def lejano(K, piedra, al_marco, al_cajon, al_hoja):
    """nivel de lejos dibujado a mano: comparte los vidrios y agrega marcos planos"""
    def aparte(o, espejo=False):
        o.matrix_world = Matrix.Translation(LEJOS) @ o.matrix_world
        K.P[o.name]['cop'] = Lugares([T(-LEJOS.x)] + ([S @ T(-LEJOS.x)] if espejo else []))
    def liston(x0, x1, z0, z1, y, nom):
        aparte(plano(K, [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], al_hoja, nom, .3, LEJANO))
    y0, y1 = HY, HY + DY; xm = HX0 + HA; a = MW - .050; g = .008; zb = Z0 + .048
    liston(-a, HX0 + PB + g, zb, 1.39, y0, 'l_jamba_i'); liston(xm - PB - g, xm + .022, zb, 1.39, y0, 'l_cruce'); liston(HI - PB - g, a, zb, 1.39, y1, 'l_jamba_d')
    liston(HX0 + PB + g, xm - PB - g, zb, ZH0 + PB + g, y0, 'l_solera_i'); liston(xm, HI - PB - g, zb, ZH0 + PB + g, y1, 'l_solera_d')
    liston(HX0 + PB + g, xm - PB - g, ZT - .019, ZT + .019, y0, 'l_trav_i'); liston(xm, HI - PB - g, ZT - .019, ZT + .019, y1, 'l_trav_d')
    # cortina plana
    yp = -.006; q = [(-a, yp, 1.390), (a, yp, 1.390), (a, yp, ZC), (-a, yp, ZC)]
    aparte(plano(K, q, K.lamina(lejana_img(), rug=.45), 'l_cortina', .75, LEJANO, cartel=lambda p: ((p[0] + PW) / (2 * PW), (p[2] - 1.390) / (ZC - 1.390)), uvs=[(0, 0), (2 * a, 0), (2 * a, ZC - 1.39), (0, ZC - 1.39)]))
    # marco: canto, frente y contracara
    jamba = [lambda p: (-MW + p[0], p[1], ZC), lambda p: (-MW + p[0], p[1], Z0 + p[0]), lambda p: (0, p[1], Z0 + p[0])]
    aparte(barrido(K, [(0, AF), (0, FM)], jamba, piedra, 'l_mocheta', uv=.3, det=LEJANO, comp=.6), True)
    aparte(barrido(K, [(0, FM), (.050, FM), (.050, HY + .012)], jamba, al_marco, 'l_marco', uv=.4, det=LEJANO, comp=.6), True)
    PC = [(AF, AH), (-.045, AH), (-.045, ZC), (-.006, ZC)]
    aparte(barrido(K, PC, [lambda p: (-MW, p[0], p[1]), lambda p: (0, p[0], p[1])], al_cajon, 'l_cajon', inv=True, uv=.35, det=LEJANO), True)
    aparte(plano(K, [(-MW, -.045, ZC), (-MW, -.045, AH), (-MW, AF, AH), (-MW, AF, ZC)], al_cajon, 'l_testero', .3, LEJANO, uvs=[(0, 0), (0, .16), (.14, .16), (.14, 0)]), True)
    P = [(AF, .150, AW), (-AF, .136, AW), (-AF, .104, AW), (-.032, .000, .795), (AF, .000, .795)]
    aparte(barrido(K, P, [lambda p: (-p[2], p[0], p[1]), lambda p: (0, p[0], p[1])], piedra, 'l_alfeizar', inv=True, uv=.45, det=LEJANO, suave=30), True)
    V = [(-h, y, z) for y, z, h in P] + [(-h, AF, z) for y, z, h in P]; n = len(P); F = [(i, n + i, n + i + 1, i + 1) for i in range(1, n - 2)] + [(0, n + 1, 1), (n - 2, 2 * n - 2, n - 1)]
    aparte(K.pieza(V, F, piedra, uvs=[[(V[k][1], V[k][2]) for k in f] for f in F], nombre='l_testa', detalle=LEJANO, uv=.45, suave=30), True)

def boton(K, en, w, h, f, mat, nombre):
    """pieza chica apoyada en una cara que mira al frente: frente achaflanado y cuatro cantos (10 triángulos)"""
    x, y, z = en; a, b, c = w / 2, h / 2, min(w * .22, .004)
    V = [(x - a, y, z - b), (x + a, y, z - b), (x + a, y, z + b), (x - a, y, z + b), (x - a + c, y - f, z - b + c), (x + a - c, y - f, z - b + c), (x + a - c, y - f, z + b - c), (x - a + c, y - f, z + b - c)]
    F = [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return K.pieza(V, F, mat, uvs=[[(V[k][0], V[k][2] + V[k][1]) for k in fa] for fa in F], nombre=nombre, detalle=CERCA, uv=.9, suave=30)

def orientar(o, centro):
    c = Vector(centro); me = o.data
    if sum(p.area * p.normal.dot(p.center - c) for p in me.polygons) < 0: me.flip_normals()
    return o

def sin_base(o):
    bm = bmesh.new(); bm.from_mesh(o.data); b = min(v.co.z for v in bm.verts)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().z < b + 1e-5], context='FACES_ONLY'); bm.to_mesh(o.data); bm.free()
