# Surtidor de nafta: zócalo, cuerpo blanco, cabezal azul con pantalla y teclado, 2 picos por lado (frente -Y y dorso +Y iguales).
from kit import *
from PIL import Image, ImageDraw, ImageFont

AZ, BL = 0x0b3d91, 0xf2f4f7
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'; FS = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

def pantalla():
    W, H = 840, 330; im = Image.new('RGB', (W, H), (8, 12, 10)); d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FB, 104); g = ImageFont.truetype(FS, 40)
    filas = [('LITROS', '024.35', (120, 255, 150)), ('PRECIO/L', '0987.5', (255, 200, 90)), ('IMPORTE $', '21354', (120, 255, 150))]
    for i, (t, v, c) in enumerate(filas):
        y0 = 8 + i * 106 if False else 6 + i * 108
        d.rounded_rectangle((10, y0, W - 10, y0 + 100), 8, fill=(14, 22, 16), outline=(40, 60, 46), width=2)
        d.text((24, y0 + 54), t, font=g, fill=tuple(int(a * .55) for a in c))
        d.text((W - 26, y0 + 50), v, font=f, fill=c, anchor='rm')
    return im

def teclado():
    W, H = 400, 250; im = Image.new('RGB', (W, H), (34, 36, 40)); d = ImageDraw.Draw(im); f = ImageFont.truetype(FS, 44)
    for r in range(3):
        for c in range(4):
            x, y = 14 + c * 96, 12 + r * 66; col = (205, 208, 212)
            if c == 3: col = (60, 150, 70) if r == 0 else (200, 60, 50) if r == 1 else (230, 190, 60)
            d.rounded_rectangle((x, y, x + 86, y + 56), 10, fill=col)
            t = str(r * 3 + c + 1) if c < 3 else ('OK', 'X', '0')[r]
            d.text((x + 43, y + 29), t, font=f, fill=(20, 20, 24) if c < 3 else (255, 255, 255), anchor='mm')
    d.rectangle((0, H - 36, W, H), fill=(22, 24, 28)); d.text((W // 2, H - 18), 'TARJETA / EFECTIVO', font=ImageFont.truetype(FS, 22), fill=(170, 175, 180), anchor='mm')
    return im

def placa(txt, c):
    W, H = 360, 100; im = Image.new('RGB', (W, H), c); d = ImageDraw.Draw(im); d.rectangle((0, 0, W - 1, H - 1), outline=(255, 255, 255), width=6)
    d.text((W // 2, H // 2), txt, font=ImageFont.truetype(FS, 52), fill=(255, 255, 255), anchor='mm'); return im

def modelo(K):
    blanco = K.pintura(BL, brillo=.42, desgaste=.2, grano=.25)
    azul = K.pintura(AZ, brillo=.4, desgaste=.4)
    gris = K.pintura(0x8d9196, brillo=.45, desgaste=.6)
    negro = K.plastico(0x1f2124, brillo=.35)
    goma = K.goma(0x17181a)
    cromo = K.metal('cromo')
    ace = K.metal('acero', eje='Z')
    hor = K.piedra('hormigon')

    # zócalo (base atornillada a la isla)
    K.caja((.72, .95, .07), (0, 0, 0), gris, r=.01, n=1, base=True, nombre='zocalo')
    K.caja((.66, .88, .03), (0, 0, .07), ace, r=.005, n=1, base=True, nombre='zocalo2', detalle=1)
    # cuerpo blanco
    cu = K.extruir(rrect(.62, .44, .05, 2), 1.10, en=(0, 0, .10), mat=blanco, r=.008, n=1, nombre='cuerpo')
    # faja azul inferior y zócalo de chapa
    K.extruir(rrect(.625, .445, .05, 2), .06, en=(0, 0, .10), mat=azul, r=.003, n=1, nombre='faja', detalle=1)
    # cornisa entre cuerpo y cabezal
    K.extruir(rrect(.68, .50, .06, 2), .035, en=(0, 0, 1.20), mat=gris, r=.006, n=1, nombre='cornisa')
    # cabezal azul
    K.extruir(rrect(.66, .47, .065, 2), .46, en=(0, 0, 1.235), mat=azul, r=.01, n=1, nombre='cabezal')
    # tapa superior con leve visera
    K.extruir(rrect(.70, .50, .07, 2), .055, en=(0, 0, 1.695), mat=blanco, r=.012, n=1, nombre='tapa')

    # rejillas, juntas y tornillos horneados
    rej = []
    for sy in (-1, 1):
        for i in range(6):
            rej.append(K.caja((.34, .004, .012), (0, sy * .2215, .15 + i * .022), negro, r=0, nombre='rejilla'))
        rej.append(K.caja((.003, .004, .98), (.155, sy * .2215, .65), gris, r=0, nombre='junta'))
        rej.append(K.caja((.003, .004, .98), (-.155, sy * .2215, .65), gris, r=0, nombre='junta'))
        rej.append(K.caja((.31, .004, .003), (0, sy * .2215, 1.14), gris, r=0, nombre='junta'))
        for x in (-.14, .14):
            for z in (.2, 1.13):
                rej.append(K.cil(.006, .004, (x, sy * .2215, z), cromo, eje='Y', seg=8, b=0, nombre='tornillo'))
    K.solo_relieve(*rej)

    for sy in (-1, 1):
        rz = 0 if sy < 0 else 180
        yf = sy * .2355
        # pantalla con marco
        K.caja((.46, .022, .195), (0, sy * .2345, 1.50), negro, r=.006, n=1, nombre='marco', detalle=1)
        K.cartel(pantalla(), .425, .167, (0, sy * .2462, 1.50), rot=(0, 0, rz), luz=.9, rug=.12, nombre='pantalla', uv=3)
        # teclado
        K.caja((.19, .014, .12), (0, sy * .2405, 1.33), negro, r=.004, n=1, nombre='marcot', detalle=1)
        K.cartel(teclado(), .172, .1075, (0, sy * .2480, 1.33), rot=(0, 0, rz), rug=.4, nombre='teclado', uv=3)
        # cartel de producto y placas de combustible
        for x, t, c in ((-.2, 'SUPER', (200, 40, 40)), (.2, 'DIESEL', (30, 120, 60))):
            K.cartel(placa(t, c), .17, .048, (x, sy * .2232, .60), rot=(0, 0, rz), rug=.4, nombre='placa', uv=2)
        # franja azul en el cabezal bajo la pantalla (cinta)
    # bocas de carga de manguera (sale del cabezal)
    # picos y mangueras
    def pico(x, sy, col):
        antes = set(K.P)
        yc = sy * .285
        hol = K.caja((.08, .085, .13), (x, yc, .755), negro, r=.004, n=1, nombre='portapico')
        K.solo_relieve(K.caja((.05, .05, .004), (x, yc, .821), K.liso(0x050505, rug=.9), r=0, nombre='boca'))
        K.caja((.06, .03, .03), (x, sy * .237, .79), negro, r=0, nombre='soporte', detalle=0)
        # hueco de portapico (oscuro) y pico
        K.cil(.0085, .16, (x, yc, .77), cromo, seg=6, b=0, nombre='boquilla', detalle=1)
        K.cil(.019, .045, (x, yc, .905), negro, seg=6, b=0, nombre='cuello', detalle=0)
        gz = [(x, yc, .91), (x, yc + sy * .004, .98), (x, yc + sy * .015, 1.04)]
        K.cano(gz, .0205, negro, seg=6, nombre='grip')
        K.cano(curvar([(x, yc - sy * .033, .935), (x, yc - sy * .033, .905), (x, yc + sy * .0, .905), (x, yc, .935)], .012, 2), .0055, col, seg=3, tapas=False, nombre='guarda', detalle=0)
        K.cil(.023, .028, (x, yc + sy * .015, 1.03), negro, seg=6, b=0, nombre='nudo', detalle=0)
        hp = curvar([(x, sy * .21, 1.175), (x, sy * .255, 1.17), (x, sy * .345, 1.12), (x, sy * .355, 1.02), (x, yc + sy * .03, 1.04), (x, yc + sy * .015, 1.055)], .05, 1)
        hp = hp[::1]
        K.cano(hp, .0135, goma, seg=4, nombre='manguera', detalle=1)
        K.cil(.019, .025, (x, sy * .21, 1.162), goma, eje='Y', seg=10, nombre='pasamuro') if False else None
        K.cil(.017, .03, (x, sy * .205, 1.17), cromo, seg=6, b=0, nombre='codo', detalle=0)
        return [K.P[n]['o'] for n in K.P if n not in antes]
    for sy in (-1, 1):
        for x, col in ((-.2, 0x3aa655), (.2, 0xd8382c)):
            pico(x, sy, K.pintura(col, brillo=.4))
    for sy in (-1, 1):
        for x, c in ((-.2, 0x30ff60), (.2, 0xff3a30)):
            K.solo_relieve(K.caja((.03, .006, .012), (x, sy * .2375, .885), K.luz(c, .7), r=0, nombre='piloto'))
    for sx, rz in ((1, 90), (-1, -90)):
        im = Image.new('RGB', (300, 200), (242, 244, 247)); d = ImageDraw.Draw(im); d.ellipse((60, 5, 240, 185), outline=(200, 30, 30), width=14); d.line((80, 150, 220, 40), fill=(200, 30, 30), width=14)
        d.text((150, 100), 'FUEGO', font=ImageFont.truetype(FS, 40), fill=(30, 30, 30), anchor='mm')
        K.cartel(im, .13, .087, (sx * .3115, 0, .95), rot=(0, 0, rz), rug=.5, nombre='aviso', uv=2)
        K.caja((.004, .004, .004), (sx * .312, 0, .5), blanco, r=0, nombre='x', detalle=0) if False else None
    # cartel lateral (advertencia) y cinta azul lateral
    K.vista('frente', (0, -1.6, 1.3), (0, 0, 1.25), 32)
    K.vista('picos', (.55, -.9, .95), (0, -.28, .95), 30)
    K.vista('cabezal', (-.5, -.6, 1.55), (0, -.22, 1.45), 30)
