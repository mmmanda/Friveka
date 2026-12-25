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


def veta(K, c, eje, tono=0):
    """nogal/roble medio con anillos definidos (a 256 px la veta del kit quedaba borrosa)"""
    def f(N):
        a = lin(c); E = {'X': (1.6, 11, 11), 'Y': (11, 1.6, 11), 'Z': (11, 11, 1.6)}[eje]; v = N.coord(E)
        g = N.ruido(1.0, 2, .5, .9, v); an = N.mat('FRACT', N.mat('MULTIPLY', g, 9))
        col = N.rampa(an, [(0, mezcla(a, (0, 0, 0), .10)), (.45, mezcla(a, (1, .84, .6), .08)), (.72, a), (.86, mezcla(a, (0, 0, 0), .32)), (1, mezcla(a, (0, 0, 0), .10))])
        col = N.mezcla(N.rango(N.ruido(.45, 3, .6, .5, v), .35, .68, 0, .5), col, mezcla(a, (0, 0, 0), .3))
        col = N.mezcla(N.mat('MULTIPLY', N.borde(.004), .45), col, mezcla(a, (1, .9, .72), .45))
        return dict(color=col, rug=N.rango(g, .3, .7, .36, .5), relieve=an, prof=.00025)
    return K.material('veta' + K._id(c, eje, tono), f)


