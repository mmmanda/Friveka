# Panel de 12 buzones de hall de edificio: gabinete de chapa grafito amurado, marco y parantes de aluminio anodizado,
# cabecera "CORRESPONDENCIA" y 12 puertitas de acero cepillado (A-C por piso 1-4) con ranura y visera, portatarjeta,
# cerradura de tambor con su roseta, bisagra inferior y tornillos de fijación.
from kit import *
from PIL import Image, ImageDraw, ImageFont

NEGRITA = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
YF = -.056          # frente del gabinete (arranque del marco)
YP = -.062          # cara de las puertas
BORDE, SEP, CAB = .022, .008, .053   # cabecera de 49 mm: más baja se pierde en el nivel lejano
CW = (.9 - 2 * BORDE - 2 * SEP) / 3
CH = (.6 - 2 * BORDE - CAB - 4 * SEP) / 4
XS = [-.45 + BORDE + CW / 2 + i * (CW + SEP) for i in range(3)]
ZS = [.6 - BORDE - CAB - SEP - CH / 2 - j * (CH + SEP) for j in range(4)]   # piso 1 arriba

def mitad(t, ancho_px, cx):
    """media tarjeta: el piso (1°..4°) y la letra (A..C) se comparten entre puertas = letras mucho más nítidas"""
    im = Image.new('RGB', (ancho_px, 96), (246, 243, 232)); d = ImageDraw.Draw(im)
    d.text((cx, 50), t, font=ImageFont.truetype(NEGRITA, 90), fill=(14, 15, 20), anchor='mm', stroke_width=1, stroke_fill=(14, 15, 20))
    return im

def carta(fondo, tira):
    im = Image.new('RGB', (96, 32), fondo); d = ImageDraw.Draw(im)
    d.rectangle((72, 4, 89, 20), fill=(176, 52, 46))                      # estampilla
    for y, x1 in ((9, 52), (18, 40)): d.rectangle((10, y, x1, y + 3), fill=(62, 74, 110))   # renglones
    d.rectangle((0, 27, 95, 31), fill=tira)
    return im

def cabecera():
    im = Image.new('RGB', (1024, 50), (43, 46, 51)); d = ImageDraw.Draw(im)
    f = ImageFont.truetype(NEGRITA, 37); t = 'CORRESPONDENCIA'; esp = 9
    x = 512 - (sum(d.textlength(c, font=f) + esp for c in t) - esp) / 2
    for c in t: d.text((x, 26), c, font=f, fill=(232, 232, 226), anchor='lm'); x += d.textlength(c, font=f) + esp
    for a in (40, 800): d.rectangle((a, 23, a + 184, 27), fill=(170, 173, 176))
    return im

