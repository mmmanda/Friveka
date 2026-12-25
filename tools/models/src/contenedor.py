# Contenedor de reciclaje de carga lateral: cuba trapezoidal de plástico (con tinte) con nervaduras y reborde,
# tapa abombada gris con refuerzos, barra de manija y bisagras, muñones de izaje y cuatro ruedas con horquilla.
from kit import *
from PIL import Image, ImageDraw, ImageFont

Z0, Z1 = .27, 1.09                        # paredes inclinadas de la cuba
W0, W1, D0, D1 = 2.40, 2.62, 1.60, 1.84
def interp(a, b, z): return a + (b - a) * (z - Z0) / (Z1 - Z0)
def yc(z): return interp(D0, D1, z) / 2   # media profundidad de la pared a la altura z
def xc(z): return interp(W0, W1, z) / 2
AY = math.degrees(math.atan((D1 - D0) / 2 / (Z1 - Z0)))
AX = math.degrees(math.atan((W1 - W0) / 2 / (Z1 - Z0)))
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

def centrado(d, cx, cy, t, tam, col):
    d.text((cx, cy), t, font=ImageFont.truetype(F, tam), fill=col, anchor='mm')

def reciclaje(d, cx, cy, R, col, fondo):
    """tres flechas en triángulo (símbolo universal)"""
    P = [Vector((cx + R * cos(a), cy + R * sin(a))) for a in (-pi / 2, pi / 6, 5 * pi / 6)]
    g = R * .30
    for i in range(3):
        a, b, c = P[i], P[(i + 1) % 3], P[(i + 2) % 3]
        u = (b - a).normalized(); v = (c - b).normalized()
        p0 = a + u * R * .52; p1 = b - u * R * .28; p2 = b + v * R * .28
        pts = [tuple(p0)] + bezier([(p1.x, p1.y), (b.x, b.y), (p2.x, p2.y)], 10) + [tuple(b + v * R * .50)]
        pts = [(p[0], p[1]) for p in pts]
        d.line(pts, fill=col, width=int(g), joint='curve')
        e = b + v * R * .48; n = Vector((-v.y, v.x))
        d.polygon([tuple(e + n * g * 1.05), tuple(e + v * g * 1.35), tuple(e - n * g * 1.05)], fill=col)

def etiqueta():
    W, H = 860, 580; im = Image.new('RGB', (W, H), (244, 244, 240)); d = ImageDraw.Draw(im)
    verde = (28, 116, 62)
    d.rounded_rectangle((10, 10, W - 11, H - 11), 34, outline=verde, width=14)
    reciclaje(d, W / 2, 190, 128, verde, (244, 244, 240))
    centrado(d, W / 2, 364, 'RECICLABLES', 104, verde)
    d.rounded_rectangle((34, 432, W - 35, H - 34), 20, fill=verde)
    centrado(d, W / 2, 471, 'PAPEL · CARTÓN · PLÁSTICO', 46, (255, 255, 255))
    centrado(d, W / 2, 524, 'VIDRIO · METAL', 46, (255, 255, 255))
    return im

def aviso_lateral():
    W, H = 600, 300; im = Image.new('RGB', (W, H), (244, 244, 240)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, W - 9, H - 9), 26, outline=(40, 42, 46), width=10)
    centrado(d, W / 2, 80, 'LIMPIOS Y SECOS', 54, (28, 116, 62))
    d.line((60, 135, W - 60, 135), fill=(40, 42, 46), width=6)
    centrado(d, W / 2, 188, 'NO TIRAR', 56, (176, 36, 30))
    centrado(d, W / 2, 250, 'ESCOMBROS', 56, (176, 36, 30))
    return im

def reflectivo():
    W, H = 320, 48; im = Image.new('RGB', (W, H), (236, 236, 230)); d = ImageDraw.Draw(im)
    for x in range(-H, W + H, 64): d.polygon([(x, H), (x + 32, H), (x + 32 + H, 0), (x + H, 0)], fill=(196, 40, 32))
    return im

