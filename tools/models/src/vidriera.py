# Vidriera de local, módulo de 4 m que empalma a los lados: paño de revoque con cornisa, zócalo de granito,
# vidriera con marco claro y exhibición pintada con perspectiva, puerta vidriada cerrada con banderola y barral,
# faja para el nombre, aplique de luz y toldo de lona a rayas con volado festoneado sobre brazos de caño.
from kit import *
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
import random

YW = .45                                   # cara de la pared (la espalda del módulo está en .50)
VX0, VX1, VZ0, VZ1 = -1.78, .32, .45, 2.90  # hueco de la vidriera
PX0, PX1 = .59, 1.78                       # puerta con su marco
ZB0, ZB1 = 2.325, 2.385                    # travesaño común (banderola)
XM = -.73                                  # parante central de la vidriera
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
# toldo: perfil (y, z) de la lona desde la pared hasta el caño delantero
TOLDO = [(.440, 4.100), (.215, 3.952), (-.020, 3.815), (-.250, 3.695), (-.440, 3.606), (-.486, 3.582), (-.500, 3.552)]

def fuente(n): return ImageFont.truetype(F, int(n))

# ---------------------------------------------------------------- pinturas
class Vitrina:
    """pinta una caja de exhibición en perspectiva detrás del vidrio. Coordenadas en metros del modelo (x, z) y d = fondo."""
    def __init__(s, x0, x1, z0, z1, vx, vz=1.62, f=3.2, px=760):
        s.x0, s.x1, s.z0, s.z1, s.vx, s.vz, s.f, s.px = x0, x1, z0, z1, vx, vz, f, px
        s.W, s.H = int((x1 - x0) * px), int((z1 - z0) * px)
        s.im = Image.new('RGB', (s.W, s.H), (30, 28, 28)); s.lz = Image.new('L', (s.W, s.H), 20)
        s.d = ImageDraw.Draw(s.im); s.l = ImageDraw.Draw(s.lz)
    def P(s, x, z, d=0):
        k = s.f / (s.f + d)
        return ((s.vx + (x - s.vx) * k - s.x0) * s.px, (s.z1 - (s.vz + (z - s.vz) * k)) * s.px)
    def poli(s, pts, c, luz=None):
        q = [s.P(*p) for p in pts]; s.d.polygon(q, fill=c)
        if luz is not None: s.l.polygon(q, fill=luz)
    def degrade(s, pts, c0, c1, luz=None, n=24):
        """cuadrilátero con degradé de abajo (pts 0,1) hacia arriba (pts 3,2)"""
        a, b, c, d = (Vector(p) for p in pts)
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n; t = (i + .5) / n
            col = tuple(int(c0[k] + (c1[k] - c0[k]) * t) for k in range(3))
            s.poli([tuple(a.lerp(d, t0)), tuple(b.lerp(c, t0)), tuple(b.lerp(c, t1)), tuple(a.lerp(d, t1))], col, luz)
    def caja(s, x0, x1, z0, z1, d0, d1, c, luz=55):
        osc = lambda k: tuple(min(255, int(v * k)) for v in c)
        if x0 > s.vx: s.poli([(x0, z0, d0), (x0, z0, d1), (x0, z1, d1), (x0, z1, d0)], osc(.62), int(luz * .5))
        if x1 < s.vx: s.poli([(x1, z0, d0), (x1, z0, d1), (x1, z1, d1), (x1, z1, d0)], osc(.62), int(luz * .5))
        if z1 < s.vz: s.poli([(x0, z1, d0), (x1, z1, d0), (x1, z1, d1), (x0, z1, d1)], osc(1.14), luz + 20)
        s.degrade([(x0, z0, d0), (x1, z0, d0), (x1, z1, d0), (x0, z1, d0)], osc(.86), osc(1.04), luz, 10)
    def cilindro(s, x, z0, h, r, d, c, tapa=None, luz=55, cuello=0):
        """frasco o botella: franjas verticales para el volumen"""
        k = s.f / (s.f + d); n = 9
        def tramo(za, zb, rr):
            for i in range(n):
                t = (i + .5) / n * 2 - 1; l = .55 + .55 * max(0, 1 - (t + .35) ** 2 * .9)
                col = tuple(min(255, int(v * l)) for v in c)
                s.poli([(x + rr * (i * 2 / n - 1), za, d), (x + rr * ((i + 1) * 2 / n - 1), za, d), (x + rr * ((i + 1) * 2 / n - 1), zb, d), (x + rr * (i * 2 / n - 1), zb, d)], col, luz)
        cx, cy = s.P(x, z0, d); rr = r * k * s.px
        s.d.ellipse((cx - rr, cy - rr * .28, cx + rr, cy + rr * .28), fill=tuple(int(v * .55) for v in c))
        tramo(z0, z0 + h, r); top = z0 + h
        if cuello:
            s.poli([(x - r, top, d), (x + r, top, d), (x + r * .36, top + r, d), (x - r * .36, top + r, d)], tuple(int(v * .9) for v in c), luz)
            tramo(top + r, top + r + cuello, r * .36); top += r + cuello; r *= .42
        if tapa:
            s.poli([(x - r, top, d), (x + r, top, d), (x + r, top + .022, d), (x - r, top + .022, d)], tapa, luz)
        cx, cy = s.P(x, z0 + h * .55, d); rr = r * k * s.px
        s.d.line([s.P(x - r * .5, z0 + .012, d), s.P(x - r * .5, z0 + h - .012, d)], fill=tuple(min(255, int(v * 1.35 + 30)) for v in c), width=max(2, int(.006 * s.px)))
    def rotulo(s, x, z, d, t, alto, c, fondo=None, m=.012):
        k = s.f / (s.f + d); fn = fuente(alto * k * s.px); cx, cy = s.P(x, z, d); bb = s.d.textbbox((cx, cy), t, font=fn, anchor='mm')
        if fondo:
            mm = m * k * s.px; q = (bb[0] - mm, bb[1] - mm, bb[2] + mm, bb[3] + mm); s.d.rounded_rectangle(q, mm * .7, fill=fondo); s.l.rectangle(q, fill=80)
        s.d.text((cx, cy), t, font=fn, fill=c, anchor='mm')
    def sombra(s, x, z, d, w, a=90):
        """sombra de apoyo bajo un objeto"""
        k = s.f / (s.f + d); cx, cy = s.P(x, z, d); rx = w * k * s.px; ry = rx * .16
        m = Image.new('L', (s.W, s.H), 0); ImageDraw.Draw(m).ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=a)
        m = m.filter(ImageFilter.GaussianBlur(max(1, ry * .5))); s.im.paste((15, 12, 10), (0, 0), m); s.d = ImageDraw.Draw(s.im)
    def estante(s, x0, x1, z, d0, d1, c=(228, 222, 210)):
        # baño de luz de la tira LED de abajo del estante
        m = Image.new('L', (s.W, s.H), 0); q = [s.P(x0, z - .03, d1), s.P(x1, z - .03, d1), s.P(x1, z - .34, d1), s.P(x0, z - .34, d1)]
        g = ImageDraw.Draw(m); g.polygon(q, fill=105); m = m.filter(ImageFilter.GaussianBlur(.075 * s.px))
        s.im.paste((255, 222, 165), (0, 0), m); s.lz.paste(150, (0, 0), m); s.d = ImageDraw.Draw(s.im); s.l = ImageDraw.Draw(s.lz)
        s.poli([(x0, z, d0), (x1, z, d0), (x1, z, d1), (x0, z, d1)], c, 90)
        if x0 > s.vx: s.poli([(x0, z - .028, d0), (x0, z - .028, d1), (x0, z, d1), (x0, z, d0)], (150, 140, 128), 40)
        s.poli([(x0, z - .028, d0), (x1, z - .028, d0), (x1, z, d0), (x0, z, d0)], (206, 198, 184), 70)
        s.poli([(x0 + .02, z - .040, d0 + .015), (x1 - .02, z - .040, d0 + .015), (x1 - .02, z - .028, d0 + .015), (x0 + .02, z - .028, d0 + .015)], (255, 240, 208), 255)
    def caja_regalo(s, x0, x1, z0, z1, d0, d1, c, cinta):
        s.caja(x0, x1, z0, z1, d0, d1, c); xm = (x0 + x1) / 2; a = .022
        s.poli([(xm - a, z0, d0), (xm + a, z0, d0), (xm + a, z1, d0), (xm - a, z1, d0)], cinta, 70)
        if z1 < s.vz: s.poli([(xm - a, z1, d0), (xm + a, z1, d0), (xm + a, z1, d1), (xm - a, z1, d1)], cinta, 80)
        for sg in (-1, 1):
            cx, cy = s.P(xm + sg * .045, z1 + .028, d0); rx, ry = .045 * s.px, .026 * s.px
            s.d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), outline=cinta, width=int(.016 * s.px))
    def caja_prod(s, x0, x1, z0, z1, d0, d1, c, banda, t=None):
        s.sombra((x0 + x1) / 2, z0, d0, (x1 - x0) * .62, 80)
        s.caja(x0, x1, z0, z1, d0, d1, c)
        h = z1 - z0
        s.poli([(x0, z0 + h * .22, d0), (x1, z0 + h * .22, d0), (x1, z0 + h * .52, d0), (x0, z0 + h * .52, d0)], banda, 60)
        cx, cy = s.P((x0 + x1) / 2, z0 + h * .74, d0); r = min(x1 - x0, h) * .13 * s.px
        s.d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=banda)
        if t: s.rotulo((x0 + x1) / 2, z0 + h * .37, d0, t, min(.05, (x1 - x0) * .24), (48, 36, 30) if sum(banda) > 430 else (252, 250, 244))
    def bolsa(s, x, z0, w, h, d, c, t):
        s.sombra(x, z0, d, w * .65)
        for sg in (-1, 1):
            a = [s.P(x + sg * w * .18 + w * .14 * cos(q), z0 + h + .085 * sin(q), d) for q in (pi * i / 12 for i in range(13))]
            s.d.line(a, fill=(60, 45, 34), width=int(.012 * s.px))
        s.degrade([(x - w / 2, z0, d), (x + w / 2, z0, d), (x + w * .46, z0 + h, d), (x - w * .46, z0 + h, d)], tuple(int(v * .82) for v in c), c, 60, 10)
        s.poli([(x + w * .34, z0, d), (x + w / 2, z0, d), (x + w * .46, z0 + h, d), (x + w * .34, z0 + h, d)], tuple(int(v * .7) for v in c), 40)
        s.rotulo(x - w * .05, z0 + h * .48, d, t, w * .17, (252, 250, 244))
    def final(s, ancho):
        r = (ancho, int(ancho * s.H / s.W))
        return s.im.resize(r, Image.LANCZOS), s.lz.resize(r, Image.LANCZOS)

