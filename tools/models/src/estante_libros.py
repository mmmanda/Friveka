# Biblioteca de madera de doble frente, módulo de 1 m.
# 9 grupos chicos de libros (lomos dibujados a 2,4 px/mm) se reparten en otro orden, ancho y alto en los 10 estantes:
# comparten textura (lomos nítidos) y no se nota la repetición. Mueble: laterales con tablero, zócalo y cornisa moldurados.
from kit import *
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import glob

PPM = 2400 # píxeles por metro del dibujo de los lomos
TT = {'serif': 'LiberationSerif-Bold.ttf', 'sans': 'LiberationSans-Bold.ttf', 'negra': 'Inter-Black.otf', 'fina': 'Inter-SemiBold.otf', 'cond': 'Carlito-Bold.ttf', 'libro': 'Caladea-Bold.ttf'}
_F = {}
def fuente(q, n):
    if q not in _F: _F[q] = (glob.glob('/usr/share/fonts/**/' + TT[q], recursive=True) + ['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'])[0]
    return ImageFont.truetype(_F[q], max(6, int(n)))
def rgb(c): return np.array([(c >> 16 & 255) / 255, (c >> 8 & 255) / 255, (c & 255) / 255], 'f4')
def mm(v): return max(1, int(round(v * PPM / 1000)))

