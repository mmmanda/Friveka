# Tacho de basura de local gastronómico: cuerpo redondeado gris oscuro, tapa vaivén con aro y pedal.
from kit import *
from PIL import Image, ImageDraw, ImageFont
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def F(s): return ImageFont.truetype(FB, s)

def etq():
    W, H = 256, 110; im = Image.new('RGB', (W, H), (40, 150, 70)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W - 1, H - 1), outline=(240, 240, 240), width=5); d.text((W // 2, H // 2), 'RESIDUOS', font=F(40), fill=(255, 255, 255), anchor='mm'); return im

def modelo(K):
    gris = K.plastico(0x565b63, brillo=.45); gris2 = K.plastico(0x3c4046, brillo=.4)
    cromo = K.metal('cromo'); negro = K.goma(0x1c1e22); verde = K.plastico(0x2f9a4a, brillo=.4)
    # cuerpo (revolución) y base
    K.torno([(0, .03), (.19, .03), (.213, .10), (.215, .74), (.225, .77)], (0, 0, 0), gris, seg=20, nombre='cuerpo', suave=60, uv=.7)
    K.torno([(.19, 0), (.20, .012), (.20, .035), (.18, .04), (0, .04)], (0, 0, 0), negro, seg=16, nombre='zocalo', detalle=1, suave=50, uv=.5)
    # banda media y aro superior
    K.torno([(.2155, .58), (.2195, .585), (.2195, .62), (.2155, .625)], (0, 0, 0), gris2, seg=16, nombre='banda', detalle=0, suave=50, uv=.5)
    K.torno([(.218, .77), (.225, .775), (.225, .80), (.218, .805)], (0, 0, 0), cromo, seg=18, nombre='aro', detalle=0, suave=50, uv=.6)
    # tapa: domo con abertura central y dos hojas vaivén
    K.torno([(.226, .80), (.215, .84), (.13, .882), (.08, .89)], (0, 0, 0), gris2, seg=20, nombre='tapa', suave=60, uv=.7)
    K.torno([(.080, .89), (.080, .900), (.092, .900)], (0, 0, 0), cromo, seg=16, nombre='bocaaro', detalle=1, suave=50, uv=.4) if False else None
    for s in (-1, 1):
        pol = [(s * .005 + s * .07 * cos(a) * 0 + .07 * cos(a) * 1, .07 * sin(a)) for a in [pi * k / 8 for k in range(9)]]
        pol = [(x, y) for x, y in [(.07 * cos(a), s * .07 * sin(a)) for a in [pi * k / 8 for k in range(9)]]] if s == 1 else [(.07 * cos(a), -.07 * sin(a)) for a in [pi * k / 8 for k in range(9)]]
        K.extruir(pol, .008, en=(0, -s * .003, .884), mat=verde, r=0, nombre='hoja', detalle=0, uv=.4)
    # cartel, manijas laterales y pedal
    K.cartel(etq(), .12, .05, (0, -.2135, .45), rug=.5, nombre='etiqueta', detalle=0, uv=2)
    for s in (-1, 1): K.cano([(s * .205, -.04, .70), (s * .218, -.04, .70), (s * .218, .04, .70), (s * .205, .04, .70)], .005, cromo, seg=5, nombre='manija', detalle=0)
    K.caja((.12, .06, .018), (0, -.193, .03), cromo, r=0, nombre='pedal', uv=.5)
    K.caja((.08, .03, .04), (0, -.215, .055), negro, r=0, nombre='pedal2', uv=.4) if False else None
    K.solo_relieve(*[K.caja((.008, .004, .28), (.2135 * cos(k * pi / 6 + pi / 12 + pi), .2135 * sin(k * pi / 6 + pi / 12 + pi), .33), gris2, r=0, rot=(0, 0, k * pi / 6 + pi / 12 + pi + pi / 2), nombre='nervio') for k in range(0, 6)]) if False else None
    K.vista('tapa', (.5, -.5, 1.1), (0, 0, .8), 40)
    K.vista('frente', (0, -1.0, .6), (0, 0, .45), 40)
    K.vista('pedal', (.4, -.5, .3), (0, -.2, .1), 40)