def reflejos(im, franjas, cielo=.34):
    """reflejo de la calle en el vidrio: cielo arriba y franjas diagonales suaves"""
    W, H = im.size; m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
    for y in range(int(H * .36)): d.line([(0, y), (W, y)], fill=int(255 * cielo * (1 - y / (H * .36)) ** 1.6))
    f = Image.new('L', (W, H), 0); d = ImageDraw.Draw(f)
    for x, a, v in franjas:
        d.polygon([(W * x, H), (W * (x + a), H), (W * (x + a + .42), 0), (W * (x + .42), 0)], fill=int(255 * v))
    m = ImageChops.add(m, f.filter(ImageFilter.GaussianBlur(W * .006)))
    out = im.copy(); out.paste((178, 202, 224), (0, 0), m); return out

def pintar_vidriera():
    x0, x1, z0, z1 = VX0 + .05, VX1 - .05, VZ0 + .05, VZ1 - .05
    s = Vitrina(x0, x1, z0, z1, (x0 + x1) / 2); D = .62; zp = .60
    # caja: fondo de listones de madera iluminado, laterales, techo y piso
    s.degrade([(x0, zp, D), (x1, zp, D), (x1, 2.9, D), (x0, 2.9, D)], (112, 76, 48), (168, 120, 78), 42)
    x = x0
    while x < x1:
        s.poli([(x, zp, D), (x + .014, zp, D), (x + .014, 2.9, D), (x, 2.9, D)], (78, 52, 34), 20); x += .105
    for xa, sg in ((x0, 1), (x1, -1)):
        s.degrade([(xa, zp, 0), (xa, zp, D), (xa, 2.9, D), (xa, 2.9, 0)], (120, 108, 94), (164, 150, 132), 30)
    # techo con spots
    s.poli([(x0, 2.62, 0), (x1, 2.62, 0), (x1, 2.62, D), (x0, 2.62, D)], (74, 66, 60), 15)
    s.poli([(x0, 2.62, 0), (x1, 2.62, 0), (x1, 3.0, 0), (x0, 3.0, 0)], (58, 52, 48), 10)
    # conos de luz de los spots
    spots = (-1.46, -1.02, -.44, .02)
    m = Image.new('L', (s.W, s.H), 0); g = ImageDraw.Draw(m)
    for xs in spots: g.polygon([s.P(xs - .04, 2.62, .25), s.P(xs + .04, 2.62, .25), s.P(xs + .34, 1.0, .45), s.P(xs - .34, 1.0, .45)], fill=62)
    m = m.filter(ImageFilter.GaussianBlur(.06 * s.px)); s.im.paste((255, 226, 176), (0, 0), m); s.d = ImageDraw.Draw(s.im)
    for xs in spots:
        cx, cy = s.P(xs, 2.62, .25); rx = .06 * s.px
        s.d.ellipse((cx - rx, cy - rx * .34, cx + rx, cy + rx * .34), fill=(255, 246, 224)); s.l.ellipse((cx - rx, cy - rx * .34, cx + rx, cy + rx * .34), fill=255)
    # tarima de exhibición
    s.poli([(x0, zp, 0), (x1, zp, 0), (x1, zp, D), (x0, zp, D)], (222, 214, 200), 70)
    s.poli([(x0, zp - .2, 0), (x1, zp - .2, 0), (x1, zp, 0), (x0, zp, 0)], (84, 62, 46), 20)
    s.poli([(x0, zp - .018, 0), (x1, zp - .018, 0), (x1, zp, 0), (x0, zp, 0)], (236, 228, 214), 90)
    r = random.Random(7)
    # ---- paño izquierdo: estantes con frascos y cajas
    for z in (1.80, 1.39): s.estante(x0 + .06, -.84, z, .34, .60)
    x = -1.62
    for c, t in (((70, 120, 116), 0), ((206, 150, 60), 1), ((160, 66, 58), 0), ((226, 214, 190), 1), ((64, 86, 128), 0)):
        if t: s.cilindro(x, 1.80, .17, .055, .44, c, (186, 160, 112)); x += .165
        else: s.cilindro(x, 1.80, .16, .040, .44, c, (40, 36, 34), cuello=.055); x += .14
    s.caja_prod(-1.65, -1.44, 1.39, 1.67, .42, .54, (60, 112, 108), (226, 170, 70), 'NIDO')
    s.caja_prod(-1.41, -1.23, 1.39, 1.61, .42, .54, (222, 208, 180), (168, 72, 60), 'ALBA')
    for i, c in enumerate(((150, 60, 70), (210, 140, 60), (96, 128, 72))): s.cilindro(-1.15 + i * .11, 1.39, .12, .045, .44, c, (228, 222, 206))
    # ---- torre de regalos sobre la tarima
    s.sombra(-1.30, zp, .22, .36, 130)
    s.caja_regalo(-1.62, -1.13, zp, .90, .20, .46, (176, 58, 52), (240, 222, 180))
    s.caja_regalo(-1.55, -1.21, .90, 1.11, .23, .43, (232, 222, 198), (58, 108, 104))
    s.caja_regalo(-1.47, -1.29, 1.11, 1.26, .26, .40, (56, 104, 110), (226, 170, 70))
    s.sombra(-.95, zp, .16, .14); s.caja_regalo(-1.06, -.85, zp, .78, .10, .26, (214, 156, 58), (110, 46, 44))
    # ---- paño derecho: estantes con cajas, bolsas
    for z in (1.84, 1.45): s.estante(-.60, x1 - .06, z, .36, .60)
    xs_ = -.56
    for w, h, c, b, t in ((.20, .27, (228, 216, 192), (60, 110, 106), 'SOL'), (.17, .22, (64, 82, 120), (232, 196, 110), 'RÍO'), (.23, .18, (170, 66, 56), (238, 226, 202), 'PAMPA'), (.15, .25, (212, 150, 58), (86, 54, 40), None)):
        s.caja_prod(xs_, xs_ + w, 1.84, 1.84 + h, .44, .56, c, b, t); xs_ += w + .035
    s.bolsa(-.42, 1.45, .24, .25, .46, (60, 112, 108), 'FLOR')
    s.cilindro(-.17, 1.45, .24, .048, .46, (196, 190, 178), (60, 60, 64))
    s.cilindro(-.05, 1.45, .20, .048, .46, (122, 70, 48), (200, 170, 118), cuello=.03)
    s.caja_prod(.04, .20, 1.45, 1.61, .42, .54, (226, 214, 190), (150, 60, 70), 'LUZ')
    # pedestal con termo y mate, el destacado
    s.sombra(-.28, zp, .24, .28, 130)
    s.caja(-.48, -.08, zp, 1.02, .16, .40, (236, 232, 224), 80)
    s.cilindro(-.34, 1.02, .28, .060, .26, (52, 122, 118), (210, 212, 214), 90, cuello=0)
    s.cilindro(-.34, 1.342, .02, .040, .26, (200, 204, 208), (60, 60, 62), 90)
    s.cilindro(-.17, 1.02, .10, .052, .25, (132, 84, 48), (214, 216, 218), 90)
    s.d.line([s.P(-.17, 1.12, .25), s.P(-.095, 1.24, .25)], fill=(218, 220, 224), width=int(.012 * s.px))
    s.rotulo(-.28, .88, .16, '$ 8.900', .05, (40, 34, 30), (250, 226, 150))
    s.bolsa(.09, zp, .24, .34, .18, (170, 58, 56), 'AÑO')
    s.caja_prod(-.67, -.52, zp, .84, .30, .46, (64, 86, 128), (232, 224, 206), 'VIENTO')
    # cartel colgante del local (entero dentro del paño izquierdo, sin que lo corte el parante)
    for xa in (-1.56, -.92):
        s.d.line([s.P(xa, 2.62, .10), s.P(xa, 2.27, .10)], fill=(190, 188, 184), width=int(.005 * s.px))
    s.poli([(-1.64, 2.07, .10), (-.84, 2.07, .10), (-.84, 2.28, .10), (-1.64, 2.28, .10)], (240, 234, 222), 130)
    s.rotulo(-1.24, 2.205, .10, 'NUEVA TEMPORADA', .060, (44, 54, 66))
    s.rotulo(-1.24, 2.115, .10, 'en todo el local', .042, (168, 72, 60))
    # ---- sobre el vidrio: vinilos
    im = s.im; d = ImageDraw.Draw(im); px = s.px
    cx, cy = s.P(x1 - .24, 2.12, 0); R = .155 * px
    d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=(196, 52, 46)); d.ellipse((cx - R * .88, cy - R * .88, cx + R * .88, cy + R * .88), outline=(252, 236, 214), width=int(.007 * px))
    d.text((cx, cy - R * .22), '20%', font=fuente(.115 * px), fill=(255, 250, 240), anchor='mm'); d.text((cx, cy + R * .42), 'EFECTIVO', font=fuente(.038 * px), fill=(255, 240, 222), anchor='mm')
    s.l.ellipse((cx - R, cy - R, cx + R, cy + R), fill=60)
    cx, cy = s.P((x0 + XM) / 2, .558, 0)
    d.text((cx, cy), 'TARJETAS · CUOTAS', font=fuente(.040 * px), fill=(246, 240, 228), anchor='mm')
    W_, H_ = im.size; vg = Image.new('L', (W_, H_), 0); g_ = ImageDraw.Draw(vg); b_ = int(.035 * px)
    g_.rectangle((0, 0, W_, H_), fill=70); g_.rectangle((b_, int(b_ * 1.6), W_ - b_, H_ - b_), fill=0); vg = vg.filter(ImageFilter.GaussianBlur(b_ * .8))
    im.paste((10, 9, 9), (0, 0), vg)
    s.im = reflejos(im, ((-.12, .13, .11), (.05, .035, .08), (.56, .09, .09)))
    return s.final(800)

