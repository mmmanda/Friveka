# Pochoclera de cine: base roja, cabina de vidrio real con montaña de pochoclo, olla de acero colgante, techo rojo a dos aguas con moldura dorada y luz cálida.
from kit import *
from PIL import Image, ImageDraw, ImageFont
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def F(s): return ImageFont.truetype(FB, s)

def letrero():
    W, H = 512, 128; im = Image.new('RGB', (W, H), (120, 14, 20)); d = ImageDraw.Draw(im)
    d.rectangle((6, 6, W - 7, H - 7), outline=(250, 210, 90), width=6); d.text((W // 2, H // 2), 'POCHOCLOS', font=F(70), fill=(255, 226, 120), anchor='mm'); return im

def modelo(K):
    rojo = K.pintura(0xd2232a, brillo=.5, desgaste=.3)
    rojo2 = K.pintura(0xa8161c, brillo=.45, desgaste=.3)
    oro = K.metal('dorado'); acero = K.metal('acero', eje='X'); cromo = K.metal('cromo')
    negro = K.plastico(0x1c1e22)
    poch = K.luz(0xf6d98a, 1.0)
    poch2 = K.pintura(0xe8b860, brillo=.6, desgaste=.1)
    vid = K.vidrio(0xdbe9ee, .15)
    luzc = K.luz(0xffc070, 3)
    # base roja con zócalo, moldura y mesada
    K.caja((1.8, 1.6, .06), (0, 0, 0), negro, r=0, base=True, nombre='zocalo', detalle=1, uv=.4)
    K.caja((1.76, 1.56, .74), (0, 0, .06), rojo, r=.02, n=2, base=True, nombre='base', uv=.5)
    K.caja((1.80, 1.60, .03), (0, 0, .80), oro, r=.006, n=1, base=True, nombre='moldura', uv=.5)
    for x in (-.45, .45): K.caja((.7, .02, .44), (x, -.775, .20), rojo2, r=0, base=True, nombre='panel', detalle=1, uv=.4)
    K.caja((.7, .04, .02), (0, -.79, .62), cromo, r=0, base=True, nombre='bandeja', detalle=1, uv=.4)
    K.cartel(letrero(), .8, .20, (0, -.787, .33), luz=.5, rug=.3, nombre='letrero', detalle=1, uv=2)
    # cabina: 4 postes dorados, vidrio real en 4 lados, techo
    ZC0, ZC1 = .83, 1.40
    for sx in (-1, 1):
        for sy in (-1, 1): K.caja((.06, .06, ZC1 - ZC0), (sx * .75, sy * .65, ZC0), oro, r=0, base=True, nombre='poste', uv=.5)
    K.caja((1.5, .02, ZC1 - ZC0), (0, -.65, ZC0), vid, r=0, base=True, nombre='vidrio')
    K.caja((1.5, .02, ZC1 - ZC0), (0, .65, ZC0), vid, r=0, base=True, nombre='vidrio')
    for sx in (-1, 1): K.caja((.02, 1.24, ZC1 - ZC0), (sx * .75, 0, ZC0), vid, r=0, base=True, nombre='vidrio')
    K.caja((1.66, 1.46, .05), (0, 0, ZC1), oro, r=0, base=True, nombre='cornisa', uv=.5)
    # techo rojo a dos aguas (extruido en Y) + moldura dorada
    K.extruir([(-.90, 0), (.90, 0), (0, .20)], 1.60, en=(0, -.80, 1.45), mat=rojo, eje='Y', r=0, nombre='techo', uv=.5)
    for sx in (-1, 1): K.caja((.92, 1.6, .03), (sx * .45, 0, 1.45 + .12), oro, rot=(0, sx * -15, 0), r=0, nombre='aleron', detalle=0) if False else None
    K.caja((.10, 1.6, .06), (0, 0, 1.64), oro, r=.01, n=1, base=True, nombre='cumbrera', detalle=1, uv=.4)
    K.esfera(.04, (0, -.76, 1.62), oro, seg=8, ani=4, nombre='remate', detalle=0)
    # luces cálidas bajo el techo
    for x in (-.5, 0, .5): K.esfera(.05, (x, -.55, ZC1 - .05), luzc, seg=8, ani=4, nombre='foco', detalle=1)
    # bandeja interna y montaña de pochoclo
    K.caja((1.5, 1.24, .03), (0, 0, ZC0), acero, r=0, base=True, nombre='piso', detalle=0, uv=.5)
    p0 = K.esfera(.07, (0, .2, ZC0 + .08), poch, seg=6, ani=3, nombre='poch', detalle=0, uv=.6)
    offs = []
    for cx, cy, R, hh in ((0, .2, .55, .40), (0, -.3, .35, .16)):
        for i in range(-5, 6):
            for j in range(-4, 5):
                x = i * .15 + (.075 if j % 2 else 0); y = j * .15
                d = sqrt(x * x + y * y)
                if d < R:
                    z = .08 + hh * (1 - d / R) * .9
                    offs.append((cx + x, cy + y, z))
    offs = [o for o in offs if abs(o[0]) < .70 and abs(o[1]) < .60]
    for q in range(len(offs)):
        pass
    K.esfera(1, (0, .2, ZC0 + .03), poch2, seg=10, ani=5, esc=(.56, .50, .28), z0=0, nombre='monton', detalle=3, uv=.8)
    K.esfera(1, (0, -.3, ZC0 + .03), poch2, seg=6, ani=3, esc=(.35, .32, .12), z0=0, nombre='monton2', detalle=3, uv=.8)
    base_o = (0, .2, .08)
    lista = [((o[0] - base_o[0], o[1] - base_o[1], o[2] - base_o[2]), 0) for o in offs[1:]]
    K.copias(p0, lista)
    # olla de acero colgante con tapa y brazo
    K.cano([(.0, .2, 1.40), (.0, .2, 1.36)], .012, acero, seg=6, nombre='varilla', detalle=1)
    K.cil(.20, .12, (0, .2, 1.24), acero, seg=18, b=.004, nombre='olla', uv=.6)
    K.cil(.21, .03, (0, .2, 1.36), cromo, seg=18, b=0, nombre='bordeolla', detalle=0)
    K.cano([(.20, .2, 1.33), (.34, .2, 1.37)], .010, negro, seg=6, nombre='manguito', detalle=0)
    # pala y cubeta en la mesada lateral
    K.caja((.24, .24, .10), (.62, -.30, .83), rojo2, r=0, nombre='cubeta', detalle=0, uv=.4)
    K.vista('cabina', (1.2, -1.6, 1.3), (0, 0, 1.0), 45)
    K.vista('techo', (1.6, -1.4, 1.9), (0, 0, 1.6), 40)
    K.vista('base', (-1.0, -1.6, .8), (0, -.6, .5), 45)
