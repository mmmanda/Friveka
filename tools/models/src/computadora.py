# Computadora de oficina: monitor plano de 27" (pantalla encendida con escritorio simple), teclado completo con
# bloque numérico, mouse con cable sobre alfombrilla. Frente (usuario) en -Y. Los cables se pierden detrás del monitor.
from kit import *
from PIL import Image, ImageDraw, ImageFont, ImageFilter

TH = -6.0                      # inclinación del panel (grados, la parte alta se echa hacia atrás)
CX, CY, CZ = -.100, .160, .241   # centro del panel (frente) en el modelo
KX, KY0, KY1 = -.100, -.225, -.085   # teclado: centro X, frente, fondo
KZ0, KZ1 = .012, .024             # altura del frente y del fondo del teclado
U = .019                           # 1 tecla = 19 mm
MX, MY = .290, -.105               # mouse / alfombrilla

def Pm(x, y, z):
    """punto del sistema del panel (x ancho, y profundidad hacia atrás desde el frente, z alto desde el centro) -> modelo"""
    a = radians(TH); return (CX + x, CY + y * cos(a) - z * sin(a), CZ + y * sin(a) + z * cos(a))

def fix(o):
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o

F_ = '/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf'
def fuente(n, b=True): return ImageFont.truetype(F_ % ('-Bold' if b else ''), max(1, int(round(n))))

def escritorio_img():
    """escritorio simple (sin marcas), diagramado para ~200x112 texels: íconos, una ventana con pedido y barra de tareas.
    Las coordenadas son texels finales: todo grande y contrastado para que se lea."""
    W, H, s = 200, 112, 6; im = Image.new('RGB', (W * s, H * s))
    gy, gx = np.mgrid[0:H * s, 0:W * s]; t = np.clip(gx / (W * s) * .55 + (1 - gy / (H * s)) * .45, 0, 1)[..., None]
    A, B = np.array((16, 50, 98), 'f4'), np.array((46, 130, 172), 'f4'); im = Image.fromarray(np.clip(A * (1 - t) + B * t, 0, 255).astype('u1')); d = ImageDraw.Draw(im)
    R = lambda x0, y0, x1, y1, c, r=0: d.rounded_rectangle((x0 * s, y0 * s, x1 * s, y1 * s), r * s, fill=c)
    def T(x, y, t_, n, c, b=True, ancla='lm'): d.text((x * s, y * s), t_, font=fuente(n * s, b), fill=c, anchor=ancla)
    # íconos: carpeta, hoja, carpeta, papelera
    for y in (6, 52):
        R(6, y + 2, 15, y + 7, (214, 160, 44), 1.5); R(6, y + 5, 24, y + 18, (246, 196, 66), 2)
    R(8, 28, 22, 46, (244, 246, 248), 1.5)
    for k in range(3): R(11, 33 + 4 * k, 19, 34.6 + 4 * k, (90, 108, 140))
    R(9, 76, 21, 90, (206, 216, 228), 2); R(7, 74, 23, 77, (232, 238, 244), 1)
    # ventana
    R(36, 8, 196, 98, (8, 26, 54), 3); R(33, 5, 193, 95, (250, 251, 252), 3)
    R(33, 5, 193, 20, (28, 66, 118), 3); R(33, 14, 193, 20, (28, 66, 118))
    T(38, 12.8, 'Pedidos', 11, (255, 255, 255))
    for x, c in ((186, (232, 96, 84)), (177, (240, 196, 70))): d.ellipse(((x - 3) * s, 9.5 * s, (x + 3) * s, 15.5 * s), fill=c)
    filas = (('Resmas', '100.800'), ('Lapiceras', '42.000'), ('Carpetas', '74.000'), ('Cinta', '35.280'))
    for i, (a_, b_) in enumerate(filas):
        y = 21 + i * 14
        if i % 2: R(34, y, 192, y + 14, (214, 226, 242))
        T(38, y + 7, a_, 10.5, (14, 22, 38)); T(189, y + 7, b_, 10.5, (14, 22, 38), ancla='rm')
    R(33, 79, 193, 95, (24, 112, 82), 3); R(33, 79, 193, 87, (24, 112, 82))
    T(38, 87, 'Total', 11, (255, 255, 255)); T(189, 87, '$ 252.080', 11, (255, 255, 255), ancla='rm')
    # barra de tareas
    R(0, 99, W, H, (12, 20, 34)); R(2, 100.5, 36, 111, (38, 152, 104), 2); T(19, 105.8, 'Inicio', 9, (255, 255, 255), ancla='mm')
    R(40, 100.5, 74, 111, (62, 96, 146), 2); R(77, 100.5, 108, 111, (34, 50, 76), 2)
    T(197, 105.8, '14:32', 10, (255, 255, 255), ancla='rm')
    return im.resize((W * 3, H * 3), Image.LANCZOS)

