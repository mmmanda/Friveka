# Cabina de ascensor (interior): carcasa de acero cepillado, zócalo de madera bajo pasamanos, espejo atrás, techo con panel luminoso,
# piso de goma con tachas, botonera y placa de capacidad en los retornos del frente, umbral de aluminio. Abierta en -Y.
from kit import *
from PIL import Image, ImageDraw, ImageFont

IX, YB, YF = .81, .76, -.76      # semiancho interior, fondo interior, cara interior de los retornos del frente
ZP, ZT = .03, 2.42               # piso terminado y cielorraso
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

def U(t0, t1):
    """planta en U (abierta al frente) entre el espesor t0 y t1 medido desde la cara interior de las paredes (t>0 hacia afuera)"""
    a, b = IX + t1, IX + t0
    return [(-a, YF - .04), (-a, YB + t1), (a, YB + t1), (a, YF - .04), (b, YF - .04), (b, YB + t0), (-b, YB + t0), (-b, YF - .04)]

def modelo(K):
    inox = K.metal('acero', eje='Z', brillo=.5); inoxX = K.metal('acero', eje='X'); alu = K.metal('aluminio', eje='X'); cromo = K.metal('cromo')
    mad = K.madera(0x9a6a3c, eje='Z', brillo=.42)
    blanco = K.pintura(0xeceae4, brillo=.3, desgaste=.2); negro = K.plastico(0x1d1f22, brillo=.5)

    def piso(N):
        d = N.celdas(60, 'F1', None, 0); dome = N.rango(d, .0, .42, 1, 0)
        col = N.mezcla(N.rango(N.ruido(6, 3, .6), .3, .7, 0, .25), lin(0x5b5f64), lin(0x70747a))
        col = N.mezcla(N.mat('MULTIPLY', dome, .8), col, lin(0x84888e))
        return dict(color=col, rug=.8, relieve=dome, prof=.0016)
    goma = K.material('pisocab', piso)
    def espejo(N):
        x = N.xyz(); t = N.mat('ADD', N.mat('MULTIPLY', x[0], .8), N.mat('MULTIPLY', x[2], .5))
        banda = N.onda(1.1, 'X', 0, 1, N.vec(t, 0, 0))
        col = N.mezcla(N.rango(banda, .3, .7), lin(0xa9b3ba), lin(0xdde4e9))
        return dict(color=col, rug=.035, metal=1)
    esp = K.material('espejocab', espejo)
    luzm = K.luz(0xfff4dc, 1.4)

    # ---------- carcasa de acero (planta en U, un solo cuerpo) ----------
    K.extruir(U(0, .04), ZT - ZP, (0, 0, ZP), inox, r=0, nombre='carcasa', uv=.9)
    # piso
    K.caja((2 * IX + .08, 1.6, ZP), (0, 0, 0), goma, r=0, base=True, nombre='piso', uv=.7)
    # zócalo de acero, tablero de madera y tapajunta bajo el pasamanos
    K.extruir(U(-.010, 0), .075, (0, 0, ZP), inox, r=0, nombre='zocalo', uv=.6, detalle=1)
    K.extruir(U(-.007, 0), .72, (0, 0, ZP + .075), mad, r=0, nombre='tablero', uv=1.1)
    K.extruir(U(-.016, 0), .032, (0, 0, ZP + .795), inox, r=0, nombre='tapajunta', uv=.5, detalle=1)
    # juntas verticales del acero (solo relieve)
    # tablero: ranuras verticales (solo relieve)
    ran = [K.caja((.004, .005, .62), (sx * (IX - .007 - .0005), y, ZP + .075 + .36), negro, r=0, nombre='ranura') for sx in (-1, 1) for y in (-.40, .12, .52)]
    ran += [K.caja((.005, .004, .62), (x, YB - .007 - .0005, ZP + .075 + .36), negro, r=0, nombre='ranura') for x in (-.45, 0, .45)]
    K.solo_relieve(*ran)

    # ---------- retornos del frente, cabezal y umbral ----------
    L, W = .48, IX - .48
    for sx in (-1, 1): K.caja((W, .04, 2.1 - ZP), (sx * (L + W / 2), YF - .02, ZP), inox, r=0, base=True, nombre='retorno', uv=.7)
    K.caja((2 * IX + .08, .04, 2.5 - 2.1), (0, YF - .02, 2.1), inox, r=0, base=True, nombre='cabezal', uv=.4)
    K.caja((2 * L, .12, .036), (0, YF + .06 - .04, 0), alu, r=0, base=True, nombre='umbral', uv=.8)
    est = [K.caja((2 * L - .01, .006, .0025), (0, YF + .024 + .018 * i, .0365), alu, r=0, nombre='estria') for i in range(5)]
    K.solo_relieve(*est)

    # ---------- espejo con marco ----------
    zc = 1.62
    K.caja((1.24, .006, 1.2), (0, YB - .004, zc), esp, r=0, nombre='espejo', uv=.4)
    K.extruir(rrect(1.34, 1.30, .012, 2, 0, zc), .014, (0, YB - .014, 0), inox, eje='Y', huecos=[rrect(1.24, 1.2, .004, 1, 0, zc)], r=0, uv=.6, detalle=1, nombre='marco')

    # ---------- pasamanos de caño con soportes ----------
    zr, d = .93, .06
    ruta = curvar([(-IX + d, -.60, zr), (-IX + d, YB - d, zr), (IX - d, YB - d, zr), (IX - d, -.60, zr)], .09, 6)
    ruta = [(-IX, -.60, zr), (-IX + .012, -.60, zr)] + ruta + [(IX - .012, -.60, zr), (IX, -.60, zr)]
    K.cano(ruta, .0185, cromo, seg=8, nombre='pasamanos', detalle=1)
    for x, y, e, s in ((-IX, -.15, 'X', 1), (-IX, .40, 'X', 1), (IX, -.15, 'X', -1), (IX, .40, 'X', -1), (-.40, YB, 'Y', -1), (.40, YB, 'Y', -1)):
        if e == 'X': K.cil(.007, d, (x, y, zr), cromo, eje='X', seg=6, b=0, rot=(0, 90 if s > 0 else -90, 0), nombre='soporte', detalle=0); K.cil(.02, .006, (x, y, zr), cromo, seg=8, b=0, rot=(0, 90 if s > 0 else -90, 0), nombre='roseta', detalle=0)
        else: K.cil(.007, d, (x, y, zr), cromo, seg=6, b=0, rot=(90, 0, 0), nombre='soporte', detalle=0); K.cil(.02, .006, (x, y, zr), cromo, seg=6, b=0, rot=(90, 0, 0), nombre='roseta', detalle=0)

    # ---------- cielorraso con panel luminoso, marco, cámara y rejilla ----------
    K.extruir(rrect(2 * IX + .08, 1.6, .01, 1), .08, (0, 0, ZT), blanco, huecos=[rrect(1.1, .9, .04, 2, 0, .02)], r=0, uv=.6, nombre='cielorraso')
    K.caja((1.08, .88, .008), (0, .02, ZT + .022), luzm, r=0, nombre='panel')
    K.extruir(rrect(1.17, .97, .05, 2, 0, .02), .012, (0, 0, ZT - .012), inox, huecos=[rrect(1.1, .9, .04, 2, 0, .02)], r=0, nombre='marco_luz', detalle=1)
    K.cil(.055, .01, (-.62, .55, ZT - .01), inox, seg=12, b=0, nombre='base_cam', detalle=0)
    K.esfera(.042, (-.62, .55, ZT - .01), negro, z0=-1, z1=0, seg=10, ani=3, nombre='camara', detalle=0)
    K.caja((.22, .50, .006), (.72, 0, ZT - .003), inox, r=0, nombre='rejilla', detalle=0)
    K.solo_relieve(*[K.caja((.17, .008, .004), (.72, -.2 + .0571 * i, ZT - .008), negro, r=0, nombre='lama') for i in range(8)])

    # ---------- botonera en el retorno derecho ----------
    fb = lambda n: ImageFont.truetype(FB, n)
    PW, PH, S = .17, .78, 1500
    im = Image.new('RGB', (int(PW * S), int(PH * S)), (170, 174, 178)); dr = ImageDraw.Draw(im); w, h = im.size
    dr.rectangle((4, 4, w - 5, h - 5), outline=(120, 124, 128), width=3)
    dr.rounded_rectangle((26, 24, w - 26, 118), 8, fill=(18, 18, 20), outline=(95, 98, 102), width=4)
    def boton(cx, cy, r, txt, lit=False, f=34):
        dr.ellipse((cx - r - 5, cy - r - 5, cx + r + 5, cy + r + 5), fill=(92, 95, 99))
        dr.ellipse((cx - r - 1, cy - r - 1, cx + r + 1, cy + r + 1), fill=(228, 230, 232))
        dr.ellipse((cx - r + 4, cy - r + 4, cx + r - 4, cy + r - 4), fill=(206, 209, 212))
        dr.arc((cx - r + 4, cy - r + 4, cx + r - 4, cy + r - 4), 200, 340, fill=(250, 250, 250), width=3)
        if lit: dr.ellipse((cx - r - 9, cy - r - 9, cx + r + 9, cy + r + 9), outline=(255, 170, 40), width=4)
        if txt: dr.text((cx, cy), txt, font=fb(f), fill=(30, 32, 36), anchor='mm')
    y = 175
    for a, b in ((8, 7), (6, 5), (4, 3), (2, 1)):
        boton(w * .30, y, 30, str(a)); boton(w * .70, y, 30, str(b), lit=(b == 3 or a == 3)); y += 92
    boton(w * .30, y, 30, 'PB', f=28); boton(w * .70, y, 30, 'SS', f=26); y += 100
    dr.line((26, y - 48, w - 26, y - 48), fill=(130, 134, 138), width=2)
    boton(w * .30, y, 30, ''); dr.polygon([(w * .30 - 17, y), (w * .30 - 2, y - 11), (w * .30 - 2, y + 11)], fill=(30, 32, 36)); dr.polygon([(w * .30 + 17, y), (w * .30 + 2, y - 11), (w * .30 + 2, y + 11)], fill=(30, 32, 36))
    boton(w * .70, y, 30, ''); dr.polygon([(w * .70 - 2, y), (w * .70 - 17, y - 11), (w * .70 - 17, y + 11)], fill=(30, 32, 36)); dr.polygon([(w * .70 + 2, y), (w * .70 + 17, y - 11), (w * .70 + 17, y + 11)], fill=(30, 32, 36))
    y += 100
    boton(w * .50, y, 34, '', lit=True); dr.arc((w * .5 - 15, y - 17, w * .5 + 15, y + 11), 180, 360, fill=(30, 32, 36), width=5); dr.line((w * .5 - 16, y + 11, w * .5 + 16, y + 11), fill=(30, 32, 36), width=5); dr.ellipse((w * .5 - 4, y + 14, w * .5 + 4, y + 22), fill=(30, 32, 36))
    y += 90
    dr.rounded_rectangle((w * .5 - 62, y, w * .5 + 62, y + 118), 10, fill=(70, 73, 77))
    for i in range(5):
        for j in range(9): dr.ellipse((w * .5 - 52 + j * 12.5, y + 14 + i * 21 - 3, w * .5 - 52 + j * 12.5 + 7, y + 14 + i * 21 + 4), fill=(20, 21, 24))
    dr.text((w * .5, y + 142), 'ALARMA / INTERCOM', font=fb(15), fill=(60, 62, 66), anchor='mm')
    K.caja((PW + .012, .010, PH + .012), (.65, YF + .005, 1.2), inox, r=.003, n=1, nombre='placa_bot', detalle=1)
    K.cartel(im, PW, PH, (.65, YF - .0003 + .0105, 1.2), rot=(0, 0, 180), rug=.4, uv=4.5, nombre='botonera')
    dp = Image.new('RGB', (360, 150), (8, 6, 4)); d2 = ImageDraw.Draw(dp)
    d2.text((150, 78), '3', font=fb(120), fill=(255, 150, 30), anchor='mm'); d2.polygon([(255, 100), (305, 100), (280, 50)], fill=(255, 150, 30))
    K.cartel(dp, .150, .062, (.65, YF + .0105 - .0003, 1.53 - .005), rot=(0, 0, 180), luz=.9, rug=.3, uv=1.5, nombre='visor')

    # ---------- placa de capacidad en el retorno izquierdo ----------
    pl = Image.new('RGB', (600, 400), (214, 217, 219)); d3 = ImageDraw.Draw(pl)
    d3.rectangle((6, 6, 593, 393), outline=(60, 62, 66), width=5)
    d3.text((300, 62), 'CAPACIDAD', font=fb(52), fill=(30, 32, 36), anchor='mm')
    d3.text((300, 150), '630 kg', font=fb(84), fill=(20, 22, 26), anchor='mm')
    d3.text((300, 225), '8 PERSONAS', font=fb(52), fill=(30, 32, 36), anchor='mm')
    d3.line((40, 275, 560, 275), fill=(90, 92, 96), width=3)
    d3.text((300, 322), 'EN CASO DE EMERGENCIA', font=fb(30), fill=(60, 62, 66), anchor='mm')
    d3.text((300, 362), 'USE LA ALARMA', font=fb(30), fill=(60, 62, 66), anchor='mm')
    K.caja((.152, .008, .108), (-.65, YF + .004, 1.55), inox, r=.002, n=1, nombre='placa_cap', detalle=1)
    K.cartel(pl, .14, .0933, (-.65, YF + .0084 - .0003, 1.55), rot=(0, 0, 180), rug=.45, uv=2, nombre='capacidad')

    K.vista('fondo', (0, -1.9, 1.45), (0, .3, 1.25), 55)
    K.vista('botonera', (.0, -.30, 1.35), (.65, -.76, 1.3), 40)
    K.vista('techo', (0, -1.0, 1.2), (0, .1, 2.4), 60)
    K.vista('piso', (.2, -1.5, 1.3), (0, 0, .5), 50)
