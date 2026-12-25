# Unidad exterior de split: gabinete de chapa blanca con tapa y bandeja, boca del ventilador con rejilla real
# (aros y radios planos) sobre un ventilador de tres palas, serpentina lateral y trasera, tapa de válvulas,
# caños aislados que entran a la pared y dos ménsulas de hierro con tacos de goma.
from kit import *
from PIL import Image, ImageDraw, ImageFont

X0, X1 = -.436, .370          # caras del gabinete
Y0, Y1 = -.158, .122
Z0, Z1 = .115, .660
CX, CZ, R = -.163, .389, .222  # ventilador
BLANCO = (232, 232, 227)
PPM = 1200

def fuente(n, b=True):
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf' % ('-Bold' if b else ''), n)

def lienzo(ancho):
    im = Image.new('RGB', (int(ancho * PPM), int((Z1 - Z0) * PPM)), BLANCO); return im, ImageDraw.Draw(im)

def modelo(K):
    H = im_h = int((Z1 - Z0) * PPM)
    # ---------- caras del gabinete dibujadas (junta, tornillos, etiqueta, serpentina) ----------
    frente, d = lienzo(X1 - X0)
    def P(x, z): return ((x - X0) * PPM, (Z1 - z) * PPM)
    def rect(d, a, b, **kw): d.rectangle((a[0], a[1], b[0], b[1]), **kw)
    def tornillo(d, p, r=8): d.ellipse((p[0] - r, p[1] - r, p[0] + r, p[1] + r), fill=(120, 124, 128))
    rect(d, P(.113, .628), P(.121, .150), fill=(150, 152, 152))            # junta del panel de servicio
    for z in (.608, .170): tornillo(d, P(.349, z)); tornillo(d, P(-.412, z))
    rect(d, P(.160, .320), P(.328, .185), fill=(250, 250, 248), outline=(120, 124, 128), width=5)  # chapa de datos
    rect(d, P(.174, .304), P(.314, .288), fill=(36, 62, 96))
    for i, z in enumerate((.268, .246, .224)): rect(d, P(.174, z + .005), P(.314 - .03 * (i % 2), z - .003), fill=(105, 108, 114))
    rect(d, P(.174, .208), P(.224, .194), fill=(232, 182, 40))

    d = ImageDraw.Draw(frente)   # fondo oscuro tras el ventilador (de lejos, sin la boca, sigue leyéndose redondo)
    d.ellipse((*P(CX - R, CZ + R), *P(CX + R, CZ - R)), fill=(24, 27, 32))

    izq, d = lienzo(Y1 - Y0)   # serpentina protegida: ranuras verticales
    n = 9
    for i in range(n):
        u = .040 + i * (Y1 - Y0 - .080) / (n - 1)
        d.rounded_rectangle(((u - .0065) * PPM, .055 * PPM, (u + .0065) * PPM, H - .055 * PPM), radius=8, fill=(62, 68, 74))
    for z in (.21, .335): rect(d, (.030 * PPM, z * PPM), ((Y1 - Y0 - .030) * PPM, (z + .012) * PPM), fill=(196, 198, 196))

    der, d = lienzo(Y1 - Y0)   # lateral de servicio: persianas cortas arriba
    for i in range(6):
        z = .070 + i * .028
        d.rounded_rectangle((.055 * PPM, z * PPM, .200 * PPM, (z + .011) * PPM), radius=6, fill=(80, 85, 90))
    for p in ((.025, .030), (.255, .030), (.025, .515)): tornillo(d, (p[0] * PPM, p[1] * PPM))

    d.rounded_rectangle((.075 * PPM, .232 * PPM, .185 * PPM, .272 * PPM), radius=22, fill=(108, 113, 118))   # manija embutida
    d.rounded_rectangle((.083 * PPM, .246 * PPM, .177 * PPM, .266 * PPM), radius=11, fill=(66, 71, 77))

    atras, d = lienzo(X1 - X0)  # serpentina de aluminio
    rect(d, (.035 * PPM, .040 * PPM), ((X1 - X0 - .035) * PPM, H - .040 * PPM), fill=(128, 136, 142))
    for i in range(46):
        u = (.042 + i * .0160) * PPM; rect(d, (u, .044 * PPM), (u + .006 * PPM, H - .044 * PPM), fill=(62, 68, 76))

    imgs = []
    for nom, im in (('frente', frente), ('izq', izq), ('der', der), ('atras', atras)):
        ruta = os.path.join(K.out, nom + '.png'); im.save(ruta); imgs.append(bpy.data.images.load(ruta))

    def chapa(N):
        p = N.xyz(N.pos()); g = N.n('NewGeometry'); nn = N.xyz(g.outputs['True Normal'])
        v = N.rango(p[2], Z0, Z1); r = N.ruido(7, 4, .6, 0, N.pos()); grano = N.ruido(160, 1, .5, 0, N.pos())
        col = lin(tuple(c / 255 for c in BLANCO))
        ux = N.rango(p[0], X0, X1); uy = N.rango(p[1], Y0, Y1)
        # cada cara toma su dibujo; la izquierda se mira con Y invertida
        for img, u, masc in ((imgs[0], ux, N.mat('LESS_THAN', nn[1], -.8)), (imgs[1], N.mat('SUBTRACT', 1, uy), N.mat('LESS_THAN', nn[0], -.8)),
                             (imgs[2], uy, N.mat('GREATER_THAN', nn[0], .8)), (imgs[3], N.mat('SUBTRACT', 1, ux), N.mat('GREATER_THAN', nn[1], .8))):
            col = N.mezcla(masc, col, N.imagen(img, N.vec(u, v, 0), 'EXTEND')[0])
        junta = N.mat('MULTIPLY', N.mat('GREATER_THAN', p[2], Z0 + .024), N.mat('LESS_THAN', p[2], Z0 + .031))   # junta de la bandeja
        col = N.mezcla(N.mat('MULTIPLY', junta, N.mat('LESS_THAN', nn[1], .8)), col, lin(0x8b8e90))
        lum = N.n('RGBToBW'); N.put(lum.inputs[0], col); alto = lum.outputs[0]
        col = N.mezcla(N.rango(r, .35, .7, 0, .07), col, (.18, .17, .15))
        col = N.mezcla(N.mat('MULTIPLY', N.borde(.004), .3), col, (1, 1, 1))
        col = N.mezcla(N.mat('MULTIPLY', N.mat('LESS_THAN', nn[2], -.8), N.mat('LESS_THAN', p[2], Z0 + .012)), col, lin(0x9a9d9e))   # fondo de la bandeja
        return dict(color=col, rug=N.rango(r, .3, .7, .34, .48), relieve=N.mat('ADD', alto, N.mat('MULTIPLY', grano, .06)), prof=.003)
    cuerpo = K.material('chapa', chapa)
    blanco = K.pintura((BLANCO[0] / 255, BLANCO[1] / 255, BLANCO[2] / 255), brillo=.4, desgaste=.3, grano=.3)
    negro = K.pintura(0x2a2c30, brillo=.42, desgaste=.8)
    goma = K.goma()
    aislante = K.goma(0x25272a)

    # ---------- gabinete: bandeja, cuerpo y tapa en una sola piel ----------
    ym = (Y0 + Y1) / 2; xm = (X0 + X1) / 2; W, D = X1 - X0, Y1 - Y0
    def aro(g, z, r): return [(x, y, z) for x, y in rrect(W + 2 * g, D + 2 * g, r, 2, xm, ym)]
    aros = [aro(-.012, Z0, .018), aro(0, Z0 + .014, .026), aro(0, Z1 - .022, .026), aro(.002, Z1 - .018, .028), aro(-.004, Z1, .024)]
    o = K.loft(aros, cuerpo, nombre='gabinete', suave=50, uv=1.15)
    # desarrollo propio: el frente con más resolución; espalda (contra la pared) y fondo con menos
    capa = o.data.uv_layers.new(name='UVMap'); o.data.update()
    for f in o.data.polygons:
        nx, ny, nz = f.normal; eje = max(range(3), key=lambda i: abs(f.normal[i])); signo = f.normal[eje] > 0
        esc = (.8, .42 if ny > 0 else 1.25, .75 if nz > 0 else .5)[eje]
        for li, vi in zip(f.loop_indices, f.vertices):
            co = o.data.vertices[vi].co; u, v = [(co.y, co.z), (co.x, co.z), (co.x, co.y)][eje]
            capa.data[li].uv = (u * esc + 3 * eje + 1.5 * signo, v * esc)
    K.P[o.name]['uvok'] = True

    # ---------- ventilador ----------
    S = 512; fan = Image.new('RGB', (S, S), (17, 19, 22)); d = ImageDraw.Draw(fan); c = S / 2
    def pol(r, a): return (c + r * S / 2 * cos(a), c + r * S / 2 * sin(a))
    for k in range(3):
        a = 2 * pi * k / 3 + .35
        pala = [pol(.20, a)] + [pol(.20 + .70 * t, a - .35 * t) for t in (.25, .5, .75, 1)] + [pol(.90, a - .35 + .25 * j) for j in range(1, 6)] + [pol(.20 + .70 * t, a + .55 + .35 * t) for t in (.8, .5, .2)] + [pol(.22, a + .8)]
        d.polygon(pala, fill=(74, 81, 90)); d.line(pala[:5], fill=(126, 135, 146), width=11, joint='curve')
    d.ellipse((c - 62, c - 62, c + 62, c + 62), fill=(44, 48, 54))
    # la rejilla también en la textura, apagada: de cerca es su sombra; en los niveles lejanos sigue estando
    for r_ in (.072, .124, .176):
        q = r_ / R * S / 2; d.ellipse((c - q, c - q, c + q, c + q), outline=(150, 156, 160), width=9)
    for i in range(8): d.line([pol(.2, -(pi / 8 + 2 * pi * i / 8)), pol(1, -(pi / 8 + 2 * pi * i / 8))], fill=(150, 156, 160), width=8)
    d.ellipse((c - 58, c - 58, c + 58, c + 58), fill=(176, 180, 180))
    m_fan = K.lamina(fan, rug=.45)
    n = 24
    V = [(CX + R * cos(2 * pi * i / n), Y0 - .003, CZ + R * sin(2 * pi * i / n)) for i in range(n)]
    uvc = [(.5 + .5 * cos(2 * pi * i / n), .5 + .5 * sin(2 * pi * i / n)) for i in range(n)]
    K.pieza(V, [tuple(range(n))], m_fan, nombre='ventilador', uvs=[[(u * 2 * R, v * 2 * R) for u, v in uvc]], cartel=[uvc], uv=.9)
    # boca: aro levantado alrededor de la rejilla
    boca = K.torno([(R + .022, 0), (R + .008, .027), (R - .006, 0)], (CX, Y0 + .001, CZ), blanco, seg=n, rot=(90, 0, 0), nombre='boca', suave=50, detalle=1, uv=1.0)
    bm = bmesh.new(); bm.from_mesh(boca.data); bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if len(f.verts) > 4], context='FACES_ONLY'); bm.to_mesh(boca.data); bm.free()
    # rejilla: aros y radios planos, un poco por delante de las palas
    def anillo(r, a, y):
        V = [(CX + q * cos(2 * pi * i / n), y, CZ + q * sin(2 * pi * i / n)) for q in (r - a / 2, r + a / 2) for i in range(n)]
        F = [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)]
        if (Vector(V[n]) - Vector(V[0])).cross(Vector(V[n + 1]) - Vector(V[0])).y > 0: F = [f[::-1] for f in F]
        K.pieza(V, F, blanco, nombre='aro', detalle=0, uv=.55)
    for r_ in (.072, .124, .176): anillo(r_, .010, Y0 - .0238)
    def radio(a):
        u = Vector((cos(a), 0, sin(a))); t = Vector((-sin(a), 0, cos(a))) * .0045; o = Vector((CX, Y0 - .0228, CZ))
        return [o + u * .040 - t, o + u * (R - .003) - t, o + u * (R - .003) + t, o + u * .040 + t]
    q = K.pieza(radio(pi / 8), [(0, 1, 2, 3)], blanco, nombre='radio', detalle=1, uv=.7)
    nrm = q.data.polygons[0].normal
    if nrm.y > 0: q.data.flip_normals()
    for i in range(1, 8):
        a = 2 * pi * i / 8
        V = radio(pi / 8 + a); K.pieza(V, [(0, 1, 2, 3) if nrm.y < 0 else (3, 2, 1, 0)], blanco, nombre='radio', detalle=1, uv=.5)
    K.torno([(.048, 0), (.040, .010), (0, .012)], (CX, Y0 - .020, CZ), blanco, seg=10, rot=(90, 0, 0), nombre='centro', detalle=0, suave=50, uv=.9)

    # ---------- tapa de válvulas, caños aislados y pasamuro ----------
    K.caja((.053, .108, .165), (X1 + .0245, .036, .232), blanco, r=.012, n=1, nombre='valvulas', uv=.8)
    for x, y0, r_, zb, xf, zf in ((.4235, .062, .0165, .040, .4232, .041), (.402, .006, .0115, .078, .405, .067)):
        cam = curvar([(x, y0, .158), (x, y0, zb), (xf, .178, zf), (xf, .190, zf)], .050, 3)
        K.cano(cam, r_, aislante, seg=5, tapas=False, nombre='caño', detalle=1, uv=.6)
    K.cil(.030, .012, (.410, .178, .052), blanco, eje='Y', seg=10, b=0, nombre='pasamuro', detalle=0, uv=.6)

    # manguera de desagüe de la bandeja
    K.cano(curvar([(.175, .070, Z0 + .004), (.175, .070, .040), (.175, .190, .022)], .04, 3), .008, K.plastico(0xb9bdb9), seg=5, tapas=False, nombre='desague', detalle=0, uv=.5)

    # ---------- ménsulas de hierro: planchuela a la pared, brazo y tornapunta ----------
    XM = .270; xc = (X0 + X1) / 2
    zb = Z0 - .012
    p = K.caja((.034, .007, .300), (xc - XM, .1865, .150), negro, r=0, nombre='planchuela', detalle=1, uv=.7)
    K.copias(p, [(2 * XM, 0, 0)])
    p = K.caja((.034, .300, .012), (xc - XM, .040, zb - .006), negro, r=0, nombre='brazo', detalle=1, uv=.7)
    K.copias(p, [(2 * XM, 0, 0)])
    A, B = Vector((0, .182, .022)), Vector((0, -.072, zb - .010))
    p = K.cano([A + Vector((xc - XM, 0, 0)), B + Vector((xc - XM, 0, 0))], .01, negro, perfil=[(-.009, -.007), (.009, -.007), (.009, .007), (-.009, .007)], tapas=False, nombre='tornapunta', detalle=1, uv=.7)
    K.copias(p, [(2 * XM, 0, 0)])
    # tacos antivibración (entre brazo y bandeja)
    p = K.caja((.050, .040, .013), (xc - XM, -.085, zb + .006), goma, r=0, nombre='taco', detalle=0, uv=.6)
    K.copias(p, [(2 * XM, 0, 0), (0, .165, 0), (2 * XM, .165, 0)])

    # ---------- placa de marca (inventada), con más resolución ----------
    pl = Image.new('RGB', (376, 220), BLANCO); d = ImageDraw.Draw(pl)
    d.rounded_rectangle((4, 4, 371, 128), radius=14, fill=(26, 72, 128)); d.text((188, 68), 'ALISIO', font=fuente(88), fill=(244, 247, 250), anchor='mm')
    d.rectangle((4, 136, 371, 150), fill=(62, 156, 204)); d.text((188, 190), 'INVERTER', font=fuente(54), fill=(42, 60, 84), anchor='mm')
    K.cartel(pl, .188, .110, (.248, Y0 - .003, .535), rug=.35, uv=2.4)

    ch = Image.new('RGB', (384, 308), (248, 248, 245)); d = ImageDraw.Draw(ch)
    d.rectangle((3, 3, 380, 304), outline=(108, 112, 118), width=9)
    d.rectangle((3, 3, 380, 86), fill=(36, 62, 96)); d.text((192, 46), '3500 W', font=fuente(64), fill=(250, 250, 248), anchor='mm')
    d.text((192, 140), 'R-410A', font=fuente(72), fill=(30, 34, 40), anchor='mm')
    d.text((192, 215), '220 V 50 Hz', font=fuente(50), fill=(30, 34, 40), anchor='mm')
    d.rectangle((24, 256, 104, 286), fill=(232, 182, 40))
    for i in range(2): d.rectangle((124, 257 + 19 * i, 356 - 50 * i, 265 + 19 * i), fill=(105, 108, 114))
    K.cartel(ch, .168, .135, (.244, Y0 - .003, .2525), rug=.35, uv=2.8)

    K.vista('frente', (-.05, -2.0, .40), (-.02, 0, .35), 30)
    K.vista('canos', (1.25, -.7, .42), (.36, .03, .17), 26)
    K.vista('lateral_izq', (-1.5, -.55, .55), (-.2, 0, .34), 32)
    K.vista('abajo', (.7, -1.2, -.35), (0, 0, .3), 36)
