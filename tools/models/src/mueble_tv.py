# Rack bajo de madera (puertas varilladas, nicho central con estante, patas cónicas) y televisor de 43" encendido,
# con consola y mando, libros, control remoto y un potus en maceta. Mismo nogal, latón y loza que la mesa de luz.
# Medidas: 1,60 x 0,42 x 1,30.
from kit import *
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import random

HT = .635                     # cara superior del rack
ZB, ZT = .185, HT - .026      # cuerpo: de z a z
XC, YF, YB = .775, -.181, .196
NX, NZ0, NZ1, NY = .272, ZB + .022, ZT - .016, .178   # nicho central
EST = .405                    # estante del nicho (cara superior)
TVW, TVH = .966, .560
TVZ = 1.30 - TVH              # borde inferior del televisor
TVY = .030                    # cara frontal del televisor
F_B = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'


def veta(K, c, eje, tono=0, varillas=False):
    def f(N):
        a = lin(c); E = {'X': (1.3, 10, 10), 'Y': (10, 1.3, 10), 'Z': (10, 10, 1.3)}[eje]; v = N.coord(E)
        g = N.ruido(1.0, 2, .5, .9, v); an = N.mat('FRACT', N.mat('MULTIPLY', g, 8))
        col = N.rampa(an, [(0, mezcla(a, (0, 0, 0), .10)), (.45, mezcla(a, (1, .84, .6), .08)), (.72, a), (.86, mezcla(a, (0, 0, 0), .28)), (1, mezcla(a, (0, 0, 0), .10))])
        col = N.mezcla(N.rango(N.ruido(.45, 3, .6, .5, v), .35, .68, 0, .45), col, mezcla(a, (0, 0, 0), .3))
        col = N.mezcla(N.mat('MULTIPLY', N.borde(.004), .45), col, mezcla(a, (1, .9, .72), .45))
        if varillas:  # surcos entre varillas (paso 48,9 mm): de lejos el panel liso conserva el ritmo del frente
            P = N.xyz(N.pos()); fr = N.mat('FRACT', N.mat('MULTIPLY', N.mat('ADD', P[0], -.284), 1 / .0489))
            col = N.mezcla(N.mat('MULTIPLY', N.mat('LESS_THAN', fr, .09), .8), col, mezcla(a, (0, 0, 0), .35))
        return dict(color=col, rug=N.rango(g, .3, .7, .36, .5), relieve=an, prof=.00025)
    return K.material('veta' + K._id(c, eje, tono, varillas), f)


