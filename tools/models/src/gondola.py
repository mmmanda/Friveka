# Góndola de supermercado, módulo de 1 m de doble frente: parantes ranurados, panel perforado, estantes de chapa plegada
# sobre ménsulas, portaprecios de PVC, zócalo sobre patines regulables y remate superior con tinte.
# Niveles: el cuerpo permanente suma justo 160 triángulos y con detalle=1 no pasa de 480, así el simplificador no lo deforma.
from kit import *
from PIL import Image, ImageDraw, ImageFont

PISOS = (.15, .60, 1.05, 1.50)      # cara de apoyo de cada estante (la usan los productos)
FUENTE = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
Q = [(0, 0), (1, 0), (1, 1), (0, 1)]

def tira_precios(ancho, alto, etiquetas, e=8):
    """papel del portaprecios con etiquetas [(x mm, ancho mm, precio, oferta)] · e = píxeles por mm"""
    W, H = round(ancho * 1000 * e), round(alto * 1000 * e); im = Image.new('RGB', (W, H), (196, 200, 201)); d = ImageDraw.Draw(im); f = ImageFont.truetype(FUENTE, round(20 * e))
    for x, w, precio, oferta in etiquetas:
        a, b = x * e, (x + w) * e; d.rectangle((a, 1.5 * e, b, H - 1.5 * e), fill=(250, 204, 36) if oferta else (252, 252, 249)); q = d.textbbox((0, 0), precio, font=f); tx = (a + b - q[2] - q[0]) / 2 if oferta else b - 4 * e - q[2]
        d.text((tx, (H - q[1] - q[3]) / 2), precio, font=f, fill=(186, 22, 26) if oferta else (26, 28, 32))
        if not oferta:
            for k, g in ((0, 2), (4, 2), (8, 3.5)): d.rectangle((a + (4 + k) * e, 6 * e, a + (4 + k + g) * e, H - 6 * e), fill=(88, 90, 94))
    return im

