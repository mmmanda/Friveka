# Ventana de casa: marco de madera marrón con dintel moldurado, dos hojas de abrir con vidrio repartido en cuarterones,
# alféizar de ladrillos a sardinel y dos postigos verdes de tablillas abiertos contra la pared, con pomelas de hierro,
# pasadores y trabas. Mismo oficio que ventana.py: perfiles a inglete, piezas reflejadas o repetidas (comparten textura),
# vidrio dibujado (opaco) y nivel lejano armado a mano. La pared está en y=+AF.
from kit import *
from PIL import Image, ImageDraw, ImageFilter

AF = .100
MW, Z0, ZD = .535, .090, 1.330               # medio marco, apoyo sobre el alféizar y bajo del dintel
FM = .014                                    # cara del marco
XI, ZI0, ZI1 = .475, .135, 1.280             # luz del marco (cada hoja mide XI de ancho)
HY, VY = .030, .050                          # cara de las hojas y vidrio
PB, PBz = .052, .078                         # parante y zócalo de hoja
PX0, PX1, PZ0, PZ1 = .550, 1.075, .100, 1.325  # postigo
PY = .060                                    # cara del postigo
ST = .062                                    # parante del postigo
ZM0, ZM1 = .575, .645                        # travesaño del medio del postigo
ZB, ZA = .190, 1.258                         # arriba del travesaño de abajo, bajo el de arriba
LEJOS = Vector((4.0, 0, 0))

class Lugares(list):
    """lugares donde se exporta una pieza, reemplazando a la original (para hornear el nivel lejano apartado)"""
    def __iter__(s): return iter(())
    def __radd__(s, otra): return [s[i] for i in range(len(s))]
class Niveles(tuple):
    """detalle= con la lista exacta de niveles en que se ve la pieza"""
    def __ge__(s, n): return n in s
CERCA, CM, MEDIO, LEJANO, TODOS = Niveles((0,)), Niveles((0, 1)), Niveles((1,)), Niveles((2,)), Niveles((0, 1, 2))
S = Matrix.Diagonal((-1, 1, 1, 1))
def T(x, y=0, z=0): return Matrix.Translation((x, y, z))

def barrido(K, perfil, estaciones, mat, nombre, inv=False, uv=1.0, det=CM, suave=38, comp=1.0):
    """une un perfil 2D pasando por estaciones (funciones punto2D -> 3D). Cada tramo tiene su isla de textura."""
    L = [0]
    for a, b in zip(perfil, perfil[1:]): L.append(L[-1] + hypot(b[0] - a[0], b[1] - a[1]))
    n = len(perfil); V = [e(p) for e in estaciones for p in perfil]; F, U = [], []
    for j in range(len(estaciones) - 1):
        eje = (Vector(V[(j + 1) * n]) - Vector(V[j * n])).normalized()
        for i in range(n - 1):
            a, b = j * n + i, (j + 1) * n + i
            f = (a, a + 1, b + 1, b) if inv else (a, b, b + 1, a + 1); F.append(f)
            U.append([(L[k % n] + j * .3, (Vector(V[k]) - Vector(V[j * n])).dot(eje) * comp) for k in f])
    return K.pieza(V, F, mat, uvs=U, nombre=nombre, suave=suave, detalle=det, uv=uv)

def anillo(x0, x1, z0, z1, abajo=None):
    """estaciones de un rectángulo a inglete: perfil (u hacia adentro, y). abajo: ancho distinto para el zócalo"""
    k = (abajo or 1)
    return [lambda p: (x1 - p[0], p[1], z1 - p[0]), lambda p: (x0 + p[0], p[1], z1 - p[0]), lambda p: (x0 + p[0], p[1], z0 + p[0] * k),
            lambda p: (x1 - p[0], p[1], z0 + p[0] * k), lambda p: (x1 - p[0], p[1], z1 - p[0])]

def plano(K, pts, mat, nombre, uv=1.0, det=CM, uvs=None, cartel=None):
    u = uvs or [(p[0] + p[1], p[2] + p[1]) for p in pts]
    return K.pieza(pts, [tuple(range(len(pts)))], mat, uvs=[u], cartel=[cartel] if cartel else None, nombre=nombre, detalle=det, uv=uv)

def frente(K, x0, x1, z0, z1, y, mat, nombre, uv=1.0, det=CM):
    return plano(K, [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], mat, nombre, uv, det)

