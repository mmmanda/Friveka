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

def escritorio_img(W=640, H=360):
    """escritorio simple (sin marcas): fondo azul, íconos, una ventana con planilla y barra de tareas"""
    s = 2; im = Image.new('RGB', (W * s, H * s)); d = ImageDraw.Draw(im)
    f = lambda n, b=False: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf' % ('-Bold' if b else ''), int(n * s))
    A, B = np.array((18, 56, 104), 'f4'), np.array((46, 128, 168), 'f4')
    gy, gx = np.mgrid[0:H * s, 0:W * s]; t = np.clip((gx / (W * s) * .55 + (1 - gy / (H * s)) * .45), 0, 1)[..., None]
    base = (A * (1 - t) + B * t)
    cx, cy = W * s * .78, H * s * .30; r = np.sqrt(((gx - cx) / (W * s * .6)) ** 2 + ((gy - cy) / (H * s * .8)) ** 2)
    base = base + np.clip(1 - r, 0, 1)[..., None] ** 2 * np.array((50, 70, 60), 'f4')
    im = Image.fromarray(np.clip(base, 0, 255).astype('u1')); d = ImageDraw.Draw(im)
    # íconos de la izquierda
    def icono(x, y, tipo, nombre):
        x, y = x * s, y * s
        if tipo == 'carpeta':
            d.rounded_rectangle((x + 2 * s, y + 6 * s, x + 28 * s, y + 28 * s), 3 * s, fill=(238, 190, 70)); d.rounded_rectangle((x + 2 * s, y + 3 * s, x + 14 * s, y + 10 * s), 2 * s, fill=(214, 164, 52)); d.rectangle((x + 2 * s, y + 10 * s, x + 28 * s, y + 13 * s), fill=(252, 214, 110))
        elif tipo == 'hoja':
            d.polygon([(x + 6 * s, y + 2 * s), (x + 20 * s, y + 2 * s), (x + 26 * s, y + 8 * s), (x + 26 * s, y + 30 * s), (x + 6 * s, y + 30 * s)], fill=(244, 246, 248)); d.polygon([(x + 20 * s, y + 2 * s), (x + 20 * s, y + 8 * s), (x + 26 * s, y + 8 * s)], fill=(200, 206, 212))
            for k in range(4): d.line((x + 10 * s, y + (13 + 4 * k) * s, x + 22 * s, y + (13 + 4 * k) * s), fill=(120, 130, 150), width=s)
        else:
            d.polygon([(x + 6 * s, y + 9 * s), (x + 26 * s, y + 9 * s), (x + 24 * s, y + 30 * s), (x + 8 * s, y + 30 * s)], fill=(190, 200, 210)); d.rectangle((x + 4 * s, y + 6 * s, x + 28 * s, y + 9 * s), fill=(220, 228, 236)); d.rectangle((x + 12 * s, y + 3 * s, x + 20 * s, y + 6 * s), fill=(220, 228, 236))
            for k in (12, 16, 20): d.line((x + k * s, y + 13 * s, x + (k - 1 + (k > 16) * 2) * s, y + 27 * s), fill=(130, 142, 156), width=s)
        w = d.textlength(nombre, font=f(10)); d.text((x + 15 * s - w / 2, y + 34 * s), nombre, font=f(10), fill=(255, 255, 255))
    icono(14, 14, 'carpeta', 'Facturas'); icono(14, 70, 'hoja', 'Pedidos'); icono(14, 126, 'carpeta', 'Clientes'); icono(14, 182, 'papelera', 'Papelera')
    # ventana
    x0, y0, x1, y1 = 112 * s, 30 * s, 596 * s, 296 * s
    d.rounded_rectangle((x0 + 4 * s, y0 + 5 * s, x1 + 4 * s, y1 + 5 * s), 7 * s, fill=(10, 30, 60))
    d.rounded_rectangle((x0, y0, x1, y1), 6 * s, fill=(246, 247, 249)); d.rounded_rectangle((x0, y0, x1, y0 + 24 * s), 6 * s, fill=(36, 76, 128)); d.rectangle((x0, y0 + 14 * s, x1, y0 + 24 * s), fill=(36, 76, 128))
    d.text((x0 + 12 * s, y0 + 5 * s), 'Pedidos de diciembre', font=f(12, True), fill=(255, 255, 255))
    for k, col in enumerate(((120, 200, 120), (240, 200, 80), (232, 100, 90))): d.ellipse((x1 - (18 + 16 * k) * s, y0 + 6 * s, x1 - (8 + 16 * k) * s, y0 + 16 * s), fill=col)
    d.rectangle((x0, y0 + 24 * s, x1, y0 + 46 * s), fill=(226, 230, 236))
    for k, t_ in enumerate(('Archivo', 'Editar', 'Ver', 'Datos', 'Ayuda')): d.text((x0 + (12 + 62 * k) * s, y0 + 29 * s), t_, font=f(11), fill=(40, 48, 60))
    cols = [x0 + 12 * s, x0 + 150 * s, x0 + 262 * s, x0 + 350 * s]; filas = [('Producto', 'Cant.', 'Precio', 'Total'), ('Resma A4', '24', '4.200', '100.800'), ('Lapicera azul', '120', '350', '42.000'), ('Carpeta 3 anillos', '40', '1.850', '74.000'), ('Cinta de embalar', '36', '980', '35.280'), ('Tinta negra', '12', '6.500', '78.000'), ('Abrochadora', '8', '3.400', '27.200')]
    ty = y0 + 54 * s
    for i, fila in enumerate(filas):
        yy = ty + i * 19 * s
        d.rectangle((x0 + 8 * s, yy, x0 + 458 * s, yy + 19 * s), fill=(206, 220, 238) if i == 0 else (255, 255, 255) if i % 2 else (238, 242, 248))
        for j, t_ in enumerate(fila):
            fo = f(11, i == 0)
            if j == 0: d.text((cols[j], yy + 4 * s), t_, font=fo, fill=(30, 36, 48))
            else: w = d.textlength(t_, font=fo); d.text((cols[j] + 62 * s - w, yy + 4 * s), t_, font=fo, fill=(30, 36, 48))
    for j in (150, 262, 350): d.line((x0 + (j - 6) * s, ty, x0 + (j - 6) * s, ty + 7 * 19 * s), fill=(200, 208, 220), width=s)
    d.rectangle((x0 + 8 * s, ty + 7 * 19 * s + 6 * s, x0 + 458 * s, ty + 7 * 19 * s + 26 * s), fill=(36, 76, 128)); d.text((x0 + 12 * s, ty + 7 * 19 * s + 11 * s), 'Total del pedido', font=f(11, True), fill=(255, 255, 255)); w = d.textlength('$ 357.280', font=f(11, True)); d.text((x0 + 450 * s - w, ty + 7 * 19 * s + 11 * s), '$ 357.280', font=f(11, True), fill=(255, 255, 255))
    # barra de tareas
    d.rectangle((0, (H - 26) * s, W * s, H * s), fill=(14, 24, 40)); d.line((0, (H - 26) * s, W * s, (H - 26) * s), fill=(70, 100, 140), width=s)
    d.rounded_rectangle((6 * s, (H - 22) * s, 70 * s, (H - 4) * s), 4 * s, fill=(46, 150, 110)); d.text((15 * s, (H - 20) * s), 'Inicio', font=f(12, True), fill=(255, 255, 255))
    d.rounded_rectangle((80 * s, (H - 22) * s, 220 * s, (H - 4) * s), 4 * s, fill=(54, 84, 128)); d.text((90 * s, (H - 20) * s), 'Pedidos de dic.', font=f(11), fill=(255, 255, 255))
    d.rounded_rectangle((226 * s, (H - 22) * s, 330 * s, (H - 4) * s), 4 * s, fill=(30, 44, 68)); d.text((236 * s, (H - 20) * s), 'Facturas', font=f(11), fill=(200, 210, 224))
    d.text((W * s - 78 * s, (H - 21) * s), '14:32', font=f(13, True), fill=(255, 255, 255)); d.ellipse((W * s - 104 * s, (H - 17) * s, W * s - 94 * s, (H - 7) * s), fill=(110, 200, 130))
    return im.resize((W, H), Image.LANCZOS)

