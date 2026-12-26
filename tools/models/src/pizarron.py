# Pizarrón verde de pared (escuela): marco de madera, bandeja con tizas y borrador, restos de tiza borrada y una cuenta escrita.
# Origen: centro en X, frente = -Y, pared en y=+.06, apoyado en z=0 (alto 1,20).
from kit import *
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import random as _r

W, H, D = 5.0, 1.2, .12
YP = .06            # cara trasera (pared)
YF = -.012          # frente del marco
MA = .042           # ancho de la moldura lateral/superior
RB = .064           # alto del travesaño inferior
YT = -.058          # frente de la bandeja
ZP = .016           # tapa de la bandeja (plano donde apoyan las tizas)
YS = -.006          # plano de la superficie de escritura (hundido respecto del marco)

def pizarra_img():
    pw, ph = int((W - 2 * MA + .03) * 500), int((H - MA - RB + .03) * 500)
    rg = _r.Random(7); base = (47, 93, 70)
    im = Image.new('RGB', (pw, ph), base); d = ImageDraw.Draw(im, 'RGBA')
    # veladura general: la pintura nunca es pareja
    for _ in range(90):
        x, y = rg.randint(0, pw), rg.randint(0, ph); r = rg.randint(120, 420); a = rg.randint(3, 9)
        d.ellipse((x - r, y - r // 2, x + r, y + r // 2), fill=(255, 255, 255, a) if rg.random() < .6 else (0, 20, 10, a))
    im = im.filter(ImageFilter.GaussianBlur(40)); d = ImageDraw.Draw(im, 'RGBA')
    # barridos del borrador: arcos largos y lechosos
    estela = Image.new('L', (pw, ph), 0); e = ImageDraw.Draw(estela)
    for _ in range(46):
        x, y = rg.randint(-100, pw), rg.randint(0, ph - 90); l = rg.randint(260, 760); h = rg.randint(70, 150)
        e.rounded_rectangle((x, y, x + l, y + h), radius=h // 2, fill=rg.randint(10, 34))
    estela = estela.filter(ImageFilter.GaussianBlur(26))
    blanco = Image.new('RGB', (pw, ph), (214, 224, 214)); im = Image.composite(blanco, im, estela)
    # grano fino de tiza
    ru = Image.effect_noise((pw, ph), 40).convert('L').point(lambda v: 0 if v < 126 else 14)
    im = Image.composite(blanco, im, ru.filter(ImageFilter.GaussianBlur(1.5)))
    # escritura con tiza, bien suave
    txt = Image.new('L', (pw, ph), 0); t = ImageDraw.Draw(txt)
    fn = lambda n: ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf', n)
    def linea(x, y, s, n, paso=1.0):
        f = fn(n)
        for ch in s:
            t.text((x + rg.randint(-2, 2), y + rg.randint(-5, 5)), ch, font=f, stroke_width=2 if n >= 80 else 1, fill=rg.randint(190, 235)); x += t.textlength(ch, font=f) * paso + rg.randint(-1, 3)
    linea(150, 40, 'Lunes 14 de marzo', 110); t.line((150, 168, 1000, 172), fill=210, width=9)
    linea(150, 200, '245 + 38 = 283', 90)
    linea(150, 320, '12 × 4 = 48', 90)
    linea(150, 430, '90 ÷ 6 = 15', 90)
    linea(1500, 40, '3/5 + 1/5 = 4/5', 100)
    linea(1500, 170, 'Ana tiene 24 figuritas', 66); linea(1500, 245, 'y regala la mitad.', 66); linea(1500, 320, '¿Cuántas le quedan?', 66)
    linea(1500, 430, '24 ÷ 2 = 12', 90)
    f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf', 84)
    for k, s_ in enumerate(('  347', '+ 185', '─────', '  532')): t.text((960, 190 + k * 88), s_, font=f, stroke_width=2, fill=215)
    txt = txt.filter(ImageFilter.GaussianBlur(1.2)); r2 = Image.effect_noise((pw, ph), 70).convert('L').point(lambda v: 255 if v > 85 else 120)
    txt = Image.composite(txt, Image.new('L', (pw, ph), 0), r2).filter(ImageFilter.GaussianBlur(.6))
    # sombra de tiza arrastrada bajo la escritura (apenas)
    im = Image.composite(Image.new('RGB', (pw, ph), (232, 238, 228)), im, txt)
    # sombra del marco sobre la superficie
    sm = Image.new('L', (pw, ph), 0); s = ImageDraw.Draw(sm); b = 22
    s.rectangle((0, 0, pw, ph), fill=0); s.rectangle((int(.015 * 500) + b, int(.015 * 500) + b, pw - int(.015 * 500) - b, ph - int(.015 * 500) - b), fill=255)
    sm = sm.filter(ImageFilter.GaussianBlur(14)).point(lambda v: 255 - int(v * .5 + 0)); sm = sm.point(lambda v: int(v * .45))
    im = Image.composite(Image.new('RGB', (pw, ph), (8, 24, 16)), im, sm)
    return im, pw / 500, ph / 500

def modelo(K):
    K.jaula = .002
    mad = K.madera(0x8a5a30, eje='X', brillo=.5)
    madv = K.madera(0x8a5a30, eje='Z', brillo=.5)
    gris = K.metal('aluminio')
    felpa = K.tela(0x3b3f45, trama=300, arrugas=.1)
    tiza = K.liso(0xf2f1ea, rug=.95)
    tiza2 = K.liso(0xe8d36a, rug=.95)
    tiza3 = K.liso(0xe9b0bd, rug=.95)

    # --- superficie de escritura (lámina con la pintura, el borrado y la cuenta) ---
    im, aw, ah = pizarra_img()
    zc = RB + (H - MA - RB) / 2 - .0
    K.cartel(im, aw, ah, (0, YS, zc - .0), nombre='pizarra', uv=5.0)

    # --- marco: anillo de madera con canto redondeado, profundidad hasta la pared ---
    xi, zi0, zi1 = W / 2 - MA, RB, H - MA
    # cuatro listones con juntas de inglete (45°)
    X0, Z1 = W / 2, H
    pieza = {
        'sup': ([(-X0, Z1), (X0, Z1), (xi, zi1), (-xi, zi1)], 'X'),
        'inf': ([(-X0, 0), (-xi, zi0), (xi, zi0), (X0, 0)], 'X'),
        'izq': ([(-X0, 0), (-X0, Z1), (-xi, zi1), (-xi, zi0)], 'Z'),
        'der': ([(X0, 0), (xi, zi0), (xi, zi1), (X0, Z1)], 'Z')}
    for nm, (poli, ve) in pieza.items():
        K.extruir(poli, YP - YF, (0, YF, 0), mad if ve == 'X' else madv, eje='Y', r=0, n=1, nombre='marco_' + nm, uv=.5)
    # filete interior (labio) que sostiene la chapa de la pizarra
    # --- bandeja: perfil en U con labio delantero redondeado ---
    perfil = [(YP - .002, 0), (YT + .006, 0), (YT, .006), (YT, .033), (YT + .0075, .0375), (YT + .0135, .033), (YT + .0135, ZP), (YF - .004, ZP), (YF - .004, .060), (YP - .002, .060)]
    # (y, z) -> extruir eje X con poli=(y,z)
    K.extruir(perfil, W, (-W / 2, 0, 0), madv, eje='X', r=0, n=1, nombre='bandeja', uv=.5)

    # --- soportes metálicos de la bandeja (escuadras chicas bajo la tapa, visibles de lado) y tornillos horneados ---
    tornillos = []
    for x in [-2.35, -1.2, 0, 1.2, 2.35]:
        tornillos.append(K.cil(.0055, .0035, (x, YF - .0005, H - MA / 2), gris, eje='Y', rot=(90, 0, 0), seg=8, b=.001, nombre='tornillo', detalle=0, uv=.3))
    for p in tornillos: K.solo_relieve(p)

    # --- cinta de colgar: dos ganchos de chapa en el borde superior ---
    # --- tizas y borrador sobre la bandeja ---
    zt = ZP + .0055
    for (x, y, rz, m, l) in ((-1.35, -.036, 8, tiza, .082), (-1.33, -.047, -4, tiza2, .060), (-1.29, -.029, 12, tiza3, .071), (-1.38, -.0245, -6, tiza, .035)):
        K.cil(.0058, l, (x - l / 2 * cos(radians(rz)), y - l / 2 * sin(radians(rz)), zt), m, eje='X', rot=(0, 90, rz), seg=6, b=0, nombre='tiza', detalle=0, uv=.35)
    # borrador de madera con felpa y rastro de tiza
    bz = ZP
    bor = K.caja((.165, .054, .026), (1.12, -.034, bz + .013), mad, r=.004, n=1, nombre='borrador_madera', rot=(0, 0, 3), detalle=0, uv=.6)
    K.caja((.160, .050, .012), (1.12, -.034, bz + .006), felpa, r=0, nombre='borrador_felpa', rot=(0, 0, 3), detalle=0, uv=.5)
    # polvo de tiza acumulado en la bandeja
    pol = K.liso(0xdad9d0, rug=1)
    K.caja((.55, .028, .0008), (-.40, -.038, ZP + .0004), pol, r=0, nombre='polvo', detalle=0, uv=.4)
    K.caja((.30, .020, .0008), (1.55, -.036, ZP + .0004), pol, r=0, nombre='polvo2', detalle=0, uv=.3)

    K.vista('bandeja', (-1.3, -.42, .45), (-1.3, -.03, .02), 30)
    K.vista('esquina', (1.9, -.65, .55), (2.35, 0, .12), 30)
    K.vista('escritura', (-1.6, -1.4, .70), (-1.6, 0, .66), 38)
    K.vista('perfil', (3.0, -.7, .5), (2.5, 0, .1), 26)
