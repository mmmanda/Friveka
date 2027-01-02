# Mesa de altar de piedra clara con arcada al frente, mantel blanco con caída bordada. Sin candelabros (la altura fija es 1,0 m).
from kit import *
from PIL import Image, ImageDraw

def bordado():
    W, H = 256, 128; im = Image.new('RGB', (W, H), (246, 244, 238)); d = ImageDraw.Draw(im)
    d.rectangle((4, 4, W - 5, H - 5), outline=(196, 160, 72), width=4); d.rectangle((12, 12, W - 13, H - 13), outline=(196, 160, 72), width=1)
    cx, cy = W // 2, H // 2
    d.rectangle((cx - 5, cy - 34, cx + 5, cy + 34), fill=(196, 160, 72)); d.rectangle((cx - 24, cy - 14, cx + 24, cy - 4), fill=(196, 160, 72))
    for k in range(-2, 3):
        for s in (-1, 1):
            x = cx + s * (60 + 28 * abs(k)); y = cy + k * 10
            d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(196, 160, 72))
    return im

def arco(x, z0, ancho, zt, n):
    r = ancho / 2; pts = [(x - r, z0), (x - r, zt - r)]
    for k in range(1, n):
        a = pi * k / n; pts.append((x - r * cos(a), zt - r + r * sin(a)))
    pts += [(x + r, zt - r), (x + r, z0)]
    return pts

def modelo(K):
    pie = K.piedra('marmol', 0xe9e1d0)
    pie2 = K.piedra('revoque', 0xd8cfba)
    tela = K.tela(0xf7f5ee, trama=220, arrugas=.35)
    oro = K.metal('dorado')
    K.caja((5.0, 2.0, .08), (0, 0, 0), pie2, r=0, base=True, nombre='zocalo', uv=.6)
    hu = [arco(x, .08, .8, .80, 10) for x in (-1.65, -.55, .55, 1.65)]
    K.extruir([(-2.2, .08), (2.2, .08), (2.2, .88), (-2.2, .88)], .25, en=(0, -.85, 0), mat=pie, eje='Y', r=0, nombre='arcada', huecos=hu, uv=.6)
    K.caja((4.4, 1.45, .80), (0, .125, .08), pie, r=0, base=True, nombre='cuerpo', uv=.6)
    K.caja((4.8, 1.80, .06), (0, 0, .88), pie2, r=.015, n=2, base=True, nombre='losa', uv=.6)
    # columnillas en los pilares de la arcada
    for x in (-2.2, -1.1, 1.1, 2.2):
        K.cil(.075, .72, (x, -.90, .08), pie2, eje='Z', seg=14, b=.004, nombre='columna', detalle=1)
        K.cil(.095, .04, (x, -.90, .08), pie2, eje='Z', seg=14, b=.006, nombre='basa', detalle=0)
        K.cil(.095, .04, (x, -.90, .76), pie2, eje='Z', seg=14, b=.006, nombre='capitel', detalle=0)
    # mantel
    K.caja((4.6, 1.76, .03), (0, 0, .97), tela, r=.012, n=2, base=True, nombre='mantel', uv=.8)
    K.caja((1.6, .02, .42), (0, -.895, .55), tela, r=0, base=True, nombre='caida', uv=.8)
    K.cartel(bordado(), 1.5, .38, (0, -.907, .77), rug=.3, nombre='bordado', detalle=1, uv=2)
    K.caja((1.6, .024, .03), (0, -.905, .56), oro, r=0, nombre='galon', detalle=1)
    for sx in (-1, 1):
        K.caja((.02, 1.0, .30), (sx * 2.31, 0, .67), tela, r=0, base=True, nombre='caida_lado', detalle=1, uv=.8)
    # cornisa bajo la losa y sillares en relieve
    K.caja((4.5, 1.55, .04), (0, .075, .84), pie2, r=.01, n=1, base=True, nombre='cornisa', detalle=1, uv=.6)
    K.solo_relieve(*[K.caja((4.38, .006, .008), (0, .85 + .0, .08 + .16 * k), pie2, r=0, nombre='junta') for k in range(1, 5)])
    K.solo_relieve(*[K.caja((.008, .006, .78), (-2.0 + .8 * k, .85, .08), pie2, r=0, base=True, nombre='junta2') for k in range(0, 6)])
    for k in range(-3, 4): K.caja((.02, .012, .40), (k * .22, -.9, .55), tela, r=0, base=True, nombre='pliegue', detalle=0, uv=.8)
    K.vista('frente', (0, -5.0, 1.6), (0, 0, .5), 42)
    K.vista('arcada', (-1.2, -2.0, .7), (-.5, -.9, .45), 45)
    K.vista('bordado', (.4, -1.6, 1.1), (0, -.8, .65), 38)
