# Equipo de climatización de techo (rooftop): gabinete gris claro con rejillas de persiana, puerta de servicio,
# dos ventiladores arriba con reja abombada, patines de perfil C, conductos galvanizados con codo y cañerías.
from kit import *
from PIL import Image, ImageDraw, ImageFont

X0, X1, D = -1.2, .66, 1.64          # gabinete: de x0 a x1, fondo D
Z0, Z1, R = .175, 1.385, .045        # zócalo, borde de la tapa, radio de esquinas
CX, W = (X0 + X1) / 2, X1 - X0
GRIS = 0xd4d7d6
PPM = 340
ZB = .09                             # arranque de las paredes (sobre los patines)

def fuente(n): return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', n)

def chapa(ancho, alto, dibujo, base=True):
    """color + altura de un panel de chapa, en metros (origen abajo a la izquierda)"""
    size = (int(ancho * PPM), int(alto * PPM))
    col = Image.new('RGB', size, (212, 215, 214)); h = Image.new('L', size, 128)
    dc, dh = ImageDraw.Draw(col), ImageDraw.Draw(h)
    def caja(x, z, w, a, c=None, alt=None, r=0):
        q = (round(x * PPM), round((alto - z - a) * PPM), round((x + w) * PPM) - 1, round((alto - z) * PPM) - 1)
        if c is not None: dc.rounded_rectangle(q, int(r * PPM), fill=c)
        if alt is not None: dh.rounded_rectangle(q, int(r * PPM), fill=alt)
    def persiana(x, z, w, a, paso=.112):
        caja(x - .03, z - .03, w + .06, a + .06, (150, 156, 160), 160, .03)     # marco embutido
        caja(x - .008, z - .008, w + .016, a + .016, (96, 103, 110), 90, .012)
        n = max(1, round(a / paso)); p = a / n; m = int(p * PPM)
        for i in range(n):
            zz = z + i * p
            for j in range(m):   # lama inclinada: labio claro abajo, se oscurece hacia arriba, ranura
                t = j / m
                v = 236 - 60 * t / .62 if t < .62 else 62
                caja(x, zz + j / PPM, w, 1.5 / PPM, (int(v), int(v + 3), int(v + 4)), int(225 - 170 * t))
    def tornillo(x, z): caja(x - .016, z - .016, .032, .032, (122, 127, 132), 190, .016)
    def junta(x): caja(x - .009, 0, .018, alto, (128, 133, 138), 60)
    dibujo(caja, persiana, tornillo, junta, dc, lambda x, z: (x * PPM, (alto - z) * PPM))
    if base:   # zócalo oscuro y parantes de esquina
        for x in (0, ancho - .045): caja(x, 0, .045, alto, (232, 235, 234), 170)
        caja(0, 0, ancho, Z0 - ZB, (70, 75, 82), 150)
        caja(0, Z0 - ZB, ancho, .014, (120, 125, 130), 80)
    return col, h

