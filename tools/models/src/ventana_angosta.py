# Ventana angosta de abrir: marco de aluminio blanco a inglete, banderola abatible arriba de un travesaño grueso,
# dos hojas de abrir con travesaño fino, tapajunta central, manija, bisagras y botaguas; alféizar y guardapolvo de
# revoque moldurados. Mismo estilo que ventana.py. La hoja derecha es la izquierda reflejada (comparte textura) y el
# nivel lejano está armado aparte (comparte los vidrios).
from kit import *
from PIL import Image, ImageDraw, ImageFilter

AW, AF, AH = .66, .10, 1.62                  # medio alféizar, medio fondo, alto total (la pared está en y=+AF)
MW, Z0, Z1 = .600, .110, 1.548               # medio marco, base y tope
FM = -.016                                   # cara de adelante del marco
HI, ZB, ZU = .550, .160, 1.498               # luz interior del marco
ZT, TT = 1.130, .0225                        # travesaño de la banderola y medio alto
PB = .055                                    # ancho de perfil de hoja
HY = FM + .007                               # cara de las hojas
ZH0, ZH1 = ZB + .003, ZT - TT - .002         # hojas
ZC0, ZC1 = ZT + TT + .002, ZU - .003         # banderola
XO, XI = -HI + .003, -.0015                  # bordes de la hoja izquierda
ZV = .545                                    # travesaño fino de las hojas
GY = .012                                    # plano del vidrio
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


def franja(N, v, a, b): return y_(N, N.rango(v, a - .0015, a + .0015, 0, 1), N.rango(v, b - .0015, b + .0015, 1, 0))
def mancha(N, p, x, z, w, h):
    """rectángulo de borde suave en el frente (sombra de contacto de un herraje)"""
    return y_(N, N.rango(N.mat('ABSOLUTE', N.mat('SUBTRACT', p[0], x)), w / 2 - .003, w / 2 + .004, 1, 0), N.rango(N.mat('ABSOLUTE', N.mat('SUBTRACT', p[2], z)), h / 2 - .003, h / 2 + .004, 1, 0))
def borde_hoja(N, p, z0, z1, f=.9):
    """sombra del encuentro con el marco sobre el canto de afuera de una hoja"""
    return y_(N, o_(N, N.rango(p[0], XO + .002, XO + .008, 1, 0), N.rango(p[2], z0 + .002, z0 + .008, 1, 0), N.rango(p[2], z1 - .008, z1 - .002, 0, 1)), f)

