# Puesto de cobro (caja registradora actual): pantalla táctil sobre pie con bisagra, visor de cliente en mástil,
# cajón de dinero de chapa con frente de plástico y cerradura, impresora térmica de tickets con ticket saliendo,
# lector de tarjetas con teclado (PIN pad) del lado del cliente y cables.
# Cajero hacia +Y, cliente hacia -Y.
from kit import *
from PIL import Image, ImageDraw, ImageFont

FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FR = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
FM = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
FMB = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'
def ft(p, n): return ImageFont.truetype(p, n)

# ---------------------------------------------------------------- imágenes
def img_pantalla():
    W, H = 1280, 720; im = Image.new('RGB', (W, H), (236, 240, 245)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 64), fill=(24, 62, 112)); d.text((24, 32), 'CAJA 1  ·  Turno mañana', font=ft(FB, 30), fill=(255, 255, 255), anchor='lm'); d.text((W - 24, 32), '10:42', font=ft(FB, 30), fill=(255, 255, 255), anchor='rm')
    # ticket (izquierda)
    d.rectangle((0, 64, 430, H), fill=(255, 255, 255)); d.line((430, 64, 430, H), fill=(190, 198, 208), width=3)
    d.text((22, 98), 'Ticket en curso', font=ft(FB, 26), fill=(24, 62, 112), anchor='lm'); d.line((22, 124, 408, 124), fill=(190, 198, 208), width=2)
    filas = [('2 × Leche entera 1 L', '2.900,00'), ('1 × Fideos 500 g', '980,00'), ('0,5 × Pan francés kg', '1.150,00')]
    y = 160
    for a, b in filas:
        d.text((22, y), a, font=ft(FR, 24), fill=(40, 46, 54), anchor='lm'); d.text((408, y + 36), b, font=ft(FB, 26), fill=(20, 24, 30), anchor='rm'); d.line((22, y + 64, 408, y + 64), fill=(226, 230, 236), width=2); y += 88
    d.rectangle((0, 520, 430, 600), fill=(232, 238, 246)); d.text((22, 560), 'TOTAL', font=ft(FB, 30), fill=(24, 62, 112), anchor='lm'); d.text((408, 560), '$ 5.030,00', font=ft(FB, 40), fill=(20, 24, 30), anchor='rm')
    d.rounded_rectangle((22, 618, 204, 690), 14, fill=(214, 220, 228)); d.text((113, 654), 'Descuento', font=ft(FB, 24), fill=(40, 46, 54), anchor='mm')
    d.rounded_rectangle((226, 618, 408, 690), 14, fill=(214, 220, 228)); d.text((317, 654), 'Cliente', font=ft(FB, 24), fill=(40, 46, 54), anchor='mm')
    # categorías
    cats = ['Almacén', 'Bebidas', 'Panadería', 'Limpieza', 'Varios']; x = 454
    for i, c in enumerate(cats):
        w = 148; act = i == 0; d.rounded_rectangle((x, 82, x + w, 134), 12, fill=(24, 62, 112) if act else (214, 220, 228)); d.text((x + w / 2, 108), c, font=ft(FB, 22), fill=(255, 255, 255) if act else (40, 46, 54), anchor='mm'); x += w + 8
    prod = [('Leche 1 L', '1.450', (92, 150, 214)), ('Yerba 500 g', '3.100', (120, 176, 110)), ('Fideos 500 g', '980', (232, 186, 88)), ('Arroz 1 kg', '1.320', (214, 132, 96)),
            ('Aceite 900 ml', '2.480', (232, 200, 80)), ('Azúcar 1 kg', '1.150', (150, 150, 214)), ('Harina 1 kg', '890', (190, 160, 120)), ('Galletitas', '1.200', (214, 110, 110)),
            ('Café 250 g', '3.650', (150, 110, 90)), ('Mermelada', '1.780', (200, 90, 130)), ('Atún lata', '1.950', (90, 170, 180)), ('Sal fina', '640', (170, 180, 190))]
    for i, (n, p, c) in enumerate(prod):
        cx, cy = 454 + (i % 4) * 202, 156 + (i // 4) * 146; d.rounded_rectangle((cx, cy, cx + 192, cy + 136), 16, fill=c); d.rounded_rectangle((cx, cy + 90, cx + 192, cy + 136), 16, fill=tuple(int(v * .78) for v in c)); d.rectangle((cx, cy + 90, cx + 192, cy + 106), fill=tuple(int(v * .78) for v in c))
        d.text((cx + 96, cy + 46), n, font=ft(FB, 24), fill=(255, 255, 255), anchor='mm'); d.text((cx + 96, cy + 114), '$ ' + p, font=ft(FB, 24), fill=(255, 255, 255), anchor='mm')
    d.rounded_rectangle((454, 606, 1256, 696), 18, fill=(46, 160, 88)); d.text((855, 651), 'COBRAR   $ 5.030,00', font=ft(FB, 42), fill=(255, 255, 255), anchor='mm')
    return im

def img_visor():
    W, H = 960, 320; im = Image.new('RGB', (W, H), (8, 20, 34)); d = ImageDraw.Draw(im)
    d.text((40, 52), 'TOTAL A PAGAR', font=ft(FB, 44), fill=(110, 200, 230), anchor='lm')
    d.text((W - 40, 150), '$ 5.030,00', font=ft(FB, 150), fill=(255, 255, 255), anchor='rm')
    d.line((40, 232, W - 40, 232), fill=(40, 70, 96), width=3)
    d.text((W // 2, 280), 'Gracias por su compra', font=ft(FR, 42), fill=(150, 190, 210), anchor='mm')
    return im

def img_pinpad():
    W, H = 470, 1000; im = Image.new('RGB', (W, H), (24, 26, 30)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((24, 28, W - 24, 214), 14, fill=(30, 72, 84)); d.text((W // 2, 80), 'INGRESE SU PIN', font=ft(FB, 32), fill=(214, 240, 244), anchor='mm'); d.text((W // 2, 150), '$ 5.030,00', font=ft(FB, 46), fill=(255, 255, 255), anchor='mm')
    cx, cy = W // 2, 262
    for r in (14, 26, 38): d.arc((cx - r, cy - r + 14, cx + r, cy + r + 14), 215, 325, fill=(150, 156, 164), width=5)
    d.ellipse((cx - 5, cy + 22, cx + 5, cy + 32), fill=(150, 156, 164))
    teclas = ['1', '2', '3', '4', '5', '6', '7', '8', '9', '', '0', '']
    for i, t in enumerate(teclas):
        x, y = 36 + (i % 3) * 132, 320 + (i // 3) * 118; d.rounded_rectangle((x, y, x + 120, y + 106), 16, fill=(212, 215, 220), outline=(150, 154, 160), width=3)
        d.rounded_rectangle((x + 6, y + 6, x + 114, y + 60), 10, fill=(226, 229, 233))
        if t: d.text((x + 60, y + 53), t, font=ft(FB, 54), fill=(34, 36, 40), anchor='mm')
    for x, c, s in ((36, (190, 52, 52), 'X'), (168, (222, 184, 56), '‹'), (300, (52, 150, 82), 'OK')):
        d.rounded_rectangle((x, 806, x + 120, 900), 16, fill=c, outline=tuple(int(v * .7) for v in c), width=3); d.text((x + 60, 853), s, font=ft(FB, 44), fill=(255, 255, 255), anchor='mm')
    d.text((W // 2, 950), 'Insertar · deslizar · acercar', font=ft(FR, 20), fill=(130, 136, 144), anchor='mm')
    return im

def img_ticket():
    W, H = 400, 940; im = Image.new('RGB', (W, H), (250, 249, 245)); d = ImageDraw.Draw(im); y = 36
    d.text((W // 2, y), 'ALMACÉN DON PEDRO', font=ft(FMB, 28), fill=(28, 28, 30), anchor='mm'); y += 40
    d.text((W // 2, y), 'Av. Belgrano 1234', font=ft(FM, 22), fill=(60, 60, 64), anchor='mm'); y += 28; d.text((W // 2, y), 'CUIT 30-00000000-0', font=ft(FM, 22), fill=(60, 60, 64), anchor='mm'); y += 40
    d.line((20, y, W - 20, y), fill=(120, 120, 124), width=2); y += 26
    for a, b in (('2 Leche entera 1L', '2.900,00'), ('1 Fideos 500g', '980,00'), ('0,5 Pan francés', '1.150,00')):
        d.text((24, y), a, font=ft(FM, 22), fill=(30, 30, 34), anchor='lm'); y += 30; d.text((W - 24, y), b, font=ft(FM, 22), fill=(30, 30, 34), anchor='rm'); y += 40
    d.line((20, y, W - 20, y), fill=(120, 120, 124), width=2); y += 36
    d.text((24, y), 'TOTAL', font=ft(FMB, 32), fill=(20, 20, 22), anchor='lm'); d.text((W - 24, y + 44), '$ 5.030,00', font=ft(FMB, 36), fill=(20, 20, 22), anchor='rm'); y += 110
    d.text((24, y), 'Tarjeta de débito', font=ft(FM, 22), fill=(60, 60, 64), anchor='lm'); y += 40
    d.line((20, y, W - 20, y), fill=(120, 120, 124), width=2); y += 36
    d.text((W // 2, y), 'Ticket Nº 0001-00048213', font=ft(FM, 20), fill=(60, 60, 64), anchor='mm'); y += 36
    for i in range(34): d.rectangle((60 + i * 8 + (i % 3) * 1, y, 60 + i * 8 + 2 + (i % 4), y + 60), fill=(30, 30, 34))
    d.text((W // 2, y + 100), '¡Gracias por su compra!', font=ft(FM, 22), fill=(60, 60, 64), anchor='mm')
    return im

def img_etiqueta():
    W, H = 600, 340; im = Image.new('RGB', (W, H), (226, 228, 230)); d = ImageDraw.Draw(im)
    d.text((24, 40), 'Terminal táctil FK-15T', font=ft(FB, 34), fill=(30, 32, 36), anchor='lm'); d.text((24, 86), '12 V  5 A  ·  60 W', font=ft(FR, 30), fill=(50, 52, 56), anchor='lm')
    d.text((24, 128), 'N° de serie  00482137-A', font=ft(FR, 28), fill=(50, 52, 56), anchor='lm'); d.line((24, 160, W - 24, 160), fill=(120, 122, 126), width=3)
    for i in range(60): d.rectangle((24 + i * 9, 184, 24 + i * 9 + 2 + (i * 7) % 4, 300), fill=(30, 32, 36))
    return im

# ---------------------------------------------------------------- modelo
def modelo(K):
    K.jaula = .0025
    carcasa = K.pintura(0x555b65, brillo=.36, desgaste=.55)
    negro = K.plastico(0x2a2c31, brillo=.38)
    negro2 = K.plastico(0x1a1c1f, brillo=.30)
    gris = K.plastico(0x545962, brillo=.40)
    brillo_neg = K.plastico(0x121417, brillo=.16, textura=.2)
    alu = K.metal('aluminio', eje='Z')
    cromo = K.metal('cromo')
    acero = K.metal('acero', eje='X')
    goma = K.goma(0x17181a)
    tapa_m = K.plastico(0x373a40, brillo=.30)
    cable = K.goma(0x141517)
    p_tick = K.lamina(img_ticket(), rug=.9)

    # ======== cajón de dinero (derecha) ========
    DX, DY = .21, .098
    K.caja((.380, .392, .0935), (DX, DY - .002, .04675), carcasa, r=.004, n=1, nombre='bandeja', uv=.5)                       # bandeja de chapa
    K.caja((.386, .402, .013), (DX, DY, .0885), carcasa, r=.0045, n=1, nombre='tapa', uv=.6, detalle=1)                               # tapa con labio
    K.caja((.358, .0105, .072), (DX, .2935, .0425), gris, r=.003, n=1, nombre='frente', uv=.5, detalle=1)                              # frente de plástico del cajón
    K.caja((.150, .004, .006), (DX - .06, .2985, .066), negro2, r=.0015, n=1, nombre='agarre', detalle=0)           # ranura de apertura
    cer = K.cil(.0085, .0095, (DX + .146, .290, .040), cromo, eje='Y', seg=10, b=0, nombre='cerradura', detalle=1, uv=2.2)
    K.solo_relieve(K.caja((.0018, .0016, .0105), (DX + .146, .2996, .040), negro2, r=0, nombre='llave', detalle=1))
    K.caja((.030, .003, .010), (DX - .146, .2985, .026), negro, r=.0015, n=1, nombre='boton', detalle=0)

    # ======== impresora de tickets (sobre el cajón) ========
    zb, px, py = .0955, .3075, .060
    cuerpo = [(py - .095, 0), (py + .095, 0), (py + .095, .0695), (py - .095, .0695)]
    tapa_p = [(py + .095, .0715), (py + .095, .077), (py + .090, .090), (py + .064, .108), (py - .046, .121), (py - .088, .117), (py - .095, .104), (py - .095, .0715)]
    K.extruir(cuerpo, .135, (px - .0675, 0, zb), negro, eje='X', r=.003, n=1, nombre='impresora_cuerpo', uv=.6)
    K.extruir(tapa_p, .135, (px - .0675, 0, zb), tapa_m, eje='X', r=.003, n=1, nombre='impresora_tapa', uv=.8)
    K.caja((.130, .184, .0035), (px, py, zb + .0705), negro2, r=0, nombre='impresora_nucleo', detalle=1, uv=.4)   # fondo oscuro de la juntura
    # boca de papel en la pendiente y barra de corte
    pend = atan2(.108 - .090, .090 - .064)
    cy_, cz_ = py + .077, zb + .099
    K.solo_relieve(K.caja((.094, .0140, .0016), (px, cy_, cz_ + .0004), negro2, r=0, rot=(-math.degrees(pend), 0, 0), nombre='boca'))
    K.caja((.100, .0035, .0030), (px, cy_ + .0075, cz_ - .0035), acero, r=.0008, n=1, rot=(-math.degrees(pend), 0, 0), nombre='barra_corte', detalle=1)
    # botón de avance y luces en la tapa
    K.cil(.0072, .0034, (px - .043, py + .030, zb + .1142), gris, seg=8, b=0, nombre='btn_avance', detalle=0, rot=(-5, 0, 0))
    K.cil(.0020, .0016, (px - .020, py + .030, zb + .1148), K.luz(0x7dff9a, 1.2), seg=6, b=0, nombre='led_ok', detalle=0, rot=(-5, 0, 0))
    K.cil(.0020, .0016, (px - .008, py + .030, zb + .1148), negro2, seg=6, b=0, nombre='led_err', detalle=0, rot=(-5, 0, 0))
    # ticket que sale de la impresora
    ylug, zlug = cy_ + .004, cz_ + .002
    ruta = [(ylug, zlug), (ylug + .012, zlug + .020), (ylug + .036, zlug + .034), (ylug + .066, zlug + .028), (ylug + .086, zlug + .006), (ylug + .095, zlug - .026), (ylug + .099, zlug - .060)]
    ruta = suave(ruta, 2); nv = len(ruta) - 1; nu = 1; ancho = .058; lt = [0]
    for a, b in zip(ruta, ruta[1:]): lt.append(lt[-1] + hypot(b[0] - a[0], b[1] - a[1]))
    LT = lt[-1]
    def tira(u, v):
        t = v * nv; i = min(int(t), nv - 1); f = t - i; yy = ruta[i][0] + (ruta[i + 1][0] - ruta[i][0]) * f; zz = ruta[i][1] + (ruta[i + 1][1] - ruta[i][1]) * f; return (px + (.5 - u) * ancho, yy, zz)
    # el papel sale con el texto hacia afuera (+Y arriba/adelante)
    Q = [[(i / nu, j / nv), ((i + 1) / nu, j / nv), ((i + 1) / nu, (j + 1) / nv), (i / nu, (j + 1) / nv)] for j in range(nv) for i in range(nu)]
    # texto de arriba hacia abajo: v=0 en la boca, el ticket va de la boca hacia abajo
    Qi = [[(a, 1 - b) for a, b in q] for q in Q]
    K.superficie(tira, nu, nv, p_tick, e=.0004, nombre='ticket', uvs=[[(u * ancho, v * LT) for u, v in q] for q in Q], cartel=Qi, detalle=1, uv=3.2, suave=80)

    # ======== pantalla táctil (izquierda) ========
    th = 14; t_ = math.radians(th); NN = Vector((0, cos(t_), sin(t_))); UP = Vector((0, -sin(t_), cos(t_))); O = Vector((-.215, .045, .29))
    def P(lx, lu, ln): return tuple(O + Vector((lx, 0, 0)) + UP * lu + NN * ln)
    # base y cuello
    K.extruir(rrect(.250, .200, .040, 2), .012, (-.215, .045, 0), negro, r=.0035, n=1, nombre='base_pie', uv=.5)
    K.cil(.030, .006, (-.215, 0, .012), alu, seg=12, b=.0015, nombre='collar', uv=.5, detalle=0)
    bis = Vector((-.215, .0256, .244))
    cam = curvar([(-.215, -.004, .014), (-.215, -.013, .105), (-.215, -.004, .195), tuple(bis)], .06, 2)
    K.cano(cam, 1, negro, perfil=rrect(.052, .026, .011, 1), r2=.86, seg=10, nombre='cuello', uv=.6)
    K.cil(.0125, .092, (-.215 - .046, bis.y, bis.z), gris, eje='X', seg=10, b=.0015, nombre='bisagra', uv=.5, detalle=1)
    # cuerpo del panel: marco frontal fino + joroba trasera
    K.caja((.362, .012, .217), P(0, 0, 0), brillo_neg, r=.005, n=1, rot=(th, 0, 0), nombre='panel', uv=.5)
    K.caja((.336, .016, .190), P(0, -.004, -.0105), negro, r=.008, n=1, rot=(th, 0, 0), nombre='panel_dorso', uv=.7, detalle=1)
    K.cartel(img_pantalla(), .332, .187, P(0, .0, .00625), rot=(-th, 0, 180), rug=.18, luz=.55, nombre='pantalla', uv=3.2)
    K.cartel(img_etiqueta(), .060, .034, P(-.095, -.060, -.0229), rot=(th, 0, 0), rug=.8, nombre='etiqueta', detalle=1, uv=2.4)
    for k_ in range(7):
        K.solo_relieve(K.caja((.070, .0012, .0036), P(.095, -.030 - k_ * .0085, -.0231), negro2, r=0, rot=(th, 0, 0), nombre='rejilla'))
    K.cil(.0022, .0010, P(0, -.1015, .0065), K.luz(0xbfe3ff, .8), eje='Y', seg=8, b=0, nombre='camara', rot=(th - 90, 0, 0), detalle=0)

    # ======== visor de cliente en mástil ========
    VX, VY = -.215, -.042
    K.cil(.0085, .405, (VX, VY, .012), alu, seg=10, b=0, nombre='mastil', uv=.5, detalle=1)
    K.cil(.0125, .018, (VX, VY, .012), alu, seg=8, b=0, nombre='mastil_pie', uv=.5, detalle=0)
    vz = .4575; vr = -8
    K.caja((.210, .020, .086), (VX, VY - .003, vz), brillo_neg, r=.006, n=1, rot=(vr, 0, 0), nombre='visor', uv=.5)
    K.caja((.060, .022, .030), (VX, VY + .010, vz - .036), negro, r=.006, n=1, rot=(vr, 0, 0), nombre='visor_soporte', detalle=0)
    vn = Vector((0, -cos(math.radians(8)), sin(math.radians(8))))
    cv = Vector((VX, VY - .003, vz)) + vn * .0102
    K.cartel(img_visor(), .190, .064, tuple(cv), rot=(vr, 0, 0), rug=.18, luz=.6, nombre='visor_img', uv=2.4)

    # ======== lector de tarjetas con teclado (lado del cliente) ========
    LX, LY = .21, -.228
    K.extruir(rrect(.092, .108, .018, 2), .008, (LX, LY, 0), negro, r=.003, n=1, nombre='pad_base', detalle=1, uv=.5)
    K.cil(.014, .020, (LX, LY + .020, .008), negro2, seg=8, b=.001, nombre='pad_col', detalle=0, uv=.5)
    ang = 24; a_ = math.radians(ang); zc = .088
    K.caja((.078, .150, .022), (LX, LY - .004, zc), negro2, r=.007, n=1, rot=(ang, 0, 0), nombre='pad', uv=.5)
    nrm = Vector((0, -sin(a_), cos(a_)))
    cp = Vector((LX, LY - .004, zc)) + nrm * .0112
    K.cartel(img_pinpad(), .070, .1487, tuple(cp), rot=(-90 + ang, 0, 0), rug=.3, luz=.18, nombre='pad_teclas', uv=4.0)

    # ======== cables ========
    K.cano(curvar([(LX, LY + .034, .004), (LX, -.140, .004), (LX + .01, -.118, .010), (LX + .02, -.104, .040)], .02, 2), .0026, cable, seg=5, tapas=False, nombre='cable_pad', detalle=1)
    K.cano(curvar([(-.215, -.058, .003), (-.15, -.108, .003), (.03, -.114, .003), (.055, -.106, .022), (.055, -.0995, .050)], .03, 2), .0032, cable, seg=5, tapas=False, nombre='cable_pantalla', detalle=1)

    K.vista('pantalla', (-.215, .55, .42), (-.215, .045, .29), 38)
    K.vista('cajon_impresora', (.05, .70, .26), (.22, .15, .09), 42)
    K.vista('cliente', (-.05, -.62, .50), (-.05, -.10, .26), 48)
    K.vista('pinpad', (.21, -.52, .32), (.21, -.22, .06), 32)
