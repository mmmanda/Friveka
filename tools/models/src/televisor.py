# Televisor de pared: marco fino, pantalla encendida con paisaje serrano, tapa trasera curva, soporte a la pared (+Y).
from kit import *
from PIL import Image, ImageDraw, ImageFilter
import random as _r

def paisaje():
    W, H = 1024, 640; im = Image.new('RGB', (W, H)); d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H; d.line((0, y, W, y), fill=(int(70 + 150 * t), int(130 + 100 * t), int(220 + 20 * t)))
    rg = _r.Random(7); cl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); cd = ImageDraw.Draw(cl)
    for _ in range(14):
        cx, cy = rg.randint(0, W), rg.randint(40, 260)
        for k in range(6): cd.ellipse((cx + k * 34 - 60, cy - 16 - rg.randint(0, 14), cx + k * 34 + 30, cy + 22), fill=(255, 255, 255, 120))
    im.paste(cl.filter(ImageFilter.GaussianBlur(10)), (0, 0), cl.filter(ImageFilter.GaussianBlur(10)))
    d = ImageDraw.Draw(im)
    import math
    for capa, (base, amp, col) in enumerate(((330, 90, (120, 140, 170)), (390, 80, (86, 110, 120)), (450, 60, (60, 96, 70)), (520, 30, (48, 120, 52)))):
        pts = [(0, H)]
        for x in range(0, W + 8, 8):
            y = base - amp * (.55 * math.sin(x / 150 + capa * 2) + .3 * math.sin(x / 57 + capa) + .15 * math.sin(x / 23 + capa * 5))
            pts.append((x, y))
        pts.append((W, H)); d.polygon(pts, fill=col)
    d.rectangle((0, 590, W, H), fill=(60, 140, 60))
    return im

def modelo(K):
    negro = K.plastico(0x15171a, brillo=.38)
    marco = K.pintura(0x1b1d20, brillo=.3, desgaste=.4)
    metal = K.metal('acero', eje='X')
    W, H, ZC = 2.8, 1.8, .9; P0 = -.125
    # marco frontal fino
    K.extruir(rrect(W, H, .02, 1), .03, en=(0, P0, ZC), mat=marco, eje='Y', r=.003, n=1, huecos=[rrect(W - .05, H - .05, .006, 1)], nombre='marco', detalle=1, uv=.5)
    # barra inferior (altavoz) algo más gruesa
    K.caja((W - .06, .035, .03), (0, P0 + .02, .03 + .012), marco, r=.004, n=1, nombre='barra', detalle=1, uv=.5) if False else None
    # pantalla
    K.cartel(paisaje(), W - .05, H - .05, (0, P0 + .013, ZC), luz=.55, rug=.1, nombre='pantalla', uv=4)
    K.solo_relieve(K.caja((.012, .004, .012), (W / 2 - .08, P0 - .001, .012), K.luz(0xff3a30, .6), r=0, nombre='led'))
    # tapa trasera curva: aros rrect escalonados hacia atrás
    aros = []
    for y, sx, sz in ((-.098, 1.0, 1.0), (-.03, .90, .88), (.125, .36, .24)):
        pts = rrect(W * sx, H * sz, .03 + .25 * (1 - sx), 1, 0, 0)
        aros.append([(x, y, ZC + z) for x, z in pts])
    K.loft([a[::-1] for a in aros], negro, cerrado=True, tapas=True, nombre='tapa', uv=.6, suave=50, detalle=1)
    # soporte a la pared: placa y brazos
    K.caja((.44, .012, .30), (0, .119, ZC), metal, r=.003, n=1, nombre='placa', uv=.5)
    for sx in (-1, 1): K.caja((.05, .02, .30), (sx * .18, .105, ZC), metal, r=.003, n=1, nombre='brazo', detalle=1, uv=.4)
    tor = [K.cil(.008, .004, (sx * .19, .126, ZC + sz * .12), metal, eje='Y', seg=8, b=0, nombre='tornillo') for sx in (-1, 1) for sz in (-1, 1)]; K.solo_relieve(*tor)
    K.vista('esquina', (-2.0, -1.0, 1.6), (-1.1, 0, 1.4), 35)
    K.vista('lado', (2.2, .1, 1.0), (.5, 0, .9), 35)
    K.vista('pared', (.6, 1.2, 1.1), (0, .1, .9), 35)
