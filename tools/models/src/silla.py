# Silla de casco plástico con patas de caño. MODELO DE REFERENCIA del taller: marca el nivel de terminación.
# Casco de una sola pieza (piel delantera + trasera + labio redondeado + ranura de agarre en la propia malla),
# bastidor de caño que copia la panza del asiento, chapitas de fijación, remaches del color del casco y regatones.
from kit import *
from PIL import Image, ImageDraw, ImageFilter, ImageChops

LINEA = [(-.196, .418), (-.183, .445), (-.13, .456), (-.03, .444), (.06, .440), (.118, .462), (.146, .53), (.163, .64), (.180, .76), (.194, .878)]
ANCHO = [(0, .184), (.18, .193), (.40, .186), (.56, .170), (.72, .176), (.88, .178), (1, .174)]
RI, ESP, LABIO = .0035, .003, .0046   # inglete del labio, media pared, media pared en el borde

def modelo(K):
    cano = K.pintura(0x2a2c30, brillo=.34, desgaste=.7)
    goma = K.goma()

    # ---------- línea media del casco (perfil Y-Z) por longitud de arco ----------
    linea = suave(LINEA, 8); largo = [0]
    for a, b in zip(linea, linea[1:]): largo.append(largo[-1] + hypot(b[0] - a[0], b[1] - a[1]))
    L = largo[-1]
    def interp(tabla, x):
        if x <= tabla[0][0]: return tabla[0][1]
        for (a, va), (b, vb) in zip(tabla, tabla[1:]):
            if x <= b: return va + (vb - va) * (x - a) / (b - a if b > a else 1)
        return tabla[-1][1]
    TY = [(s, p[0]) for s, p in zip(largo, linea)]; TZ = [(s, p[1]) for s, p in zip(largo, linea)]; anchos = suave(ANCHO, 8)
    RF, RT = .050, .070  # esquinas redondeadas adelante y arriba
    def medio(s):
        w = interp(anchos, s / L)
        for d, r in ((s, RF), (L - s, RT)):
            if d < r: w -= r - sqrt(max(0, r * r - (r - d) ** 2))
        return w
    def punto(x, s):
        v = max(0, min(1, s / L)); q = x / interp(anchos, v); asiento = max(0, min(1, (.60 - v) / .16)); resp = 1 - asiento
        arriba = max(0, (v - .84) / .16) ** 2
        return Vector((x, interp(TY, s) - .034 * resp * q * q, interp(TZ, s) + .016 * asiento * q * q * min(1, v / .06) - .007 * arriba * q * q))
    def normal(x, s):
        e = .004; a = punto(x + e, s) - punto(x - e, s); b = punto(x, min(L, s + e)) - punto(x, max(0, s - e)); return a.cross(b).normalized()
    def cara(x, s, h): return punto(x, s) + normal(x, s) * h
    def s_de_y(y): return min((abs(p[0] - y), s) for p, s in zip(linea, largo) if p[1] < .475)[1]
    s_ran = min((abs(p[1] - .806), s) for p, s in zip(linea, largo))[1]

    A_, R_ = .054, .0125  # media ranura y radio de sus puntas
    # ---------- mapa de molde en coordenadas del casco (x, s): R = relieve, G = zona de uso, B = sombra de encastre ----------
    AX = .21; PX = 1600; AN, AL = int(2 * AX * PX), int(L * PX)
    def P2(x, s): return ((x + AX) * PX, AL - s * PX)
    INS = .021; cont = []
    def arco(cx, cs, r, a0, a1): return [(cx + r * cos(a0 + (a1 - a0) * i / 10), cs + r * sin(a0 + (a1 - a0) * i / 10)) for i in range(11)]
    lado_d = [(medio(s) - INS, s) for s in [RF + (L - RT - RF) * i / 40 for i in range(41)]]
    cont += arco(medio(RF) - RF, RF, RF - INS, -pi / 2, 0) + lado_d[1:-1] + arco(medio(L - RT) - RT, L - RT, RT - INS, 0, pi / 2)
    cont += [(-x, s) for x, s in cont[::-1]]
    aro = [(x, s_ran + z) for x, z in rrect(2 * A_ + .025, 2 * R_ + .025, R_ + .0122, 8)]
    remaches = [(x, s_de_y(y)) for x in (-.095, .095) for y in (-.085, .062)]
    lineas = Image.new('L', (AN, AL), 0); d = ImageDraw.Draw(lineas)
    for pts in (cont, aro):
        q = [P2(*p) for p in pts]; d.line(q + q[:2], fill=255, width=int(.0075 * PX), joint='curve')
    for x, s_ in remaches:
        a, b = P2(x, s_); r_ = .0095 * PX; d.ellipse((a - r_, b - r_, a + r_, b + r_), fill=255)
    alto = lineas.filter(ImageFilter.GaussianBlur(.0022 * PX))
    halo = ImageChops.subtract(lineas.filter(ImageFilter.MaxFilter(int(.006 * PX) | 1)).filter(ImageFilter.GaussianBlur(.0025 * PX)), alto)
    uso = Image.new('L', (AN, AL), 0); d = ImageDraw.Draw(uso)
    for sc_, rx, rs in ((s_de_y(-.035), .095, .075), (s_ran - .19, .085, .070)):
        a, b = P2(0, sc_); d.ellipse((a - rx * PX, b - rs * PX, a + rx * PX, b + rs * PX), fill=255)
    uso = uso.filter(ImageFilter.GaussianBlur(.028 * PX))
    # dos mitades: izquierda = cara de sentarse (con roce), derecha = dorso (sin roce)
    doble = Image.new('RGB', (2 * AN, AL), 0); doble.paste(Image.merge('RGB', (alto, uso, halo)), (0, 0)); doble.paste(Image.merge('RGB', (alto, Image.new('L', (AN, AL), 0), halo)), (AN, 0))
    ruta = os.path.join(K.out, 'molde.png'); doble.save(ruta)
    mapa = bpy.data.images.load(ruta); mapa.colorspace_settings.name = 'Non-Color'
    def plast(N):
        a = lin(0xebebe9); uv = N.xyz(N.uv()); r = N.ruido(9, 3, .55); grano = N.ruido(150, 1, .5)
        m = N.xyz(N.imagen(mapa, N.vec(N.mat('DIVIDE', N.mat('ADD', uv[0], AX), 4 * AX), N.mat('DIVIDE', uv[1], L), 0), 'EXTEND')[0])
        roce = N.mat('MULTIPLY', m[1], N.rango(N.ruido(38, 4, .65), .35, .65, .35, 1))
        col = N.mezcla(N.rango(r, .35, .7, 0, .06), a, mezcla(a, (0, 0, 0), .4))
        col = N.mezcla(N.mat('MULTIPLY', roce, .75), col, (1, 1, 1))
        col = N.mezcla(N.mat('MULTIPLY', m[0], .55), col, (1, 1, 1))
        col = N.mezcla(N.mat('MULTIPLY', m[2], .55, lim=True), col, mezcla(a, (0, 0, 0), .45))
        rug = N.mat('SUBTRACT', N.rango(r, .3, .7, .43, .53), N.mat('ADD', N.mat('MULTIPLY', roce, .13), N.mat('MULTIPLY', m[0], .10)))
        return dict(color=col, rug=rug, tinte=1, relieve=N.mat('ADD', m[0], N.mat('MULTIPLY', grano, .09)), prof=.0022)
    casco = K.material('casco', plast)

    # ---------- malla del casco: filas (s) y columnas (x) que rodean la ranura ----------
    filas = [0, RF * .095, RF * .22, RF * .412, RF * .691, RF, .078, .115, .160, .205, .250, .290, .322, .350, .378, .406, .440, .485, .535, s_ran - .05,
             s_ran - R_, s_ran - R_ * .707, s_ran, s_ran + R_ * .707, s_ran + R_, L - RT * .691, L - RT * .412, L - RT * .2, L - RT * .075, L]
    filas = sorted(filas)
    banda = [j for j, s in enumerate(filas) if abs(s - s_ran) <= R_ + 1e-6]; j0, j1 = banda[0], banda[-1]
    V, idx = [], {}
    def vert(p): V.append(tuple(p)); return len(V) - 1
    NC = 4  # columnas por lado: 0, borde de ranura, 2 intermedias, borde
    def columnas(j):
        s = filas[j]; w = medio(s); hx = A_ - R_ + (sqrt(max(0, R_ * R_ - (s - s_ran) ** 2)) if j0 <= j <= j1 else 0)
        der = [0, hx, hx + (w - hx) * .42, hx + (w - hx) * .80, w]
        return [-x for x in der[:0:-1]] + der
    X = [columnas(j) for j in range(len(filas))]; nf, nc = len(filas), 2 * NC + 1
    # dirección "hacia afuera" (en el plano x,s) de cada punto del contorno exterior y de la ranura
    def fuera(i, j):
        x, s = X[j][i], filas[j]
        for r, sc_, sg in ((RF, RF, -1), (RT, L - RT, 1)):
            if (s - sc_) * sg >= -1e-9 and i in (0, nc - 1):
                cx = (interp(anchos, s / L) - r) * (1 if x > 0 else -1); v = Vector((x - cx, s - sc_)); return v.normalized()
        if j in (0, nf - 1): return Vector((0, -1 if j == 0 else 1))
        if i in (0, nc - 1): return Vector((1 if x > 0 else -1, 0))
        return None
    def fuera_ran(i, j):  # en la ranura, "afuera" del plástico es hacia el hueco
        x, s = X[j][i], filas[j]; cx = max(-(A_ - R_), min(A_ - R_, x)); v = Vector((cx - x, s_ran - s))
        if abs(x) < A_ - R_ - 1e-6: v = Vector((0, 1 if j == j0 else -1))
        return v.normalized()
    ranura_loop = [(NC - 1 + k, j0) for k in range(3)] + [(NC + 1, j) for j in range(j0 + 1, j1)] + [(NC + 1 - k, j1) for k in range(3)] + [(NC - 1, j) for j in range(j1 - 1, j0, -1)]
    borde_loop = [(i, 0) for i in range(nc)] + [(nc - 1, j) for j in range(1, nf)] + [(i, nf - 1) for i in range(nc - 2, -1, -1)] + [(0, j) for j in range(nf - 2, 0, -1)]
    DIR = {p: fuera(*p) for p in borde_loop}; DIR.update({p: fuera_ran(*p) for p in ranura_loop})
    hueco = lambda i, j: NC - 1 <= i < NC + 1 and j0 <= j < j1  # celda (i,j) vacía
    usados = {(i + a, j + b) for j in range(nf - 1) for i in range(nc - 1) if not hueco(i, j) for a in (0, 1) for b in (0, 1)}
    par = {}
    for j in range(nf):
        for i in range(nc):
            if (i, j) not in usados: continue
            x, s = X[j][i], filas[j]; d = DIR.get((i, j)); h = ESP
            if d is not None: x, s, h = x - d.x * RI, s - d.y * RI, LABIO
            idx[i, j, 1] = vert(cara(x, s, h)); idx[i, j, -1] = vert(cara(x, s, -h)); par[i, j] = (x, s)
    F, U, C = [], [], []
    for j in range(nf - 1):
        for i in range(nc - 1):
            if hueco(i, j): continue
            q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            F.append([idx[a, b, 1] for a, b in q]); U.append([par[p] for p in q]); C.append([par[p] for p in q])
            F.append([idx[a, b, -1] for a, b in q[::-1]]); U.append([(.50 - par[p][0], par[p][1]) for p in q[::-1]]); C.append([(par[p][0] + 2 * AX, par[p][1]) for p in q[::-1]])
    # labio redondeado: dos anillos intermedios sobre el contorno real
    def labio_loop(loop, u0):
        med = []
        for i, j in loop:
            x, s = X[j][i], filas[j]; med.append((vert(cara(x, s, LABIO * .55)), vert(cara(x, s, -LABIO * .55))))
        ac = 0; m = len(loop); tramo = 0; base = 0
        for k in range(m):
            a, b = loop[k], loop[(k + 1) % m]; d = hypot(X[b[1]][b[0]] - X[a[1]][a[0]], filas[b[1]] - filas[a[1]])
            if ac - base > .34: tramo += 1; base = ac
            u = u0 + tramo * .03; va, vb = ac - base, ac - base + d; ac += d
            ra = [idx[a + (1,)], med[k][0], med[k][1], idx[a + (-1,)]]; rb = [idx[b + (1,)], med[(k + 1) % m][0], med[(k + 1) % m][1], idx[b + (-1,)]]
            for t in range(3):
                F.append([ra[t], rb[t], rb[t + 1], ra[t + 1]]); U.append([(u + .007 * t, va), (u + .007 * t, vb), (u + .007 * (t + 1), vb), (u + .007 * (t + 1), va)]); C.append([(-AX, 0)] * 4)
    labio_loop(borde_loop, .74); labio_loop(ranura_loop, .93)
    c = K.pieza(V, F, casco, nombre='casco', suave=80, uvs=U, cartel=C)
    bm = bmesh.new(); bm.from_mesh(c.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(c.data); bm.free()

    # ---------- bastidor: dos caballetes de caño doblado que copian la panza + travesaños soldados ----------
    r = .0105; XL = .150
    def panza(x, y): s = s_de_y(y); return punto(x, s).z - ESP - .0004
    def partir_uv(o, paso=.34):  # el caño largo en tramos de textura, para no desperdiciar espacio
        l = o.data.uv_layers['UVMap']
        for p in o.data.polygons:
            li = list(p.loop_indices); v = sum(l.data[i].uv[1] for i in li) / len(li)
            if v > 8: continue
            k = int(v / paso)
            for i in li: l.data[i].uv = (l.data[i].uv[0] + k * .08, l.data[i].uv[1] - k * paso)
    ys = [-.128, -.075, -.015, .045, .096]
    camino = [(.186, -.187, .012)] + [(XL + (.002 if y in (ys[0], ys[-1]) else 0), y, panza(XL, y) - r + .0012) for y in ys] + [(.184, .187, .012)]
    doblado = curvar(camino[:3], .042, 4)[:-1] + camino[2:-2] + curvar(camino[-3:], .042, 4)[1:]
    lado = K.cano(doblado, r, cano, seg=8, nombre='caballete', uv=.55); partir_uv(lado); K.espejo(lado)
    for y in (-.085, .062):
        zc = panza(0, y) - .0085 + .0006
        K.cano([(-XL, y, zc), (XL, y, zc)], .0085, cano, seg=8, tapas=False, nombre='travesano', detalle=1, uv=.55)
        # chapitas de fijación por debajo (los remaches de arriba van en el mapa de molde)
        p = K.caja((.030, .024, .0075), (.095, y, panza(.095, y) - .0032), cano, r=0, nombre='chapita', detalle=0, uv=.4); K.espejo(p)

    # ---------- regatones de goma: siguen la inclinación de la pata y apoyan planos ----------
    for pie, codo in ((camino[0], camino[1]), (camino[-1], camino[-2])):
        P0 = Vector(pie); d = (Vector(codo) - P0).normalized(); P0 = P0 - d * (P0.z / d.z); eje = d / d.z
        ex = Vector((0, 1, 0)).cross(d).normalized(); ey = d.cross(ex)
        aros = []
        for z, rr, plano in ((0, .0122, True), (.0045, .0136, False), (.026, .0130, False), (.030, .0108, False)):
            cen = P0 + eje * z
            aros.append([cen + (Vector((cos(a), sin(a), 0)) if plano else ex * cos(a) + ey * sin(a)) * rr for a in (2 * pi * i / 8 for i in range(8))])
        p = K.loft(aros, goma, nombre='regaton', detalle=1, uv=.45, suave=50); K.espejo(p)

    K.vista('perfil', (1.9, 0, .55), (0, 0, .46), 30)
    K.vista('union', (1.0, -.25, .20), (0, 0, .42), 30)
    K.vista('ranura', (.28, -.55, 1.05), (0, .12, .72), 36)
    K.vista('dorso', (-.55, .85, 1.0), (0, .06, .60), 40)
