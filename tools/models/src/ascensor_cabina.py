# Cabina de ascensor (interior): paños de acero cepillado con juntas, zócalo de madera bajo pasamanos, espejo atrás,
# cielorraso con panel luminoso, piso de goma con tachas, botonera con botones en relieve. Abierta en -Y.
# Se ve desde ADENTRO: las caras de afuera son chapas planas casi sin textura; todo lo repetido comparte textura.
from kit import *
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import random

IX, YB, YF = .81, .76, -.76      # semiancho interior, fondo interior, cara interior de los retornos del frente
EX, EY, H = .85, .80, 2.5        # medidas exteriores
ZP, ZT = .03, 2.42               # piso terminado y cielorraso
L = .48                          # media luz de la puerta
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

def modelo(K):
    K.fuerza_ao = .5; K.ao = .22

    def inox(nombre, c, rug, raya=.13, metal=.7, brillo_techo=.07):
        """acero inoxidable: cepillado vertical visible, manchas de reflejo anchas y algo de luz bajo el cielorraso"""
        def f(N):
            a = lin(c); P = N.xyz(N.pos())
            cep = N.ruido(1, 3, .65, 0, N.coord((80, 80, 1.2))); ancho = N.ruido(1, 2, .5, 0, N.coord((5, 5, .5)))
            col = N.mezcla(N.rango(cep, .32, .68, 0, raya), a, mezcla(a, (0, 0, 0), .5))
            col = N.mezcla(N.rango(ancho, .32, .7, 0, .28), col, mezcla(a, (1, 1, 1), .45))
            col = N.mezcla(N.rango(P[2], .2, 1.1, .35, 0), col, mezcla(a, (0, 0, 0), .45))
            return dict(color=col, rug=N.rango(cep, .3, .7, rug - .05, rug + .08), metal=metal, luz=N.rango(P[2], 1.3, 2.4, 0, brillo_techo))
        return K.material(nombre, f)
    acero = inox('inox_pano', 0xc2beb6, .36)
    aceroM = inox('inox_marco', 0xd6d4cf, .22, .1)
    aceroE = inox('inox_frente', 0xb4b2ad, .42, .14, .6, 0)
    alu = K.metal('aluminio', eje='X'); cromo = K.metal('cromo')
    mad = K.madera(0x9a6a3c, eje='Z', brillo=.34)
    junta = K.liso(0x57585a, .65, metal=.4)
    exterior = K.liso(0x8d9196, .6, metal=.4)
    blanco = K.liso(0xeceae4, .55)
    negro = K.plastico(0x1d1f22, brillo=.3)

    def cara(v, mat, uv=1, **kw):
        """cuadrilátero suelto (antihorario visto desde el lado visible)"""
        a, b, c = Vector(v[0]), Vector(v[1]), Vector(v[2]); U_ = (b - a).normalized(); n = U_.cross(c - a).normalized(); W = n.cross(U_)
        return K.pieza(v, [tuple(range(len(v)))], mat, uv=uv, uvs=[[((Vector(p) - a).dot(U_), (Vector(p) - a).dot(W)) for p in v]], **kw)

    def pano(w, h, t, c, mat, pos, rz, lugares=(), plano=False, **kw):
        """paño plegado: frente a t de la pared con chaflán c. pos = (x, y, z0) sobre la pared; rz: 0 mira a -Y, 90 a +X, -90 a -X, 180 a +Y.
        lugares = [(pos, rz)] donde se repite compartiendo textura"""
        x = w / 2
        V = [(-x, 0, 0), (x, 0, 0), (x, 0, h), (-x, 0, h), (-x + c, -t, c), (x - c, -t, c), (x - c, -t, h - c), (-x + c, -t, h - c)]
        F = [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        if plano: V = [(vx, -t, vz) for vx, _, vz in V[:4]]; F = [(0, 1, 2, 3)]
        o = K.pieza(V, F, mat, pos, (0, 0, rz), uvs=[[(V[i][0], V[i][2]) for i in f] for f in F], suave=20, **kw)
        for p, r in lugares:
            d = Vector(p) - Matrix.Rotation(radians(r - rz), 3, 'Z') @ Vector(pos); K.copias(o, [(tuple(d), r - rz)])
        return o

    # ---------- exterior (no se ve: chapa plana) ----------
    for s in (-1, 1):
        v = [(s * EX, -EY, 0), (s * EX, EY, 0), (s * EX, EY, H), (s * EX, -EY, H)]
        cara(v if s > 0 else v[::-1], exterior, .05, nombre='ext_lado')
    cara([(EX, EY, 0), (-EX, EY, 0), (-EX, EY, H), (EX, EY, H)], exterior, .05, nombre='ext_fondo')
    cara([(-EX, -EY, H), (EX, -EY, H), (EX, EY, H), (-EX, EY, H)], exterior, .05, nombre='ext_techo')

    # ---------- fondo de las juntas ----------
    o = cara([(-IX, YF, ZP), (-IX, YB, ZP), (-IX, YB, ZT), (-IX, YF, ZT)], junta, .08, nombre='pared'); K.espejo(o)
    cara([(-IX, YB, ZP), (IX, YB, ZP), (IX, YB, ZT), (-IX, YB, ZT)], junta, .08, nombre='pared_f')

    # ---------- paños: acero arriba, madera abajo (3 por pared, comparten textura) ----------
    W = .502; P = .508
    lug = lambda z, i0: [((-IX, i * P, z), 90) for i in (-1, 0, 1)] + [((IX, i * P, z), -90) for i in (-1, 0, 1)] + [((i * P, YB, z), 0) for i in (-1, 0, 1)]
    z0, zh = .862, ZT - .014 - .862
    a = lug(z0, 0); pano(W, zh, .007, .004, acero, a[1][0], 90, [a[i] for i in (0, 2, 3, 4, 5, 6, 7, 8)], nombre='pano', plano=True)
    a = lug(ZP + .085, 0)
    pano(W, .705, .009, .003, mad, a[1][0], 90, [a[i] for i in (0, 2, 4, 7)], nombre='tabla_a', uv=1.1, plano=True)
    pano(W, .705, .009, .003, mad, a[3][0], -90, [a[i] for i in (5, 6, 8)], nombre='tabla_b', uv=1.1, plano=True)
    # zócalo, tapajunta y cornisa (una pieza por pared, textura compartida)
    for z, h, t, m, n, det in ((ZP, .08, .013, aceroM, 'zocalo', 3), (.822, .036, .018, aceroM, 'tapajunta', 3), (ZT - .012, .012, .016, aceroM, 'cornisa', 0)):
        pano(1.52, h, t, .004, m, (-IX, 0, z), 90, [((IX, 0, z), -90), ((0, YB, z), 0)], nombre=n, detalle=det, uv=.5)
    # esquineros del fondo
    e = .048
    pf = [(IX - e, YB), (IX - e + .006, YB - .018), (IX - .018, YB - e + .006), (IX, YB - e)]
    V = [(-x, y, z) for z in (ZP, ZT) for x, y in pf]; F = [(i + 1, i, i + 4, i + 5) for i in range(3)]
    s = [0, .019, .048, .067]
    o = K.pieza(V, F, aceroM, uvs=[[(s[i % 4], V[i][2]) for i in f] for f in F], suave=50, nombre='esquinero', uv=.6)
    K.espejo(o)

    # ---------- piso de goma con tachas redondas (un cuarto, repetido) ----------
    S = 620; w, h = int(.81 * S), int(.76 * S)
    im = Image.new('RGB', (w, h), (78, 76, 73)); d = ImageDraw.Draw(im); R = random.Random(3)
    for _ in range(9000): x, y = R.randrange(w), R.randrange(h); g = R.choice((68, 73, 82, 86)); d.rectangle((x, y, x + 1, y + 1), fill=(g + 2, g, g - 3))
    px, py = w / 8, h / 8; r = px * .33
    for i in range(8):
        for j in range(8):
            x, y = (i + .5) * px, (j + .5) * py
            d.ellipse((x - r - 4, y - r - 4, x + r + 4, y + r + 4), fill=(42, 41, 40))
            d.ellipse((x - r, y - r, x + r, y + r), fill=(146, 143, 136))
            d.ellipse((x - r + 3, y - r + 3, x + r - 3, y + r - 3), fill=(106, 103, 98))
    piso = K.cartel(im, .81, .76, (-.405, -.38, ZP), rot=(-90, 0, 0), rug=.72, nombre='piso', uv=1.15)
    K.espejo(piso, 'X'); K.espejo(piso, 'Y')   # espejado: la sombra de las paredes queda contra las paredes

    # ---------- frente: retornos, cabezal y jambas ----------
    o = cara([(-L, -EY, 0), (-L, -EY, 2.1), (-EX, -EY, 2.1), (-EX, -EY, 0)], aceroE, .5, nombre='frente'); K.espejo(o)
    cara([(-EX, -EY, 2.1), (EX, -EY, 2.1), (EX, -EY, H), (-EX, -EY, H)], aceroE, .35, nombre='frente_sup')
    o = cara([(-L, YF, ZP), (-IX, YF, ZP), (-IX, YF, ZT), (-L, YF, ZT)], acero, .75, nombre='retorno'); K.espejo(o)
    cara([(L, YF, 2.1), (-L, YF, 2.1), (-L, YF, ZT), (L, YF, ZT)], acero, .5, nombre='dintel')
    o = cara([(-L, -EY, 0), (-L, YF, 0), (-L, YF, 2.1), (-L, -EY, 2.1)], aceroM, .8, nombre='jamba'); K.espejo(o)
    cara([(-L, -EY, 2.1), (-L, YF, 2.1), (L, YF, 2.1), (L, -EY, 2.1)], aceroM, .5, nombre='bajo_dintel')

    # ---------- umbral de aluminio con dos guías ----------
    pu = [(-EY, 0), (-EY, .034), (-.784, .038), (-.776, .038), (-.774, .030), (-.762, .030), (-.760, .038), (-.730, .038), (-.728, .030), (-.716, .030), (-.714, .038), (-.700, .038), (-.690, .030)]
    V = [(x, y, z) for x in (-L, L) for y, z in pu]; n = len(pu); F = [(i, n + i, n + i + 1, i + 1) for i in range(n - 1)]
    s = [0]
    for a_, b_ in zip(pu, pu[1:]): s.append(s[-1] + hypot(b_[0] - a_[0], b_[1] - a_[1]))
    K.pieza(V, F, alu, uvs=[[(V[i][0], s[i % n]) for i in f] for f in F], suave=25, nombre='umbral', uv=.6)

    # ---------- espejo con marco ----------
    w, h = 496, 480
    im = Image.new('RGB', (w, h)); d = ImageDraw.Draw(im)
    for y in range(h): t = y / h; d.line((0, y, w, y), fill=(int(214 - 40 * t), int(218 - 42 * t), int(219 - 44 * t)))
    br = Image.new('L', (w, h), 0); d = ImageDraw.Draw(br)
    d.polygon([(70, h), (150, h), (390, 0), (310, 0)], fill=120); d.polygon([(175, h), (200, h), (440, 0), (415, 0)], fill=90)
    im = Image.composite(Image.new('RGB', (w, h), (244, 247, 248)), im, br.filter(ImageFilter.GaussianBlur(14)))
    zc = 1.62
    K.cartel(im, 1.24, 1.2, (0, YB - .014, zc), rug=.05, metal=1, nombre='espejo', uv=.6)
    def marco(cx, cy, cz, wi, hi, b, t, mat, **kw):
        """marco a inglete que mira a -Y: ancho b, saliente t"""
        ring = lambda w_, h_, y: [(cx - w_ / 2, y, cz - h_ / 2), (cx + w_ / 2, y, cz - h_ / 2), (cx + w_ / 2, y, cz + h_ / 2), (cx - w_ / 2, y, cz + h_ / 2)]
        A = [ring(wi + 2 * b, hi + 2 * b, cy), ring(wi + 2 * b - .012, hi + 2 * b - .012, cy - t), ring(wi + .012, hi + .012, cy - t), ring(wi, hi, cy - t + .008)]
        V = sum(A, []); F = [(k * 4 + i, k * 4 + (i + 1) % 4, k * 4 + 4 + (i + 1) % 4, k * 4 + 4 + i) for k in range(3) for i in range(4)]
        U_ = [[(V[i][0], V[i][2]) for i in f] for f in F]
        return K.pieza(V, F, mat, uvs=U_, suave=25, **kw)
    marco(0, YB - .007, zc, 1.24, 1.2, .045, .022, aceroM, nombre='marco', uv=.8, detalle=1)

    # ---------- pasamanos de caño con soportes ----------
    zr, d_ = .93, .065
    ruta = curvar([(-IX + d_, -.62, zr), (-IX + d_, YB - d_, zr), (IX - d_, YB - d_, zr), (IX - d_, -.62, zr)], .09, 5)
    ruta = [(-IX + .012, -.66, zr), (-IX + d_ - .02, -.655, zr)] + ruta + [(IX - d_ + .02, -.655, zr), (IX - .012, -.66, zr)]
    K.cano(ruta, .019, cromo, seg=8, nombre='pasamanos', detalle=1, uv=.3)
    for x, y, rz in ((-IX, -.25, 90), (-IX, .30, 90), (IX, -.25, -90), (IX, .30, -90), (-.42, YB, 0), (.42, YB, 0)):
        n_ = Matrix.Rotation(radians(rz), 3, 'Z') @ Vector((0, -1, 0))
        K.cano([(x, y, zr), tuple(Vector((x, y, zr)) + n_ * d_)], .008, cromo, seg=6, tapas=False, nombre='soporte', detalle=0, uv=.6)
        K.cil(.022, .012, (x + n_.x * .006, y + n_.y * .006, zr), cromo, seg=8, b=0, rot=(90, 0, rz), nombre='roseta', detalle=0, uv=.6)

    # ---------- cielorraso, panel luminoso, cámara y rejilla ----------
    hx, y0, y1 = .55, -.43, .47
    for v in ([(-IX, YF, ZT), (-IX, y0, ZT), (IX, y0, ZT), (IX, YF, ZT)], [(-IX, y1, ZT), (-IX, YB, ZT), (IX, YB, ZT), (IX, y1, ZT)]):
        cara(v, blanco, .3, nombre='techo')
    o = cara([(-IX, y0, ZT), (-IX, y1, ZT), (-hx, y1, ZT), (-hx, y0, ZT)], blanco, .3, nombre='techo_l'); K.espejo(o)
    hueco = [(-hx, y0), (hx, y0), (hx, y1), (-hx, y1)]
    for (ax, ay), (bx, by) in zip(hueco, hueco[1:] + hueco[:1]):
        cara([(bx, by, ZT), (ax, ay, ZT), (ax, ay, ZT + .03), (bx, by, ZT + .03)], blanco, .2, nombre='hueco', detalle=1)
    pw, ph = 550, 450
    a = Image.new('L', (pw, ph), 0); ImageDraw.Draw(a).rectangle((45, 45, pw - 46, ph - 46), fill=255)
    im = Image.composite(Image.new('RGB', (pw, ph), (255, 250, 238)), Image.new('RGB', (pw, ph), (214, 208, 196)), a.filter(ImageFilter.GaussianBlur(28))); d = ImageDraw.Draw(im)
    for x in (pw // 3, 2 * pw // 3): d.rectangle((x - 5, 0, x + 5, ph), fill=(150, 150, 148))
    K.cartel(im, 2 * hx, y1 - y0, (0, (y0 + y1) / 2, ZT + .026), rot=(90, 0, 0), luz=.85, rug=.4, nombre='panel', uv=.45)
    ring = lambda g, z: [(-hx - g, y0 - g, z), (hx + g, y0 - g, z), (hx + g, y1 + g, z), (-hx - g, y1 + g, z)]
    V = ring(.035, ZT) + ring(.026, ZT - .012) + ring(0, ZT - .012)
    F = [(k * 4 + (i + 1) % 4, k * 4 + i, k * 4 + 4 + i, k * 4 + 4 + (i + 1) % 4) for k in range(2) for i in range(4)]
    K.pieza(V, F, aceroM, uvs=[[(V[i][0], V[i][1]) for i in f] for f in F], suave=25, nombre='marco_luz', detalle=1, uv=.6)
    K.cil(.055, .012, (-.66, .60, ZT - .012), aceroM, seg=10, b=0, nombre='base_cam', detalle=0, uv=.5)
    K.esfera(.042, (-.66, .60, ZT - .012), negro, z0=-1, z1=0, seg=10, ani=3, nombre='camara', detalle=0, uv=.6)
    im = Image.new('RGB', (110, 250), (170, 171, 170)); d = ImageDraw.Draw(im)
    for i in range(9): y = 18 + 25 * i; d.rounded_rectangle((14, y, 96, y + 12), 6, fill=(36, 38, 41)); d.line((18, y + 14, 92, y + 14), fill=(230, 230, 228), width=2)
    K.cartel(im, .20, .46, (.69, .02, ZT - .004), rot=(90, 0, 0), rug=.45, metal=.5, nombre='rejilla', detalle=1)

    # ---------- botonera en el retorno derecho, con botones en relieve ----------
    fb = lambda n: ImageFont.truetype(FB, n)
    PW, PH, S = .18, .80, 1600
    w, h = int(PW * S), int(PH * S)
    im = Image.new('RGB', (w, h), (178, 178, 175)); dr = ImageDraw.Draw(im); R = random.Random(7)
    for x in range(w): g = R.randint(-9, 9); dr.line((x, 0, x, h), fill=(178 + g, 178 + g, 175 + g))
    dr.rectangle((6, 6, w - 7, h - 7), outline=(120, 121, 122), width=4)
    for sx in (20, w - 20):
        for sy in (20, h - 20): dr.ellipse((sx - 7, sy - 7, sx + 7, sy + 7), fill=(96, 98, 100)); dr.line((sx - 4, sy, sx + 4, sy), fill=(40, 40, 42), width=2)
    dr.rounded_rectangle((24, 36, w - 24, 150), 10, fill=(14, 12, 10), outline=(80, 82, 85), width=6)
    dr.text((w * .42, 95), '3', font=fb(92), fill=(255, 152, 34), anchor='mm'); dr.polygon([(w * .62, 118), (w * .80, 118), (w * .71, 70)], fill=(255, 152, 34))
    BOT = []
    def boton(cx, cy, r, txt='', lit=False, f=44):
        BOT.append((cx, cy, r + 6)); tinta = (24, 26, 30)
        dr.ellipse((cx - r - 8, cy - r - 8, cx + r + 8, cy + r + 8), fill=(255, 160, 36) if lit else (86, 88, 92))
        dr.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(236, 236, 233))
        dr.ellipse((cx - r + 6, cy - r + 6, cx + r - 6, cy + r - 6), fill=(214, 214, 211))
        if txt: dr.text((cx, cy), txt, font=fb(f), fill=tinta, anchor='mm')
    y = 225; a_, b_ = w * .29, w * .71
    for p, q in ((8, 7), (6, 5), (4, 3), (2, 1)):
        boton(a_, y, 38, str(p)); boton(b_, y, 38, str(q), lit=q == 3); y += 108
    boton(a_, y, 38, 'PB', f=36); boton(b_, y, 38, 'SS', f=36); y += 128
    dr.line((28, y - 62, w - 28, y - 62), fill=(110, 112, 114), width=3)
    tri = lambda c, s_, dy: dr.polygon([(c + s_, dy - 15), (c + s_, dy + 15), (c, dy)], fill=(24, 26, 30))
    boton(a_, y, 38); tri(a_ - 3, -20, y); tri(a_ + 3, 20, y)
    boton(b_, y, 38); tri(b_ - 22, 20, y); tri(b_ + 22, -20, y)
    y += 122
    boton(w * .5, y, 40, lit=True); c = w * .5; dr.pieslice((c - 19, y - 22, c + 19, y + 20), 180, 360, fill=(24, 26, 30)); dr.rectangle((c - 23, y - 1, c + 23, y + 8), fill=(24, 26, 30)); dr.ellipse((c - 6, y + 11, c + 6, y + 23), fill=(24, 26, 30))
    y += 90
    for i in range(6):
        for j in range(9): x_ = w * .5 - 72 + j * 18; dr.ellipse((x_ - 5, y + i * 20 - 5, x_ + 5, y + i * 20 + 5), fill=(30, 31, 34))
    dr.text((w * .5, y + 136), 'ALARMA', font=fb(27), fill=(40, 42, 46), anchor='mm')
    mbot = K.lamina(im, rug=.34, metal=.35)
    xb, zb = .652, 1.22
    pano(PW + .016, PH + .016, .012, .005, aceroM, (xb, YF, zb - PH / 2 - .008), 180, nombre='placa_bot', detalle=1, uv=.6)
    uv_ = lambda px_, py_: (px_ / w, 1 - py_ / h)
    yb = YF + .0128
    loc = lambda px_, py_, y: (xb + (w / 2 - px_) / S, y, zb + (h / 2 - py_) / S)
    V = [loc(0, h, yb), loc(w, h, yb), loc(w, 0, yb), loc(0, 0, yb)]
    K.pieza(V, [(0, 1, 2, 3)], mbot, uvs=[[(0, 0), (PW, 0), (PW, PH), (0, PH)]], cartel=[[(0, 0), (1, 0), (1, 1), (0, 1)]], nombre='botonera', uv=2.6)
    for cx, cy, r in BOT:
        n_ = 10; V, F, C, U_ = [], [], [], []
        P_ = []
        for rr, y_ in ((r, yb), (r - 5, yb + .0075)):
            for i in range(n_): t = 2 * pi * i / n_; px_, py_ = cx + rr * cos(t), cy - rr * sin(t); V.append(loc(px_, py_, y_)); P_.append((px_, py_))
        # visto desde +Y el ángulo crece al revés que en la imagen espejada: el orden queda antihorario desde el frente
        F = [(i, (i + 1) % n_, n_ + (i + 1) % n_, n_ + i) for i in range(n_)] + [tuple(range(n_, 2 * n_))]
        a0, a1, a2 = (Vector(V[i]) for i in F[-1][:3])
        if (a1 - a0).cross(a2 - a0).y < 0: F = [f[::-1] for f in F]
        K.pieza(V, F, mbot, uvs=[[((w - P_[i][0]) / S, (h - P_[i][1]) / S) for i in f] for f in F], cartel=[[uv_(*P_[i]) for i in f] for f in F], nombre='tecla', suave=35, detalle=0, uv=2.6)

    # ---------- placa de capacidad en el retorno izquierdo ----------
    pl = Image.new('RGB', (600, 400), (222, 223, 222)); d3 = ImageDraw.Draw(pl)
    d3.rectangle((8, 8, 591, 391), outline=(50, 52, 56), width=8)
    d3.text((300, 64), 'CAPACIDAD', font=fb(60), fill=(24, 26, 30), anchor='mm')
    d3.text((300, 165), '630 kg', font=fb(108), fill=(16, 18, 22), anchor='mm')
    d3.text((300, 262), '8 PERSONAS', font=fb(62), fill=(24, 26, 30), anchor='mm')
    d3.line((40, 310, 560, 310), fill=(90, 92, 96), width=4)
    d3.text((300, 350), 'ANTE FALLAS, USE LA ALARMA', font=fb(30), fill=(40, 42, 46), anchor='mm')
    pano(.212, .147, .008, .003, aceroM, (-.65, YF, 1.50), 180, nombre='placa_cap', detalle=1, uv=.6)
    K.cartel(pl, .195, .13, (-.65, YF + .0088, 1.5735), rot=(0, 0, 180), rug=.45, uv=2, nombre='capacidad')

    K.vista('fondo', (0, -1.9, 1.45), (0, .3, 1.25), 55)
    K.vista('botonera', (.20, -.02, 1.38), (.65, -.76, 1.24), 42)
    K.vista('desde adentro', (-.55, -.62, 1.65), (.35, .55, .85), 75)
    K.vista('techo y frente', (.25, .60, 1.25), (-.15, -.60, 1.75), 80)
