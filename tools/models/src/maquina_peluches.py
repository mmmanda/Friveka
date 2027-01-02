# Máquina de garra: cuerpo celeste-verde, vitrina con vidrio real, garra cromada, montón de peluches (osos y estrellas sin ojos), consola con palanca y botón, boca de premios y marquesina con luces.
from kit import *
from PIL import Image, ImageDraw, ImageFont
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def F(s): return ImageFont.truetype(FB, s)

def marquesina():
    W, H = 1024, 200; im = Image.new('RGB', (W, H), (255, 232, 110)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W - 1, H - 1), outline=(220, 60, 90), width=12)
    d.text((W // 2, 92), 'GARRA LOCA', font=F(120), fill=(220, 50, 90), anchor='mm'); d.text((W // 2, 168), 'LLEVATE UN PELUCHE', font=F(34), fill=(60, 60, 140), anchor='mm'); return im

def consola():
    W, H = 480, 160; im = Image.new('RGB', (W, H), (30, 40, 52)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 70), fill=(10, 16, 20)); d.text((W // 2, 35), 'CREDITO: 1', font=F(44), fill=(255, 210, 60), anchor='mm')
    d.text((W // 2, 112), 'INSERTE FICHA  -  MOVER  -  AGARRAR', font=F(26), fill=(210, 225, 235), anchor='mm'); return im

def lateral():
    W, H = 400, 600; im = Image.new('RGB', (W, H), (98, 209, 198)); d = ImageDraw.Draw(im)
    import math
    pts = [(200 + (150 if k % 2 == 0 else 62) * math.cos(-math.pi / 2 + k * math.pi / 5), 260 + (150 if k % 2 == 0 else 62) * math.sin(-math.pi / 2 + k * math.pi / 5)) for k in range(10)]
    d.polygon(pts, fill=(255, 226, 80), outline=(255, 255, 255)); d.rectangle((0, 470, W, 520), fill=(255, 255, 255)); d.text((W // 2, 495), 'PELUCHES', font=F(44), fill=(60, 140, 140), anchor='mm'); return im

def modelo(K):
    cue = K.pintura(0x62d1c6, brillo=.42, desgaste=.45)
    blanco = K.pintura(0xf2f4f5, brillo=.4, desgaste=.35)
    osc = K.pintura(0x27323c, brillo=.38, desgaste=.5)
    negro = K.plastico(0x1c1e22)
    cromo = K.metal('cromo'); acero = K.metal('acero', eje='X')
    vid = K.vidrio(0xcfeef0, .18)
    roja = K.plastico(0xd8262c, brillo=.5)
    # base
    K.caja((1.30, 1.10, .80), (0, 0, 0), cue, r=.015, n=1, base=True, nombre='base', uv=.5)
    K.caja((1.22, 1.02, .05), (0, 0, 0), osc, r=0, base=True, nombre='zocalo', detalle=1, uv=.4)
    for sx, rz in ((1, 90), (-1, -90)): K.cartel(lateral(), .60, .40, (sx * .6505, .15, .45), rot=(0, 0, rz), rug=.5, nombre='lateral', uv=1.5, detalle=1)
    # consola inclinada con palanca, botón y moneda
    K.extruir([(-.55, .80), (-.26, .80), (-.26, 1.02), (-.55, .91)], 1.30, en=(-.65, 0, 0), mat=cue, eje='X', r=0, nombre='consola', uv=.5)
    K.caja((.80, .20, .012), (0, -.41, .955), osc, r=0, rot=(-21.8, 0, 0), nombre='placa', uv=.5)
    K.cartel(consola(), .40, .133, (0, -.3, 1.013), rot=(-21.8 + 90 - 90, 0, 0), luz=.6, rug=.2, nombre='visor', uv=2) if False else None
    K.cil(.012, .05, (-.25, -.41, .955), cromo, seg=8, b=0, nombre='palanca', detalle=1)
    K.esfera(.033, (-.25, -.41, 1.025), roja, seg=10, ani=6, nombre='bola', detalle=0)
    K.cil(.045, .02, (.25, -.41, .955), roja, seg=12, b=.004, nombre='boton', detalle=0)
    K.solo_relieve(K.caja((.16, .005, .05), (.0, -.405, .99), K.luz(0xffd23c, .7), r=0, rot=(-21.8, 0, 0), nombre='visorluz'))
    K.caja((.05, .02, .07), (-.55, -.33, .95), acero, r=.004, n=1, rot=(-21.8, 0, 0), nombre='moneda', detalle=0, uv=.4)
    # boca de premios
    K.caja((.50, .02, .30), (.35, -.541, .30), osc, r=.01, n=1, nombre='boca', uv=.5)
    K.caja((.44, .008, .22), (.35, -.5515, .30), K.liso(0x0a0c0e, rug=.6), r=0, nombre='bocahueco', detalle=1, uv=.4)
    K.caja((.44, .03, .03), (.35, -.546, .44), cromo, r=.006, n=1, nombre='aletaboca', detalle=0, uv=.4)
    # vitrina: cuatro pilares, vidrio real y techo
    for sx in (-1, 1):
        for sy in (-1, 1): K.caja((.07, .07, 1.02), (sx * .595, .125 + sy * .375 * 1.0 + (0 if sy > 0 else 0), .80), cue, r=0, base=True, nombre='pilar', uv=.5)
    YB, YF = .5, -.25
    YC = (YB + YF) / 2
    K.caja((1.30, .77, .03), (0, YC + .0, 1.82), cue, r=.008, n=1, base=True, nombre='techo', uv=.5)
    for y in (YF + .03, YB - .03): K.caja((1.16, .006, .98), (0, y, .82), vid, r=0, base=True, nombre='vidrio')
    for sx in (-1, 1): K.caja((.006, .70, .98), (sx * .60, YC, .82), vid, r=0, base=True, nombre='vidrio')
    # piso interior y riel
    K.caja((1.16, .70, .02), (0, YC, .80), osc, r=0, base=True, nombre='pisoint', detalle=1, uv=.4)
    K.caja((1.16, .03, .03), (0, YC, 1.75), acero, r=0, nombre='riel', detalle=1, uv=.4)
    K.caja((.16, .20, .06), (.10, YC, 1.70), osc, r=0, nombre='carro', uv=.5)
    K.caja((.05, .70, .03), (.10, YC, 1.76), acero, r=0, nombre='rielY', detalle=1, uv=.4)
    K.cano([(.10, YC, 1.67), (.10, YC, 1.42)], .004, cromo, seg=4, tapas=False, nombre='cable', detalle=1, uv=.3)
    K.cil(.03, .05, (.10, YC, 1.36), cromo, seg=8, b=.004, nombre='cabezagarra', detalle=1, uv=.5)
    for k in range(3):
        a = 2 * pi * k / 3 + .5; c, s = cos(a), sin(a)
        K.cano(curvar([(.10 + .02 * c, YC + .02 * s, 1.37), (.10 + .075 * c, YC + .075 * s, 1.33), (.10 + .07 * c, YC + .07 * s, 1.26), (.10 + .035 * c, YC + .035 * s, 1.21)], .03, 3), .007, cromo, seg=5, tapas=False, nombre='dedo', uv=.5)
    # marquesina con luces
    K.caja((1.30, .80, .24), (0, YC + .015, 1.85), cue, r=.012, n=1, base=True, nombre='marquesina', uv=.5)
    K.cartel(marquesina(), 1.20, .20, (0, YC + .015 - .4015, 1.97), luz=.85, rug=.2, nombre='titulo', uv=3)
    bul = [K.cil(.012, .006, (x, YC + .015 - .402, 1.865), K.luz(c, .9), eje='Y', seg=6, b=0, nombre='foco') for x, c in zip([-.56 + i * .112 for i in range(11)], [0xfff1a0, 0xff7fa0] * 6)]
    K.solo_relieve(*bul)
    # peluches: osos de 3 colores y estrellas (sin ojos)
    def oso(col, pos0, otros, s=1.0, det=0):
        m = K.plastico(col, brillo=.6, textura=1.2); cl = K.plastico(0xf0e6d0, brillo=.6)
        x, y, z = pos0; P = []
        P.append(K.esfera(.10 * s, (x, y, z + .10 * s), m, seg=7, ani=4, esc=(1, .9, 1.05), nombre='cuerpo', detalle=det))
        P.append(K.esfera(.075 * s, (x, y - .02 * s, z + .24 * s), m, seg=7, ani=4, nombre='cabeza', detalle=det))
        for sx in (-1, 1): P.append(K.esfera(.028 * s, (x + sx * .06 * s, y - .02 * s, z + .30 * s), m, seg=5, ani=3, nombre='oreja', detalle=det))
        P.append(K.esfera(.032 * s, (x, y - .085 * s, z + .225 * s), cl, seg=5, ani=3, nombre='hocico', detalle=det))
        for q in P: K.copias(q, [(o, 0) for o in otros])
    oso(0xe07a5f, (-.38, YC - .12, .80), [(.30, .16, .0), (.70, -.03, .02)])
    oso(0x9b6bd0, (-.22, YC + .12, .80), [(.60, .12, 0)], .95)
    oso(0xf2c14e, (-.05, YC - .10, .80), [(.5, -.1, 0)], 1.05, det=1)
    oso(0xe07a5f, (-.30, YC + .02, .96), [], .9)
    est = K.plastico(0xffd84a, brillo=.55, textura=1.2)
    sp = []
    for k in range(10):
        r = .095 if k % 2 == 0 else .042; a = -pi / 2 + k * pi / 5; sp.append((r * cos(a), r * sin(a)))
    s0 = K.extruir(sp, .04, en=(.20, YC - .10, .88), mat=est, eje='Y', r=0, rot=(-15, 0, 0), nombre='estrella')
    K.copias(s0, [((-.50, .16, .0), 0), ((.28, .12, .0), 0), ((-.14, .06, .10), 0)])
    # cinta de luces bajo la marquesina y regatones
    for sx in (-1, 1):
        for sy in (-1, 1): K.cil(.03, .015, (sx * .55, sy * .48, 0), negro, seg=8, b=0, nombre='pie', detalle=0)
    K.vista('garra', (.7, -1.2, 1.5), (.1, .1, 1.25), 40)
    K.vista('consola', (.5, -1.2, 1.3), (0, -.4, .95), 40)
    K.vista('marquesina', (-.9, -1.3, 2.0), (0, 0, 1.9), 40)
