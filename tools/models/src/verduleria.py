# Mesa de frutas y verduras: estructura de madera en dos niveles con 6 cajones inclinados (manzanas, limones, naranjas, lechugas, tomates, berenjenas).
from kit import *
from PIL import Image, ImageDraw, ImageFont
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def F(s): return ImageFont.truetype(FB, s)

def cartelito(nombre, precio, c):
    W, H = 400, 140; im = Image.new('RGB', (W, H), (252, 248, 236)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 50), fill=c); d.text((W // 2, 26), nombre, font=F(34), fill=(255, 255, 255), anchor='mm')
    d.text((W // 2, 100), precio, font=F(60), fill=(30, 30, 30), anchor='mm'); d.rectangle((0, 0, W - 1, H - 1), outline=(60, 60, 60), width=4); return im

def modelo(K):
    mad = K.madera(0xc9a06a, eje='X', brillo=.45, listones=.08)
    mad2 = K.madera(0x9a6a3c, eje='X', brillo=.4)
    acero = K.metal('galvanizado')
    TH = 15; R = Matrix.Rotation(radians(TH), 3, 'X')
    def W(c, l): v = R @ Vector(l); return (c[0] + v.x, c[1] + v.y, c[2] + v.z)
    # estructura: dos laterales escalonados, dos estantes y travesaños
    perfil = [(-.60, 0), (.60, 0), (.60, .85), (0, .85), (0, .60), (-.60, .60)]
    for sx in (-1, 1): K.extruir(perfil, .04, en=(sx * 1.20 - (.04 if sx > 0 else 0), 0, 0), mat=mad2, eje='X', r=0, nombre='lateral', uv=.5)
    K.caja((2.32, .60, .03), (0, -.30, .60), mad2, r=0, nombre='estante1', uv=.5)
    K.caja((2.32, .60, .03), (0, .30, .85), mad2, r=0, nombre='estante2', uv=.5)
    K.caja((2.32, .03, .85), (0, .585, 0), mad2, r=0, base=True, nombre='respaldo', uv=.5)
    K.caja((2.32, .04, .06), (0, -.56, .08), mad2, r=0, nombre='travesano', detalle=1, uv=.4)
    K.caja((2.32, .60, .03), (0, -.30, .10), mad2, r=0, nombre='inferior', detalle=1, uv=.5)
    def pila(col, escala, claro=.25):
        def f(N):
            a = lin(col); ed = N.celdas(escala, 'DISTANCE_TO_EDGE'); cc = N.celdas(escala, sal='Color')
            tono = N.rampa(cc, [(0, mezcla(a, (0, 0, 0), .25)), (.5, a), (1, mezcla(a, (1, 1, 1), claro))])
            c = N.mezcla(N.rango(ed, 0, .12, 1, 0), tono, mezcla(a, (0, 0, 0), .7))
            return dict(color=c, rug=.45, relieve=N.mat('MULTIPLY', N.rango(ed, 0, .25, 0, 1), 1), prof=.012)
        return K.material('pila' + K._id(col, escala), f)
    # cajones
    tipos = [('MANZANAS', '$1.800/kg', 0xc8252b, (200, 37, 43), 'esf', (1, 1, .95), .04),
             ('LIMONES', '$1.200/kg', 0xf2d21c, (210, 170, 20), 'esf', (.85, .85, 1.15), .032),
             ('NARANJAS', '$1.000/kg', 0xf08a1c, (230, 120, 20), 'esf', (1, 1, .95), .045),
             ('LECHUGAS', '$900/un', 0x6fae3c, (80, 140, 50), 'lech', (1, 1, .7), .075),
             ('TOMATES', '$2.300/kg', 0xd93a2a, (200, 50, 40), 'esf', (1, 1, .85), .042),
             ('BERENJENAS', '$1.700/kg', 0x4a2355, (90, 40, 110), 'ber', (1.5, .55, .55), .065)]
    posiciones = [(x, y, z) for (y, z) in ((-.30, .615), (.30, .865)) for x in (-.78, 0, .78)]
    cw, cd = .76, .55
    for (nombre, precio, col, cc, kind, esc, r), c in zip(tipos, [(p[0], p[1], p[2]) for p in posiciones]):
        # cajón abierto inclinado
        K.caja((cw, cd, .02), W(c, (0, 0, .01)), mad, r=0, rot=(TH, 0, 0), nombre='fondo', detalle=1, uv=.5)
        K.caja((cw, .02, .13), W(c, (0, -cd / 2 + .01, .075)), mad, r=0, rot=(TH, 0, 0), nombre='frentec', detalle=1, uv=.5)
        K.caja((cw, .02, .21), W(c, (0, cd / 2 - .01, .115)), mad, r=0, rot=(TH, 0, 0), nombre='fondoc', detalle=0, uv=.5)
        for sx in (-1, 1): K.caja((.02, cd, .17), W(c, (sx * (cw / 2 - .01), 0, .095)), mad, r=0, rot=(TH, 0, 0), nombre='lado', detalle=1, uv=.5)
        K.cartel(cartelito(nombre, precio, cc), .20, .07, W(c, (0, -cd / 2 - .003, .06)), rot=(TH, 0, 0), rug=.6, nombre='precio', uv=2, detalle=1)
        m = K.plastico(col, brillo=.3 if kind == 'esf' else .45, textura=.4) if kind != 'lech' else K.hoja(0x5fa034, veta=.6)
        # montón (base de la pila) y capa superior de frutas
        mm = pila(col, 1 / (1.6 * r) if kind != 'lech' else 1 / (1.3 * r), .3 if kind != 'ber' else .5)
        K.esfera(1, W(c, (0, 0, .03)), mm, seg=10, ani=3, esc=(.35, .24, .14), z0=0, rot=(TH, 0, 0), nombre='monton', uv=1.2)
        pts = []
        sx_, sy_ = (.16, .14) if kind == 'lech' else (.105, .105) if kind == 'ber' else (.19 if r > .04 else .16, .15)
        nx, ny = int(.68 / sx_), int(.46 / sy_)
        for i in range(nx + 1):
            for j in range(ny + 1):
                x = -.34 + (.68 - nx * sx_) / 2 + i * sx_ + (.5 * sx_ if j % 2 else 0) - (.25 * sx_); y = -.23 + (.46 - ny * sy_) / 2 + j * sy_
                q = (x / .34) ** 2 + (y / .235) ** 2
                if q < .70: pts.append((x + K.rng.uniform(-.008, .008), y + K.rng.uniform(-.008, .008), .03 + .14 * sqrt(max(0, 1 - q)) + r * .5))
        if not pts: continue
        a = pts[0]
        eo = esc
        p0 = K.esfera(r, W(c, a), m, seg=7, ani=3, esc=eo, rot=(TH, 0, 0), nombre='fruta', uv=.6, detalle=0)
        K.copias(p0, [((W(c, p)[0] - W(c, a)[0], W(c, p)[1] - W(c, a)[1], W(c, p)[2] - W(c, a)[2]), 0) for p in pts[1:]])
        if kind == 'lech':
            for sx in (-1, 1): pass
    K.vista('cajones', (1.0, -1.8, 1.3), (0, 0, .75), 40)
    K.vista('arriba', (.4, -.5, 1.9), (0, .1, .8), 50)
    K.vista('lado', (2.4, 0, .9), (1.2, 0, .6), 40)
