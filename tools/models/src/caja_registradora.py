# Puesto de cobro (caja registradora actual): pantalla táctil sobre pie con bisagra, visor de cliente en mástil,
# cajón de dinero de chapa con frente de plástico y cerradura, impresora térmica de tickets con ticket saliendo,
# lector de tarjetas con teclado (PIN pad) del lado del cliente y cables.
# Cajero hacia +Y, cliente hacia -Y.
from kit import *
import bmesh
from PIL import Image, ImageDraw, ImageFont

FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FR = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
FM = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
FMB = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'
def ft(p, n): return ImageFont.truetype(p, n)

# ---------------------------------------------------------------- imágenes
def img_pantalla():
    W, H = 640, 360; im = Image.new('RGB', (W, H), (232, 237, 244)); d = ImageDraw.Draw(im)
    azul, tinta = (24, 62, 112), (20, 24, 30)
    d.rectangle((0, 0, W, 50), fill=azul); d.text((16, 26), 'CAJA 1', font=ft(FB, 36), fill=(255, 255, 255), anchor='lm'); d.text((W - 16, 26), '10:42', font=ft(FB, 36), fill=(255, 255, 255), anchor='rm')
    d.rectangle((0, 50, 232, H), fill=(255, 255, 255))
    for i, (n, v) in enumerate((('Leche', '2.900'), ('Fideos', '980'), ('Pan', '1.150'))):
        y = 82 + i * 48; d.text((12, y), n, font=ft(FB, 29), fill=(52, 60, 72), anchor='lm'); d.text((220, y), v, font=ft(FB, 29), fill=tinta, anchor='rm'); d.line((12, y + 24, 220, y + 24), fill=(196, 204, 214), width=3)
    d.rectangle((0, 232, 232, H), fill=(214, 228, 246)); d.text((116, 262), 'TOTAL', font=ft(FB, 34), fill=azul, anchor='mm'); d.text((116, 318), '$5.030', font=ft(FB, 58), fill=tinta, anchor='mm')
    prod = [('Leche', (50, 118, 196)), ('Yerba', (66, 140, 66)), ('Pan', (196, 132, 30)), ('Arroz', (184, 90, 52)), ('Café', (116, 78, 60)), ('Atún', (30, 132, 144))]
    for i, (n, c) in enumerate(prod):
        cx, cy = 242 + (i % 3) * 132, 60 + (i // 3) * 106; d.rounded_rectangle((cx, cy, cx + 124, cy + 98), 12, fill=c); d.text((cx + 62, cy + 49), n, font=ft(FB, 36), fill=(255, 255, 255), anchor='mm')
    d.rounded_rectangle((242, 274, 630, 350), 14, fill=(34, 142, 72)); d.text((436, 312), 'COBRAR', font=ft(FB, 54), fill=(255, 255, 255), anchor='mm')
    return im

def img_visor():
    W, H = 600, 204; im = Image.new('RGB', (W, H), (8, 20, 34)); d = ImageDraw.Draw(im)
    d.text((W // 2, 40), 'SU TOTAL', font=ft(FB, 52), fill=(120, 214, 240), anchor='mm')
    d.text((W // 2, 135), '$ 5.030', font=ft(FB, 132), fill=(255, 255, 255), anchor='mm')
    return im

def img_pinpad():
    W, H = 350, 744; im = Image.new('RGB', (W, H), (24, 26, 30)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((16, 16, W - 16, 196), 14, fill=(32, 92, 108)); d.text((W // 2, 62), 'PIN', font=ft(FB, 62), fill=(214, 240, 244), anchor='mm'); d.text((W // 2, 144), '$5.030', font=ft(FB, 70), fill=(255, 255, 255), anchor='mm')
    for i, t in enumerate(['1', '2', '3', '4', '5', '6', '7', '8', '9', '', '0', '']):
        x, y = 16 + (i % 3) * 110, 218 + (i // 3) * 100; d.rounded_rectangle((x, y, x + 98, y + 86), 14, fill=(222, 225, 230))
        if t: d.text((x + 49, y + 44), t, font=ft(FB, 68), fill=(20, 22, 26), anchor='mm')
    for x, c in ((16, (200, 48, 48)), (126, (230, 188, 40)), (236, (46, 156, 78))):
        d.rounded_rectangle((x, 630, x + 98, 724), 14, fill=c)
    d.line((42, 654, 88, 700), fill=(255, 255, 255), width=14); d.line((88, 654, 42, 700), fill=(255, 255, 255), width=14)
    d.line((150, 677, 200, 677), fill=(255, 255, 255), width=14)
    d.line((260, 678, 278, 698, 312, 656), fill=(255, 255, 255), width=14, joint='curve')
    return im

def img_ticket():
    W, H = 240, 580; im = Image.new('RGB', (W, H), (250, 249, 245)); d = ImageDraw.Draw(im); n = (24, 24, 28)
    d.text((W // 2, 34), 'ALMACÉN', font=ft(FMB, 44), fill=n, anchor='mm'); d.text((W // 2, 80), 'DON PEDRO', font=ft(FMB, 36), fill=n, anchor='mm')
    d.line((12, 114, W - 12, 114), fill=n, width=5)
    for i, (a, b) in enumerate((('Leche', '2900'), ('Fideos', '980'), ('Pan', '1150'))):
        y = 150 + i * 52; d.text((10, y), a, font=ft(FMB, 30), fill=n, anchor='lm'); d.text((W - 10, y), b, font=ft(FMB, 30), fill=n, anchor='rm')
    d.line((12, 298, W - 12, 298), fill=n, width=5); d.text((W // 2, 334), 'TOTAL', font=ft(FMB, 40), fill=n, anchor='mm'); d.text((W // 2, 390), '$5.030', font=ft(FMB, 58), fill=n, anchor='mm')
    x = 22; i = 0
    while x < W - 26:
        g = (3, 7, 4, 9)[(i * 5 + i // 3) % 4]; d.rectangle((x, 444, x + g, 530), fill=n); x += g + 5; i += 1
    return im

def img_tarjeta():
    W, H = 240, 170; im = Image.new('RGB', (W, H), (40, 104, 176)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((28, 62, 88, 108), 8, fill=(222, 184, 84)); d.line((28, 85, 88, 85), fill=(140, 106, 36), width=4); d.line((58, 62, 58, 108), fill=(140, 106, 36), width=4)
    d.rectangle((0, 130, W, 150), fill=(226, 232, 240))
    return im

def img_etiqueta():
    W, H = 300, 170; im = Image.new('RGB', (W, H), (226, 228, 230)); d = ImageDraw.Draw(im); n = (24, 26, 30)
    d.text((W // 2, 40), 'FK-15T', font=ft(FB, 58), fill=n, anchor='mm')
    x = 20; i = 0
    while x < W - 26:
        g = (4, 9, 5, 12)[(i * 5 + i // 3) % 4]; d.rectangle((x, 84, x + g, 152), fill=n); x += g + 7; i += 1
    return im

# ---------------------------------------------------------------- modelo
def sin_cara(o, n):
    """saca las caras que nunca se ven (contra el piso o tapadas por otra pieza)"""
    bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.dot(Vector(n)) > .99], context='FACES'); bm.to_mesh(o.data); bm.free()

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
    cable = K.goma(0x141517)
    p_tick = K.lamina(img_ticket(), rug=.9)

    # ======== cajón de dinero (derecha) ========
    DX, DY = .21, .098
    aro = lambda w, d, r, y, z: [(x, yy, z) for x, yy in rrect(w, d, r, 1, DX, y)]
    carc = K.loft([aro(.380, .386, .006, .094, .007), aro(.380, .386, .006, .094, .0815), aro(.386, .402, .007, DY, .0820), aro(.386, .402, .007, DY, .0915),
                   aro(.378, .394, .005, DY, .0955)], carcasa, nombre='carcasa', uv=.4, suave=50); sin_cara(carc, (0, 0, -1))
    junta = K.caja((.368, .0030, .068), (DX, .2875, .044), negro2, r=0, nombre='junta_cajon', uv=.15, detalle=1)                      # luz oscura alrededor del frente
    sin_cara(junta, (0, -1, 0))
    fr = K.caja((.354, .0085, .056), (DX, .2925, .044), gris, r=.0028, n=1, nombre='frente', uv=.6, detalle=1)                        # frente de plástico del cajón
    sin_cara(fr, (0, -1, 0))
    for sx in (-.045, .055):                                                                                                        # ranuras para cheques y vales
        ran = K.caja((.072, .0022, .0050), (DX + sx, .2972, .057), negro2, r=0, nombre='ranura', uv=.15, detalle=0); sin_cara(ran, (0, -1, 0))
    K.caja((.130, .0062, .0085), (DX + .010, .2988, .027), negro2, r=.0025, n=1, nombre='agarre', detalle=0, uv=.25)                  # manija
    K.cil(.0115, .0060, (DX + .140, .2955, .045), cromo, eje='Y', seg=10, b=.0012, nombre='cerradura', detalle=1, uv=1.0)
    llave = K.caja((.0045, .0030, .020), (DX + .140, .3030, .045), acero, r=0, nombre='llave', uv=.4, detalle=0); sin_cara(llave, (0, -1, 0))
    pata = K.cil(.011, .0072, (DX - .165, -.072, 0), goma, seg=8, b=0, nombre='pata', detalle=0, uv=.15)
    K.copias(pata, [((.330, 0, 0), 0), ((0, .330, 0), 0), ((.330, .330, 0), 0)])

    # ======== impresora de tickets (sobre el cajón) ========
    zb, px, py = .0955, .3075, .060
    perfil = [(py - .095, 0), (py + .095, 0), (py + .095, .077), (py + .090, .090), (py + .064, .108), (py - .046, .121), (py - .095, .110)]
    def mat_imp(N):                                                                                                                # base negra, junta y tapa más clara
        z = N.xyz(N.pos())[2]; col = N.mezcla(N.mat('GREATER_THAN', z, zb + .068), lin(0x202226), lin(0x50555f)); raya = N.mat('LESS_THAN', N.mat('ABSOLUTE', N.mat('SUBTRACT', z, zb + .068)), .0034)
        return dict(color=N.mezcla(raya, col, lin(0x07080a)), rug=N.rango(N.ruido(9, 3, .55), .3, .7, .28, .42), relieve=N.ruido(230, 1, .5), prof=.00015)
    tapa_m = K.material('impresora_dos_tonos', mat_imp)
    K.extruir(perfil, .135, (px - .0675, 0, zb), tapa_m, eje='X', r=.0035, n=1, nombre='impresora', uv=.45)
    jt = K.caja((.1364, .1914, .0046), (px, py, zb + .068), negro2, r=0, nombre='junta_imp', uv=.12, detalle=1); sin_cara(jt, (0, 0, 1)); sin_cara(jt, (0, 0, -1))
    puertos = K.caja((.070, .0022, .022), (px, py - .0958, zb + .030), negro2, r=0, nombre='puertos', uv=.2, detalle=0); sin_cara(puertos, (0, 1, 0))     # conectores del lado de atrás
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
    K.superficie(tira, nu, nv, p_tick, e=.0004, nombre='ticket', uvs=[[(u * ancho, v * LT) for u, v in q] for q in Q], cartel=Qi, detalle=1, uv=4.0, suave=80)

    # ======== pantalla táctil (izquierda) ========
    th = 14; t_ = math.radians(th); NN = Vector((0, cos(t_), sin(t_))); UP = Vector((0, -sin(t_), cos(t_))); O = Vector((-.215, .045, .29))
    def P(lx, lu, ln): return tuple(O + Vector((lx, 0, 0)) + UP * lu + NN * ln)
    # base y cuello
    aro = lambda w, d, r, z: [(x, y, z) for x, y in rrect(w, d, r, 1, -.215, .045)]
    pie = K.loft([aro(.250, .200, .045, 0), aro(.250, .200, .045, .0085), aro(.241, .191, .041, .013)], negro, nombre='base_pie', uv=.25, suave=50); sin_cara(pie, (0, 0, -1))
    K.cil(.030, .006, (-.215, 0, .012), alu, seg=12, b=.0015, nombre='collar', uv=.3, detalle=0)
    bis = Vector((-.215, .0256, .244))
    cam = [(-.215, -.004, .012), (-.215, -.013, .105), (-.215, -.006, .192), tuple(bis)]
    K.cano(cam, 1, negro, perfil=rrect(.052, .028, .010, 1), r2=.86, nombre='cuello', uv=.3, suave=50)
    K.cil(.0125, .092, (-.215 - .046, bis.y, bis.z), gris, eje='X', seg=10, b=.0015, nombre='bisagra', uv=.25, detalle=1)
    # cuerpo del panel: marco frontal fino + joroba trasera
    K.caja((.362, .012, .217), P(0, 0, 0), brillo_neg, r=.005, n=1, rot=(th, 0, 0), nombre='panel', uv=.35)
    dor = K.caja((.300, .016, .165), P(0, -.004, -.0105), negro, r=.007, n=1, rot=(th, 0, 0), nombre='panel_dorso', uv=.3, detalle=1); sin_cara(dor, (0, 1, 0))
    K.cartel(img_pantalla(), .332, .187, P(0, .0, .00625), rot=(-th, 0, 180), rug=.18, luz=.55, nombre='pantalla', uv=4.2)
    K.cartel(img_etiqueta(), .060, .034, P(-.082, -.050, -.0229), rot=(th, 0, 0), rug=.8, nombre='etiqueta', detalle=1, uv=2.2)
    for k_ in range(6):
        K.solo_relieve(K.caja((.070, .0012, .0036), P(.085, -.022 - k_ * .0085, -.0231), negro2, r=0, rot=(th, 0, 0), nombre='rejilla'))
    K.cil(.0022, .0010, P(0, -.1015, .0065), K.luz(0xbfe3ff, .8), eje='Y', seg=8, b=0, nombre='camara', rot=(th - 90, 0, 0), detalle=0)

    # ======== visor de cliente en mástil ========
    VX, VY = -.215, -.042
    K.cil(.0085, .405, (VX, VY, .012), alu, seg=6, b=0, nombre='mastil', uv=.4)
    K.caja((.030, .040, .022), (VX, -.030, .168), negro2, r=.004, n=1, nombre='abrazadera', uv=.2, detalle=0)
    K.cil(.0125, .018, (VX, VY, .012), alu, seg=8, b=0, nombre='mastil_pie', uv=.3, detalle=0)
    vz = .4575; vr = -8
    K.caja((.210, .020, .086), (VX, VY - .003, vz), brillo_neg, r=.006, n=1, rot=(vr, 0, 0), nombre='visor', uv=.3)
    K.caja((.060, .022, .030), (VX, VY + .010, vz - .036), negro, r=.006, n=1, rot=(vr, 0, 0), nombre='visor_soporte', detalle=0, uv=.2)
    vn = Vector((0, -cos(math.radians(8)), sin(math.radians(8))))
    cv = Vector((VX, VY - .003, vz)) + vn * .0102
    K.cartel(img_visor(), .190, .064, tuple(cv), rot=(vr, 0, 0), rug=.18, luz=.6, nombre='visor_img', uv=3.4)

    # ======== lector de tarjetas con teclado (lado del cliente) ========
    LX, LY = .21, -.196
    pb = K.extruir(rrect(.094, .108, .022, 1), .009, (LX, LY, 0), negro, r=.003, n=1, nombre='pad_base', detalle=1, uv=.25)
    pc = K.extruir([(LY - .004, .007), (LY + .034, .007), (LY + .028, .090), (LY + .006, .081)], .034, (LX - .017, 0, 0), negro2, eje='X', r=0, nombre='pad_col', uv=.2)
    ang = 24; a_ = math.radians(ang); zc = .088
    K.caja((.078, .150, .022), (LX, LY - .004, zc), gris, r=.009, n=1, rot=(ang, 0, 0), nombre='pad', uv=.45)
    ux = Vector((0, cos(a_), sin(a_))); c0 = Vector((LX, LY - .004, zc))
    K.caja((.060, .012, .010), tuple(c0 - ux * .077), negro2, r=.002, n=1, rot=(ang, 0, 0), nombre='ranura_chip', uv=.2, detalle=0)                    # boca para la tarjeta con chip
    K.cartel(img_tarjeta(), .048, .034, tuple(c0 - ux * .094), rot=(-90 + ang, 0, 0), rug=.25, nombre='tarjeta', uv=2.6, detalle=0)
    nrm = Vector((0, -sin(a_), cos(a_)))
    cp = Vector((LX, LY - .004, zc)) + nrm * .0112
    K.cartel(img_pinpad(), .070, .1487, tuple(cp), rot=(-90 + ang, 0, 0), rug=.3, luz=.18, nombre='pad_teclas', uv=4.6)

    # ======== cables ========
    K.cano(curvar([(LX, LY + .034, .004), (LX, -.125, .004), (LX + .01, -.113, .014), (LX + .02, -.104, .040)], .02, 2), .0026, cable, seg=5, tapas=False, nombre='cable_pad', detalle=1, uv=.25)
    K.cano(curvar([(-.215, -.058, .003), (-.15, -.108, .003), (.03, -.114, .003), (.055, -.106, .022), (.055, -.0995, .050)], .03, 2), .0032, cable, seg=5, tapas=False, nombre='cable_pantalla', detalle=1, uv=.25)

    for x, z in ((LX + .02, .040), (.055, .050)):                                    # fichas en el dorso del cajón
        K.caja((.014, .012, .011), (x, -.1035, z), negro2, r=.002, n=1, nombre='ficha', uv=.2, detalle=0)

    K.vista('pantalla', (-.215, .55, .42), (-.215, .045, .29), 38)
    K.vista('cajon_impresora', (.05, .70, .26), (.22, .15, .09), 42)
    K.vista('cliente', (-.05, -.62, .50), (-.05, -.10, .26), 48)
    K.vista('pinpad', (.21, -.50, .32), (.21, -.20, .06), 32)
