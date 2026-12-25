# Góndola de supermercado, módulo de 1 m de doble frente: parantes ranurados, panel perforado, estantes de chapa plegada
# sobre ménsulas, portaprecios de PVC, zócalo sobre patines regulables y remate superior con tinte.
# Remate: cenefa plana (tinte) con perfiles de aluminio y punteras.
# Niveles: el cuerpo permanente suma justo 160 triángulos y con detalle=1 no pasa de 480, así el simplificador no lo deforma.
from kit import *
from PIL import Image, ImageDraw, ImageFont

PISOS = (.15, .60, 1.05, 1.50)      # cara de apoyo de cada estante (la usan los productos)
FUENTE = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
Q = [(0, 0), (1, 0), (1, 1), (0, 1)]

def tira_precios(ancho, alto, etiquetas, e=8):
    """papel del portaprecios con etiquetas [(x mm, ancho mm, precio, oferta)] · e = píxeles por mm"""
    W, H = round(ancho * 1000 * e), round(alto * 1000 * e); im = Image.new('RGB', (W, H), (188, 193, 196)); d = ImageDraw.Draw(im); f = ImageFont.truetype(FUENTE, round(20.5 * e))
    for x, w, precio, oferta in etiquetas:
        a, b = x * e, (x + w) * e; d.rectangle((a, 1.5 * e, b, H - 1.5 * e), fill=(250, 200, 30) if oferta else (253, 253, 250))
        if not oferta: d.rectangle((a, 1.5 * e, a + 5 * e, H - 1.5 * e), fill=(52, 98, 150))
        q = d.textbbox((0, 0), precio, font=f); tx = (a + b - q[2] - q[0]) / 2 + (0 if oferta else 2.5 * e)
        d.text((tx, (H - q[1] - q[3]) / 2), precio, font=f, fill=(178, 18, 24) if oferta else (22, 24, 28))
    return im

def chapa_mensula(e=2):
    """estampado de la ménsula (y de -.314 a -.0305, alto .108): nervio hundido, dos uñas de enganche y un bulón"""
    W, H = round(283.5 * e), 108 * e; im = Image.new('RGB', (W, H), (236, 233, 225)); d = ImageDraw.Draw(im)
    P = lambda y, z: ((y + 314) * e, -z * e)     # y, z en mm (z = 0 arriba)
    nervio = [P(-296, -9), P(-66, -9), P(-66, -70), P(-92, -54), P(-170, -32), P(-296, -17), P(-296, -9)]
    d.line([(x, y + 5 * e) for x, y in nervio], fill=(253, 252, 248), width=5 * e, joint='curve'); d.line(nervio, fill=(178, 175, 168), width=6 * e, joint='curve')
    for z in (-18, -66): d.rounded_rectangle((*P(-47, z), *P(-39, z - 24)), 3 * e, fill=(92, 92, 90))
    d.ellipse((*P(-58, -84), *P(-46, -96)), fill=(150, 150, 148))
    return im

