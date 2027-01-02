# Cama de calabozo ancha: bastidor de hierro amurado a la pared (cabecera con barrotes), colchón fino gris, almohada y manta doblada.
from kit import *

def modelo(K):
    hierro = K.metal('hierro'); negro = K.pintura(0x2b2d31, brillo=.3, desgaste=.7)
    col = K.tela(0x6a6f78, trama=300, arrugas=.2)
    manta = K.tela(0x5a6650, trama=260, arrugas=.5)
    raya = K.tela(0xb8b4a0, trama=260, arrugas=.3)
    almo = K.tela(0x8a8f96, trama=300, arrugas=.3)
    W, D = 2.4, 2.5; ZB = .30
    # patas (4), las traseras prolongadas a la cabecera
    for sx in (-1, 1):
        K.caja((.08, .08, ZB), (sx * (W / 2 - .04), -(D / 2 - .04), 0), hierro, r=0, base=True, nombre='pata', uv=.5)
        K.caja((.08, .08, ZB), (sx * (W / 2 - .04), (D / 2 - .04), 0), hierro, r=0, base=True, nombre='pata', uv=.5)
    # bastidor perimetral y travesaños
    K.caja((W, .08, .07), (0, -(D / 2 - .04), ZB), hierro, r=0, base=True, nombre='frente', uv=.5)
    K.caja((W, .08, .07), (0, (D / 2 - .04), ZB), hierro, r=0, base=True, nombre='fondo', uv=.5)
    for sx in (-1, 1): K.caja((.08, D - .16, .07), (sx * (W / 2 - .04), 0, ZB), hierro, r=0, base=True, nombre='lateral', uv=.5)
    # cabecera amurada: placa de pared con bulones, travesaños y barrotes
    for sx in (-1, 1): K.caja((.06, .06, .40), (sx * (W / 2 - .03), (D / 2 - .03), ZB), hierro, r=0, base=True, nombre='montante', detalle=1, uv=.5)
    K.caja((W, .06, .06), (0, (D / 2 - .03), ZB + .34), hierro, r=0, base=True, nombre='rielsup', detalle=1, uv=.5)
    b0 = K.caja((.02, .02, .27), (-W / 2 + .13, D / 2 - .03, ZB + .07), hierro, r=0, base=True, nombre='barrote', detalle=1, uv=.4)
    K.copias(b0, [((.21 * i, 0, 0), 0) for i in range(1, 11)])
    K.caja((W, .03, .16), (0, D / 2 + .0 - .015, ZB - .03), negro, r=0, base=True, nombre='placapared', uv=.5) if False else None
    for sx in (-.9, 0, .9): K.caja((.20, .03, .14), (sx, D / 2 - .06, ZB - .16), negro, r=0, base=True, nombre='escuadra', detalle=0, uv=.4)
    # refuerzo en el frente: chapas anti-vuelco
    for sx in (-1, 1): K.caja((.16, .02, .12), (sx * (W / 2 - .2), -(D / 2) + .01, ZB - .10), negro, r=0, base=True, nombre='chapa', detalle=0)
    # colchón fino, almohada y manta doblada
    K.almohadon((W - .12, D - .24, .09), (0, -.02, ZB + .07), col, r=.035, inflado=.12, n=1, nombre='colchon', uv=1.0)
    K.almohadon((.64, .36, .10), (-.55, D / 2 - .38, ZB + .16), almo, r=.04, inflado=.3, n=1, nombre='almohada', detalle=1, uv=.8)
    K.almohadon((.80, .55, .10), (.45, -.85, ZB + .16), manta, r=.035, inflado=.2, n=1, nombre='manta', detalle=1, uv=.9)
    K.caja((.80, .08, .015), (.45, -.85 - .20, ZB + .265), raya, r=0, nombre='franja', detalle=0) if False else None
    K.solo_relieve(*[K.caja((.05, .012, .002), (sx * (W / 2 - .04), -(D / 2 - .04) + dy, ZB + .072), negro, r=0, nombre='perno') for sx in (-1, 1) for dy in (0, .04)])
    K.solo_relieve(*[K.caja((W - .30, .006, .002), (0, -1.0 + i * .5, ZB + .166), raya, r=0, nombre='costura') for i in range(5)])
    K.solo_relieve(*[K.caja((.006, D - .40, .002), (-.9 + i * .6, 0, ZB + .166), raya, r=0, nombre='costura2') for i in range(4)])
    K.vista('cabecera', (.8, 1.9, 1.2), (0, 1.1, .45), 45)
    K.vista('frente', (-.6, -2.3, .9), (0, -.8, .4), 45)
    K.vista('pie', (1.8, -1.8, .8), (.4, -.6, .4), 42)
