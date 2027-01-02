# Isla de golosinas de kiosco: mueble con tinte de esquinas redondeadas, borde claro y bandejas inclinadas en escalera con cajas display.
from kit import *
from PIL import Image, ImageDraw, ImageFont
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'; FN = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
def F(s, b=True): return ImageFont.truetype(FB if b else FN, s)

def display(nombre, sub, c1, c2, motivo):
    W, H = 400, 300; im = Image.new('RGB', (W, H), c1); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 86), fill=c2); d.text((W // 2, 44), nombre, font=F(48), fill=(255, 255, 255), anchor='mm')
    d.text((W // 2, 128), sub, font=F(26, False), fill=(255, 255, 255), anchor='mm')
    for i in range(5):
        x = 40 + i * 74
        if motivo == 'alf': d.ellipse((x, 168, x + 64, 232), fill=(120, 72, 40), outline=(230, 210, 170), width=6); d.ellipse((x + 16, 184, x + 48, 216), fill=(240, 230, 210))
        elif motivo == 'choc': d.rounded_rectangle((x + 6, 160, x + 58, 264), 6, fill=(90, 52, 30), outline=(220, 180, 60), width=4)
        elif motivo == 'car': d.ellipse((x + 4, 176, x + 60, 232), fill=[(230, 70, 120), (250, 190, 40), (120, 200, 80), (120, 90, 220), (240, 120, 40)][i])
        else: d.rectangle((x + 8, 170, x + 56, 262), fill=(255, 255, 255), outline=(40, 160, 120), width=5); d.rectangle((x + 8, 200, x + 56, 230), fill=(40, 160, 120))
    d.rectangle((0, 0, W - 1, H - 1), outline=(255, 255, 255), width=4); return im

def precios(items):
    W, H = 1024, 64; im = Image.new('RGB', (W, H), (250, 246, 232)); d = ImageDraw.Draw(im); n = len(items)
    for i, (t, p) in enumerate(items):
        x = W * i // n; d.rectangle((x + 4, 6, x + W // n - 4, H - 6), fill=(255, 226, 60), outline=(200, 40, 40), width=3)
        d.text((x + 16, 32), t, font=F(24, False), fill=(40, 40, 40), anchor='lm'); d.text((x + W // n - 16, 32), p, font=F(30), fill=(200, 30, 30), anchor='rm')
    return im

def modelo(K):
    tin = K.pintura(0xf0f0f0, brillo=.4, tinte=1, desgaste=.45)
    borde = K.pintura(0xf3efe6, brillo=.42, desgaste=.4)
    lam = K.pintura(0xe4dfd3, brillo=.4, desgaste=.35)
    negro = K.plastico(0x202226)
    gris = K.pintura(0x1a2d66, brillo=.4)
    L, A, RC = 4.1, 1.9, .20
    ZB = .88
    # mueble base (con zócalo retranqueado) y borde claro
    K.extruir(rrect(L - .08, A - .08, RC - .03, 4), .08, en=(0, 0, 0), mat=negro, r=0, nombre='zocalo', detalle=1, uv=.4)
    K.extruir(rrect(L, A, RC, 4), ZB - .08, en=(0, 0, .08), mat=tin, r=.01, n=1, nombre='cuerpo', uv=.6)
    K.extruir(rrect(L, A, RC, 4), .04, en=(0, 0, ZB - .005), mat=borde, r=0, huecos=[rrect(L - .18, A - .18, RC - .09, 3)], nombre='borde', uv=.6)
    K.extruir(rrect(L - .16, A - .16, RC - .08, 3), .02, en=(0, 0, ZB - .005), mat=lam, r=0, nombre='fondo', detalle=1, uv=.4)
    ran = []
    for sy in (-1, 1):
        for x in (-1.5, -.5, .5, 1.5): ran.append(K.caja((.006, .005, .66), (x, sy * (A / 2 + .001), .45), gris, r=0, nombre='puerta'))
        ran.append(K.caja((3.5, .005, .006), (0, sy * (A / 2 + .001), .16), gris, r=0, nombre='puertah'))
    K.solo_relieve(*ran)
    # escalera central: tres peldaños a cada lado, con contrahuella y cartelitos de precio
    Z = [ZB + .13, ZB + .30, ZB + .47]; Y1 = [.81, .55, .29]
    for i in range(3):
        for s in (-1, 1):
            h = Z[i] - ZB
            K.caja((3.84, Y1[i], h), (0, s * Y1[i] / 2, ZB + .01), lam, r=0, base=True, nombre='peldano', uv=.4)
    K.caja((3.84, .07, .59), (0, 0, ZB + .01), lam, r=.004, n=1, base=True, nombre='lomo', uv=.4)
    tags = [[('ALFAJOR', '$900'), ('CHOCOL.', '$1200'), ('CARAMELOS', '$600'), ('CHICLES', '$450')]]
    for i in range(3):
        for s in (-1, 1):
            K.cartel(precios(tags[0]), 3.7, .055, (0, s * (Y1[i] + .0015), ZB + .01 + (Z[i] - ZB) * .5 + (Z[i] - ZB) * 0 - .005 if False else ZB + (Z[i] - ZB) * .5), rot=(0, 0, 0 if s < 0 else 180), rug=.6, nombre='precio', uv=2, detalle=1)
    # cajas display por fila (tipos repetidos en ciclos; algunas faltan o están corridas)
    imgs = [display('ALFAJORES', 'triple de dulce de leche', (38, 90, 170), (230, 170, 30), 'alf'), display('CHOCOLATES', 'con leche y almendras', (110, 60, 40), (200, 40, 40), 'choc'),
            display('CARAMELOS', 'frutales surtidos', (200, 60, 150), (120, 70, 200), 'car'), display('CHICLES', 'menta y frutilla', (30, 150, 120), (20, 100, 180), 'chi')]
    mats = [K.lamina(im, rug=.5) for im in imgs]
    tam = [(.19, .08, .10), (.17, .07, .13), (.17, .07, .15), (.15, .06, .12)]
    def carton(t, x, y, z, rx, s, xoff=0):
        w, d, h = tam[t]; m = mats[t]
        V = [(sx * w / 2, sy * d / 2, sz * h) for sz in (0, 1) for sy in (-1, 1) for sx in (-1, 1)]
        Fc = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
        fr = (lambda v: v[0] / w + .5) if s < 0 else (lambda v: -v[0] / w + .5)
        UV = [[(fr(V[i]), V[i][2] / h) for i in f] for f in Fc]
        return K.pieza(V, Fc, m, (x, y, z), (rx, 0, 0), nombre='display', uvs=UV, cartel=UV, detalle=1 if t < 2 else 0, uv=1.6)
    ANG = 10; paso = .20
    for i in range(3):
        for s in (-1, 1):
            rx = -s * ANG; yc = s * (Y1[i] - .13)
            for k in range(4):
                t = (k + i + (0 if s < 0 else 2)) % 4; x0 = -1.90 + k * paso
                # altura sobre la bandeja inclinada: la bandeja sube hacia adentro
                z0 = Z[i] + .0 + (.13 * math.sin(radians(ANG)) * 0)
                o = carton(t, x0, yc, z0, rx, s)
                offs = [((j * 4 * paso, 0, 0), 0) for j in range(1, 5) if x0 + j * 4 * paso <= 1.85 and not (j == 3 and k == 1) and not (j == 2 and k == 2 and i == 0)]
                K.copias(o, offs)
    # cartel del lomo
    K.vista('escalera', (1.6, -1.9, 1.9), (0, -.3, 1.15), 42)
    K.vista('esquina', (2.6, -1.5, 1.2), (1.8, -.6, .8), 40)
    K.vista('frente', (0, -1.4, 1.0), (0, -.2, 1.1), 50)