class Lomo:
    """dibujo de un lomo: color, altura (m), rugosidad y metal"""
    def __init__(s, w, h, c, rug):
        s.W, s.H = int(round(w * PPM)), int(round(h * PPM)); s.C = np.tile(rgb(c), (s.H, s.W, 1)); s.Z = np.zeros((s.H, s.W), 'f4'); s.R = np.full((s.H, s.W), rug, 'f4'); s.M = np.zeros((s.H, s.W), 'f4')
    def tinta(s, m, c, rug=None, metal=0, z=0):
        """aplica color c donde la máscara m (0..1)"""
        q = m[..., None]; s.C = s.C * (1 - q) + (rgb(c) if isinstance(c, int) else c) * q; s.M = s.M * (1 - m) + metal * m; s.Z += z * m
        if rug is not None: s.R = s.R * (1 - m) + rug * m
    def franja(s, a, b, c, x0=0, x1=1, **kw):
        """rectángulo entre alturas a y b (mm desde abajo) y fracciones de ancho x0..x1"""
        m = np.zeros((s.H, s.W), 'f4'); m[max(0, s.H - mm(b)):max(0, s.H - mm(a)), int(x0 * s.W):int(math.ceil(x1 * s.W))] = 1; s.tinta(m, c, **kw)
    def texto(s, t, a, b, c, f='sans', alto=.6, sube=True, horiz=False, esp=0, **kw):
        """texto centrado entre alturas a..b (mm). Vertical (sube o baja) u horizontal; alto = fracción del ancho del lomo que ocupa la letra"""
        L, G = (s.W * .86, mm(b - a)) if horiz else (mm(b - a), s.W * .9); n = (mm(b - a) if horiz else s.W) * alto * 1.4
        while True:
            F = fuente(f, n); e = esp * n; x = sum(F.getlength(q) + e for q in t) - e; bb = F.getbbox(t); y = bb[3] - bb[1]
            if (x <= L and y <= G) or n < 8: break
            n *= .96
        im = Image.new('L', (int(x) + 8, int(y) + 8), 0); d = ImageDraw.Draw(im); px = 4
        for q in t: d.text((px, 4 - bb[1]), q, 255, font=F); px += F.getlength(q) + e
        if not horiz: im = im.rotate(90 if sube else -90, expand=True)
        G_ = Image.new('L', (s.W, s.H), 0); G_.paste(im, ((s.W - im.width) // 2, s.H - mm((a + b) / 2) - im.height // 2)); s.tinta(np.asarray(G_, 'f4') / 255, c, **kw)
    def acabar(s, forma, r, comba=.0035):
        """volumen del lomo, juntas oscuras entre libros, cantos gastados y variación de tono"""
        x = (np.arange(s.W) + .5) / s.W * 2 - 1; hw = s.W / PPM / 2; d = (1 - np.abs(x)) * hw * 1000 # mm al canto
        if forma == 'curvo': z = comba * np.sqrt(np.maximum(0, 1 - (np.abs(x) * .97) ** 2.4))
        else: z = .0016 * np.sqrt(np.clip(1 - (1 - np.minimum(d, 2.2) / 2.2) ** 2, 0, 1))
        s.Z += z[None, :]; y = (np.arange(s.H) + .5)[::-1] / PPM * 1000; alto = s.H / PPM * 1000
        L = 1 - .62 * np.exp(-(d / 1.15) ** 2); L = L * (1 - (.16 * np.abs(x) ** 3 if forma == 'curvo' else 0)); V = 1 - .38 * np.exp(-y / 7) - .10 * np.exp(-(alto - y) / 3)
        g = Image.fromarray((r.random((max(2, s.H // 60), max(2, s.W // 20))) * 255).astype('u1')).resize((s.W, s.H), Image.BICUBIC); g = np.asarray(g, 'f4') / 255 - .5
        gasto = np.exp(-((alto - y) / 1.8) ** 2)[:, None] * (.35 + g) * .55 + np.exp(-(y / 1.6) ** 2)[:, None] * .12; gasto = np.clip(gasto, 0, 1)[..., None]; s.C = s.C * (1 - gasto) + (s.C * .45 + .5) * gasto
        s.C = np.clip(s.C * (L[None, :, None] * V[:, None, None]) * (1 + .10 * g[..., None]), 0, 1); s.R = np.clip(s.R + .12 * g, .08, 1); return s

ORO = 0xe2bd68
def cuero(w, h, c, t, sub, tej=0x6b1f1c, r=None):
    s = Lomo(w, h, c, .46); H = h * 1000; n = [14, H * .27, H * .43, H * .60, H * .77, H - 13] # nervios
    a, b = H * .43 + 5, H * .77 - 5; s.franja(a, b, tej, .05, .95, rug=.4); s.franja(H * .77 + 4, H - 17, tej, .05, .95, rug=.4)
    s.texto(t, a + 4, b - 4, ORO, 'serif', .60, rug=.3, metal=.55); s.texto(sub, H * .77 + 7, H - 20, ORO, 'serif', .8, horiz=True, rug=.3, metal=.55)
    y = (np.arange(s.H) + .5)[::-1] / PPM * 1000
    for q in (14, H * .27, H * .43, H * .77, H - 13):
        s.Z += (.0021 * np.exp(-((y - q) / 2.6) ** 2))[:, None]; s.C *= (1 - .30 * np.exp(-((y - q + 4.6) / 1.8) ** 2) + .12 * np.exp(-((y - q - 1) / 2) ** 2))[:, None, None]
        for e in (-6.4, 5.2): s.franja(q + e, q + e + 1.5, ORO, rug=.3, metal=.55)
    m = H * .185
    s.texto('◆', m - 9, m + 9, ORO, 'sin', .8, horiz=True, rug=.3, metal=.55) if 'sin' in TT else s.rombo(m, 7, ORO)
    return s.acabar('curvo', r)
def _rombo(s, y0, a, c):
    y = (np.arange(s.H) + .5)[::-1] / PPM * 1000 - y0; x = ((np.arange(s.W) + .5) - s.W / 2) / PPM * 1000; q = np.abs(y)[:, None] / a + np.abs(x)[None, :] / (a * .72); s.tinta(((q < 1) & (q > .45) | (q < .2)).astype('f4'), c, rug=.3, metal=.55)
Lomo.rombo = _rombo
def tela(w, h, c, t, sub, tin=ORO, f='serif', r=None, sube=True, tej=None):
    """tapa dura entelada con estampado"""
    s = Lomo(w, h, c, .82); H = h * 1000; me = .55 if tin == ORO else 0; kw = dict(rug=.35 if me else .7, metal=me)
    if tej is not None: s.franja(H * .34, H - 24, tej, .0, 1, rug=.6)
    for q in (15, 19, H - 17, H - 21): s.franja(q, q + 1.7, tin, **kw)
    s.texto(t, H * .34 + 4, H - 28, tin, f, .62, sube, **kw); s.texto(sub, 25, H * .34 - 8, tin, f, .34, sube, **kw); return s.acabar('curvo', r)
def rustica(w, h, c, t, sub, tin=0x222222, banda=None, ban2=None, f='sans', r=None, sube=True, alto=.62, rug=.42):
    """tapa blanda: bloque de color, título grande, autor y sello"""
    s = Lomo(w, h, c, rug); H = h * 1000; k = tin
    if banda is not None: s.franja(0, H * .30, banda)
    if ban2 is not None: s.franja(H * .30, H * .30 + 3, ban2); s.franja(H - 12, H, ban2)
    s.texto(t, H * .33 + 4, H - 15, k, f, alto, sube); cs = k if banda is None else (0xf4f0e6 if rgb(banda).mean() < .55 else 0x26282c); s.texto(sub, 24, H * .30 - 5, cs, 'cond', .46, sube)
    x = ((np.arange(s.W) + .5) - s.W / 2) / PPM * 1000; y = (np.arange(s.H) + .5)[::-1] / PPM * 1000 - 14; ra = min(5.5, w * 1000 * .27); s.tinta((np.hypot(x[None, :], y[:, None]) < ra).astype('f4'), cs); return s.acabar('plano', r)
def coleccion(w, h, c, num, banda, t, r=None, curvo=False, tin=0x25282c):
    """tomos de una misma colección: banda de color, número y título"""
    s = Lomo(w, h, c, .4); H = h * 1000; s.franja(H * .72, H * .93, banda); s.franja(H * .705, H * .713, banda); s.franja(8, 12, banda); s.texto(num, H * .74, H * .91, 0xfbfaf5 if rgb(banda).mean() < .7 else 0x25282c, 'negra', .52, horiz=True); s.texto(t, 18, H * .69, tin, 'fina', .56); return s.acabar('curvo' if curvo else 'plano', r)

# (ancho, alto, dibujo, color de tapa, tapa dura, facetas del lomo)
def biblioteca():
    B, N = 0xf0ece1, 0x23262b; V, M = 0x2c6b4c, 0x9ccfb0
    G = {}
    G['A'] = [(.036, .285, lambda r, i=i: cuero(.036, .285, 0x1f4d39, 'HISTORIA', 'I II III IV V'.split()[i], r=r), 0x1f4d39, 1, 1) for i in range(5)]
    G['B'] = [(.030, .235, lambda r: rustica(.030, .235, B, 'EL RÍO', 'NOVELA', 0x1d5a48, 0x1d5a48, f='libro', r=r), B, 0, 0),
              (.022, .210, lambda r: rustica(.022, .210, 0x2f7f86, 'MAREA', 'POEMAS', 0xf6f1e4, f='negra', r=r), 0x2f7f86, 0, 0),
              (.037, .250, lambda r: tela(.037, .250, 0x7a2430, 'LA CASA', 'TOMO 1', r=r), 0x7a2430, 1, 2),
              (.025, .222, lambda r: rustica(.025, .222, 0xd9a43a, 'VIENTO', 'CUENTOS', N, f='sans', r=r), 0xd9a43a, 0, 0),
              (.031, .242, lambda r: rustica(.031, .242, 0xf5f3ec, 'NOCHE', 'NOVELA', 0x2a3f66, 0x2a3f66, 0xc9553a, f='libro', r=r), 0xf5f3ec, 0, 0)]
    G['C'] = [(.045, .335, lambda r: rustica(.045, .335, 0xf4f2ec, 'PINTURA', 'ARTE', N, 0xc9553a, f='negra', r=r, alto=.58), 0xf4f2ec, 1, 0),
              (.030, .305, lambda r: tela(.030, .305, 0x25385c, 'MAPAS', 'ATLAS', 0xf1ead6, 'libro', r=r), 0x25385c, 1, 0),
              (.040, .320, lambda r: tela(.040, .320, V, 'BOSQUES', 'FLORA', 0xf1ead6, 'libro', r=r, tej=0x1e4e38), V, 1, 2)]
    G['D'] = [(.0195, .195, lambda r, i=i, c=c, t=t: coleccion(.0195, .195, 0xf3efe3, str(i + 1), c, t, r=r), 0xf3efe3, 0, 0) for i, (c, t) in enumerate(((0x2c6b4c, 'LUNA'), (0xc9553a, 'FUEGO'), (0x2f6f9a, 'AGUA'), (0xd9a43a, 'TRIGO'), (0x7a3a6a, 'TARDE'), (0x2f7f86, 'ISLA')))]
    G['E'] = [(.026, .240, lambda r: rustica(.026, .240, M, 'JARDÍN', 'HUERTA', 0x1c4a36, f='negra', r=r), M, 0, 0),
              (.047, .262, lambda r: cuero(.047, .262, 0x5f3a22, 'LEYES', 'XII', 0x24211f, r=r), 0x5f3a22, 1, 2),
              (.024, .222, lambda r: rustica(.024, .222, B, 'COPLAS', 'POEMAS', 0x9a3427, f='libro', r=r), B, 0, 0),
              (.031, .250, lambda r: tela(.031, .250, 0x2b2d33, 'TEATRO', 'OBRAS', r=r), 0x2b2d33, 1, 0)]
    G['F'] = [(.031, .250, lambda r: tela(.031, .250, 0x31608c, 'CIENCIA', 'FÍSICA', 0xf4f0e4, 'sans', r=r), 0x31608c, 1, 0),
              (.025, .232, lambda r: rustica(.025, .232, 0xf3efe4, 'COCINA', 'RECETAS', 0xb8442f, f='negra', r=r), 0xf3efe4, 0, 0)]
    G['G'] = [(.046, .250, lambda r: tela(.046, .250, 0x8c3b2a, 'ARQUITECTURA', 'OBRAS', 0xf3ead2, 'libro', r=r, sube=False), 0x8c3b2a, 1, 0),
              (.033, .222, lambda r: rustica(.033, .222, 0xeeeadf, 'CIUDADES', 'FOTOS', 0x25385c, 0x25385c, f='negra', r=r, sube=False), 0xeeeadf, 0, 0)]
    G['H'] = [(.031, .262, lambda r, i=i: coleccion(.031, .262, (0xf4f3ee, M)[i % 2], str(i + 1), (V, 0xf7f6f0)[i % 2], ('ÁLGEBRA', 'QUÍMICA', 'BIOLOGÍA', 'GEOLOGÍA')[i], r=r, curvo=True, tin=0x1c4a36), (0xf4f3ee, M)[i % 2], 1, 1) for i in range(4)]
    G['I'] = [(.034, .228, lambda r: rustica(.034, .228, 0x8fb8cf, 'EL TREN', 'NOVELA', 0x1f3450, 0x1f3450, f='sans', r=r), 0x8fb8cf, 0, 0),
              (.028, .275, lambda r: tela(.028, .275, 0xf1eee4, 'MÚSICA', 'PIANO', 0x2c6b4c, 'libro', r=r), 0xf1eee4, 1, 0),
              (.041, .290, lambda r: cuero(.041, .290, 0x1d4d57, 'VIAJES', 'II', 0x8a5a24, r=r), 0x1d4d57, 1, 2),
              (.022, .240, lambda r: rustica(.022, .240, 0xcc6a35, 'SOL', 'CUENTOS', 0xfaf4e6, f='negra', r=r), 0xcc6a35, 0, 0),
              (.030, .215, lambda r: rustica(.030, .215, 0xdfe8d6, 'PATIO', 'NOVELA', 0x2c6b4c, 0x2c6b4c, f='libro', r=r), 0xdfe8d6, 0, 0)]
    return G
FONDO = dict(A=.20, B=.165, C=.225, D=.135, E=.175, F=.17, G=.175, H=.19, I=.18) # profundidad de los libros
ANG = dict(F=13, G=90)

def corte(w, D, c, dura, r):
    """canto de arriba: hojas apiladas entre las dos tapas"""
    W, H = int(round(w * PPM)), int(round(D * PPM)); x = (np.arange(W) + .5) / PPM * 1000; an = w * 1000; hoja = np.repeat(r.random(W // 3 + 1), 3)[:W]; C = rgb(0xe9dfc6)[None, None] * (1 - .20 * hoja[None, :, None]) * np.ones((H, W, 1), 'f4'); C *= (1 - .07 * r.random((1, W, 1)))
    b = 2.6 if dura else 1.0; tapa = ((x < b) | (x > an - b)).astype('f4')[None, :, None]; Z = np.zeros((H, W), 'f4')
    if dura: C *= (1 - .45 * np.exp(-((np.minimum(x, an - x) - b) / 1.6) ** 2))[None, :, None]; Z -= .0025 * (1 - tapa[..., 0])
    C = C * (1 - tapa) + rgb(c) * tapa; y = (np.arange(H) + .5)[::-1] / PPM * 1000; lo = np.clip((4.5 if dura else 1.5) - y, 0, 1)[:, None, None]; C = C * (1 - lo) + rgb(c) * lo; return C * (1 - .55 * np.exp(-(np.minimum(x, an - x) / .9) ** 2))[None, :, None], Z

def rotulo(t):
    """portaetiqueta de latón con tarjeta"""
    s = Lomo(.104, .0215, 0xb8935a, .34); s.M[:] = .8; y = np.arange(s.H); x = np.arange(s.W); d = np.minimum(np.minimum(x, x[::-1])[None, :], np.minimum(y, y[::-1])[:, None]) / PPM * 1000; s.Z += .0016 * np.clip(d / 1.2, 0, 1); s.C *= (.72 + .4 * np.clip(d / 1.6, 0, 1))[..., None]
    m = (d > 2.6).astype('f4'); s.tinta(m, 0xf6f1e3, .7, 0, -.0014); s.C *= (1 - .3 * np.exp(-((d - 2.7) / .8) ** 2) * m)[..., None]; s.texto(t, 3.4, 18.1, 0x25282c, 'fina', .72, horiz=True, esp=.06); return s

class Atlas:
    """junta todos los dibujos en una sola imagen"""
    def __init__(s, W, H): s.W, s.H = W, H; s.C = np.full((H, W, 3), .5, 'f4'); s.D = np.zeros((H, W, 3), 'f4'); s.D[..., 1] = .7; s.x = s.y = s.fila = 2
    def poner(s, C, Z, R, M):
        h, w = C.shape[:2]
        if s.x + w + 4 > s.W: s.x = 2; s.y += s.fila + 6; s.fila = 0
        assert s.y + h + 2 <= s.H, 'atlas chico'
        def pega(D, S): S = np.pad(S, ((2, 2), (2, 2), (0, 0)), 'edge'); D[s.y - 2:s.y + h + 2, s.x - 2:s.x + w + 2] = S
        pega(s.C, C); pega(s.D, np.stack([np.broadcast_to(q, (h, w)) for q in (Z, R, M)], 2)); r = (s.x / s.W, 1 - (s.y + h) / s.H, w / s.W, h / s.H); s.x += w + 5; s.fila = max(s.fila, h); return r
    def material(s, K, nombre):
        def im(n, a): q = bpy.data.images.new(n, s.W, s.H, alpha=False, float_buffer=True, is_data=True); q.pixels.foreach_set(np.concatenate([a[::-1], np.ones((s.H, s.W, 1), 'f4')], 2).astype('f4').ravel()); q.update(); q.pack(); return q
        L = np.where(s.C <= .04045, s.C / 12.92, ((s.C + .055) / 1.055) ** 2.4); a, b = im('lomos_c', L), im('lomos_d', s.D)
        def f(N): d = N.xyz(N.imagen(b, N.uv(), 'EXTEND')[0]); return dict(color=N.imagen(a, N.uv(), 'EXTEND')[0], rug=d[1], metal=d[2], relieve=d[0], prof=1.0)
        return K.material(nombre, f)

def area2(P): return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1]))) / 2
def con_uv(K, V, F, U, mat, dens=1, cartel=None, **kw):
    """pieza con UV propias en 'metros de textura': la densidad queda exactamente como se dibujó"""
    a3 = 0
    for f in F: p = [Vector(V[i]) for i in f]; a3 += sum(((p[i] - p[0]).cross(p[i + 1] - p[0]) for i in range(1, len(p) - 1)), Vector()).length / 2
    return K.pieza(V, F, mat, uvs=U, cartel=cartel, uv=dens * sqrt(sum(area2(u) for u in U) / a3), **kw)

def tira(K, perfil, mat, x0=-.5, x1=.5, ku=.4, kv=None, mtapa=None, dens=1, ktapa=.6, **kw):
    """moldura a lo largo de X: perfil [(y, z)…] recorrido de arriba-atrás hacia el frente y abajo (la cara exterior queda a la izquierda)"""
    n = len(perfil); V = [(x, y, z) for x in (x0, x1) for y, z in perfil]; F, U = [], []; v = 0; kv = kv or [1] * (n - 1)
    for i in range(n - 1): d = hypot(perfil[i + 1][0] - perfil[i][0], perfil[i + 1][1] - perfil[i][1]) * kv[i]; F.append((i, i + 1, n + i + 1, n + i)); U.append([(x0 * ku, -v), (x0 * ku, -v - d), (x1 * ku, -v - d), (x1 * ku, -v)]); v += d
    if mtapa: # testas aparte, con la veta a lo largo de Y
        FT, UT = [], []
        for k, inv in ((0, 1), (1, 0)): f = [k * n + i for i in range(n)]; f = f[::-1] if inv else f; FT.append(tuple(f)); UT.append([(V[i][1] * ktapa * (1 if k else -1) + 5 + 3 * k, V[i][2] * ktapa) for i in f])
        K.espejo(con_uv(K, V, FT, UT, mtapa, dens, **{**kw, 'nombre': kw['nombre'] + '_testa'}), 'Y')
    return con_uv(K, V, F, U, mat, dens, **kw)

# ---- mueble ----
YL, YE, YZ, YC = .335, .328, .354, .370 # medio fondo: lateral, estante, zócalo, cornisa
EL, EE, Z0, ZC = .036, .028, .100, 2.268 # espesor de lateral y estante, alto del zócalo, arranque de la cornisa
LUZ = [.436, .420, .404, .394] # altura libre de cada estante (el último llega a la cornisa)
ZE = [Z0]
for q in LUZ: ZE.append(ZE[-1] + EE + q)

def modelo(K):
    K.ao = .30; K.fuerza_ao = .76
    mx, mz = K.madera(0xb98d5a, eje='X', brillo=.42, veta=.8), K.madera(0xb98d5a, eje='Z', brillo=.42, veta=.8); fo = K.madera(0xa87d4d, eje='Z', brillo=.55, veta=.7, listones=.09)
    my = K.madera(0xb98d5a, eje='Y', brillo=.45, veta=.7)
    r = np.random.default_rng(7); xi = .5 - EL
    # --- laterales: tabla de 36 mm de cantos redondeados; por fuera, bastidor con dos tableros rehundidos (horneados)
    c = .005; sec = [(.5, 0), (.5, -YL + c), (.5 - c, -YL), (xi + c, -YL), (xi, -YL + c), (xi, 0)]; kh = [.62, 1, 1, 1, .34]; V, F, U = [], [], []; u = 0; H = ZC + .004
    for x, y in sec: V += [(x, y, 0), (x, y, H)]
    for i in range(5): d = hypot(sec[i + 1][0] - sec[i][0], sec[i + 1][1] - sec[i][1]) * kh[i]; F.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2)); U.append([(-u, 0), (-u, H * .32), (-u - d, H * .32), (-u - d, 0)]); u += d
    lat = con_uv(K, V, F, U, mz, nombre='lateral', suave=50); K.espejo(lat, 'X'); K.espejo(lat, 'Y')
    # dos tableros por costado, simétricos en Y: rebaje de 9 mm dibujado en color y relieve
    N, d = K.M[mz]['N'], K.M[mz]['d']; p = N.xyz(N.pos()); fuera = N.mat('GREATER_THAN', p[0], .4995); dist = -9
    for za, zb in ((.195, 1.160), (1.240, H - .064)):
        q = N.mat('MINIMUM', N.mat('MINIMUM', N.mat('SUBTRACT', p[2], za), N.mat('SUBTRACT', zb, p[2])), N.mat('ADD', p[1], YL - .066)); dist = q if za < 1 else N.mat('MAXIMUM', dist, q)
    ramp = lambda a, b, c, e: N.mat('MULTIPLY', N.rango(dist, a, b, c, e), fuera)
    d['color'] = N.mezcla(ramp(.0, .002, 0, 1), d['color'], N.mezcla(N.rango(dist, .002, .013, .42, 0), d['color'], lin(0x4a2f18)))
    d['color'] = N.mezcla(N.mat('MULTIPLY', ramp(-.006, -.001, 0, .4), N.rango(dist, -.001, 0, 1, 0)), d['color'], lin(0xf0d3a0))
    d['relieve'] = N.mat('ADD', N.mat('MULTIPLY', d['relieve'], d['prof']), ramp(0, .012, 0, -.0055)); d['prof'] = 1.0
    # --- fondo central machimbrado (una cara por frente)
    f0 = con_uv(K, [(-xi, -.006, Z0 + EE), (xi, -.006, Z0 + EE), (xi, -.006, ZC), (-xi, -.006, ZC)], [(0, 1, 2, 3)], [[(-xi * .24, 0), (xi * .24, 0), (xi * .24, 2.1 * .15), (-xi * .24, 2.1 * .15)]], fo, nombre='fondo'); K.copias(f0, [((0, 0, 0), 180)])
    # --- estantes de doble frente con canto redondeado
    e = tira(K, [(-.006, EE), (-YE + .005, EE), (-YE, EE - .005), (-YE, .005), (-YE + .005, 0), (-.006, 0)], mx, -xi, xi, .42, [.30, 1.2, 1.2, 1.2, .36], nombre='estante', suave=50)
    e.matrix_world = Matrix.Translation((0, 0, ZE[2])); K.copias(e, [((0, 0, z - ZE[2]), 0) for i, z in enumerate(ZE) if i != 2]); K.espejo(e, 'Y')
    # --- zócalo y cornisa moldurados
    z = tira(K, [(-YE + .01, Z0), (-YL - .003, Z0), (-YL - .006, Z0 - .008), (-YZ + .006, Z0 - .021), (-YZ, Z0 - .027), (-YZ, 0)], mx, ku=.42, mtapa=my, nombre='zocalo', suave=50); K.espejo(z, 'Y')
    cor = [(0, 2.4), (-YC + .006, 2.4), (-YC, 2.394), (-YC, 2.374), (-YC + .004, 2.370), (-YC + .012, 2.362), (-YC + .020, 2.349), (-YC + .024, 2.334), (-YC + .019, 2.330), (-YC + .019, 2.321), (-YL - .006, 2.317), (-YL - .006, ZC), (0, ZC)]
    co = tira(K, cor, mx, ku=.42, kv=[.2] + [1] * 10 + [.3], mtapa=my, nombre='cornisa', suave=50); K.espejo(co, 'Y')
    # --- libros
    G = biblioteca(); at = Atlas(3600, 2100); R = {}
    for g, L in G.items():
        for i, b in enumerate(L): s = b[2](r); R[g, i] = at.poner(s.C, s.Z, s.R, s.M)
    for g, L in G.items():
        for i, b in enumerate(L): C, Z = corte(b[0], FONDO[g], b[3], b[4], r); R[g, i, 't'] = at.poner(C, Z, .85, 0)
    for g, L in G.items():
        for i, b in enumerate(L): T = np.tile(rgb(b[3]) * .9, (96, 64, 1)) * (1 + .06 * (r.random((96, 64, 1)) - .5)); T[:, 5:8] *= .6; T[:, 8:10] = T[:, 8:10] * .7 + .25; T[:, -3:] *= .75; T[:3] = rgb(0xd9cfb6); T *= (1 - .3 * np.linspace(0, 1, 96) ** 4)[:, None, None]; R[g, i, 'c'] = at.poner(np.clip(T, 0, 1).astype('f4'), 0, .6, 0)
    ROT = ['NOVELA', 'HISTORIA', 'CIENCIAS', 'ARTE', 'INFANTIL']
    for i, t in enumerate(ROT): s = rotulo(t); R['r', i] = at.poner(s.C, s.Z, s.R, s.M)
    cols = [b[3] for L in G.values() for b in L]; q = random.Random(5)
    for v in range(3):
        W, H = 420, 120; C = np.zeros((H, W, 3), 'f4'); x = 0
        while x < W:
            w = q.randint(9, 20); c = rgb(q.choice(cols)) * q.uniform(.8, 1.0); C[:, x:x + w] = c; b = q.randint(20, 80); C[b:b + q.randint(8, 24), x + 2:x + w - 2] = c * .45 if c.mean() > .5 else c * .4 + .5; C[:, x:x + 2] *= .6; x += w
        C *= (1 - .35 * np.linspace(0, 1, H) ** 6)[:, None, None]; R['f', v] = at.poner(C * .82, 0, .6, 0)
    lib = at.material(K, 'lomos')
    if os.environ.get('VER_ATLAS'): Image.fromarray((np.clip(at.C, 0, 1) * 255).astype('u1')).save(os.path.join(K.out, 'atlas.png'))
    def en(k, u, v): q = R[k]; return (q[0] + q[2] * u, q[1] + q[3] * v)
    def grupo(g):
        L = G[g]; D = FONDO[g]; an = radians(ANG.get(g, 0)); acost = g == 'G'; x = [0]; b0 = []
        for b in L: b0.append(-x[-1] * tan(an) if 0 < an < 1 else 0); x.append(x[-1] + b[0])
        if acost: b0 = [0, .012]
        VF, FF, UF, CF = [], [], [], []; VS, FS, US, CS = [], [], [], []; pts = []
        for i, b in enumerate(L):
            a, z, lo, hi = x[i], x[i + 1], b0[i], b0[i] + b[1]; com = .0055
            med = []; col = [(0, 0)] + med + [(1, 0)]; pts.append([(a + (z - a) * t, -q) for t, q in col])
            for (t0, q0), (t1, q1) in zip(col, col[1:]):
                izq = [hh for hh in ([b0[i - 1] + L[i - 1][1]] if i and t0 == 0 else []) if lo + .002 < hh < hi - .002]; der = [hh for hh in ([b0[i + 1] + L[i + 1][1]] if i + 1 < len(L) and t1 == 1 else []) if lo + .002 < hh < hi - .002]
                P = [(t0, q0, lo), (t1, q1, lo)] + [(t1, q1, hh) for hh in der] + [(t1, q1, hi), (t0, q0, hi)] + [(t0, q0, hh) for hh in izq]; n = len(VF); VF += [(a + (z - a) * t, -q, hh) for t, q, hh in P]; FF.append(tuple(range(n, n + len(P)))); UF.append([(a + (z - a) * t, hh) for t, q, hh in P]); CF.append([en((g, i), t, (hh - lo) / b[1]) for t, q, hh in P])
        # cintas: tapas y cantos superiores desplegados en una sola franja
        KT_, KR, KE, KD = .72, .5, .20, .34; u = 0; ids = {}
        def vert(xx, yy, zz):
            q = (round(xx, 5), round(yy, 5), round(zz, 5))
            if q not in ids: ids[q] = len(VS); VS.append((xx, yy, zz))
            return ids[q]
        def cara(P, UU, CC): FS.append(tuple(vert(*p) for p in P)); US.append(UU); CS.append(CC)
        def lado(xx, za, zb, signo, k, i, u):
            """cara lateral de tapa; za = lado de la cinta que llega primero"""
            d = abs(zb - za) * k; P = [(xx, 0, za), (xx, 0, zb), (xx, D, zb), (xx, D, za)]; UU = [(u, 0), (u + d, 0), (u + d, D * KD), (u, D * KD)]; cara(P, UU, [en((g, i, 'c'), t, float(z_ == max(za, zb))) for t, z_ in ((0, za), (0, zb), (1, zb), (1, za))]); return u + d
        if not acost: u = lado(0, b0[0], b0[0] + L[0][1], -1, KE, 0, u)
        for i, b in enumerate(L):
            hi = b0[i] + b[1]; w = b[0]; fr = pts[i]; P = [(p[0], p[1], hi) for p in fr] + [(x[i + 1], D, hi), (x[i], D, hi)]; cara(P, [(u + (p[0] - x[i]) * KT_, p[1] * KD) for p in P], [en((g, i, 't'), (p[0] - x[i]) / w, max(0, p[1]) / D) for p in P]); u += w * KT_
            if i + 1 < len(L):
                h2 = b0[i + 1] + L[i + 1][1]
                if abs(h2 - hi) > .0005: u = lado(x[i + 1], hi, h2, 0, KR if not acost else 1, i if hi > h2 else i + 1, u)
        lado(x[-1], b0[-1] + L[-1][1], b0[-1], 1, KE if not acost else .55, len(L) - 1, u)
        if acost: # extremo derecho: canto inferior de los libros acostados
            u = 3
            for i, b in enumerate(L): P = [(x[i + 1], 0, b0[i]), (x[i], 0, b0[i]), (x[i], D, b0[i]), (x[i + 1], D, b0[i])]; n = len(VS); VS.extend(P); FS.append((n, n + 1, n + 2, n + 3)); US.append([(u, 0), (u + b[0] * KT_, 0), (u + b[0] * KT_, D * KD), (u, D * KD)]); CS.append([en((g, i, 't'), t, v) for t, v in ((1, 0), (0, 0), (0, 1), (1, 1))]); u += b[0] * KT_
        dx = max(max(0, -(p[0] * cos(an) - p[2] * sin(an))) for p in VF); rot = lambda p: (p[0] * cos(an) - p[2] * sin(an) + dx, p[1], p[0] * sin(an) + p[2] * cos(an)); VF, VS = [rot(p) for p in VF], [rot(p) for p in VS]
        a = con_uv(K, VF, FF, UF, lib, 1.30, CF, nombre='lomos' + g, suave=48, detalle=1); b = con_uv(K, VS, FS, US, lib, 1.0, CS, nombre='cantos' + g, suave=30, detalle=0); return (a, b), max(p[0] for p in VF)
    # orden de los grupos en cada estante (de abajo hacia arriba). g/A = libros acostados sobre la enciclopedia
    ORDEN = ORD
    piezas = {g: grupo(g) for g in G}; usos = {g: [] for g in G}; fondos = []; q = random.Random(11); libre = 2 * xi - .006
    for s, fila in enumerate(ORDEN):
        cara_, est = divmod(s, 5); an = sum(piezas[g][1] for g in fila if g.isupper()); sx = max(.94, min(1.07, libre / an)); xx = -xi + .003; luz = (LUZ + [ZC - ZE[4] - EE])[est]
        if an * sx > libre + .001 or an * sx < libre - .03: print('fila', s, fila, 'ancho', round(an, 3), 'de', round(libre, 3))
        tramos = []
        for g in fila:
            w = piezas[g.upper()][1]; al = max(b[1] for b in G[g.upper()]); sz = min(q.uniform(.95, 1.07), (luz - .03) / al) if g.isupper() and g != 'G' else 1; y = -.300 + q.uniform(-.011, .009)
            if g == 'g': M = Matrix.Translation((ant[0] + (ant[1] - w) / 2 + .004, y + .012, ant[2]))
            else:
                M = Matrix.Translation((xx, y, ZE[est] + EE + .0004)) @ Matrix.Diagonal((sx, 1, sz, 1))
                ant = (xx, w * sx, ZE[est] + EE + sz * al + .001)
                h = sz * min(b[1] for b in G[g.upper()]) - .006; h = .062 if g == 'G' else h
                if tramos and abs(tramos[-1][2] - h) < .05 and h > .1: tramos[-1][1] = xx + w * sx; tramos[-1][2] = min(tramos[-1][2], h)
                else: tramos.append([xx, xx + w * sx, h])
                xx += w * sx
            usos[g.upper()].append((abs(est - 2) + 3 * cara_ + 9 * (g == 'g'), len(usos[g.upper()]), (Matrix.Rotation(pi, 4, 'Z') if cara_ else Matrix.Identity(4)) @ M))
        fondos.append((cara_, est, tramos))
    # tiras pintadas dentro del bloque de libros (niveles medio y lejano; de cerca quedan tapadas). Un cuadro por variante,
    # horneado como un punto de 2 mm al aire (si se hornea tapado sale negro) y estirado en cada tramo
    bases = []
    for v in range(3):
        u0, u1 = .05 + .3 * v, .35 + .3 * v
        o = con_uv(K, [(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)], [(0, 1, 2, 3)], [[(0, 0), (.3, 0), (.3, .22), (0, .22)]], lib, .45 * 500, [[en(('f', v), a, b) for a, b in ((u0, 0), (u1, 0), (u1, .8), (u0, .8))]], nombre='fila%d' % v)
        o.matrix_world = Matrix.Translation((.18 + .08 * v, -YE - .001, ZE[2] + .013)) @ Matrix.Diagonal((.002, 1, .002, 1)); bases.append(o)
    k_ = 0
    for cara_, est, tramos in fondos:
        for a, b, h in tramos:
            o = bases[k_ % 3]; k_ += 1; M = (Matrix.Rotation(pi, 4, 'Z') if cara_ else Matrix.Identity(4)) @ Matrix.Translation((a, -.272, ZE[est] + EE + .0004)) @ Matrix.Diagonal((b - a, 1, h, 1))
            K.P[o.name]['cop'].append(M @ o.matrix_world.inverted())
    for g, U_ in usos.items():
        U_.sort(key=lambda t: t[:2])
        for o in piezas[g][0]: o.matrix_world = U_[0][2]; K.P[o.name]['cop'] += [m[2] @ U_[0][2].inverted() for m in U_[1:]]
    # --- portaetiquetas de latón en el canto de cada estante
    for i in range(5):
        w, h = .052, .01075; t = con_uv(K, [(-w, 0, -h), (w, 0, -h), (w, 0, h), (-w, 0, h)], [(0, 1, 2, 3)], [[(-w, -h), (w, -h), (w, h), (-w, h)]], lib, 1.15, [[en(('r', i), *p) for p in ((0, 0), (1, 0), (1, 1), (0, 1))]], nombre='rotulo', detalle=0)
        t.matrix_world = Matrix.Translation((0, -YE - .0015, ZE[i] + EE / 2)); K.copias(t, [((0, 0, 0), 180)])
    K.vista('jugador', (.9, -2.2, 1.7), (0, 0, 1.15), 45); K.vista('lomos', (.15, -1.15, 1.45), (-.02, -.3, 1.15), 40); K.vista('canto', (1.05, -.95, 2.25), (.38, -.25, 2.2), 38); K.vista('abajo', (-.75, -1.15, 1.3), (-.15, -.3, .33), 42)
ORD = ['IBFCAED', 'CHDBEIA', 'DIEAgFBC', 'EHFDGI', 'DABICFH', 'HECBAFI', 'BFDIGH', 'HCEAgIBF', 'EFBDCHA', 'CDAHIBE']
