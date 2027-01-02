# Módulo de ventanilla bancaria: mostrador con frente teñido y tapa de mármol, vidrio blindado con marco, bandeja pasadinero, micrófono y, del lado +Y, monitor. Laterales planos en x=±1.
from kit import *
from PIL import Image, ImageDraw, ImageFont
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def F(s): return ImageFont.truetype(FB, s)

def letrero():
    W, H = 640, 120; im = Image.new('RGB', (W, H), (16, 40, 60)); d = ImageDraw.Draw(im); d.rectangle((0, 0, W - 1, H - 1), outline=(120, 190, 210), width=5)
    d.text((W // 2, H // 2), 'VENTANILLA 2', font=F(66), fill=(240, 245, 250), anchor='mm'); return im

def pantalla():
    W, H = 480, 300; im = Image.new('RGB', (W, H), (20, 60, 100)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 44), fill=(10, 40, 70)); d.text((14, 22), 'SISTEMA DE CAJA', font=F(26), fill=(255, 255, 255), anchor='lm')
    for i, (a, b) in enumerate((('CUENTA', '0012-4471'), ('SALDO', '$ 184.230'), ('OPERACION', 'DEPOSITO'), ('IMPORTE', '$ 20.000'))):
        d.text((20, 86 + i * 52), a, font=F(24), fill=(170, 200, 230), anchor='lm'); d.text((W - 20, 86 + i * 52), b, font=F(28), fill=(255, 255, 255), anchor='rm')
    return im

def aviso():
    W, H = 400, 140; im = Image.new('RGB', (W, H), (245, 245, 240)); d = ImageDraw.Draw(im); d.rectangle((0, 0, W, 40), fill=(15, 107, 115))
    d.text((W // 2, 21), 'ATENCION', font=F(30), fill=(255, 255, 255), anchor='mm'); d.text((W // 2, 90), 'Hable por el microfono', font=F(26), fill=(50, 50, 50), anchor='mm'); return im

def modelo(K):
    tin = K.pintura(0xeeeeee, brillo=.4, tinte=1, desgaste=.4)
    mar = K.piedra('marmol')
    marco = K.pintura(0x2b2f34, brillo=.4, desgaste=.5)
    mel = K.melamina(0xe8e6e1)
    negro = K.plastico(0x1d1f22)
    acero = K.metal('acero', eje='X'); cromo = K.metal('cromo')
    vid = K.vidrio(0xcfe6ee, .2)
    # mostrador del cliente (-Y): cuerpo, frente con tinte, tapa de mármol
    K.caja((1.96, .46, .06), (0, -.42, 0), negro, r=0, base=True, nombre='zocalo', detalle=1, uv=.4)
    K.caja((1.96, .46, .96), (0, -.42, .06), mel, r=0, base=True, nombre='cuerpo', uv=.5)
    K.caja((1.96, .03, .84), (0, -.655, .14), tin, r=0, base=True, nombre='frente', uv=.5)
    K.caja((2.0, .56, .04), (0, -.38, 1.02), mar, r=0, base=True, nombre='tapa', uv=.5)
    # laterales planos en x=±1
    for sx in (-1, 1): K.caja((.04, 1.30, 2.4), (sx * .98, 0, 0), mel, r=0, base=True, nombre='lateral', uv=.5)
    # vidrio blindado con marco y hueco para la bandeja
    Y = -.15
    for sx in (-1, 1): K.caja((.76, .04, 1.27), (sx * .58, Y, 1.07 + .0), vid, r=0, base=True, nombre='vidrio')
    K.caja((.36, .04, 1.05), (0, Y, 1.29), vid, r=0, base=True, nombre='vidrio')
    K.caja((1.96, .07, .06), (0, Y, 2.30), marco, r=0, base=True, nombre='dintel', uv=.5)
    K.caja((1.96, .07, .04), (0, Y, 1.06), marco, r=0, base=True, nombre='umbral', uv=.5)
    for x in (-.96, -.19, .19, .96): K.caja((.05, .07, 1.24), (x, Y, 1.06), marco, r=0, base=True, nombre='poste', detalle=1, uv=.5)
    K.caja((.38, .07, .04), (0, Y, 1.25), marco, r=.004, n=1, base=True, nombre='travesano', detalle=1, uv=.5)
    # bandeja pasadinero de acero (pasa por debajo del vidrio)
    K.caja((.36, .44, .018), (0, Y, 1.06), acero, r=0, base=True, nombre='bandeja', detalle=1, uv=.5)
    for sx in (-1, 1): K.caja((.014, .44, .04), (sx * .19, Y, 1.06), acero, r=.003, n=1, base=True, nombre='borde', detalle=1, uv=.4)
    # micrófono de cuello de cisne y rejilla de voz
    K.cano(curvar([(.45, -.36, 1.06), (.45, -.36, 1.20), (.40, -.30, 1.30), (.32, -.22, 1.32)], .05, 3), .007, cromo, seg=6, tapas=False, nombre='cuello', detalle=0, uv=.4)
    K.cil(.014, .05, (.32, -.22, 1.32), negro, eje='Y', seg=8, b=.004, nombre='capsula', detalle=0)
    K.cil(.05, .02, (.45, -.36, 1.06), negro, seg=10, b=.004, nombre='basemic', detalle=0)
    rej = [K.caja((.18, .006, .008), (-.55, Y - .023, 1.55 + i * .022), marco, r=0, nombre='rejilla') for i in range(4)]; K.solo_relieve(*rej)
    K.cartel(letrero(), .56, .105, (0, Y - .0405 + 0, 2.17), luz=.7, rug=.3, nombre='numero', detalle=1, uv=2)
    K.cartel(aviso(), .22, .077, (-.58, Y - .0415, 1.60), rug=.5, nombre='aviso', uv=2, detalle=1)
    # lado empleado (+Y): escritorio bajo, monitor, teclado
    K.caja((1.90, .50, .72), (0, .32, 0), mel, r=0, base=True, nombre='escritorio', uv=.5)
    K.caja((1.92, .52, .04), (0, .32, .72), mar, r=0, base=True, nombre='tapaesc', uv=.5)
    K.caja((.16, .12, .03), (.0, .45, .76), negro, r=.004, n=1, base=True, nombre='basemon', detalle=1, uv=.4)
    K.cil(.014, .20, (.0, .45, .79), marco, seg=6, b=0, nombre='brazomon', detalle=1)
    K.caja((.50, .03, .32), (.0, .45, .99), negro, r=0, nombre='monitor', detalle=1, uv=.5)
    K.cartel(pantalla(), .45, .28, (.0, .4665, .99), rot=(0, 0, 180), luz=.6, rug=.2, nombre='pantalla', detalle=1, uv=2.5)
    K.caja((.40, .14, .015), (.0, .22, .76), negro, r=.004, n=1, base=True, nombre='teclado', detalle=1, uv=.4)
    K.vista('vidrio', (.9, -1.4, 1.6), (0, -.2, 1.3), 40)
    K.vista('lado', (1.6, 1.4, 1.5), (0, .3, .9), 45)
    K.vista('mostrador', (-1.2, -1.4, 1.2), (-.2, -.4, .9), 42)