def modelo(K):
    grafito = K.pintura(0x3a3d43, brillo=.42, desgaste=.6)
    alu = K.metal('aluminio', c=0xcbc6bc, eje='X', brillo=.45)
    acero = K.metal('acero', c=0xdedad0, eje='X', brillo=.40)
    cromo = K.metal('cromo', c=0xe8e4da, brillo=.2)
    negro = K.liso(0x4a4d52, rug=.7, luz=.12)
    acero_osc = K.metal('acero', c=0x8a8d92, brillo=.55)
    tinta = K.liso(0x6c6e72, rug=.7)
    papel = K.lamina(carta((244, 241, 230), (196, 200, 206)), rug=.8, luz=.15)
    sobre = K.lamina(carta((216, 178, 119), (168, 132, 82)), rug=.8, luz=.08)

    K.jaula = .0008   # las tarjetas van a 1 mm de la puerta: no deben estamparse en ella
    crema = K.liso(0xffffff, rug=.45, luz=.5)   # con brillo propio: compensa la sombra que le hace la tarjeta

    def medio(w, h, r, y):   # mitad derecha del aro (la izquierda es su espejo: tiras más cortas y textura compartida)
        P = rrect(w, h, r, 1, 0, .3)
        return [(x, y, z) for x, z in [(0, .3 - h / 2)] + P[6:8] + P[0:2] + [(0, .3 + h / 2)]]
    def quad(x0, x1, z0, z1, y): return [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]

    # ---------- gabinete (sin fondo: va contra la pared) ----------
    K.espejo(K.loft([medio(.886, .586, .006, .08), medio(.886, .586, .006, YF)], grafito, cerrado=False, nombre='gabinete', suave=50, uv=.3))
    # fondo oscuro que se ve en las juntas de las puertas
    K.pieza(quad(-.429, .429, .021, .579, YF - .0005), [(0, 1, 2, 3)], negro, nombre='fondo', uv=.25)

    for sx in (-1, 1):
        for zz in (.11, .49):
            t = K.cil(.0065, .0007, (sx * .443, .01, zz), acero_osc, rot=(0, 90 * sx, 0), seg=10, b=.0003, nombre='amure')
            m_ = K.caja((.0002, .010, .0022), (sx * .4439, .01, zz), negro, r=0, rot=(35, 0, 0), nombre='muesca_l')
            K.solo_relieve(t, m_)

    for sx in (-1, 1):
        K.solo_relieve(K.caja((.0004, .0022, .576), (sx * .4432, -.036, .3), negro, r=0, nombre='pliegue'))

    # ---------- marco de aluminio: canto exterior achaflanado, cara plana y bisel hacia las puertas ----------
    w_, h_ = .9 - 2 * BORDE, .6 - 2 * BORDE
    K.espejo(K.loft([medio(.9, .6, .009, YF + .002), medio(.9, .6, .009, -.0645), medio(.892, .592, .006, -.068),
                     medio(w_ + .004, h_ + .004, .003, -.068), medio(w_, h_, .002, YF - .001)],
                    alu, cerrado=False, nombre='marco', suave=50, uv=.8))

    # ---------- parantes y travesaños (perfil achaflanado) ----------
    def barra(p0, p1, ancho, nombre):
        (x0, z0), (x1, z1) = p0, p1
        lx, lz = (ancho / 2, 0) if x0 == x1 else (0, -ancho / 2)
        sec = [(-1, YF), (-.55, -.0655), (.55, -.0655), (1, YF)]
        V = [(x + s * lx, y, z + s * lz) for x, z in (p0, p1) for s, y in sec]
        F = [(i, i + 1, i + 5, i + 4) for i in range(3)]
        o = K.pieza(V, F, alu, nombre=nombre, suave=50, uv=.55, detalle=2)
        bm = __import__('bmesh').new(); bm.from_mesh(o.data)
        for f in bm.faces:
            f.normal_update()
            if f.normal.y > 0: f.normal_flip()
        bm.to_mesh(o.data); bm.free(); return o
    zi0, zi1 = BORDE - .001, .6 - BORDE - CAB - SEP / 2
    xp = XS[0] + CW / 2 + SEP / 2
    K.copias(barra((xp, zi0), (xp, zi1), SEP, 'parante'), [((CW + SEP, 0, 0), 0)])
    zt0 = ZS[0] + CH / 2 + SEP / 2
    K.copias(barra((-.429, zt0), (.429, zt0), SEP, 'travesano'), [((0, 0, ZS[j] - ZS[0]), 0) for j in (1, 2, 3)])

    # ---------- cabecera ----------
    im = cabecera(); aw = .9 - 2 * BORDE; ah = CAB - SEP / 2 + .001
    for lado, caja_ in ((-1, (0, 0, 512, 50)), (1, (512, 0, 1024, 50))):   # dos mitades: una tira larga achicaba toda la textura
        K.cartel(im.crop(caja_), aw / 2, ah, (lado * aw / 4, -.063, .6 - BORDE - (CAB - SEP / 2) / 2), rug=.38, uv=1.3, nombre='cabecera')
    for x in (-.41, .41):
        t = K.cil(.0065, .0007, (x, -.063, .6 - BORDE - .019), cromo, eje='Y', rot=(90, 0, 0), seg=10, b=.0003, nombre='tornillo')
        r = K.caja((.0085, .0002, .0018), (x, -.0638, .6 - BORDE - .019), negro, r=0, rot=(0, 30, 0), nombre='muesca')
        K.solo_relieve(t, r)

    # ---------- una puerta (las otras 11 comparten textura) ----------
    x, z = XS[0], ZS[0]
    w, h = CW - .0036, CH - .0036
    otras = [((XS[i] - x, 0, ZS[j] - z), 0) for j in range(4) for i in range(3) if i or j]
    c = .0035
    # cara plana y canto doblado en los cuatro lados
    V = quad(x - w / 2, x + w / 2, z - h / 2, z + h / 2, YF - .001) + quad(x - w / 2 + c, x + w / 2 - c, z - h / 2 + c, z + h / 2 - c, YP)
    puerta = K.pieza(V, [(4, 5, 6, 7), (0, 1, 5, 4), (7, 6, 2, 3)], acero, nombre='puerta', suave=25, uv=1.15)
    K.copias(puerta, otras)
    # cantos laterales: pieza aparte para que el nivel lejano no cargue con ellos
    K.copias(K.pieza(V, [(4, 7, 3, 0), (1, 2, 6, 5)], acero, nombre='canto', suave=25, uv=.8, detalle=1), otras)

    horno = []
    # ranura: boca negra con contorno estampado
    zr = z + .026
    horno.append(K.extruir(rrect(.212, .021, .007, 4), .0005, (x, YP - .0005, zr - .001), cromo, eje='Y', r=0, rot=(0, 0, 0), nombre='boca'))
    horno.append(K.extruir(rrect(.198, .0115, .0055, 4), .0002, (x, YP - .0007, zr - .002), negro, eje='Y', r=0, nombre='hueco'))
    # bisagra inferior: dos nudillos
    for dx in (-.085, .085):
        horno.append(K.caja((.046, .0007, .006), (x + dx, YP - .00035, z - h / 2 + .0075), cromo, r=.0003, nombre='bisagra'))
        horno.append(K.caja((.050, .0001, .0016), (x + dx, YP - .00075, z - h / 2 + .0036), tinta, r=0, nombre='eje_bisagra'))
    # portatarjeta: marquito metálico
    dxt, dzt = -.022, -.019
    xt, zt, tw, th = x + dxt, z + dzt, .118, .048
    horno.append(K.extruir(rrect(tw + .010, th + .010, .005, 3), .0007, (xt, YP - .0007, zt), cromo, eje='Y', r=0,
                           huecos=[rrect(tw - .002, th - .002, .002, 2)], nombre='portatarjeta'))
    # roseta de la cerradura
    xl = x + .088
    horno.append(K.cil(.0155, .0007, (xl, YP, zt), cromo, rot=(90, 0, 0), seg=20, b=.0003, nombre='roseta'))
    # cartulina en blanco horneada bajo la tarjeta: es lo que queda de lejos
    horno.append(K.pieza([(xt - tw / 2, YP - .0004, zt - th / 2), (xt + tw / 2, YP - .0004, zt - th / 2), (xt + tw / 2, YP - .0004, zt + th / 2), (xt - tw / 2, YP - .0004, zt + th / 2)], [(0, 1, 2, 3)], crema, nombre='cartulina'))
    # garabato oscuro sobre la cartulina: de lejos la tarjeta se lee como escrita
    for dx, an, al in ((-.028, .005, .020), (-.019, .004, .007), (.011, .004, .018), (.019, .006, .018), (.029, .004, .014)):
        horno.append(K.caja((an, .0001, al), (xt + dx, YP - .00055, zt + (.006 if al < .01 else 0)), tinta, r=0, nombre='garabato'))
    K.solo_relieve(*horno)

    # visera de la ranura (chapa plegada)
    sec = [(YP + .001, zr + .0135), (-.080, zr + .0055), (-.080, zr + .0025), (YP + .001, zr + .0085)]
    V = [(x + s * .104, y, zz) for s in (-1, 1) for y, zz in sec]
    vis = K.pieza(V, [(0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (0, 1, 2, 3), (7, 6, 5, 4)], acero, nombre='visera', suave=30, detalle=0)
    bm = __import__('bmesh').new(); bm.from_mesh(vis.data); __import__('bmesh').ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(vis.data); bm.free()
    K.copias(vis, otras)

    # tambor de la cerradura con ojo de llave
    tambor = K.torno([(.0112, 0), (.009, .0098)], (xl, YP - .002, zt), cromo, seg=10, rot=(90, 0, 0), nombre='tambor', detalle=0, uv=3, suave=35)
    bm = __import__('bmesh').new(); bm.from_mesh(tambor.data)   # sin la tapa de atrás (queda contra la puerta)
    __import__('bmesh').ops.delete(bm, geom=[f for f in bm.faces if len(f.verts) > 4 and f.calc_center_median().z < .001], context='FACES_ONLY'); bm.to_mesh(tambor.data); bm.free()
    ojo = K.caja((.0028, .0004, .011), (xl, YP - .0119, zt), negro, r=0, nombre='ojo')
    K.solo_relieve(ojo)
    K.copias(tambor, otras)

    # tarjetas con el departamento: mitad "piso" (copiada a lo ancho) + mitad "letra" (copiada hacia abajo)
    wn, wl = tw * .55, tw * .45
    for j in range(4):
        o = K.cartel(mitad(f'{j + 1}°', 128, 74), wn, th, (XS[0] + dxt - tw / 2 + wn / 2, YP - .001, ZS[j] + dzt), rug=.4, uv=2.0, nombre='piso', detalle=1)
        K.copias(o, [((XS[i] - XS[0], 0, 0), 0) for i in (1, 2)])
    for i in range(3):
        o = K.cartel(mitad('ABC'[i], 104, 46), wl, th, (XS[i] + dxt + tw / 2 - wl / 2, YP - .001, ZS[0] + dzt), rug=.4, uv=2.0, nombre='letra', detalle=1)
        K.copias(o, [((0, 0, ZS[j] - ZS[0]), 0) for j in (1, 2, 3)])

    # correo asomando por dos ranuras (la vida del hall)
    for (i, j, dx, a_, mat_s, incl) in ((2, 1, .064, .060, papel, .004), (0, 3, .060, .056, sobre, -.003)):
        cx, zr_ = XS[i] + dx, ZS[j] + .026
        K.pieza([(cx - a_ / 2, -.077, zr_ - .013 - incl), (cx + a_ / 2, -.077, zr_ - .013 + incl), (cx + a_ / 2 - .002, YP - .0012, zr_), (cx - a_ / 2 - .002, YP - .0012, zr_)],
                [(0, 1, 2, 3)], mat_s, nombre='correo', detalle=0, uv=1.2, cartel=[[(0, 0), (1, 0), (1, 1), (0, 1)]], uvs=[[(0, 0), (a_, 0), (a_, .022), (0, .022)]])

    K.vista('frente', (0, -1.75, .30), (0, 0, .30), 30)
    K.vista('puerta', (XS[1] + .14, -.52, ZS[1] + .08), (XS[1], -.06, ZS[1]), 34)
    K.vista('esquina', (.86, -.62, .80), (.30, -.02, .47), 32)
    K.vista('costado', (1.35, -.35, .42), (0, 0, .30), 32)