def placa(K, w, d, z0, z1, ch, mat, **kw):
    """tabla con el canto superior biselado (20 triángulos)"""
    x, y = w / 2, d / 2
    V = [(sx * (x - q), sy * (y - q), z) for q, z in ((0, z0), (0, z1 - ch), (ch, z1)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    F = [(3, 2, 1, 0), (8, 9, 10, 11)] + [(b + i, b + (i + 1) % 4, b + 4 + (i + 1) % 4, b + 4 + i) for b in (0, 4) for i in range(4)]
    return K.pieza(V, F, mat, **kw)


def marco(x, z0, z1, y): return [(-x, y, z0), (x, y, z0), (x, y, z1), (-x, y, z1)]


def modelo(K):
    K.fuerza_ao = .7; K.ao = .16   # la pantalla encendida no debe oscurecer la tapa
    mad = veta(K, 0x9a6a3c, 'X')
    mad_z = veta(K, 0x9a6a3c, 'Z')
    mad_f = veta(K, 0xa87444, 'X', 1)
    laton = K.metal('dorado', eje='Z')
    negro = K.plastico(0x1f2124, brillo=.35)

    # ---------- tapa: 22 mm con canto superior biselado, vuela 15 mm sobre el cuerpo ----------
    placa(K, .45, .40, HM - .022, HM, .0045, mad, nombre='tapa', uv=1.45)

    # ---------- cuerpo: sin tapa superior (la cubre la tapa); frente en marco con el hueco del cajón ----------
    xc, yc, zf = ANCHO_C / 2, FONDO_C / 2, (ZC0 + ZC1) / 2
    xh, zh0, zh1, yh = .199, zf - .082, zf + .082, FREN + .007
    V = marco(xc, ZC0, ZC1, FREN) + marco(xh, zh0, zh1, FREN) + marco(xh, zh0, zh1, yh) + marco(xc, ZC0, ZC1, yc)
    anillo_f = [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)]
    paredes = [(4 + i, 4 + (i + 1) % 4, 8 + (i + 1) % 4, 8 + i) for i in range(4)]
    K.pieza(V, anillo_f + paredes + [(8, 9, 10, 11)], mad, nombre='cuerpo_frente', uv=1.0)
    K.pieza(V, [(1, 13, 14, 2), (12, 0, 3, 15)], mad_z, nombre='cuerpo_lados', uv=1.15)
    K.pieza(V, [(13, 12, 15, 14), (0, 12, 13, 1)], mad_z, nombre='cuerpo_atras', uv=.6)

    # frente del cajón embutido, biselado, 4 mm de luz alrededor y 2 mm saliente
    xf, hf, ch = .1965, .0795, .0035
    V = marco(xf - ch, zf - hf + ch, zf + hf - ch, FREN - .002) + marco(xf, zf - hf, zf + hf, FREN - .002 + ch) + marco(xf, zf - hf, zf + hf, yh)
    K.pieza(V, [(0, 1, 2, 3)] + [(b + 4 + i, b + 4 + (i + 1) % 4, b + (i + 1) % 4, b + i)[::-1] for b in (0, 4) for i in range(4)], mad_f, nombre='frente', uv=1.5, suave=30)

    # ---------- tirador de barra (aluminio) ----------
    ya = FREN - .0015
    yb = ya - .0135
    barra = curvar([(-.05, ya, zf), (-.05, yb, zf), (.05, yb, zf), (.05, ya, zf)], .009, 2)
    K.cano(barra, .0048, laton, seg=6, nombre='tirador', detalle=1, uv=.8)

    # ---------- estante inferior ----------
    placa(K, .385, .335, .150, .168, .004, mad, nombre='estante', uv=1.1)

    # ---------- patas cónicas con apertura leve ----------
    def sec(cx, cy, z, w): return anillo(w * .54, z, 6, cx, cy)
    pata = K.loft([sec(.1915, -.1745, 0, .021), sec(.18, -.156, ZC0 + .045, .034)], mad_z, tapas=False, nombre='pata', suave=75, uv=.8)
    K.espejo(pata, 'X'); K.espejo(pata, 'Y')

    # ---------- libro (tapa dura de tela, hojas crema) ----------
    BX, BY, BZ, GIRO = .075, -.065, HM, 11
    cub = K.tela(0x2e4a7a, trama=420, arrugas=0)
    hoj = K.liso(0xe9dfc6, rug=.85)
    R = Matrix.Rotation(radians(GIRO), 3, 'Z')
    def lp(x, y, z): v = R @ Vector((x, y, 0)); return (BX + v.x, BY + v.y, BZ + z)
    # tapa dura: perfil en C (tapa, lomo, contratapa) extruido a lo largo del libro; las hojas van adentro
    C = [(-.075, 0), (.075, 0), (.075, .003), (-.071, .003), (-.071, .025), (.075, .025), (.075, .028), (-.075, .028)]
    K.extruir(C, .210, lp(0, -.105, 0), cub, eje='Y', r=0, rot=(0, 0, GIRO), nombre='lib_tapas', uv=.5)
    V = [(x, y, z) for z in (.0032, .0248) for x, y in ((-.0712, -.1015), (.072, -.1015), (.072, .1015), (-.0712, .1015))]
    K.pieza(V, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6)], hoj, en=(BX, BY, BZ), rot=(0, 0, GIRO), nombre='lib_hojas', uv=.5)
    # etiqueta del título
    im = Image.new('RGB', (480, 200), (236, 226, 196)); d = ImageDraw.Draw(im)
    f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', 70)
    d.rectangle((8, 8, 471, 191), outline=(46, 74, 122), width=6)
    d.text((240, 100), 'CUENTOS', font=f, fill=(46, 74, 122), anchor='mm')
    K.cartel(im, .098, .0408, lp(.004, .045, .0287), rot=(-90, 0, GIRO), nombre='lib_etiq', detalle=1, uv=4.5)

    # ---------- vaso de vidrio con agua ----------
    GX, GY = .165, .105
    vid = K.vidrio(0xcfe6ee, .28)
    K.torno([(0, 0), (.028, 0), (.0345, .095), (.0325, .095), (.0262, .006), (0, .006)], (GX, GY, HM), vid, seg=10, nombre='vaso', detalle=1, uv=.4)
    agua = K.vidrio(0xa9d4e6, .38)
    K.cil(.0285, .054, (GX, GY, HM + .006), agua, seg=12, b=0, nombre='agua', detalle=0)

    # ---------- velador ----------
    zb = HM
    def loza(N):
        a = lin(0x3b6b6c); P = N.xyz(N.pos()); z = N.mat('SUBTRACT', P[2], zb)
        col = N.mezcla(N.rango(N.ruido(9, 4, .6), .35, .7, 0, .35), a, mezcla(a, (.55, .8, .75), .3))
        col = N.mezcla(N.rango(N.ruido(120, 2, .5), .62, .72, 0, .6), col, mezcla(a, (0, 0, 0), .55))
        col = N.mezcla(N.mat('LESS_THAN', z, .011), col, lin(0xb59a7c))
        return dict(color=col, rug=N.rango(N.mat('LESS_THAN', z, .011), 0, 1, .12, .8))
    ceram = K.material('loza', loza)
    base = K.torno([(.043, 0), (.058, .012), (.0635, .046), (.056, .092), (.033, .139), (.0175, .170), (.0185, .184), (.008, .188), (.008, .216)],
                   (LX, LY, zb), ceram, seg=16, nombre='base_vel', uv=.95)
    K.cil(.0135, .016, (LX, LY, zb + .1795), laton, seg=8, b=0, nombre='collar', detalle=1)
    K.torno([(.0052, .214), (.0052, .404)], (LX, LY, zb), laton, seg=5, nombre='varilla', uv=.3)
    # pantalla de tela encendida: degradado alrededor del foco, ribetes y costura (posición real, no la de la pieza)
    z0, z1, ro0, ro1 = .21, .39, .120, .088
    def sombra(N):
        a = lin(0xf2b865); P = N.xyz(N.pos()); z = N.mat('SUBTRACT', P[2], zb)
        v = N.coord(); w = N.onda(150, 'X', .5, 1, v); w2 = N.onda(150, 'Z', .5, 1, v); tr = N.mat('ADD', w, w2)
        g = N.rango(z, z0, z1, 0, 1)
        col = N.rampa(g, [(0, mezcla(a, (1, .62, .2), .2)), (.36, mezcla(a, (1, .88, .55), .42)), (.62, a), (1, mezcla(a, (.62, .25, .04), .4))])
        col = N.mezcla(N.rango(tr, .3, 1.7, .22, 0), col, mezcla(a, (.7, .28, .02), .6))
        cost = N.mat('LESS_THAN', N.mat('ABSOLUTE', N.mat('SUBTRACT', P[0], LX + .03)), .0035)
        cost = N.mat('MULTIPLY', cost, N.mat('GREATER_THAN', P[1], LY))
        col = N.mezcla(N.mat('MULTIPLY', cost, .5), col, mezcla(a, (.5, .18, .02), .6))
        rib = N.mat('ADD', N.mat('LESS_THAN', z, z0 + .011), N.mat('GREATER_THAN', z, z1 - .010), lim=True)
        col = N.mezcla(rib, col, lin(0xb9844a))
        luz = N.rampa(g, [(0, .5), (.34, .72), (.62, .52), (1, .3)])
        luz = N.mat('MULTIPLY', luz, N.mat('SUBTRACT', 1.0, N.mat('MULTIPLY', rib, .55)))
        return dict(color=col, rug=.9, luz=luz, relieve=N.mat('ADD', N.mat('MULTIPLY', tr, .4), rib), prof=.0008)
    pant = K.material('pantalla', sombra)
    aros = [anillo(r, z, 20) for r, z in ((ro0, z0), (ro1, z1), (ro1 - .003, z1), (ro0 - .0005, z0))]
    K.loft(aros, pant, cerrado=True, tapas=False, en=(LX, LY, zb), nombre='pantalla', suave=60, uv=.95)
    foco = K.liso(0xfff4d6, rug=.4, luz=3)
    K.esfera(.021, (LX, LY, zb + .30), foco, seg=8, ani=4, nombre='foco', detalle=0)
    K.esfera(.011, (LX, LY, zb + .407), laton, seg=8, ani=4, nombre='remate', detalle=1)

    K.vista('velador', (.35, -.75, 1.05), (LX, LY, .84), 28)
    K.vista('cajon', (.40, -.70, .62), (0, -.19, .46), 32)
    K.vista('tapa', (.55, -.65, 1.05), (.05, -.03, .62), 34)
    K.vista('patas', (.75, -.65, .30), (0, 0, .22), 36)