def boton(K, en, w, h, f, mat, nombre, det=CERCA, c=None, uv=.8):
    """pieza chica apoyada en una cara que mira al frente: frente achaflanado y cuatro cantos (10 triángulos)"""
    x, y, z = en; a, b = w / 2, h / 2; c = min(w, h) * .2 if c is None else c
    V = [(x - a, y, z - b), (x + a, y, z - b), (x + a, y, z + b), (x - a, y, z + b), (x - a + c, y - f, z - b + c), (x + a - c, y - f, z - b + c), (x + a - c, y - f, z + b - c), (x - a + c, y - f, z + b - c)]
    F = [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return K.pieza(V, F, mat, uvs=[[(V[k][0], V[k][2] + V[k][1]) for k in fa] for fa in F], nombre=nombre, detalle=det, uv=uv, suave=30)

def placa(K, poli, y0, y1, mat, nombre, det=CERCA, uv=.7):
    """silueta (x,z, antihoraria vista de frente) con canto de y1 (atrás) a y0 (frente); sin cara trasera"""
    n = len(poli); V = [(x, y0, z) for x, z in poli] + [(x, y1, z) for x, z in poli]
    F = [tuple(range(n))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    return K.pieza(V, F, mat, uvs=[[(V[k][0] + V[k][1], V[k][2]) for k in f] for f in F], nombre=nombre, detalle=det, uv=uv, suave=35)

# ---------- materiales ----------
def cerca_de(N, v, a, h): return N.rango(N.mat('ABSOLUTE', N.mat('SUBTRACT', v, a)), h * .6, h * 1.4, 1, 0)
def entre(N, v, a, b, s=.003): return N.mat('MULTIPLY', N.rango(v, a - s, a + s, 0, 1), N.rango(v, b - s, b + s, 1, 0))
def y_(N, *m):
    q = m[0]
    for x in m[1:]: q = N.mat('MULTIPLY', q, x)
    return q
def o_(N, *m):
    q = m[0]
    for x in m[1:]: q = N.mat('MAXIMUM', q, x)
    return q

def pintada(K, nombre, c, rug=.42, veta='Z', fuerza=.18, lineas=None, sombra=None, claro=None, horiz=None):
    """madera pintada o barnizada: veta que se adivina bajo la pintura, juntas y sombras dibujadas"""
    def f(N):
        a = lin(c); E = {'X': (2.5, 40, 40), 'Z': (40, 40, 2.5)}[veta]; g = N.ruido(1, 4, .65, .8, N.coord(E)); man = N.ruido(5, 3, .6); p = N.xyz(N.pos())
        m = horiz(N, p) if horiz else None
        if horiz: g = N.mat('ADD', N.mat('MULTIPLY', g, N.mat('SUBTRACT', 1, m)), N.mat('MULTIPLY', N.ruido(1, 4, .65, .8, N.coord((2.5, 40, 40))), m))
        col = N.mezcla(N.rango(g, .34, .66, fuerza * 2.2, 0), a, mezcla(a, (0, 0, 0), .5)); col = N.mezcla(N.rango(g, .55, .72, 0, fuerza * 1.4), col, mezcla(a, (1, .95, .8), .3))
        col = N.mezcla(N.rango(man, .35, .7, 0, .14), col, mezcla(a, (0, 0, 0), .45))
        if horiz: col = N.mezcla(N.mat('MULTIPLY', m, .13), col, mezcla(a, (1, .93, .8), .45))   # los cabezales toman otra luz: se lee el corte
        if sombra: col = N.mezcla(sombra(N, p), col, mezcla(a, (0, 0, 0), .72))
        if claro: col = N.mezcla(claro(N, p), col, mezcla(a, (1, 1, .9), .4))
        if lineas: col = N.mezcla(N.mat('MINIMUM', lineas(N, p), 1), col, mezcla(a, (0, 0, 0), .68))
        col = N.mezcla(N.mat('MULTIPLY', N.borde(.004), .45), col, mezcla(a, (1, .95, .82), .4))
        return dict(color=col, rug=N.rango(man, .3, .7, rug - .05, rug + .1), relieve=g, prof=.0005)
    return K.material(nombre, f)

def tramos(z):
    """paso de las tablillas en cada paño del postigo"""
    return ((ZB, ZM0, 8), (ZM1, ZA, 13))

def verde(K, nombre='verde', lejos=False):
    def fase(N, p, a, b, n): return N.mat('FRACT', N.mat('DIVIDE', N.mat('SUBTRACT', p[2], a), (b - a) / n))
    def paño(N, p): return y_(N, entre(N, N.mat('ABSOLUTE', p[0]), LEJOS.x * 0 + PX0 + ST - .001, PX1 - ST + .001, .001), 1)
    def sombra(N, p):
        q = []
        for a, b, n in tramos(0):
            u = fase(N, p, a, b, n); q.append(y_(N, entre(N, p[2], a, b, .002), N.rango(u, .52, .98, 0, 1)))
        return N.mat('MULTIPLY', o_(N, *q), .9 if lejos else .75)
    def claro(N, p):
        q = []
        for a, b, n in tramos(0):
            u = fase(N, p, a, b, n); q.append(y_(N, entre(N, p[2], a, b, .002), N.rango(u, .05, .30, 1, 0)))
        return N.mat('MULTIPLY', o_(N, *q), .55)
    return pintada(K, nombre, 0x6b8e5a, .45, 'X', .10, sombra=sombra, claro=claro,
                   lineas=(lambda N, p: N.mat('MULTIPLY', o_(N, cerca_de(N, p[2], ZM0 - .006, .007), cerca_de(N, p[2], ZM1 + .006, .007), cerca_de(N, p[2], ZB - .006, .007), cerca_de(N, p[2], ZA + .006, .007)), 0)) if not lejos else None)

def ladrillo(K):
    PASO, J = .0725, .011
    def f(N):
        p = N.xyz(N.pos()); x = N.mat('ADD', N.mat('ABSOLUTE', p[0]), J / 2); i = N.mat('FLOOR', N.mat('DIVIDE', x, PASO)); u = N.mat('FRACT', N.mat('DIVIDE', x, PASO))
        w = N.n('TexWhiteNoise', noise_dimensions='1D'); N.put(w.inputs[1], i); t = w.outputs[0]
        base = N.rampa(t, [(.1, lin(0x8c3f2c)), (.4, lin(0xac553a)), (.65, lin(0x9c4a33)), (.9, lin(0xbb6a48))])
        g = N.ruido(60, 4, .7); m = N.ruido(14, 3, .6)
        col = N.mezcla(N.rango(m, .35, .7, 0, .35), base, lin(0x6e3324)); col = N.mezcla(N.rango(g, .55, .72, 0, .35), col, lin(0xd09a7a))
        junta = N.rango(u, J / PASO - .03, J / PASO + .03, 1, 0)
        col = N.mezcla(junta, col, lin(0xc3bcae)); col = N.mezcla(N.mat('MULTIPLY', N.borde(.006), .4), col, lin(0xd8b9a2))
        return dict(color=col, rug=.88, relieve=N.mat('ADD', N.mat('MULTIPLY', junta, -1.6), g), prof=.0022)
    return K.material('sardinel', f)

# ---------- vidrio ----------
def vidrio_img(w, h):
    """reflejo del cielo, visillo de encaje recogido y cortina, con la sombra del marco"""
    e = 420; W, H = round(w * e), round(h * e)
    paradas = [(0, (30, 40, 50)), (.35, (40, 56, 74)), (.65, (70, 102, 134)), (1, (150, 184, 212))]
    col = Image.new('RGB', (1, H))
    for j in range(H):
        t = 1 - j / (H - 1)
        for (a, ca), (b, cb) in zip(paradas, paradas[1:]):
            if a <= t <= b: col.putpixel((0, j), tuple(round(ca[k] + (cb[k] - ca[k]) * (t - a) / (b - a)) for k in range(3))); break
    im = col.resize((W, H)).convert('RGBA')
    capa = Image.new('RGBA', (W, H), 0); d = ImageDraw.Draw(capa)
    for i in range(W):                                   # visillo blanco abajo, con pliegues
        k = .72 + .28 * (.5 + .5 * cos(i / e * 2 * pi / .056)); y = H * .56 + 10 * abs(sin(i / e * pi / .056))
        d.line((i, y, i, H), fill=(int(218 * k), int(214 * k), int(200 * k), 175))
    d.rectangle((0, H * .56 - 8, W, H * .56 - 2), fill=(196, 180, 150, 230))  # barral
    im = Image.alpha_composite(im, capa.filter(ImageFilter.GaussianBlur(1.2)))
    capa = Image.new('RGBA', (W, H), 0); d = ImageDraw.Draw(capa)
    d.polygon([(0, H * .62), (W * .78, 0), (W * 1.02, 0), (0, H * .80)], fill=(215, 235, 250, 48))
    d.polygon([(W * .12, H), (W, H * .30), (W, H * .37), (W * .24, H)], fill=(215, 235, 250, 34))
    im = Image.alpha_composite(im, capa.filter(ImageFilter.GaussianBlur(4)))
    s = Image.new('RGBA', (W, H), 0); d = ImageDraw.Draw(s)
    d.rectangle((0, 0, W, int(.03 * e)), fill=(0, 0, 0, 120)); d.rectangle((0, 0, int(.018 * e), H), fill=(0, 0, 0, 80))
    d.rectangle((W / 2 + .010 * e, 0, W / 2 + .030 * e, H), fill=(0, 0, 0, 90))
    for i in (1, 2): d.rectangle((0, H * i / 3 + .010 * e, W, H * i / 3 + .032 * e), fill=(0, 0, 0, 100))
    im = Image.alpha_composite(im, s.filter(ImageFilter.GaussianBlur(3)))
    ImageDraw.Draw(im).rectangle((0, 0, W - 1, H - 1), outline=(46, 34, 26), width=4)
    return im.convert('RGB')

def modelo(K):
    MARRON = 0x7a5a44
    # ingletes dibujados: corte a 45° en las esquinas de marco y hojas
    def inglete(N, p, x, z, sx, sz, ancho):
        dx = N.mat('MULTIPLY', N.mat('SUBTRACT', p[0], x), sx); dz = N.mat('MULTIPLY', N.mat('SUBTRACT', p[2], z), sz)
        return y_(N, cerca_de(N, N.mat('SUBTRACT', dx, dz), 0, .0055), entre(N, dx, 0, ancho, .001), entre(N, dz, 0, ancho, .001))
    def inglete_bajo(N, p, x, sx):               # el zócalo es más ancho: el corte no va a 45°
        dx = N.mat('MULTIPLY', N.mat('SUBTRACT', p[0], x), sx); dz = N.mat('SUBTRACT', p[2], ZI0)
        return y_(N, cerca_de(N, N.mat('SUBTRACT', dx, N.mat('MULTIPLY', dz, PB / PBz)), 0, .0055), entre(N, dx, 0, PB, .001), entre(N, dz, 0, PBz, .001))
    def h_marco(N, p):
        dx = N.mat('ADD', p[0], MW); dz = N.mat('SUBTRACT', p[2], Z0 - .015)
        return y_(N, N.mat('LESS_THAN', dz, dx), N.mat('LESS_THAN', dz, .062))
    def h_hoja(N, p):
        d = N.mat('MINIMUM', N.mat('ADD', p[0], XI), N.mat('MULTIPLY', p[0], -1))
        arriba = N.mat('SUBTRACT', ZI1, p[2]); abajo = N.mat('SUBTRACT', p[2], ZI0)
        return o_(N, y_(N, N.mat('LESS_THAN', arriba, d), N.mat('LESS_THAN', arriba, PB - .004)),
                  y_(N, N.mat('LESS_THAN', N.mat('MULTIPLY', abajo, PB / PBz), d), N.mat('LESS_THAN', abajo, PBz - .004)))
    m_marco = pintada(K, 'marco', MARRON, veta='Z', fuerza=.3, horiz=h_marco, lineas=lambda N, p: inglete(N, p, -MW, Z0 - .015, 1, 1, .062))
    m_hoja = pintada(K, 'hojam', 0x80604a, veta='Z', fuerza=.3, horiz=h_hoja,
                     lineas=lambda N, p: o_(N, inglete(N, p, -XI, ZI1, 1, -1, PB), inglete(N, p, 0, ZI1, -1, -1, PB), inglete_bajo(N, p, -XI, 1), inglete_bajo(N, p, 0, -1)))
    def veta_y_sombra(N, p):                     # sombra del goterón sobre el cabezal
        return N.rango(p[2], ZI1 + .012, ZD + .006, 0, .7)
    m_trav = pintada(K, 'travm', 0x8a6950, veta='X', fuerza=.3)
    m_dintel = pintada(K, 'dintel', MARRON, veta='X', fuerza=.3, sombra=lambda N, p: y_(N, veta_y_sombra(N, p), entre(N, p[2], 1.0, ZD + .008, .002)))
    m_verde = verde(K); verde(K, 'verde_lejos', True)
    ax_ = lambda N, p: N.mat('ABSOLUTE', p[0])
    def travesaños(N, p):
        return y_(N, entre(N, ax_(N, p), PX0 + ST, PX1 - ST, .001), o_(N, N.mat('LESS_THAN', p[2], ZB), N.mat('GREATER_THAN', p[2], ZA), entre(N, p[2], ZM0, ZM1, .001)))
    m_bast = pintada(K, 'bastidor', 0x6b8e5a, .45, 'Z', .14, horiz=travesaños, lineas=lambda N, p: y_(N, .6, o_(N, cerca_de(N, p[2], ZB, .0032), cerca_de(N, p[2], ZA, .0032), cerca_de(N, p[2], ZM0, .0032), cerca_de(N, p[2], ZM1, .0032)),
                     o_(N, entre(N, ax_(N, p), PX0, PX0 + ST, .001), entre(N, ax_(N, p), PX1 - ST, PX1, .001))))
    hierro = K.pintura(0x26282b, brillo=.42, desgaste=.9)
    clavo = K.liso(0x6c7076, rug=.35, metal=.7)
    bronce = K.liso(0xb8914e, rug=.32, metal=.85)
    lad = ladrillo(K)

    # ================= ALFÉIZAR de ladrillos a sardinel (media pieza + reflejo) =================
    AW = .600
    P = [(AF, .0905), (-.086, .078), (-.096, .074), (-AF, .066), (-AF, .010), (-.092, .000), (AF, .000)]
    o = barrido(K, P, [lambda p: (-AW, p[0], p[1]), lambda p: (0, p[0], p[1])], lad, 'alfeizar', inv=True, uv=.95, suave=40); K.espejo(o)
    V = [(-AW, y, z) for y, z in P]; o = K.pieza(V, [tuple(range(len(V)))], lad, uvs=[[(y, z) for y, z in P]], nombre='testa', detalle=CM, uv=.9, suave=30); orientar(o, (0, 0, .04)); K.espejo(o)

    # ================= MARCO =================
    jamba = [lambda p: (-MW + p[0], p[1], ZD + .002), lambda p: (-MW + p[0], p[1], Z0 - .015 + p[0]), lambda p: (0, p[1], Z0 - .015 + p[0])]
    PM = [(0, AF), (0, FM + .005), (.005, FM), (.046, FM), (.051, FM + .005), (.051, .026), (.060, .028), (.060, HY + .004)]
    o = barrido(K, PM, jamba, m_marco, 'marco', uv=1.0); K.espejo(o)

    # ================= DINTEL moldurado con goterón =================
    DW = .578
    PD = [(AF, 1.400), (-.032, 1.397), (-.038, 1.391), (-.038, 1.374), (-.022, 1.366), (-.012, 1.350), (.002, 1.343), (.006, ZD), (.012, 1.268), (FM + .006, 1.266)]
    # el paño liso del frente del marco queda bajo la moldura
    o = barrido(K, PD[:8], [lambda p: (-DW, p[0], p[1]), lambda p: (0, p[0], p[1])], m_dintel, 'dintel', inv=True, uv=.9, suave=45); K.espejo(o)
    V = [(-DW, y, z) for y, z in PD[:8]] + [(-DW, AF, ZD)]; o = K.pieza(V, [tuple(range(len(V)))], m_dintel, uvs=[[(v[1], v[2]) for v in V]], nombre='testad', detalle=CM, uv=.8, suave=30); orientar(o, (0, .05, 1.37)); K.espejo(o)
    o = frente(K, -MW, 0, ZI1 - .004, ZD + .002, FM - .002, m_dintel, 'cabezal', .9); K.espejo(o)
    o = plano(K, [(-XI, FM - .002, ZI1 - .004), (-XI, HY + .004, ZI1 - .004), (0, HY + .004, ZI1 - .004), (0, FM - .002, ZI1 - .004)], m_dintel, 'intrados', .5); orientar(o, (-.2, .02, 2)); voltear(o); K.espejo(o)

    # ================= HOJAS (una sola, repetida) =================
    a, b = -XI, 0
    PH = [(0, VY), (0, HY + .004), (.004, HY), (PB - .010, HY), (PB - .006, HY + .006), (PB, HY + .008), (PB, VY)]
    o = barrido(K, PH, anillo(a, b, ZI0, ZI1, PBz / PB), m_hoja, 'hoja', uv=1.0); K.copias(o, [(XI, 0, 0)])
    gx0, gx1, gz0, gz1 = a + PB - .003, b - PB + .003, ZI0 + PBz - .004, ZI1 - PB + .003
    im = vidrio_img(gx1 - gx0, gz1 - gz0)
    o = plano(K, [(gx0, VY - .002, gz0), (gx1, VY - .002, gz0), (gx1, VY - .002, gz1), (gx0, VY - .002, gz1)], K.lamina(im, rug=.07), 'vidrio', 1.0, TODOS,
              uvs=[(0, 0), (gx1 - gx0, 0), (gx1 - gx0, gz1 - gz0), (0, gz1 - gz0)], cartel=[(0, 0), (1, 0), (1, 1), (0, 1)]); K.copias(o, [(XI, 0, 0)])
    # cuarterones: un parteluz y dos travesaños finos
    cx = (a + b) / 2; yc = HY + .007; h = .012
    PT = [(VY - .001, h), (yc + .003, h), (yc, h - .004), (yc, -h + .004), (yc + .003, -h), (VY - .001, -h)]
    alto = (gz1 - gz0) / 3
    o = barrido(K, PT[::-1], [lambda p: (cx + p[1], p[0], gz0), lambda p: (cx + p[1], p[0], gz1)], m_hoja, 'parteluz', uv=.9, det=CM)
    orientar_tira(o); K.copias(o, [(XI, 0, 0)])
    for i in (1, 2):
        z = gz0 + i * alto
        o = barrido(K, PT, [lambda p, z=z: (a + PB - .0052, p[0] - .0008, z + p[1]), lambda p, z=z: (b - PB + .0052, p[0] - .0008, z + p[1])], m_trav, 'travesano%d' % i, inv=True, uv=.9)
        orientar_tira(o); K.copias(o, [(XI, 0, 0)])
    # tapajuntas central, manija y escudo
    PJ = [(HY + .002, -.019), (HY - .007, -.015), (HY - .009, 0), (HY - .007, .015), (HY + .002, .019)]
    o = barrido(K, PJ, [lambda p: (p[1], p[0], ZI0 + .002), lambda p: (p[1], p[0], ZI1 - .002)], m_marco, 'tapajuntas', uv=.8, suave=50); orientar_tira(o)
    boton(K, (0, HY - .008, .665), .032, .105, .006, bronce, 'escudo')
    boton(K, (.028, HY - .020, .684), .082, .022, .012, bronce, 'manija')

    # ================= POSTIGO (izquierdo; el derecho es su reflejo) =================
    yb = PY + .016
    # tablillas y travesaño mueren sobre el chaflán del parante (sin cabos abiertos a la vista)
    cabos = [lambda p: (-PX1 + ST - .007 + min(p[0] - PY, .007), p[0], p[1]), lambda p: (-PX0 - ST + .007 - min(p[0] - PY, .007), p[0], p[1])]
    PF = [(0, AF), (0, PY + .005), (.005, PY), (ST - .007, PY), (ST, PY + .007), (ST, yb)]
    o = barrido(K, PF, anillo(-PX1, -PX0, PZ0, PZ1, (ZB - PZ0) / ST), m_bast, 'bastidor', uv=.95); K.espejo(o)
    PR = [(yb + .004, ZM1), (PY + .007, ZM1), (PY, ZM1 - .007), (PY, ZM0 + .007), (PY + .007, ZM0), (yb + .004, ZM0)]
    o = barrido(K, PR, cabos, m_bast, 'travp', inv=True, uv=.9); orientar_tira(o); K.espejo(o)
    for za, zb_, n in tramos(0):
        paso = (zb_ - za) / n; pf = [(PY + .017, zb_)]
        for k in range(n - 1, -1, -1):
            z = za + k * paso; pf += [(PY + .004, z + .007), (PY + .017, z)]
        o = barrido(K, pf, cabos, m_verde, 'tablillas%d' % n, inv=True, uv=1.0, det=CERCA, suave=30); K.espejo(o)
        o = frente(K, -PX1 + ST - .002, -PX0 - ST + .002, za, zb_, PY + .010, 'verde_lejos', 'liso%d' % n, .55, MEDIO); apartar(K, o, True, 2 * LEJOS.x)
    # contratapa (mira a la pared: no se ve, pero cierra las rendijas y completa la sombra)
    o = plano(K, [(-PX0 - ST, AF - .002, ZB), (-PX1 + ST, AF - .002, ZB), (-PX1 + ST, AF - .002, ZA), (-PX0 - ST, AF - .002, ZA)], 'bastidor', 'contratapa', .12, CM); K.espejo(o)
    # pomelas: planchuela en punta sobre el postigo y nudillo en el canto del marco
    for i, z in enumerate((.245, 1.170)):
        poli = [(-PX0 + .006, z - .018), (-PX0 + .006, z + .018), (-.700, z + .010), (-.718, z + .019), (-.748, z), (-.718, z - .019), (-.700, z - .010)]
        o = placa(K, poli, PY - .005, PY + .001, hierro, 'pomela%d' % i, CM, .8); orientar_placa(o); K.espejo(o)
        for x in (-.572, -.665):
            o = plano(K, [(x - .007, PY - .0062, z), (x, PY - .0062, z - .007), (x + .007, PY - .0062, z), (x, PY - .0062, z + .007)], clavo, 'clavo%d%d' % (i, int(-x * 1000)), 1.0, CERCA); K.espejo(o)
        o = K.cil(.0095, .075, (-PX0 + .008, PY - .004, z - .0375), hierro, seg=6, b=0, nombre='nudillo%d' % i, detalle=CERCA, uv=.6); K.espejo(o)
    # pasador del postigo
    o = boton(K, (-PX1 + .031, PY, .80), .022, .130, .007, hierro, 'pasador'); K.espejo(o)
    o = boton(K, (-PX1 + .031, PY - .007, .775), .016, .024, .012, hierro, 'pomo'); K.espejo(o)
    # traba de pared ("muñeco"): pivote abajo, cuello y cabeza redonda que sujeta el zócalo del postigo por delante
    xt = -PX1 + .085
    def arco(cz, r_, a0, a1, n=9): return [(xt + r_ * cos(radians(a0 + (a1 - a0) * i / (n - 1))), cz + r_ * sin(radians(a0 + (a1 - a0) * i / (n - 1)))) for i in range(n)]
    poli = arco(.062, .022, 110, 430) + arco(.158, .029, -75, 255)
    o = placa(K, poli, PY - .014, PY - .004, hierro, 'traba', CERCA, .9); orientar_placa(o); K.espejo(o)
    o = frente_poli(K, [(xt - .020, .062), (xt, .042), (xt + .020, .062), (xt + .008, .105), (xt + .028, .160), (xt, .187), (xt - .028, .160), (xt - .008, .105)], PY - .014, hierro, 'traba_m'); K.espejo(o)
    for n_, z in (('eje', .062), ('cab', .158)):
        o = plano(K, [(xt - .009, PY - .0148, z), (xt, PY - .0148, z - .009), (xt + .009, PY - .0148, z), (xt, PY - .0148, z + .009)], clavo, n_, 1.0, CERCA); K.espejo(o)
    o = boton(K, (xt, AF, .062), .022, .022, AF - PY + .008, hierro, 'vastago', c=.003, uv=.5); K.espejo(o)

    # ================= NIVEL LEJANO =================
    lejano(K, m_marco, m_dintel, m_hoja, lad)

    K.ao = .07; K.fuerza_ao = .8
    K.vista('postigo', (-1.75, -1.15, .95), (-.80, .06, .68), 34)
    K.vista('herrajes', (-1.45, -.70, .42), (-.93, .06, .18), 30)
    K.vista('hojas', (.55, -1.35, 1.05), (0, .03, .72), 36)
    K.vista('alfeizar', (-1.0, -.85, .50), (-.45, 0, .09), 32)

def frente_poli(K, pts, y, mat, nombre):
    V = [(x, y, z) for x, z in pts]
    return K.pieza(V, [tuple(range(len(V)))], mat, uvs=[[(x, z) for x, z in pts]], nombre=nombre, detalle=MEDIO, uv=.6)

def apartar(K, o, espejo=False, d=LEJOS.x):
    o.matrix_world = T(d) @ o.matrix_world
    K.P[o.name]['cop'] = Lugares([T(-d)] + ([S @ T(-d)] if espejo else []))

def lejano(K, m_marco, m_dintel, m_hoja, lad):
    """nivel de lejos dibujado a mano: comparte los vidrios"""
    m_bast = 'bastidor'
    m_franjas = 'verde_lejos'
    def f(x0, x1, z0, z1, y, mat, nom, uv=.3, esp=False):
        apartar(K, frente(K, x0, x1, z0, z1, y, mat, nom, uv, LEJANO), esp)
    # postigo: paño rayado, bastidor y canto de afuera
    xa, xb = -PX1 + ST, -PX0 - ST
    f(xa, xb, ZB, ZA, PY, m_franjas, 'l_franjas', .55, True)
    f(-PX1, xa, PZ0, PZ1, PY, m_bast, 'l_par_e', .35, True); f(xb, -PX0, PZ0, PZ1, PY, m_bast, 'l_par_i', .35, True)
    f(xa, xb, PZ0, ZB, PY, m_bast, 'l_sol', .35, True); f(xa, xb, ZA, PZ1, PY, m_bast, 'l_cab', .35, True)
    f(xa, xb, ZM0, ZM1, PY - .002, m_bast, 'l_med', .35, True)
    apartar(K, plano(K, [(-PX1, AF, PZ0), (-PX1, PY, PZ0), (-PX1, PY, PZ1), (-PX1, AF, PZ1)], m_bast, 'l_canto', .3, LEJANO), True)
    # marco, hojas y cuarterones
    f(-MW, -XI, Z0, ZI1, FM, m_marco, 'l_jamba', .3, True)
    f(-XI, 0, ZI0 - .045, ZI0 + PBz, HY, m_hoja, 'l_zocalo', .3, True)
    f(-XI, 0, ZI1 - PB, ZI1, HY, m_hoja, 'l_cabio', .3, True)
    f(-XI, -XI + PB, ZI0 + PBz, ZI1 - PB, HY, m_hoja, 'l_parante', .3, True)
    f(-PB, 0, ZI0 + PBz, ZI1 - PB, HY, m_hoja, 'l_centro', .3, True)
    alto = (ZI1 - PB - ZI0 - PBz) / 3
    for i in (1, 2): f(-XI + PB, -PB, ZI0 + PBz + i * alto - .014, ZI0 + PBz + i * alto + .014, HY + .006, m_hoja, 'l_trav%d' % i, .4, True)
    # dintel y alféizar
    PD = [(AF, 1.400), (-.038, 1.397), (-.038, 1.372), (.006, ZI1), (FM, ZI1)]
    apartar(K, barrido(K, PD, [lambda p: (-.578, p[0], p[1]), lambda p: (0, p[0], p[1])], m_dintel, 'l_dintel', inv=True, uv=.4, det=LEJANO, suave=30), True)
    o = plano(K, [(-.578, y, z) for y, z in PD], m_dintel, 'l_testad', .3, LEJANO, uvs=[(y, z) for y, z in PD]); orientar(o, (0, .05, 1.37)); apartar(K, o, True)
    P = [(AF, .090), (-AF, .072), (-AF, .000), (AF, .000)]
    apartar(K, barrido(K, P, [lambda p: (-.600, p[0], p[1]), lambda p: (0, p[0], p[1])], lad, 'l_alfeizar', inv=True, uv=.5, det=LEJANO, suave=30), True)
    o = plano(K, [(-.600, y, z) for y, z in P], lad, 'l_testa', .4, LEJANO, uvs=[(y, z) for y, z in P]); orientar(o, (0, 0, .04)); apartar(K, o, True)

def orientar(o, centro):
    c = Vector(centro); me = o.data
    if sum(p.area * p.normal.dot(p.center - c) for p in me.polygons) < 0: me.flip_normals()
    return o
def voltear(o): o.data.flip_normals(); return o
def orientar_tira(o):
    """tira que mira al frente (-Y)"""
    if sum(p.area * p.normal.y for p in o.data.polygons) > 0: o.data.flip_normals()
    return o
def orientar_placa(o):
    me = o.data
    if max(me.polygons, key=lambda p: -p.center.y).normal.y > 0: me.flip_normals()
    return o
