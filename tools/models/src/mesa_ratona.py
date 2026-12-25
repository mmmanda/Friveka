# Mesa ratona de living: tapa maciza de 5 tablas con esquinas curvas y canto perfilado, faldón arqueado, patas cónicas
# inclinadas con conteras de latón, estante de varillas torneadas; encima un libro de tapa dura y un mate con bombilla.
# Medidas: 1,40 x 0,80 x 0,53 (la tapa queda a 0,385; la boquilla de la bombilla llega a 0,53).
from kit import *
from PIL import Image, ImageDraw, ImageFont

HT = .385                       # cara superior de la tapa
GT = .036                       # grueso de la tapa
C_MAD = 0x6b4a2f


def veta(K, eje, tablas=False, contera=False):
    """nogal con anillos anchos (mismo lenguaje que la mesa de luz), legible a la distancia con textura de 256 px"""
    def f(N):
        a = lin(C_MAD)
        E = {'X': (.9, 9, 9), 'Y': (9, .9, 9), 'Z': (9, 9, .9)}[eje]; v = N.coord(E); P = N.xyz(N.pos()); t = None
        if tablas:  # cada tabla con su tono y su dibujo
            yb = N.mat('MULTIPLY', N.mat('ADD', P[1], .4), 5); t = N.n('TexWhiteNoise', noise_dimensions='1D'); N.put(t.inputs[1], N.mat('FLOOR', yb)); t = t.outputs[0]
            q = N.n('VectorMath', operation='ADD'); N.put(q.inputs[0], v); N.put(q.inputs[1], N.vec(N.mat('MULTIPLY', t, 31), N.mat('MULTIPLY', t, 57), 0)); v = q.outputs[0]
        g = N.ruido(1.0, 2, .5, 1.1, v); an = N.mat('FRACT', N.mat('MULTIPLY', g, 8))
        col = N.rampa(an, [(0, mezcla(a, (0, 0, 0), .10)), (.45, mezcla(a, (1, .78, .5), .10)), (.70, a), (.86, mezcla(a, (0, 0, 0), .34)), (1, mezcla(a, (0, 0, 0), .10))])
        col = N.mezcla(N.rango(N.ruido(.5, 3, .6, .5, v), .35, .68, 0, .5), col, mezcla(a, (0, 0, 0), .32))
        if tablas:
            col = N.mezcla(N.rango(t, 0, 1, 0, .6), col, mezcla(a, (1, .76, .48), .16))
            junta = N.mat('LESS_THAN', N.mat('ABSOLUTE', N.mat('SUBTRACT', N.mat('FRACT', yb), .5)), .485)
            col = N.mezcla(N.mat('SUBTRACT', 1.0, junta), col, mezcla(a, (0, 0, 0), .5))
        col = N.mezcla(N.mat('MULTIPLY', N.borde(.006), .35), col, mezcla(a, (1, .82, .58), .30))  # uso en los cantos
        rug = N.rango(g, .3, .7, .34, .48); met = 0
        if contera:  # regatón de latón pintado en la misma pieza que la pata (así nunca queda flotando de lejos)
            met = N.mat('LESS_THAN', P[2], .040); col = N.mezcla(met, col, lin(0xc79c4a)); rug = N.mat('ADD', rug, N.mat('MULTIPLY', met, -.14))
        return dict(color=col, rug=rug, metal=met, relieve=an, prof=.0002)
    return K.material('nogal' + K._id(eje, tablas, contera), f)


