# Tótem de marca: poste cuadrado negro con placa base, bulones y cartelas, caja luminosa con marco de aluminio.
from kit import *

def modelo(K):
    negro = K.pintura(0x2d2f33, brillo=.38, desgaste=.6)
    alu = K.metal('aluminio', eje='Z')
    zinc = K.metal('galvanizado')
    cara = K.luz(0xf2f5f7, .35)

    # poste 0,4 m hasta la caja (z 7,5)
    K.extruir(rrect(.40, .40, .028, 2), 7.47, en=(0, 0, .03), mat=negro, r=0, nombre='poste', uv=.35)
    # placa base 0,64 × 0,64 × 0,03
    K.caja((.64, .64, .03), (0, 0, 0), negro, r=.004, n=1, base=True, nombre='placa', detalle=1)

    # cartelas triangulares en las 4 caras del poste
    tri = [(.19, .03), (.30, .03), (.30, .05), (.19, .42)]
    g = K.extruir(tri, .014, en=(0, 0, 0), mat=negro, eje='Y', r=0, nombre='cartela', detalle=0, uv=.5)
    g.data.transform(Matrix.Translation((0, -.007, 0)))
    K.copias(g, [((0, 0, 0), 90), ((0, 0, 0), 180), ((0, 0, 0), 270)])
    K.espejo(g, 'X')

    # bulones: arandela + tuerca hexagonal + punta de espárrago
    for sx in (-1, 1):
        for sy in (-1, 1):
            c = (sx * .255, sy * .255, .03)
            K.solo_relieve(K.cil(.034, .005, c, zinc, seg=10, b=0, nombre='arandela'))
            K.cil(.024, .024, (c[0], c[1], .036), zinc, seg=6, b=0, nombre='tuerca', detalle=0, uv=.4)

    # collar de unión poste / caja
    K.caja((.52, .52, .03), (0, 0, 7.47), negro, r=.008, n=2, base=True, nombre='collar', detalle=0, uv=.5)

    # caja luminosa: marco de aluminio redondeado + dos caras planas blancas a y=±0,30
    W, H, D, RIM, ZC = 2.0, 2.6, .60, .05, 8.8
    marco = K.extruir(rrect(W, H, .09, 3), D, en=(0, -D / 2, ZC), mat=alu, eje='Y', r=.008, n=1,
                      huecos=[rrect(W - 2 * RIM, H - 2 * RIM, .045, 2)], nombre='marco', uv=.5)
    # eje Y: poli=(x,z) relativo a en → z centrado en ZC ya que en.z=ZC
    e = .012
    for sy in (-1, 1):
        a, b = (W - 2 * RIM) / 2, (H - 2 * RIM) / 2; yy = sy * (D / 2 - e)
        K.pieza([(-a, yy, ZC - b), (a, yy, ZC - b), (a, yy, ZC + b), (-a, yy, ZC + b)], [(0, 1, 2, 3) if sy < 0 else (3, 2, 1, 0)], cara, nombre='cara', uv=.5, uvs=[[(-a, -b), (a, -b), (a, b), (-a, b)] if sy < 0 else [(-a, b), (a, b), (a, -b), (-a, -b)]])
    # rejillas de ventilación en la tapa y tornillos del collar (solo relieve)
    for x in (-.55, 0, .55):
        for y in (-.07, 0, .07):
            K.solo_relieve(K.caja((.30, .012, .003), (x, y, ZC + H / 2), alu, r=0, nombre='rejilla'))
    for sx in (-1, 1):
        for sy in (-1, 1):
            K.solo_relieve(K.cil(.008, .004, (sx * .22, sy * .22, 7.47 + .03), zinc, seg=8, b=0, nombre='tornillo'))

    K.vista('base', (1.6, -1.6, 1.0), (0, 0, .35), 35)
    K.vista('caja', (3.5, -5.0, 8.0), (0, 0, 8.8), 40)
    K.vista('union', (1.3, -1.6, 7.0), (0, 0, 7.5), 35)
