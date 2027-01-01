# Cajero automático de lobby: gabinete gris oscuro, pantalla con menú, teclado metálico, ranuras con luces, visera con cartel y cámara.
from kit import *
from PIL import Image, ImageDraw, ImageFont
FS = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

def pantalla():
    W, H = 640, 480; im = Image.new('RGB', (W, H), (10, 60, 120)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 70), fill=(6, 40, 90)); d.text((W // 2, 36), 'SELECCIONE OPERACION', font=ImageFont.truetype(FS, 34), fill=(255, 255, 255), anchor='mm')
    f = ImageFont.truetype(FS, 27)
    izq = ('EXTRACCION', 'DEPOSITO', 'CONSULTA SALDO', 'TRANSFERENCIA'); der = ('PAGO SERVICIOS', 'CAMBIAR CLAVE', 'ULTIMOS MOVIM.', 'SALIR')
    for i in range(4):
        y = 120 + i * 88
        d.rounded_rectangle((12, y - 30, 300, y + 30), 8, fill=(26, 100, 180), outline=(150, 200, 255), width=2); d.text((26, y), izq[i], font=f, fill=(255, 255, 255), anchor='lm')
        d.rounded_rectangle((W - 300, y - 30, W - 12, y + 30), 8, fill=(26, 100, 180) if i < 3 else (180, 50, 40), outline=(150, 200, 255), width=2); d.text((W - 26, y), der[i], font=f, fill=(255, 255, 255), anchor='rm')
    return im

def teclado():
    W, H = 360, 440; im = Image.new('RGB', (W, H), (60, 64, 70)); d = ImageDraw.Draw(im); f = ImageFont.truetype(FS, 60)
    for r in range(4):
        for c in range(3):
            x, y = 22 + c * 112, 22 + r * 100; d.rounded_rectangle((x, y, x + 100, y + 86), 12, fill=(196, 200, 205), outline=(110, 114, 120), width=3)
            d.text((x + 50, y + 43), ('1', '2', '3', '4', '5', '6', '7', '8', '9', '*', '0', '#')[r * 3 + c], font=f, fill=(30, 32, 36), anchor='mm')
    return im

def visera_img():
    W, H = 1024, 120; im = Image.new('RGB', (W, H), (236, 242, 248)); d = ImageDraw.Draw(im); d.rectangle((0, 0, W - 1, H - 1), outline=(10, 70, 140), width=8)
    d.text((W // 2, H // 2 + 2), 'CAJERO 24 HS', font=ImageFont.truetype(FS, 84), fill=(10, 70, 140), anchor='mm'); return im

def modelo(K):
    gris = K.pintura(0x4d5157, brillo=.45, desgaste=.5)
    fas = K.pintura(0x24262a, brillo=.35, desgaste=.4)
    visera = K.pintura(0x2f3236, brillo=.4, desgaste=.5)
    negro = K.plastico(0x15171a, brillo=.35)
    acero = K.metal('acero', eje='X'); cromo = K.metal('cromo')
    vid = K.vidrio_opaco(0x0b1216)
    YF = -.28
    # plinto y gabinete
    K.extruir(rrect(1.02, .58, .08, 5), .06, en=(0, 0, 0), mat=fas, r=.008, n=2, nombre='plinto', detalle=1, uv=.5)
    K.extruir(rrect(1.0, .56, .06, 2), 1.76, en=(0, 0, .06), mat=gris, r=.01, n=1, nombre='gabinete', uv=.5)
    # fascia frontal (panel negro encastrado)
    K.caja((.90, .02, 1.36), (0, YF - .005, 1.00), fas, r=.008, n=1, nombre='fascia', uv=.5)
    # pantalla con marco
    K.caja((.54, .024, .42), (-.17, YF - .02, 1.48), negro, r=.01, n=2, nombre='marcop', uv=.5)
    K.cartel(pantalla(), .46, .345, (-.17, YF - .0335, 1.48), luz=.75, rug=.1, nombre='pant', uv=3)
    bts = [K.caja((.025, .004, .025), (-.17 + sx * .265, YF - .033, 1.58 - i * .085), acero, r=0, nombre='boton') for sx in (-1, 1) for i in range(4)]
    K.solo_relieve(*bts)
    # teclado metálico
    K.caja((.26, .03, .33), (.28, YF - .024, 1.36), acero, r=.008, n=1, nombre='marcot', detalle=1, uv=.5)
    K.cartel(teclado(), .22, .27, (.28, YF - .0405, 1.36), rug=.35, metal=.7, nombre='tecl', uv=2)
    # lector de tarjeta con luz, recibo, dispensador de billetes
    K.caja((.24, .03, .07), (.28, YF - .025, 1.10), negro, r=.008, n=2, nombre='lector', detalle=1, uv=.5)
    K.solo_relieve(K.caja((.18, .004, .012), (.28, YF - .041, 1.10), K.luz(0x40ff70, .8), r=0, nombre='ranura'))
    K.caja((.20, .03, .05), (-.05, YF - .025, 1.10), negro, r=.008, n=2, nombre='recibo', detalle=1, uv=.5)
    K.solo_relieve(K.caja((.14, .004, .008), (-.05, YF - .041, 1.10), K.liso(0x050505), r=0, nombre='ranurar'))
    K.caja((.62, .035, .13), (-.05, YF - .027, .84), negro, r=.012, n=2, nombre='dispensador', detalle=1, uv=.5)
    K.solo_relieve(K.caja((.50, .004, .012), (-.05, YF - .045, .86), K.luz(0x40ff70, .9), r=0, nombre='luzbillete'))
    K.solo_relieve(K.caja((.50, .004, .02), (-.05, YF - .045, .82), K.liso(0x060606), r=0, nombre='ranurab'))
    # parlante y rejilla
    gr = [K.caja((.10, .004, .004), (.28, YF - .016, .70 + i * .02), negro, r=0, nombre='parl') for i in range(5)]; K.solo_relieve(*gr)
    # cámara sobre la pantalla
    K.esfera(.028, (-.17, YF - .015, 1.745), negro, seg=14, ani=8, z0=-.2, nombre='camara', detalle=1)
    K.cil(.008, .004, (-.17, YF - .04, 1.745), K.liso(0x10204a, rug=.05), eje='Y', seg=8, b=0, nombre='lente', detalle=0)
    # visera con cartel luminoso
    K.extruir(rrect(1.30, .80, .07, 2), .17, en=(0, 0, 1.83), mat=visera, r=.01, n=1, nombre='visera', uv=.5)
    K.cartel(visera_img(), 1.10, .129, (0, -.4015, 1.915), luz=.9, rug=.2, nombre='cartel', uv=3)
    K.solo_relieve(K.caja((1.0, .22, .004), (0, YF + .15, 1.8285), K.luz(0xfff4d8, .7), r=0, nombre='lucera'))
    K.vista('pantalla', (.2, -1.1, 1.5), (-.05, -.3, 1.35), 35)
    K.vista('ranuras', (.5, -.9, 1.0), (.1, -.3, .95), 35)
    K.vista('visera', (-1.3, -1.3, 1.7), (0, -.2, 1.9), 40)
