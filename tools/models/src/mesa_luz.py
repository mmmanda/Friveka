# Mesa de luz de madera con cajón y estante inferior, velador de cerámica con pantalla de tela encendida, libro y vaso.
# Medidas: 0,45 x 0,40 x 1,00 (la mesa llega a 0,58; el velador sube 0,42 más).
from kit import *
from PIL import Image, ImageDraw, ImageFont

HM = .58                    # altura de la tapa
LX, LY = -.09, .06          # velador sobre la tapa
ANCHO_C, FONDO_C = .42, .37  # cuerpo del cajón
FREN = -FONDO_C / 2         # plano frontal del cuerpo
ZC0, ZC1 = .36, .558        # cuerpo del cajón: de z a z


def anillo(r, z, n=22, cx=0, cy=0): return [(cx + r * cos(2 * pi * i / n), cy + r * sin(2 * pi * i / n), z) for i in range(n)]


def modelo(K):
    K.fuerza_ao = .7; K.ao = .16   # la pantalla encendida no debe oscurecer la tapa
    mad = K.madera(0x9a6a3c, eje='X', brillo=.42)
    mad_z = K.madera(0x9a6a3c, eje='Z', brillo=.42)
    mad_f = K.madera(0xa87444, eje='X', brillo=.42)
    alu = K.metal('aluminio', eje='X')
    laton = K.metal('dorado', eje='Z')
    negro = K.plastico(0x1f2124, brillo=.35)

    # ---------- tapa: 22 mm con canto redondeado, vuela 15 mm sobre el cuerpo ----------
    K.caja((.45, .40, .022), (0, 0, HM - .011), mad, r=.0045, n=1, nombre='tapa', uv=1.4)

    # ---------- cuerpo del cajón con el hueco del frente rehundido y cajón embutido ----------
    cuerpo = K.caja((ANCHO_C, FONDO_C, ZC1 - ZC0), (0, 0, (ZC0 + ZC1) / 2), mad_z, r=.003, n=1, nombre='cuerpo', uv=1.3)
    zf = (ZC0 + ZC1) / 2
    hueco = K.caja((.402, .016, .166), (0, FREN + .0065, zf), mad, r=0, nombre='hueco')
    K.cortar(cuerpo, hueco)
    frente = K.caja((.396, .017, .160), (0, FREN + .0085 - .001, zf), mad_f, r=.003, n=1, nombre='frente', uv=1.3)

    # ---------- tirador de barra (aluminio) ----------
    ya = FREN - .0010
    yb = ya - .0098
    barra = curvar([(-.045, ya + .003, zf), (-.045, yb, zf), (.045, yb, zf), (.045, ya + .003, zf)], .008, 1)
    K.cano(barra, .0036, alu, seg=5, nombre='tirador', detalle=1, uv=.6)

    # ---------- estante inferior ----------
    K.caja((.385, .335, .018), (0, 0, .159), mad, r=.003, n=1, nombre='estante', uv=1.1)

    # ---------- patas cónicas con apertura leve ----------
    def sec(cx, cy, z, w): return [(cx + x, cy + y, z) for x, y in rrect(w, w, w * .3, 1)]
    pata = K.loft([sec(.1915, -.1745, 0, .021), sec(.18, -.156, ZC0 + .045, .034)], mad_z, tapas=False, nombre='pata', suave=60, uv=.7)
    K.espejo(pata, 'X'); K.espejo(pata, 'Y')

    # ---------- libro (tapa dura de tela, hojas crema) ----------
    BX, BY, BZ, GIRO = .075, -.065, HM, 11
    cub = K.tela(0x2e4a7a, trama=420, arrugas=0)
    hoj = K.liso(0xe9dfc6, rug=.85)
    R = Matrix.Rotation(radians(GIRO), 3, 'Z')
    def lp(x, y, z): v = R @ Vector((x, y, 0)); return (BX + v.x, BY + v.y, BZ + z)
    # tapa dura: perfil en C (tapa, lomo, contratapa) extruido a lo largo del libro; las hojas van adentro
    C = [(-.075, 0), (.075, 0), (.075, .003), (-.071, .003), (-.071, .025), (.075, .025), (.075, .028), (-.075, .028)]
    K.extruir(C, .210, lp(0, -.105, 0), cub, eje='Y', r=0, rot=(0, 0, GIRO), nombre='lib_tapas', detalle=1, uv=.5)
    K.caja((.141, .203, .0216), lp(.0015, 0, .014), hoj, r=0, rot=(0, 0, GIRO), nombre='lib_hojas', detalle=1, uv=.5)
    # etiqueta del título
    im = Image.new('RGB', (480, 200), (236, 226, 196)); d = ImageDraw.Draw(im)
    f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', 70)
    d.rectangle((8, 8, 471, 191), outline=(46, 74, 122), width=6)
    d.text((240, 100), 'CUENTOS', font=f, fill=(46, 74, 122), anchor='mm')
    K.cartel(im, .085, .0354, lp(.004, .045, .0287), rot=(-90, 0, GIRO), nombre='lib_etiq', detalle=1, uv=8)

    # ---------- vaso de vidrio con agua ----------
    GX, GY = .165, .105
    vid = K.vidrio(0xcfe6ee, .28)
    K.torno([(0, 0), (.028, 0), (.0345, .095), (.0325, .095), (.0262, .006), (0, .006)], (GX, GY, HM), vid, seg=10, nombre='vaso', detalle=1, uv=.4)
    agua = K.vidrio(0xa9d4e6, .38)
    K.cil(.0285, .054, (GX, GY, HM + .006), agua, seg=12, b=0, nombre='agua', detalle=0)

    # ---------- velador ----------
    zb = HM
    ceram = K.ceramica(0x3b6b6c)
    base = K.torno([(.042, 0), (.056, .008), (.0635, .045), (.0575, .09), (.034, .138), (.0175, .170), (.0185, .184)],
                   (LX, LY, zb), ceram, seg=18, nombre='base_vel', uv=.9)
    K.cil(.0135, .016, (LX, LY, zb + .1795), laton, seg=10, b=.001, nombre='collar', detalle=1)
    K.cil(.0048, .21, (LX, LY, zb + .195), laton, seg=8, b=0, nombre='varilla', detalle=1, uv=.3)
    # pantalla de tela encendida: pared de 2 mm
    def sombra(N):
        a = lin(0xf2b865); z = N.xyz()[2]
        t = N.rango(N.ruido(60, 2, .5), .3, .7, 0, 1); v = N.coord(); w = N.onda(260, 'X', .5, 1, v); w2 = N.onda(260, 'Z', .5, 1, v)
        col = N.mezcla(N.rango(N.mat('ADD', w, w2), .3, 1.7, .25, 0), a, mezcla(a, (.8, .3, .02), .55))
        t = N.rango(z, .21, .39, -1, 1); brillo = N.mat('SUBTRACT', 1.0, N.mat('MULTIPLY', N.mat('MULTIPLY', t, t), .6))
        return dict(color=col, rug=.9, luz=brillo, relieve=N.mat('MULTIPLY', N.mat('ADD', w, w2), .5), prof=.0004)
    pant = K.material('pantalla', sombra)
    z0, z1, ro0, ro1 = .21, .39, .120, .088
    e = .002
    aros = [anillo(ro0, z0), anillo(ro1, z1), anillo(ro1 - e, z1 - .0004), anillo(ro0 - e, z0 + .0004)]
    K.loft(aros, pant, cerrado=True, tapas=False, en=(LX, LY, zb), nombre='pantalla', suave=60, uv=.8)
    foco = K.liso(0xfff4d6, rug=.4, luz=3)
    K.esfera(.021, (LX, LY, zb + .30), foco, seg=8, ani=4, nombre='foco', detalle=0)
    K.esfera(.0125, (LX, LY, zb + .405), laton, seg=8, ani=4, nombre='remate', detalle=1)
    K.cil(.0042, .026, (LX, LY, zb + .385), laton, seg=6, b=0, nombre='remate_pie', detalle=1)

    K.vista('velador', (.35, -.75, 1.05), (LX, LY, .84), 28)
    K.vista('cajon', (.40, -.70, .62), (0, -.19, .46), 32)
    K.vista('tapa', (.55, -.65, 1.05), (.05, -.03, .62), 34)
    K.vista('patas', (.75, -.65, .30), (0, 0, .22), 36)
