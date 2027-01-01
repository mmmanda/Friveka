# Frente de ascensor de palier: portal ancho de acero inoxidable abocinado, dos hojas de apertura central, indicador de piso y botonera.
# Planos en Y: portal -.138/.035 · corredera de las hojas .035/.100 (hojas .046-.084) · contramarco del lado de la cabina .100/.138
from kit import *
from PIL import Image, ImageDraw, ImageFont

LUZ, ALTO, JAMBA, CAB = .48, 2.04, .27, .36      # media luz libre, alto libre, ancho de jamba y alto de cabezal (el inglete une ambos)
Y0, Y1, Y2, Y3 = -.138, .035, .100, .138
INTER = '/usr/share/fonts/opentype/inter/Inter-%s.otf'

def modelo(K):
    K.fuerza_ao = .3
    def inox(eje, c, rug, sombra, cep_=.16):
        """acero inoxidable cepillado: rayado fino a lo largo de eje; la sombra de contacto es un degradé limpio según la posición: [(coordenada, desde, hasta, fuerza)]"""
        def f(N):
            a = lin(c); E = {'X': (.6, 60, 60), 'Z': (60, 60, .6)}[eje]; cep = N.ruido(1, 3, .6, 0, N.coord(E)); man = N.ruido(1.6, 2, .5); P = N.xyz(N.pos())
            col = N.mezcla(N.rango(cep, .3, .7, 0, cep_), a, mezcla(a, (0, 0, 0), .5))
            for q, d, h, m in sombra: v = N.mat('ABSOLUTE', P[q]) if q == 0 else P[q]; col = N.mezcla(N.mat('MULTIPLY', N.mat('POWER', N.mat('MAXIMUM', N.rango(v, d, h), 0), 2), m), col, (.012, .014, .017))
            return dict(color=col, rug=N.mat('ADD', N.rango(cep, .3, .7, rug - .04, rug + .05), N.rango(man, .35, .7, -.02, .04)), metal=1, relieve=cep, prof=.0004)
        return K.material(f'inox{eje}{c}{rug}{cep_}', f)
    pie = (2, .22, 0, .35); fondo = (1, -.075, .035, .62)
    aceroZ, aceroX = inox('Z', 0xdcdad6, .33, [pie, fondo], .26), inox('X', 0xd6d4d0, .35, [fondo], .26)
    sh = [(0, .36, .5, .62), (2, 1.80, 2.05, .6), (2, .16, 0, .5)]
    hojaZ, espejado = inox('Z', 0xcfcdc9, .26, sh, .24), inox('Z', 0xeeeceb, .09, sh, .03)
    oscuro = K.liso(0x55595c, .6, metal=.6); negro = K.plastico(0x1b1c1f, brillo=.5); alu = K.metal('aluminio', eje='X')

    def piel(A, B, mat, hacia, uv=1, vertical=True, **kw):
        """banda de chapa plegada entre dos filas de puntos; la textura sigue el plegado"""
        n = len(A); s = [0]
        for a, b in zip(A, A[1:]): s.append(s[-1] + (Vector(b) - Vector(a)).length)
        q = 2 if vertical else 0; F = [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]; V = A + B; U = [(s[i], A[i][q]) for i in range(n)] + [(s[i], B[i][q]) for i in range(n)]; nn = Vector()
        for f in F: a, b, c, d = (Vector(V[i]) for i in f); nn += (c - a).cross(d - b)
        if nn.dot(Vector(hacia)) < 0: F = [f[::-1] for f in F]
        return K.pieza(V, F, mat, uv=uv, uvs=[[U[i] for i in f] for f in F], **kw)
    def placa(w, h, r, e, img, en, b=.0012, n=3, rot=(0, 0, 0), **kw):
        """plaquita de cantos redondeados con una lámina al frente (-Y), apoyada en en.y"""
        L = {q: kw.pop(q) for q in ('rug', 'metal', 'luz') if q in kw}; mat = img if isinstance(img, str) else K.lamina(img, **L); V, U = [], []; m = 4 * (n + 1)
        aros = [(0, 0), (0, -(e - b)), (b, -e)] if b else [(0, 0), (0, -e)]
        for d, y in aros: p = rrect(w - 2 * d, h - 2 * d, r - d, n); V += [(x, y, z) for x, z in p]; U += [(x / w + .5, z / h + .5) for x, z in p]
        F = [(k * m + i, k * m + (i + 1) % m, k * m + m + (i + 1) % m, k * m + m + i) for k in range(len(aros) - 1) for i in range(m)] + [tuple(range(len(aros) * m - m, len(aros) * m))]
        return K.pieza(V, F, mat, en, rot, cartel=[[U[i] for i in f] for f in F], suave=30, **kw)

    # ---------- portal del palier: chapa plegada abocinada, unida a inglete ----------
    boca = bezier([(.098, Y0), (.050, Y0), (0, -.122), (0, -.050)], 7)
    per = [(JAMBA, Y1), (JAMBA, Y0 + .007), (JAMBA - .002, Y0 + .002), (JAMBA - .007, Y0)] + [tuple(p) for p in boca] + [(0, Y1)]
    k_ = CAB / JAMBA; jx = lambda d: -(LUZ + d); jz = lambda d: ALTO + d * k_
    def marco(perfil, hacia, uv, **kw):
        j = piel([(jx(d), y, 0) for d, y in perfil], [(jx(d), y, jz(d)) for d, y in perfil], aceroZ, hacia, uv, nombre='jamba', **kw); K.espejo(j)
        c = piel([(jx(d), y, jz(d)) for d, y in perfil], [(0, y, jz(d)) for d, y in perfil], aceroX, hacia, uv, vertical=False, nombre='cabezal', **kw); K.espejo(c)
    marco(per, (0, -1, 0), .9)
    # ---------- contramarco del lado de la cabina ----------
    marco([(0, Y2), (0, Y3 - .008), (.0025, Y3 - .0025), (.008, Y3), (JAMBA - .007, Y3), (JAMBA - .002, Y3 - .002), (JAMBA, Y3 - .007), (JAMBA, Y2)], (0, 1, 0), .6)
    # ---------- corredera (hueco por donde pasan las hojas) ----------
    zt = ALTO + .06
    for y, h in ((Y1, 1), (Y2, -1)): p = piel([(-LUZ, y, 0), (-LUZ - JAMBA, y, 0)], [(-LUZ, y, zt), (-LUZ - JAMBA, y, zt)], oscuro, (0, h, 0), .25, nombre='guia', detalle=1); K.espejo(p)
    K.caja((1.494, Y2 - Y1 + .004, 2.398 - zt), (0, (Y1 + Y2) / 2, zt), oscuro, r=0, base=True, nombre='operador', uv=.25)
    # ---------- umbral de aluminio con ranura guía y estrías ----------
    pu = [(-.108, 0), (-.100, .010), (-.095, .012), (.040, .012), (.042, .003), (.088, .003), (.090, .012), (.131, .012), (.133, 0)]
    piel([(-.746, y, z) for y, z in pu], [(.746, y, z) for y, z in pu], alu, (0, 0, 1), .8, vertical=False, nombre='umbral', suave=30)
    es = piel([(-LUZ, y, z) for y, z in ((-.084, .012), (-.080, .0145), (-.076, .012))], [(LUZ, y, z) for y, z in ((-.084, .012), (-.080, .0145), (-.076, .012))], alu, (0, 0, 1), .8, vertical=False, nombre='estria', suave=20, detalle=0); K.copias(es, [(0, .022 * i, 0) for i in range(1, 6)])
    # ---------- barrera infrarroja de seguridad en el canto del contramarco ----------
    p = piel([(-LUZ, .106, 0), (-LUZ + .006, .108, 0), (-LUZ + .006, .126, 0), (-LUZ, .128, 0)], [(-LUZ, .106, 1.86), (-LUZ + .006, .108, 1.86), (-LUZ + .006, .126, 1.86), (-LUZ, .128, 1.86)], negro, (1, 0, 0), .5, nombre='barrera', detalle=1); K.espejo(p)

    # ---------- indicador de piso (uno al palier y el mismo hacia la cabina) ----------
    W, H = 720, 216; im = Image.new('RGB', (W, H), 0x0a0807); d = ImageDraw.Draw(im); amb = (255, 150, 34)
    f = ImageFont.truetype(INTER % 'Bold', 168); d.text((430, H / 2 + 2), 'PB', font=f, fill=amb, anchor='mm'); d.polygon([(130, 148), (230, 148), (180, 62)], fill=amb)
    zi = 2.235; b = placa(.40, .136, .022, .006, espejado, (0, Y0, zi), b=.002, nombre='bisel', uv=.9); l = placa(.36, .108, .012, .0055, im, (0, Y0 - .006, zi), b=0, n=2, nombre='visor', uv=3.2, rug=.12, luz=1)
    for o in (b, l): K.copias(o, [((0, 0, 0), 180)])

    # ---------- botonera de palier ----------
    xb, zb, ph = LUZ + .185, 1.06, .30; e = 4; W, H = 120 * e, 300 * e; im = Image.new('RGB', (W, H), (176, 180, 183)); d = ImageDraw.Draw(im); tinta = (38, 40, 44)
    
    for z, q in ((.070, -1), (-.005, 1)): cx, cz = W / 2, (ph / 2 - z) * 1000 * e; d.ellipse((cx - 23 * e, cz - 23 * e, cx + 23 * e, cz + 23 * e), fill=(255, 246, 226)); d.ellipse((cx - 16 * e, cz - 16 * e, cx + 16 * e, cz + 16 * e), fill=(24, 25, 29))
    placa(.12, ph, .014, .004, im, (xb, Y0, zb), b=.0015, n=2, nombre='botonera', uv=1.6, rug=.3, metal=1)
    im = Image.new('RGB', (800, 180), (22, 23, 26)); ImageDraw.Draw(im).text((400, 92), 'LLAMADA', font=ImageFont.truetype(INTER % 'Bold', 150), fill=(240, 240, 236), anchor='mm'); K.cartel(im, .096, .0216, (xb, Y0 - .0046, zb + .124), nombre='rotulo', uv=8, rug=.4, detalle=1)
    im = Image.new('RGB', (256, 256), (20, 21, 24)); d = ImageDraw.Draw(im); d.ellipse((4, 4, 252, 252), fill=(255, 246, 226)); d.ellipse((30, 30, 226, 226), fill=(24, 25, 29)); d.polygon([(70, 164), (186, 164), (128, 72)], fill=(255, 246, 226))
    R = .0225; A = 16; yb = Y0 - .004; V, F, U = [], [], []
    for r, y in ((R, -.0015), (R * .82, -.0042)): V += [(r * cos(2 * pi * i / A), y, r * sin(2 * pi * i / A)) for i in range(A)]
    F = [(i, (i + 1) % A, A + (i + 1) % A, A + i) for i in range(A)] + [tuple(range(A, 2 * A))]; U = [(v[0] / R / 2 + .5, v[2] / R / 2 + .5) for v in V]
    z1, z2 = zb + .070, zb - .005; t = K.pieza(V, F, K.lamina(im, rug=.25, luz=1), (xb, yb, z1), nombre='tecla', cartel=[[U[i] for i in q] for q in F], uv=5, suave=50, detalle=1)
    K.P[t.name]['cop'].append(Matrix.Translation((xb, 0, z2)) @ Euler((0, pi, 0)).to_matrix().to_4x4() @ Matrix.Translation((-xb, 0, -z1)))
    a = K.torno([(R + .007, 0), (R + .006, .003), (R + .002, .0045), (R, .0015)], (xb, yb, z1), K.metal('cromo'), A, rot=(90, 0, 0), nombre='aro', uv=1.2, detalle=1); K.copias(a, [(0, 0, z2 - z1)])
    K.torno([(.0125, 0), (.0115, .0032), (.0045, .0038), (.004, .0008), (0, .0008)], (xb, yb, zb - .112), K.metal('cromo'), 12, rot=(90, 0, 0), nombre='llavin', uv=2, detalle=0)

    # ---------- cartel de evacuación ----------
    im = Image.new('RGB', (480, 640), (246, 246, 243)); d = ImageDraw.Draw(im); rojo = (196, 30, 34); d.rectangle((0, 0, 480, 300), fill=rojo); bl = (250, 250, 248)
    d.polygon([(90, 252), (90, 210), (165, 210), (165, 165), (240, 165), (240, 120), (315, 120), (315, 75), (390, 75), (390, 252)], fill=bl); d.line([(100, 150), (225, 62)], fill=bl, width=20)
    d.polygon([(78, 118), (134, 182), (66, 190)], fill=bl)
    for z, t, s in ((362, 'INCENDIO:', 76), (460, 'USE LA', 92), (560, 'ESCALERA', 84)): d.text((240, z), t, font=ImageFont.truetype(INTER % 'Bold', s), fill=(28, 28, 30) if z > 400 else rojo, anchor='mm')
    placa(.12, .16, .008, .003, im, (xb, Y0, 1.42), b=.001, n=2, nombre='evacuacion', uv=6, rug=.45)

    # ---------- hojas corredizas ----------
    ym = .065; e = .019; FA, FB = -.155, -.095 # franja espejada
    for lado, nom in ((-1, 'hoja_i'), (1, 'hoja_d')):
        K.parte(nom); z0, z1 = .006, 2.056
        def tramo(p, mat, uv=1, **kw):
            p = [(-lado * x, ym + y) for x, y in p]; o = piel([(x, y, z0) for x, y in p], [(x, y, z1) for x, y in p], mat, (0, -1, 0), uv, suave=30, **kw)
            K.P[o.name]['cop'].append(Matrix.Translation((0, 2 * ym, 0)) @ Matrix.Diagonal((1, -1, 1, 1))) # la cara de la cabina es la misma chapa reflejada
        tramo([(-.5, 0), (-.5, -e + .005), (-.4985, -e + .0015), (-.495, -e), (FA, -e)], hojaZ, nombre='hoja')
        tramo([(FA, -e), (FA + .003, -e + .0025), (FB - .003, -e + .0025), (FB, -e)], espejado, .7, nombre='franja')
        tramo([(FB, -e), (-.0125, -e), (-.0075, -e + .0015), (-.006, -e + .005)], hojaZ, nombre='canto')
        tramo([(-.006, -e + .005), (-.0005, -e + .007), (-.0005, 0)], negro, .5, nombre='burlete', detalle=1)
        K.caja((.49, 2 * e - .004, .004), (lado * .252, ym, z1 - .006), oscuro, r=0, base=True, nombre='tapa', uv=.2, detalle=0)
    K.parte('base')
    K.vista('jugador de frente', (.15, -2.9, 1.6), (0, 0, 1.2), 50)
    K.vista('botonera y cartel', (.50, -.95, 1.45), (.655, -.138, 1.22), 34)
    K.vista('indicador', (-.45, -1.2, 1.75), (0, -.138, 2.2), 32)
    K.vista('desde la cabina', (.35, 1.5, 1.5), (0, .1, 1.15), 72)
