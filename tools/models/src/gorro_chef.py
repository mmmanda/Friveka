# Gorro de cocinero blanco: banda lisa y copa alta plegada e inflada. Origen = centro de la bola (r .70).
from kit import *
ZB, ZT = .59, 1.54

def modelo(K):
    blanco = K.tela(0xf6f4ee, trama=200, arrugas=.35)
    # banda lisa
    K.torno([(.322, ZB), (.332, ZB + .02), (.332, ZB + .17), (.316, ZB + .18), (.29, ZB + .17), (.29, ZB + .02)], (0, 0, 0), blanco, seg=32, nombre='banda', uv=.5)
    Z0 = ZB + .17
    def copa(u, v):
        a = 2 * pi * u
        base = .306 + .036 * sin(pi * min(1, v * 1.1) ** .75)
        cierre = sqrt(max(0, 1 - (max(0, v - .72) / .28) ** 2.2))
        plie = 1 + (.06 * (1 - v) ** 1.2 + .008) * sin(11 * a + 1.7 * v) * (1 if v < .98 else 0)
        r = base * cierre * plie
        return (r * cos(a), r * sin(a), Z0 + (ZT - Z0) * v)
    K.superficie(copa, 28, 11, blanco, nombre='copa', uv=.5)
    K.vista('frente', (0, -2.4, 1.3), (0, 0, 1.0), 40)
    K.vista('lado', (2.4, 0, 1.3), (0, 0, 1.0), 40)
    K.vista('arriba', (.8, -1.2, 2.6), (0, 0, 1.2), 40)