def modelo(K):
    def esmalte(c, rug=.42, var=.07): # pintura en polvo: pareja, apenas nublada
        a = lin(c); return lambda N: dict(color=N.mezcla(N.rango(N.ruido(5, 3, .5), .35, .7, 0, var), a, mezcla(a, (0, 0, 0), .5)), rug=N.rango(N.ruido(8, 3), .3, .7, rug - .05, rug + .08))
    chapa, gris = K.material('chapa', esmalte(0xefece4)), K.material('gris', esmalte(0x9a9ea2, .4, .1))
    remate = K.pintura(0xf4f4f2, brillo=.32, tinte=1, desgaste=.2, grano=.1)
    pvc = K.plastico(0xe6e9ea, brillo=.2, textura=0)
    tapa = K.plastico(0x8d9196, brillo=.4, textura=0)
    goma = K.goma()

    def perforada(N): # chapa con agujeros redondos cada 3 cm
        o = N.xyz(N.uv()); fx = N.mat('SUBTRACT', N.mat('FRACT', N.mat('MULTIPLY', o[0], 15.6667)), .5); fz = N.mat('SUBTRACT', N.mat('FRACT', N.mat('MULTIPLY', o[1], 15)), .5); r = N.mat('SQRT', N.mat('ADD', N.mat('MULTIPLY', fx, fx), N.mat('MULTIPLY', fz, fz))); m = N.rango(r, .135, .185, 1, 0); a = lin(0xe2dfd7)
        return dict(color=N.mezcla(m, N.mezcla(N.rango(N.ruido(5, 3), .35, .7, 0, .07), a, mezcla(a, (0, 0, 0), .5)), lin(0x4b4a48)), rug=N.rango(m, 0, 1, .46, .9), relieve=N.rango(r, .13, .2, 0, 1), prof=.0015)
    def ranurada(N): # frente del parante: doble fila de ranuras cada 5 cm
        o = N.xyz(N.uv()); x = N.mat('ABSOLUTE', N.mat('SUBTRACT', N.mat('MULTIPLY', o[0], .026), .013)); x = N.mat('ABSOLUTE', N.mat('SUBTRACT', x, .0062)); z = N.mat('ABSOLUTE', N.mat('MULTIPLY', N.mat('SUBTRACT', N.mat('FRACT', N.mat('MULTIPLY', o[1], 33)), .5), .05)); m = N.mat('MULTIPLY', N.rango(x, .0020, .0030, 1, 0), N.rango(z, .0125, .0150, 1, 0)); a = lin(0x9a9ea2)
        return dict(color=N.mezcla(m, a, lin(0x1c1e21)), rug=N.rango(m, 0, 1, .42, .9), relieve=N.mat('SUBTRACT', 1, m), prof=.0015)
    def zocalada(N): # chapa del zócalo con un nervio horizontal hundido
        v = N.mat('MULTIPLY', N.xyz(N.uv())[1], .1345); g = N.mat('ABSOLUTE', N.mat('SUBTRACT', v, .05)); m = N.rango(g, .010, .014, 1, 0); a = lin(0x6a6e74)
        return dict(color=N.mezcla(m, N.mezcla(N.rango(N.ruido(5, 3), .35, .7, 0, .15), a, mezcla(a, (0, 0, 0), .5)), mezcla(a, (0, 0, 0), .3)), rug=.5, relieve=N.mat('SUBTRACT', 1, m), prof=.004)
    perf, ranu, zoca = K.material('perforada', perforada), K.material('ranurada', ranurada), K.material('zocalada', zocalada)

    def perfil(pts, mat, tapas=False, x=(-.5, .5), cerrado=False, **kw):
        """chapa plegada a lo largo de X. pts = (y,z) recorriendo: abajo hacia el frente, frente hacia arriba, arriba hacia atrás. None corta la chapa"""
        T = list(pts) + ([pts[0]] if cerrado else []); V, F, U, s, L, ids = [], [], [], 0, x[1] - x[0], {}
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
    en_todos(perfil([(-.0305, z - .002), (-.3175, z - .002), None, (-.3335, z - .032), (-.3335, z), (-.0305, z)], chapa, nombre='estante', suave=30, uv=.75))
    en_todos(perfil([(-.3175, z - .002), (-.3175, z - .032), (-.3335, z - .032)], chapa, nombre='retorno', suave=30, uv=.4, detalle=0))
    en_todos(puntas([(-.0305, z - .002), (-.3175, z - .002), (-.3175, z - .032), (-.3335, z - .032), (-.3335, z), (-.0305, z)], chapa, nombre='canto', detalle=0, uv=.8))
    # --- portaprecios: canal de PVC con labio abajo y arriba, y papel inclinado hacia los ojos
    labio = [(-.3335, z - .042), (-.3470, z - .042), (-.3498, z - .0395), (-.3496, z - .0360), (-.3462, z - .0345)]; ceja = [(-.3415, z - .0070), (-.3446, z - .0060), (-.3450, z - .0028), (-.3425, z - .0002), (-.3335, z + .0002)]
    en_todos(perfil(labio + [None] + ceja, pvc, nombre='portaprecios', suave=80, uv=.8, detalle=1)); en_todos(puntas(labio + ceja, pvc, nombre='punta_pvc', detalle=0, uv=.8))
    al = hypot(.0047, .0275); inc = -atan2(.0047, .0275) * 180 / pi
    for x, et in ((-.25, [(8, 92, '$1.250', 0), (128, 92, '$2.400', 0), (248, 78, '$990', 1), (370, 92, '$3.150', 0)]), (.25, [(26, 92, '$1.780', 0), (150, 78, '$650', 1), (262, 92, '$4.300', 0), (388, 92, '$1.560', 0)])):
        K.copias(K.cartel(tira_precios(.5, al, et), .5, al, (x, -.3440, z - .02075), (inc, 0, 0), rug=.3, nombre='precios', uv=3.6), [((0, 0, h - z), r) for r in (0, 180) for h in PISOS if (r, h) != (0, z)])
    # --- ménsulas de chapa bajo cada estante volado (las caras y, solo de cerca, el canto)
    b = z - .002; M = [(-.0305, b), (-.314, b), (-.314, b - .026), (-.165, b - .046), (-.075, b - .080), (-.044, b - .108), (-.0305, b - .108)]; n = len(M)
    caras = K.pieza([(q, *p) for q in (.497, .5) for p in M], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))], gris, nombre='mensula', detalle=1, uv=.9)
    filo = K.pieza([(q, *p) for q in (.497, .5) for p in M[1:]], [(i, i + 1, n + i, n - 1 + i) for i in range(n - 2)], gris, nombre='mensula_canto', detalle=0, uv=.5, suave=50)
    for o in (caras, filo): K.copias(o, [((dx, 0, h - z), r) for r, dxs in ((0, (0, -.997)), (180, (0, .997))) for h in PISOS[1:] for dx in dxs if (r, dx, h) != (0, 0, z)])
    # --- panel perforado: medio ancho x un nivel, espejado y repetido
    K.espejo(en_todos(K.pieza([(-.47, -.022, z), (0, -.022, z), (0, -.022, z + .45), (-.47, -.022, z + .45)], [(0, 1, 2, 3)], perf, uvs=[[(u * .47, v * .45) for u, v in Q]], cartel=[Q], nombre='panel', uv=1.7)), 'X')
    # --- parantes de tubo 30 x 60: frente ranurado (textura más ancha que alta en px/m), costado y aristas
    a, c = .1485, 1.802
    r = K.pieza([(-.498, -.03, .15), (-.472, -.03, .15), (-.472, -.03, 1.80), (-.498, -.03, 1.80)], [(0, 1, 2, 3)], ranu, uvs=[[(u * .026 * 2.6, v * 1.65) for u, v in Q]], cartel=[Q], nombre='ranuras', uv=1.85); K.copias(r, [((.97, 0, 0), 0), ((0, 0, 0), 180), ((-.97, 0, 0), 180)])
    K.copias(K.pieza([(.5, -.028, a), (.5, .028, a), (.5, .028, c), (.5, -.028, c)], [(0, 1, 2, 3)], gris, uvs=[[(0, 0), (.056, 0), (.056, c - a), (0, c - a)]], nombre='costado', uv=.6), [((0, 0, 0), 180)])
    V, F, U, s = [], [], [], 0
    for tramo in ([(-.5, -.028), (-.498, -.030)], [(-.472, -.030), (-.470, -.028), (-.470, -.022)]):
        for p, q in zip(tramo, tramo[1:]): l = hypot(p[0] - q[0], p[1] - q[1]); i = len(V); V += [(*p, a), (*q, a), (*q, c), (*p, c)]; F.append((i, i + 1, i + 2, i + 3)); U.append([(s, 0), (s + l, 0), (s + l, c - a), (s, c - a)]); s += l
        s += .1
    ar = K.pieza(V, F, gris, uvs=U, nombre='aristas', uv=.5, detalle=1); K.espejo(ar, 'X'); K.espejo(ar, 'Y')
    # --- zócalo con nervio, sobre patines regulables
    K.copias(K.pieza([(-.5, -.3, .014), (.5, -.3, .014), (.5, .3, .014), (-.5, -.3, .1485), (.5, -.3, .1485), (.5, .3, .1485)], [(0, 1, 4, 3), (1, 2, 5, 4)], zoca, uvs=[[(u * w + k, v * .1345) for u, v in Q] for w, k in ((1, 0), (.6, 2))], cartel=[Q, Q], nombre='zocalo', uv=.8), [((0, 0, 0), 180)])
    pat = K.cil(.02, .02, (.455, -.255, 0), goma, seg=8, b=0, nombre='patin', detalle=0, uv=.4); K.espejo(pat, 'X'); K.espejo(pat, 'Y')
    # --- remate superior: cenefa hueca de frente curvo con tapas plásticas en las puntas y moldura abajo
    lado = [(-.046, 1.80), (-.056, 1.90), (-.047, 1.974), (-.022, 2.0)]; K_ = [(-y, h) for y, h in lado[::-1]]
    perfil(lado + K_, remate, tapas=True, x=(-.499, .499), cerrado=True, nombre='remate', suave=62, uv=.9)
    K.copias(perfil([(-.044, 1.7985), (-.0515, 1.7985), (-.0525, 1.812), (-.047, 1.8135)], tapa, nombre='moldura', suave=30, uv=.5, detalle=1), [((0, 0, 0), 180)])
    fino = bezier([(-.0475, 1.7985), (-.0640, 1.900), (-.0600, 1.9995), (-.020, 2.0005), (0, 2.0005)], 9); fino += [(-y, h) for y, h in fino[-2::-1]]; m = len(fino)
    def dentro(p, e=.005): dx, dz = p[0], p[1] - 1.90; return (p[0] * (1 - e / .055), 1.90 + dz * (1 - e / .1) if dz > 0 else p[1])
    aros = [[(q, *p) for p in P] for q, P in ((.488, [dentro(p) for p in fino]), (.488, fino), (.5, fino), (.5, [dentro(p) for p in fino]))]
    K.espejo(K.pieza([p for A in aros for p in A], [(j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i) for j in range(3) for i in range(m - 1)], tapa, nombre='tapa_remate', suave=40, detalle=0, uv=.6), 'X')
    K.vista('jugador', (1.1, -2.6, 1.5), (0, 0, .95), 45)
    K.vista('precios', (.35, -.95, 1.35), (.05, -.3, 1.05), 32)
    K.vista('desde abajo', (.75, -1.0, 1.0), (.3, -.1, 1.5), 40)
    K.vista('punta', (1.3, -.75, 1.95), (.45, 0, 1.65), 36)
