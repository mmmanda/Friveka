# Camilla de consultorio: bastidor de caño blanco en trineo, tapizado vinílico celeste en dos cuerpos (cabecera levantada hacia +Y),
# rollo de papel con ménsulas, más un carrito de acero y un taburete giratorio a los costados (la ficha pide 2,0 m de ancho).
from kit import *
from math import degrees

def modelo(K):
    blanco = K.pintura(0xf0efec, brillo=.42, desgaste=.35)
    vinilo = K.cuero(0x4aa3df, brillo=.5)
    acero = K.metal('acero'); cromo = K.metal('cromo'); goma = K.goma()
    papel = K.melamina(0xfafaf8, brillo=.2); gris = K.plastico(0x8d9196)
    negro = K.plastico(0x1f2124); tapiz2 = K.cuero(0x2a2c30, brillo=.45)
    TH = radians(7); c, s = cos(TH), sin(TH); HY, HZ = .40, .62
    def hp(yl, zl=0): return (HY + yl * c - zl * s, HZ + yl * s + zl * c)

    # ---------- bastidor ----------
    r = .02; XB = .34
    for sg in (-1, 1):  # patines laterales con puntas levantadas
        K.cano(curvar([(sg * XB, -1.12, .12), (sg * XB, -1.0, .022), (sg * XB, .90, .022), (sg * XB, 1.02, .12)], .07, 2), r, blanco, seg=6, nombre='patin', uv=.5)
    for y in (-.80, .70):  # arcos en U invertida
        K.cano(curvar([(-XB, y, .022), (-XB, y, .545), (XB, y, .545), (XB, y, .022)], .06, 2), r, blanco, seg=6, nombre='arco', uv=.5)
    for sg in (-1, 1):  # largueros superiores
        K.cano([(sg * XB, -1.15, .545), (sg * XB, 1.00, .545)], r, blanco, seg=6, nombre='larguero', uv=.5)
    # ---------- plataforma y tapizados ----------
    K.caja((.76, 1.62, .015), (0, -.41, .5725), blanco, r=0, nombre='plataforma')
    py, pz = hp(.36, -.0475)
    K.caja((.76, .74, .015), (0, py, pz), blanco, r=0, rot=(degrees(TH), 0, 0), nombre='plato_cabecera')
    K.caja((.74, 1.60, .08), (0, -.45, .62), vinilo, r=.03, n=2, nombre='cuerpo')
    cy, cz = hp(.37, 0)
    K.caja((.74, .74, .08), (0, cy, cz), vinilo, r=.03, n=2, rot=(degrees(TH), 0, 0), nombre='cabecera')
    # bisagra y varilla de apoyo de la cabecera
    K.cil(.012, .62, (-.31, HY - .02, .585), cromo, eje='X', b=0, seg=6, nombre='bisagra', detalle=1)
    a = hp(.36, -.055); K.cano([(0, .22, .565), (0, a[0] + .05, a[1])], .011, cromo, seg=6, nombre='varilla', detalle=1)
    # ---------- rollo de papel ----------
    ry, rz = hp(.78, .09)
    ry, rz = 1.195, .70
    K.cil(.055, .70, (-.35, ry, rz), papel, eje='X', seg=10, nombre='rollo', b=.002)
    K.cil(.02, .74, (-.37, ry, rz), gris, eje='X', seg=6, b=0, nombre='eje', detalle=1)
    for sg in (-1, 1):
        K.caja((.012, .07, .13), (sg * .385, 1.165, .665), blanco, r=0, nombre='mensula', detalle=1)

    # ---------- carrito de acero (izquierda) ----------
    cx, cy0 = -.80, -.25
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = cx + sx * .18, cy0 + sy * .24
            K.cano([(x, y, .04), (x, y, .75)], .0125, acero, seg=6, nombre='pata_carro', uv=.4)
            K.cil(.024, .04, (x, y, 0), negro, seg=5, b=0, nombre='rueda_c', detalle=0)
            pass
    for z in (.30, .75):
        K.caja((.40, .54, .012), (cx, cy0, z), acero, r=0, nombre='estante')
    for sx in (-1, 1):
        K.caja((.008, .54, .02), (cx + sx * .196, cy0, .776), acero, r=0, nombre='borde', detalle=1)
    K.caja((.40, .008, .02), (cx, cy0 + .266, .776), acero, r=0, nombre='borde_t', detalle=1)
    K.caja((.30, .20, .035), (cx - .02, cy0 + .05, .322), K.plastico(0x4aa3df, brillo=.5), r=0, nombre='caja_g', detalle=0)
    K.caja((.14, .10, .022), (cx + .08, cy0 - .12, .783), K.plastico(0xe9e9e6), r=0, nombre='gasas', detalle=0)

    # ---------- taburete giratorio (derecha) ----------
    sx0, sy0 = .80, -.35
    for i in range(5):
        a_ = 2 * pi * i / 5 + .3; ex, ey = sx0 + .165 * cos(a_), sy0 + .165 * sin(a_)
        K.cano([(sx0, sy0, .085), (ex, ey, .06)], .014, negro, seg=5, tapas=False, nombre='brazo', detalle=0)
        K.cil(.016, .02, (ex, ey, 0), negro, seg=5, b=0, nombre='rueda_t', detalle=0)
    K.cil(.03, .30, (sx0, sy0, .09), cromo, seg=6, b=0, nombre='columna', detalle=1)
    K.cil(.045, .07, (sx0, sy0, .05), negro, seg=8, b=0, nombre='cubo', detalle=1)
    K.torno([(0, .39), (.18, .39), (.20, .405), (.20, .43), (.17, .46), (0, .465)], (sx0, sy0, 0), tapiz2, seg=12, r=0, nombre='asiento')

    K.vista('cabecera', (1.2, 1.5, 1.1), (0, .8, .65), 40)
    K.vista('carrito', (-1.9, -1.0, 1.0), (-.8, -.25, .5), 32)
    K.vista('perfil', (3.2, 0, .8), (0, 0, .45), 40)
    K.vista('base', (-.9, -1.6, .35), (0, -.8, .30), 36)
    if os.environ.get('CONTAR'):
        dg = bpy.context.evaluated_depsgraph_get(); res = []
        for n, q in K.P.items():
            me = q['o'].evaluated_get(dg).to_mesh(); me.calc_loop_triangles(); res.append((len(me.loop_triangles), n))
        for a, n in sorted(res, reverse=True)[:25]: print('TRI', a, n)