def pintar_puerta():
    """interior del local visto por la puerta: piso, estantería de fondo y mostrador en penumbra"""
    x0, x1, z0, z1 = PX0 + .06, PX1 - .06, .02, VZ1 - .06
    s = Vitrina(x0, x1, z0, z1, (x0 + x1) / 2, px=700); D = 2.4; a, b = -.1, 2.5
    s.degrade([(a, 0, D), (b, 0, D), (b, 3.1, D), (a, 3.1, D)], (92, 78, 66), (128, 112, 94), 28)
    s.poli([(a, 0, 0), (b, 0, 0), (b, 0, D), (a, 0, D)], (122, 106, 90), 24)
    for i in range(10):
        d = i * .26; s.d.line([s.P(a, 0, d), s.P(b, 0, d)], fill=(96, 82, 70), width=3)
    for i in range(10):
        x = a + i * .3; s.d.line([s.P(x, 0, 0), s.P(x, 0, D)], fill=(96, 82, 70), width=3)
    s.poli([(a, 3.0, 0), (b, 3.0, 0), (b, 3.0, D), (a, 3.0, D)], (86, 78, 70), 20)
    for d in (.5, 1.5):
        s.poli([(.85, 2.985, d), (1.55, 2.985, d), (1.55, 2.985, d + .16), (.85, 2.985, d + .16)], (255, 244, 220), 255)
    r = random.Random(3); cols = ((160, 70, 60), (66, 108, 110), (206, 160, 76), (214, 204, 186), (80, 92, 130), (110, 130, 80))
    for z in (.62, 1.07, 1.52, 1.97):
        s.estante(.45, 1.95, z, D - .28, D, (178, 160, 136))
        x = .50
        while x < 1.85:
            w = r.uniform(.09, .2); h = r.uniform(.16, .31); c = cols[r.randrange(len(cols))]
            if r.random() < .3: s.cilindro(x + w / 2, z, h * .8, .042, D - .2, c, (210, 200, 180), 45, cuello=.04)
            else: s.caja(x, x + w, z, z + h, D - .24, D - .1, c, 40)
            x += w + r.uniform(.015, .06)
    # mostrador
    s.sombra(1.5, 0, 1.3, .6, 130)
    s.caja(1.17, 2.0, 0, .98, 1.3, 1.75, (150, 106, 66), 35)
    s.caja(1.13, 2.02, .98, 1.03, 1.26, 1.77, (226, 220, 208), 60)
    for i in range(11):
        x = 1.20 + i * .072; s.d.line([s.P(x, .10, 1.3), s.P(x, .92, 1.3)], fill=(104, 70, 44), width=4)
    s.poli([(1.17, 0, 1.3), (2.0, 0, 1.3), (2.0, .09, 1.3), (1.17, .09, 1.3)], (52, 42, 36), 10)
    s.poli([(1.13, .955, 1.26), (2.02, .955, 1.26), (2.02, .975, 1.26), (1.13, .975, 1.26)], (255, 232, 190), 200)
    s.caja(1.30, 1.55, 1.03, 1.09, 1.45, 1.55, (50, 52, 58), 45)
    s.caja(1.34, 1.52, 1.12, 1.27, 1.50, 1.53, (38, 40, 46), 45)
    s.poli([(1.355, 1.135, 1.50), (1.505, 1.135, 1.50), (1.505, 1.255, 1.50), (1.355, 1.255, 1.50)], (110, 170, 190), 150)
    s.cilindro(1.68, 1.03, .17, .05, 1.45, (70, 120, 90), (60, 50, 40), 50)
    # felpudo
    s.poli([(.82, .004, .10), (1.56, .004, .10), (1.56, .004, .55), (.82, .004, .55)], (58, 54, 52), 10)
    s.im = s.im.filter(ImageFilter.GaussianBlur(1.6)); s.d = ImageDraw.Draw(s.im); px = s.px
    d = s.d
    def placa(x, z, w, h, c, r=.02):
        a, b = s.P(x - w / 2, z + h / 2), s.P(x + w / 2, z - h / 2); q = (a[0], a[1], b[0], b[1]); d.rounded_rectangle(q, r * px, fill=c); s.l.rectangle(q, fill=70)
    def tx(x, z, t, h, c): d.text(s.P(x, z), t, font=fuente(h * px), fill=c, anchor='mm')
    xm = (x0 + x1) / 2
    for sg in (-1, 1): d.line([s.P(xm, 2.13), s.P(xm + sg * .13, 1.92)], fill=(200, 196, 190), width=4)
    placa(xm, 1.84, .40, .17, (240, 234, 220)); placa(xm, 1.84, .375, .145, (46, 108, 82)); tx(xm, 1.84, 'ABIERTO', .066, (250, 248, 240))
    placa(1.42, 1.38, .25, .26, (238, 236, 230))
    tx(1.42, 1.47, 'HORARIO', .036, (44, 50, 60))
    for k, t in enumerate(('Lun a Sáb', '9 a 13 hs', '16 a 20 hs')): tx(1.42, 1.405 - k * .046, t, .030, (70, 74, 82))
    placa(.99, 1.14, .19, .062, (250, 248, 240), .01); tx(.99, 1.14, 'EMPUJE', .036, (170, 50, 46))
    s.im = reflejos(s.im, ((-.25, .22, .10), (.12, .06, .07), (.72, .2, .08)), .42)
    return s.final(440)