def revoque(K):
    def f(N):
        a = lin(0xe4e2dc); p = N.xyz(N.pos()); m = N.ruido(4, 5, .65); g = N.ruido(70, 3, .7); x = N.mat('ABSOLUTE', p[0])
        col = N.mezcla(N.rango(m, .32, .72, 0, .11), a, mezcla(a, (.05, .04, .02), .5)); col = N.mezcla(N.rango(g, .45, .75, 0, .05), col, mezcla(a, (0, 0, 0), .45))
        junta = y_(N, cerca_de(N, x, .31, .0018), N.rango(p[2], .2, .21, 1, 0), .6)
        got = y_(N, cerca_de(N, p[1], -.082, .0045), N.rango(p[2], .066, .062, 0, 1), N.rango(p[2], .048, .053, 0, 1))
        chorro = y_(N, N.rango(N.ruido(1, 3, .6, 0, N.coord((26, 26, 2.2))), .5, .72), N.rango(x, .46, .62), N.rango(p[2], .062, .047, 0, 1))
        col = N.mezcla(N.mat('MULTIPLY', chorro, .4), col, lin(0x9a968b)); col = N.mezcla(N.mat('MULTIPLY', o_(N, junta, got), .75), col, lin(0x8f8c83))
        col = N.mezcla(N.mat('MULTIPLY', N.borde(.005), .3), col, mezcla(a, (1, 1, 1), .45))
        # canto matado en las testas: un filo claro donde dobla la moldura
        testa = o_(N, y_(N, N.rango(x, AW - .007, AW - .002, 0, 1), N.rango(p[2], .2, .21, 1, 0)), y_(N, N.rango(x, .633, .638, 0, 1), N.rango(p[2], 1.58, 1.59, 0, 1)))
        col = N.mezcla(N.mat('MULTIPLY', testa, .45), col, mezcla(a, (1, 1, 1), .6))
        # sombra bajo la nariz del alféizar y bajo el vuelo del guardapolvo
        bajo = y_(N, N.rango(p[2], .057, .063, 1, 0), N.rango(p[2], .000, .062, .5, 1))
        arr = y_(N, N.rango(p[2], 1.50, 1.53, 0, 1), N.rango(p[2], 1.585, 1.590, 1, 0))
        col = N.mezcla(N.mat('MULTIPLY', o_(N, bajo, arr), .5), col, lin(0x77736a))
        col = N.mezcla(N.mat('MULTIPLY', y_(N, cerca_de(N, p[2], .060, .006), N.rango(p[1], -.075, -.065, 0, 1)), .5), col, lin(0x615e57))
        # piedra del alféizar: más cálida y moteada que el aluminio
        col = N.mezcla(N.mat('MULTIPLY', N.rango(p[2], .12, .13, 1, 0), N.rango(N.ruido(22, 3, .6), .35, .68, .18, .46)), col, lin(0xaea48f))
        sello = o_(N, y_(N, cerca_de(N, p[2], Z0, .005), cerca_de(N, p[1], FM, .012), N.rango(x, MW - .005, MW + .01, 1, 0)), y_(N, cerca_de(N, p[2], Z1 - .001, .005), N.rango(p[1], -.035, -.02, 0, 1)))
        col = N.mezcla(N.mat('MULTIPLY', sello, .75), col, lin(0x6d6b66))
        return dict(color=col, rug=.85, relieve=N.mat('ADD', g, m), prof=.0009)
    return K.material('alfeizar', f)

# ---------- imágenes ----------
EP = 340                                     # px por metro
def vidrio_img():
    """reflejo del cielo y de la vereda de enfrente, y visillos claros adentro (todo el paño, x=±HI, z=ZB..ZU)"""
    W, H = round(2 * HI * EP), round((ZU - ZB) * EP); X = lambda x: (x + HI) * EP; Y = lambda z: H - (z - ZB) * EP
    paradas = [(0, (38, 52, 66)), (.34, (44, 63, 82)), (.62, (72, 104, 134)), (1, (126, 160, 190))]
    col = Image.new('RGB', (1, H))
    for j in range(H):
        t = 1 - j / (H - 1)
        for (a, ca), (b, cb) in zip(paradas, paradas[1:]):
            if a <= t <= b: col.putpixel((0, j), tuple(round(ca[k] + (cb[k] - ca[k]) * (t - a) / (b - a)) for k in range(3))); break
    im = col.resize((W, H)).convert('RGBA')
    # visillos recogidos a los costados de las hojas, ceñidos con alzapaño
    capa = Image.new('RGBA', (W, H), 0); d = ImageDraw.Draw(capa)
    for lado, borde in ((-1, .22), (1, .19)):
        for i in range(int(borde * EP)):
            u = i / EP; pl = .5 + .5 * cos(u * 2 * pi / .052 + (.8 if lado > 0 else 0)); xx = X(lado * (HI - .03 - u))
            for j in range(int(Y(ZT)), H, 2):
                z = ZB + (H - j) / EP; cin = 1 - .45 * math.exp(-((z - .56) / .2) ** 2)
                if u < borde * cin:
                    k = .55 + .45 * pl; d.line((xx, j, xx, j + 2), fill=(int(208 * k), int(200 * k), int(182 * k), int((165 - 55 * (u / borde) ** 3) * min(1, (borde * cin - u) / .025 + .25))))
        xa, xb = sorted((X(lado * (HI - .03)), X(lado * (HI - .03 - borde * .57))))
        d.rounded_rectangle((xa, Y(.575), xb, Y(.548)), 4, fill=(128, 124, 112, 180))
    im = Image.alpha_composite(im, capa.filter(ImageFilter.GaussianBlur(1.0)))
    capa = Image.new('RGBA', (W, H), 0); d = ImageDraw.Draw(capa)          # reflejos en diagonal
    d.polygon([(X(-.52), Y(.42)), (X(-.10), Y(1.50)), (X(.12), Y(1.50)), (X(-.38), Y(.24))], fill=(205, 228, 245, 40))
    d.polygon([(X(-.30), Y(.16)), (X(.22), Y(1.50)), (X(.28), Y(1.50)), (X(-.25), Y(.16))], fill=(215, 235, 250, 34))
    d.polygon([(X(.10), Y(.16)), (X(.52), Y(1.15)), (X(.52), Y(.90)), (X(.21), Y(.16))], fill=(195, 220, 240, 26))
    im = Image.alpha_composite(im, capa.filter(ImageFilter.GaussianBlur(3)))
    capa = Image.new('RGBA', (W, H), 0); d = ImageDraw.Draw(capa)          # nubes
    for cx, cz, rx, rz, al in ((-.26, .93, .17, .040, 40), (-.15, .96, .10, .045, 36), (.28, 1.33, .15, .035, 40), (.37, 1.355, .09, .035, 32)):
        d.ellipse((X(cx - rx), Y(cz + rz), X(cx + rx), Y(cz - rz)), fill=(196, 214, 230, al))
    im = Image.alpha_composite(im, capa.filter(ImageFilter.GaussianBlur(9)))
    capa = Image.new('RGBA', (W, H), 0); d = ImageDraw.Draw(capa); x = -HI  # techos de enfrente
    for w, h in ((.19, .40), (.11, .49), (.22, .33), (.15, .45), (.11, .37), (.21, .47), (.15, .35)):
        d.rectangle((X(x), Y(h), X(x + w), H), fill=(16, 24, 32, 88)); x += w
    return Image.alpha_composite(im, capa.filter(ImageFilter.GaussianBlur(4))).convert('RGB')

