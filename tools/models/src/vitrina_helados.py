# Vitrina heladera con vidrio curvo (K.vidrio): dos filas de 5 bachas de acero con helados de colores, montañas espatuladas y cartelitos de sabor. Base con tinte.
from kit import *
from PIL import Image, ImageDraw, ImageFont
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def F(s): return ImageFont.truetype(FB, s)

def cartelito(t, col):
    W, H = 256, 80; im = Image.new('RGB', (W, H), (252, 250, 244)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 16), fill=col); d.text((W // 2, 48), t, font=F(30), fill=(30, 40, 70), anchor='mm')
    d.rectangle((0, 0, W - 1, H - 1), outline=(60, 70, 100), width=3); return im

SAB = [('VAINILLA', 0xf3e6b8), ('CHOCOLATE', 0x5a3420), ('FRUTILLA', 0xf08aa0), ('DULCE LECHE', 0xc48a3c), ('MENTA', 0x7ad3a8),
       ('LIMON', 0xf0e34a), ('BANANA', 0xf6de78), ('CEREZA', 0xb0284a), ('TIRAMISU', 0xa88460), ('CREMA AM.', 0xf8f2dc)]

def modelo(K):
    tin = K.pintura(0x1d3f9b, brillo=.4, tinte=1, desgaste=.4)
    negro = K.plastico(0x1c1e22); cromo = K.metal('cromo'); acero = K.metal('acero', eje='X')
    blanco = K.pintura(0xeeeeee, brillo=.5)
    vid = K.vidrio(0xbcdde8, .2); luzc = K.luz(0xe8f4ff, 3)
    # base con tinte
    K.caja((1.6, .78, .06), (0, 0, 0), negro, r=0, base=True, nombre='zocalo', detalle=1, uv=.4)
    K.caja((1.6, .78, .68), (0, 0, .06), tin, r=.012, n=2, base=True, nombre='base', uv=.5)
    for x in (-.6, -.2, .2, .6): K.caja((.36, .02, .46), (x, -.395, .12), tin, r=0, base=True, nombre='panel', detalle=1, uv=.4)
    K.caja((1.4, .02, .03), (0, -.395, .64), cromo, r=0, nombre='guarda', detalle=1, uv=.4)
    K.caja((1.6, .78, .03), (0, 0, .74), acero, r=0, base=True, nombre='tapa', uv=.5)
    # cubeta interior (pared negra) con hueco: bachas
    Z0, Z1 = .77, 1.25
    K.caja((1.56, .70, .04), (0, 0, .77), acero, r=0, base=True, nombre='cuba', uv=.5)
    # fila frontal (y=-.17, z=.87 borde) y fila trasera elevada
    filas = [(-.15, .90), (.17, .96)]
    for fi, (y, z) in enumerate(filas):
        for i in range(5):
            x = -.60 + i * .30
            nombre, col = SAB[fi * 5 + i]
            K.extruir(rrect(.27, .30, .03, 1), .12, en=(x, y, z - .12), mat=acero, r=0, huecos=[rrect(.24, .27, .02, 1)], nombre='bacha', uv=.5, detalle=0)
            K.caja((.27, .30, .05), (x, y, z - .12), acero, r=0, base=True, nombre='fondobacha', detalle=0, uv=.4)
            m = K.pintura(col, brillo=.55, desgaste=0)
            K.esfera(1, (x, y, z - .05), m, seg=10, ani=4, esc=(.118, .13, .085), z0=0, nombre='helado', detalle=1, uv=.6)
            K.caja((.24, .27, .02), (x, y, z - .07), m, r=0, base=True, nombre='masa', uv=.4)
            K.esfera(1, (x + .02, y - .02, z + .02), m, seg=8, ani=3, esc=(.07, .08, .04), z0=0, nombre='monticulo', detalle=0, uv=.6)
            K.cartel(cartelito(nombre, (col >> 16 & 255, col >> 8 & 255, col & 255)), .12, .04, (x, y - .165, z - .03), rot=(0, 0, 0), rug=.5, nombre='sabor', detalle=1, uv=2)
    # armazón y vidrio curvo
    for sx in (-1, 1): K.caja((.04, .04, Z1 - Z0 - .03), (sx * .78, -.36, Z0), cromo, r=0, base=True, nombre='parante', uv=.4)
    K.caja((1.6, .30, .03), (0, .25, Z1 - .03), blanco, r=0, base=True, nombre='techo', uv=.5)
    K.caja((1.5, .04, .40), (0, .385, Z0 - .0), blanco, r=0, base=True, nombre='fondo', uv=.5)
    for x in (-.5, 0, .5): K.caja((.5, .04, .012), (x, .28, Z1 - .042), luzc, r=0, nombre='luz', detalle=1)
    def perfil(v): return (-.385 + .45 * v ** 1.8, Z0 + (Z1 - .03 - Z0) * (1 - (1 - v) ** 1.6))
    def fr(u, v): y, z = perfil(v); return (-.775 + 1.55 * u, y, z)
    K.superficie(fr, 6, 10, vid, nombre='vidrio')
    for sx in (-1, 1):
        K.pieza([(sx * .775, y, z) for y, z in [perfil(k / 10) for k in range(11)]] + [(sx * .775, .37, Z1 - .03), (sx * .775, .37, Z0)], [tuple(range(13))], vid, nombre='vidrio')
    K.caja((1.56, .02, .03), (0, -.385, Z0 + .005), cromo, r=0, nombre='rielinf', detalle=1, uv=.4)
    K.caja((1.56, .02, .025), (0, .065, Z1 - .04), cromo, r=0, nombre='rielsup', detalle=1, uv=.4)
    # espátula apoyada
    K.caja((.03, .16, .006), (.72, -.31, .785), cromo, r=0, nombre='espatula', detalle=0)
    K.vista('helados', (-.3, -.9, 1.5), (-.2, 0, .9), 42)
    K.vista('fila', (.6, -.8, 1.2), (.4, -.1, .9), 40)
    K.vista('lado', (1.8, -.8, 1.1), (.5, 0, .9), 42)
