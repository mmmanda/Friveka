# Fuente de plaza: cantero-pileta cuadrado de esquinas redondeadas en piedra clara con cornisa, pedestal torneado,
# plato de 2,8 m con cortina de agua, copa superior y surtidor central con chorros que caen al plato.
from kit import *

class Lejos(int):
    def __ge__(s, nivel): return nivel == 2

def modelo(K):
    piedra = K.piedra('hormigon', c=0xcfd2d6)
    pcorn = K.piedra('hormigon', c=0xd6d8db)
    col = K.piedra('hormigon', c=0xd2d4d6)
    fondo = K.piedra('revoque', c=0x9db5bf)
    junta = K.pintura(0x8e9195, brillo=.8, desgaste=0)
    agua = K.vidrio(0x78c8e6, .42)
    chorro = K.vidrio(0xcfeefa, .5)
    cort = K.vidrio(0xcfeefa, .22)
    ZA = .47  # nivel del agua

    # ---------- pileta ----------
    K.extruir(rrect(7.9, 7.9, .85, 4), .55, (0, 0, 0), piedra, huecos=[rrect(7.0, 7.0, .40, 5)], r=.02, n=1, nombre='muro', uv=1)
    cor = K.extruir(rrect(8.0, 8.0, .90, 5), .075, (0, 0, .55), pcorn, huecos=[rrect(6.92, 6.92, .36, 5)], r=.025, n=1, nombre='cornisa', uv=1)
    K.extruir(rrect(7.02, 7.02, .40, 2), .05, (0, 0, 0), fondo, r=0, nombre='fondo', detalle=3, uv=.5)
    K.extruir(rrect(6.96, 6.96, .38, 3), .008, (0, 0, ZA), agua, r=0, nombre='agua')
    # juntas de las lajas de la cornisa (relieve horneado)
    for t in (-2.0, 0.0, 2.0):
        for (x, y, rz) in ((t, -3.73, 0), (t, 3.73, 0), (-3.73, t, 90), (3.73, t, 90)):
            K.solo_relieve(K.caja((.012, .56, .006), (x, y, .626), junta, r=0, rot=(0, 0, rz), nombre='junta') if rz == 0 else K.caja((.012, .56, .006), (x, y, .626), junta, r=0, rot=(0, 0, rz), nombre='junta'))

    # ---------- pedestal torneado ----------
    base = [(0, .05), (1.05, .05), (1.05, .17), (.98, .21), (.78, .26)]
    vaso = suave([(.60, .31), (.40, .48), (.38, .68), (.27, .86)], 3)
    cuello = suave([(.27, .90), (.30, 1.05), (.20, 1.22), (.17, 1.50)], 3)
    ped = base + vaso + [(.37, .87), (.37, .90)][:0] + cuello + [(.30, 1.58), (0, 1.62)]
    K.torno(ped, (0, 0, 0), col, seg=18, nombre='pedestal', uv=1)
    # ---------- plato principal (2,8 m) ----------
    plato = [(0, 1.60), (.6, 1.66), (1.15, 1.75), (1.40, 1.83), (1.425, 1.88), (1.37, 1.93), (1.28, 1.905), (.7, 1.845), (0, 1.82)]
    K.torno(plato, (0, 0, 0), col, seg=32, nombre='plato', suave=75, uv=1)
    K.cil(1.285, .012, (0, 0, 1.876), agua, seg=32, nombre='agua_plato', b=0)
    # ---------- tallo y copa superior ----------
    copa = [(0, 1.82), (.16, 1.82), (.14, 1.95), (.20, 2.00), (.15, 2.04), (.30, 2.07), (.42, 2.14), (.46, 2.20), (.44, 2.23), (.40, 2.215), (.30, 2.17), (.10, 2.145), (0, 2.14)]
    K.torno(copa, (0, 0, 0), col, seg=16, nombre='copa', suave=75)
    K.cil(.395, .01, (0, 0, 2.185), agua, seg=16, nombre='agua_copa', detalle=1, b=0)
    K.esfera(.075, (0, 0, 2.20), col, seg=12, ani=6, nombre='bola', detalle=1)

    # ---------- agua que cae ----------
    # chorro central
    K.torno([(.032, 2.20), (.028, 2.40), (.016, 2.53), (0, 2.55)], (0, 0, 0), chorro, seg=8, nombre='surtidor')
    # chorros en arco de la copa al plato
    def arco(a, r0, z0, r1, z1, alto, n=8):
        pts = []
        for i in range(n + 1):
            t = i / n; r = r0 + (r1 - r0) * t; z = z0 + (z1 - z0) * t + alto * 4 * t * (1 - t)
            pts.append((r * cos(a), r * sin(a), z))
        return pts
    for i in range(6):
        a = 2 * pi * i / 6 + pi / 6
        K.cano(arco(a, .38, 2.21, .95, 1.885, .22, 6), .016, chorro, seg=3, r2=.011, nombre='chorro', uv=.3, detalle=0)
    # cortina y hilos que caen del borde del plato a la pileta
    K.torno([(1.385, 1.86), (1.43, 1.78), (1.50, 1.45), (1.56, .95), (1.60, ZA + .01)], (0, 0, 0), cort, seg=32, nombre='cortina', tapas=False) if False else None
    for i in range(12):
        a = 2 * pi * i / 12; r0 = 1.40; r1 = 1.62
        K.cano([(r0 * cos(a), r0 * sin(a), 1.87), ((r0 + .09) * cos(a), (r0 + .09) * sin(a), 1.35), (r1 * cos(a), r1 * sin(a), ZA + .005)], .012, chorro, seg=3, tapas=False, nombre='hilo', uv=.3, detalle=1)
    # aro de espuma donde cae el agua
    K.torno([(1.50, ZA + .004), (1.50, ZA + .012), (1.74, ZA + .012), (1.74, ZA + .004)], (0, 0, 0), cort, seg=32, nombre='espuma', tapas=False) if False else None

    # cortina simplificada solo para el nivel lejano
    K.torno([(1.40, 1.87), (1.60, ZA + .005), (1.57, ZA + .005), (1.38, 1.87)], (0, 0, 0), cort, seg=16, nombre='cortina_lejos', detalle=Lejos(2))

    K.vista('plato', (2.8, -3.6, 2.6), (0, 0, 1.7), 38)
    K.vista('pedestal', (1.9, -2.6, 1.2), (0, 0, 1.1), 38)
    K.vista('borde', (3.3, -4.6, 1.3), (3.0, -3.0, .5), 38)
    K.vista('copa', (1.2, -1.7, 2.7), (0, 0, 2.2), 34)