def pintar_toldo():
    """atlas de dos rayas: columnas [color, blanca, color por abajo, blanca por abajo]; filas: volado abajo y faldón arriba.
    Devuelve color y máscara (R = luz que traspasa la lona, G = zona que toma el color del local)."""
    PX = 420; W = .25; L = sum(hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(TOLDO, TOLDO[1:])); HV = .252
    cw, hf, hv = int(W * PX), int(L * PX), int(HV * PX); A = Image.new('RGB', (4 * cw, hf + hv), (240, 240, 238)); M = Image.new('RGB', A.size, (0, 0, 0))
    rn = np.random.default_rng(5)
    for col in range(4):
        abajo = col >= 2; tinte = col % 2 == 0
        base = (236, 236, 236) if tinte else (240, 236, 226)
        if abajo: base = tuple(int(v * .95) for v in base)
        c = Image.new('RGB', (cw, hf + hv), base); d = ImageDraw.Draw(c)
        t = Image.new('L', c.size, 255 if tinte else 0); dt = ImageDraw.Draw(t)
        # caída de la lona: se hunde apenas entre costuras
        som = Image.new('L', c.size, 0); ds = ImageDraw.Draw(som)
        for i in range(cw):
            u = i / (cw - 1); v = int(34 * abs(2 * u - 1) ** 3 + 8 * max(0, sin(u * pi * 2)))
            ds.line([(i, 0), (i, hf + hv)], fill=v)
        c.paste((70, 66, 62), (0, 0), som)
        d = ImageDraw.Draw(c)
        # costuras de unión de los paños (doble pespunte)
        for xs in (3, cw - 4):
            for y in range(0, hf + hv, 9): d.line([(xs, y), (xs, y + 5)], fill=(150, 146, 138), width=2)
        # dobladillo donde envuelve el caño
        d.line([(0, hf - 14), (cw, hf - 14)], fill=(176, 172, 164), width=3); d.line([(0, hf - 3), (cw, hf - 3)], fill=(160, 156, 148), width=4)
        for y, a_ in ((hf * .33, 14), (hf * .66, 10)):
            d.line([(0, y), (cw, y + 5)], fill=tuple(max(0, v - a_) for v in base), width=5)
        # ribete del festón: del color contrario a la raya
        def zfest(u): return .385 - .085 * sqrt(max(0, 1 - (2 * u - 1) ** 2))
        pts = [(u * (cw - 1), hf + hv - (zfest(u) - 3.30 + 3.30 - .30) * PX) for u in (i / 60 for i in range(61))]
        pts = [(p[0], min(p[1], hf + hv - 1)) for p in pts]
        ancho = int(.030 * PX)
        dentro = [(x, y - ancho) for x, y in pts]
        d.polygon(pts + dentro[::-1], fill=(240, 236, 226) if tinte else (232, 232, 232))
        dt.polygon(pts + dentro[::-1], fill=0 if tinte else 255)
        d.line(dentro, fill=(140, 136, 128), width=2); d.line([(x, y + 5) for x, y in dentro], fill=(170, 166, 158), width=2)
        ruido = rn.normal(0, 4.2, (c.size[1], c.size[0])); trama = np.indices(ruido.shape).sum(0) % 3 == 0
        a = np.clip(np.array(c, 'f4') + ruido[..., None] - trama[..., None] * 5, 0, 255); c = Image.fromarray(a.astype('u1'))
        A.paste(c, (col * cw, 0)); M.paste(Image.merge('RGB', (Image.new('L', c.size, 150 if abajo else 0), t, Image.new('L', c.size, 0))), (col * cw, 0))
    return A, M, L, HV

