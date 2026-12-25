# Equipo de climatización de techo (rooftop): gabinete gris claro con rejillas de persiana, puerta de servicio,
# dos ventiladores arriba con reja abombada, patines de perfil C, conductos galvanizados con codo y cañerías.
from kit import *
from PIL import Image, ImageDraw, ImageFont

X0, X1, D = -1.2, .66, 1.64          # gabinete: de x0 a x1, fondo D
Z0, Z1, R = .175, 1.385, .045        # zócalo, borde de la tapa, radio de esquinas
CX, W = (X0 + X1) / 2, X1 - X0
GRIS = 0xd4d7d6
PPM = 340

def fuente(n): return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', n)

def chapa(ancho, alto, dibujo):
    """color + altura de un panel de chapa, en metros (origen abajo a la izquierda)"""
    size = (int(ancho * PPM), int(alto * PPM))
    col = Image.new('RGB', size, (212, 215, 214)); h = Image.new('L', size, 128)
    dc, dh = ImageDraw.Draw(col), ImageDraw.Draw(h)
    def caja(x, z, w, a, c=None, alt=None, r=0):
        q = (round(x * PPM), round((alto - z - a) * PPM), round((x + w) * PPM) - 1, round((alto - z) * PPM) - 1)
        if c is not None: dc.rounded_rectangle(q, int(r * PPM), fill=c)
        if alt is not None: dh.rounded_rectangle(q, int(r * PPM), fill=alt)
    def persiana(x, z, w, a, paso=.082):
        caja(x - .016, z - .016, w + .032, a + .032, (162, 167, 169), 140, .02)
        caja(x, z, w, a, (188, 192, 193), 110)
        n = int(a / paso); p = a / n
        for i in range(n):
            zz = z + i * p
            caja(x, zz, w, p * .42, (50, 56, 62), 40)                  # ranura
            caja(x, zz + p * .42, w, p * .24, (142, 148, 152), 150)    # sombra de la lama
            caja(x, zz + p * .66, w, p * .34, (232, 235, 233), 210)    # labio iluminado
    def tornillo(x, z): caja(x - .012, z - .012, .024, .024, (118, 122, 126), 190, .012)
    def junta(x): caja(x - .006, 0, .012, alto, (112, 117, 120), 60)
    dibujo(caja, persiana, tornillo, junta, dc, lambda x, z: (x * PPM, (alto - z) * PPM))
    return col, h