def sombra_vidrio(im, x0, x1, z0, z1):
    """recorta un paño y le pinta la sombra del perfil"""
    c = im.crop((round((x0 + HI) * EP), round(im.height - (z1 - ZB) * EP), round((x1 + HI) * EP), round(im.height - (z0 - ZB) * EP))).convert('RGBA')
    s = Image.new('RGBA', c.size, 0); d = ImageDraw.Draw(s); w, h = c.size
    d.rectangle((0, 0, w, int(.022 * EP)), fill=(0, 0, 0, 110)); d.rectangle((0, 0, int(.014 * EP), h), fill=(0, 0, 0, 70))
    c = Image.alpha_composite(c, s.filter(ImageFilter.GaussianBlur(3))); ImageDraw.Draw(c).rectangle((0, 0, w - 1, h - 1), outline=(22, 24, 27), width=max(2, int(.008 * EP)))
    return c.convert('RGB')

def vidrio(K, vid, a, b, z0, z1, nom):
    K.pieza([(a, GY, z0), (b, GY, z0), (b, GY, z1), (a, GY, z1)], [(0, 1, 2, 3)], K.lamina(sombra_vidrio(vid, a, b, z0, z1), rug=.06), uvs=[[(0, 0), (b - a, 0), (b - a, z1 - z0), (0, z1 - z0)]], cartel=[[(0, 0), (1, 0), (1, 1), (0, 1)]], nombre=nom, detalle=TODOS, uv=.75)

def moldura(K, P, mat, nombre, uv, det=CM, suave=48):
    """moldura horizontal con testas: P = [(y, z, medio ancho)] desde la pared (arriba) hasta la pared (abajo)"""
    o = barrido(K, P, [lambda p: (-p[2], p[0], p[1]), lambda p: (0, p[0], p[1])], mat, nombre, inv=True, uv=uv, det=det, suave=suave); K.espejo(o)
    n = len(P); V = [(-h, y, z) for y, z, h in P]
    t = K.pieza(V, [tuple(range(n))], mat, uvs=[[(y, z) for y, z, h in P]], nombre=nombre + '_testa', suave=suave, detalle=det, uv=uv)
    orientar(t, (0, 0, sum(q[1] for q in P) / n)); K.espejo(t)
    return o, t

