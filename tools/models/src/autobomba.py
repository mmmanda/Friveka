# Autobomba (camión de bomberos, apunta a +X): cabina doble roja con parabrisas grande, carrocería con persianas de aluminio,
# panel de bombas con tomas, escalera y mangueras de aspiración sobre el techo, barra de luces azul-roja, paragolpes blanco,
# ruedas dobles atrás. Todo el herraje plano (persianas, marcos, ventanas, letras, tornillos) se hornea con solo_relieve.
import os, sys; sys.path.insert(0, os.path.dirname(__file__))
from kit import *
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import bpy
from mathutils import Matrix, Vector
from auto_sedan import Niveles, Lugares, desplazado, CERCA, MEDIO, LEJANO, APARTE1, APARTE2

ROJO = 0xc0141c
FUENTE = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def fnt(n): return ImageFont.truetype(FUENTE, n)

# ---- medidas principales (m) ----
YB, YC = 1.25, 1.225            # medio ancho de carrocería y de cabina
ZB0, ZB1 = .66, 2.65            # piso y techo de la carrocería
XB0, XB1 = -4.70, 2.44          # cola y frente de la carrocería
XC0, XC1 = 2.40, 4.78           # cabina: atrás y frente
ZC0, ZC1 = .62, 2.78
XF, XR_, ZR, RT = 3.75, -2.80, .50, .50   # eje delantero, eje trasero, centro y radio de rueda
RA = .62                        # radio del hueco de rueda

