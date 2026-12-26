# Ducha de departamento: receptáculo de loza, azulejos en las dos paredes (+Y y -X), mampara corrediza de vidrio
# con perfiles cromados al frente (-Y), grifería exterior de dos llaves, barral con flor y duchador de mano, y esquinero.
from kit import *
from PIL import Image, ImageDraw, ImageFont, ImageFilter

PY, PX = .438, -.438          # caras vistas de las paredes azulejadas
ZR = .110                     # borde superior del receptáculo

def modelo(K):
    K.jaula = .002; K.fuerza_ao = .25; K.ao = .12
    def fn_cromo(N):
        o = N.xyz(N.pos()); m = N.mat
        t = m('ADD', m('ADD', m('MULTIPLY', o[0], 17.), m('MULTIPLY', o[1], 23.)), m('MULTIPLY', o[2], 11.))
        s_ = m('SINE', m('ADD', t, N.ruido(9, 2, .5)))
        return dict(color=N.mezcla(N.rango(s_, -1, 1), lin(0x8a929a), lin(0xf4f6f8)), rug=N.rango(s_, -1, 1, .06, .16), metal=1)
    cromo = K.material('cromo_ducha', fn_cromo)
    negro = K.liso(0x1d2023, rug=.5)

    # ---------- azulejos: una columna de 5 piezas repetida (textura compartida) ----------
    MW, MH = .222, .995
    W_, H_ = 222, 995
    col = Image.new('RGB', (W_, H_), (176, 184, 181)); alt = Image.new('L', (W_, H_), 0); d = ImageDraw.Draw(col); da = ImageDraw.Draw(alt)
    rng = K.rng
    for i in range(1):
        for j in range(5):
            x0, y0 = i * 222, j * 199; t = rng.uniform(-4, 4)
            d.rounded_rectangle((x0 + 3, y0 + 3, x0 + 218, y0 + 195), 5, fill=(int(207 + t), int(225 + t), int(221 + t)))
            d.line((x0 + 9, y0 + 7, x0 + 212, y0 + 7), fill=(230, 240, 238), width=3)
            da.rounded_rectangle((x0 + 4, y0 + 4, x0 + 217, y0 + 194), 7, fill=255)
    alt = alt.filter(ImageFilter.GaussianBlur(2.5))
    def cargar(im, nom):
        p = os.path.join(K.out, nom); im.save(p); b = bpy.data.images.load(p); return b
    ic, ia = cargar(col, 'azulejo.png'), cargar(alt, 'azulejo_alto.png'); ia.colorspace_settings.name = 'Non-Color'
    def fn_az(N):
        uv = N.uv(); h = N.xyz(N.imagen(ia, uv, 'EXTEND')[0])[0]
        return dict(color=N.imagen(ic, uv, 'EXTEND')[0], rug=N.rango(h, 0, 1, .7, .13), relieve=h, prof=.0016)
    azul = K.material('azulejo', fn_az)
    z0, z1 = ZR, ZR + MH
    # el original va en la pared lateral, lejos de todo (si no, las sombras de los accesorios se repiten en cada copia)
    xo0, xo1 = -.216, -.216 + MW      # en coordenadas de la pared +Y; girado 90° queda en el medio de la pared -X
    uvq = [(0, 0), (1, 0), (1, 1), (0, 1)]
    S = Matrix.Translation((0, -.012, 0)) @ Matrix.Rotation(pi / 2, 4, 'Z')
    mod = K.pieza([(PX, xo0 - .012, z0 + MH), (PX, xo1 - .012, z0 + MH), (PX, xo1 - .012, z1 + MH), (PX, xo0 - .012, z1 + MH)], [(0, 1, 2, 3)], azul,
                  nombre='azulejos', uv=2.6, uvs=[[(u * MW, v * MH) for u, v in uvq]], cartel=[uvq])
    cop = K.P[mod.name]['cop']; Si = S.inverted()
    for i in range(4):
        dx = PX + i * MW - xo0
        for dz in (0, -MH):
            M = Matrix.Translation((dx, 0, dz))
            cop.append(M @ Si)                                   # pared del fondo
            if abs(PX + i * MW + .222) > .001 or dz: cop.append(S @ M @ Si)   # pared lateral (menos el original)
    # guardacantos de aluminio donde termina el azulejado y en el rincón (junta)
    alu = K.metal('aluminio', brillo=.3)
    K.caja((.012, .012, 2.1 - ZR), (-.4435, -.444, ZR), alu, r=0, base=True, nombre='canto_izq', uv=.5, detalle=0)
    K.caja((.012, .012, 2.1 - ZR), (.444, .4425, ZR), alu, r=0, base=True, nombre='canto_der', uv=.5, detalle=0)

    # ---------- receptáculo de loza ----------
    def fn_loza(N):
        a = lin(0xf3f2ee); o = N.xyz(N.pos()); r = N.ruido(5, 3, .5); m = N.mat
        c = N.mezcla(N.rango(r, .4, .7, 0, .05), a, mezcla(a, (0, 0, 0), .3))
        # antideslizante: botones en trama en el fondo
        def celda(v): return m('SUBTRACT', m('FRACT', m('ADD', m('MULTIPLY', v, 1 / .046), .5)), .5)
        cx, cy = celda(o[0]), celda(o[1]); dist = m('SQRT', m('ADD', m('MULTIPLY', cx, cx), m('MULTIPLY', cy, cy)))
        zona = m('MULTIPLY', m('LESS_THAN', m('ABSOLUTE', o[0]), .27), m('LESS_THAN', m('ABSOLUTE', m('ADD', o[1], .03)), .27))
        zona = m('MULTIPLY', zona, m('LESS_THAN', o[2], .09))
        zona = m('MULTIPLY', zona, m('GREATER_THAN', m('SQRT', m('ADD', m('POWER', m('ABSOLUTE', o[0]), 2), m('POWER', m('ABSOLUTE', m('SUBTRACT', o[1], .10)), 2))), .085))
        bot = m('MULTIPLY', N.rango(dist, .2, .3, 1, 0), zona)
        aro_ = m('MULTIPLY', m('MULTIPLY', N.rango(dist, .24, .3, 0, 1), N.rango(dist, .32, .42, 1, 0)), zona)
        c = N.mezcla(m('MULTIPLY', aro_, .45), c, lin(0x9a9d9c))
        return dict(color=c, rug=N.rango(bot, 0, 1, .13, .4), relieve=bot, prof=.003)
    loza = K.material('loza_ducha', fn_loza)

    def aro(x0, x1, y0, y1, r, z):
        return [(x, y, z) for x, y in rrect(x1 - x0, y1 - y0, r, 2, (x0 + x1) / 2, (y0 + y1) / 2)]
    A = [aro(-.446, .446, -.446, .446, .022, 0), aro(-.450, .450, -.450, .450, .026, .012),
         aro(-.450, .450, -.450, .450, .026, ZR - .016), aro(-.434, .434, -.434, .434, .020, ZR),
         aro(-.405, .388, -.374, .418, .070, ZR), aro(-.394, .377, -.363, .407, .068, ZR - .008), aro(-.378, .361, -.347, .391, .070, .062),
         aro(-.345, .330, -.315, .360, .085, .050), aro(-.050, .050, .050, .150, .048, .042)]
    rec = K.loft(A, loza, tapas=False, nombre='receptaculo', suave=40, uv=1.3)
    V = A[-1]; K.pieza(V, [tuple(range(len(V)))], loza, nombre='fondo', uv=.8)

    # desagüe: rejilla cromada
    K.torno([(.047, .0418), (.042, .0468), (0, .0470)], (0, .10, 0), cromo, seg=8, nombre='rejilla', suave=60, detalle=0, uv=1.2)
    ran = []
    for k_ in range(8):
        a = 2 * pi * k_ / 8
        ran.append(K.caja((.018, .0055, .001), (.022 * cos(a), .10 + .022 * sin(a), .0474), negro, r=0, rot=(0, 0, math.degrees(a)), nombre='ranura', detalle=1, uv=1.5))
    K.solo_relieve(*ran)

    # ---------- mampara corrediza ----------
    YM = -.405
    vid = K.vidrio(0xcfe8ee, .16)
    goma = K.goma(0x8a8f92)
    perfil = K.metal('aluminio', c=0xe4e7ea, brillo=.2, eje='Z')      # cromo liso: en perfiles largos el ruido del cromo se ve como manchas
    def barra(tam, en, nom, mat=perfil, r=0, det=3, uv=.55):
        return K.caja(tam, en, mat, r=r, n=1, nombre=nom, detalle=det, uv=uv)
    ZT = 1.925
    barra((.877, .046, .026), (.0005, YM, ZR + .013), 'riel_bajo')
    barra((.888, .050, .042), (.006, YM, ZT), 'riel_alto')
    barra((.022, .040, ZT - ZR - .046), (-.427, YM, (ZR + .026 + ZT - .021) / 2), 'jamba')
    barra((.030, .044, ZT - ZR - .006), (.435, YM, (ZR + ZT) / 2 + .002), 'parante', r=.005)
    za, zb = ZR + .026, ZT - .021
    # hoja fija (izquierda, atrás) y hoja corrediza (adelante), entreabierta
    for nom, xa, xb, y in (('fija', -.416, .030, YM + .009), ('corrediza', -.178, .268, YM - .009)):
        K.caja((xb - xa - .01, .006, zb - za - .03), ((xa + xb) / 2, y, (za + zb) / 2), vid, r=0, nombre='vidrio_' + nom)
        for z, n_ in ((za + .011, 'zocalo'), (zb - .011, 'cabezal')):
            barra((xb - xa, .014, .022), ((xa + xb) / 2, y, z), n_ + '_' + nom, r=0, det=1, uv=.5)
        for x in (xa + .007, xb - .007):
            barra((.014, .016, zb - za), (x, y, (za + zb) / 2), 'canto_' + nom, r=0, det=0, uv=.5)
    # tirador de la hoja corrediza: barral con dos apoyos
    xt, yt = .232, YM - .036
    K.cano([(xt, yt, .93), (xt, yt, 1.23)], .0085, cromo, seg=8, nombre='tirador', detalle=1, uv=.6)
    for z in (.965, 1.195):
        K.cil(.0065, .024, (xt, yt, z), cromo, eje='Y', seg=4, b=0, nombre='apoyo_tirador', detalle=0, uv=.5)

    # ---------- grifería ----------
    XG, YG, ZG = .040, .392, 1.060
    K.cano([(XG - .105, YG, ZG), (XG + .105, YG, ZG)], .019, cromo, seg=8, nombre='cuerpo_grifo', uv=.9, detalle=1)
    for sg, color in ((-1, 0xc4281f), (1, 0x1f62c4)):
        x = XG + sg * .105
        K.cil(.033, .010, (x, PY - .010, ZG), cromo, eje='Y', seg=9, b=0, nombre='roseta', detalle=1, uv=.8)
        K.cano([(x, PY - .008, ZG), (x, YG, ZG)], .015, cromo, seg=8, tapas=False, nombre='cuello', detalle=0, uv=.5)
        # volante: perfil torneado hacia el frente
        K.torno([(.020, 0), (.019, .016), (.030, .032), (.028, .050), (0, .055)],
                (x, YG + .012, ZG), cromo, seg=9, rot=(90, 0, 0), nombre='volante', suave=50, detalle=1, uv=1.0)
        K.cil(.0095, .0035, (x, YG - .044, ZG), K.liso(color, rug=.25), eje='Y', rot=(90, 0, 0), seg=4, b=0, nombre='indicador', detalle=0, uv=2)
    # transferencia en el centro
    K.cil(.013, .030, (XG, YG - .014, ZG), cromo, eje='Y', rot=(90, 0, 0), seg=6, b=0, nombre='transferencia', detalle=0, uv=.8)
    K.cano([(XG, YG - .038, ZG), (XG, YG - .040, ZG - .040)], .0055, cromo, seg=6, nombre='palanquita', detalle=0, uv=.5)

    # barral vertical + brazo + flor
    YB = .390
    camino = curvar([(XG, YB, ZG + .015), (XG, YB, 2.062), (XG, .165, 2.062), (XG, .165, 2.030)], .055, 2)
    K.cano(camino, .0125, cromo, seg=8, tapas=False, nombre='barral', uv=.7, detalle=1)
    for z in (1.24, 1.90):
        K.cano([(XG, PY, z), (XG, YB, z)], .009, cromo, seg=4, tapas=False, nombre='soporte', detalle=0, uv=.5)
        K.cil(.022, .008, (XG, PY - .008, z), cromo, eje='Y', seg=5, b=0, nombre='florón', detalle=0, uv=.6)
    def fn_flor(N):
        o = N.xyz(N.pos()); m = N.mat; dx = m('SUBTRACT', o[0], XG); dy = m('SUBTRACT', o[1], .165)
        def celda(v): return m('SUBTRACT', m('FRACT', m('ADD', m('MULTIPLY', v, 1 / .024), .5)), .5)
        cx, cy = celda(dx), celda(dy); q = m('SQRT', m('ADD', m('MULTIPLY', cx, cx), m('MULTIPLY', cy, cy)))
        R = m('SQRT', m('ADD', m('MULTIPLY', dx, dx), m('MULTIPLY', dy, dy)))
        p = m('MULTIPLY', N.rango(q, .17, .27, 1, 0), m('LESS_THAN', R, .084))
        return dict(color=N.mezcla(p, lin(0xc3c7cb), lin(0x33373a)), rug=N.rango(p, 0, 1, .28, .7), metal=N.rango(p, 0, 1, 1, 0))
    cara = K.material('flor_cara', fn_flor)
    K.torno([(.096, 2.0105), (.102, 2.018), (.040, 2.031), (.015, 2.047)],
            (XG, .165, 0), cromo, seg=16, nombre='flor', suave=35, uv=1.0, detalle=1)
    fl = next(q['o'] for q in K.P.values() if q['o'].name == 'flor')
    fl.data.materials.append(K.M[cara]['m'])
    for f in fl.data.polygons:
        if f.center.z < 2.0108: f.material_index = 1

    # corredera + duchador de mano
    ZS = 1.585
    K.cil(.020, .052, (XG, YB, ZS - .026), cromo, seg=5, b=.003, nombre='corredera', detalle=1, uv=.8)
    K.cano([(XG, YB - .012, ZS), (XG, YB - .050, ZS)], .010, cromo, seg=4, nombre='horquilla', detalle=0, uv=.5)
    p0, p1 = Vector((XG, .346, ZS - .070)), Vector((XG, .316, ZS + .075))
    eje = (p1 - p0).normalized()
    K.cano([p0, p1], .0125, cromo, seg=8, r2=.0150, nombre='mango', detalle=1, uv=.8)
    nrm = Vector((0, -.80, -.60)).normalized()
    cen = p1 + eje * .022
    rot = Vector((0, 0, 1)).rotation_difference(nrm).to_euler(); rot = tuple(math.degrees(a) for a in rot)
    K.torno([(.012, -.026), (.043, -.002), (.043, .007), (.037, .010)], cen, cromo, seg=9, rot=rot, nombre='duchador', suave=50, detalle=1, uv=1.0)
    picos = K.material('picos', lambda N: dict(color=N.mezcla(N.rango(N.celdas(130), .25, .4, 1, 0), lin(0xd8dbdd), lin(0x44484b)), rug=.35))
    V = [(.037 * cos(2 * pi * i / 12), .037 * sin(2 * pi * i / 12), .0095) for i in range(12)]
    K.pieza(V, [tuple(range(12))], picos, cen, rot, nombre='duchador_cara', uv=1.6, detalle=1)
    # flexible metálico: de la grifería al mango
    def fn_malla(N):
        o = N.xyz(N.pos()); s = N.mat('SINE', N.mat('MULTIPLY', N.mat('ADD', o[2], o[0]), 2 * pi / .012))
        return dict(color=N.mezcla(N.rango(s, -1, 1), lin(0x8f9498), lin(0xdde0e3)), rug=.3, metal=1, relieve=s, prof=.001)
    malla = K.material('flexible', fn_malla)
    tubo = bezier([(XG + .065, YG, ZG - .012), (XG + .070, YG - .01, .60), (XG + .235, .33, .55), (XG + .085, .355, 1.20), tuple(p0 - eje * .16), tuple(p0)], 11)
    K.cano(tubo, .0075, malla, seg=4, tapas=False, nombre='manguera', detalle=1, uv=.9)
    for p, q_ in ((Vector(tubo[0]), Vector(tubo[1])), (p0, p0 - eje)):
        d_ = (q_ - p).normalized()
        K.cano([p, p + d_ * .026], .0105, cromo, seg=5, tapas=False, nombre='tuerca', detalle=0, uv=.5)

    # ---------- esquinero con envases y jabón ----------
    ZE = 1.200; R = .185
    arco = [(PX + R * cos(a), PY - R * sin(a)) for a in (pi / 2 * i / 5 for i in range(6))]
    K.extruir([(PX + .002, PY - .002)] + arco[::-1], .008, (0, 0, ZE), alu, r=0, nombre='bandeja', uv=.9, detalle=1)
    K.cano([(arco[0][0], arco[0][1], ZE + .004)] + [(x, y, ZE + .038) for x, y in arco] + [(arco[-1][0], arco[-1][1], ZE + .004)], .0048, cromo, seg=4, nombre='baranda', detalle=0, uv=.6)
    F = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
    def etiqueta(fondo, tinta, titulo, sub):
        im = Image.new('RGB', (256, 192), fondo); d = ImageDraw.Draw(im)
        d.rectangle((0, 14, 256, 20), fill=tinta); d.rectangle((0, 170, 256, 176), fill=tinta)
        for txt, tam, y in ((titulo, 50, 78), (sub, 25, 132)):
            f = ImageFont.truetype(F, tam); d.text((128, y), txt, font=f, fill=tinta, anchor='mm')
        return im
    def envase(x, y, r, h, color, tapa, img):
        z = ZE + .008
        c = K.plastico(color, brillo=.25, textura=.1)
        K.torno([(r * .90, z), (r, z + .010), (r, z + h * .76), (r * .40, z + h * .92)],
                (x, y, 0), c, seg=8, nombre='envase', suave=50, detalle=1, uv=.9)
        K.cil(r * .48, h * .09, (x, y, z + h * .92), K.plastico(tapa, brillo=.3, textura=.1), seg=4, b=0, nombre='tapa_env', detalle=0, uv=.8)
        # etiqueta curva mirando al rincón opuesto
        n = 4; V = []; uvc = []; F_ = []          # mismos vértices angulares que el envase (cada 45°): no se cruzan
        for i in range(n + 1):
            a = radians(-135 + 45 * i)
            for zz in (z + h * .20, z + h * .66): V.append((x + (r + .0009) * cos(a), y + (r + .0009) * sin(a), zz))
        for i in range(n):
            F_.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1)); uvc.append([(i / n, 0), ((i + 1) / n, 0), ((i + 1) / n, 1), (i / n, 1)])
        K.pieza(V, F_, K.lamina(img, rug=.35), nombre='etiqueta', detalle=1, uv=3.0, uvs=[[(u * r * 3.14, v * h * .46) for u, v in q] for q in uvc], cartel=uvc)
    envase(PX + .048, PY - .112, .031, .215, 0x2f8f8a, 0xf1f0ea, etiqueta((240, 238, 228), (31, 105, 102), 'BRISA', 'champú'))
    envase(PX + .112, PY - .050, .028, .180, 0xe8b45a, 0x8a4b2a, etiqueta((250, 244, 226), (138, 75, 42), 'MIEL', 'enjuague'))
    jabon = K.material('jabon', lambda N: dict(color=N.mezcla(N.rango(N.ruido(22, 3, .6), .35, .68, 0, .5), lin(0x9fcfae), lin(0xc4e4cb)), rug=.38))
    K.loft([[(x, y, z) for x, y in rrect(.072 * f, .048 * f, .022 * f, 1)] for z, f in ((0, .85), (.012, 1), (.023, .78))], jabon,
           en=(PX + .122, PY - .122, ZE + .008), rot=(0, 0, 40), nombre='jabon', suave=70, detalle=0, uv=.9)

    K.vista('griferia', (.75, -.20, 1.45), (.02, .38, 1.22), 40)
    K.vista('plato', (.55, -1.0, 1.30), (-.02, -.05, .08), 40)
    K.vista('rincon', (.05, -.30, 1.62), (-.34, .36, 1.22), 36)
    K.vista('flor', (.40, -.28, 1.72), (.02, .24, 1.90), 40)
