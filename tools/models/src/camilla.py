# Camilla de consultorio: bastidor de caño blanco en trineo, tapizado vinílico celeste en dos cuerpos (cabecera levantada hacia +Y),
# rollo de papel con ménsulas.
# Solo la camilla (~0,8 m de ancho): el 2,0 de la ficha venía de la caja vieja, no del objeto; se quitaron carrito y taburete.
from kit import *
from math import degrees

def modelo(K):
    blanco = K.pintura(0xf0efec, brillo=.42, desgaste=.35)
    vinilo = K.cuero(0x4aa3df, brillo=.5)
    cromo = K.metal('cromo')
    papel = K.melamina(0xfafaf8, brillo=.2)
    gris = K.plastico(0x8d9196)
    TH = radians(10.5); c, s = cos(TH), sin(TH); HY, HZ = .40, .62
    def hp(yl, zl=0): return (HY + yl * c - zl * s, HZ + yl * s + zl * c)

    # ---------- bastidor ----------
    r = .02; XB = .34
    for sg in (-1, 1):  # patines laterales con puntas levantadas
        K.cano(curvar([(sg * XB, -1.12, .12), (sg * XB, -1.0, .022), (sg * XB, .90, .022), (sg * XB, 1.02, .12)], .07, 2), r, blanco, seg=5, nombre='patin', uv=.5)
    for y in (-.80, .70):  # arcos en U invertida
        K.cano(curvar([(-XB, y, .022), (-XB, y, .545), (XB, y, .545), (XB, y, .022)], .06, 2), r, blanco, seg=5, nombre='arco', uv=.5)
    for sg in (-1, 1):  # largueros superiores
        K.cano([(sg * XB, -1.15, .545), (sg * XB, 1.00, .545)], r, blanco, seg=5, nombre='larguero', uv=.5)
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
    K.cil(.055, .70, (-.35, ry, rz), papel, eje='X', seg=12, nombre='rollo', b=.002)
    K.cil(.02, .74, (-.37, ry, rz), gris, eje='X', seg=6, b=0, nombre='eje', detalle=1)
    for sg in (-1, 1):
        K.caja((.012, .07, .13), (sg * .385, 1.165, .665), blanco, r=0, nombre='mensula', detalle=1)

    K.vista('cabecera', (1.2, 1.5, 1.1), (0, .8, .65), 40)
    K.vista('perfil', (3.2, 0, .8), (0, 0, .45), 40)
    K.vista('base', (-.9, -1.6, .35), (0, -.8, .30), 36)
    if os.environ.get('CONTAR'):
        dg = bpy.context.evaluated_depsgraph_get(); res = []
        for n, q in K.P.items():
            me = q['o'].evaluated_get(dg).to_mesh(); me.calc_loop_triangles(); res.append((len(me.loop_triangles), n))
        for a, n in sorted(res, reverse=True)[:25]: print('TRI', a, n)