def modelo(K):
    K.ao, K.fuerza_ao = .22, .7    # oclusión corta: sombra en los encuentros sin grano en las chapas lisas
    def esmalte(c, rug=.42, var=.07): # pintura en polvo: pareja, apenas nublada
        a = lin(c); return lambda N: dict(color=N.mezcla(N.rango(N.ruido(5, 3, .5), .35, .7, 0, var), a, mezcla(a, (0, 0, 0), .5)), rug=N.rango(N.ruido(8, 3), .3, .7, rug - .02, rug + .03))
    chapa, gris = K.material('chapa', esmalte(0xefece4, .42, .01)), K.material('gris', esmalte(0x9a9ea2, .4, .05))
    def cenefa(N): # cartel superior que toma el color del local, con dos filetes blancos que no se tiñen
        z = N.xyz(N.pos())[2]; f = lambda c, h: N.rango(N.mat('ABSOLUTE', N.mat('SUBTRACT', z, c)), h - .0008, h + .0008, 1, 0); m = N.mat('ADD', f(1.838, .010), f(1.962, .004), lim=True); g = f(1.857, .0045)
        return dict(color=N.mezcla(g, N.mezcla(m, lin(0xe8e8e6), lin(0xffffff)), lin(0x70747a)), rug=.34, tinte=N.mat('SUBTRACT', 1, N.mat('ADD', m, g, lim=True)))
    remate = K.material('cenefa', cenefa)
    alu = K.metal('aluminio', brillo=.38)
    mens = K.lamina(chapa_mensula(), rug=.45)
    pvc = K.plastico(0xe6e9ea, brillo=.2, textura=0)
    tapa = K.plastico(0xe0e2e4, brillo=.38, textura=0)
    goma = K.goma()

    def perforada(N): # chapa con agujeros redondos cada 3 cm
        o = N.xyz(N.uv()); fx = N.mat('SUBTRACT', N.mat('FRACT', N.mat('MULTIPLY', o[0], 16)), .5); fz = N.mat('SUBTRACT', N.mat('FRACT', N.mat('MULTIPLY', o[1], 15)), .5); r = N.mat('SQRT', N.mat('ADD', N.mat('MULTIPLY', fx, fx), N.mat('MULTIPLY', fz, fz))); m = N.rango(r, .14, .19, 1, 0); a = lin(0xe8e5de)
        return dict(color=N.mezcla(m, N.mezcla(N.rango(N.ruido(5, 3), .35, .7, 0, .07), a, mezcla(a, (0, 0, 0), .5)), lin(0x55534f)), rug=N.rango(m, 0, 1, .46, .9), relieve=N.rango(r, .13, .2, 0, 1), prof=.0015)
    def ranurada(N): # frente del parante: doble fila de ranuras cada 5 cm
        o = N.xyz(N.uv()); x = N.mat('ABSOLUTE', N.mat('SUBTRACT', N.mat('MULTIPLY', o[0], .026), .013)); x = N.mat('ABSOLUTE', N.mat('SUBTRACT', x, .0062)); z = N.mat('ABSOLUTE', N.mat('MULTIPLY', N.mat('SUBTRACT', N.mat('FRACT', N.mat('MULTIPLY', o[1], 33)), .5), .05)); m = N.mat('MULTIPLY', N.rango(x, .0020, .0030, 1, 0), N.rango(z, .0125, .0150, 1, 0)); a = lin(0x9a9ea2)
        return dict(color=N.mezcla(m, a, lin(0x1c1e21)), rug=N.rango(m, 0, 1, .42, .9), relieve=N.mat('SUBTRACT', 1, m), prof=.0015)
    def zocalada(N): # chapa del zócalo con un nervio horizontal hundido
        v = N.mat('MULTIPLY', N.xyz(N.uv())[1], .1345); g = N.mat('ABSOLUTE', N.mat('SUBTRACT', v, .05)); m = N.rango(g, .010, .014, 1, 0); a = lin(0x6a6e74)
        return dict(color=N.mezcla(m, N.mezcla(N.rango(N.ruido(5, 3), .35, .7, 0, .15), a, mezcla(a, (0, 0, 0), .5)), mezcla(a, (0, 0, 0), .3)), rug=.5, relieve=N.mat('SUBTRACT', 1, m), prof=.004)
    perf, ranu, zoca = K.material('perforada', perforada), K.material('ranurada', ranurada), K.material('zocalada', zocalada)

    def perfil(pts, mat, tapas=False, x=(-.5, .5), cerrado=False, cu=.45, **kw):
        """chapa plegada a lo largo de X. pts = (y,z) recorriendo: abajo hacia el frente, frente hacia arriba, arriba hacia atrás. None corta la chapa"""
        T = list(pts) + ([pts[0]] if cerrado else []); V, F, U, s, L, ids = [], [], [], 0, (x[1] - x[0]) * cu, {}
        kw['uv'] = kw.get('uv', 1) * sqrt(cu)
        def i_(p, k):
            if (p, k) not in ids: ids[p, k] = len(V); V.append((x[k], *p))
            return ids[p, k]
        for a, b in zip(T, T[1:]):
            if a is None or b is None: s += .5; continue
            l = hypot(b[0] - a[0], b[1] - a[1]); F.append((i_(a, 0), i_(a, 1), i_(b, 1), i_(b, 0))); U.append([(0, s), (L, s), (L, s + l), (0, s + l)]); s += l
        if tapas: P = [p for p in pts if p]; F += [tuple(i_(p, 0) for p in P), tuple(i_(p, 1) for p in P[::-1])]; U += [[(p[0] + 5, p[1]) for p in P], [(p[0] + 9, p[1]) for p in P[::-1]]]
        return K.pieza(V, F, mat, uvs=U, **kw)
    def puntas(pts, mat, **kw): # las dos tapas planas de un perfil, en x = ±0.5
        n = len(pts); return K.pieza([(q, *p) for q in (-.5, .5) for p in pts], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))], mat, uvs=[[(p[0], p[1]) for p in pts], [(p[0] + 1, p[1]) for p in pts[::-1]]], **kw)
    def en_todos(o): # repite la pieza en cada estante y en los dos frentes (la original está en z = 1.05)
        return K.copias(o, [((0, 0, h - 1.05), r) for r in (0, 180) for h in PISOS if (r, h) != (0, 1.05)])
    z = 1.05

    # --- estante: bandeja de chapa con el frente plegado 3 cm
    en_todos(perfil([(-.0305, z - .002), (-.3335, z - .002), None,   # la cara de abajo llega al frente: sin rendija de sombra de lejos
                      (-.3335, z - .032), (-.3335, z), (-.0305, z)], chapa, nombre='estante', suave=30, uv=.75))
    en_todos(perfil([(-.3175, z - .002), (-.3175, z - .032)], chapa, nombre='retorno', suave=30, uv=.4, detalle=1))  # también de media distancia: tapa la luz en la sombra
    en_todos(perfil([(-.3175, z - .032), (-.3335, z - .032)], chapa, nombre='retorno_bajo', suave=30, uv=.4, detalle=0))
    en_todos(puntas([(-.0305, z - .002), (-.3175, z - .002), (-.3175, z - .032), (-.3335, z - .032), (-.3335, z), (-.0305, z)], chapa, nombre='canto', detalle=0, uv=.8))
    # --- portaprecios: canal de PVC con labio abajo y arriba, y papel inclinado hacia los ojos
    labio = [(-.3335, z - .042), (-.3470, z - .042), (-.3498, z - .0395), (-.3496, z - .0360), (-.3462, z - .0345)]; ceja = [(-.3415, z - .0070), (-.3446, z - .0060), (-.3450, z - .0028), (-.3425, z - .0002), (-.3335, z + .0002)]
    en_todos(perfil(labio + [None] + ceja, pvc, nombre='portaprecios', suave=80, uv=.8, detalle=1)); en_todos(puntas(labio + ceja, pvc, nombre='punta_pvc', detalle=0, uv=.8))
    en_todos(perfil([(-.3335, z - .032), (-.3335, z - .042)], pvc, nombre='dorso_pvc', uv=.3, detalle=0))  # que desde el otro lado no quede el canal abierto
    al = hypot(.0047, .0275); inc = -atan2(.0047, .0275) * 180 / pi
    A = [(8, 92, '$1.250', 0), (128, 92, '$2.400', 0), (248, 92, '$990', 1), (370, 92, '$3.150', 0)]; B = [(26, 92, '$1.780', 0), (150, 92, '$650', 1), (272, 92, '$4.300', 0), (396, 92, '$1.560', 0)]
    for x, et, sg in ((-.25, A, 1), (.25, B, -1)): # en los niveles impares las dos tiras cambian de lado, así no se repiten en columna
        K.copias(K.cartel(tira_precios(.5, al, et), .5, al, (x, -.3440, z - .02075), (inc, 0, 0), rug=.45, nombre='precios', uv=3.0), [((.5 * (i % 2) * sg * (1 if r == 0 else -1), 0, h - z), r) for r in (0, 180) for i, h in enumerate(PISOS) if (r, h) != (0, z)])
    # --- ménsulas de chapa bajo cada estante volado (las caras y, solo de cerca, el canto)
    b = z - .002; M = [(-.0305, b), (-.314, b), (-.314, b - .026), (-.165, b - .046), (-.075, b - .080), (-.044, b - .108), (-.0305, b - .108)]; n = len(M)
    caras = K.pieza([(.5, *p) for p in M], [tuple(range(n))], mens, nombre='mensula', detalle=1, uv=1.15, cartel=[[((p[0] + .314) / .2835, 1 + (p[1] - b) / .108) for p in M]])
    dorso = K.pieza([(.497, *p) for p in M], [tuple(range(n - 1, -1, -1))], chapa, nombre='mensula_dorso', detalle=1, uv=.45)
    filo = K.pieza([(q, *p) for q in (.497, .5) for p in M[1:]], [(i, i + 1, n + i, n - 1 + i) for i in range(n - 2)], chapa, nombre='mensula_canto', detalle=0, uv=.5, suave=50)
    for o in (caras, dorso, filo): # reflejadas (no giradas) para que la cara estampada quede siempre hacia afuera
        K.espejo(K.espejo(K.copias(o, [((0, 0, h - z), 0) for h in PISOS[1:] if h != z]), 'X'), 'Y')
    # --- panel perforado: medio ancho x un nivel, espejado y repetido
    K.espejo(en_todos(K.pieza([(-.47, -.022, z), (0, -.022, z), (0, -.022, z + .45), (-.47, -.022, z + .45)], [(0, 1, 2, 3)], perf, uvs=[[(u * .47, v * .45) for u, v in Q]], cartel=[Q], nombre='panel', uv=2.0)), 'X')
    # --- parantes de tubo 30 x 60: frente ranurado (textura más ancha que alta en px/m), costado y aristas
    a, c = .1485, 1.802
    r = K.pieza([(-.498, -.03, .15), (-.472, -.03, .15), (-.472, -.03, 1.80), (-.498, -.03, 1.80)], [(0, 1, 2, 3)], ranu, uvs=[[(u * .026 * 2.6, v * 1.65) for u, v in Q]], cartel=[Q], nombre='ranuras', uv=1.45); K.copias(r, [((.97, 0, 0), 0), ((0, 0, 0), 180), ((-.97, 0, 0), 180)])
    K.copias(K.pieza([(.5, -.028, a), (.5, .028, a), (.5, .028, c), (.5, -.028, c)], [(0, 1, 2, 3)], gris, uvs=[[(0, 0), (.056, 0), (.056, c - a), (0, c - a)]], nombre='costado', uv=.6), [((0, 0, 0), 180)])
    V, F, U, s = [], [], [], 0
    for tramo in ([(-.5, -.028), (-.498, -.030)], [(-.472, -.030), (-.470, -.028), (-.470, -.022)]):
        for p, q in zip(tramo, tramo[1:]): l = hypot(p[0] - q[0], p[1] - q[1]); i = len(V); V += [(*p, a), (*q, a), (*q, c), (*p, c)]; F.append((i, i + 1, i + 2, i + 3)); U.append([(s, 0), (s + l, 0), (s + l, c - a), (s, c - a)]); s += l
        s += .1
    ar = K.pieza(V, F, gris, uvs=U, nombre='aristas', uv=.5, detalle=1); K.espejo(ar, 'X'); K.espejo(ar, 'Y')
    # --- zócalo con nervio, sobre patines regulables
    K.copias(K.pieza([(-.5, -.3, .014), (.5, -.3, .014), (.5, .3, .014), (-.5, -.3, .1485), (.5, -.3, .1485), (.5, .3, .1485)], [(0, 1, 4, 3), (1, 2, 5, 4)], zoca, uvs=[[(u * w * .45 + k, v * .1345) for u, v in Q] for w, k in ((1, 0), (.6, 2))], cartel=[Q, Q], nombre='zocalo', uv=.55), [((0, 0, 0), 180)])
    K.pieza([(-.47, -.031, .149), (.47, -.031, .149), (.47, .031, .149), (-.47, .031, .149)], [(0, 1, 2, 3)], gris, uvs=[[(0, 0), (.15, 0), (.15, .062), (0, .062)]], nombre='tapa_zocalo', detalle=1, uv=.3)
    pat = K.cil(.02, .02, (.455, -.255, 0), goma, seg=8, b=0, nombre='patin', detalle=0, uv=.4); K.espejo(pat, 'X'); K.espejo(pat, 'Y')
    # --- remate superior: cartel de frente plano entre dos perfiles de aluminio, con punteras plásticas
    lado = [(-.030, 1.80), (-.036, 1.806), (-.036, 1.994), (-.030, 2.0)]
    perfil(lado + [(-y, h) for y, h in lado[::-1]], remate, tapas=True, x=(-.499, .499), cerrado=True, nombre='remate', suave=30, uv=1.7, cu=.1)
    for riel in ([(-.036, 1.7985), (-.042, 1.7985), (-.042, 1.816), (-.036, 1.819)], [(-.036, 1.981), (-.042, 1.984), (-.0415, 1.996), (-.031, 2.0)]):
        K.copias(perfil(riel, alu, x=(-.488, .488), nombre='riel', suave=30, uv=.7, cu=.12, detalle=1), [((0, 0, 0), 180)])
    fr = [(-.046, 1.7975), (-.046, 1.980), (-.041, 1.993), (-.029, 2.0)]; fr += [(-y, h) for y, h in fr[::-1]]; m = len(fr)
    K.espejo(K.pieza([(q, *p) for q in (.488, .5) for p in fr], [tuple(range(m)), tuple(range(2 * m - 1, m - 1, -1))] + [(i, m + i, m + (i + 1) % m, (i + 1) % m) for i in range(m)], tapa, nombre='puntera', suave=50, detalle=0, uv=.6), 'X')
    K.vista('jugador', (1.1, -2.6, 1.5), (0, 0, .95), 45)
    K.vista('precios', (.35, -.95, 1.35), (.05, -.3, 1.05), 32)
    K.vista('desde abajo', (-.9, -.9, .5), (-.35, 0, .85), 36)
    K.vista('punta', (1.35, -.7, 2.1), (.4, 0, 1.68), 34)
