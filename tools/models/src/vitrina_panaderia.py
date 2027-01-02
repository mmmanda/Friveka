# Vitrina de panadería: base con tinte, vidrio curvo (K.vidrio), estantes con facturas (medialunas, vigilantes, bolas de fraile), pan y tortas, luz cálida.
from kit import *
from PIL import Image, ImageDraw, ImageFont
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def F(s): return ImageFont.truetype(FB, s)

def cartelito(t, p):
    W, H = 256, 96; im = Image.new('RGB', (W, H), (250, 244, 228)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W - 1, H - 1), outline=(120, 70, 30), width=4)
    d.text((W // 2, 30), t, font=F(30), fill=(120, 60, 20), anchor='mm'); d.text((W // 2, 68), p, font=F(30), fill=(30, 30, 30), anchor='mm'); return im

def modelo(K):
    tin = K.pintura(0xb8742a, brillo=.4, tinte=1, desgaste=.4)
    negro = K.plastico(0x1c1e22); cromo = K.metal('cromo'); acero = K.metal('acero', eje='X')
    mad = K.madera(0xd9b27c, eje='X', brillo=.4)
    vid = K.vidrio(0xb4d8e4, .22)
    luzc = K.luz(0xffc880, 3)
    medial = K.pintura(0xf2b850, brillo=.6, desgaste=.1); vigil = K.pintura(0xc8863c, brillo=.6)
    fraile = K.pintura(0xe6b466, brillo=.6); azuc = K.pintura(0xf6eedd, brillo=.5)
    pan = K.pintura(0xb9733a, brillo=.6, desgaste=.2); crema = K.pintura(0xf0b8a0, brillo=.55); choco = K.pintura(0x5a2c14, brillo=.6)
    dulce = K.pintura(0xd6a04a, brillo=.6)
    # base con tinte y zócalo
    K.caja((1.6, .8, .06), (0, 0, 0), negro, r=0, base=True, nombre='zocalo', detalle=1, uv=.4)
    K.caja((1.6, .78, .56), (0, 0, .06), tin, r=.008, n=1, base=True, nombre='base', uv=.5)
    K.caja((1.56, .70, .03), (0, 0, .62), acero, r=0, base=True, nombre='tapa', uv=.5)
    for x in (-.6, -.2, .2, .6): K.caja((.36, .02, .40), (x, -.395, .12), tin, r=0, base=True, nombre='panel', detalle=1, uv=.4)
    K.caja((1.4, .02, .03), (0, -.395, .56), cromo, r=0, nombre='guarda', detalle=1, uv=.4)
    # armazón: 4 parantes, dintel con luces, fondo
    Z0, Z1 = .65, 1.25
    for sx in (-1, 1):
        K.caja((.04, .04, Z1 - Z0 - .04), (sx * .78, -.37, Z0), cromo, r=0, base=True, nombre='parante', uv=.4)
        K.caja((.04, .04, Z1 - Z0 - .04), (sx * .78, .37, Z0), cromo, r=0, base=True, nombre='parante', uv=.4)
    K.caja((1.6, .80, .04), (0, 0, Z1 - .04), acero, r=0, base=True, nombre='techo', uv=.5)
    K.caja((1.5, .04, .56), (0, .385, Z0), acero, r=0, base=True, nombre='fondo', uv=.5)
    for x in (-.5, 0, .5): K.caja((.5, .04, .015), (x, -.25, Z1 - .052), luzc, r=0, nombre='luz', detalle=1)
    # vidrio curvo frontal y laterales
    def perfil(v): return (-.385 + .20 * v ** 3, Z0 + (Z1 - .04 - Z0) * v)
    def fr(u, v): y, z = perfil(v); return (-.775 + 1.55 * u, y, z)
    K.superficie(fr, 6, 10, vid, nombre='vidrio')
    K.caja((1.56, .02, .025), (0, -.185, Z1 - .065), cromo, r=0, nombre='rielsup', detalle=1, uv=.4)
    K.caja((1.56, .02, .02), (0, -.385, Z0 + .005), cromo, r=0, nombre='rielinf', detalle=1, uv=.4)
    for sx in (-1, 1):
        V = [(sx * .775, *perfil(k / 10)) for k in range(11)]
        K.pieza([(sx * .775, y, z) for y, z in [perfil(k / 10) for k in range(11)]] + [(sx * .775, .37, Z1 - .04), (sx * .775, .37, Z0)], [tuple(range(13))], vid, nombre='vidrio')
    # cubierta trasera corrediza (acero) y estantes
    for z, w in ((Z0 - .005, .72), (.84, .66), (1.03, .56)):
        if z < .7: K.caja((1.52, w, .015), (0, .37 - w / 2, z), mad, r=0, base=True, nombre='estante', uv=.5)
        else:
            K.caja((1.52, w, .012), (0, .37 - w / 2, z), vid, r=0, base=True, nombre='vidrioest')
            K.caja((1.52, .02, .03), (0, .37 - w, z - .01), cromo, r=0, base=True, nombre='cantoest', uv=.4)
    # --- estante bajo: medialunas (arco) ---
    arc = lambda a0, a1, R, n: [(R * cos(radians(a)), R * sin(radians(a)), 0) for a in [a0 + (a1 - a0) * k / n for k in range(n + 1)]]
    aros = []
    for k in range(7):
        t = k / 6; a = radians(-65 + 130 * t); rr = .024 * sin(pi * (.12 + .76 * t)) + .002
        cx, cy = .06 * cos(a) - .66, .06 * sin(a) - .25
        nx, ny = cos(a), sin(a)
        aros.append([(cx + rr * cos(b) * nx, cy + rr * cos(b) * ny, .69 + rr * .9 + rr * .9 * sin(b)) for b in [2 * pi * q / 5 for q in range(5)]])
    m0 = K.loft([a[::-1] for a in aros], medial, nombre='medialuna', detalle=0, uv=.5, suave=50)
    offs = [(i * .17, j * .13) for i in range(8) for j in range(2) if (i, j) != (0, 0)]
    K.copias(m0, [((dx, dy, 0), 0) for dx, dy in offs])
    # --- estante medio (z .855): vigilantes en fila ---
    v0 = K.cil(.016, .20, (-.70, -.12, .865), vigil, eje='X', seg=5, b=0, nombre='vigilante', detalle=1, uv=.5)
    K.copias(v0, [((0, j * .04, 0), 0) for j in range(1, 5)] + [((.24, j * .04, 0), 0) for j in range(5)] + [((.48, j * .04, 0), 0) for j in range(5)])
    # bolas de fraile (esferas con azúcar)
    b0 = K.esfera(.034, (-.0, -.20, .895), fraile, seg=6, ani=4, nombre='fraile', detalle=0, uv=.6)
    K.copias(b0, [((i * .07, j * .075, 0), 0) for i in range(5) for j in range(3) if (i, j) != (0, 0)])
    # masas de color (se ven de lejos, debajo de los productos)
    K.caja((1.4, .30, .012), (0, -.12, .67), medial, r=0, nombre='masa1', uv=.4)
    K.caja((.50, .30, .012), (-.45, -.10, .85), vigil, r=0, nombre='masa2', uv=.4)
    K.caja((.32, .20, .03), (.22, -.15, .86), fraile, r=0, nombre='masa3', uv=.4)
    # pan (lomos) en el estante alto y tortas
    p0 = K.esfera(1, (-.60, -.08, 1.05), pan, seg=8, ani=4, esc=(.16, .055, .045), z0=0, nombre='pan', detalle=1, uv=.7)
    K.copias(p0, [((0, .12, 0), 0), ((.0, -.12, 0), 0)] if False else [((0, .13, 0), 0)])
    for x in (-.15, .35):
        K.cil(.13, .05, (x, -.05, 1.045), crema, seg=12, b=0, nombre='torta', detalle=1, uv=.7)
        K.cil(.132, .012, (x, -.05, 1.075), choco, seg=12, b=0, nombre='capa', detalle=1, uv=.7)
        K.cil(.13, .05, (x, -.05, 1.087), crema, seg=12, b=0, nombre='torta2', detalle=1, uv=.7)
    K.esfera(.032, (.35, -.05, 1.15), K.pintura(0xc8252b, brillo=.6), seg=6, ani=4, nombre='cereza', detalle=0)
    K.cil(.11, .05, (.62, -.10, 1.045), dulce, seg=12, b=0, nombre='tarta', detalle=1, uv=.7)
    K.cartel(cartelito('FACTURAS', '$ 600'), .16, .06, (-.30, -.395, .58), rug=.5, nombre='precio', detalle=1, uv=2)
    K.cartel(cartelito('TORTAS', '$ 9.000'), .16, .06, (.20, -.395, .58), rug=.5, nombre='precio2', detalle=1, uv=2)
    K.vista('facturas', (-.4, -1.0, 1.2), (-.3, -.1, .8), 42)
    K.vista('tortas', (.7, -1.0, 1.4), (.3, -.1, 1.0), 42)
    K.vista('lado', (1.8, -1.0, 1.0), (.5, 0, .9), 42)