# ---------- imágenes ----------
def img_parrilla():
    W, H = 1120, 480; im = Image.new('RGB', (W, H), (18, 19, 22)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 6, W - 7, H - 7), 22, outline=(196, 200, 206), width=14)
    d.rounded_rectangle((26, 26, W - 27, H - 27), 14, outline=(70, 73, 78), width=4)
    n = 9; paso = (H - 80) / n
    for k in range(n):
        y = 40 + k * paso
        d.rounded_rectangle((44, y + 4, W - 45, y + paso - 8), 8, fill=(178, 182, 189)); d.rectangle((44, y + paso * .55, W - 45, y + paso - 8), fill=(120, 124, 131))
    d.rectangle((W // 2 - 6, 30, W // 2 + 6, H - 30), fill=(60, 62, 67))
    # chapita central con estrella simple (sin marca)
    c = (W // 2, H // 2); d.rounded_rectangle((c[0] - 120, c[1] - 52, c[0] + 120, c[1] + 52), 14, fill=(176, 18, 26), outline=(214, 218, 224), width=6)
    d.text(c, 'AUTOBOMBA', fill=(245, 245, 245), font=fnt(30), anchor='mm')
    return im

def dial(d, cx, cy, r, vmax, rojo=False, angulo=None):
    d.ellipse((cx - r - 7, cy - r - 7, cx + r + 7, cy + r + 7), fill=(150, 154, 160)); d.ellipse((cx - r - 3, cy - r - 3, cx + r + 3, cy + r + 3), fill=(40, 42, 46))
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(244, 244, 240))
    for i in range(0, 11):
        a = radians(135 + 270 * i / 10); c, s = cos(a), sin(a)
        d.line((cx + c * r * .82, cy + s * r * .82, cx + c * r * .96, cy + s * r * .96), fill=(160, 20, 20) if i >= 8 else (30, 30, 30), width=3)
        if i % 2 == 0:
            d.text((cx + c * r * .62, cy + s * r * .62), str(int(vmax * i / 10)), fill=(30, 30, 30), font=fnt(max(10, int(r * .2))), anchor='mm')
    a = radians(135 + 270 * (angulo if angulo is not None else .42)); d.line((cx, cy, cx + cos(a) * r * .78, cy + sin(a) * r * .78), fill=(190, 20, 20), width=4)
    d.ellipse((cx - 6, cy - 6, cx + 6, cy + 6), fill=(30, 30, 30))

def img_panel():
    W, H = 1024, 768; im = Image.new('RGB', (W, H), (176, 180, 186)); d = ImageDraw.Draw(im)
    for y in range(0, H, 4): d.line((0, y, W, y), fill=(168 + (y % 8) * 2, 172 + (y % 8) * 2, 178 + (y % 8) * 2))
    d.rounded_rectangle((8, 8, W - 9, H - 9), 14, outline=(96, 100, 106), width=6)
    d.rounded_rectangle((26, 26, W - 27, 66), 6, fill=(168, 20, 28)); d.text((W // 2, 46), 'PANEL DE BOMBAS', fill=(250, 250, 250), font=fnt(26), anchor='mm')
    dial(d, 270, 220, 110, 20); dial(d, 640, 220, 110, 10, angulo=.3)
    d.text((270, 355), 'PRESIÓN', fill=(30, 30, 30), font=fnt(24), anchor='mm'); d.text((640, 355), 'VACÍO', fill=(30, 30, 30), font=fnt(24), anchor='mm')
    # tacómetro chico y perillas
    dial(d, 880, 210, 70, 4, angulo=.5); d.text((880, 300), 'RPM', fill=(30, 30, 30), font=fnt(20), anchor='mm')
    for i, (x, t) in enumerate(((150, 'ACEL.'), (330, 'CEBADO'), (510, 'TANQUE'), (690, 'ESPUMA'), (870, 'AGUA'))):
        y = 440; d.ellipse((x - 34, y - 34, x + 34, y + 34), fill=(36, 38, 42)); d.ellipse((x - 26, y - 26, x + 26, y + 26), fill=(190, 20, 28) if i in (1, 4) else (206, 208, 212))
        d.line((x, y - 22, x, y), fill=(20, 20, 20), width=6); d.text((x, y + 62), t, fill=(30, 30, 30), font=fnt(19), anchor='mm')
    d.line((30, 530, W - 30, 530), fill=(110, 114, 120), width=3)
    for x, t in ((150, 'ENTRADA 1'), (870, 'ENTRADA 2')): d.text((x, 580), t, fill=(30, 30, 30), font=fnt(22), anchor='mm')
    for x, t in ((400, 'SALIDA 1'), (512, 'SALIDA 2'), (624, 'SALIDA 3')): d.text((x, 700), t, fill=(30, 30, 30), font=fnt(17), anchor='mm')
    return im

def img_chevron():
    W, H = 1150, 250; im = Image.new('RGB', (W, H), (240, 240, 236)); d = ImageDraw.Draw(im); p = 110
    for k in range(-3, W // p + 3):
        d.polygon([(k * p, H), (k * p + p * .5, H), (k * p + p * .5 + H * .55, 0), (k * p + H * .55, 0)], fill=(188, 20, 28))
    d.rectangle((0, 0, W, 10), fill=(240, 240, 236)); d.rectangle((0, H - 10, W, H), fill=(240, 240, 236))
    return im

def img_patente(t='AF 482 KD'):
    W, H = 520, 260; im = Image.new('RGB', (W, H), (232, 232, 228)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, W - 5, H - 5), 22, outline=(24, 40, 100), width=8); d.rectangle((14, 14, W - 15, 62), fill=(24, 40, 100))
    d.text((W // 2, 38), 'ARGENTINA', fill=(240, 240, 240), font=fnt(30), anchor='mm'); d.text((W // 2, 152), t, fill=(20, 22, 30), font=fnt(96), anchor='mm')
    return im

def img_ventana(W=640, H=740, asientos=2):
    im = Image.new('RGB', (W, H), (14, 18, 22)); d = ImageDraw.Draw(im)
    for y in range(H):   # reflejo de cielo arriba, interior oscuro abajo
        t = max(0, 1 - y / (H * .55)); d.line((0, y, W, y), fill=(int(14 + 52 * t), int(18 + 70 * t), int(22 + 84 * t)))
    d.rectangle((0, int(H * .78), W, H), fill=(26, 28, 31))                       # tablero / puerta interior
    for i in range(asientos):
        cx = int(W * (.30 + .42 * i / max(1, asientos - 1))) if asientos > 1 else W // 2
        d.rounded_rectangle((cx - 70, int(H * .40), cx + 70, int(H * .80)), 40, fill=(34, 36, 40))   # respaldo
        d.rounded_rectangle((cx - 44, int(H * .22), cx + 44, int(H * .44)), 26, fill=(42, 44, 49))   # apoyacabezas
        d.rectangle((cx - 8, int(H * .42), cx + 8, int(H * .50)), fill=(20, 20, 22))
    d.polygon([(0, 0), (int(W * .45), 0), (int(W * .20), int(H * .5)), (0, int(H * .5))], fill=(40, 62, 80))  # brillo diagonal
    d.line((0, int(H * .78), W, int(H * .78)), fill=(70, 72, 76), width=5)
    return im.filter(ImageFilter.GaussianBlur(1.2))

def img_placa(txt, W, H, tam):
    im = Image.new('RGB', (W, H), (240, 238, 232)); d = ImageDraw.Draw(im); b = int(H * .09)
    d.rounded_rectangle((b, b, W - b - 1, H - b - 1), int(H * .18), fill=(176, 18, 26)); d.text((W // 2, H // 2 + 2), txt, fill=(246, 244, 238), font=fnt(tam), anchor='mm')
    return im

# ---------- ayudas ----------
def modelo(K):
    rojo = K.pintura(ROJO, brillo=.52, desgaste=.35, grano=.25)
    blanco = K.plastico(0xeeece7, brillo=.45, textura=.3)
    negro = K.plastico(0x1d1f22, brillo=.36)
    chasis = K.pintura(0x26282c, brillo=.3, desgaste=.7, grano=.8)
    goma = K.goma(0x1c1c1e)
    cromo = K.metal('cromo'); alu = K.metal('aluminio'); acero = K.metal('acero'); galv = K.metal('galvanizado')
    cristal = K.material('cristal', lambda N: (lambda z: dict(color=N.mezcla(N.rango(z, 1.65, 2.65), lin(0x0b1218), lin(0x2f4356)), rug=.05, metal=0))(N.xyz(N.pos())[2]))
    def f_slat(N):
        a = lin(0xcfd2d5); z = N.xyz()[2]; w = N.onda(7.85, 'Z', 0, 1); col = N.mezcla(N.rango(w, .3, .75, .0, .55), a, mezcla(a, (0, 0, 0), .55)); return dict(color=col, rug=N.rango(w, .3, .7, .55, .3), metal=1, relieve=w, prof=.0012)
    persiana = K.material('persiana', f_slat)
    def f_semilla(N):
        a = lin(0xc9ccd0); v = N.coord((1, 1, 1), (0, 0, .785)); w1 = N.onda(12.6, 'X', 0, 1, v); w2 = N.onda(12.6, 'Y', 0, 1, v); b = N.mat('MULTIPLY', N.rango(w1, .5, .8), N.rango(w2, .5, .8))
        return dict(color=N.mezcla(N.rango(b, .2, 1, 0, .45), mezcla(a, (0, 0, 0), .3), a), rug=.45, metal=1, relieve=b, prof=.0018)
    semilla = K.material('semilla', f_semilla)
    def f_manguera(N):
        a = lin(0x2a2d31); w = N.onda(10.5, 'Z', 0, 1); return dict(color=N.mezcla(N.rango(w, .3, .8, 0, .5), a, mezcla(a, (1, 1, 1), .2)), rug=.8, relieve=w, prof=.004)
    manguera = K.material('manguera', f_manguera)
    reflect = K.liso(0xcbd62c, rug=.35, luz=.18)
    ambar = K.luz(0xffa81c, .5); rojoluz = K.luz(0xff2a1c, .55); azulluz = K.luz(0x2a5cff, .55); farolluz = K.luz(0xfff4d6, .5); colaluz = K.luz(0xd01018, .35)
    blancoletra = K.pintura(0xf5f3ee, brillo=.42, desgaste=.2, grano=.1)
    amarillo = K.pintura(0xd9a91c, brillo=.4)

    def rel(tam, en, mat, rot=(0, 0, 0), r=.001, n=1, nombre='rel', lado=False, uv=None):
        """placa baked; con lado=True también se hace la gemela del lado opuesto (y -> -y)"""
        kw = {} if uv is None else dict(uv=uv); o = K.caja(tam, en, mat, r=r, n=n, rot=rot, nombre=nombre, **kw); K.solo_relieve(o)
        if lado: o2 = K.caja(tam, (en[0], -en[1], en[2]), mat, r=r, n=n, rot=rot, nombre=nombre, **kw); K.solo_relieve(o2)
        return o
    def pieza_lat(x0, x1, z0, z1, mat, y=-YB, sale=.004, grueso=.007, nombre='rel', uv=None):
        """lámina pegada al costado -Y: rectángulo x0..x1, z0..z1"""
        return rel((x1 - x0, grueso, z1 - z0), ((x0 + x1) / 2, y - sale + grueso / 2, (z0 + z1) / 2), mat, nombre=nombre, lado=True, uv=uv)
    lados = []   # piezas del lado -Y que luego se reflejan

    # ======== chasis ========
    K.caja((9.5, .95, .26), (0, 0, .55), chasis, r=0, nombre='largueros', detalle=1, uv=.25)
    for x in (XF, XR_): K.cil(.075, 2.1, (x, -1.05, ZR), chasis, eje='Y', seg=8, b=0, nombre='eje', detalle=1, uv=.25)
    K.cil(.20, 1.5, (-.2, -.97, .46), K.metal('galvanizado', eje='X'), eje='X', seg=12, b=.02, nombre='tanque', detalle=1, uv=.4)
    K.cil(.11, .9, (-3.9, .94, .42), acero, eje='X', seg=8, b=0, nombre='escape', detalle=0, uv=.3)

    # ======== carrocería ========
    cuerpo = K.caja((XB1 - XB0, 2 * YB, ZB1 - ZB0), ((XB0 + XB1) / 2, 0, (ZB0 + ZB1) / 2), rojo, r=.05, n=3, nombre='carroceria', uv=.4, suave=50)
    cort = [K.cil(RA, .78, (XR_, y0, ZR), chasis, eje='Y', seg=26, b=0) for y0 in (.72, -1.5)]
    K.cortar(cuerpo, *cort)
    # techo: borde elevado de aluminio
    # ======== cabina ========
    perfil = [(XC0, ZC0), (XC1, ZC0), (XC1, 1.66), (4.72, 1.74), (4.50, 2.66), (4.38, ZC1), (2.62, ZC1), (2.44, 2.72), (XC0, 2.50)]
    cab = K.extruir(perfil, 2 * YC, (0, -YC, 0), rojo, eje='Y', r=.06, n=3, nombre='cabina', uv=.5, suave=50)
    cc = [K.cil(RA, .7, (XF, y0, ZR), chasis, eje='Y', seg=26, b=0) for y0 in (.80, -1.5)]
    K.cortar(cab, *cc)

    # ---- pasarruedas (molduras negras) ----
    def arco_moldura(cx, y0, ancho, z_base, nombre, ri=RA, grosor=.055, sale_neg=False):
        a0 = degrees(asin(max(-1, min(1, (z_base - ZR) / ri)))) ; a1 = 180 - a0
        ext = circ(ri + grosor, 16, cx, ZR, radians(a0), radians(a1)); int_ = circ(ri, 16, cx, ZR, radians(a0), radians(a1))[::-1]
        o = K.extruir(ext + int_, ancho, (0, y0, 0), negro, eje='Y', r=0, nombre=nombre, detalle=1, uv=.8); return o
    from math import asin, degrees
    for cx, zb, y0, w in ((XR_, ZB0, -YB - .01, .07), (XF, ZC0, -YC - .01, .08)):
        o = arco_moldura(cx, y0, w, zb + .0, 'arco'); K.espejo(o, 'Y')

    # ======== ruedas ========
    YW = YC - .105
    def rueda_mat(N):
        x, y, z = N.xyz(N.pos()); dx = N.mat('SUBTRACT', x, XF); dz = N.mat('SUBTRACT', z, ZR); ax = N.mat('SUBTRACT', y, YW)
        r = N.mat('SQRT', N.mat('ADD', N.mat('MULTIPLY', dx, dx), N.mat('MULTIPLY', dz, dz))); ang = N.mat('ARCTAN2', dz, dx)
        goma_c = N.mezcla(N.rango(N.ruido(14, 3), .35, .7, 0, .3), lin(0x1b1c1e), lin(0x2c2d30))
        taco = N.mat('MULTIPLY', N.rango(N.mat('ABSOLUTE', N.mat('SINE', N.mat('MULTIPLY', ax, 78.0))), .0, .35, 1, 0), N.rango(r, .485, .496))
        goma_c = N.mezcla(taco, goma_c, (.003, .003, .003))
        flanco = N.rango(ax, .07, .10)
        lab = N.mat('MULTIPLY', N.rango(N.mat('ABSOLUTE', N.mat('SUBTRACT', r, .455)), .006, .014, 1, 0), flanco); ran = N.mat('MULTIPLY', N.rango(N.mat('ABSOLUTE', N.mat('SUBTRACT', r, .395)), .003, .008, 1, 0), flanco)
        goma_c = N.mezcla(N.mat('MULTIPLY', lab, .8), goma_c, lin(0x3b3c40)); goma_c = N.mezcla(N.mat('MULTIPLY', ran, .7), goma_c, (.002, .002, .002))
        llanta = N.mat('MULTIPLY', N.rango(r, .312, .305, 0, 1), N.rango(ax, .02, .06))
        paso = 2 * pi / 10; k = N.mat('SUBTRACT', N.mat('FRACT', N.mat('DIVIDE', ang, paso)), .5); u = N.mat('MULTIPLY', N.mat('MULTIPLY', k, paso), .19); v = N.mat('SUBTRACT', r, .19)
        agujero = N.rango(N.mat('SQRT', N.mat('ADD', N.mat('MULTIPLY', u, u), N.mat('MULTIPLY', v, v))), .026, .032, 1, 0)
        disco = N.mezcla(llanta, goma_c, lin(0xc9cdd2)); disco = N.mezcla(N.mat('MULTIPLY', agujero, llanta), disco, lin(0x16171a))
        cuboc = N.mat('MULTIPLY', N.rango(r, .125, .12, 0, 1), llanta); disco = N.mezcla(cuboc, disco, lin(0xe4e7eb))
        aro_f = N.mat('MULTIPLY', N.rango(N.mat('ABSOLUTE', N.mat('SUBTRACT', r, .245)), .003, .008, 1, 0), llanta); disco = N.mezcla(N.mat('MULTIPLY', aro_f, .6), disco, lin(0x6c7076))
        return dict(color=disco, rug=N.rango(llanta, 0, 1, .85, .32), metal=N.mat('MULTIPLY', llanta, .6), relieve=N.mat('SUBTRACT', N.mat('ADD', 1.0, N.mat('MULTIPLY', lab, .5)), N.mat('ADD', N.mat('ADD', taco, agujero), ran)), prof=.004)
    mrueda = K.material('rueda', rueda_mat)
    perf = [(.36, -.15), (.47, -.135), (.50, -.08), (.50, .08), (.47, .135), (.36, .15), (.275, .125), (.245, .095), (.13, .095), (0, .11)]
    rw = K.torno(perf, (XF, YW, ZR), mrueda, 28, rot=(-90, 0, 0), nombre='rueda', uv=1.1, suave=60, detalle=CERCA)
    Sy = Matrix.Diagonal((1, -1, 1, 1)); Tt = Matrix.Translation((XR_ - XF, .12, 0))
    sitios = [Matrix.Identity(4), Tt, Sy, Sy @ Tt]          # las cuatro ruedas visibles desde afuera
    K.P[rw.name]['cop'] += sitios[1:]
    # ruedas propias de los niveles medio (14 lados) y lejano (8 lados), horneadas aparte para no pisar a la cercana
    for D, det, seg, pf, uv_, nom in ((APARTE1, MEDIO, 14, [(.38, -.15), (.50, -.08), (.50, .08), (.38, .15), (.25, .10), (0, .11)], .5, 'rueda_media'),
                                       (APARTE2, LEJANO, 8, [(.50, -.15), (.50, .15), (.27, .11), (0, .11)], .35, 'rueda_lejana')):
        o = K.torno(pf, Vector((XF, YW, ZR)) + D, desplazado(K, mrueda, D), seg, rot=(-90, 0, 0), nombre=nom, detalle=det, uv=uv_, suave=60)
        K.P[o.name]['cop'] = Lugares(W @ Matrix.Translation(-D) for W in sitios)
    ri = K.torno([(.30, -.135), (.47, -.11), (.50, -.06), (.50, .06), (.47, .11), (.30, .135)], (XR_, .90, ZR), goma, 16, rot=(-90, 0, 0), nombre='rueda_int', detalle=1, uv=.35)
    K.espejo(ri, 'Y')
    # guardabarros traseros
    gb = K.caja((.025, .34, .36), (-3.46, 1.14, .48), goma, r=0, nombre='guardabarro', detalle=0, uv=.4); K.espejo(gb, 'Y')

    # ======== paragolpes y frente ========
    K.caja((.32, 2.5, .42), (4.84, 0, .60), blanco, r=.06, n=3, nombre='paragolpes', uv=.9)
    K.caja((.18, 1.0, .20), (4.70, 0, .46), chasis, r=0, nombre='soporte', detalle=1, uv=.3)
    K.cartel(img_parrilla(), 1.40, .60, (XC1 + .004, 0, 1.28), rot=(0, 0, 90), nombre='parrilla', uv=1.8)
    pl = K.cartel(img_patente(), .46, .23, (5.002, 0, .55), rot=(0, 0, 90), nombre='patente', uv=3.0)
    for s in (1, -1):   # faros (marco negro + lente), guiños: relieve horneado
        rel((.006, .40, .24), (XC1 + .0005, s * .92, 1.16), negro, r=.02, n=2, nombre='faro_marco')
        rel((.006, .33, .17), (XC1 + .002, s * .92, 1.16), farolluz, r=.02, n=2, nombre='faro')
        rel((.007, .13, .09), (XC1 + .0015, s * 1.10, .93), ambar, r=.012, n=1, nombre='guiño')
        K.cil(.05, .02, (4.985, s * .88, .60), negro, eje='X', seg=8, b=0, nombre='antiniebla', detalle=0)
        l = K.cil(.035, .008, (5.0, s * .88, .60), farolluz, eje='X', seg=8, b=0, nombre='antiniebla_lente', detalle=0); K.solo_relieve(l)
    ganchos = K.caja((.05, .06, .05), (5.0 - .01, -.55, .50), acero, r=0, nombre='gancho', detalle=0, uv=.3); K.espejo(ganchos, 'Y')
    # peldaño de paragolpes
    K.caja((.30, 1.1, .008), (4.84, 0, .812), semilla, r=0, nombre='peldano_paragolpe', detalle=1, uv=.5)

    # ======== cabina: parabrisas, ventanas, puertas ========
    th = 13.4; cs, sn = cos(radians(th)), sin(radians(th)); n_ = Vector((cs, 0, sn))
    pc = Vector((4.61, 0, 2.20)) + n_ * .001
    rel((.006, 2.20, .96), pc - n_ * .0005, negro, rot=(0, -th, 0), r=.002, nombre='marco_parabrisas')
    rel((.007, 2.08, .84), pc + n_ * .0015, cristal, rot=(0, -th, 0), r=.003, nombre='parabrisas')
    # limpiaparabrisas
    for s in (-.62, .12):
        K.cano([(4.64, s - .02, 1.78), (4.61, s + .42, 2.02)], .008, negro, seg=4, nombre='limpia', tapas=False, detalle=0, uv=.4)
        K.cano([(4.64, s - .02, 1.78), (4.62, s - .02, 1.84)], .012, negro, seg=4, nombre='limpia_base', tapas=False, detalle=0, uv=.4)
    def ventana(x0, x1, z0, z1, nombre):
        rel((x1 - x0 + .05, .007, z1 - z0 + .05), ((x0 + x1) / 2, -YC - .004 + .0035, (z0 + z1) / 2), negro, r=.018, n=2, nombre='marco_' + nombre, lado=True)
        img = img_ventana(asientos=2 if nombre == 'vent_tras' else 1)
        K.cartel(img, x1 - x0, z1 - z0, ((x0 + x1) / 2, -YC - .0085, (z0 + z1) / 2), nombre=nombre, uv=2.2)
        K.cartel(img, x1 - x0, z1 - z0, ((x0 + x1) / 2, YC + .0085, (z0 + z1) / 2), rot=(0, 0, 180), nombre=nombre + 'd', uv=2.2)
    ventana(3.66, 4.30, 1.72, 2.46, 'vent_del'); ventana(2.64, 3.34, 1.72, 2.46, 'vent_tras')
    def contorno(x0, x1, z0, z1, mat, ancho=.006, nombre='junta'):
        for (a, b, c, d_) in ((x0, x1, z0, z0 + ancho), (x0, x1, z1 - ancho, z1), (x0, x0 + ancho, z0, z1), (x1 - ancho, x1, z0, z1)):
            rel((b - a, .005, d_ - c), ((a + b) / 2, -YC - .004 + .0025, (c + d_) / 2), mat, nombre=nombre, r=0, lado=True)
    contorno(3.50, 4.46, 1.24, 2.58, negro, nombre='puerta_del'); contorno(2.50, 3.44, 1.08, 2.58, negro, nombre='puerta_tras')
    for x0, z in ((3.62, 1.90), (3.46, 1.90)):
        pass
    for x in (3.62, 4.10):   # manijas
        pass
    for xm, zm in ((3.60, 1.98), (2.62, 1.98)):
        pass
    rel((.15, .008, .035), (3.62, -YC - .0015, 1.96), cromo, r=.003, n=1, nombre='manija1', lado=True); rel((.15, .008, .035), (2.66, -YC - .0015, 1.96), cromo, r=.003, n=1, nombre='manija2', lado=True)
    # peldaños y barandas de cabina
    for x0, x1, z in ((2.54, 3.04, .90), (4.42, 4.74, .84)):
        p = K.caja((x1 - x0, .16, .012), ((x0 + x1) / 2, -YC - .075, z), semilla, r=0, nombre='peldano', detalle=1, uv=.5)
        K.espejo(p, 'Y')
        K.caja((x1 - x0 - .06, .012, .08), ((x0 + x1) / 2, -YC - .006, z - .045), acero, r=0, nombre='soporte_peldano', detalle=0, uv=.3)
    tubo = K.cano(curvar([(3.47, -YC - .045, 1.30), (3.47, -YC - .045, 1.92)], 0), .016, cromo, seg=8, nombre='agarradera', detalle=1, uv=.5); K.espejo(tubo, 'Y')
    tubo = K.cano(curvar([(2.53, -YC - .045, 1.15), (2.53, -YC - .045, 1.80)], 0), .016, cromo, seg=8, nombre='agarradera2', detalle=1, uv=.5); K.espejo(tubo, 'Y')
    # espejos
    m = K.cano([(4.46, -YC + .01, 2.02), (4.50, -1.32, 2.02)], .014, negro, seg=6, nombre='brazo_espejo', tapas=False, detalle=1, uv=.5); K.espejo(m, 'Y')
    me = K.caja((.07, .045, .36), (4.50, -1.355, 2.00), negro, r=.02, n=1, nombre='espejo', detalle=1, uv=.6); K.espejo(me, 'Y')
    me2 = K.caja((.004, .04, .30), (4.50 + .036, -1.358, 2.00), K.metal('cromo'), r=0, nombre='luna_espejo', detalle=1, uv=.4); K.espejo(me2, 'Y')
    # barra de luces
    base = K.caja((.34, 1.46, .045), (3.98, 0, ZC1 + .022), negro, r=.012, n=1, nombre='base_barra')
    segs = [rojoluz] * 3 + [azulluz] * 3; ya = [-.66 + .22 * i for i in range(7)]
    for i, mt in enumerate(segs):
        K.cano([(3.98, ya[i] + .005, ZC1 + .115), (3.98, ya[i + 1] - .005, ZC1 + .115)], 0, mt, seg=12, nombre='lente_barra', detalle=1, uv=.5, perfil=[(a, b) for a, b in rrect(.30, .19, .07, 2)])
    K.caja((.36, .10, .20), (3.98, -.69, ZC1 + .115), negro, r=.012, n=1, nombre='tapa_barra', detalle=1); K.caja((.36, .10, .20), (3.98, .69, ZC1 + .115), negro, r=.012, n=1, nombre='tapa_barra', detalle=1)
    K.caja((.34, 1.46, .02), (3.98, 0, ZC1 + .212), negro, r=.008, n=1, nombre='tapa_sup_barra', detalle=1)
    # bocinas de aire cromadas en el techo y luces de gálibo
    for y in (-.5, -.25, 0, .25, .5): K.caja((.05, .10, .045), (4.45, y, ZC1 + .02), ambar, r=0, nombre='galibo', detalle=0, uv=.3)
    # lateral de la cabina: franja reflectiva y rótulo
    pieza_lat(2.46, 3.02, .90, .98, reflect, y=-YC, sale=.003, nombre='franja_cab'); pieza_lat(4.44, 4.74, .90, .98, reflect, y=-YC, sale=.003, nombre='franja_cab2')
    # ======== rótulos de cabina: texto en relieve ========
    ft = FUENTE
    for s_, rz in ((-1, 0), (1, 180)):
        K.cartel(img_placa('AUTOBOMBA 2', 640, 120, 74), .66, .124, (3.90, s_ * (YC + .005), 1.46), rot=(0, 0, rz), nombre='placa_puerta', uv=3.0)
    K.cartel(img_placa('BOMBEROS', 1200, 100, 78), 1.30, .108, (XC1 + .004, 0, 1.655), rot=(0, 0, 90), nombre='placa_frente', uv=3.0)
    for s_ in (-1, 1):   # luces de emergencia en la trompa
        rel((.008, .22, .07), (XC1 + .002, s_ * .62, 1.665), rojoluz if s_ < 0 else azulluz, r=.012, n=1, nombre='baliza_frente')
    # ======== carrocería: persianas, panel de bombas, rótulos ========
    def persiana_lat(x0, x1, z0, z1, nombre):
        m = .045
        pieza_lat(x0 - m, x1 + m, z0 - m, z1 + m, negro, sale=.003, nombre='hueco_' + nombre)
        pieza_lat(x0, x1, z0, z1, persiana, sale=.005, grueso=.008, nombre='persiana_' + nombre, uv=1.5)
        for (a, b, c, d_) in ((x0 - m, x1 + m, z0 - m, z0), (x0 - m, x1 + m, z1, z1 + m), (x0 - m, x0, z0 - m, z1 + m), (x1, x1 + m, z0 - m, z1 + m)):
            pieza_lat(a, b, c, d_, alu, sale=.0045, grueso=.007, nombre='marco_' + nombre)
        pieza_lat(x0 + (x1 - x0) / 2 - .12, x0 + (x1 - x0) / 2 + .12, z0 + .02, z0 + .07, K.pintura(0x3a3d42, .35, desgaste=.8), sale=.005, grueso=.008, nombre='manija_' + nombre)
    for x0, x1, z0, z1, nom in ((.92, 2.30, 1.00, 2.22, 'A'), (-2.00, -.72, 1.00, 2.22, 'B'), (-3.54, -2.14, 1.40, 2.22, 'C'), (-4.55, -3.62, 1.00, 2.22, 'D')):
        persiana_lat(x0, x1, z0, z1, nom)
    # panel de bombas (acero) con tomas
    xp0, xp1, zp0, zp1 = -.56, .78, 1.02, 2.14
    pieza_lat(xp0 - .04, xp1 + .04, zp0 - .04, zp1 + .04, acero, sale=.004, nombre='marco_panel')
    cartel_panel = img_panel()
    K.cartel(cartel_panel, xp1 - xp0, zp1 - zp0, ((xp0 + xp1) / 2, -YB - .009, (zp0 + zp1) / 2), nombre='panel_izq', uv=2.6)
    K.cartel(cartel_panel, xp1 - xp0, zp1 - zp0, ((xp0 + xp1) / 2, YB + .009, (zp0 + zp1) / 2), rot=(0, 0, 180), nombre='panel_der', uv=2.6)
    for x in (-.38, .60):
        o = K.torno([(.078, 0), (.078, .105), (.090, .105), (.090, .130), (0, .130)], (x, -YB + .004, 1.19), cromo, 10, rot=(90, 0, 0), nombre='toma', detalle=1, uv=.9); K.espejo(o, 'Y')
    # salidas chicas
    for x in (.14, .26, .38):
        pass
    # franja reflectiva inferior (con aire para los arcos)
    pieza_lat(XB0 + .06, -3.44, .86, .94, reflect, sale=.003, nombre='franja1'); pieza_lat(-2.16, XB1 - .05, .86, .94, reflect, sale=.003, nombre='franja2')
    # rótulo en el friso superior: placas con letras (más nítidas que el relieve)
    for s_, rz in ((-1, 0), (1, 180)):
        K.cartel(img_placa('BOMBEROS', 1500, 300, 215), 1.50, .30, (-1.15, s_ * (YB + .005), 2.44), rot=(0, 0, rz), nombre='rotulo_costado', uv=2.4)
    for x in (XB0 + .12, XB1 - .12):   # luces de posición ámbar en los extremos superiores del costado
        rel((.12, .007, .05), (x, -YB - .0015, 2.56), ambar, r=.01, n=1, nombre='posicion', lado=True)
    # ======== escalera, mangueras, monitor sobre el techo ========
    xl0, xl1 = -4.55, 2.30; yl = .40
    for s in (-1, 1):
        K.caja((xl1 - xl0, .05, .11), ((xl0 + xl1) / 2, s * yl, ZB1 + .115), alu, r=.007, n=1, nombre='larguero_esc', uv=.4)
    n_pel = int((xl1 - xl0) / .30)
    CARR = -.2
    pel = K.cil(.016, 2 * yl, (xl0 + .15, -yl, ZB1 + .115), alu, eje='Y', seg=4, b=0, nombre='pelda', detalle=0, uv=.4)
    K.copias(pel, [((.30 * i, 0, 0), 0) for i in range(1, n_pel) if abs(xl0 + .15 + .30 * i - CARR) > .45])
    zr = ZB1 + .175
    K.cil(.125, .66, (CARR, 0, zr), manguera, eje='Y', seg=16, b=0, nombre='carretel_manguera', detalle=1, uv=.9)
    for s in (-1, 1):
        K.cil(.17, .025, (CARR, s * .345, zr), amarillo, eje='Y', seg=16, b=0, nombre='carretel_brida', detalle=1, uv=.6)
        K.caja((.08, .05, .05), (CARR, s * .30, ZB1 + .025), negro, r=0, nombre='apoyo_carretel', detalle=0, uv=.3)
    K.cil(.03, .30, (CARR, 0, zr), acero, eje='Y', seg=8, b=0, nombre='eje_carretel', detalle=0, uv=.3)
    K.cano([(CARR, -.37, zr), (CARR - .12, -.42, zr + .08), (CARR - .12, -.50, zr + .08)], .012, cromo, seg=6, nombre='manivela', tapas=False, detalle=0, uv=.4)
    for x in (-3.8, -1.2, 1.4):
        for s in (-1, 1): K.caja((.06, .07, .06), (x, s * yl, ZB1 + .03), negro, r=0, nombre='apoyo_esc', detalle=0, uv=.3)
    for s in (-1, 1):   # mangueras de aspiración
        h = K.cil(.085, 3.4, (-4.45, s * 1.02, ZB1 + .105), manguera, eje='X', seg=10, b=0, nombre='aspiracion', detalle=1, uv=.9)
        for xa in (-4.45, -1.05): K.cil(.095, .12, (xa, s * 1.02, ZB1 + .105), amarillo, eje='X', seg=10, b=0, nombre='unión', detalle=1, uv=.4)
        for x in (-3.6, -2.2): K.caja((.05, .22, .03), (x, s * 1.02, ZB1 + .20), negro, r=0, nombre='fleje', detalle=0, uv=.3)
    K.cil(.10, .10, (1.55, 0, ZB1), cromo, eje='Z', seg=10, b=0, nombre='base_monitor', detalle=1, uv=.5)
    K.cano(curvar([(1.55, 0, ZB1 + .10), (1.55, 0, ZB1 + .22), (1.70, 0, ZB1 + .28), (2.00, 0, ZB1 + .30)], .05, n=2), .042, cromo, seg=8, nombre='monitor', detalle=1, uv=.8, r2=.036)
    K.cil(.05, .16, (2.0, 0, ZB1 + .30), cromo, eje='X', seg=10, r2=.032, b=0, nombre='boquilla', detalle=1, uv=.6)
    # ======== cola ========
    K.caja((.30, 2.0, .04), (-4.84, 0, ZB0 - .04), semilla, r=.005, n=1, nombre='estribo_cola', detalle=1, uv=.6)
    K.caja((.20, 1.5, .12), (-4.80, 0, .52), chasis, r=.01, n=1, nombre='soporte_estribo', detalle=1)
    K.cartel(img_chevron(), 2.14, .46, (XB0 - .004, 0, 1.28), rot=(0, 0, -90), nombre='chevron_cola', uv=1.8)
    for s in (-1, 1):
        for z, h, mt in ((1.55, .60, negro), (1.76, .20, colaluz), (1.55, .12, ambar), (1.37, .12, farolluz)):
            rel((.006 if mt == negro else .007, .17 if mt == negro else .12, h), (XB0 - (.0005 if mt == negro else .0015), s * 1.13, z), mt, r=.015, n=1, nombre='luz_cola')
        t = K.cano(curvar([(XB0 - .06, s * 1.10, .78), (XB0 - .06, s * 1.10, 1.72)], 0), .018, cromo, seg=8, nombre='baranda_cola', detalle=1, uv=.5)
    # persiana trasera
    x0, x1, z0, z1 = -.95, .95, 1.60, 2.20
    def pieza_cola(y0, y1, z0_, z1_, mat, sale=.004, grueso=.007):
        return rel((grueso, y1 - y0, z1_ - z0_), (XB0 - sale + grueso / 2, (y0 + y1) / 2, (z0_ + z1_) / 2), mat)
    pieza_cola(x0 - .045, x1 + .045, z0 - .045, z1 + .045, negro, sale=.003)
    pieza_cola(x0, x1, z0, z1, persiana, sale=.005, grueso=.008)
    for (a, b, c, d_) in ((x0 - .045, x1 + .045, z0 - .045, z0), (x0 - .045, x1 + .045, z1, z1 + .045), (x0 - .045, x0, z0 - .045, z1 + .045), (x1, x1 + .045, z0 - .045, z1 + .045)): pieza_cola(a, b, c, d_, alu, sale=.0045)
    pl2 = K.cartel(img_patente('AF 482 KD'), .40, .20, (XB0 - .004, 0, .90), rot=(0, 0, -90), nombre='patente_cola', uv=3.0)
    K.cartel(img_placa('BOMBEROS', 1500, 300, 215), 1.30, .26, (XB0 - .005, 0, 2.44), rot=(0, 0, -90), nombre='rotulo_cola', uv=2.4)
    # ======== vistas ========
    K.vista('persianas', (-1.0, -4.4, 1.7), (-1.0, -1.25, 1.6), 40)
    K.vista('bajos', (-6.5, -3.6, .35), (-2.5, 0, .6), 40)
    K.vista('rueda_tras', (-4.7, -3.4, .9), (-2.8, -1.2, .55), 30)
    K.vista('techo_cab', (7.2, -3.0, 5.0), (3.7, 0, 2.8), 30)