def modelo(K):
    K.jaula = .0046   # los relieves horneados miden como máximo 4,2 mm; así el mouse no mancha la alfombrilla
    negro = K.plastico(0x202226, brillo=.38, textura=.7)
    negro_mate = K.plastico(0x34363b, brillo=.5, textura=1)
    gris_pie = K.pintura(0x4a4d52, brillo=.4, desgaste=.5)
    tecla = K.plastico(0xd7d6d1, brillo=.5, textura=.8)
    tecla2 = K.plastico(0xa7a9ac, brillo=.5, textura=.8)
    cuerpo_t = K.plastico(0x34363a, brillo=.45, textura=.9)
    goma = K.goma(0x1b1b1d)
    raton = K.plastico(0x2c2e33, brillo=.4, textura=.7)
    tapete = K.tela(0x2d4b7c, trama=420, arrugas=.15)

    # ================= MONITOR =================
    W, H, ES = .600, .360, .0100
    marco = rrect(W, H, .007, 4); ap = rrect(.584, .328, .0025, 3, 0, .008)
    K.extruir(marco, ES, Pm(0, 0, 0), negro, eje='Y', huecos=[ap], r=0, rot=(TH, 0, 0), nombre='marco', uv=.5)
    # carcasa trasera: sale del marco y se afina hacia una joroba central
    def anillo(w, h, r, y, dz=0): return [(x, y, z + dz) for x, z in rrect(w, h, r, 4)]
    cas = K.loft([anillo(W - .002, H - .002, .007, ES - .001), anillo(.480, .262, .045, .0345, .008), anillo(.420, .212, .050, .0455, .010)],
                 negro_mate, en=Pm(0, 0, 0), rot=(TH, 0, 0), nombre='carcasa', suave=60, uv=.3); fix(cas)
    # pantalla: lámina encendida apenas hundida en el marco
    K.cartel(escritorio_img(), .584, .328, Pm(0, ES - .0016, .008), (TH, 0, 0), rug=.2, luz=.8, uv=1.35, nombre='pantalla')
    # botonera y led en el mentón (solo relieve)
    for i, x in enumerate((.215, .235, .255, .275)):
        K.solo_relieve(K.caja((.011, .0022, .0046), Pm(x, -.0003, -.1695), gris_pie, r=.0012, n=1, rot=(TH, 0, 0), nombre='boton'))
    K.solo_relieve(K.cil(.0016, .0014, Pm(.292, -.0003, -.1695), K.luz(0x7dffb0, .9), eje='Y', rot=(TH - 90, 0, 0), nombre='led', seg=10))
    # trasera: ranuras de ventilación, zona VESA y conectores
    for i in range(7):
        K.solo_relieve(K.caja((.150, .0025, .0022), Pm(0, .0475, .088 - i * .0072), negro, r=.0009, n=1, rot=(TH, 0, 0), nombre='rejilla'))
    K.solo_relieve(K.caja((.100, .0016, .100), Pm(0, .0463, -.012), gris_pie, r=.002, n=1, rot=(TH, 0, 0), nombre='vesa'))
    for i, x in enumerate((-.08, -.035, .01)):
        K.solo_relieve(K.caja((.017, .0022, .008), Pm(x - .135, .0340, -.1025), negro, r=.0008, n=1, rot=(TH, 0, 0), nombre='conector'))
    # bisagra y cuello
    K.cil(.0125, .066, (CX - .033, Pm(0, .0505, -.045)[1], Pm(0, .0505, -.045)[2]), gris_pie, eje='X', seg=8, b=0, nombre='bisagra', uv=.5)
    yn = Pm(0, .0505, -.045)[1]
    cuello = [(yn - .017, .012), (yn + .014, .012), (yn + .0125, .16), (yn + .0065, .190), (yn - .006, .192), (yn - .016, .150)]
    K.extruir(cuello, .066, (CX - .033, 0, 0), gris_pie, eje='X', r=.002, n=1, nombre='cuello', uv=.5)
    # base: placa plana de bordes biselados + zócalo del cuello + tiras de apoyo
    by = .1465
    def aro_b(w, d, r, z): return [(x, y, z) for x, y in rrect(w, d, r, 4, CX, by)]
    K.loft([aro_b(.226, .151, .030, 0), aro_b(.230, .155, .032, .0035), aro_b(.223, .148, .029, .0120)], gris_pie, nombre='base', suave=60, uv=.6)
    # cables: del teclado y del mouse hacia atrás del monitor
    cab1 = curvar([(KX, KY1 + .0005, .0125), (KX, KY1 + .020, .0022), (CX - .130, -.020, .0021), (CX - .130, .190, .0021), (CX - .090, .2125, .0021)], .07, 3)
    K.cano(cab1, .0018, goma, seg=4, nombre='cable_teclado', uv=.3, detalle=1)
    cab2 = curvar([(MX, MY + .055, .0125), (MX, MY + .075, .0050), (MX - .020, .010, .0021), (MX - .130, .130, .0021), (MX - .190, .2125, .0021)], .07, 3)
    K.cano(cab2, .0018, goma, seg=4, nombre='cable_mouse', uv=.3, detalle=1)

    # ================= TECLADO =================
    lg = KY1 - KY0; ang = atan2(KZ1 - KZ0, lg)
    K.extruir([(KY0, 0), (KY1, 0), (KY1, KZ1), (KY0 + .003, KZ0 + .0002), (KY0, KZ0 - .002)], .440, (KX - .220, 0, 0), cuerpo_t, eje='X', r=.003, n=1, nombre='cuerpo_teclado', uv=1.8)
    # teclas (solo relieve, una malla por color): disposición completa 104 teclas, 22,5 U de ancho
    A = [(0, 0, 1, 1)] + [(x, 0, 1, 1) for x in (2, 3, 4, 5, 6.5, 7.5, 8.5, 9.5, 11, 12, 13, 14, 15.25, 16.25, 17.25)]
    A += [(x, 1.5, 1, 1) for x in range(13)] + [(13, 1.5, 2, 1)] + [(15.25 + i, 1.5, 1, 1) for i in range(3)] + [(18.5 + i, 1.5, 1, 1) for i in range(4)]
    A += [(0, 2.5, 1.5, 1)] + [(1.5 + i, 2.5, 1, 1) for i in range(12)] + [(13.5, 2.5, 1.5, 1)] + [(15.25 + i, 2.5, 1, 1) for i in range(3)] + [(18.5 + i, 2.5, 1, 1) for i in range(3)] + [(21.5, 2.5, 1, 2)]
    A += [(0, 3.5, 1.75, 1)] + [(1.75 + i, 3.5, 1, 1) for i in range(11)] + [(12.75, 3.5, 2.25, 1)] + [(18.5 + i, 3.5, 1, 1) for i in range(3)]
    A += [(0, 4.5, 2.25, 1)] + [(2.25 + i, 4.5, 1, 1) for i in range(10)] + [(12.25, 4.5, 2.75, 1), (16.25, 4.5, 1, 1)] + [(18.5 + i, 4.5, 1, 1) for i in range(3)] + [(21.5, 4.5, 1, 2)]
    A += [(0, 5.5, 1.25, 1), (1.25, 5.5, 1.25, 1), (2.5, 5.5, 1.25, 1), (3.75, 5.5, 6.25, 1), (10, 5.5, 1.25, 1), (11.25, 5.5, 1.25, 1), (12.5, 5.5, 1.25, 1), (13.75, 5.5, 1.25, 1)] + [(15.25 + i, 5.5, 1, 1) for i in range(3)] + [(18.5, 5.5, 2, 1), (20.5, 5.5, 1, 1)]
    oscuras = {(0, 0), (0, 1.5), (13, 1.5), (0, 2.5), (13.5, 2.5), (0, 3.5), (12.75, 3.5), (0, 4.5), (12.25, 4.5), (0, 5.5), (1.25, 5.5), (2.5, 5.5), (10, 5.5), (11.25, 5.5), (12.5, 5.5), (13.75, 5.5), (21.5, 2.5), (21.5, 4.5)}
    oscuras |= {(x, 0) for x in (2, 3, 4, 5, 6.5, 7.5, 8.5, 9.5, 11, 12, 13, 14, 15.25, 16.25, 17.25)} | {(x, 1.5) for x in (15.25, 16.25, 17.25)} | {(x, 2.5) for x in (15.25, 16.25, 17.25)}
    ancho_total = 22.5 * U; margen_f = .0075; sup = lg / cos(ang)
    def malla_teclas(lista):
        V, F = [], []
        for x, y, w, h in lista:
            xa = -ancho_total / 2 + x * U + .0008; xb = xa + w * U - .0016; ya = sup - margen_f - (y + h) * U + .0008 - .0016 * 0; yb = ya + h * U - .0016
            # cara de apoyo, hombro y cima (tapa algo más chica y levemente adelantada)
            def aro(i, z, ins, dy=0): return [(xa + ins, ya + ins + dy, z), (xb - ins, ya + ins + dy, z), (xb - ins, yb - ins + dy, z), (xa + ins, yb - ins + dy, z)]
            r0, r1, r2 = aro(0, -.0012, 0), aro(1, .0027, .0009), aro(2, .0042, .0034, -.0003); b = len(V); V += r0 + r1 + r2
            for k in range(2):
                for q in range(4): F.append((b + 4 * k + q, b + 4 * k + (q + 1) % 4, b + 4 * (k + 1) + (q + 1) % 4, b + 4 * (k + 1) + q))
            F.append((b + 8, b + 11, b + 10, b + 9))
        return V, F
    ls = [t for t in A if (t[0], t[1]) not in oscuras]; lo = [t for t in A if (t[0], t[1]) in oscuras]
    for lst, m_ in ((ls, tecla), (lo, tecla2)):
        V, F = malla_teclas(lst); o = K.pieza(V, F, m_, (KX, KY0, KZ0), (math.degrees(ang), 0, 0), nombre='teclas', suave=30, uv=1.3)
        K.solo_relieve(o); fix(o)
    for i, c in enumerate((0x7dffb0, 0x7dffb0, 0x7dffb0)):
        K.solo_relieve(K.caja((.0052, .0012, .0016), (KX + (18.5 + 1.5 * i) * U - ancho_total / 2 + .0095, KY1 - .0128 + 0 * i, KZ1 - .0019 + .0), K.luz(0x72f0a0, .9), r=0, rot=(math.degrees(ang), 0, 0), nombre='indicador'))
    # patitas del teclado (solo relieve, apenas se ven)
    # ================= ALFOMBRILLA Y MOUSE =================
    K.extruir(rrect(.220, .190, .016, 4), .0030, (MX, MY, 0), tapete, r=0, nombre='alfombrilla', uv=.35)
    ZC = .0030 + .0006   # el mouse apoya en cuatro patines de 0,6 mm
    # mouse: piel por secciones (de atrás hacia adelante), techo abovedado y fondo plano
    L_, W_ = .110, .062; ts = [0, .04, .13, .27, .42, .58, .74, .88, .965, 1.0]
    def sec(t, a):
        u = 2 * t - 1; plan = max(.12, (1 - abs(u) ** 2.3) ** (1 / 2.3)); ala = 1 - .13 * t
        w = W_ / 2 * plan * ala; hh = (.0305 * (1 - .50 * max(0, (t - .30) / .70) ** 1.25)) * max(.34, plan ** .55)
        c, s = cos(a), sin(a); x = w * math.copysign(abs(c) ** .84, c); sp = math.copysign(abs(s) ** .78, s)
        z = .0036 + (hh * sp if s > 0 else .0036 * sp); return (x, -L_ / 2 + t * L_, z)
    ang_mouse = [2 * pi * i / 12 for i in range(12)]
    ms = K.loft([[sec(t, a) for a in ang_mouse] for t in ts], raton, en=(MX, MY, ZC), nombre='mouse', suave=70, uv=1.0); fix(ms)
    # línea entre botones y de la tapa, rueda
    zt = lambda t: sec(t, pi / 2)[2]
    K.solo_relieve(K.cano([(0, -L_ / 2 + t * L_, zt(t) + .0001) for t in (.50, .6, .7, .8, .9, .97)], .00055, gris_pie, seg=4, tapas=False, en=(MX, MY, ZC), nombre='division'))
    arc = [sec(.50, radians(d_)) for d_ in range(14, 167, 19)]
    K.solo_relieve(K.cano([(p[0], p[1], p[2] + .0002) for p in arc], .00055, negro, seg=4, tapas=False, en=(MX, MY, ZC), nombre='tapa'))
    K.cil(.0040, .0064, (MX - .0032, MY - L_ / 2 + .60 * L_, ZC + zt(.60) - .0006), goma, eje='X', seg=8, b=0, nombre='rueda', detalle=0, uv=.4)

    K.vista('pantalla', (-.10, -.62, .30), (-.10, 0, .24), 34)
    K.vista('teclado', (-.05, -.42, .24), (-.08, -.15, .015), 36)
    K.vista('mouse', (.36, -.30, .12), (.29, -.105, .016), 32)
    K.vista('trasera', (-.45, .70, .30), (-.10, .16, .18), 40)
