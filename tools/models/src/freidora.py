# Freidora doble de acero inoxidable: dos cubas con aceite dorado, canastos de alambre con papas, mangos, perillas y termostato. Borde de trabajo a z=.95.
from kit import *
from PIL import Image, ImageDraw, ImageFont
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def F(s): return ImageFont.truetype(FB, s)

def termo():
    W, H = 128, 128; im = Image.new('RGB', (W, H), (240, 240, 236)); d = ImageDraw.Draw(im)
    d.ellipse((6, 6, W - 7, H - 7), outline=(40, 40, 40), width=6)
    for i in range(9):
        a = radians(-150 + i * 37.5); d.line((64 + 40 * cos(a), 64 + 40 * sin(a), 64 + 52 * cos(a), 64 + 52 * sin(a)), fill=(40, 40, 40), width=4)
    d.text((64, 88), '180', font=F(24), fill=(200, 40, 30), anchor='mm'); d.line((64, 64, 90, 40), fill=(200, 40, 30), width=5); return im

def modelo(K):
    acero = K.metal('acero', eje='X'); cromo = K.metal('cromo')
    negro = K.plastico(0x1c1e22)
    rojo = K.plastico(0xc8252b, brillo=.4)
    aceite = K.pintura(0xd9a520, brillo=.9, desgaste=0)
    papa = K.pintura(0xe8c35a, brillo=.5, desgaste=.1)
    alambre = K.metal('aluminio')
    for sx in (-1, 1):
        for sy in (-1, 1):
            K.cil(.03, .12, (sx * .45, sy * .34, 0), cromo, seg=12, b=.004, nombre='pata', uv=.4)
            K.cil(.045, .02, (sx * .45, sy * .34, 0), negro, seg=12, b=.004, nombre='zapata', detalle=1)
    # armario inferior
    K.caja((.98, .68, .72), (0, .03, .12), acero, r=0, base=True, nombre='armario', uv=.5)
    for x in (-.25, .25): K.caja((.44, .02, .60), (x, -.315, .18), acero, r=0, base=True, nombre='puerta', uv=.5)
    for x in (-.04, .04): K.caja((.02, .03, .16), (x, -.325, .50), cromo, r=0, nombre='tirador', detalle=0)
    # cuerpo superior con cubas: dos cubas a z=.95 hacia abajo
    K.caja((1.0, .70, .10), (0, .03, .84), acero, r=0, base=True, nombre='control', uv=.5)
    for x in (-.25, .25):
        K.caja((.40, .46, .012), (x, .07, .95 - .012), aceite, r=0, nombre='aceite', uv=.5)
        for sx in (-1, 1): K.caja((.02, .48, .03), (x + sx * .21, .07, .95), acero, r=0, nombre='bordecuba', detalle=1, uv=.4)
        K.caja((.44, .02, .03), (x, -.18, .95), acero, r=0, nombre='bordef', detalle=1, uv=.4)
        K.caja((.44, .02, .03), (x, .32, .95), acero, r=0, nombre='bordet', detalle=1, uv=.4)
        # canasto: aro de alambre, papas y mango
        for sy in (-1, 1): K.caja((.32, .012, .08), (x, .07 + sy * .174, .93), alambre, r=0, nombre='canasto', detalle=1, uv=.5)
        for sx in (-1, 1): K.caja((.012, .36, .08), (x + sx * .154, .07, .93), alambre, r=0, nombre='canasto2', detalle=1, uv=.5)
        K.cano([(x, -.10, .98), (x, -.30, 1.00), (x, -.39, 1.05)], .014, negro, seg=8, nombre='mango', detalle=0)
    # papas fritas: prototipo y copias sin rotar
    p0 = K.caja((.03, .03, .05), (-.33, .02, .955), papa, r=0, nombre='papa', detalle=0, uv=.4)
    offs = [(0, .04), (.05, 0), (.10, .05), (.03, .10), (.08, .12), (.13, .02), (-.04, .08), (.01, .14)]
    K.copias(p0, [((dx, dy, (i % 3) * .012), 0) for i, (dx, dy) in enumerate(offs)] + [((dx + .5, dy, (i % 3) * .012), 0) for i, (dx, dy) in enumerate([(0, 0)] + offs)])
    # salpicadero trasero con termostato y luz
    K.caja((1.0, .06, .25), (0, .38, .95), acero, r=0, base=True, nombre='salpic', uv=.5)
    K.caja((.14, .03, .08), (.0, .335, 1.06), negro, r=0, nombre='panelt', detalle=1, uv=.4)
    K.cartel(termo(), .08, .08, (.0, .319, 1.06), rot=(0, 0, 180), rug=.4, nombre='termo', detalle=1, uv=2)
    # panel frontal con perillas
    K.caja((.98, .02, .10), (0, -.325, .84), negro, r=0, base=True, nombre='panelc', detalle=1, uv=.4)
    for x in (-.30, -.14, .14, .30):
        K.cil(.028, .04, (x, -.345, .89), rojo, eje='Y', seg=12, b=.003, nombre='perilla', detalle=1, uv=.4)
    K.vista('cubas', (.8, -1.0, 1.6), (0, 0, .95), 45)
    K.vista('frente', (-.6, -1.1, .9), (0, -.4, .8), 45)
    K.vista('atras', (-.9, 1.0, 1.5), (0, .2, .9), 45)
