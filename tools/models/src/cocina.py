# Cocina a gas de 4 hornallas, hermana de la heladera del departamento: esmalte blanco, plancha de acero,
# rejas de hierro fundido, quemadores, 5 perillas, horno con visor oscuro y manija arqueada de aluminio,
# cajón parrilla, salpicadero con la placa de la marca y una pava de aluminio sobre la hornalla de atrás.
from kit import *
from PIL import Image, ImageDraw, ImageFont, ImageFilter

QX, QY = .137, (-.128, .118)        # centros de las hornallas
ZT = .868                           # cara superior de la plancha
ZR = .902                           # cara superior de las rejas (a ras de la mesada de 0,90)

def fuente(n, p='Bold'): return ImageFont.truetype(f'/usr/share/fonts/truetype/dejavu/DejaVuSans{"-" + p if p else ""}.ttf', n)

def sin_cara(o, n):
    bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.dot(Vector(n)) > .99], context='FACES_ONLY')
    bm.to_mesh(o.data); bm.free()

def plancha():
    # acero cepillado con las cubetas embutidas bajo cada quemador (se leen aun de lejos)
    W, D = .572, .500; E = 1800; im = Image.new('RGB', (int(W * E), int(D * E)), (176, 180, 184)); d = ImageDraw.Draw(im)
    r = random.Random(3)
    for y in range(0, im.height, 2):
        v = r.randint(-7, 7); d.line([(0, y), (im.width, y)], fill=(176 + v, 180 + v, 184 + v))
    def P(x, y): return ((x + W / 2) * E, (D / 2 - (y - (-.006))) * E)
    for sx in (-1, 1):
        for y in QY:
            cx, cy = P(sx * QX, y)
            for rr, col in ((.100, (196, 199, 202)), (.094, (140, 143, 148)), (.084, (158, 161, 166)), (.062, (112, 114, 119)), (.054, (70, 72, 76))):
                q = rr * E; d.ellipse([cx - q, cy - q, cx + q, cy + q], fill=col)
    # sombra de las rejas (de lejos, cuando las rejas ya no se dibujan, es lo que las representa)
    s_ = Image.new('L', im.size, 0); g = ImageDraw.Draw(s_); w = int(.016 * E)
    for sx in (-1, 1):
        a, b = P(sx * .138 - .124, .226), P(sx * .138 + .124, -.246)
        g.rounded_rectangle([a, b], int(.030 * E), outline=215, width=int(w * 1.3))
        g.line([P(sx * .015, -.005), P(sx * .261, -.005)], fill=210, width=w)
        for y in QY:
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                g.line([P(sx * QX + dx * .022, y + dy * .022), P(sx * QX + dx * .122, y + dy * (.122 if dy * (y - .0) > 0 else .112))], fill=210, width=w)
    im.paste((34, 35, 39), (0, 0), s_.filter(ImageFilter.GaussianBlur(3)))
    return im.filter(ImageFilter.GaussianBlur(1.2))

XK = (-.222, -.122, -.022, .078, .222)   # cuatro hornallas y el horno
def tablero():
    W, H = .580, .118; E = 2000; im = Image.new('RGB', (int(W * E), int(H * E)), (190, 193, 197)); d = ImageDraw.Draw(im); r = random.Random(5)
    for y in range(0, im.height, 2):
        v = r.randint(-6, 6); d.line([(0, y), (im.width, y)], fill=(190 + v, 193 + v, 197 + v))
    tinta = (34, 37, 42); cy = int((H / 2) * E) - 8
    for k, x in enumerate(XK):
        cx = (x + W / 2) * E; R = .0285 * E
        q = .0243 * E; d.ellipse([cx - q, cy - q, cx + q, cy + q], fill=(226, 229, 233), outline=(96, 100, 106), width=3)   # aro cromado
        d.arc([cx - R, cy - R, cx + R, cy + R], 140, 400, fill=tinta, width=4)
        for a, rr in ((-90, 6), (0, 9), (90, 4)):   # apagado, máximo, mínimo
            px, py = cx + (R + 7) * cos(radians(a)), cy + (R + 7) * sin(radians(a))
            if a == -90: d.ellipse([px - 5, py - 5, px + 5, py + 5], fill=(196, 52, 40))
            else: d.polygon([(px - rr, py + rr), (px, py - rr - 3), (px + rr, py + rr)], fill=tinta)
        yb = im.height - 30
        if k < 4:                                    # qué hornalla maneja cada perilla
            fx, fy = [(0, 1), (0, 0), (1, 0), (1, 1)][k]
            for i in (0, 1):
                for j in (0, 1):
                    px, py = cx - 20 + i * 40, yb - 14 + j * 28
                    d.ellipse([px - 12, py - 12, px + 12, py + 12], fill=tinta if (i, j) == (fx, fy) else None, outline=tinta, width=4)
        else: d.text((cx, yb), 'HORNO', font=fuente(38), fill=tinta, anchor='mm')
    return im