# ---------------------------------------------------------------- modelo
def modelo(K):
    K.ao = .55; K.fuerza_ao = .72
    def img_bl(img, nombre, dato=False):
        p = os.path.join(K.out, nombre + '.png'); img.convert('RGB').save(p); b = bpy.data.images.load(p)
        if dato: b.colorspace_settings.name = 'Non-Color'
        return b
    def pintado(nombre, col, mask, rug, fluz=0, ftinte=0, rel=False):
        ic = img_bl(col, nombre); im = img_bl(mask, nombre + '_m', True)
        def f(N):
            m = N.xyz(N.imagen(im, N.uv(), 'EXTEND')[0])
            d = dict(color=N.imagen(ic, N.uv(), 'EXTEND')[0], rug=rug, luz=N.mat('MULTIPLY', m[0], fluz) if fluz else 0, tinte=N.mat('MULTIPLY', m[1], ftinte) if ftinte else 0)
            if rel: d.update(relieve=N.ruido(120, 2), prof=.0008)
            return d
        return K.material(nombre, f)

    # ---------- materiales ----------
    def revoque(N, glow=False):
        a = lin(0xefece6); m = N.ruido(2.2, 4, .6); g = N.ruido(60, 3, .65)
        col = N.mezcla(N.rango(m, .32, .72, 0, .2), a, mezcla(a, (.2, .16, .1), .2))
        col = N.mezcla(N.rango(g, .55, .75, 0, .16), col, mezcla(a, (0, 0, 0), .3))
        d = dict(color=col, rug=.92, relieve=g, prof=.0022)
        if glow:  # dos conos de luz del aplique, arriba y abajo
            p = N.xyz(N.pos()); dz = N.mat('SUBTRACT', N.mat('ABSOLUTE', N.mat('SUBTRACT', p[2], 2.21)), .10)
            dx = N.mat('ABSOLUTE', N.mat('SUBTRACT', p[0], .455))
            abre = N.mat('ADD', .045, N.mat('MULTIPLY', dz, .30))
            cono = N.mat('MULTIPLY', N.rango(N.mat('DIVIDE', dx, abre), .45, 1.15, 1, 0), N.rango(dz, .0, .62, 1, 0))
            cono = N.mat('MULTIPLY', cono, N.rango(dz, -.01, .03, 0, 1))
            d['color'] = N.mezcla(N.mat('MULTIPLY', cono, .85), col, lin(0xfff0c4)); d['luz'] = N.mat('MULTIPLY', cono, .34)
        return d
    pared = K.material('revoque_fachada', revoque); pilar_m = K.material('revoque_pilar', lambda N: revoque(N, True))
    def granito(c, junta=1.0):
        def f(N):
            a = lin(c); q = N.celdas(130, sal='Color'); m = N.ruido(3, 4, .6); p = N.xyz(N.pos())
            col = N.rampa(q, [(.0, mezcla(a, (0, 0, 0), .34)), (.3, a), (.66, mezcla(a, (1, 1, 1), .10)), (.9, mezcla(a, (1, .92, .86), .30))], 'CONSTANT')
            col = N.mezcla(N.rango(N.ruido(9, 3, .6), .35, .65, .30, .62), a, col)  # manchas grandes de grano + pintas finas
            if junta:  # juntas entre placas cada metro
                fr = N.mat('FRACT', N.mat('ADD', N.mat('DIVIDE', p[0], junta), .41))
                col = N.mezcla(N.rango(N.mat('ABSOLUTE', N.mat('SUBTRACT', fr, .5)), .493, .497), col, mezcla(a, (0, 0, 0), .65))
            col = N.mezcla(N.mat('MULTIPLY', N.rango(p[2], .02, .16, .5, 0), N.rango(N.ruido(14, 4), .3, .7)), col, lin(0x9b968c))  # polvo de vereda
            col = N.mezcla(N.mat('MULTIPLY', N.borde(.004), .4), col, mezcla(a, (1, 1, 1), .35))
            return dict(color=col, rug=N.rango(m, .3, .7, .24, .4))
        return K.material('granito' + K._id(c, junta), f)
    zoc = granito(0x4b4f55); piedra = granito(0x85878a, 0)
    claro = K.pintura(0xeceae4, brillo=.36, desgaste=.35, grano=.3)
    alu = K.metal('aluminio', c=0xbfc3c7, eje='X', brillo=.38); acero = K.metal('acero', c=0xd0d3d6, eje='Z', brillo=.3)
    for n_, v_ in ((alu, .5), (acero, .72)): K.M[n_]['d']['metal'] = v_
    cano_t = K.pintura(0xd9d8d3, brillo=.34, desgaste=.6)
    negro = K.pintura(0x26282c, brillo=.36, desgaste=.6)
    goma = K.goma(0x141517)
    def f_faja(N):
        p = N.xyz(N.pos()); dx = N.mat('SUBTRACT', (PX1 - VX0) / 2 - .012, N.mat('ABSOLUTE', N.mat('SUBTRACT', p[0], (VX0 + PX1) / 2))); dz = N.mat('SUBTRACT', .1535, N.mat('ABSOLUTE', N.mat('SUBTRACT', p[2], 3.1225)))
        borde = N.mat('MINIMUM', dx, dz); filete = N.mat('MULTIPLY', N.rango(borde, .046, .048, 0, 1), N.rango(borde, .056, .058, 1, 0))
        col = N.mezcla(N.rango(N.ruido(5, 4, .6), .35, .7, 0, .1), lin(0xc4c4c4), lin(0x8a8a8a))
        return dict(color=N.mezcla(filete, col, lin(0xf1ead8)), rug=.4, tinte=N.mat('SUBTRACT', 1, filete), relieve=N.ruido(60, 2), prof=.0002)
    faja_m = K.material('faja_local', f_faja)

    def poli(pts, mat, nombre, uv=1.0, uvs=None, **kw):
        """caras sueltas: pts = lista de caras (lista de puntos)"""
        V, FF = [], []
        for c in pts: FF.append(list(range(len(V), len(V) + len(c)))); V += c
        return K.pieza(V, FF, mat, uvs=uvs, uv=uv, nombre=nombre, **kw)
    def frente(x0, x1, z0, z1, y): return [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]
    def barra(perfil, x0, x1, mat, nombre, tapas=(True, True), uv=1.0, compr=1.0, **kw):
        """moldura recta a lo largo de X: perfil [(y, z)] recorrido de abajo hacia arriba por el frente"""
        n = len(perfil); V = [(x, y, z) for x in (x0, x1) for y, z in perfil]; L = [0]
        for a, b in zip(perfil, perfil[1:]): L.append(L[-1] + hypot(b[0] - a[0], b[1] - a[1]))
        FF = [(i, n + i, n + i + 1, i + 1) for i in range(n - 1)]; lx = (x1 - x0) / compr
        U = [[(0, L[i]), (lx, L[i]), (lx, L[i + 1]), (0, L[i + 1])] for i in range(n - 1)]
        for k, on in enumerate(tapas):
            if on:
                f = tuple(range(k * n, k * n + n)); FF.append(f[::-1] if k else f); U.append([(V[i][1] - .2 - .2 * k, V[i][2]) for i in FF[-1]])
        o = K.pieza(V, FF, mat, uvs=U, uv=uv, nombre=nombre, **kw)
        bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); f0 = bm.faces[0]; f0.normal_update()
        if f0.normal.y > .5 or f0.normal.z > .9: bmesh.ops.reverse_faces(bm, faces=bm.faces)
        bm.to_mesh(o.data); bm.free(); return o
    def marco(x0, x1, z0, z1, perfil, w, mat, nombre, abierto=False, compr=5.0, corte=0, **kw):
        """marco a inglete. perfil [(t, y)] con t 0 (canto de afuera) .. 1 (canto de adentro). w = ancho o (izq, der, abajo, arriba)"""
        wl, wr, wb, wt = w if hasattr(w, '__len__') else (w,) * 4
        def esq(t):
            if abierto: return [(x0 + wl * t, z0), (x0 + wl * t, z1 - wt * t), (x1 - wr * t, z1 - wt * t), (x1 - wr * t, z0)]
            return [(x0 + wl * t, z0 + wb * t), (x0 + wl * t, z1 - wt * t), (x1 - wr * t, z1 - wt * t), (x1 - wr * t, z0 + wb * t)]
        V = []; n = len(perfil)
        for t, y in perfil: V += [(x, y, z) for x, z in esq(t)]
        L = [0]
        for a, b in zip(perfil, perfil[1:]): L.append(L[-1] + hypot((b[0] - a[0]) * wl, b[1] - a[1]))
        FF, U = [], []
        for k in range(3 if abierto else 4):
            j = (k + 1) % 4; lado = hypot(V[j][0] - V[k][0], V[j][2] - V[k][2]) / compr
            for i in range(n - 1):
                c = corte if i == 0 else 0  # la primera franja en una isla aparte: su sombra escondida no mancha la que se ve
                FF.append(((i + 1) * 4 + k, (i + 1) * 4 + j, i * 4 + j, i * 4 + k)); U.append([(k * .2 + L[i + 1] - c, 0), (k * .2 + L[i + 1] - c, lado), (k * .2 + L[i] - c, lado), (k * .2 + L[i] - c, 0)])
        return K.pieza(V, FF, mat, uvs=U, nombre=nombre, suave=50, **kw)

    # ---------- pared, cornisa y zócalo ----------
    Y = YW
    def pano(x0, x1, z0, z1, mat, nombre, uv): return poli([frente(x0, x1, z0, z1, Y)], mat, nombre, uv=uv, uvs=[[(x0, z0), (x1, z0), (x1, z1), (x0, z1)]])
    pano(-2, VX0, .41, 4.12, pared, 'pano_izq', .5)
    pano(VX0, VX1, VZ1, 4.12, pared, 'dintel_vid', .28)
    pano(VX1, PX0, .41, VZ1, pilar_m, 'pilar', .7)
    pano(VX1, PX0, VZ1, 4.12, pared, 'pilar_alto', .28)
    pano(PX0, PX1, VZ1, 4.12, pared, 'dintel_pta', .28)
    pano(PX1, 2, .41, 4.12, pared, 'pano_der', .5)
    for x, sg in ((-2, -1), (2, 1)):
        q = [(x, Y, 0), (x, .5, 0), (x, .5, 4.2), (x, Y, 4.2)]
        poli([q if sg > 0 else q[::-1]], pared, 'canto_pared', uv=.15, detalle=1)
    barra([(.45, 4.095), (.428, 4.108), (.428, 4.128), (.412, 4.150), (.405, 4.168), (.405, 4.194), (.412, 4.2), (.5, 4.2)], -2, 2, pared, 'cornisa', uv=.45, compr=3, suave=50)
    for x0, x1, t in ((-2, PX0 + .006, (True, True)), (PX1 - .006, 2, (True, True))):  # la punta muere dentro del marco
        barra([(.414, 0), (.414, .398), (.420, .410), (.450, .414)], x0, x1, zoc, 'zocalo', t, uv=1.0, suave=50)
    # alféizar de piedra con goterón
    barra([(.45, .404), (.384, .414), (.374, .420), (.374, .444), (.382, .452), (.45, .462)], VX0 - .035, VX1 + .035, piedra, 'alfeizar', uv=.6, compr=2, suave=50, detalle=1)

    # ---------- vidriera ----------
    PF = [(0, Y), (0, .392), (.14, .380), (.74, .380), (.88, .390), (1.0, .398), (1.0, .432)]
    marco(VX0, VX1, .412, VZ1, PF, (.062, .062, .105, .062), claro, 'marco_vid', uv=.55)
    # contravidrio negro: junta entre marco y vidrio
    marco(VX0 + .058, VX1 - .058, .513, VZ1 - .058, [(0, .412), (1, .416), (1, .430)], .012, goma, 'junquillo', detalle=0, compr=12, uv=.3)
    # parante central y travesaño de banderola
    def liston(x0, x1, z0, z1, y0, mat, nombre, vertical, **kw):
        if vertical:
            sec = [(x0, .430), (x0, y0 + .008), (x0 + .008, y0), (x1 - .008, y0), (x1, y0 + .008), (x1, .430)]
            V = [(x, y, z) for z in (z0, z1) for x, y in sec]; n = len(sec); l = (z1 - z0) / 5
        else:
            sec = [(.430, z0), (y0 + .008, z0), (y0, z0 + .008), (y0, z1 - .008), (y0 + .008, z1), (.430, z1)]
            V = [(x, y, z) for x in (x0, x1) for y, z in sec]; n = len(sec); l = (x1 - x0) / 5
        FF = [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]
        if not vertical: FF = [f[::-1] for f in FF]
        U = [[(i * .022, 0), (i * .022 + .022, 0), (i * .022 + .022, l), (i * .022, l)] for i in range(n - 1)]
        if not vertical: U = [u[::-1] for u in U]
        return K.pieza(V, FF, mat, uvs=U, nombre=nombre, suave=50, **kw)
    liston(XM - .025, XM + .025, .517, VZ1 - .062, .388, claro, 'parante', True, uv=.6)
    liston(VX0 + .062, VX1 - .062, ZB0, ZB1, .386, claro, 'travesano_vid', False, uv=.6)

    def lamina_v(x0, x1, z0, z1, y, mat, nombre, ext, uv=1.0):
        """paño pintado; ext = (x0, x1, z0, z1) que cubre la imagen"""
        a0, a1, b0, b1 = ext; q = frente(x0, x1, z0, z1, y)
        return K.pieza(q, [(0, 1, 2, 3)], mat, uvs=[[(x, z) for x, _, z in q]], cartel=[[((x - a0) / (a1 - a0), (z - b0) / (b1 - b0)) for x, _, z in q]], nombre=nombre, uv=uv)
    vc, vl = pintar_vidriera()
    mv = pintado('vidriera_pintada', vc, vl, .06, fluz=.50)
    ext = (VX0 + .05, VX1 - .05, VZ0 + .05, VZ1 - .05)
    lamina_v(VX0 + .058, VX1 - .058, .513, VZ1 - .058, .428, mv, 'vidrio_vid', ext, 1.2)

    # ---------- puerta: marco, banderola, hoja ----------
    marco(PX0, PX1, 0, VZ1, [(0, Y), (0, .413)] + PF[1:], .062, claro, 'marco_pta', abierto=True, uv=.55, corte=.03)
    liston(PX0 + .062, PX1 - .062, ZB0 - .012, ZB1, .382, claro, 'travesano_pta', False, uv=.6)
    pc, pl = pintar_puerta(); mp = pintado('puerta_pintada', pc, pl, .06, fluz=.40)
    ext = (PX0 + .06, PX1 - .06, .02, VZ1 - .06)
    lamina_v(PX0 + .060, PX1 - .060, ZB1, VZ1 - .060, .428, mp, 'vidrio_banderola', ext)
    lx0, lx1, lz0, lz1 = PX0 + .0615, PX1 - .0615, 0, ZB0 - .0115
    W_ = (.085, .085, .200, .090)
    marco(lx0, lx1, lz0, lz1, [(0, .420), (0, .402), (.08, .395), (.80, .395), (.95, .406), (1.0, .424)], W_, claro, 'hoja', compr=5, uv=.6)
    marco(lx0 + .083, lx1 - .083, lz0 + .198, lz1 - .088, [(0, .414), (1, .416), (1, .424)], .010, goma, 'junquillo_pta', detalle=0, compr=12, uv=.3)
    lamina_v(lx0 + .083, lx1 - .083, lz0 + .198, lz1 - .088, .421, mp, 'vidrio_hoja', ext)
    # chapa de zócalo de la hoja, atornillada
    zx0, zx1 = lx0 + .035, lx1 - .035
    barra([(.395, .052), (.3915, .055), (.3915, .187), (.395, .190)], zx0, zx1, acero, 'chapa_pie', uv=.7, detalle=0, suave=30)
    t = K.cil(.0075, .0025, (zx0 + .022, .3922, .072), acero, eje='Y', seg=8, b=.001, rot=(90, 0, 0), nombre='tornillo'); K.solo_relieve(t)
    for dx, dz in ((0, .098), (zx1 - zx0 - .044, 0), (zx1 - zx0 - .044, .098)):
        K.solo_relieve(K.cil(.0075, .0025, (zx0 + .022 + dx, .3922, .072 + dz), acero, seg=8, b=.001, rot=(90, 0, 0), nombre='tornillo'))
    # umbral de piedra
    K.caja((PX1 - PX0, .11, .028), ((PX0 + PX1) / 2, .395, 0), piedra, r=.008, n=1, base=True, nombre='umbral', uv=.6, detalle=1)
    # barral vertical con dos soportes
    bx = lx0 + .048
    K.cano([(bx, .338, .78), (bx, .338, 1.46)], .0175, negro, seg=10, nombre='barral', detalle=0, uv=.9)
    for z in (.84, 1.40):
        K.cil(.011, .060, (bx, .395, z), acero, seg=8, b=0, rot=(90, 0, 0), nombre='soporte', detalle=0)
        K.torno([(.021, 0), (.020, .005), (.015, .007)], (bx, .395, z), acero, 10, rot=(90, 0, 0), nombre='roseta', detalle=0, uv=1.5)
    # cerradura
    K.extruir(rrect(.036, .085, .0175, 3, bx, .665), .007, (0, .389, 0), acero, eje='Y', r=.0015, n=1, nombre='bocallave', detalle=0, uv=2)
    K.solo_relieve(K.cil(.0095, .004, (bx, .3895, .680), negro, seg=10, b=.001, rot=(90, 0, 0), nombre='cilindro'))
    K.solo_relieve(K.caja((.004, .002, .018), (bx, .3872, .650), goma, r=0, nombre='ojo_llave'))
    # bisagras
    h = K.cil(.012, .11, (lx1 + .006, .390, .28), acero, seg=6, b=0, nombre='bisagra', detalle=0, uv=1.5); K.copias(h, [(0, 0, .85), (0, 0, 1.70)])
    # cierrapuertas sobre la hoja
    K.caja((.24, .048, .058), (lx1 - .22, .371, lz1 - .046), alu, r=.012, n=1, nombre='cierrapuerta', detalle=0, uv=1.2)
    K.cano([(lx1 - .26, .348, lz1 - .018), (lx1 - .44, .335, lz1 - .006), (lx1 - .50, .378, ZB0 + .02)], .007, alu, seg=6, nombre='brazo_cierre', detalle=0)

    # ---------- faja para el nombre ----------
    barra([(.45, 2.966), (.424, 2.970), (.424, 3.276), (.45, 3.280)], VX0 + .012, PX1 - .012, faja_m, 'faja', uv=.45, compr=2, suave=30)
    marco(VX0, PX1, 2.955, 3.290, [(0, Y), (0, .418), (.3, .408), (.75, .412), (1.0, .424)], .028, alu, 'marco_faja', compr=8, uv=.4, detalle=1)

    # ---------- aplique de luz (arriba y abajo) y número ----------
    ax, ay = .455, .385
    K.caja((.075, .016, .155), (ax, .443, 2.21), negro, r=0, nombre='base_aplique', uv=1.0, detalle=1)
    K.caja((.034, .045, .050), (ax, .428, 2.21), negro, r=.004, n=1, nombre='brazo_aplique', detalle=0)
    K.torno([(.049, -.125), (.057, -.117), (.057, -.098), (.052, -.093), (.052, .093), (.057, .098), (.057, .117), (.049, .125)], (ax, ay, 2.21), negro, 10, nombre='aplique', suave=50, uv=.9, detalle=1)
    led = K.luz(0xffedc2, .95)
    for z, rot in ((2.21 + .121, 0), (2.21 - .121, 180)):
        K.torno([(.049, 0), (0, .004)], (ax, ay, z), led, 10, rot=(rot, 0, 0), nombre='lente', uv=.7, detalle=1)
    # chapa enlozada con la numeración
    nm = Image.new('RGB', (256, 176), (236, 236, 232)); d = ImageDraw.Draw(nm)
    d.rounded_rectangle((9, 9, 246, 166), 22, fill=(24, 62, 112)); d.text((128, 92), '1428', font=fuente(82), fill=(246, 246, 240), anchor='mm')
    for x in (26, 230): d.ellipse((x - 6, 82, x + 6, 94), fill=(150, 154, 160))
    K.cartel(nm, .165, .113, (ax, .4455, 1.72), rug=.18, nombre='numero', uv=1.5, detalle=1)
    K.solo_relieve(K.extruir(rrect(.172, .120, .016, 3, ax, 1.72), .004, (0, .446, 0), claro, eje='Y', r=0, nombre='chapa_numero', uv=.4))

    # ---------- toldo ----------
    A, M, L, HV = pintar_toldo()
    mt = pintado('lona', A, M, .86, fluz=.16, ftinte=1.0, rel=True)
    largo = [0]
    for a, b in zip(TOLDO, TOLDO[1:]): largo.append(largo[-1] + hypot(b[0] - a[0], b[1] - a[1]))
    HT = L + HV; W = .25; NF = 8
    fest = []
    for i in range(NF + 1):
        u = (1 - cos(pi * i / NF)) / 2; fest.append((u * W, .385 - .085 * sqrt(max(0, 1 - (2 * u - 1) ** 2))))
    ZF = 3.385  # donde termina la faja recta y empiezan los festones
    def raya(x0, col, parte, nombre, **kw):
        """parte: 'sobre' (faldón y faja del volado) | 'abajo' (cara inferior) | 'dorso' (revés de la faja) | 'feston' | 'feston_dorso'"""
        V, FF, U, C = [], [], [], []
        def cu(c, x): return (c * W + min(max(x - x0, .0015), W - .0015)) / (4 * W)
        # las rayas vecinas tienen sus bordes en el mismo lugar (costura, no borde suelto): así la simplificación
        # de los niveles lejanos no abre rendijas en la lona
        xa, xb = x0, x0 + W
        if parte in ('sobre', 'abajo'):
            off = parte == 'abajo'; k = col + 2 * off; n0 = len(V); n = len(TOLDO)
            for i, (y, z) in enumerate(TOLDO):  # filas compartidas: la lona sombrea como una sola tela curva
                if off: z -= .007; y += .003
                V.extend([(xa, y, z), (xb, y, z)])
            for i in range(n - 1):
                va = (HV + L - largo[i]) / HT; vb = (HV + L - largo[i + 1]) / HT
                f = [n0 + 2 * i + 2, n0 + 2 * i + 3, n0 + 2 * i + 1, n0 + 2 * i]
                uvc = [(cu(k, x0), vb), (cu(k, x0 + W), vb), (cu(k, x0 + W), va), (cu(k, x0), va)]
                uvb = [(xa - x0, L - largo[i + 1]), (xb - x0, L - largo[i + 1]), (xb - x0, L - largo[i]), (xa - x0, L - largo[i])]
                if off: f, uvb, uvc = f[::-1], uvb[::-1], uvc[::-1]
                FF.append(f); U.append(uvb); C.append(uvc)
        # volado: una faja recta (forma parte de la lona y se ve a toda distancia) y debajo el festón (solo cerca y medio)
        if parte in ('sobre', 'dorso', 'feston', 'feston_dorso'):
            off = parte.endswith('dorso'); k = col + 2 * off; y = -.4945 if off else -.500
            if parte.startswith('feston'):
                pts = [(min(max(x0 + u, xa), xb), y, z + 3.0) for u, z in fest]
                f = list(range(len(V), len(V) + len(pts))); V.extend(pts)
            else:
                f = list(range(len(V), len(V) + 2)); V.extend([(xa, y, ZF), (xb, y, ZF)])
                if off: V.extend([(xb, y, 3.552), (xa, y, 3.552)]); f += [len(V) - 2, len(V) - 1]
                else: fila = len(TOLDO) - 1; f += [2 * fila + 1, 2 * fila]  # comparte el doblez con el faldón
            uvb = [(V[i][0] - x0, V[i][2] - 3.552) for i in f]; uvc = [(cu(k, V[i][0]), (V[i][2] - 3.30) / HT) for i in f]
            if off: f, uvb, uvc = f[::-1], uvb[::-1], uvc[::-1]
            FF.append(f); U.append(uvb); C.append(uvc)
        return K.pieza(V, FF, mt, uvs=U, cartel=C, nombre=nombre, suave=50, **kw)
    for k, nom in ((0, 'color'), (1, 'blanca')):
        for parte, det, uv in (('sobre', 3, 1.0), ('abajo', 3, .85), ('dorso', 1, .7), ('feston', 1, 1.0), ('feston_dorso', 0, .7)):
            o = raya(-1.0 + k * W, k, parte, f'raya_{nom}_{parte}', detalle=det, uv=uv); K.copias(o, [(i * .5, 0, 0) for i in (-2, -1, 1, 2, 3, 4, 5)])
    # perfil de amure arriba, rodillo y barra delantera
    barra([(.45, 4.062), (.418, 4.066), (.410, 4.090), (.418, 4.112), (.45, 4.118)], -2, 2, alu, 'amure', uv=.4, compr=6, detalle=1, suave=50)
    def cilx(r, y, z, mat, nombre, seg, **kw):
        V = []; FF = []; U = []
        for i in range(seg): a = 2 * pi * i / seg; V += [(x, y + r * cos(a), z + r * sin(a)) for x in (-2, 2)]
        for i in range(seg):
            j = (i + 1) % seg; FF.append((2 * i, 2 * i + 1, 2 * j + 1, 2 * j)); U.append([(0, i * 2 * pi * r / seg), (.5, i * 2 * pi * r / seg), (.5, (i + 1) * 2 * pi * r / seg), (0, (i + 1) * 2 * pi * r / seg)])
        for k_, x in enumerate((-2, 2)):
            f = [2 * i + k_ for i in range(seg)]; FF.append(f[::-1] if not k_ else f); U.append([(1 + k_ * .1 + V[t][1] - y, V[t][2] - z) for t in FF[-1]])
        o = K.pieza(V, FF, mat, uvs=U, nombre=nombre, suave=50, **kw); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
    cilx(.030, .398, 4.040, cano_t, 'rodillo', 8, detalle=0, uv=.25)
    cilx(.022, -.466, 3.553, cano_t, 'barra_frente', 8, detalle=1, uv=.35)
    # brazos articulados en los dos extremos
    XB = 1.955  # casi al filo: en la unión de dos módulos las dos placas se leen como un solo anclaje
    A_, B_ = Vector((XB, .432, 3.315)), Vector((XB, -.462, 3.540)); E = A_.lerp(B_, .50) + Vector((0, 0, -.050))
    for p, q, r, nom in ((A_, E, .021, 'brazo_a'), (E, B_, .018, 'brazo_b')):
        o = K.cano([tuple(p), tuple(q)], r, cano_t, seg=6, nombre=nom, tapas=False, detalle=1, uv=.55); K.espejo(o)
    o = K.cil(.031, .060, (XB - .030, E.y, E.z), negro, eje='X', seg=8, b=0, nombre='codo', detalle=1); K.espejo(o)
    K.solo_relieve(K.cil(.010, .004, (XB + .031, E.y, E.z), acero, eje='X', seg=8, b=.001, nombre='perno'))
    o = K.cil(.030, .052, (XB - .026, B_.y - .004, 3.553), negro, eje='X', seg=8, b=0, nombre='abrazadera', detalle=1); K.espejo(o)
    o = K.caja((.085, .020, .165), (XB, .440, 3.315), negro, r=0, nombre='placa_brazo', detalle=1); K.espejo(o)
    o = K.cil(.026, .056, (XB - .028, .420, 3.315), negro, eje='X', seg=8, b=0, nombre='rotula', detalle=1); K.espejo(o)
    for dx in (-.027, .027):
        for dz in (-.060, .060):
            K.solo_relieve(K.cil(.0075, .004, (XB + dx, .4305, 3.315 + dz), acero, seg=8, b=.001, rot=(90, 0, 0), nombre='bulon'))

    K.vista('debajo del toldo', (-.3, -.75, 1.7), (.9, -.05, 3.7), 62)
    K.vista('brazo y volado', (3.3, -1.7, 3.0), (1.65, -.1, 3.42), 38)
    K.vista('puerta y aplique', (.35, -2.1, 1.6), (.95, .4, 1.45), 46)
    K.vista('zócalo, umbral y barral', (1.6, -1.5, .9), (.6, .4, .45), 46)