def modelo(K):
    blanco = 0xf4f4f2
    al_marco = pintado(K, 'alu_marco', blanco, lineas=lambda N, p: o_(N, inglete(N, p, -MW, Z0), y_(N, o_(N, y_(N, franja(N, p[0], -HI - .007, -HI + .002), N.rango(p[2], ZB - .008, ZB, 0, 1)), y_(N, o_(N, franja(N, p[2], ZB - .007, ZB + .002), franja(N, p[2], ZU - .002, ZU + .007)), N.rango(p[0], -HI - .008, -HI, 0, 1))), .55)))
    al_hoja = pintado(K, 'alu_hoja', blanco, .3, lineas=lambda N, p: o_(N, inglete(N, p, XO, ZH0, 1, PB + .001), inglete(N, p, XO, ZH1, -1, PB + .001), borde_hoja(N, p, ZH0, ZH1),
        y_(N, o_(N, mancha(N, p, XO + .006, ZH0 + .125, .034, .092), mancha(N, p, XO + .006, ZH1 - .135, .034, .092)), .5)))
    al_band = pintado(K, 'alu_band', blanco, .3, lineas=lambda N, p: o_(N, inglete(N, p, XO, ZC0, 1, PB - .008), inglete(N, p, XO, ZC1, -1, PB - .008), borde_hoja(N, p, ZC0, ZC1),
        y_(N, o_(N, mancha(N, p, 0, ZC1 - .025, .118, .036), mancha(N, p, -.36, ZC0 + .001, .084, .030)), .55)))
    al_liso = pintado(K, 'alu_liso', blanco, .32)
    al_tapa = pintado(K, 'alu_tapa', 0xe9e9e5, .34, lineas=lambda N, p: N.mat('MULTIPLY', o_(N, N.rango(N.mat('ABSOLUTE', p[0]), .0095, .0135, 0, 1), y_(N, cerca_de(N, p[0], .008, .003), .5)), .6))
    al_gota = pintado(K, 'alu_gota', 0xd4d4ce, .38)
    # tapitas de desagüe: la ranura oscura abajo
    al_des = pintado(K, 'alu_desague', 0xdcdcd6, .38, lineas=lambda N, p: y_(N, N.rango(p[2], Z0 + .0215, Z0 + .0235, 1, 0), N.rango(N.mat('ABSOLUTE', p[0]), .278, .282, 0, 1), N.rango(N.mat('ABSOLUTE', p[0]), .318, .322, 1, 0)))
    # bisagras: la ranura entre los dos nudillos
    bis = K.material('bisagra', lambda N: (lambda p: dict(color=N.mezcla(o_(N, cerca_de(N, p[2], ZH0 + .13, .003), cerca_de(N, p[2], ZH1 - .13, .003), cerca_de(N, N.mat('ABSOLUTE', p[0]), .36, .003)), lin(0xa4a9ad), lin(0x35383b)), rug=.3, metal=.55))(N.xyz(N.pos())))
    goma = K.goma(0x24262a); piedra = revoque(K); fondo = K.liso(0x2c2f33, rug=.8)
    herraje = K.liso(0x3a3d41, rug=.45); gris = K.liso(0xb9bdc0, rug=.34, metal=.55)
    vid = vidrio_img()

    # ================= ALFÉIZAR y GUARDAPOLVO =================
    moldura(K, [(AF, .1100, AW), (-.019, .1095, AW), (-.088, .1015, AW), (-.0965, .0975, AW), (-AF, .0890, AW), (-AF, .0710, AW), (-.0955, .0635, AW), (-.086, .0600, .648), (-.070, .0600, .636),
                (-.066, .0480, .632), (-.052, .0340, .626), (-.038, .0270, .622), (-.034, .0180, .620), (-.034, .0040, .620), (-.029, .0000, .616), (AF, .0000, .616)], piedra, 'alfeizar', .9)
    moldura(K, [(AF, AH, .640), (-.066, 1.6130, .640), (-.074, 1.6090, .640), (-.076, 1.6030, .640), (-.076, 1.5900, .640), (-.070, 1.5865, .636), (-.056, 1.5840, .628),
                (-.040, 1.5700, .618), (-.030, 1.5560, .610), (-.030, 1.5460, .610), (AF, 1.5460, .610)], piedra, 'guardapolvo', .85)

    # ================= MARCO =================
    jamba = [lambda p: (0, p[1], Z1 - p[0]), lambda p: (-MW + p[0], p[1], Z1 - p[0]), lambda p: (-MW + p[0], p[1], Z0 + p[0]), lambda p: (0, p[1], Z0 + p[0])]
    o = barrido(K, [(0, AF), (0, FM + .004)], jamba[1:3], piedra, 'mocheta', uv=.55); K.espejo(o)
    o = barrido(K, [(0, FM + .004), (.004, FM), (.043, FM), (.047, FM + .003), (.050, FM + .008), (.050, .020)], jamba, al_marco, 'marco', uv=1.05); K.espejo(o)
    # fondo oscuro detrás de las juntas
    o = plano(K, [(-HI, .019, ZB), (0, .019, ZB), (0, .019, ZU), (-HI, .019, ZU)], fondo, 'fondo', .1); K.espejo(o)
    # travesaño de la banderola (con su canal de goterón)
    PT = [(.020, TT), (FM + .001, TT), (FM - .004, TT - .005), (FM - .004, -TT + .008), (FM - .008, -TT + .004), (FM - .006, -TT), (.020, -TT)]
    o = barrido(K, PT, [lambda p: (-HI, p[0], ZT + p[1]), lambda p: (0, p[0], ZT + p[1])], al_liso, 'travesano', inv=True, uv=.9); K.espejo(o)

    # ================= HOJAS DE ABRIR (la derecha es la izquierda reflejada) =================
    def par(o): K.espejo(o); return o
    PH = [(0, .019), (0, HY + .003), (.003, HY), (PB - .008, HY), (PB - .004, HY + .003), (PB, GY)]
    par(barrido(K, PH, [lambda p: (XI, p[1], ZH1 - p[0]), lambda p: (XO + p[0], p[1], ZH1 - p[0]), lambda p: (XO + p[0], p[1], ZH0 + p[0]), lambda p: (XI, p[1], ZH0 + p[0])], al_hoja, 'hoja'))
    # montante del encuentro
    par(barrido(K, [(GY, -PB), (HY + .0025, -PB + .004), (HY - .0006, -PB + .008), (HY - .0006, 0)], [lambda p: (XI + p[1], p[0], ZH0 + PB - .008), lambda p: (XI + p[1], p[0], ZH1 - PB + .008)], al_hoja, 'encuentro', inv=True))
    PG = [(PB - .001, GY - .002), (PB + .004, GY - .006), (PB + .010, GY - .001)]
    gx0, gx1 = XO + PB, XI - PB
    par(barrido(K, PG, [lambda p: (gx1 + PB - p[0], p[1], ZH1 - p[0]), lambda p: (XO + p[0], p[1], ZH1 - p[0]), lambda p: (XO + p[0], p[1], ZH0 + p[0]), lambda p: (gx1 + PB - p[0], p[1], ZH0 + p[0])], goma, 'burlete', det=CERCA, uv=.3, suave=60))
    PF = [(GY, .014), (HY + .006, .014), (HY + .003, .011), (HY + .003, -.011), (HY + .006, -.014), (GY, -.014)]
    par(barrido(K, PF, [lambda p: (gx0 - .001, p[0], ZV + p[1]), lambda p: (gx1 + .001, p[0], ZV + p[1])], al_liso, 'fino', inv=True, uv=.8))
    vidrio(K, vid, gx0 - .002, gx1 + .002, ZH0 + PB - .002, ZH1 - PB + .002, 'vidrio_i')
    vidrio(K, vid, -gx1 - .002, -gx0 + .002, ZH0 + PB - .002, ZH1 - PB + .002, 'vidrio_d')
    # botaguas en el zócalo de cada hoja
    zb = ZH0 + .012
    PB_ = [(HY, zb + .030), (HY - .018, zb + .012), (HY - .019, zb + .006), (HY - .016, zb + .003), (HY, zb)]
    xa, xb = XO + .012, XI - .018
    par(barrido(K, PB_, [lambda p: (xa, p[0], p[1]), lambda p: (xb, p[0], p[1])], al_gota, 'botagua', inv=True, uv=.9, det=CM))
    for x, nom in ((xa, 'bota_a'), (xb, 'bota_b')):
        t = K.pieza([(x, y, z) for y, z in PB_], [tuple(range(len(PB_)))], al_gota, uvs=[[(y, z) for y, z in PB_]], nombre=nom, detalle=CERCA, uv=.8); orientar(t, ((xa + xb) / 2, HY - .008, zb + .012)); par(t)
    # tapajunta central y manija (va sobre la hoja derecha)
    boton(K, (0, HY, (ZH0 + ZH1) / 2), .030, ZH1 - ZH0 - .004, .008, al_tapa, 'tapajunta', CM)
    boton(K, (.036, HY, .694), .032, .092, .008, gris, 'roseta')
    boton(K, (.036, HY - .008, .706), .016, .030, .016, herraje, 'cuello')
    o = K.cil(.0105, .128, (.036, HY - .030, .590), herraje, seg=6, b=0, nombre='manija', detalle=CM, uv=2.2, suave=62)
    # bisagras
    o = K.cil(.0095, .082, (XO + .002, HY - .007, ZH0 + .089), bis, seg=6, b=0, nombre='bisagra', detalle=CERCA, uv=2.2, suave=62); K.copias(o, [(0, 0, ZH1 - ZH0 - .26)]); K.espejo(o)

    # tapitas de desagüe del marco
    o = boton(K, (-.30, FM, Z0 + .024), .058, .016, .005, al_des, 'desague'); K.copias(o, [(.60, 0, 0)])

    # ================= BANDEROLA (abatible) =================
    pb = PB - .009
    PC = [(0, .019), (0, HY + .003), (.003, HY), (pb - .008, HY), (pb - .004, HY + .003), (pb, GY)]
    o = barrido(K, PC, [lambda p: (0, p[1], ZC1 - p[0]), lambda p: (XO + p[0], p[1], ZC1 - p[0]), lambda p: (XO + p[0], p[1], ZC0 + p[0]), lambda p: (0, p[1], ZC0 + p[0])], al_band, 'banderola'); K.espejo(o)
    PG = [(pb - .001, GY - .002), (pb + .004, GY - .006), (pb + .010, GY - .001)]
    o = barrido(K, PG, [lambda p: (0, p[1], ZC1 - p[0]), lambda p: (XO + p[0], p[1], ZC1 - p[0]), lambda p: (XO + p[0], p[1], ZC0 + p[0]), lambda p: (0, p[1], ZC0 + p[0])], goma, 'burlete_b', det=CERCA, uv=.3, suave=60); K.espejo(o)
    vidrio(K, vid, XO + pb - .002, -XO - pb + .002, ZC0 + pb - .002, ZC1 - pb + .002, 'vidrio_b')
    boton(K, (0, HY, ZC1 - .021), .105, .024, .010, herraje, 'pestillo')
    boton(K, (0, HY - .010, ZC1 - .030), .022, .026, .010, gris, 'tirador')
    o = K.cil(.0085, .072, (-.396, HY - .006, ZC0 + .003), bis, eje='X', seg=6, b=0, nombre='bisagra_b', detalle=CERCA, uv=2.2, suave=62); K.copias(o, [(.72, 0, 0)])

    # ================= NIVEL LEJANO (armado aparte) =================
    # de lejos las juntas entre marco, hojas y travesaño van dibujadas en el plano blanco
    ax = lambda N, p: N.mat('ABSOLUTE', N.mat('SUBTRACT', p[0], LEJOS.x))
    al_lejos = pintado(K, 'alu_lejos', blanco, .34, lineas=lambda N, p: o_(N,
        y_(N, o_(N, cerca_de(N, p[2], ZT - TT - .006, .011), cerca_de(N, p[2], ZT + TT + .004, .010), cerca_de(N, p[2], ZB + .006, .010), cerca_de(N, p[2], ZU - .006, .010),
            y_(N, cerca_de(N, ax(N, p), .016, .008), N.rango(p[2], ZT - .03, ZT - .02, 1, 0)), cerca_de(N, ax(N, p), HI - .007, .010)), 1),
        mancha(N, p, LEJOS.x + .036, .655, .034, .140), mancha(N, p, LEJOS.x, ZC1 - .022, .12, .036)))
    lejano(K, piedra, al_liso, al_lejos)

    K.ao = .09; K.fuerza_ao = .85
    K.vista('frente', (0, -3.3, .82), (0, 0, .81), 30)
    K.vista('herrajes', (.50, -.90, 1.00), (-.01, 0, .77), 34)
    K.vista('alfeizar', (-1.15, -1.00, -.12), (-.42, 0, .15), 30)
    K.vista('banderola', (-.85, -1.20, 1.15), (-.22, 0, 1.38), 32)