def caja_plana(K, x0, x1, y0, y1, z0, z1, mat, sin=(), **kw):
    """caja sin bisel; sin: caras que no se ven ('abajo','arriba','atras','frente','izq','der')"""
    V = [(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
    C = dict(abajo=(0, 2, 3, 1), arriba=(4, 5, 7, 6), frente=(0, 1, 5, 4), atras=(2, 6, 7, 3), izq=(0, 4, 6, 2), der=(1, 3, 7, 5))
    return K.pieza(V, [f for n, f in C.items() if n not in sin], mat, **kw)


def pantalla_img():
    """paisaje del sur: atardecer, cordillera nevada, lago con reflejo, pinos y zócalo del programa"""
    W, H, S = 1024, 576, 2
    r = random.Random(7)
    im = Image.new('RGB', (W * S, H * S)); d = ImageDraw.Draw(im)
    def P(pts): return [(x * S, y * S) for x, y in pts]
    def grad(y0, y1, stops):
        for y in range(y0 * S, y1 * S):
            t = (y / S - y0) / (y1 - y0)
            for (ta, a), (tb, b) in zip(stops, stops[1:]):
                if ta <= t <= tb: u = (t - ta) / (tb - ta); d.line((0, y, W * S, y), fill=tuple(int(a[i] * (1 - u) + b[i] * u) for i in range(3))); break
    HOR = 372
    grad(0, HOR, [(0, (38, 82, 156)), (.45, (96, 150, 214)), (.78, (246, 190, 148)), (1, (255, 222, 158))])
    sol = Image.new('L', im.size, 0); ImageDraw.Draw(sol).ellipse((690 * S, 205 * S, 770 * S, 285 * S), fill=255)
    im.paste((255, 236, 178), mask=sol.filter(ImageFilter.GaussianBlur(34 * S)).point(lambda v: min(255, int(v * 1.6))))
    d.ellipse((708 * S, 223 * S, 752 * S, 267 * S), fill=(255, 250, 222))
    for cx, cy, w in ((170, 92, 150), (262, 112, 90), (560, 62, 120), (905, 132, 130)):
        n = Image.new('L', im.size, 0); ImageDraw.Draw(n).ellipse(((cx - w) * S, (cy - 11) * S, (cx + w) * S, (cy + 11) * S), fill=190)
        im.paste((255, 232, 224), mask=n.filter(ImageFilter.GaussianBlur(9 * S)))
    def quebrar(pts, amp, n=4):
        for k in range(n):
            out = []
            for a, b in zip(pts, pts[1:]): out += [a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + r.uniform(-amp, amp))]
            pts = out + [pts[-1]]; amp *= .55
        return pts
    def monte(pts, color, nieve=None, sombra=None):
        L = quebrar(pts, 16)
        m = Image.new('L', im.size, 0); ImageDraw.Draw(m).polygon(P(L + [(W, HOR), (0, HOR)]), fill=255)
        capa = Image.new('RGB', im.size, color); c = ImageDraw.Draw(capa)
        if nieve:
            for i, (x, y) in enumerate(pts[1:-1], 1):
                if y > pts[i - 1][1] or y > pts[i + 1][1]: continue
                h = 62
                borde = quebrar([(x - 85, y + h), (x - 30, y + h * .55), (x, y + h * .95), (x + 35, y + h * .5), (x + 90, y + h)], 14, 3)
                c.polygon(P([(x - 85, y - 40), (x + 90, y - 40)] + borde[::-1]), fill=nieve)
                c.polygon(P(quebrar([(x + 2, y), (x + 22, y + 40), (x + 8, y + 70), (x + 75, y + 105), (x + 140, y + 60)], 9, 3)), fill=sombra)
        im.paste(capa, mask=m)
    monte([(0, 250), (110, 165), (230, 262), (360, 118), (470, 250), (560, 190), (680, 300), (820, 170), (930, 255), (W, 215)], (84, 98, 148), (250, 236, 232), (148, 150, 196))
    monte([(0, 300), (150, 270), (290, 335), (450, 290), (640, 350), (800, 292), (W, 330)], (48, 78, 106))
    monte([(0, 330), (100, 318), (250, 366), (520, 368), (760, 362), (900, 322), (W, 312)], (30, 66, 66))
    # lago: reflejo del paisaje con ondas
    refl = im.crop((0, (HOR - (H - HOR)) * S, W * S, HOR * S)).transpose(Image.FLIP_TOP_BOTTOM)
    refl = Image.blend(refl, Image.new('RGB', refl.size, (26, 66, 108)), .34)
    for k in range(0, refl.height, 3 * S):
        tira = refl.crop((0, k, refl.width, k + 3 * S)); refl.paste(tira, (int(r.uniform(-4, 4) * S * (k / refl.height + .2)), k))
    im.paste(refl, (0, HOR * S))
    for _ in range(90):
        y = r.uniform(HOR + 4, H - 20); x = r.gauss(730, 22 + (y - HOR) * .5); w = r.uniform(5, 26)
        d.line(P([(x - w, y), (x + w, y)]), fill=(255, 226, 170), width=int(2 * S))
    # pinos en las orillas
    def pino(x, base, h, c):
        d.line(P([(x, base), (x, base - h * .3)]), fill=c, width=int(h * .05 * S))
        for k in range(5):
            y = base - h * .12 - k * h * .16; w = h * .23 * (1 - k * .15)
            d.polygon(P([(x - w, y), (x, y - h * .25), (x + w, y)]), fill=c)
    d.polygon(P(quebrar([(0, 470), (120, 505), (260, 576)], 8) + [(0, 576)]), fill=(14, 38, 34))
    d.polygon(P(quebrar([(W, 450), (930, 490), (800, 576)], 8) + [(W, 576)]), fill=(14, 38, 34))
    for x, b, h in ((28, 500, 205), (76, 512, 150), (122, 530, 112), (170, 552, 80), (995, 480, 190), (945, 505, 130), (900, 535, 92)):
        pino(x, b, h, (12, 34, 32))
    # identificación del canal y zócalo
    d.rounded_rectangle((852 * S, 30 * S, 990 * S, 70 * S), 8 * S, fill=(20, 30, 52))
    d.text((921 * S, 50 * S), 'VIAJE TV', font=ImageFont.truetype(F_B, 23 * S), fill=(255, 255, 255), anchor='mm')
    d.rectangle((212 * S, 474 * S, 228 * S, 544 * S), fill=(233, 160, 40))
    d.rectangle((228 * S, 474 * S, 752 * S, 544 * S), fill=(18, 28, 50))
    d.text((248 * S, 494 * S), 'LAGOS DEL SUR', font=ImageFont.truetype(F_B, 30 * S), fill=(255, 255, 255), anchor='lm')
    d.text((248 * S, 526 * S), 'Caminos de la cordillera', font=ImageFont.truetype(F_B.replace('-Bold', ''), 21 * S), fill=(190, 208, 232), anchor='lm')
    return im.resize((768, 432), Image.LANCZOS)


LIBROS = [('ATLAS', (164, 58, 44)), ('EL RÍO', (46, 74, 122)), ('COCINA', (226, 214, 184)), ('MAPAS', (58, 110, 86)),
          ('RELATOS', (214, 158, 52)), ('CIELOS', (38, 44, 60)), ('HUERTA', (120, 140, 70)), ('TANGO', (120, 40, 56))]


def atlas_libros():
    n = len(LIBROS); cw = 64
    im = Image.new('RGB', (cw * (n + 1), 384), (233, 223, 198)); d = ImageDraw.Draw(im)
    f = ImageFont.truetype(F_B, 34)
    for i, (t, c) in enumerate(LIBROS):
        d.rectangle((i * cw, 0, (i + 1) * cw - 1, 383), fill=c)
        tinta = (50, 42, 34) if sum(c) > 450 else (244, 232, 200)
        for y in (34, 344): d.rectangle((i * cw, y, (i + 1) * cw - 1, y + 7), fill=tinta)
        tx = Image.new('L', (280, 56), 0); ImageDraw.Draw(tx).text((140, 28), t, font=f, fill=255, anchor='mm')
        tx = tx.rotate(-90, expand=True); im.paste(tinta, (i * cw + 4, 52), tx)
    for y in range(4, 384, 9): d.line((n * cw, y, (n + 1) * cw, y), fill=(206, 194, 168), width=2)
    return im


def modelo(K):
    K.fuerza_ao = .68; K.ao = .16
    mad = veta(K, 0x9a6a3c, 'X')
    mad_z = veta(K, 0x9a6a3c, 'Z')
    mad_p = veta(K, 0xa87444, 'Z', 1)
    mad_in = veta(K, 0x6b4528, 'X', 2)
    laton = K.metal('dorado', eje='Z')
    negro = K.plastico(0x1f2124, brillo=.33)
    grafito = K.plastico(0x33363b, brillo=.45)
    blanco = K.plastico(0xdedcd6, brillo=.55, textura=.2)

    # ================= rack =================
    # tapa de 26 mm con canto superior e inferior biselados
    def aro(q, z): return [(sx * (.800 - q), sy * (.210 - q), z) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    K.loft([aro(.004, ZT), aro(0, ZT + .004), aro(0, HT - .005), aro(.005, HT)], mad, nombre='tapa', suave=35, uv=1.1)
    # frente: marco alrededor del nicho
    def marco(x, z0, z1, y): return [(-x, y, z0), (x, y, z0), (x, y, z1), (-x, y, z1)]
    anillo = [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)]
    K.pieza(marco(XC, ZB, ZT, YF) + marco(NX, NZ0, NZ1, YF), anillo, mad, nombre='frente', uv=.75)
    # interior del nicho (madera más oscura)
    V = marco(NX, NZ0, NZ1, YF) + marco(NX, NZ0, NZ1, NY)
    K.pieza(V, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], mad_in, nombre='nicho', uv=.7, suave=30)
    caja_plana(K, -NX, NX, YF + .012, NY, EST - .018, EST, mad, sin=('atras', 'izq', 'der'), nombre='estante', uv=.8)
    # laterales, fondo y piso del cuerpo
    lat = K.pieza([(XC, YF, ZB), (XC, YB, ZB), (XC, YB, ZT), (XC, YF, ZT)], [(0, 1, 2, 3)], mad_z, nombre='lateral', uv=.8); K.espejo(lat)
    K.pieza([(-XC, YB, ZB), (XC, YB, ZB), (XC, YB, ZT), (-XC, YB, ZT)], [(1, 0, 3, 2)], mad, nombre='fondo', uv=.25)
    K.pieza([(-XC, YF, ZB), (XC, YF, ZB), (XC, YB, ZB), (-XC, YB, ZB)], [(3, 2, 1, 0)], mad_in, nombre='piso_cuerpo', uv=.25)

    # ---------- puertas varilladas (una sola, espejada) ----------
    px0, px1, pz0, pz1 = .284, .762, ZB, ZT
    nv = 9; marg = .014; paso_ = (px1 - px0 - 2 * marg) / nv
    ybase, yc = YF - .006, YF - .012
    perfil = [(px0, YF), (px0 + .002, yc + .001), (px0 + marg - .002, yc + .001)]
    for i in range(nv):
        x_ = px0 + marg + i * paso_
        perfil += [(x_, ybase + .002), (x_ + paso_ * .22, yc), (x_ + paso_ * .78, yc)]
    perfil += [(px1 - marg, ybase + .002), (px1 - marg + .002, yc + .001), (px1 - .002, yc + .001), (px1, YF)]
    n = len(perfil)
    V = [(x, y, z) for z in (pz0, pz1) for x, y in perfil]
    F = [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]
    # sin tapas: la puerta nace en el piso del cuerpo y muere contra la tapa del rack
    pu = K.pieza(V, F, mad_p, nombre='puerta', suave=50, uv=1.05, detalle=1); K.espejo(pu)
    # panel liso detrás de las varillas: de lejos reemplaza a la puerta varillada
    yp = ybase + .0027
    pp = K.pieza([(px0, yp, pz0), (px1, yp, pz0), (px1, yp, pz1), (px0, yp, pz1)], [(0, 1, 2, 3)], veta(K, 0xc48e58, 'Z', 3, True), nombre='puerta_lisa', uv=.9, detalle=2); K.espejo(pp)
    # tirador vertical de latón
    zm = (pz0 + pz1) / 2; xt = px0 + marg / 2 + .001
    barra = curvar([(xt, yc, zm - .075), (xt, yc - .0115, zm - .075), (xt, yc - .0115, zm + .075), (xt, yc, zm + .075)], .008, 1)
    ti = K.cano(barra, .0048, laton, seg=5, nombre='tirador', detalle=1, uv=.9); K.espejo(ti)

    # ---------- patas cónicas abiertas, con virola de latón ----------
    def sec(cx, cy, z, w): return [(cx + w / 2 * cos(2 * pi * i / 8), cy + w / 2 * sin(2 * pi * i / 8), z) for i in range(6)]
    def en(t): return (.738 - .048 * t, -.172 + .030 * t, ZB * t, .024 + .022 * t)
    pa = K.loft([sec(*en(.16)), sec(*en(1))], mad_z, tapas=False, nombre='pata', suave=70, uv=.9)
    vi = K.loft([sec(*en(0)), sec(*en(.16))], laton, tapas=False, nombre='virola', suave=70, uv=.8, detalle=1)
    for o in (pa, vi): K.espejo(o, 'X')
    # las traseras, con la misma textura
    def tras(o): K.P[o.name]['cop'] += [Matrix.Diagonal((sx, -1, 1, 1)) for sx in (1, -1)]
    tras(pa); tras(vi)

    # ================= televisor =================
    zc = TVZ + TVH / 2
    K.extruir(rrect(TVW, TVH, .007, 2, 0, zc), .020, (0, TVY, 0), negro, eje='Y', r=.0022, n=1, nombre='tv_marco', uv=.42, detalle=1)
    caja_plana(K, -TVW / 2 + .002, TVW / 2 - .002, TVY + .001, TVY + .0195, TVZ + .002, TVZ + TVH - .002, negro, sin=('abajo', 'atras'), nombre='tv_marco_lej', uv=.4)
    # joroba trasera con la electrónica
    def rr(w, h, z, y): return [(x, y, zz) for x, zz in rrect(w, h, .05, 2, 0, z)][::-1]
    def dorso(N):
        a_ = lin(0xa4a8b0); P = N.xyz(N.pos())
        ran = N.mat('LESS_THAN', N.mat('FRACT', N.mat('MULTIPLY', P[2], 45)), .3)
        zona = N.mat('MULTIPLY', N.mat('GREATER_THAN', P[2], TVZ + .24), N.mat('LESS_THAN', N.mat('ABSOLUTE', P[0]), .28))
        ran = N.mat('MULTIPLY', ran, zona)
        return dict(color=N.mezcla(ran, a_, (0.05, 0.05, 0.058)), rug=.42)
    grafito_d = K.material('dorso_tv', dorso)
    K.loft([rr(.80, .34, TVZ + .21, TVY + .019), rr(.72, .28, TVZ + .20, TVY + .046)], grafito_d, tapas=True, nombre='tv_dorso', suave=30, uv=.6, detalle=1)
    # panel trasero gris (el dorso real del televisor no es negro)
    zr, yr = TVZ + TVH / 2, TVY + .0205
    pt = K.liso(0x7a7f88, rug=.5)
    K.pieza([(x, yr, z) for x, z in rrect(TVW - .016, TVH - .016, .006, 2, 0, zr)][::-1], [tuple(range(len(rrect(TVW - .016, TVH - .016, .006, 2, 0, zr))))], pt, nombre='tv_trasera', detalle=1, uv=.5)
    # pantalla encendida
    pw, ph = .949, .949 * 9 / 16
    zp = TVZ + TVH - .0085 - ph / 2
    im = pantalla_img()
    K.cartel(im, pw, ph, (0, TVY - .0008, zp), nombre='pantalla', rug=.16, luz=.42, uv=2.1)
    # testigo de encendido
    led = K.liso(0xe8f1ff, rug=.3, luz=1.2)
    K.pieza([(-.012, TVY - .0009, TVZ + .006), (.012, TVY - .0009, TVZ + .006), (.012, TVY - .0009, TVZ + .0095), (-.012, TVY - .0009, TVZ + .0095)], [(0, 1, 2, 3)], led, nombre='led', detalle=0, uv=1.0)
    # patas en V invertida
    V = curvar([(.355, -.098, HT + .006), (.355, TVY + .010, TVZ + .002), (.355, .135, HT + .006)], .02, 1)
    pie = K.cano(V, .0065, grafito, seg=4, arriba=(1, 0, 0), nombre='tv_pata', uv=.6); K.espejo(pie)
    # cable que baja por detrás
    cab = curvar([(.10, TVY + .046, TVZ + .13), (.10, .120, TVZ + .10), (.115, .150, HT + .03), (.13, .185, HT + .004), (.15, .200, HT + .004)], .03, 1)
    K.cano(cab, .0038, negro, seg=4, nombre='cable', detalle=0, uv=.3)

    # ================= consola y mando (estante de abajo) =================
    cx, cy = -.070, -.030; z0 = NZ0
    # dos tapas claras con una banda negra hundida
    def pl(w, d, z, r=.016): return [(x, y, z) for x, y in rrect(w, d, r, 1, cx, cy)]
    K.loft([pl(.276, .231, z0 + .004, .012), pl(.284, .239, z0 + .008), pl(.284, .239, z0 + .024)], blanco, nombre='cons_base', detalle=1, suave=50, uv=.75)
    K.loft([pl(.270, .225, z0 + .024, .012), pl(.270, .225, z0 + .037, .012)], negro, tapas=False, nombre='cons_banda', detalle=1, suave=50, uv=.6)
    K.loft([pl(.284, .239, z0 + .037), pl(.284, .239, z0 + .055), pl(.278, .233, z0 + .059, .012)], blanco, nombre='cons_tapa', suave=50, uv=.8)
    azul = K.liso(0x3aa0ff, rug=.3, luz=1.6)
    yfr = cy - .1125 - .0006
    K.pieza([(x, yfr, z) for z in (z0 + .029, z0 + .032) for x in (cx - .095, cx - .035)], [(0, 1, 3, 2)], azul, nombre='cons_led', detalle=0)
    K.pieza([(x, yfr, z) for z in (z0 + .027, z0 + .034) for x in (cx + .055, cx + .095)], [(0, 1, 3, 2)], K.liso(0x55595f, rug=.3, metal=1), nombre='cons_ranura', detalle=0)
    # mando
    mx, my = .160, -.095
    mitad = [(0, .044), (.052, .050), (.076, .036), (.087, -.028), (.072, -.054), (.046, -.026), (0, -.014)]
    cont = mitad + [(-x, y) for x, y in mitad[-2:0:-1]]
    K.extruir([(mx + x, my + y) for x, y in cont][::-1], .034, (0, 0, z0 + .001), grafito, r=.009, n=1, nombre='mando', suave=60, detalle=1, uv=1.1)
    st = K.torno([(.008, 0), (.012, .011), (.008, .013)], (mx - .048, my + .018, z0 + .034), negro, seg=6, nombre='stick', detalle=0, uv=.8)
    K.copias(st, [(.066, -.030, 0)])
    for k, (dx, dy, col) in enumerate(((0, .012, 0xd9483b), (.012, 0, 0x3f74c9), (-.012, 0, 0xd9a92e), (0, -.012, 0x4a9a58))):
        K.pieza([(mx + .048 + dx + .0062 * cos(j * pi / 3), my + .014 + dy + .0062 * sin(j * pi / 3), z0 + .0356) for j in range(6)], [tuple(range(6))], K.liso(col, rug=.3), nombre=f'boton{k}', detalle=0, uv=.9)
    cruz = [(-.005, .014), (-.005, .005), (-.014, .005), (-.014, -.005), (-.005, -.005), (-.005, -.014), (.005, -.014), (.005, -.005), (.014, -.005), (.014, .005), (.005, .005), (.005, .014)]
    K.extruir([(mx - .018 + x, my - .001 + y) for x, y in cruz], .004, (0, 0, z0 + .0345), negro, r=0, nombre='cruceta', detalle=0, uv=.7)

    # ================= libros =================
    n_l = len(LIBROS)
    lam = K.lamina(atlas_libros(), rug=.6)
    def u(i, a): return (i + a) / (n_l + 1)
    class Lote:
        def __init__(s): s.V, s.F, s.C = [], [], []
        def libro(s, i, ancho, fondo, alto, M):
            """libro parado en coordenadas propias: x = grosor, y = 0 (lomo) .. fondo, z = 0 .. alto"""
            b = len(s.V); e = .0022
            def caja(x0, x1, y0, y1, z0, z1, uvs):
                k = len(s.V); s.V.extend(tuple(M @ Vector((x, y, z))) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1))
                for f, q in zip(((0, 1, 5, 4), (1, 3, 7, 5), (2, 0, 4, 6), (4, 5, 7, 6), (3, 2, 6, 7)), uvs): s.F.append([k + j for j in f]); s.C.append(q)
            plano = [(u(i, .04), .02), (u(i, .12), .02), (u(i, .12), .05), (u(i, .04), .05)]
            hojas = [(u(n_l, .1), .05), (u(n_l, .9), .05), (u(n_l, .9), .95), (u(n_l, .1), .95)]
            lomo = [(u(i, .03), 0), (u(i, .97), 0), (u(i, .97), 1), (u(i, .03), 1)]
            # lomo y dos tapas; el bloque de hojas queda 3 mm adentro
            caja(-ancho / 2, ancho / 2, 0, fondo, 0, alto, [lomo, plano, plano, hojas, hojas])
        def pieza(s, nombre, **kw): return K.pieza(s.V, s.F, lam, nombre=nombre, cartel=s.C, **kw)
    a = Lote()
    x = -NX + .012; yl = -.155
    for i, ancho, alto in ((0, .032, .168), (1, .024, .150), (2, .038, .160), (3, .022, .140), (4, .030, .172), (5, .026, .154)):
        a.libro(i, ancho, .135, alto, Matrix.Translation((x + ancho / 2, yl + (i % 3) * .004, EST))); x += ancho + .0015
    # uno inclinado apoyado en la fila
    ang = -17; ancho, alto = .026, .162
    xp = x + alto * sin(radians(-ang)) + .001
    a.libro(6, ancho, .132, alto, Matrix.Translation((xp + ancho / 2 * cos(radians(ang)), yl, EST + ancho / 2 * sin(radians(-ang)))) @ Matrix.Rotation(radians(ang), 4, 'Y'))
    a.pieza('libros_nicho', suave=30, uv=2.3, detalle=1)
    # dos libros acostados sobre la tapa
    b = Lote()
    acostado = Matrix.Rotation(radians(-90), 4, 'Y')
    for i, gr, largo, fondo, z, giro in ((7, .034, .200, .140, HT, 8), (1, .026, .175, .125, HT + .034, -5)):
        M = Matrix.Translation((-.635, -.040, z)) @ Matrix.Rotation(radians(giro), 4, 'Z') @ Matrix.Translation((largo / 2, -fondo / 2, gr / 2)) @ acostado
        b.libro(i, gr, fondo, largo, M)
    b.pieza('libros_tapa', suave=30, uv=1.8, detalle=1)

    # ---------- control remoto ----------
    rm = Image.new('RGB', (100, 340), (38, 40, 44)); d = ImageDraw.Draw(rm)
    d.ellipse((38, 18, 62, 42), fill=(208, 60, 52))
    d.ellipse((18, 62, 82, 126), outline=(150, 154, 160), width=10); d.ellipse((38, 82, 62, 106), fill=(120, 124, 130))
    for j in range(4):
        for i in range(3): d.ellipse((14 + i * 27, 150 + j * 34, 32 + i * 27, 168 + j * 34), fill=(176, 180, 186))
    d.rounded_rectangle((16, 292, 42, 326), 8, fill=(62, 120, 200)); d.rounded_rectangle((58, 292, 84, 326), 8, fill=(214, 164, 50))
    rx, ry, gr_ = -.505, -.135, 64
    K.extruir(rrect(.046, .158, .018, 1), .016, (rx, ry, HT), grafito, r=0, rot=(0, 0, gr_), nombre='remoto', detalle=1, uv=.9)
    K.cartel(rm, .037, .136, (rx, ry, HT + .0168), rot=(-90, 0, gr_), nombre='remoto_botones', detalle=0, uv=2.2)

    # ================= potus =================
    gx, gy = .655, -.015
    def loza(N):
        a_ = lin(0x3b6b6c)
        col = N.mezcla(N.rango(N.ruido(9, 4, .6), .35, .7, 0, .35), a_, mezcla(a_, (.55, .8, .75), .3))
        col = N.mezcla(N.rango(N.ruido(120, 2, .5), .62, .72, 0, .6), col, mezcla(a_, (0, 0, 0), .55))
        return dict(color=col, rug=.14)
    ceram = K.material('loza', loza)
    K.torno([(.044, 0), (.052, .004), (.068, .105), (.070, .118), (.063, .118), (.060, .100)], (gx, gy, HT), ceram, seg=9, nombre='maceta', uv=.8)
    t = K.torno([(.061, .103), (0, .110)], (gx, gy, HT), K.tierra(), seg=9, nombre='tierra', uv=.5, detalle=1)
    bm = bmesh.new(); bm.from_mesh(t.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if len(f.verts) > 4], context='FACES_ONLY'); bm.to_mesh(t.data); bm.free()
    verdes = [K.hoja(0x3f7a34, 0x6a9a3a), K.hoja(0x55903a, 0xa8b84a)]
    tallo = K.liso(0x4c7a2e, rug=.7)

    def hoja(base, az, inc, largo, mat, nombre, det=3, fino=False):
        """hoja acorazonada de 4 triángulos con las orejuelas, pliegue y punta caída; doble cara"""
        dirv = Vector((cos(az) * cos(inc), sin(az) * cos(inc), sin(inc)))
        lado = dirv.cross(Vector((0, 0, 1))).normalized(); arr = lado.cross(dirv).normalized()
        if arr.z < 0: arr = -arr
        P0 = Vector(base); w = largo * .42
        def p(t_, s, h): return P0 + dirv * (largo * t_) + lado * (w * s) + arr * (largo * h)
        if fino:
            V = [p(.07, 0, .02), p(-.02, .55, .07), p(.12, .86, .11), p(.40, .93, .13), p(.70, .62, .07), p(.88, .30, -.02), p(1.06, 0, -.15),
                 p(.88, -.30, -.02), p(.70, -.62, .07), p(.40, -.93, .13), p(.12, -.86, .11), p(-.02, -.55, .07), p(.42, 0, .17)]
            F = [(12, i, (i + 1) % 12) for i in range(12)]
        else:
            V = [p(.07, 0, .02), p(-.02, .66, .08), p(.44, .98, .11), p(1.06, 0, -.15), p(.44, -.98, .11), p(-.02, -.66, .08)]
            F = [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 5)]
        nv_ = len(V); V2 = V + [v - arr * .0006 for v in V]; F2 = F + [tuple(nv_ + i for i in f[::-1]) for f in F]
        return K.pieza(V2, F2, mat, nombre=nombre, suave=75, detalle=det, uv=.75)

    r = random.Random(11)
    # corazón del follaje: volumen cerrado y recortado en puntas; da espesura y es lo que queda de la planta de lejos
    V = [(gx, gy, HT + .100), (gx, gy, HT + .196)]
    for k in range(10):
        az = k * pi / 5 + .35; rr_ = .108 if k % 2 == 0 else .062
        V.append((gx + rr_ * cos(az), gy + rr_ * sin(az), HT + (.146 if k % 2 == 0 else .162)))
    F = [f for k in range(10) for f in ((0, 2 + (k + 1) % 10, 2 + k), (1, 2 + k, 2 + (k + 1) % 10))]
    K.pieza(V, F, verdes[0], nombre='follaje', suave=75, uv=.7)
    # corona de hojas sobre la maceta y dos guías que caen por el frente y el costado
    hojas_ = []
    for k in range(11):
        az = k * 2.399 + r.uniform(-.2, .2); nivel = k / 11
        rad = .050 * (1 - nivel * .7); z = HT + .126 + nivel * .088 + r.uniform(-.008, .008)
        base = (gx + rad * cos(az), gy + rad * sin(az), z)
        largo = r.uniform(.064, .084) * (1 - nivel * .12); inc = radians(r.uniform(-12, 22) + nivel * 30)
        hojas_.append(hoja(base, az, inc, largo, verdes[k % 2], f'hoja{k}', 1, True))
        if k % 4 == 0:
            K.cano([(gx, gy, HT + .105), (base[0], base[1], base[2])], .0022, tallo, seg=3, tapas=False, nombre=f'tallo{k}', detalle=0, uv=.3)
    guia = [(gx - .030, gy - .045, HT + .112), (gx - .058, gy - .085, HT + .128), (gx - .082, gy - .128, HT + .085), (gx - .095, gy - .160, HT + .030), (gx - .120, gy - .168, HT + .010)]
    K.cano(suave(guia, 3), .0024, tallo, seg=3, tapas=False, nombre='guia', detalle=1, uv=.3)
    for k, (p_, az, inc, l) in enumerate(((guia[1], -2.9, .25, .056), (guia[2], -.7, -.2, .052), (guia[3], -3.3, -.35, .050), (guia[4], -2.7, .10, .044))):
        hoja(p_, az, inc, l, verdes[(k + 1) % 2], f'colgante{k}', 1)

    K.vista('frente', (0, -2.6, .95), (0, 0, .66), 36)
    K.vista('nicho', (.25, -1.0, .72), (0, -.10, .39), 34)
    K.vista('potus', (.95, -.75, 1.05), (.62, -.05, .74), 28)
    K.vista('atras', (-1.4, 1.7, 1.35), (0, 0, .7), 40)