def modelo(K):
    pint = K.pintura(GRIS, brillo=.42, desgaste=.3)
    base = K.pintura(0x4d5258, brillo=.45, desgaste=.7)
    negro = K.plastico(0x1f2124, brillo=.55)
    cobre = K.metal('cobre')
    galv = K.metal('galvanizado')

    def panel(nombre, col, h, metal=0, rug=.45, prof=.012):
        rutas = []
        for q, im in (('c', col), ('h', h)):
            p = os.path.join(K.out, nombre + q + '.png'); im.save(p); rutas.append(bpy.data.images.load(p))
        rutas[1].colorspace_settings.name = 'Non-Color'
        def f(N):
            c = N.imagen(rutas[0], N.uv(), 'EXTEND')[0]; a = N.xyz(N.imagen(rutas[1], N.uv(), 'EXTEND')[0])[0]
            return dict(color=c, rug=N.rango(N.ruido(9, 3), .3, .7, rug - .06, rug + .06), metal=metal, relieve=a, prof=prof)
        return K.material(nombre, f)

    # ---------- paneles ----------
    wf, ws, alto = W, D, Z1 - ZB
    hb = Z0 - ZB            # alto del zócalo pintado
    def frente(caja, persiana, tornillo, junta, d, P):
        persiana(.11, hb + .10, .99, alto - hb - .19)
        junta(1.19)
        x, w = 1.245, wf - 1.31                                     # puerta de servicio
        caja(x, hb + .045, w, alto - hb - .085, (112, 117, 123), 60, .035)
        caja(x + .016, hb + .061, w - .032, alto - hb - .117, (218, 221, 220), 165, .025)
        for z in (.34, .98): caja(x + .036, z, .06, .15, (38, 41, 45), 230, .022)
        cx = x + w / 2 + .045
        caja(cx - .19, .91, .38, .25, (34, 72, 112), 160, .016)    # chapa de identificación
        d.text(P(cx, 1.075), 'CLIMAR', font=fuente(int(.088 * PPM)), fill=(248, 250, 250), anchor='mm')
        d.text(P(cx, .965), 'RT-12', font=fuente(int(.085 * PPM)), fill=(205, 228, 246), anchor='mm')
        ax = cx - .10   # aviso eléctrico, a la izquierda del tablero
        d.polygon([P(ax - .12, .53), P(ax + .12, .53), P(ax, .75)], fill=(244, 194, 18), outline=(28, 28, 28), width=7)
        d.polygon([P(ax + .012, .695), P(ax - .042, .615), P(ax - .004, .62), P(ax - .025, .557), P(ax + .045, .645), P(ax + .006, .64)], fill=(25, 25, 25))
        for i in range(3): caja(cx - .20, .22 + i * .075, .37, .032, (84, 90, 96), 60, .012)
        for xx in (.075, 1.15, wf - .03):
            for z in (hb + .04, alto - .04): tornillo(xx, z)
    def lateral(caja, persiana, tornillo, junta, d, P):
        an = ws / 2 - .16
        persiana(.10, hb + .10, an, alto - hb - .19); persiana(ws / 2 + .06, hb + .10, an, alto - hb - .19); junta(ws / 2)
        for xx in (.072, ws / 2 - .035, ws / 2 + .035, ws - .072):
            for z in (hb + .04, alto - .04): tornillo(xx, z)
    def ciego(caja, persiana, tornillo, junta, d, P):
        for x in (ws / 3, 2 * ws / 3): junta(x)
        for x in (.09, ws / 3 - .05, ws / 3 + .05, 2 * ws / 3 - .05, 2 * ws / 3 + .05, ws - .09):
            for z in (hb + .05, alto / 2, alto - .05): tornillo(x, z)
    def patin_(caja, persiana, tornillo, junta, d, P):   # punta del perfil C
        caja(0, 0, .14, .09, (88, 94, 102), 170)
        caja(.028, .022, .112, .046, (18, 20, 23), 30, .006)
    # atlas: frente | lateral con rejillas | lateral ciego | gris de tapa | punta de patín | chapa de patín
    def reducir(t): return tuple(i.resize((max(8, i.width * 150 // PPM), max(8, i.height * 150 // PPM)), Image.LANCZOS) for i in t)
    hojas = [chapa(wf, alto, frente), chapa(ws, alto, lateral), chapa(ws, alto, ciego), chapa(.3, alto, lambda caja, *a: [caja(*q, (236, 238, 237), 128) for q in ((0, 0, .3, .016), (0, alto - .016, .3, .016), (0, 0, .016, alto), (.284, 0, .016, alto))], base=False),
             chapa(.14, .09, patin_, base=False), chapa(.14, .09, lambda caja, *a: caja(0, 0, .14, .09, (74, 80, 88), 128), base=False)]
    hojas = [reducir(h) for h in hojas]
    anchos = [h[0].width for h in hojas]; tot = sum(anchos) + 4 * len(hojas); hpx = hojas[0][0].height
    col = Image.new('RGB', (tot, hpx), (214, 217, 216)); hh = Image.new('L', (tot, hpx), 128); x = 0; R_uv = []
    for h in hojas:
        col.paste(h[0], (x, 0)); hh.paste(h[1], (x, 0)); R_uv.append((x / tot, 1 - h[0].height / hpx, (x + h[0].width) / tot, 1)); x += h[0].width + 4
    mat = panel('gabinete', col, hh, prof=.010)
    def rect(i): u0, v0, u1, v1 = R_uv[i]; return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]

    # ---------- gabinete: paredes y tapa con goterón, en una sola malla ----------
    def aro(off, z): return [(X0 - off, -D / 2 - off, z), (X1 + off, -D / 2 - off, z), (X1 + off, D / 2 + off, z), (X0 - off, D / 2 + off, z)]
    V, F, U, C = [], [], [], []
    def cara(pts, uv, c):
        n = len(V); V.extend(pts); F.append(list(range(n, n + len(pts)))); U.append(uv); C.append(c)
    def quad(pts, an, al, i, c=None):
        o = len(F) * 3.0
        cara(pts, [(o, 0), (o + an, 0), (o + an, al), (o, al)], c or rect(i))
    R_ = [aro(0, ZB), aro(0, Z1), aro(.026, Z1), aro(.026, Z1 + .06)]
    # frente, lado de los conductos (ciego), atrás (rejillas, menos textura), lado izquierdo (rejillas)
    for i, (h, an, esc) in enumerate(((0, wf, 1.5), (2, ws, .55), (1, wf, .7), (1, ws, 1.1))):
        j = (i + 1) % 4
        quad([R_[0][i], R_[0][j], R_[1][j], R_[1][i]], an * esc, alto * esc, h)
        for k, al in ((1, .03), (2, .06)): quad([R_[k][i], R_[k][j], R_[k + 1][j], R_[k + 1][i]], an * .4, al * .5, 3)
    quad(R_[3], W * .55, D * .55, 3)
    K.pieza(V, F, mat, nombre='gabinete', suave=50, uvs=U, cartel=C)

    # ---------- patines: perfil C a lo ancho del fondo (el hueco va pintado en las puntas) ----------
    for x, s in ((X0 + .17, 1), (X1 - .17, -1)):
        V, F, U, C = [], [], [], []
        x0, x1, y0, y1 = x - .07, x + .07, -.9, .9
        cara([(x0, y0, 0), (x1, y0, 0), (x1, y0, ZB), (x0, y0, ZB)], [(0, 0), (.14, 0), (.14, .09), (0, .09)], rect(4) if s > 0 else [rect(4)[k] for k in (1, 0, 3, 2)])
        cara([(x1, y1, 0), (x0, y1, 0), (x0, y1, ZB), (x1, y1, ZB)], [(.2, 0), (.34, 0), (.34, .09), (.2, .09)], rect(4) if s < 0 else [rect(4)[k] for k in (1, 0, 3, 2)])
        cara([(x0, y1, 0), (x0, y0, 0), (x0, y0, ZB), (x0, y1, ZB)], [(.4, 0), (1.0, 0), (1.0, .05), (.4, .05)], rect(5))
        cara([(x1, y0, 0), (x1, y1, 0), (x1, y1, ZB), (x1, y0, ZB)], [(1.1, 0), (1.7, 0), (1.7, .05), (1.1, .05)], rect(5))
        cara([(x0, y0, ZB), (x1, y0, ZB), (x1, y1, ZB), (x0, y1, ZB)], [(1.8, 0), (1.87, 0), (1.87, .5), (1.8, .5)], rect(5))
        K.pieza(V, F, mat, nombre='patin', uvs=U, cartel=C)

    # ---------- ventiladores: virola cónica y reja (una sola pieza) ----------
    def reja():
        n = 512; c = n / 2; im = Image.new('RGB', (n, n), (214, 217, 216)); d = ImageDraw.Draw(im)
        def disco(r, col): d.ellipse((c - r, c - r, c + r, c + r), fill=col)
        disco(250, (170, 175, 179)); disco(226, (40, 45, 51))
        for k in range(5):  # palas curvas
            a = [k * 2 * pi / 5 + t for t in (0, .25, .55, .8, .95, .65, .35)]; r = (55, 140, 212, 212, 212, 130, 55)
            d.polygon([(c + rr * cos(t), c + rr * sin(t)) for t, rr in zip(a, r)], fill=(74, 82, 91))
        for rr in (138, 214): d.ellipse((c - rr, c - rr, c + rr, c + rr), outline=(172, 178, 184), width=15)
        disco(62, (178, 184, 188)); disco(30, (120, 126, 132))
        h = Image.new('L', (n, n), 128); dh = ImageDraw.Draw(h); dh.ellipse((c - 226, c - 226, c + 226, c + 226), fill=70)
        for rr in (138, 214): dh.ellipse((c - rr, c - rr, c + rr, c + rr), outline=170, width=12)
        dh.ellipse((c - 62, c - 62, c + 62, c + 62), fill=190)
        return im.resize((96, 96), Image.LANCZOS), h.resize((96, 96), Image.LANCZOS)
    mr = panel('reja', *reja(), prof=.012)
    fx, zt = -.74, Z1 + .06
    otro = [((.94, 0, 0), 0)]
    seg, r0, r1, hv = 16, .385, .35, .105
    an = [2 * pi * i / seg for i in range(seg)]
    V = [(r0 * cos(a), r0 * sin(a), 0) for a in an] + [(r1 * cos(a), r1 * sin(a), hv) for a in an]
    F = [(i, (i + 1) % seg, seg + (i + 1) % seg, seg + i) for i in range(seg)] + [tuple(range(seg, 2 * seg))]
    per = 2 * pi * r0 / seg
    U = [[(i * per, 0), ((i + 1) * per, 0), ((i + 1) * per, .11), (i * per, .11)] for i in range(seg)] + [[(V[j][0], V[j][1] + 1) for j in F[-1]]]
    C = [[(.01, .01), (.04, .01), (.04, .04), (.01, .04)]] * seg + [[(.5 + V[j][0] / (2 * r1), .5 + V[j][1] / (2 * r1)) for j in F[-1]]]
    boca = K.pieza(V, F, mr, (fx, 0, zt), nombre='ventilador', suave=40, uvs=U, cartel=C, uv=1.45)
    K.copias(boca, otro)
    for ang in (45, 135):   # varillas curvas de la reja (solo de cerca)
        u = Vector((cos(radians(ang)), sin(radians(ang)), 0))
        pts = [tuple(u * t + Vector((0, 0, z))) for t, z in ((-.34, .108), (-.2, .142), (0, .149 if ang == 45 else .1486), (.2, .142), (.34, .108))]
        v = K.cano(pts, .007, galv, seg=3, tapas=False, nombre='varilla', detalle=0, uv=.3, en=(fx, 0, zt)); K.copias(v, otro)
    cubo = K.torno([(.06, 0), (.045, .03), (0, .035)], (fx, 0, zt + .12), negro, seg=8, nombre='cubo', detalle=0, uv=.5); K.copias(cubo, otro)

    # ---------- conductos galvanizados: salen del costado, doblan con codo y bajan a la losa ----------
    xe, za, zb, xi = 1.185, 1.03, .50, .86     # borde exterior, cara de arriba y de abajo, cara interior de la bajada
    ro, ri, an_d = .27, .09, .52
    perfil = [(X1, zb), (xi - ri, zb), (xi, zb - ri), (xi, 0), (xe, 0), (xe, za - ro)] + \
             [(xe - ro + ro * cos(pi / 2 * i / 3), za - ro + ro * sin(pi / 2 * i / 3)) for i in range(1, 4)] + [(X1, za)]
    n = len(perfil)
    tramos = [i for i in range(n - 1) if not (perfil[i][1] == 0 and perfil[i + 1][1] == 0)]   # sin la cara contra la losa
    Ls = [hypot(perfil[i + 1][0] - perfil[i][0], perfil[i + 1][1] - perfil[i][1]) for i in tramos]
    # textura: a la izquierda el costado (perfil), a la derecha el desarrollo de la chapa
    q = 150; lw = xe - X1 + .02; Wt, Ht = lw + an_d, max(sum(Ls), za)
    ct = Image.new('RGB', (int(Wt * q), int(Ht * q)), (174, 181, 187)); ht = Image.new('L', ct.size, 128)
    ruido = Image.effect_noise((ct.width // 5 + 1, ct.height // 5 + 1), 38).resize(ct.size, Image.BICUBIC)
    ct = Image.blend(ct, Image.merge('RGB', (ruido,) * 3), .025)
    d, dh = ImageDraw.Draw(ct), ImageDraw.Draw(ht)
    def P(x, z): return (x * q, (Ht - z) * q)
    def linea(a, b, col, alt, w=.014): d.line([P(*a), P(*b)], fill=col, width=max(1, round(w * q))); dh.line([P(*a), P(*b)], fill=alt, width=max(1, round(w * q)))
    def junta(a, b):   # unión de brida: pestaña clara y sombra
        dz = .016
        linea(a, b, (194, 200, 205), 220, .024); linea((a[0], a[1] - dz), (b[0], b[1] - dz), (88, 94, 101), 70)
    xa, xb = xi - X1, xe - X1
    for x0_, z0_, x1_, z1_ in ((xa, .05, xb, zb - ri), (0.01, zb, xa - ri, za), (xa - .04, zb, xb - .03, za - ro)):   # quiebres en cruz
        linea((x0_ + .02, z0_), (x1_ - .02, z1_), (172, 179, 185), 175); linea((x0_ + .02, z1_), (x1_ - .02, z0_), (134, 141, 149), 90)
    junta((0, zb - ri), (lw, zb - ri)); junta((xa - ri, zb), (xa - ri, za)); junta((xa - .02, za - ro), (lw, za - ro))
    s = 0; Sv = []
    for i, L in zip(tramos, Ls):   # desarrollo: cada tramo con su pliegue y quiebre en cruz
        Sv.append(s)
        if L > .2:
            linea((lw + .03, s + .03), (Wt - .03, s + L - .03), (170, 177, 183), 175); linea((lw + .03, s + L - .03), (Wt - .03, s + .03), (136, 143, 151), 90)
        junta((lw, s + .02), (Wt, s + .02))
        s += L
    for x_ in (lw + .012, Wt - .012): linea((x_, 0), (x_, Ht), (190, 196, 201), 200, .022)
    mz = panel('ducto', ct, ht, metal=.55, rug=.5, prof=.008)
    y = -.37
    ya, yb = y - an_d / 2, y + an_d / 2
    V = [(px, yy, pz) for yy in (ya, yb) for px, pz in perfil]; F = [list(range(n)), [n + i for i in range(n)][::-1]]
    U = [[(px, pz) for px, pz in perfil], [(px + .9, pz) for px, pz in perfil][::-1]]
    cap = [((px - X1) / Wt, pz / Ht) for px, pz in perfil]; C = [cap, cap[::-1]]
    for i, L, s in zip(tramos, Ls, Sv):
        F.append([i, n + i, n + i + 1, i + 1]); U.append([(3 + s, 0), (3 + s, an_d), (3 + s + L, an_d), (3 + s + L, 0)])
        C.append([(lw / Wt, s / Ht), (1, s / Ht), (1, (s + L) / Ht), (lw / Wt, (s + L) / Ht)])
    duc = K.pieza(V, F, mz, nombre='conducto', suave=35, uv=.75, uvs=U, cartel=C)
    bm = bmesh.new(); bm.from_mesh(duc.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(duc.data); bm.free()
    par = [((0, .74, 0), 0)]
    K.copias(duc, par)
    # brida contra el gabinete, unión a media altura y babeta en la losa
    b1 = K.caja((.035, an_d + .05, za - zb + .05), (X1 + .0175, y, (za + zb) / 2), galv, r=0, nombre='brida', detalle=1, uv=.35); K.copias(b1, par)
    b2 = K.caja((xe - xi + .03, an_d + .03, .03), ((xe + xi) / 2 - .001, y, .29), galv, r=0, nombre='brida2', detalle=0, uv=.35); K.copias(b2, par)
    bb = K.caja((xe - xi + .03, an_d + .05, .07), ((xe + xi) / 2, y, 0), base, r=0, base=True, nombre='babeta', detalle=1, uv=.35); K.copias(bb, par)

    # ---------- tablero seccionador, cañerías y manijas ----------
    yf = -D / 2
    K.caja((.20, .075, .27), (.53, yf - .036, .66), K.pintura(0x8d9196, brillo=.4), r=.012, n=1, nombre='tablero', detalle=1, uv=.7)
    K.caja((.05, .028, .09), (.53, yf - .086, .67), K.plastico(0xc22f26), r=.008, n=1, nombre='manija', detalle=0, uv=.6)
    K.cano(curvar([(.53, yf - .04, .53), (.53, yf - .04, .0)], .05), .018, galv, seg=6, tapas=False, nombre='canio_luz', detalle=0, uv=.35)
    for x, r_, m, z in ((.17, .030, negro, .34), (.27, .018, cobre, .27)):
        K.cano(curvar([(x, yf + .01, z), (x, yf - .085, z), (x, yf - .085, 0)], .065, 2), r_, m, seg=6, tapas=False, nombre='refrig', detalle=1, uv=.35)
        K.cil(r_ + .016, .016, (x, yf - .014, z), negro, eje='Y', seg=8, b=0, nombre='pasacanio', detalle=0, uv=.4)
    xp = X0 + 1.245 + .066
    for z in (.34, .98):
        K.caja((.028, .024, .11), (xp, yf - .012, ZB + z + .075), negro, r=.008, n=1, nombre='manija_puerta', detalle=0, uv=.5)

    K.vista('atras', (3.2, 3.0, 2.3), (0, 0, .7), 36)
    K.vista('calle', (-1.5, -7.5, -.8), (0, 0, .9), 22)
    K.vista('arriba', (-1.2, -1.8, 3.4), (-.27, 0, 1.4), 36)
    K.vista('conducto', (3.0, -2.2, 1.3), (.7, -.2, .5), 30)