def lejano(K, piedra, al, al_f):
    """de lejos: un plano blanco detrás de los vidrios hace de carpintería; marco y molduras simplificados"""
    def aparte(o, espejo=False):
        o.matrix_world = Matrix.Translation(LEJOS) @ o.matrix_world
        K.P[o.name]['cop'] = Lugares([T(-LEJOS.x)] + ([S @ T(-LEJOS.x)] if espejo else []))
    def liston(x0, x1, z0, z1, y, nom, m, uv):
        aparte(plano(K, [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], m, nom, uv, LEJANO))
    liston(-HI, HI, ZB, ZU, GY + .002, 'l_fondo', al_f, .5)
    liston(XO + PB - .004, -XO - PB + .004, ZV - .014, ZV + .014, HY, 'l_fino', al, .35)
    jamba = [lambda p: (0, p[1], Z1 - p[0]), lambda p: (-MW + p[0], p[1], Z1 - p[0]), lambda p: (-MW + p[0], p[1], Z0 + p[0]), lambda p: (0, p[1], Z0 + p[0])]
    aparte(barrido(K, [(0, AF), (0, FM), (.050, FM), (.050, GY + .002)], jamba, al, 'l_marco', uv=.4, det=LEJANO), True)
    def mold(P, nom, testa):
        aparte(barrido(K, P, [lambda p: (-p[2], p[0], p[1]), lambda p: (0, p[0], p[1])], piedra, nom, inv=True, uv=.45, det=LEJANO, suave=30), True)
        t = K.pieza([(-P[i][2], P[i][0], P[i][1]) for i in testa], [tuple(range(len(testa)))], piedra, uvs=[[(P[i][0], P[i][1]) for i in testa]], nombre=nom + '_t', detalle=LEJANO, uv=.45, suave=30)
        orientar(t, (0, 0, P[0][1] - .03)); aparte(t, True)
    mold([(AF, .110, AW), (-AF, .096, AW), (-AF, .064, AW), (-.034, .000, .620), (AF, .000, .620)], 'l_alfeizar', range(5))
    mold([(AF, AH, .640), (-.076, 1.607, .640), (-.076, 1.588, .640), (-.030, 1.546, .610), (AF, 1.546, .610)], 'l_guarda', range(5))

def boton(K, en, w, h, f, mat, nombre, det=CERCA):
    """pieza chica apoyada en una cara que mira al frente: frente achaflanado y cuatro cantos (10 triángulos)"""
    x, y, z = en; a, b, c = w / 2, h / 2, min(w * .22, .004)
    V = [(x - a, y, z - b), (x + a, y, z - b), (x + a, y, z + b), (x - a, y, z + b), (x - a + c, y - f, z - b + c), (x + a - c, y - f, z - b + c), (x + a - c, y - f, z + b - c), (x - a + c, y - f, z + b - c)]
    F = [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return K.pieza(V, F, mat, uvs=[[(V[k][0], V[k][2] + V[k][1]) for k in fa] for fa in F], nombre=nombre, detalle=det, uv=1.8, suave=30)

def orientar(o, centro):
    c = Vector(centro); me = o.data
    if sum(p.area * p.normal.dot(p.center - c) for p in me.polygons) < 0: me.flip_normals()
    return o