def modelo(K):
    K.fuerza_ao = .7; K.ao = .18
    tapa = veta(K, 'X', True)
    mx, mz, my = veta(K, 'X'), veta(K, 'Z'), veta(K, 'Y')
    laton = K.metal('dorado', eje='Z')
    mpata = veta(K, 'Z', contera=True)

    # ---------- tapa: planta de esquinas curvas, canto superior redondeado y rebaje inclinado por abajo ----------
    def aro(ins, z): return [(x, y, z) for x, y in rrect(1.40 - 2 * ins, .80 - 2 * ins, .15 - ins, 5)]
    perfil = [(.028, HT - GT), (.002, HT - .020), (0, HT - .008), (.008, HT)]
    aros = [aro(*p) for p in perfil]; n = len(aros[0])
    V = [p for a in aros for p in a]
    F = [(i * n + q, i * n + (q + 1) % n, (i + 1) * n + (q + 1) % n, (i + 1) * n + q) for i in range(len(aros) - 1) for q in range(n)]
    F.append(tuple((len(aros) - 1) * n + q for q in range(n)))
    K.pieza(V, F, tapa, nombre='tapa', suave=50, uv=1.3)
    K.pieza(aros[0], [tuple(range(n))[::-1]], mx, nombre='tapa_abajo', uv=.2)

    # ---------- patas cónicas abiertas hacia afuera, con contera de latón ----------
    P0, P1 = Vector((.628, .334, 0)), Vector((.566, .286, HT - GT + .004))
    def eje(z): return P0.lerp(P1, z / P1.z)
    def anillo(z, r, m=7): c = eje(z); return [(c.x + r * cos(2 * pi * i / m), c.y + r * sin(2 * pi * i / m), z) for i in range(m)]
    zs = ((0, .0145), (.040, .0176), (.315, .033), (P1.z, .030)); m = 6
    V = [p for z, r in zs for p in anillo(z, r, m)]
    F = [(i * m + q, i * m + (q + 1) % m, (i + 1) * m + (q + 1) % m, (i + 1) * m + q) for i in range(len(zs) - 1) for q in range(m)]
    U = []      # el regatón va en su propia isla de textura (borde nítido) sin separarse de la pata
    for i in range(len(zs) - 1):
        for q in range(m):
            e, du = (2.2, .5) if i == 0 else (1, 0); h = zs[i][0] * e; h1 = zs[i + 1][0] * e; w = .15 / m * e
            U.append([(du + q * w, h), (du + (q + 1) * w, h), (du + (q + 1) * w, h1), (du + q * w, h1)])
    pata = K.pieza(V, F, mpata, nombre='pata', suave=50, uv=.9, uvs=U)
    K.espejo(pata, 'X'); K.espejo(pata, 'Y')

    # ---------- faldón arqueado entre patas ----------
    zt, zc, ze = HT - GT + .002, .306, .276
    def faldon(med):
        baja = [(-med, ze), (-med + .05, ze + .007), (-med + .12, zc)]
        return [(-med, zt)] + baja + [(-x, z) for x, z in baja[::-1]] + [(med, zt)]
    za = .315; c = eje(za)
    def faja(med, mat, punto, nombre):   # solo caras visibles: exterior, interior y el arco de abajo
        pl = faldon(med); m = len(pl); V = [punto(x, z, y) for y in (-.011, .011) for x, z in pl]
        F = [tuple(range(m)), tuple(range(m, 2 * m))[::-1]] + [(i, i + m, i + 1 + m, i + 1) for i in range(m - 1)]
        o = K.pieza(V, F, mat, nombre=nombre, suave=35, uv=.85, detalle=1); o0 = Vector(punto(0, 0, 0)); ey = (Vector(punto(0, 0, 1)) - o0).normalized()
        bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); bm.normal_update()
        for i, f in enumerate(bm.faces):    # orientación explícita (malla abierta): las dos caras hacia afuera y el arco hacia abajo
            quiero = -ey if i == 0 else ey if i == 1 else Vector((0, 0, -1))
            if f.normal.dot(quiero) < 0: f.normal_flip()
        bm.to_mesh(o.data); bm.free(); return o
    largo = faja(c.x - .016, mx, lambda x, z, y: (x, -c.y + y, z), 'faldon_largo')
    K.copias(largo, [(0, 2 * c.y, 0)])
    corto = faja(c.y - .016, my, lambda x, z, y: (-c.x + y, x, z), 'faldon_corto')
    K.copias(corto, [(2 * c.x, 0, 0)])

    # ---------- estante: dos travesaños de cabecera y seis varillas torneadas ----------
    ZE = .135; c = eje(ZE)
    trav = K.cano([(-c.x, -c.y, ZE), (-c.x, c.y, ZE)], .019, my, seg=7, tapas=False, nombre='travesano', suave=75, uv=.9)
    K.copias(trav, [(2 * c.x, 0, 0)])
    xv = c.x - .008
    var = K.cano([(-xv, -.245, ZE + .006), (0, -.245, ZE + .006), (xv, -.245, ZE + .006)], .0135, mx, seg=4, tapas=False, nombre='varilla', suave=100, uv=1.0, detalle=1)
    K.copias(var, [(0, .098 * i, 0) for i in range(1, 6)])

    # ---------- libro de tapa dura (tela terracota) con etiqueta ----------
    BX, BY, GIRO = -.27, -.035, -14
    R = Matrix.Rotation(radians(GIRO), 3, 'Z')
    def lp(x, y, z): v = R @ Vector((x, y, 0)); return (BX + v.x, BY + v.y, HT + z)
    W, D = .25, .175          # ancho y fondo; el lomo queda a la izquierda
    im = Image.new('RGB', (480, 270), (238, 228, 200)); d = ImageDraw.Draw(im)
    fn = lambda s: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', s)
    d.rectangle((10, 10, 469, 259), outline=(122, 48, 34), width=10)
    d.text((240, 108), 'EL RÍO', font=fn(96), fill=(110, 40, 28), anchor='mm')
    d.text((240, 205), 'relatos', font=fn(54), fill=(110, 40, 28), anchor='mm')
    p_ = os.path.join(K.out, 'etiqueta.png'); im.save(p_); etq = bpy.data.images.load(p_)
    def libro(N):   # una sola pieza cerrada: tapas y lomo de tela, canto de hojas rehundido (aguanta bien el nivel lejano)
        P = N.xyz(N.pos()); z = N.mat('SUBTRACT', P[2], HT)
        lx = N.mat('ADD', N.mat('MULTIPLY', N.mat('SUBTRACT', P[0], BX), cos(radians(GIRO))), N.mat('MULTIPLY', N.mat('SUBTRACT', P[1], BY), sin(radians(GIRO))))
        es = N.mat('MULTIPLY', N.mat('MULTIPLY', N.mat('GREATER_THAN', z, .0052), N.mat('LESS_THAN', z, .0328)), N.mat('GREATER_THAN', lx, -W / 2 + .004))
        a = lin(0x9a3f2c); v = N.coord(); tr = N.mat('ADD', N.onda(20, 'X', .6, 1, v), N.onda(20, 'Y', .6, 1, v))
        tela = N.mezcla(N.rango(tr, .4, 1.6, .2, 0), a, mezcla(a, (0, 0, 0), .5))
        tela = N.mezcla(N.mat('MULTIPLY', N.borde(.004), .35), tela, mezcla(a, (1, .9, .8), .3))
        lomo = N.mat('LESS_THAN', N.mat('ABSOLUTE', N.mat('SUBTRACT', lx, -W / 2 + .017)), .002)
        tela = N.mezcla(lomo, tela, mezcla(a, (0, 0, 0), .35))
        hoja = N.mezcla(N.mat('LESS_THAN', N.mat('FRACT', N.mat('MULTIPLY', z, 190)), .3), lin(0xece2c8), lin(0xc4b595))
        ly = N.mat('ADD', N.mat('MULTIPLY', N.mat('SUBTRACT', P[0], BX), -sin(radians(GIRO))), N.mat('MULTIPLY', N.mat('SUBTRACT', P[1], BY), cos(radians(GIRO))))
        u = N.mat('ADD', N.mat('DIVIDE', N.mat('SUBTRACT', lx, .006), .15), .5); w = N.mat('ADD', N.mat('DIVIDE', N.mat('SUBTRACT', ly, .004), .0844), .5)
        et = N.mat('GREATER_THAN', z, .0375)
        for q in (u, w): et = N.mat('MULTIPLY', et, N.mat('MULTIPLY', N.mat('GREATER_THAN', q, 0), N.mat('LESS_THAN', q, 1)))
        col = N.mezcla(es, tela, hoja)
        return dict(color=N.mezcla(et, col, N.imagen(etq, N.vec(u, w, 0), 'EXTEND')[0]), rug=N.mat('ADD', .85, N.mat('MULTIPLY', et, -.3)))
    def nivel(z, ins):  # planta del libro; ins = rehundido de las hojas en los tres lados libres
        return [(-W / 2, -D / 2 + ins, z), (W / 2 - ins, -D / 2 + ins, z), (W / 2 - ins, D / 2 - ins, z), (-W / 2, D / 2 - ins, z)]
    aros = [nivel(z, i) for z, i in ((0, 0), (.005, 0), (.0051, .006), (.0329, .006), (.033, 0), (.038, 0))]
    V = [p for a in aros for p in a]
    F = [(i * 4 + q, i * 4 + (q + 1) % 4, (i + 1) * 4 + (q + 1) % 4, (i + 1) * 4 + q) for i in range(len(aros) - 1) for q in range(4)] + [(20, 21, 22, 23), (3, 2, 1, 0)]
    U = []      # UV propia: la tapa de arriba (con el título) lleva mucha más resolución que los cantos
    for k_, f in enumerate(F):
        if k_ >= len(F) - 2: e = 3.2 if k_ == len(F) - 2 else .25; U.append([(V[t][0] * e, V[t][1] * e + 2 * (k_ - len(F) + 2)) for t in f])
        else:
            a, b, c, d = (Vector(V[t]) for t in f); L = (b - a).length; H = (d - a).length
            U.append([(1 + k_ % 4 * .3, k_ // 4 * .05), (1 + k_ % 4 * .3 + L, k_ // 4 * .05), (1 + k_ % 4 * .3 + L, k_ // 4 * .05 + H), (1 + k_ % 4 * .3, k_ // 4 * .05 + H)])
    K.pieza(V, F, K.material('libro', libro), en=(BX, BY, HT), rot=(0, 0, GIRO), nombre='libro', suave=30, uv=2.1, uvs=U)
    # ---------- mate: calabaza forrada en cuero, virola y base de alpaca, yerba y bombilla ----------
    MX, MY = .20, -.06
    alpaca = K.metal('acero', c=0xd6d3ca, brillo=.24, eje='Z')
    en = (MX, MY, HT)
    def mate(N):    # una sola pieza torneada: base y virola de alpaca, calabaza forrada en cuero y yerba
        P = N.xyz(N.pos()); z = N.mat('SUBTRACT', P[2], HT); rad = N.mat('SQRT', N.mat('ADD', N.mat('POWER', N.mat('SUBTRACT', P[0], MX), 2), N.mat('POWER', N.mat('SUBTRACT', P[1], MY), 2)))
        yerba = N.mat('MULTIPLY', N.mat('LESS_THAN', rad, .0364), N.mat('GREATER_THAN', z, .09))
        metal = N.mat('ADD', N.mat('LESS_THAN', z, .0115), N.mat('GREATER_THAN', z, .0812), lim=True); metal = N.mat('MULTIPLY', metal, N.mat('SUBTRACT', 1.0, yerba))
        cel = N.celdas(210, 'DISTANCE_TO_EDGE'); c = lin(0x4a2a18)
        col = N.mezcla(N.rango(cel, 0, .12, .5, 0), c, mezcla(c, (0, 0, 0), .5))
        cost = N.mat('LESS_THAN', N.mat('ABSOLUTE', N.mat('SUBTRACT', z, .074)), .0016)
        col = N.mezcla(N.mat('MULTIPLY', cost, .7), col, lin(0x8a6440))
        plata = lin(0xd6d3ca); guarda = N.mat('LESS_THAN', N.mat('ABSOLUTE', N.mat('SUBTRACT', z, .091)), .0022)
        col = N.mezcla(metal, col, N.mezcla(guarda, plata, mezcla(plata, (0, 0, 0), .45)))
        r = N.ruido(150, 3, .7); v = N.rampa(r, [(.33, lin(0x3f4a1c)), (.50, lin(0x74822f)), (.66, lin(0xb1ae5e))])
        col = N.mezcla(yerba, col, v)
        return dict(color=col, rug=N.mat('ADD', N.rango(metal, 0, 1, .36, .24), N.mat('MULTIPLY', yerba, .55)), metal=metal, relieve=N.mat('MULTIPLY', yerba, r), prof=.003)
    K.torno([(.033, 0), (.035, .009), (.031, .012), (.049, .032), (.0515, .058), (.0405, .081), (.0420, .098), (.0440, .103), (.0405, .106), (.0365, .095), (0, .102)],
            en, K.material('mate', mate), seg=12, nombre='mate', suave=55, uv=1.7, detalle=1)
    # bombilla: caño curvado que sale de la yerba y termina en boquilla aplanada dorada
    pts = [(MX + .004, MY, HT + .088), (MX + .040, MY - .004, HT + .122), (MX + .056, MY - .006, HT + .140), (MX + .078, MY - .008, HT + .1415)]
    pts = curvar(pts, .020, 2)
    K.cano(pts, .0042, alpaca, seg=6, nombre='bombilla', suave=70, detalle=0, uv=1.0)
    a, b = Vector(pts[-1]), Vector(pts[-2]); t = (a - b).normalized()
    boq = [(.0068 * cos(2 * pi * i / 6), .0032 * sin(2 * pi * i / 6)) for i in range(6)]
    K.cano([a - t * .006, a + t * .017], 0, laton, perfil=boq, arriba=(0, 0, 1), nombre='boquilla', suave=50, detalle=0, uv=1.0)

    K.vista('mate', (.52, -.45, .68), (.215, -.06, .445), 26)
    K.vista('libro', (-.10, -.52, .72), (-.26, -.04, .40), 30)
    K.vista('estante', (1.35, -.85, .45), (.35, -.05, .18), 34)
    K.vista('canto', (-1.25, -.90, .62), (-.55, -.28, .33), 30)