def visor():
    W, H = 640, 400; im = Image.new('RGB', (W, H), (10, 10, 11)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([26, 26, W - 26, H - 26], 26, fill=(20, 23, 27))
    for y in range(40, H - 40):      # interior apenas visible detrás del vidrio tonalizado
        t = (y - 40) / (H - 80); c = int(20 + 16 * t); d.line([(40, y), (W - 40, y)], fill=(c, c + 2, c + 5))
    for y in (170, 278):
        d.line([(54, y), (W - 54, y)], fill=(92, 96, 102), width=5)
        for x in range(82, W - 70, 46): d.line([(x, y), (x + (x - W / 2) * .07, y + 20)], fill=(56, 60, 66), width=4)
        d.line([(46, y + 21), (W - 46, y + 21)], fill=(70, 74, 80), width=4)
    brillo = Image.new('L', (W, H), 0); b = ImageDraw.Draw(brillo)
    b.polygon([(80, H - 30), (250, 30), (340, 30), (170, H - 30)], fill=30); b.polygon([(200, H - 30), (370, 30), (395, 30), (225, H - 30)], fill=22)
    im.paste((190, 205, 220), (0, 0), brillo.filter(ImageFilter.GaussianBlur(2)))
    return im

def marca():
    im = Image.new('RGB', (384, 80), (112, 118, 128)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([7, 7, 376, 72], 12, fill=(202, 206, 211))
    d.text((192, 42), 'FUEGOSUR', font=fuente(52), fill=(34, 44, 62), anchor='mm')
    return im

def dorso():
    W, H = 440, 620; im = Image.new('RGB', (W, H), (176, 180, 184)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([16, 16, W - 16, H - 16], 20, outline=(132, 136, 142), width=5)
    for y in range(70, 190, 24):
        for x in (60, 240): d.rounded_rectangle([x, y, x + 140, y + 9], 4, fill=(48, 50, 54))
    d.rectangle([96, 290, 344, 420], fill=(236, 234, 224))
    d.text((220, 330), 'GAS NATURAL', font=fuente(30), fill=(30, 32, 36), anchor='mm')
    d.text((220, 382), 'NO OBSTRUIR', font=fuente(28), fill=(170, 40, 30), anchor='mm')
    d.ellipse([316, 500, 376, 560], fill=(176, 140, 62)); d.ellipse([332, 516, 360, 544], fill=(40, 34, 20))
    return im

def unero():
    # tirador embutido: labio de aluminio sobre la ranura en sombra
    im = Image.new('RGB', (432, 72), (233, 233, 229)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([8, 12, 424, 62], 25, fill=(150, 153, 158))
    d.rounded_rectangle([14, 26, 418, 58], 16, fill=(22, 24, 27))
    d.rounded_rectangle([14, 46, 418, 58], 6, fill=(62, 65, 70))
    d.rounded_rectangle([16, 14, 416, 27], 6, fill=(212, 215, 219))
    return im

def modelo(K):
    blanco = K.material('esmalte', lambda N: dict(color=N.mezcla(N.mat('MULTIPLY', N.borde(.004), .25), lin(0xeeede9), (1, 1, 1)), rug=.27))
    gris = K.plastico(0x9ea3a9, brillo=.45)
    negro = K.plastico(0x2a2c30, brillo=.45)
    alu = K.metal('aluminio', eje='Z', brillo=.3)
    asombra = K.liso(0x6b6f75, .5)
    acero = K.liso(0xb6babe, .32, metal=.55)
    hierro = K.material('fundido', lambda N: dict(color=N.mezcla(N.mat('MULTIPLY', N.borde(.003), .5), lin(0x222326), lin(0x6a6d72)), rug=.5, metal=.25, relieve=N.ruido(180, 2), prof=.0005))
    K.fuerza_ao = .7; K.ao = .09

    # ---------- cuerpo ----------
    K.caja((.596, .542, .788), (0, .027, .058), blanco, r=.012, n=1, base=True, nombre='gabinete', uv=.34, suave=50)
    K.cartel(dorso(), .46, .65, (0, .2995, .45), rot=(0, 0, 180), nombre='dorso', detalle=1, uv=.6, rug=.55)
    # bastidor de apoyo: dos patines con sus patas en una sola pieza por lado (así las patas no se pierden de lejos)
    perfil = [(-.240, 0), (-.206, 0), (-.200, .046), (.228, .046), (.234, 0), (.268, 0), (.274, .060), (-.246, .060)]
    pata = K.extruir(perfil, .032, (-.281, 0, 0), negro, eje='X', r=0, nombre='patin', uv=.3, suave=30)
    sin_cara(pata, (0, 0, -1)); sin_cara(pata, (0, 0, 1)); K.espejo(pata)

    # ---------- cajón parrilla ----------
    K.extruir(rrect(.586, .136, .008, 1), .022, (0, -.268, .146), blanco, eje='Y', r=.004, n=1, nombre='cajon', uv=.5, suave=50)
    K.cartel(unero(), .216, .036, (0, -.2688, .186), nombre='unero', uv=2.4, rug=.4)
    
    # ---------- puerta del horno ----------
    K.extruir(rrect(.586, .486, .010, 1), .024, (0, -.270, .463), blanco, eje='Y', r=.005, n=1, nombre='puerta', uv=1.0, suave=50)
    marco = K.extruir(rrect(.452, .292, .030, 2), .006, (0, -.2745, .435), negro, eje='Y', r=0, nombre='marco_visor', detalle=1, uv=.45)
    sin_cara(marco, (0, 1, 0))
    K.cartel(visor(), .428, .268, (0, -.2753, .435), nombre='visor', uv=1.15, rug=.08)
    # manija: barra arqueada de aluminio, igual familia que la de la heladera
    seccion = [(.0150 * cos(2 * pi * (i + .5) / 8), .0125 * sin(2 * pi * (i + .5) / 8)) for i in range(8)]
    X, Z, Y = .232, .655, -.2895
    camino = curvar([(-X, -.268, Z), (-X + .020, Y, Z), (X - .020, Y, Z), (X, -.268, Z)], .03, 1)
    K.cano(camino, .01, alu, perfil=seccion, tapas=False, arriba=(0, 0, 1), nombre='manija', detalle=3, uv=1.0, suave=60)
    ros = K.extruir(rrect(.036, .034, .014, 1), .006, (-X, -.2752, Z), gris, eje='Y', r=0, nombre='roseta', detalle=0, uv=.6)
    sin_cara(ros, (0, 1, 0)); K.espejo(ros)

    K.pieza([(-.226, -.2832, .628), (.226, -.2832, .628), (.226, -.2832, .676), (-.226, -.2832, .676)], [(0, 1, 2, 3)], asombra, nombre='sombra_manija', detalle=3, uv=.5)
    # juntas en sombra entre cajón, puerta y tablero (tapan el frente del gabinete, que se hornea sin resolución)
    sombra = K.liso(0x55585d, .7)
    for z0, z1 in ((.213, .221), (.705, .717)):
        K.pieza([(-.288, -.2446, z0), (.288, -.2446, z0), (.288, -.2446, z1), (-.288, -.2446, z1)], [(0, 1, 2, 3)], sombra, nombre='junta', detalle=1, uv=.5)

    # ---------- tablero de perillas ----------
    K.caja((.596, .028, .130), (0, -.254, .781), acero, r=.006, n=1, nombre='tablero', uv=.3, suave=50)
    K.cartel(tablero(), .580, .118, (0, -.2686, .781), nombre='tablero_frente', uv=1.5, rug=.34, metal=.3)
    zk = .781 + .004
    perilla = K.torno([(.0222, 0), (.0172, .010), (.0142, .027)], (XK[0], -.2688, zk), negro, seg=10, rot=(90, 0, 0), nombre='perilla', detalle=1, uv=1.1, suave=40)
    sin_cara(perilla, (0, 0, -1))
    agarre = K.caja((.0085, .006, .031), (XK[0], -.297, zk), negro, r=0, nombre='agarre', detalle=0, uv=1.0)
    sin_cara(agarre, (0, 1, 0))
    indice = K.pieza([(XK[0] - .0018, -.3001, zk + .003), (XK[0] + .0018, -.3001, zk + .003), (XK[0] + .0018, -.3001, zk + .0145), (XK[0] - .0018, -.3001, zk + .0145)], [(0, 1, 2, 3)], K.liso(0xf2f2ee, .4), nombre='indice', detalle=0, uv=1.5)
    for p in (perilla, agarre, indice): K.copias(p, [(x - XK[0], 0, 0) for x in XK[1:]])
    # ---------- plancha de las hornallas ----------
    K.extruir(rrect(.600, .540, (.008, .008, .022, .022), 2), .024, (0, -.006, ZT - .024), acero, r=.007, n=1, nombre='plancha', uv=.3, suave=50)
    K.cartel(plancha(), .572, .500, (0, -.012, ZT + .0008), rot=(-90, 0, 0), nombre='plancha_sup', uv=1.25, rug=.3, metal=.35)

    # ---------- quemadores: corona de aluminio y tapa esmaltada negra ----------
    def bronce(N):
        o = N.xyz(N.pos()); ang = N.mat('ARCTAN2', N.mat('SUBTRACT', o[1], QY[0]), N.mat('ADD', o[0], QX))
        boca = N.mat('MULTIPLY', N.mat('GREATER_THAN', N.mat('SINE', N.mat('MULTIPLY', ang, 18)), .15), N.mat('MULTIPLY', N.mat('GREATER_THAN', o[2], ZT + .0085), N.mat('LESS_THAN', o[2], ZT + .0145)))
        return dict(color=N.mezcla(boca, lin(0xc9ccd0), lin(0x141518)), rug=.42, metal=N.mat('SUBTRACT', .6, N.mat('MULTIPLY', boca, .5)))
    llama = K.material('corona_llama', bronce)
    corona = K.torno([(.043, 0), (.034, .008), (.032, .016)], (-QX, QY[0], ZT), llama, seg=10, nombre='corona', detalle=1, uv=1.3, suave=40)
    sin_cara(corona, (0, 0, -1)); sin_cara(corona, (0, 0, 1))
    tapa = K.torno([(.0355, .0145), (.031, .022), (0, .0235)], (-QX, QY[0], ZT), hierro, seg=10, nombre='tapa', detalle=0, uv=1.0, suave=50)
    sin_cara(tapa, (0, 0, -1))
    otras = [(2 * QX, 0, 0), (0, QY[1] - QY[0], 0), (2 * QX, QY[1] - QY[0], 0)]
    K.copias(corona, otras); K.copias(tapa, otras)
    # ---------- rejas de hierro fundido (dos, una por lado) ----------
    XR0, XR1, YR0, YR1 = -.268, -.008, -.252, .232
    zc = ZR - .007; a = .0062
    lazo = rrect(XR1 - XR0 - 2 * a, YR1 - YR0 - 2 * a, .030, 2, (XR0 + XR1) / 2, (YR0 + YR1) / 2)
    cuad = [(a, -.0055), (a * .6, .007), (-a * .6, .007), (-a, -.0055)]
    K.cano([(x, y, zc) for x, y in lazo], a, hierro, perfil=cuad, cerrado=True, arriba=(0, 0, 1), nombre='reja_marco', detalle=1, uv=.8, suave=40)
    def barra(p0, p1, z0, z1, ancho, nombre, det):
        """uña de fundición: sin cara inferior, punta apenas más baja y redondeada por el biselado de la sección"""
        P0, P1 = Vector((p0[0], p0[1], 0)), Vector((p1[0], p1[1], 0)); n = Vector((-(P1 - P0).y, (P1 - P0).x, 0)).normalized()
        V = []
        for P, z, k_ in ((P0, z0, 1), (P1, z1, .8)):
            V += [tuple(P + n * s * ancho * k_ + Vector((0, 0, z + h))) for s, h in ((-.5, -.006), (-.32, .006), (.32, .006), (.5, -.006))]
        F = [(0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (4, 7, 6, 5), (3, 7, 4, 0)]
        o = K.pieza(V, F, hierro, nombre=nombre, detalle=det, uv=.8, suave=40)
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
    ym = (QY[0] + QY[1]) / 2; cx = -QX
    barra((XR0 + .008, ym), (XR1 - .008, ym), zc, zc, .011, 'reja_medio', 1)
    for y in QY:
        y_lejos = YR0 + .008 if y < ym else YR1 - .008
        for p0 in ((XR0 + .008, y), (XR1 - .008, y), (cx, y_lejos), (cx, ym)):
            d = Vector((cx - p0[0], y - p0[1])); d.normalize()
            barra(p0, (cx - d.x * .020, y - d.y * .020), zc, ZR - .006, .010, 'una', 1)
    for x in (XR0 + .012, XR1 - .012):
        for y in (YR0 + .012, YR1 - .012):
            pie = K.caja((.012, .012, zc - ZT - .001), (x, y, ZT), hierro, r=0, base=True, nombre='pie_reja', detalle=0, uv=.6)
            sin_cara(pie, (0, 0, -1)); sin_cara(pie, (0, 0, 1))
    for o_ in [n_ for n_ in K.P if n_.startswith(('reja', 'una', 'pie_reja'))]: K.copias(K.P[o_]['o'], [(-XR0 - XR1, 0, 0)])

    # ---------- salpicadero ----------
    K.extruir(rrect(.600, .150, (.030, .030, .002, .002), 2), .036, (0, .264, .925), blanco, eje='Y', r=.006, n=1, nombre='salpicadero', uv=.55, suave=50)
    K.cartel(marca(), .130, .027, (.135, .2632, .962), nombre='marca', uv=4.0, rug=.4)

    # ---------- pava de aluminio sobre la hornalla de atrás ----------
    px, py = -QX, QY[1]; al = K.liso(0xd4d7da, .27, metal=.72)
    K.torno([(.056, 0), (.068, .008), (.074, .026), (.068, .044), (.052, .058), (.034, .067), (.014, .074), (0, .075)], (px, py, ZR), al, seg=12, nombre='pava', uv=1.0, suave=50)
    pom = K.torno([(.007, 0), (.010, .008), (.007, .014)], (px, py, ZR + .068), negro, seg=6, nombre='pomo', detalle=1, uv=1.0)
    sin_cara(pom, (0, 0, -1))
    # pico hacia el frente-izquierda, curvado
    u = Vector((-.80, -.60, 0))
    pico = [(px + u.x * r_, py + u.y * r_, ZR + z) for r_, z in ((.068, .020), (.088, .030), (.102, .046), (.112, .064))]
    K.cano(pico, .0125, al, r2=.0065, seg=6, tapas=False, nombre='pico', uv=1.0, suave=60)
    # asa en arco sobre la tapa, con empuñadura negra
    def asa_p(t): return (px + u.x * .062 * cos(t), py + u.y * .062 * cos(t), ZR + .060 + .036 * sin(t) ** .6 if sin(t) > 0 else ZR + .060)
    arco = [asa_p(pi * i / 6) for i in range(7)]; arco[-1] = (arco[-1][0], arco[-1][1], ZR + .060)
    K.cano(arco, .0042, al, seg=4, tapas=False, nombre='asa', detalle=1, uv=1.0)
    K.cano(arco[1:6], .0072, negro, seg=6, tapas=False, nombre='empunadura', detalle=1, uv=1.0)

    K.vista('hornallas', (.28, -.62, 1.48), (-.02, 0, .88), 40)
    K.vista('perillas', (-.35, -.95, .95), (-.04, -.27, .76), 36)
    K.vista('pava', (-.55, -.28, 1.12), (-.13, .10, .93), 30)
    K.vista('canto', (.05, -.75, .80), (-.02, -.27, .70), 30)