def modelo(K):
    pint = K.pintura(GRIS, brillo=.42, desgaste=.3)
    base = K.pintura(0x4d5258, brillo=.45, desgaste=.7)
    def zinc(N):
        a = lin(0xaab0b4); m = N.ruido(2.5, 2, .5)
        col = N.mezcla(N.rango(m, .3, .72, 0, .3), a, mezcla(a, (0, 0, 0), .3)); return dict(color=col, rug=N.rango(m, .3, .7, .42, .55), metal=.7)
    galv = K.material('zinc', zinc)
    negro = K.plastico(0x1f2124, brillo=.55)
    cobre = K.metal('cobre')

    def panel(nombre, col, h):
        rutas = []
        for q, im in (('c', col), ('h', h)):
            p = os.path.join(K.out, nombre + q + '.png'); im.save(p); rutas.append(bpy.data.images.load(p))
        rutas[1].colorspace_settings.name = 'Non-Color'
        def f(N):
            c = N.imagen(rutas[0], N.uv(), 'EXTEND')[0]; a = N.xyz(N.imagen(rutas[1], N.uv(), 'EXTEND')[0])[0]
            return dict(color=c, rug=N.rango(N.ruido(9, 3), .3, .7, .38, .5), relieve=a, prof=.012)
        return K.material(nombre, f)

    # ---------- paneles ----------
    wf, ws, alto = W - 2 * R, D - 2 * R, Z1 - Z0
    def frente(caja, persiana, tornillo, junta, d, P):
        persiana(.07, .10, 1.00, alto - .20)
        junta(1.15)
        # puerta de servicio
        x, w = 1.20, wf - 1.25
        caja(x, .06, w, alto - .12, (118, 123, 127), 60, .03); caja(x + .012, .072, w - .024, alto - .144, (214, 217, 216), 150, .022)
        for z in (.30, .86):
            caja(x + .04, z, .055, .13, (45, 48, 52), 220, .015)
        # chapa de identificación
        caja(x + .14, .76, .38, .22, (38, 74, 112), 160, .012)
        d.text(P(x + .33, .90), 'CLIMAR', font=fuente(int(.080 * PPM)), fill=(245, 247, 248), anchor='mm')
        d.text(P(x + .33, .81), 'RT-12', font=fuente(int(.062 * PPM)), fill=(190, 218, 242), anchor='mm')
        # aviso eléctrico
        d.polygon([P(x + .12, .44), P(x + .32, .44), P(x + .22, .62)], fill=(240, 190, 20), outline=(30, 30, 30), width=3)
        d.line([P(x + .235, .565), P(x + .20, .51), P(x + .235, .51), P(x + .205, .455)], fill=(25, 25, 25), width=5)
        for i in range(5): caja(x + .15, .13 + i * .035, .36, .014, (70, 76, 82), 60)
        for xx in (.03, 1.115, wf - .02):
            for z in (.035, alto - .035): tornillo(xx, z)
    def lateral(caja, persiana, tornillo, junta, d, P):
        persiana(.07, .10, ws / 2 - .11, alto - .20); persiana(ws / 2 + .04, .10, ws / 2 - .11, alto - .20); junta(ws / 2)
        for xx in (.03, ws / 2 - .035, ws / 2 + .035, ws - .03):
            for z in (.035, alto - .035): tornillo(xx, z)
    def ciego(caja, persiana, tornillo, junta, d, P):
        for x in (ws / 3, 2 * ws / 3): junta(x)
        for x in (.04, ws / 3 - .04, ws / 3 + .04, 2 * ws / 3 - .04, 2 * ws / 3 + .04, ws - .04):
            for z in (.04, alto / 2, alto - .04): tornillo(x, z)
    # atlas: frente | lateral con rejillas | lateral ciego | gris de tapa | gris oscuro de zócalo
    hojas = [chapa(wf, alto, frente), chapa(ws, alto, lateral), chapa(ws, alto, ciego)]
    anchos = [h[0].width for h in hojas] + [64, 64]; tot = sum(anchos); hpx = hojas[0][0].height
    col = Image.new('RGB', (tot, hpx), (214, 217, 216)); hh = Image.new('L', (tot, hpx), 128); x = 0; ini = []
    for i, an in enumerate(anchos):
        ini.append(x)
        if i < 3: col.paste(hojas[i][0], (x, 0)); hh.paste(hojas[i][1], (x, 0))
        if i == 4: col.paste((66, 71, 78), (x - 2, 0, x + an, hpx))
        x += an
    mat = panel('gabinete', col, hh)

    # ---------- gabinete en una sola malla: zócalo, paredes con esquinas achaflanadas y tapa con goterón ----------
    def aro(off, z):
        x0, x1, y1, r = X0 - off, X1 + off, D / 2 + off, R
        return [(x0 + r, -y1, z), (x1 - r, -y1, z), (x1, -y1 + r, z), (x1, y1 - r, z), (x1 - r, y1, z), (x0 + r, y1, z), (x0, y1 - r, z), (x0, -y1 + r, z)]
    cara_hoja = {0: 0, 2: 2, 4: 0, 6: 1}
    V, F, U, C = [], [], [], []
    def cara(pts, uv, c):
        n = len(V); V.extend(pts); F.append(list(range(n, n + len(pts)))); U.append(uv); C.append(c)
    def liso_(i, pts, plano=False):
        u0, u1 = (ini[i] + 16) / tot, (ini[i] + 48) / tot
        n = len(F)
        if plano: uv = [(p[0] * .55 + 7, p[1] * .55) for p in pts]; c = [(u0 + (u1 - u0) * (p[0] - X0) / 2, .2 + .6 * (p[1] + 1) / 2) for p in pts]
        else:
            d = hypot(pts[1][0] - pts[0][0], pts[1][1] - pts[0][1]); h = abs(pts[2][2] - pts[1][2]) + hypot(pts[2][0] - pts[1][0], pts[2][1] - pts[1][1]) * (pts[2][2] == pts[1][2])
            o = 12 + n * .08; uv = [(o, 0), (o + d * .5, 0), (o + d * .5, h * .5), (o, h * .5)]; c = [(u0, .3), (u1, .3), (u1, .7), (u0, .7)]
        cara(pts, uv, c)
    niveles = [(-.018, .09), (-.018, Z0), (0, Z0), (0, Z1), (.026, Z1), (.026, Z1 + .06)]
    R_ = [aro(o, z) for o, z in niveles]
    for k in range(5):
        for i in range(8):
            j = (i + 1) % 8; q = [R_[k][i], R_[k][j], R_[k + 1][j], R_[k + 1][i]]
            if k == 2 and i in cara_hoja:
                h = cara_hoja[i]; an = (wf, ws, ws)[h]; esc = 1.45 if i == 0 else 1; oy = {0: 0, 2: 1.6, 4: 3.2, 6: 4.8}[i]
                u0, u1 = ini[h] / tot, (ini[h] + anchos[h]) / tot
                cara(q, [(0, oy), (an * esc, oy), (an * esc, oy + alto * esc), (0, oy + alto * esc)], [(u0, 0), (u1, 0), (u1, 1), (u0, 1)])
            else: liso_(4 if k < 2 else 3, q)
    liso_(3, R_[5], plano=True)
    liso_(4, R_[0][::-1], plano=True)   # fondo (se asoma mirando desde abajo)
    K.pieza(V, F, mat, nombre='gabinete', suave=50, uvs=U, cartel=C)

    # ---------- patines: perfil C de 100 mm a lo ancho del fondo ----------
    C = [(-.07, 0), (.07, 0), (.07, .022), (-.042, .022), (-.042, .068), (.07, .068), (.07, .09), (-.07, .09)]
    for x, s in ((X0 + .17, 1), (X1 - .17, -1)):
        K.extruir([(x + s * a, z) for a, z in C], 1.8, (0, -.9, 0), base, eje='Y', r=0, nombre='patin', uv=.45)

    # ---------- ventiladores ----------
    def reja():
        n = 384; c = n / 2; col = Image.new('RGB', (n, n), (38, 43, 48)); d = ImageDraw.Draw(col)
        for k in range(5):  # palas
            d.pieslice((26, 26, n - 26, n - 26), k * 72, k * 72 + 40, fill=(108, 117, 126))
        for rr in (72, 128, 182): d.ellipse((c - rr, c - rr, c + rr, c + rr), outline=(186, 192, 196), width=13)
        d.ellipse((c - 48, c - 48, c + 48, c + 48), fill=(168, 174, 178))
        return col.resize((96, 96), Image.LANCZOS)
    im = reja()
    ruta = os.path.join(K.out, 'reja.png'); im.save(ruta); bim = bpy.data.images.load(ruta)
    mr = K.material('reja', lambda N: dict(color=N.imagen(bim, N.uv(), 'EXTEND')[0], rug=.45))
    fx, zt = -.74, Z1 + .06
    otro = [((.94, 0, 0), 0)]
    rr, seg = .312, 14
    boca = K.torno([(.385, 0), (.352, .11), (rr, .096)], (fx, 0, zt), pint, seg=seg, nombre='boca', suave=50, uv=.6)
    bm = bmesh.new(); bm.from_mesh(boca.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if len(f.verts) > 4], context='FACES_ONLY'); bm.to_mesh(boca.data); bm.free()
    K.copias(boca, otro)
    V = [(rr * cos(2 * pi * i / seg), rr * sin(2 * pi * i / seg), .096) for i in range(seg)] + \
        [(rr * .55 * cos(2 * pi * i / seg), rr * .55 * sin(2 * pi * i / seg), .128) for i in range(seg)] + [(0, 0, .138)]
    F = [(i, (i + 1) % seg, seg + (i + 1) % seg, seg + i) for i in range(seg)] + [(seg + i, seg + (i + 1) % seg, 2 * seg) for i in range(seg)]
    pl = lambda i: (V[i][0], V[i][1])
    domo = K.pieza(V, F, mr, (fx, 0, zt), nombre='domo', suave=60, uv=1.8, uvs=[[pl(i) for i in q] for q in F],
                   cartel=[[(.5 + V[i][0] / (2 * rr), .5 + V[i][1] / (2 * rr)) for i in q] for q in F])
    K.copias(domo, otro)
    # dos varillas de la reja en relieve real (solo de cerca)
    for ang in (45, 135):
        u = Vector((cos(radians(ang)), sin(radians(ang)), 0))
        pts = [tuple(u * t + Vector((0, 0, z))) for t, z in ((-.318, .102), (-.19, .138), (0, .149 if ang == 45 else .1488), (.19, .138), (.318, .102))]
        v = K.cano(pts, .006, galv, seg=3, tapas=False, nombre='varilla', detalle=0, uv=.3, en=(fx, 0, zt)); K.copias(v, otro)
    cubo = K.torno([(.055, 0), (.04, .025), (0, .027)], (fx, 0, zt + .13), negro, seg=6, nombre='cubo', detalle=0, uv=.5); K.copias(cubo, otro)

    # ---------- conductos galvanizados: salen del costado, doblan con codo y bajan a la losa ----------
    xe, za, zb, xi = 1.185, 1.03, .50, .86     # borde exterior, cara de arriba y de abajo, cara interior de la bajada
    ro, ri = .27, .07
    perfil = [(X1, zb), (xi - ri, zb)] + [(xi - ri + ri * cos(a), zb - ri + ri * sin(a)) for a in (pi / 4,)] + [(xi, zb - ri), (xi, 0), (xe, 0), (xe, za - ro)] + \
             [(xe - ro + ro * cos(pi / 2 * i / 3), za - ro + ro * sin(pi / 2 * i / 3)) for i in range(1, 3)] + [(xe - ro, za), (X1, za)]
    y = -.37
    ya, yb, n = y - .26, y + .26, len(perfil)
    V = [(px, yy, pz) for yy in (ya, yb) for px, pz in perfil]; F = [list(range(n)), [n + i for i in range(n)][::-1]]
    U = [[(px, pz) for px, pz in perfil], [(px + .9, pz) for px, pz in perfil][::-1]]; largo = 0
    for i in range(n - 1):   # sin la cara contra el gabinete
        d = hypot(perfil[i + 1][0] - perfil[i][0], perfil[i + 1][1] - perfil[i][1])
        if not (perfil[i][1] == 0 and perfil[i + 1][1] == 0):  # ni la de abajo, contra la losa
            F.append([i, n + i, n + i + 1, i + 1]); U.append([(3 + largo, 0), (3 + largo, .52), (3 + largo + d, .52), (3 + largo + d, 0)])
        largo += d
    duc = K.pieza(V, F, galv, nombre='conducto', suave=35, uv=.7, uvs=U)
    bm = bmesh.new(); bm.from_mesh(duc.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(duc.data); bm.free()
    K.copias(duc, [((0, .74, 0), 0)])
    # bridas de unión y babeta en la losa
    b1 = K.caja((.035, .56, za - zb + .04), (X1 + .02, y, (za + zb) / 2), galv, r=0, nombre='brida', detalle=0, uv=.4); K.copias(b1, [((0, .74, 0), 0)])
    b2 = K.caja((xe - xi + .03, .55, .035), ((xe + xi) / 2 - .001, y, .30), galv, r=0, nombre='brida2', detalle=0, uv=.4); K.copias(b2, [((0, .74, 0), 0)])
    bb = K.caja((xe - xi + .03, .56, .07), ((xe + xi) / 2, y, 0), base, r=0, base=True, nombre='babeta', detalle=1, uv=.4); K.copias(bb, [((0, .74, 0), 0)])

    # ---------- tablero seccionador y cañerías ----------
    yf = -D / 2
    K.caja((.22, .075, .28), (.47, yf - .036, .70), K.pintura(0x8d9196, brillo=.4), r=.012, n=1, nombre='tablero', detalle=1, uv=.7)
    man = K.caja((.05, .028, .09), (.47, yf - .086, .71), K.plastico(0xc22f26), r=0, nombre='manija', detalle=0, uv=.6)
    K.cano(curvar([(.47, yf - .04, .57), (.47, yf - .04, .0)], .05), .018, galv, seg=5, tapas=False, nombre='canio_luz', detalle=0, uv=.35)
    for x, r_, m, z in ((.20, .030, negro, .37), (.32, .017, cobre, .29)):
        K.cano(curvar([(x, yf + .01, z), (x, yf - .085, z), (x, yf - .085, 0)], .065, 2), r_, m, seg=5, tapas=False, nombre='refrig', detalle=1, uv=.35)

    K.vista('atras', (3.2, 3.0, 2.3), (0, 0, .7), 36)
    K.vista('calle', (-1.5, -7.5, -.8), (0, 0, .9), 22)
    K.vista('arriba', (-1.2, -1.8, 3.4), (-.27, 0, 1.4), 36)
    K.vista('conducto', (3.0, -2.2, 1.3), (.7, -.2, .5), 30)