KW = .440                      # ancho del teclado

def trasera_img(W_=.420, H_=.212):
    """tapa trasera: rejilla, placa VESA con tornillos, etiqueta y bahía de conectores (dibujados, sin geometría)"""
    s = 2; k = 620 * s; W, H = int(W_ * k), int(H_ * k); im = Image.new('RGB', (W, H), (52, 54, 59)); d = ImageDraw.Draw(im)
    def R(x, z, w, h, c, r=.002, o=None): d.rounded_rectangle(((x - w / 2 + W_ / 2) * k, (H_ / 2 - z - h / 2) * k, (x + w / 2 + W_ / 2) * k, (H_ / 2 - z + h / 2) * k), r * k, fill=c, outline=o, width=3 * s)
    for i in range(3):                                    # rejilla de ventilación
        z = .088 - i * .012; R(0, z - .0022, .250, .0055, (128, 133, 142)); R(0, z, .250, .0055, (10, 11, 13))
    R(0, -.012, .112, .112, (64, 67, 73), .008, (100, 104, 112))
    for x in (-.040, .040):
        for z in (-.052, .028): R(x, z, .011, .011, (170, 174, 180), .0055); R(x, z, .007, .0022, (50, 52, 56), .0008)
    R(.130, -.030, .090, .055, (226, 227, 222), .003)     # etiqueta (se lee desde atrás)
    T = lambda x, z, t_, n: d.text(((x + W_ / 2) * k, (H_ / 2 - z) * k), t_, font=fuente(n * k), fill=(24, 26, 32), anchor='mm')
    T(.130, -.014, 'FV-27', .017)
    x = .095
    for i in range(17): a = (.0012, .0026, .0018)[(i * 7) % 3]; R(x + a / 2, -.040, a, .022, (20, 20, 24), 0); x += a + .0022
    R(-.125, -.067, .130, .036, (26, 28, 31), .004)        # conectores
    for x in (-.168, -.138, -.108): R(x, -.067, .020, .010, (150, 154, 162), .002); R(x, -.067, .014, .0045, (20, 22, 26), .001)
    R(-.078, -.067, .016, .016, (8, 8, 10), .008)
    return im.resize((W // s, H // s), Image.LANCZOS)

def teclado_img(prof):
    """tapa del teclado dibujada: 104 teclas (22,5 U) con relieve pintado, leyendas y luces"""
    W = 220.; H = W * prof / KW; s = 8; pm = W / KW; im = Image.new('RGB', (int(W * s), int(H * s)), (34, 36, 40)); d = ImageDraw.Draw(im)
    u = U * pm; uy = (prof - .0165) / 6.5 * pm; x0 = (W - 22.5 * u) / 2; y0 = .0045 * pm
    def R(a, b, c, e, col, r=.0): d.rounded_rectangle((a * s, b * s, c * s, e * s), r * s, fill=col)
    def tecla(x, y, w, h, t='', osc=False):
        a, b, c, e = x0 + x * u + .55, y0 + y * uy + .55, x0 + (x + w) * u - .55, y0 + (y + h) * uy - .55
        R(a, b, c, e, (128, 129, 130) if not osc else (96, 99, 104), 1.4)
        R(a + .35, b + .1, c - .35, e - 1.3, (228, 227, 222) if not osc else (170, 173, 178), 1.2)
        if t: d.text(((a + c) / 2 * s, (b + e - 1.3) / 2 * s), t, font=fuente((7.6 if len(t) == 1 else 5.6) * s), fill=(24, 26, 32), anchor='mm')
    def fila(y, x, lista):
        for it in lista:
            t, w, o = (it + (1, False))[:3] if isinstance(it, tuple) else (it, 1, False)
            if t is not None: tecla(x, y, w, 1, t, o)
            x += w
    fila(0, 0, [('', 1, True)]); [fila(0, x, [('', 1, True)]) for x in (2, 3, 4, 5, 6.5, 7.5, 8.5, 9.5, 11, 12, 13, 14, 15.25, 16.25, 17.25)]
    fila(1.5, 0, [('', 1, True)] + list('1234567890') + ["'", '¿', ('←', 2, True)]); fila(1.5, 15.25, [('', 1, True)] * 3); fila(1.5, 18.5, ['', '/', '*', '-'])
    fila(2.5, 0, [('', 1.5, True)] + list('QWERTYUIOP') + ['´', '+', ('', 1.5, True)]); fila(2.5, 15.25, [('', 1, True)] * 3); fila(2.5, 18.5, list('789'))
    fila(3.5, 0, [('', 1.75, True)] + list('ASDFGHJKLÑ') + ['{', ('↵', 2.25, True)]); fila(3.5, 18.5, list('456'))
    fila(4.5, 0, [('⇧', 2.25, True)] + list('ZXCVBNM') + [',', '.', '-', ('⇧', 2.75, True)]); fila(4.5, 16.25, [('↑', 1, True)]); fila(4.5, 18.5, list('123'))
    fila(5.5, 0, [('', 1.25, True)] * 3 + [('', 6.25)] + [('', 1.25, True)] * 4); fila(5.5, 15.25, [('←', 1, True), ('↓', 1, True), ('→', 1, True)]); fila(5.5, 18.5, [('0', 2), '.'])
    tecla(21.5, 2.5, 1, 2, '+', True); tecla(21.5, 4.5, 1, 2, '↵', True)
    for i in range(3): R(x0 + (19 + 1.2 * i) * u, y0 + .3 * uy, x0 + (19 + 1.2 * i) * u + 4, y0 + .3 * uy + 2.2, (110, 240, 150), 1)
    return im.resize((int(W * 3), int(H * 3)), Image.LANCZOS)

def modelo(K):
    # sin relieves horneados de alta a baja: los detalles van dibujados y así nada se estampa sobre la pieza vecina
    negro = K.plastico(0x202226, brillo=.38, textura=.7)
    negro_mate = K.plastico(0x34363b, brillo=.5, textura=1)
    gris_pie = K.pintura(0x4a4d52, brillo=.4, desgaste=.12)
    cuerpo_t = K.plastico(0x34363a, brillo=.45, textura=.9)
    goma = K.goma(0x1b1b1d)
    def f_raton(N):   # plástico con la junta de los botones pintada (coordenadas del modelo)
        o = N.xyz(N.pos()); yj = MY - .055 + .52 * .110
        ax = N.mat('ABSOLUTE', N.mat('SUBTRACT', o[0], MX)); dy = N.mat('ABSOLUTE', N.mat('SUBTRACT', o[1], yj))
        largo = N.mat('MULTIPLY', N.mat('LESS_THAN', ax, .0016), N.mat('GREATER_THAN', o[1], yj)); transv = N.mat('LESS_THAN', dy, .0018)
        junta = N.mat('MAXIMUM', largo, transv); adel = N.mat('GREATER_THAN', o[1], yj)
        base = N.mezcla(adel, lin(0x2c2e33), lin(0x3f434a)); return dict(color=N.mezcla(junta, base, lin(0x656b73)), rug=.36)
    raton = K.material('raton', f_raton)
    tapete = K.tela(0x2d4b7c, trama=420, arrugas=.15)

    # ================= MONITOR =================
    W, H, ES = .600, .360, .0100
    marco = rrect(W, H, .007, 3); ap = rrect(.584, .328, .0025, 3, 0, .008)
    K.extruir(marco, ES, Pm(0, 0, 0), negro, eje='Y', huecos=[ap], r=0, rot=(TH, 0, 0), nombre='marco', uv=.5)
    # carcasa trasera: sale del marco y se afina hacia una joroba central
    def anillo(w, h, r, y, dz=0): return [(x, y, z + dz) for x, z in rrect(w, h, r, 3)]
    cas = K.loft([anillo(W - .002, H - .002, .007, ES - .001), anillo(.480, .262, .045, .0345, .008), anillo(.420, .212, .050, .0455, .010)],
                 negro_mate, en=Pm(0, 0, 0), rot=(TH, 0, 0), nombre='carcasa', suave=60, uv=.3, tapas=False); fix(cas)
    tp = anillo(.420, .212, .050, .0455, .010); qt = [(.5 - x / .420, (z - .010) / .212 + .5) for x, y, z in tp]
    K.pieza([Pm(*v) for v in tp], [tuple(range(len(tp)))[::-1]], K.lamina(trasera_img(), rug=.55), nombre='tapa_trasera', uvs=[[(u_ * .420, v_ * .212) for u_, v_ in qt[::-1]]], cartel=[qt[::-1]], uv=.8)
    # pantalla: lámina encendida apenas hundida en el marco
    K.cartel(escritorio_img(), .584, .328, Pm(0, ES - .0016, .008), (TH, 0, 0), rug=.2, luz=.8, uv=1.75, nombre='pantalla')
    # led de encendido en el mentón
    K.pieza([Pm(.268 + dx, -.0006, -.170 + dz) for dx, dz in ((-.004, -.0018), (.004, -.0018), (.004, .0018), (-.004, .0018))], [(0, 1, 2, 3)], K.luz(0x7dffb0, .9), nombre='led', detalle=1, uv=.6)
    # bisagra y cuello
    K.cil(.0125, .066, (CX - .033, Pm(0, .0505, -.045)[1], Pm(0, .0505, -.045)[2]), gris_pie, eje='X', seg=8, b=0, nombre='bisagra', uv=.5)
    yn = Pm(0, .0505, -.045)[1]
    cuello = [(yn - .017, .012), (yn + .014, .012), (yn + .0125, .16), (yn + .0065, .190), (yn - .006, .192), (yn - .016, .150)]
    K.extruir(cuello, .066, (CX - .033, 0, 0), gris_pie, eje='X', r=.002, n=1, nombre='cuello', uv=.5)
    # base: placa plana de bordes biselados + zócalo del cuello + tiras de apoyo
    by = .1465
    def aro_b(w, d, r, z): return [(x, y, z) for x, y in rrect(w, d, r, 3, CX, by)]
    K.loft([aro_b(.226, .151, .030, 0), aro_b(.230, .155, .032, .0035), aro_b(.223, .148, .029, .0120)], gris_pie, tapas=False, nombre='base', suave=60, uv=.45); tb = aro_b(.223, .148, .029, .0120); K.pieza(tb, [tuple(range(len(tb)))], gris_pie, nombre='base_tapa', uv=.45)
    # cables: del teclado y del mouse hacia atrás del monitor
    cab1 = curvar([(KX, KY1 - .001, .0125), (KX, KY1 + .020, .0022), (CX - .130, -.020, .0021), (CX - .130, .190, .0021), (CX - .090, .2125, .0021)], .07, 3)
    K.cano(cab1, .0018, goma, seg=4, nombre='cable_teclado', uv=.3, detalle=1)
    cab2 = curvar([(MX, MY + .055, .0125), (MX, MY + .075, .0050), (MX - .020, .010, .0021), (MX - .130, .130, .0021), (MX - .190, .2125, .0021)], .07, 3)
    K.cano(cab2, .0018, goma, seg=4, nombre='cable_mouse', uv=.3, detalle=1)

    px, py, pz_ = Pm(-.078, .0455, -.057)
    cab3 = curvar([(px, py - .001, pz_), (px, py + .012, pz_ - .004), (px - .004, py + .020, .0025), (px - .006, .2125, .0025)], .03, 3)
    K.cano(cab3, .0024, goma, seg=4, nombre='cable_corriente', uv=.3, detalle=1)

    # ================= TECLADO =================
    # cuerpo en cuña sin fondo: faldón + chaflán, y la tapa (dibujada) cierra arriba
    cy_ = (KY0 + KY1) / 2; lg = KY1 - KY0
    def zt(y, baja=0): return KZ0 + (KZ1 - KZ0) * (y - KY0) / lg - baja
    def aro_t(ins, z_de): return [(x, y, z_de(y)) for x, y in rrect(KW - 2 * ins, lg - 2 * ins, .008 - ins, 2, KX, cy_)]
    cuerpo = K.loft([aro_t(.0012, lambda y: 0), aro_t(0, lambda y: zt(y, .0030)), aro_t(.0028, zt)], cuerpo_t, tapas=False, nombre='cuerpo_teclado', suave=45, uv=.55); fix(cuerpo)
    tapa = aro_t(.0028, zt); prof = hypot(lg - .0056, (KZ1 - KZ0) * (lg - .0056) / lg)
    q = [((x - KX) / (KW - .0056) + .5, (y - cy_) / (lg - .0056) + .5) for x, y, z in tapa]
    mt = K.lamina(teclado_img(prof), rug=.55)
    K.pieza(tapa, [tuple(range(len(tapa)))], mt, nombre='teclas', uvs=[[(u_ * KW, v_ * prof * 1.3) for u_, v_ in q]], cartel=[q], uv=2.0)

    # ================= ALFOMBRILLA Y MOUSE =================
    pad = lambda ins, z: [(x, y, z) for x, y in rrect(.220 - 2 * ins, .190 - 2 * ins, .016 - ins, 3, MX, MY)]
    al = K.loft([pad(0, 0), pad(0, .0022), pad(.0012, .0030)], tapete, tapas=False, nombre='alfombrilla', suave=50, uv=.4); fix(al)
    top = pad(.0012, .0030); K.pieza(top, [tuple(range(len(top)))], tapete, nombre='alfombrilla_tapa', uv=.4)
    ZC = .0030 + .0006   # el mouse apoya en cuatro patines de 0,6 mm
    # mouse: piel por secciones (de atrás hacia adelante), techo abovedado y fondo plano
    L_, W_ = .110, .062; ts = [0, .04, .14, .30, .48, .68, .84, .95, 1.0]
    def sec(t, a):
        u = 2 * t - 1; plan = max(.12, (1 - abs(u) ** 2.3) ** (1 / 2.3)); ala = 1 - .13 * t
        w = W_ / 2 * plan * ala; hh = (.0305 * (1 - .50 * max(0, (t - .30) / .70) ** 1.25)) * max(.34, plan ** .55)
        c, s = cos(a), sin(a); x = w * math.copysign(abs(c) ** .84, c); sp = math.copysign(abs(s) ** .78, s)
        z = .0036 + (hh * sp if s > 0 else .0036 * sp); return (x, -L_ / 2 + t * L_, z)
    ang_mouse = [2 * pi * i / 16 for i in range(16)]
    ms = K.loft([[sec(t, a) for a in ang_mouse] for t in ts], raton, en=(MX, MY, ZC), nombre='mouse', suave=80, uv=1.8); fix(ms)
    zt_ = sec(.62, pi / 2)[2]
    K.cil(.0052, .0050, (MX - .0025, MY - L_ / 2 + .62 * L_, ZC + zt_ - .0015), K.plastico(0x9a9ea5, brillo=.5), eje='X', seg=8, b=0, nombre='rueda', detalle=0, uv=1.2)

    K.vista('pantalla', (-.10, -.62, .30), (-.10, 0, .24), 34)
    K.vista('teclado', (-.05, -.42, .24), (-.08, -.15, .015), 36)
    K.vista('mouse', (.36, -.30, .12), (.29, -.105, .016), 32)
    K.vista('trasera', (-.45, .70, .30), (-.10, .16, .18), 40)