def desplegar(K, o, n, cortes):
    """textura de la cuba en cuatro fajas continuas (una por cara): menos costuras y los niveles lejanos simplifican limpio"""
    me = o.data; uv = me.uv_layers.new(name='UVMap'); co = [v.co.copy() for v in me.vertices]; arriba = co[-n:]
    largo = [0]
    for q in range(n): largo.append(largo[-1] + (arriba[(q + 1) % n] - arriba[q]).length)
    for p in me.polygons:
        q = p.index % n; sec = sum(q >= c for c in cortes) % 4; ini = largo[cortes[sec - 1]] if sec else largo[cortes[3]]
        for li in p.loop_indices:
            v = me.loops[li].vertex_index; col = v % n
            if col != q: col = (q + 1) % n
            u = (largo[col] - ini) % largo[n]
            uv.data[li].uv = (u, co[v].z + sec * 1.05)
    K.P[o.name]['uvok'] = True

def modelo(K):
    def cuba(N):
        a = lin(0xeceeec); r = N.ruido(5, 4, .6); gr = N.ruido(170, 1, .5); z = N.xyz(N.pos())[2]
        bajo = N.mat('MULTIPLY', N.rango(z, .24, .55, 1, 0), N.rango(N.ruido(14, 4, .7), .35, .65, .25, 1))
        col = N.mezcla(N.rango(r, .35, .7, 0, .07), a, mezcla(a, (0, 0, 0), .4))
        col = N.mezcla(N.mat('MULTIPLY', bajo, .34), col, lin(0x77746c))
        col = N.mezcla(N.mat('MULTIPLY', N.borde(.008), .5), col, (1, 1, 1))
        return dict(color=col, rug=N.mat('ADD', N.rango(r, .3, .7, .38, .5), N.mat('MULTIPLY', bajo, .25)), tinte=1, relieve=gr, prof=.0003)
    plast = K.material('cuba', cuba)
    def gris(N):
        a = lin(0x50555c); r = N.ruido(4, 3, .55); g = N.ruido(200, 1, .5)
        col = N.mezcla(N.rango(r, .35, .7, 0, .025), a, mezcla(a, (0, 0, 0), .35))
        col = N.mezcla(N.mat('MULTIPLY', N.borde(.006), .16), col, mezcla(a, (1, 1, 1), .35))
        return dict(color=col, rug=.68, relieve=g, prof=.0002)
    tapa = K.material('tapa_gris', gris)
    negro = K.plastico(0x1f2124, brillo=.5)
    galva = K.metal('galvanizado')
    goma = K.goma()

    # ---------- cuba: piel única con las nervaduras en la propia malla (nacen de la pared y mueren bajo el reborde) ----------
    def aro_nervado(w, d, r, z, p):
        base = rrect(w, d, r, 4); q = [base[i * 5:i * 5 + 5] for i in range(4)]; x2, y2 = w / 2, d / 2
        def nerv(c, ancho): return (c - ancho / 2, c - ancho / 2 + .022, c + ancho / 2 - .022, c + ancho / 2), (0, p, p, 0)
        def tramo(centros, ancho, f):
            out = []
            for c in centros:
                us, ps = nerv(c, ancho); out += [f(u, v) for u, v in zip(us, ps)]
            return out
        pts = q[0] + tramo((.93, .60, -.60, -.93), .11, lambda u, v: (u, y2 + v))[:] + q[1]
        pts += tramo((.47, -.47), .12, lambda u, v: (-x2 - v, u)) + q[2]
        pts += tramo((-.93, -.60, .60, .93), .11, lambda u, v: (u, -y2 - v)) + q[3]
        pts += tramo((-.47, .47), .12, lambda u, v: (x2 + v, u))
        # los tramos que recorren la pared en sentido decreciente se ordenan al revés
        def orden(i0, n, clave): pts[i0:i0 + n] = sorted(pts[i0:i0 + n], key=clave)
        orden(5, 16, lambda t: -t[0]); orden(26, 8, lambda t: -t[1])
        return [(x, y, z) for x, y in pts]
    def cerrar(o):
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
    cu = K.loft([aro_nervado(W0 - .07, D0 - .07, .125, .240, 0), aro_nervado(W0, D0, .16, Z0, 0), aro_nervado(interp(W0, W1, .305), interp(D0, D1, .305), .161, .305, 0),
            aro_nervado(interp(W0, W1, .375), interp(D0, D1, .375), .162, .375, .030), aro_nervado(interp(W0, W1, 1.103), interp(D0, D1, 1.103), .17, 1.115, .034)],
           plast, nombre='cuba', suave=45, tapas=False)
    desplegar(K, cu, 68, (2, 23, 36, 57))
    def aro(w, d, r, z): return [(x, y, z) for x, y in rrect(w, d, r, 4)]
    K.loft([aro(W1, D1, .17, 1.103), aro(2.74, 1.94, .20, 1.116), aro(2.74, 1.94, .20, 1.168), aro(2.70, 1.90, .185, 1.184), aro(2.60, 1.80, .15, 1.196)],
           plast, nombre='reborde', suave=45, tapas=False)

    # fondo y tapa interior planos: cierran el volumen para que la sombra no tenga agujeros
    for nom, w, d, r, z in (('fondo', W0 - .07, D0 - .07, .125, .240), ('cierre', 2.60, 1.80, .15, 1.196)):
        pts = rrect(w, d, r, 4)
        if nom == 'fondo': pts = pts[::-1]
        K.pieza([(x, y, z) for x, y in pts], [tuple(range(len(pts)))], negro, nombre=nom, uv=.12)

    # ---------- etiquetas (pegadas a la pared inclinada) ----------
    z = .70
    K.cartel(etiqueta(), .88, .594, (0, -yc(z) - .011, z), (AY, 0, 0), rug=.35, uv=2.3, nombre='etiqueta')
    K.cartel(etiqueta(), .88, .594, (0, yc(z) + .011, z), (AY, 0, 180), rug=.35, uv=.7, nombre='etiqueta_atras')
    av = aviso_lateral(); z = .56
    for s in (1, -1):
        K.cartel(av, .60, .30, (s * (xc(z) + .011), 0, z), (AX, 0, 90 * s), rug=.35, uv=1.6, nombre='aviso')
    rf = K.cartel(reflectivo(), .34, .040, (1.01, -.979, 1.143), rug=.25, uv=1.2, nombre='reflectivo', detalle=1)
    K.espejo(rf, 'X')

    # ---------- tapa abombada ----------
    PERFIL = [(-.950, 1.192), (-.952, 1.252), (-.930, 1.280), (-.855, 1.308), (-.62, 1.402), (-.32, 1.485), (0, 1.526), (.22, 1.532),
              (.47, 1.508), (.72, 1.440), (.895, 1.355), (.958, 1.300), (.962, 1.192)]
    def seccion(x, f, ins, nerv=0):
        return [(x, y * (1 - ins / .96), (1.255 + (z - 1.255) * f if z > 1.255 else z) + (nerv if 3 <= i <= 10 else 0)) for i, (y, z) in enumerate(PERFIL)]
    est = [(1.400, .40, .060, 0), (1.388, .66, .028, 0), (1.358, .87, .008, 0), (1.29, .98, 0, 0),
           (.885, 1, 0, 0), (.860, 1, 0, .018), (.740, 1, 0, .018), (.715, 1, 0, 0), (.085, 1, 0, 0), (.060, 1, 0, .018)]
    aros = [seccion(-x, f, i, n) for x, f, i, n in est] + [seccion(x, f, i, n) for x, f, i, n in est[::-1]]
    t = cerrar(K.loft(aros, tapa, nombre='tapa', suave=42, uv=.95))
    # la cara de abajo de la tapa casi no se ve: una sola chapa plana con muy poca textura
    bm = bmesh.new(); bm.from_mesh(t.data); bm.normal_update(); abajo = [f for f in bm.faces if f.normal.z < -.95]
    bmesh.ops.delete(bm, geom=abajo, context='FACES'); bm.to_mesh(t.data); bm.free()
    bajo = [a[-1] for a in aros] + [a[0] for a in aros[::-1]]
    K.pieza(bajo, [tuple(range(len(bajo)))], negro, nombre='bajo_tapa', uv=.12)

    # ---------- barra de manija al frente y bisagras atrás ----------
    pts = curvar([(-.74, -.935, 1.228), (-.74, -.982, 1.228), (.74, -.982, 1.228), (.74, -.935, 1.228)], .032, 2)
    K.cano(pts, .018, galva, seg=6, nombre='manija', detalle=1, uv=.6)
    o = K.caja((.085, .030, .070), (.74, -.955, 1.228), negro, r=.008, n=1, nombre='soporte', detalle=0, uv=.6); K.espejo(o)
    o = K.cil(.026, .24, (.56, .974, 1.188), negro, eje='X', seg=8, b=.005, nombre='bisagra', detalle=0, uv=.6); K.espejo(o)

    # ---------- muñones de izaje en los costados ----------
    z = .88; x = xc(z)
    o = K.caja((.028, .28, .27), (x + .004, 0, z), galva, r=.007, n=1, rot=(0, AX, 0), nombre='placa', uv=.8); K.espejo(o)
    o = K.cil(.040, 1.385 - x, (x + .006, 0, z), galva, eje='X', seg=8, b=0, nombre='perno', detalle=1, uv=.7); K.espejo(o)
    o = K.cil(.066, .022, (1.378, 0, z), galva, eje='X', seg=10, b=.006, nombre='cabeza', detalle=0, uv=.7); K.espejo(o)
    for dy in (-.095, .095):
        for dz in (-.09, .09):
            xx = xc(z + dz) + .004 + .014
            o = K.cil(.016, .006, (xx - .002, dy, z + dz), K.metal('hierro'), eje='X', seg=8, b=.002, nombre='bulon', uv=.4); K.solo_relieve(o); K.espejo(o)

    # ---------- ruedas giratorias ----------
    X, Y = 1.00, .60
    perfil = [(.052, -.038), (.085, -.038), (.100, -.018), (.100, .018), (.085, .038), (.052, .038)]
    o = K.torno(perfil, (X, Y, .10), goma, seg=12, rot=(0, 90, 0), nombre='rueda', uv=.6, suave=50); K.espejo(o, 'X'); K.espejo(o, 'Y')
    o = K.cil(.046, .094, (X - .047, Y, .10), galva, eje='X', seg=8, b=0, nombre='maza', detalle=0, uv=.6); K.espejo(o, 'X'); K.espejo(o, 'Y')
    for dx in (-.052, .044):
        o = K.extruir([(Y - .065, .218), (Y - .030, .085), (Y, .068), (Y + .030, .085), (Y + .065, .218)], .008, (X + dx, 0, 0), galva, eje='X', r=0,
                      nombre='horquilla', detalle=1, uv=.5); K.espejo(o, 'X'); K.espejo(o, 'Y')
    o = K.caja((.150, .150, .034), (X, Y, .229), galva, r=.008, n=1, nombre='base_rueda', detalle=0, uv=.6); K.espejo(o, 'X'); K.espejo(o, 'Y')

    K.vista('frente', (0, -5.2, 1.1), (0, 0, .75), 34)
    K.vista('perfil', (5.2, 0, 1.0), (0, 0, .75), 30)
    K.vista('rueda', (2.3, -1.9, .55), (1.1, -.65, .25), 30)
    K.vista('dorso', (-2.8, 3.4, 2.3), (0, .1, .8), 36)
