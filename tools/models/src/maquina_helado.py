# Mueble bajo oscuro con dos máquinas de helado soft de acero: palancas, picos, bandejas de goteo, pantallas y torres de cucuruchos y vasitos.
from kit import *
from PIL import Image, ImageDraw, ImageFont
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def F(s): return ImageFont.truetype(FB, s)

def pant(t1, t2):
    W, H = 256, 160; im = Image.new('RGB', (W, H), (14, 30, 46)); d = ImageDraw.Draw(im)
    d.text((W // 2, 48), t1, font=F(40), fill=(120, 230, 255), anchor='mm'); d.text((W // 2, 110), t2, font=F(34), fill=(255, 255, 255), anchor='mm')
    d.rectangle((0, 0, W - 1, H - 1), outline=(90, 120, 140), width=4); return im

def modelo(K):
    oscuro = K.pintura(0x2b2d33, brillo=.4, desgaste=.6)
    negro = K.plastico(0x1c1e22)
    acero = K.metal('acero', eje='X'); cromo = K.metal('cromo')
    crema = K.pintura(0xf6ecd0, brillo=.5)
    cono = K.pintura(0xd9a55a, brillo=.6, desgaste=.2)
    vaso = K.pintura(0xf2f2ef, brillo=.5)
    rojo = K.pintura(0xd2232a, brillo=.4)
    # mueble bajo
    K.caja((2.4, .95, .08), (0, 0, 0), negro, r=0, base=True, nombre='zocalo', detalle=1, uv=.4)
    K.caja((2.4, .95, .80), (0, 0, .08), oscuro, r=.012, n=2, base=True, nombre='mueble', uv=.5)
    K.caja((2.40, 1.0, .04), (0, 0, .88), acero, r=.005, n=1, base=True, nombre='tapa', uv=.5)
    for x in (-.8, 0, .8): K.caja((.5, .02, .26), (x, -.485, .3), negro, r=0, base=True, nombre='puerta', detalle=1, uv=.4)
    for x in (-.8, 0, .8): K.caja((.22, .02, .02), (x, -.497, .55), cromo, r=0, nombre='tirador', detalle=0)
    # dos máquinas de soft: cuerpo de acero, panel frontal, pantalla, palanca, pico, bandeja
    for i, x in enumerate((-.62, .62)):
        K.caja((.78, .62, .60), (x, .10, .92), acero, r=.01, n=1, base=True, nombre='maq', uv=.5)
        K.caja((.78, .08, .12), (x, -.08, 1.40), rojo, r=.004, n=1, base=True, nombre='cabeza', uv=.5) if False else None
        K.caja((.74, .02, .24), (x, -.215, 1.14), negro, r=0, base=True, nombre='panel', uv=.4)
        K.cartel(pant('SOFT', 'VAINILLA' if i == 0 else 'CHOCOLATE'), .22, .14, (x, -.226, 1.15), luz=.5, rug=.3, nombre='pantalla', detalle=1, uv=3)
        K.cil(.05, .03, (x, -.16, 1.04 - .0), cromo, eje='Y', seg=8, b=0, nombre='boca', detalle=1) if False else None
        K.caja((.78, .02, .10), (x, -.216, 1.40), rojo, r=0, base=True, nombre='franja', detalle=1, uv=.4)
        K.caja((.40, .30, .012), (x, -.22, .925), negro, r=0, nombre='rejilla', detalle=0)
        for j in range(5): K.caja((.36, .012, .006), (x, -.30 + j * .05, .937), cromo, r=0, nombre='barra', detalle=0)
        K.caja((.02, .62, .30), (x + .40, .10, 1.10), negro, r=0, nombre='ventila', detalle=0) if False else None
        # palanca y pico
        K.caja((.04, .10, .22), (x + .20, -.27, 1.00), cromo, r=.004, n=1, rot=(-25, 0, 0), nombre='palanca', detalle=1, uv=.4)
        K.cil(.04, .07, (x, -.18, .98), cromo, seg=8, b=0, nombre='pico', detalle=1)
        K.cil(.022, .09, (x, -.18, .96), cromo, seg=8, b=0, nombre='pico2', detalle=0)
        K.caja((.40, .22, .015), (x, -.22, .93), cromo, r=0, nombre='goteo', detalle=1, uv=.4)
        K.caja((.40, .22, .03), (x, -.22, .93), negro, r=0, nombre='goteobase', detalle=1, uv=.4) if False else None
        # tolva superior
        K.cil(.17, .20, (x, .12, 1.52), acero, seg=20, b=.004, nombre='tolva', uv=.5)
        K.cil(.18, .02, (x, .12, 1.72 - .0), negro, seg=12, b=0, nombre='tapatolva', detalle=1) if False else None
    # torres de cucuruchos (izq) y vasitos (der) sobre la tapa, al fondo
    def torre(x, y, h, rb, rt, mat, n):
        c = K.cil(rb, h, (x, y, .92), mat, seg=16, b=0, nombre='torre', detalle=1, uv=.6)
        return c
    torre(-1.08, .30, .66, .085, .10, cono, 0)
    torre(-1.08, -.05, .50, .085, .10, cono, 0)
    torre(1.08, .30, .60, .10, .10, vaso, 0)
    torre(1.08, -.05, .40, .10, .10, vaso, 0)
    for x, y, h in ((-1.08, .30, .66), (-1.08, -.05, .50)): K.cil(.10, .035, (x, y, .92 + h), cono, seg=16, b=0, nombre='bocacono', detalle=1)
    for x, y, h in ((1.08, .30, .60), (1.08, -.05, .40)): K.cil(.11, .02, (x, y, .92 + h), vaso, seg=16, b=0, nombre='bordevaso', detalle=1)
    for x, y, h in ((-1.08, .30, .66), (-1.08, -.05, .50)):
        for q in range(1, int(h / .12)): K.cil(.091, .008, (x, y, .92 + q * .12), cono, seg=16, b=0, nombre='anillo', detalle=0)
    for x, y, h in ((1.08, .30, .60), (1.08, -.05, .40)):
        for q in range(1, int(h / .10)): K.cil(.103, .008, (x, y, .92 + q * .10), rojo, seg=16, b=0, nombre='anillov', detalle=0)
    # bolas de helado de muestra en la tapa
    K.esfera(.05, (-.62, -.20, .93 + .05), crema, seg=12, ani=6, nombre='bola', detalle=0)
    K.esfera(.05, (.62, -.20, .93 + .05), K.pintura(0x5a3420, brillo=.5), seg=12, ani=6, nombre='bola2', detalle=0)
    K.cil(.040, .10, (-.62, -.20, .93), cono, seg=8, b=0, nombre='conito', detalle=0) if False else None
    K.vista('maquinas', (0, -1.5, 1.4), (0, 0, 1.2), 45)
    K.vista('detalle', (-.9, -.9, 1.25), (-.62, -.2, 1.05), 40)
    K.vista('torres', (1.8, -.9, 1.3), (1.1, 0, .9), 42)
