# Gorra de empleado de 6 gajos: cúpula con costuras, botón, visera curva hacia -Y y parche frontal claro. Origen = centro de la bola (r .70).
from kit import *
ZB, ZT, R = .54, .995, .436

def modelo(K):
    tela = K.tela(0xd4202b, trama=260, arrugas=.25, tinte=1)
    clara = K.tela(0xeeece4, trama=240, arrugas=.15)
    def rad(v): return R * (1 - v ** 2.3) ** .5
    def cupula(u, v, of=0):
        a = 2 * pi * u; g = abs(cos(3 * a)) ** 10; r = rad(v) * (1 - .018 * g * (1 - v * .3)) + of * (1 - v * .4)
        return (r * cos(a), r * sin(a), ZB + (ZT - ZB) * v)
    K.superficie(lambda u, v: cupula(u, v), 20, 8, tela, nombre='cupula', uv=.5)
    # banda del borde
    K.torno([(R + .004, ZB), (R + .004, ZB + .05), (R - .012, ZB + .05), (R - .012, ZB)], (0, 0, 0), tela, seg=30, nombre='banda', uv=.5)
    # parche frontal claro (gajo frontal, -Y = ángulo 270°)
    K.superficie(lambda u, v: cupula((270 + (u - .5) * 56) / 360, .10 + .50 * v, .010), 6, 6, clara, nombre='parche', uv=.5)
    # visera curva
    def vis(u, v):
        x = (u - .5) * .80; ye = .44 * sqrt(max(0, 1 - (x / .44) ** 2)) * .93; L = .02 + .21 * max(0, 1 - (x / .40) ** 2)
        return (x, -(ye + v * L), .63 - .075 * v ** 2 - .012 * (x / .4) ** 2)
    K.superficie(vis, 14, 5, tela, e=.012, nombre='visera', uv=.5)
    # costura de la visera y botón
    K.esfera(.03, (0, 0, ZT - .012), tela, seg=12, ani=6, esc=(1, 1, .8), nombre='boton', uv=.5)
    K.cil(.012, .004, (0, 0, ZT - .028), clara, seg=8, b=0, nombre='ojal', detalle=0)
    # ojales de ventilación en cada gajo (solo cerca)
    for k in range(6):
        a = radians(30 + 60 * k); rr = rad(.62) * .985
        K.cil(.010, .006, (rr * cos(a), rr * sin(a), ZB + (ZT - ZB) * .62), clara, eje='Z', seg=8, b=0, nombre='ojalillo', detalle=0)
    K.vista('frente', (0, -2.2, 1.3), (0, 0, .75), 40)
    K.vista('lado', (2.2, 0, 1.0), (0, 0, .75), 40)
    K.vista('arriba', (0, -1.0, 2.2), (0, -.1, .8), 40)
