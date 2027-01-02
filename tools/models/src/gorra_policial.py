# Gorra policial de plato: copa ancha con tinte, banda, visera negra charolada hacia -Y, insignia dorada y cordón. Origen = centro de la bola.
from kit import *
ZB = .52

def modelo(K):
    tela = K.tela(0x14213d, trama=260, arrugas=.2, tinte=1)
    negro = K.pintura(0x0b0c0f, brillo=.92, desgaste=.05)
    oro = K.metal('dorado')
    # copa: base estrecha que se abre hacia un plato ancho y plano
    K.torno([(.385, ZB), (.395, ZB + .10), (.43, ZB + .19), (.45, ZB + .25), (.445, ZB + .30), (.40, ZB + .34), (.30, ZB + .355), (.0, ZB + .36)], (0, 0, 0), tela, seg=24, nombre='copa', uv=.5)
    # banda negra
    K.torno([(.398, ZB), (.405, ZB), (.405, ZB + .09), (.398, ZB + .09)], (0, 0, 0), negro, seg=24, nombre='banda', detalle=0, uv=.5)
    # borde del plato (ribete)
    K.torno([(.447, ZB + .245), (.452, ZB + .265), (.447, ZB + .285), (.43, ZB + .28), (.43, ZB + .25)], (0, 0, 0), tela, seg=24, nombre='ribete', detalle=0, uv=.5)
    # visera charolada
    def vis(u, v):
        x = (u - .5) * .66; ye = .39 * sqrt(max(0, 1 - (x / .44) ** 2)) * .95; L = .03 + .20 * max(0, 1 - (x / .34) ** 2)
        return (x, -(ye + v * L), ZB + .085 - .03 * v ** 2)
    K.superficie(vis, 12, 4, negro, e=.014, nombre='visera', uv=.5)
    # insignia dorada al frente y cordón
    K.esfera(.058, (0, -.432, ZB + .195), oro, seg=8, ani=4, esc=(1, .3, 1), nombre='insignia', uv=.4)
    K.esfera(.024, (0, -.452, ZB + .195), oro, seg=6, ani=3, nombre='centro', detalle=0, uv=.4)
    pts = [(.40 * sin(a), -.40 * cos(a) - .0, ZB + .115) for a in [radians(t) for t in range(-100, 101, 25)]]
    K.cano(pts, .011, oro, seg=4, nombre='cordon', detalle=0, uv=.4)
    for sx in (-1, 1): K.esfera(.02, (sx * .393, -.07, ZB + .115), oro, seg=6, ani=3, nombre='boton', detalle=0, uv=.4)
    K.vista('frente', (0, -2.2, 1.3), (0, 0, .75), 40)
    K.vista('lado', (2.2, 0, 1.0), (0, 0, .75), 40)
    K.vista('arriba', (0, -1.0, 2.2), (0, -.1, .8), 40)
