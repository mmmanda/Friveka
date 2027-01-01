# Mesa de lectura: tapa de madera media, bastidor y 3 pórticos de caño negro, dos guías de luz bajas y cajas de enchufes.
from kit import *

def modelo(K):
    mad = K.madera(0x9a6a3c, eje='X', brillo=.4)
    negro = K.pintura(0x2a2c30, brillo=.38, desgaste=.6)
    goma = K.goma(0x17181a)
    plast = K.plastico(0x1f2124, brillo=.35)
    alu = K.metal('aluminio', eje='X')
    luz = K.luz(0xfff0cf, .9)
    zinc = K.metal('galvanizado')
    L, A, T, ZT = 4.2, 1.2, .04, .738
    # tapa
    K.caja((L, A, T), (0, 0, ZT - T), mad, r=.004, n=1, base=True, nombre='tapa', uv=1.1)
    YL = .50; XP = (-1.85, 0, 1.85)
    # bastidor: largueros bajo la tapa y travesaños por pórtico
    for sy in (-1, 1): K.caja((3.78, .04, .07), (0, sy * YL, ZT - T - .07), negro, r=0, base=True, nombre='larguero', uv=.5, detalle=1)
    for x in XP: K.caja((.05, 1.04, .05), (x, 0, ZT - T - .05), negro, r=0, base=True, nombre='travesano', uv=.5, detalle=1)
    # patas de caño cuadrado, travesaño bajo, regatones y chapas de unión (copias compartidas)
    pata = K.caja((.05, .05, ZT - T - .02), (XP[0], -YL, .02), negro, r=0, base=True, nombre='pata', uv=.5)
    K.copias(pata, [((XP[0] * 0 + x - XP[0], dy, 0), 0) for x in XP for dy in (0, 2 * YL) if not (x == XP[0] and dy == 0)])
    reg = K.caja((.06, .06, .02), (XP[0], -YL, 0), goma, r=.004, n=1, base=True, nombre='regaton', detalle=0, uv=.4)
    K.copias(reg, [((x - XP[0], dy, 0), 0) for x in XP for dy in (0, 2 * YL) if not (x == XP[0] and dy == 0)])
    bar = K.caja((.04, 1.0, .04), (XP[0], 0, .14), negro, r=.003, n=1, base=True, nombre='barra', detalle=1, uv=.5)
    K.copias(bar, [((x - XP[0], 0, 0), 0) for x in XP[1:]])
    ch = K.caja((.07, .07, .012), (XP[0], -YL + .02, ZT - T - .07), negro, r=.002, n=1, base=True, nombre='chapa', detalle=0, uv=.4)
    K.copias(ch, [((x - XP[0], dy, 0), 0) for x in XP for dy in (0, 2 * YL - .04) if not (x == XP[0] and dy == 0)])
    tor = [K.cil(.006, .004, (x + dx, sy * YL, ZT - T - .07 + .0005), zinc, seg=6, b=0, nombre='tornillo') for x in XP for dx in (-.0, ) for sy in (-1, 1)]
    K.solo_relieve(*tor)
    # guías de luz bajas (dos) y cajas de enchufes
    for sy in (-1, 1):
        K.caja((3.4, .05, .012), (0, sy * .22, ZT), alu, r=.003, n=1, base=True, nombre='guia', detalle=1, uv=.5)
        K.solo_relieve(K.caja((3.36, .03, .004), (0, sy * .22, ZT + .0105), luz, r=0, nombre='luzguia'))
    for x in (-1.2, 0, 1.2):
        K.caja((.16, .12, .010), (x, 0, ZT), plast, r=.004, n=1, base=True, nombre='enchufe', detalle=1, uv=.5)
        for dx in (-.035, .035):
            K.solo_relieve(K.caja((.05, .05, .003), (x + dx, 0, ZT + .014), K.liso(0x0a0a0a, rug=.5), r=0, nombre='toma'))
            K.solo_relieve(K.caja((.006, .014, .003), (x + dx - .012, 0, ZT + .0146), alu, r=0, nombre='clavija'))
            K.solo_relieve(K.caja((.006, .014, .003), (x + dx + .012, 0, ZT + .0146), alu, r=0, nombre='clavija'))
    K.vista('portico', (-2.4, -1.4, .5), (-1.85, 0, .4), 40)
    K.vista('centro', (1.0, -1.0, 1.3), (0, 0, .75), 38)
    K.vista('union', (-1.5, -.9, .6), (-1.85, -.5, .65), 36)
    if os.environ.get('DBG'):
        dg = bpy.context.evaluated_depsgraph_get(); T = {}
        for n, p in K.P.items():
            me = p['o'].evaluated_get(dg).to_mesh(); t = sum(len(q.vertices) - 2 for q in me.polygons) * (1 + len(p['cop'])); k = p['o'].name.split('.')[0]; T[k] = T.get(k, 0) + (0 if p['horno'] else t)
        print('DBG', sorted(T.items(), key=lambda a: -a[1]))
