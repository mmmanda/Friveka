# Fila de productos en caja de cartón: fideos con ventana, cereal, té en saquitos y galletitas de agua.
# Cada producto tiene UNA sola tapa, UN frente y UN costado (textura compartida) y todas las cajas de la fila son copias.
# Las fotos de los envases (tazón, taza, galletitas, moñitos) se modelan y se renderizan acá mismo; el diseño gráfico se dibuja con PIL.
from kit import *
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

# ====================================================== fotos de producto ======================================================
VERSION = 5
class Foto:
    """escena aparte (no toca la del kit) para sacar la foto del producto con fondo transparente"""
    def __init__(s, nombre): s.sc = bpy.data.scenes.new('foto_' + nombre); s.col = s.sc.collection; s.obs = []; s.ms = []
    def mat(s, color, rug=.5, coat=0, trans=0, sub=0):
        m = bpy.data.materials.new('foto'); m.use_nodes = True; N = Nodos(m); b = N.n('BsdfPrincipled'); o = N.n('OutputMaterial'); N.nt.links.new(b.outputs[0], o.inputs[0]); c = color(N) if callable(color) else lin(color); N.put(b.inputs['Base Color'], c); b.inputs['Roughness'].default_value = rug; b.inputs['Coat Weight'].default_value = coat; b.inputs['Transmission Weight'].default_value = trans
        if sub: b.inputs['Subsurface Weight'].default_value = sub; b.inputs['Subsurface Radius'].default_value = (.06, .035, .015)
        s.ms.append(m); return m
    def malla(s, V, F, m, M=None, colores=None, suave=True):
        me = bpy.data.meshes.new('foto'); me.from_pydata([tuple(v) for v in V], [], [tuple(f) for f in F]); me.polygons.foreach_set('use_smooth', [suave] * len(me.polygons)); me.materials.append(m)
        if colores is not None: a = me.color_attributes.new('col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.concatenate([colores, np.ones((len(colores), 1))], 1).astype('f4').ravel())
        return s.obj(me, M)
    def obj(s, me, M=None):
        o = bpy.data.objects.new('foto', me); s.col.objects.link(o); s.obs.append(o)
        if M is not None: o.matrix_world = M
        return o
    def torno(s, pf, m, seg=72, M=None):
        n = len(pf); V = [(r * cos(2 * pi * i / seg), r * sin(2 * pi * i / seg), z) for r, z in pf for i in range(seg)]; return s.malla(V, [(q * seg + i, q * seg + (i + 1) % seg, (q + 1) * seg + (i + 1) % seg, (q + 1) * seg + i) for q in range(n - 1) for i in range(seg)], m, M)
    def luz(s, de, a, tam, w, c=(1, 1, 1)):
        l = bpy.data.lights.new('foto', 'AREA'); l.energy = w; l.size = tam; l.color = c; o = bpy.data.objects.new('foto', l); s.col.objects.link(o); s.obs.append(o); o.location = de; o.rotation_euler = (Vector(a) - Vector(de)).to_track_quat('-Z', 'Y').to_euler()
    def sacar(s, ruta, ojo, mira, fov, tam, mundo=.55, muestras=36, expo=0):
        tam = (int(tam[0] * .66), int(tam[1] * .66)); sc = s.sc; w = bpy.data.worlds.new('foto'); w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (1, .98, .95, 1); bg.inputs[1].default_value = mundo; sc.world = w
        c = bpy.data.cameras.new('foto'); c.angle = radians(fov); o = bpy.data.objects.new('foto', c); s.col.objects.link(o); s.obs.append(o); o.location = ojo; o.rotation_euler = (Vector(mira) - Vector(ojo)).to_track_quat('-Z', 'Y').to_euler(); sc.camera = o
        r = sc.render; r.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = muestras; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 6; r.film_transparent = True; r.resolution_x, r.resolution_y = tam; r.resolution_percentage = 100; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.filepath = ruta; sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = expo
        bpy.ops.render.render(write_still=True, scene=sc.name)
        for q in s.obs: d = q.data; bpy.data.objects.remove(q); (bpy.data.meshes if isinstance(d, bpy.types.Mesh) else bpy.data.lights if isinstance(d, bpy.types.Light) else bpy.data.cameras).remove(d)
        bpy.data.scenes.remove(sc); [bpy.data.materials.remove(m) for m in s.ms]; bpy.data.worlds.remove(w)

def TR(x, y, z, rx=0, ry=0, rz=0, e=1): return Matrix.Translation((x, y, z)) @ Euler((radians(rx), radians(ry), radians(rz))).to_matrix().to_4x4() @ Matrix.Scale(e, 4)
def ruido3(P, esc, sem=0):
    """ruido suave barato: suma de senos"""
    R = np.random.default_rng(sem); a = np.zeros(len(P))
    for k in range(9): d = R.normal(size=3); d /= np.linalg.norm(d); a += np.sin(P @ d * esc * R.uniform(.6, 1.9) + R.uniform(0, 6.28)) / 9 ** .5
    return a

def foto_cereal(ruta):
    F = Foto('cereal'); rnd = random.Random(5)
    loza = F.mat(0x1f55b5, .12, .6); blanco = F.mat(0xffffff, .15, .5); leche = F.mat(0xfffaf0, .18, 0, 0, .3); aros = [F.mat((lambda c: lambda N: N.n('Attribute', attribute_name='col').outputs[0])(0), .42, .55) for _ in range(1)]
    ext = suave([(.30, -.62), (.36, -.60), (.40, -.55), (.62, -.42), (.86, -.18), (1.0, .10), (1.03, .16)], 6); F.torno([(.001, -.62)] + [(a, c) for a, c in ext], loza)
    F.torno([(1.03, .16), (1.028, .185), (1.0, .19), (.975, .17), (.95, .08), (.80, -.15)], blanco); F.torno([(.001, .045), (.6, .045), (.93, .046), (.955, .06)], leche)
    def aro(M, sem):
        nu, nv = 40, 20; u = np.repeat(np.arange(nu), nv) * 2 * pi / nu; v = np.tile(np.arange(nv), nu) * 2 * pi / nv; R0, r0 = .115, .058; P = np.stack([(R0 + r0 * np.cos(v)) * np.cos(u), (R0 + r0 * np.cos(v)) * np.sin(u), r0 * .92 * np.sin(v)], 1); n = np.stack([np.cos(v) * np.cos(u), np.cos(v) * np.sin(u), np.sin(v)], 1); q = ruido3(P, 55, sem); q2 = ruido3(P, 150, sem + 50); P = P + n * (q * .0045 + q2 * .002)[:, None]
        t = np.clip(.5 + .33 * q + .2 * q2 + .25 * np.sin(v), 0, 1)[:, None]; col = np.array(lin(0xb8660f)) * (1 - t) + np.array(lin(0xf2b13c)) * t
        F.malla(P, [(i * nv + j, ((i + 1) % nu) * nv + j, ((i + 1) % nu) * nv + (j + 1) % nv, i * nv + (j + 1) % nv) for i in range(nu) for j in range(nv)], aros[0], M, col)
    puestos = []; k = 0
    for capa, (rm, alt) in enumerate(((.82, .075), (.60, .165), (.36, .25), (.14, .33))):
        for _ in range(260):
            a = rnd.random() * 2 * pi; q = rm * sqrt(rnd.random()); x, y = q * cos(a), q * sin(a); z = alt + rnd.uniform(-.01, .02)
            if all((x - X) ** 2 + (y - Y) ** 2 + ((z - Z) * 1.6) ** 2 > .185 ** 2 for X, Y, Z in puestos): puestos.append((x, y, z)); k += 1; aro(TR(x, y, z, rnd.uniform(-38, 38), rnd.uniform(-38, 38), rnd.uniform(0, 360)), k)
    for x, y, z, a, b, e in ((-.62, -.2, .66, 62, 25, 1.25), (-.22, -.1, .86, 40, -35, 1.1), (.30, -.2, .74, 70, -20, 1.35), (.70, -.1, .60, 48, 38, 1.1), (.02, .1, .62, 75, 15, 1.0)): k += 1; aro(TR(x, y, z, a, b, 0, e), k)
    F.luz((-2.6, -2.4, 3.6), (0, 0, 0), 1.6, 330, (1, .96, .9)); F.luz((3, -1, 1.6), (0, 0, .1), 2, 90, (1, .95, .88)); F.luz((.5, 3, 2.5), (0, 0, .2), 1.5, 160); F.sacar(ruta, (0, -4.3, 2.7), (0, 0, .13), 29, (900, 820), expo=-.45)

def foto_galletita(ruta):
    F = Foto('gal'); m = F.mat(lambda N: N.n('Attribute', attribute_name='col').outputs[0], .62)
    def gal(M, sem):
        n = 110; g = np.linspace(-1, 1, n); X, Y = np.meshgrid(g, g, indexing='ij'); X, Y = X.ravel(), Y.ravel()
        ang = np.arctan2(Y, X); d = (np.abs(X) ** 7 + np.abs(Y) ** 7) ** (1 / 7) # cuadrado de esquinas redondas
        ond = 1 + .022 * np.cos(26 * (np.where(np.abs(X) > np.abs(Y), Y, X)) * 1.0); px, py = X * ond * np.where(d > .01, np.maximum(np.abs(X), np.abs(Y)) / np.maximum(d, .01), 1), Y * ond * np.where(d > .01, np.maximum(np.abs(X), np.abs(Y)) / np.maximum(d, .01), 1)
        e = np.maximum(np.abs(X), np.abs(Y)); P = np.stack([px, py, np.zeros_like(px)], 1); r1 = ruido3(P, 7, sem); r2 = ruido3(P, 19, sem + 9); z = .10 * (1 - np.clip((e - .84) / .16, 0, 1) ** 2.2) + .022 * r1 + .009 * r2; hoyo = np.zeros_like(z)
        for a in (-.6, -.2, .2, .6):
            for b in (-.6, -.2, .2, .6): hoyo = np.maximum(hoyo, np.exp(-((px - a) ** 2 + (py - b) ** 2) / .0021))
        z -= .085 * hoyo; P[:, 2] = z; borde = np.clip((e - .80) / .2, 0, 1); t = np.clip(.30 + .33 * r1 + .12 * r2 + .5 * borde - .3 * hoyo * 0, 0, 1)[:, None]; col = np.array(lin(0xf6d79b)) * (1 - t) + np.array(lin(0xd08b35)) * t; col = col * (1 - .62 * hoyo[:, None])
        F.malla(P, [(i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1) for i in range(n - 1) for j in range(n - 1)], m, M, col)
        F.malla(P * (1, 1, 0) - (0, 0, .05), [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(n - 1) for j in range(n - 1)], m, M, col * .8)
        anillo = [(i, 0) for i in range(n)] + [(n - 1, j) for j in range(1, n)] + [(i, n - 1) for i in range(n - 2, -1, -1)] + [(0, j) for j in range(n - 2, 0, -1)]; id_ = [i * n + j for i, j in anillo]; L = len(id_); F.malla(np.concatenate([P[id_], P[id_] * (1, 1, 0) - (0, 0, .05)]), [(i, i + L, (i + 1) % L + L, (i + 1) % L) for i in range(L)], m, M, np.concatenate([col[id_], col[id_]]) * .85)
    # abanico de galletitas paradas, mirando a la cámara
    gal(TR(.70, .42, .74, 84, -17, 0, .98), 3); gal(TR(-.62, .22, .70, 82, 14, 0, .98), 7); gal(TR(.06, -.32, .60, 74, -5, 0, 1.0), 21)
    F.luz((-2.8, -3, 3.4), (0, 0, .6), 1.2, 330, (1, .96, .9)); F.luz((3, -2, 1), (0, 0, .6), 2, 60); F.luz((0, 2.5, 3), (0, 0, .8), 1.5, 150, (1, .92, .8)); F.sacar(ruta, (0, -7, 1.7), (.02, 0, .70), 27, (900, 640), expo=-1.05)

def foto_te(ruta):
    F = Foto('te'); loza = F.mat(0xfdfbf5, .1, .7); oro = F.mat(0xc99a3c, .25); te = F.mat(0x6e2002, .35); hoja = F.mat(lambda N: N.mezcla(N.rango(N.n('Attribute', attribute_name='col').outputs[0], 0, 1), lin(0x2f6b22), lin(0x8dbb3a)), .4, .3)
    ext = suave([(.30, -.50), (.36, -.47), (.52, -.36), (.72, -.12), (.80, .18), (.86, .36)], 6); F.torno([(.001, -.5)] + ext + [(.855, .385), (.83, .38), (.79, .2), (.74, .02)], loza); F.torno([(.862, .345), (.868, .365), (.862, .384)], oro); F.torno([(.001, .245), (.55, .245), (.795, .247)], te)
    F.torno([(.001, -.54), (.42, -.54), (.8, -.50), (1.18, -.40), (1.22, -.375), (1.2, -.37), (.8, -.46), (.4, -.5), (.001, -.5)], loza); F.torno([(1.195, -.392), (1.222, -.378), (1.205, -.366)], oro)
    asa = suave([(.78, 0, .24), (.98, 0, .30), (1.16, 0, .20), (1.14, 0, -.02), (.95, 0, -.16), (.70, 0, -.20)], 7); n = len(asa); V = []
    for i, p in enumerate(asa):
        a = Vector(asa[max(0, i - 1)]); b = Vector(asa[min(n - 1, i + 1)]); t = (b - a).normalized(); s_ = Vector((0, 1, 0)); u = s_.cross(t)
        V += [Vector(p) + u * (.045 * cos(2 * pi * q / 14)) + s_ * (.065 * sin(2 * pi * q / 14)) for q in range(14)]
    F.malla(V, [(i * 14 + q, i * 14 + (q + 1) % 14, (i + 1) * 14 + (q + 1) % 14, (i + 1) * 14 + q) for i in range(n - 1) for q in range(14)], loza, TR(0, 0, 0, 0, 0, -18))
    def ho(M, L=.62, A=.17):
        nu, nv = 26, 10; V, C = [], []
        for i in range(nu + 1):
            t = i / nu; w = A * (sin(pi * t ** .8) ** .8 if 0 < t < 1 else 0) + .004
            for j in range(nv + 1): v = 2 * j / nv - 1; V.append((L * t, w * v, .10 * abs(v) + .22 * t * (1 - t) + .012 * sin(26 * t - 7 * abs(v)))); C.append([.25 + .5 * (abs(v) < .11) + .25 * sin(26 * t - 7 * abs(v)) * .6] * 3)
        F.malla(V, [(i * (nv + 1) + j, (i + 1) * (nv + 1) + j, (i + 1) * (nv + 1) + j + 1, i * (nv + 1) + j + 1) for i in range(nu) for j in range(nv)], hoja, M, np.array(C))
    ho(TR(-.82, -.86, -.40, 20, -6, 168), .78, .22); ho(TR(-.80, -.84, -.40, 10, -30, 128), .70, .20); ho(TR(-.78, -.90, -.42, 10, -4, 215), .60, .17)
    F.luz((-2.6, -2.4, 3.4), (0, 0, 0), 1.4, 260, (1, .97, .92)); F.luz((3, -1, 1.4), (0, 0, 0), 2, 60); F.luz((0, 3, 2.6), (0, 0, .2), 1.4, 170); F.sacar(ruta, (0, -5, 2.55), (-.13, 0, -.08), 32, (900, 660), expo=-.85)

def foto_monitos(ruta):
    F = Foto('mon'); m = F.mat(lambda N: N.n('Attribute', attribute_name='col').outputs[0], .38, .25); rnd = random.Random(11)
    def mon(M, sem):
        nu, nv = 44, 26; V, C = [], []; f = random.Random(sem).uniform(0, 6)
        for i in range(nu + 1):
            u = 2 * i / nu - 1; a = abs(u); w = .15 + .47 * a ** .75
            for j in range(nv + 1):
                v = 2 * j / nv - 1; pl = (1 - a) ** 1.6; z = .17 * cos(v * pi * 1.5) * pl + .07 * a * a * sin(v * 2.4 + f * .4 + (0 if u > 0 else 1.5)) + .03 * sin(3 * u + f); x = u * (1 + .0 * v) + (.035 if u > 0 else -.035) * (2 * abs(((v * 5.5) % 1) - .5) if a > .97 else 0); V.append((x, w * v, z))
                t = max(0, min(1, .55 + .45 * a - .8 * pl * (cos(v * pi * 1.5) < 0) - .25 * pl)); C.append([lin(0xcd8410)[q] * (1 - t) + lin(0xf5ca50)[q] * t for q in range(3)])
        o = F.malla(V, [(i * (nv + 1) + j, (i + 1) * (nv + 1) + j, (i + 1) * (nv + 1) + j + 1, i * (nv + 1) + j + 1) for i in range(nu) for j in range(nv)], m, M, np.array(C)); s = o.modifiers.new('e', 'SOLIDIFY'); s.thickness = .05
    k = 0; P = []
    for capa in range(3):
        P = []
        for _ in range(900):
            x, y = rnd.uniform(-3.4, 3.4), rnd.uniform(-3.9, 3.9)
            if all((x - a) ** 2 + (y - b) ** 2 > 1.28 ** 2 for a, b in P): P.append((x, y)); k += 1; mon(TR(x, y, capa * .5, rnd.uniform(-24, 24), rnd.uniform(-22, 22), rnd.uniform(0, 180)), k)
    fondo = F.mat(0xb06a10, .9); F.malla([(-9, -9, -.5), (9, -9, -.5), (9, 9, -.5), (-9, 9, -.5)], [(0, 1, 2, 3)], fondo)
    F.luz((-4.5, 5, 7), (0, 0, 0), 1.6, 1500, (1, .97, .9)); F.luz((5, -4, 5), (0, 0, 0), 4, 260, (1, .93, .82)); F.sacar(ruta, (0, 0, 14), (0, .001, 0), 25, (760, 900), .38, muestras=28, expo=-.55)

# ====================================================== diseño gráfico ======================================================
E = 2600                                   # px por metro de los desplegados
_F = '/usr/share/fonts/opentype/inter/InterDisplay-%s.otf'
NEGRA, EXTRA, BOLD, SEMI, NEGRAIT = (_F % n for n in ('Black', 'ExtraBold', 'Bold', 'SemiBold', 'BlackItalic'))
SERIF, SERIFIT = '/usr/share/fonts/truetype/crosextra/Caladea-Bold.ttf', '/usr/share/fonts/truetype/crosextra/Caladea-BoldItalic.ttf'
def mm(v): return int(round(v * E / 1000))

def rotulo(img, cx, cy, s, fuente, alto, color, ancho=None, borde=0, cborde=None, sombra=None, rot=0, espacio=0):
    """texto centrado en (cx, cy) mm; alto = altura de las mayúsculas en mm; ancho = máximo en mm"""
    f = ImageFont.truetype(fuente, 100); b = f.getbbox('H'); tam = max(6, int(mm(alto) * 100 / (b[3] - b[1]))); f = ImageFont.truetype(fuente, tam); esp = mm(espacio)
    def largo(f): return f.getlength(s) + esp * (len(s) - 1)
    if ancho and largo(f) > mm(ancho): tam = int(tam * mm(ancho) / largo(f)); f = ImageFont.truetype(fuente, tam)
    L = int(largo(f)); hb = f.getbbox('H'); m = mm(borde) + mm(6); W, H = L + 2 * m + tam // 2, int(tam * 1.6) + 2 * m
    capa = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(capa); x0 = (W - L) / 2; y0 = H / 2 - (hb[1] + hb[3]) / 2
    def pinta(dx, dy, c, st, sc):
        if esp:
            x = x0
            for ch in s: d.text((x + dx, y0 + dy), ch, font=f, fill=c, stroke_width=st, stroke_fill=sc); x += f.getlength(ch) + esp
        else: d.text((x0 + dx, y0 + dy), s, font=f, fill=c, stroke_width=st, stroke_fill=sc)
    st = mm(borde)
    if sombra: pinta(mm(sombra[0]), mm(sombra[1]), sombra[2], st, sombra[2])
    pinta(0, 0, color, st, cborde or color)
    if rot: capa = capa.rotate(rot, Image.BICUBIC, expand=True)
    img.paste(capa, (mm(cx) - capa.width // 2, mm(cy) - capa.height // 2), capa)

def lienzo(w, h, color): return Image.new('RGB', (mm(w), mm(h)), color)
def degrade(w, h, c1, c2):
    a = np.linspace(0, 1, mm(h))[:, None, None]; g = np.array(c1) * (1 - a) + np.array(c2) * a; return Image.fromarray(np.repeat(g, mm(w), 1).astype('u1'), 'RGB')
def elipse(img, cx, cy, rx, ry, color, borde=None, gb=0):
    d = ImageDraw.Draw(img); d.ellipse((mm(cx - rx), mm(cy - ry), mm(cx + rx), mm(cy + ry)), fill=color, outline=borde, width=mm(gb))
def pastilla(img, x0, y0, x1, y1, color, r=None, borde=None, gb=0):
    ImageDraw.Draw(img).rounded_rectangle((mm(x0), mm(y0), mm(x1), mm(y1)), mm((y1 - y0) / 2 if r is None else r), fill=color, outline=borde, width=mm(gb))
def poligono(img, pts, color): ImageDraw.Draw(img).polygon([(mm(x), mm(y)) for x, y in pts], fill=color)
def raya(img, pts, color, g): ImageDraw.Draw(img).line([(mm(x), mm(y)) for x, y in pts], fill=color, width=max(1, mm(g)), joint='curve')
def sello(img, cx, cy, r, color, puntas=18, r2=None):
    r2 = r2 or r * .88; poligono(img, [(cx + (r if i % 2 == 0 else r2) * cos(pi * i / puntas), cy + (r if i % 2 == 0 else r2) * sin(pi * i / puntas)) for i in range(2 * puntas)], color)
def foto(img, ruta, cx, cy, ancho, sombra=0, rot=0):
    f = Image.open(ruta).convert('RGBA'); f = f.crop(f.getchannel('A').point(lambda v: 255 if v > 12 else 0).getbbox())
    if rot: f = f.rotate(rot, Image.BICUBIC, expand=True)
    f = f.resize((mm(ancho), int(mm(ancho) * f.height / f.width)), Image.LANCZOS); x, y = mm(cx) - f.width // 2, mm(cy) - f.height // 2
    if sombra:
        a = Image.new('L', img.size, 0); a.paste(f.getchannel('A'), (x, y + mm(sombra))); a = a.filter(ImageFilter.GaussianBlur(mm(sombra * .9))).point(lambda v: int(v * .5)); img.paste(Image.new('RGB', img.size, (20, 8, 4)), (0, 0), a)
    img.paste(f, (x, y), f); return f.height * 1000 / E
def barras(img, x, y, w, h, sem=1):
    pastilla(img, x, y, x + w, y + h, (255, 255, 255), 2); d = ImageDraw.Draw(img); r = random.Random(sem); u = mm(x + 3)
    while u < mm(x + w - 3):
        g = r.choice((mm(.7), mm(1.1), mm(1.8))); d.rectangle((u, mm(y + 3), u + g - 1, mm(y + h - 3)), fill=(20, 20, 22)); u += g + r.choice((mm(.7), mm(1.2)))
MED, SEMIB = '/usr/share/fonts/opentype/inter/Inter-Medium.otf', '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
def texto(img, x, cy, s, fuente, alto, color, ancho=None, ali='i'):
    """texto de una línea; ali: 'i' izquierda (x = borde), 'd' derecha, 'c' centro. alto = mayúsculas en mm"""
    f = ImageFont.truetype(fuente, 100); b = f.getbbox('H'); tam = max(5, int(mm(alto) * 100 / (b[3] - b[1]))); f = ImageFont.truetype(fuente, tam)
    if ancho and f.getlength(s) > mm(ancho): tam = max(5, int(tam * mm(ancho) / f.getlength(s))); f = ImageFont.truetype(fuente, tam)
    L = f.getlength(s); cap = f.getbbox('H'); x0 = mm(x) - (L if ali == 'd' else L / 2 if ali == 'c' else 0)
    ImageDraw.Draw(img).text((x0, mm(cy) + (cap[3] - cap[1]) / 2), s, font=f, fill=color, anchor='ls')
def parrafo(img, x, y, ancho, s, fuente, alto, color, paso=1.75, ali='i'):
    """párrafo corrido de palabras con corte de línea; y = tope. Devuelve el y siguiente (mm)"""
    f = ImageFont.truetype(fuente, 100); b = f.getbbox('H'); tam = max(5, int(mm(alto) * 100 / (b[3] - b[1]))); f = ImageFont.truetype(fuente, tam); linea = ''; lineas = []
    for w_ in s.split():
        t = (linea + ' ' + w_).strip()
        if f.getlength(t) > mm(ancho) and linea: lineas.append(linea); linea = w_
        else: linea = t
    lineas.append(linea)
    for i, l_ in enumerate(lineas): texto(img, x if ali == 'i' else x + ancho / 2, y + alto / 2 + i * alto * paso, l_, fuente, alto, color, ali=ali)
    return y + len(lineas) * alto * paso
def paso_n(img, x, y, n, s, ancho, cc, cn, ct, alto=3.2):
    """paso numerado: círculo con número y texto (puede ocupar dos líneas). Devuelve el y siguiente"""
    r = alto * .95; elipse(img, x + r, y + r, r, r, cc); texto(img, x + r, y + r, str(n), NEGRA, alto * .95, cn, ali='c')
    return max(y + 2 * r, parrafo(img, x + 2 * r + 2.2, y + r - alto * .75, ancho - 2 * r - 2.2, s, MED, alto, ct, 1.7)) + 2.2
NUTRI = [('Valor energético', '120 kcal'), ('Carbohidratos', '26 g'), ('Azúcares', '9 g'), ('Proteínas', '2,1 g'), ('Grasas totales', '0,8 g'), ('Grasas saturadas', '0,2 g'), ('Fibra alimentaria', '3 g'), ('Sodio', '95 mg'), ('Calcio', '120 mg'), ('Hierro', '4,2 mg')]
def tabla(img, x, y, w, h, tinta, papel, titulo='INFORMACIÓN NUTRICIONAL', filas=NUTRI, porcion='Porción 30 g (3/4 taza)', alto=3.0):
    """tabla con texto real (rótulos a la izquierda, valores a la derecha) y filetes"""
    pastilla(img, x, y, x + w, y + h, papel, 2.5, tinta, .7); texto(img, x + w / 2, y + 6.2, titulo, EXTRA, 3.5, tinta, ancho=w - 7, ali='c'); cur = y + 11.2
    raya(img, [(x + 3, cur), (x + w - 3, cur)], tinta, 1.5); cur += 1.5
    if porcion: texto(img, x + 3.5, cur + 3.6, porcion, SEMIB, 2.7, tinta, ancho=w - 7); cur += 7.2; raya(img, [(x + 3, cur), (x + w - 3, cur)], tinta, .6)
    paso = alto * 2.85; n = int((y + h - 3 - cur) / paso)
    for i, (a, b) in enumerate(filas[:n]):
        c = cur + paso * (i + .5) + .6; texto(img, x + 3.5, c, a, MED, alto, tinta, ancho=w * .62); texto(img, x + w - 3.5, c, b, SEMIB, alto, tinta, ancho=w * .34, ali='d')
        if i < n - 1: raya(img, [(x + 3, cur + paso * (i + 1) + .6), (x + w - 3, cur + paso * (i + 1) + .6)], tinta, .3)
def lineas_texto(img, x, y, ancho, lista, fuente, alto, color, paso=1.8):
    for i, t in enumerate(lista): texto(img, x, y + i * alto * paso, t, fuente, alto, color, ancho=ancho)
def espiga(img, x, y, alto, color, lado=1):
    raya(img, [(x, y), (x + lado * alto * .06, y - alto * .5), (x + lado * alto * .2, y - alto)], color, alto * .035)
    for i in range(5):
        t = .42 + i * .13; px, py = x + lado * alto * (.02 + .18 * t * t), y - alto * t
        for s in (-1, 1):
            a = radians(-90 + s * 34 + lado * 10); L = alto * .17; cxx, cyy = px + cos(a) * L * .55, py + sin(a) * L * .55; u, v = cos(a), sin(a)
            poligono(img, [(cxx + u * L * .55 * cos(q) - v * L * .2 * sin(q), cyy + v * L * .55 * cos(q) + u * L * .2 * sin(q)) for q in [2 * pi * j / 14 for j in range(14)]], color)

# ---- cereal (205 × 330 × 72) ----
def cajas_cereal(ft, w, h, d):
    rojo, rojo2, amar, azul, crema = (206, 38, 30), (240, 98, 30), (255, 208, 40), (22, 44, 112), (255, 244, 214)
    f = degrade(w, h, rojo, rojo2); ray = Image.new('L', f.size, 0); dr = ImageDraw.Draw(ray); cx, cy = mm(w / 2), mm(h * .72)
    for i in range(22):
        a = 2 * pi * i / 22; dr.polygon([(cx, cy), (cx + mm(500) * cos(a), cy + mm(500) * sin(a)), (cx + mm(500) * cos(a + pi / 22), cy + mm(500) * sin(a + pi / 22))], fill=34)
    f.paste(Image.new('RGB', f.size, (255, 196, 90)), (0, 0), ray)
    pastilla(f, w / 2 - 56, 9, w / 2 + 56, 25, azul); rotulo(f, w / 2, 17, 'CAMPO CLARO', EXTRA, 7.2, crema, ancho=100, espacio=1)
    rotulo(f, w / 2, 62, 'Mañanitas', NEGRAIT, 40, (255, 255, 255), ancho=188, borde=2.2, cborde=azul, sombra=(1.5, 3.6, azul), rot=4)
    pastilla(f, 17, 93, w - 17, 122, amar, borde=(255, 255, 255), gb=1.5); rotulo(f, w / 2, 108, 'ARITOS CON MIEL', NEGRA, 14, (110, 44, 6), ancho=w - 48)
    rotulo(f, w / 2, 133.5, 'de maíz tostado', SERIFIT, 12, (255, 255, 255), sombra=(.6, 1, (130, 20, 10)))
    foto(f, ft['cereal'], w / 2 + 2, 221, 200, sombra=6)
    poligono(f, [(0, h - 46)] + [(w * i / 20, h - 46 + 7 * sin(pi * i / 10 + .6)) for i in range(21)] + [(w, h - 46), (w, h), (0, h)], azul)
    rotulo(f, 72, h - 27, '7 VITAMINAS', NEGRA, 11, amar, ancho=108); rotulo(f, 72, h - 11, '+ HIERRO Y CALCIO', BOLD, 7, (255, 255, 255), ancho=112)
    sello(f, w - 34, h - 34, 29, (255, 255, 255)); rotulo(f, w - 34, h - 39, '400', NEGRA, 15, rojo); rotulo(f, w - 34, h - 21, 'gramos', BOLD, 7.5, azul)
    s = lienzo(d, h, azul); pastilla(s, 0, 0, d, 52, rojo, 0); rotulo(s, d / 2, 27, 'Mañanitas', NEGRAIT, 11, (255, 255, 255), ancho=d - 8)
    tabla(s, 6, 62, d - 12, 112, azul, crema)
    pastilla(s, 6, 184, d - 6, 224, amar, 3); rotulo(s, d / 2, 196, 'CON LECHE', NEGRA, 5.6, (110, 44, 6), ancho=d - 16); rotulo(s, d / 2, 212, 'O YOGUR', NEGRA, 5.6, (110, 44, 6), ancho=d - 16)
    parrafo(s, 8, 236, d - 16, 'Conservar en lugar fresco y seco. Una vez abierto, cerrar bien la bolsa interior.', MED, 2.7, crema); barras(s, 9, h - 56, d - 18, 40, 3)
    t = lienzo(w, d, rojo); pastilla(t, 0, d * .72, w, d, azul, 0); rotulo(t, w / 2, d * .38, 'Mañanitas', NEGRAIT, 21, (255, 255, 255), ancho=w - 40, borde=1.2, cborde=azul); rotulo(t, w / 2, d * .86, 'ARITOS CON MIEL · 400 g', EXTRA, 7, amar, ancho=w - 20)
    return f, s, t, rojo

# ---- galletitas de agua (148 × 215 × 70) ----
def cajas_gall(ft, w, h, d):
    crema, azul, celeste, rojo = (250, 238, 205), (18, 52, 120), (84, 154, 208), (200, 40, 34)
    f = degrade(w, h, (255, 247, 222), crema)
    rotulo(f, w / 2, 33, 'Brisa', NEGRAIT, 37, azul, ancho=w - 22, sombra=(1, 2, (170, 196, 226)), rot=3)
    raya(f, suave([(22, 55), (50, 61), (82, 57), (112, 49), (132, 48)], 8), rojo, 3.8)
    rotulo(f, w / 2, 75, 'GALLETITAS', NEGRA, 14, azul, ancho=w - 16); rotulo(f, w / 2, 95, 'DE AGUA', NEGRA, 14, azul, ancho=w - 16)
    ola = [(w * i / 24, 134 + 9 * sin(pi * i / 12 + .4)) for i in range(25)]
    poligono(f, ola + [(w, h), (0, h)], azul); raya(f, [(x, y - 4.5) for x, y in ola], celeste, 3.6)
    foto(f, ft['gal'], w / 2, 143.5, 112, sombra=4)
    rotulo(f, 56, h - 27, 'LIVIANAS', NEGRA, 9.5, (255, 255, 255), ancho=84); rotulo(f, 56, h - 12, 'y crocantes', SERIFIT, 9, (205, 226, 250), ancho=84)
    sello(f, w - 28, h - 24, 22, rojo); rotulo(f, w - 28, h - 28, '300', NEGRA, 11, (255, 255, 255)); rotulo(f, w - 28, h - 15, 'g', BOLD, 7, (255, 255, 255))
    s = lienzo(d, h, azul); rotulo(s, 27, h / 2 - 8, 'Brisa', NEGRAIT, 27, crema, ancho=170, rot=90); rotulo(s, 55, h / 2 - 8, 'GALLETITAS DE AGUA', EXTRA, 7, celeste, ancho=165, rot=90); barras(s, 8, h - 34, d - 16, 26, 5)
    t = lienzo(w, d, crema); pastilla(t, 0, d * .7, w, d, azul, 0); rotulo(t, w / 2, d * .36, 'Brisa', NEGRAIT, 20, azul); rotulo(t, w / 2, d * .85, 'GALLETITAS DE AGUA', EXTRA, 7.5, crema, ancho=w - 16)
    return f, s, t, crema

# ---- té en saquitos (135 × 85 × 70) ----
def cajas_te(ft, w, h, d):
    verde, verde2, oro, crema, rojo = (18, 72, 48), (8, 46, 32), (224, 180, 84), (250, 240, 214), (150, 40, 28)
    f = degrade(w, h, verde, verde2); elipse(f, w * .76, h * .5, 36, 36, (38, 108, 70))
    foto(f, ft['te'], w - 33, h * .55, 66, sombra=2.5)
    pastilla(f, 3.2, 3.2, w - 3.2, h - 3.2, None, 4, oro, 1.1)
    rotulo(f, 40, 15, 'SIERRA ALTA', EXTRA, 7, oro, ancho=64, espacio=.5); raya(f, [(12, 22), (68, 22)], oro, .8)
    rotulo(f, 40, 39, 'Té', SERIF, 23, crema, sombra=(.6, 1, (0, 20, 10))); rotulo(f, 40, 60, 'negro', SERIFIT, 14, crema, ancho=60)
    pastilla(f, 10, 69, 70, 80, oro); rotulo(f, 40, 74.6, '25 SAQUITOS', NEGRA, 6.2, verde2, ancho=54)
    s = lienzo(d, h, verde); pastilla(s, 3, 3, d - 3, h - 3, None, 4, oro, 1); rotulo(s, d / 2, 24, 'Té negro', SERIFIT, 13, crema, ancho=d - 12); rotulo(s, d / 2, 46, '5 MINUTOS', EXTRA, 6.5, oro, ancho=d - 14); barras(s, 12, h - 29, d - 24, 20, 8)
    t = lienzo(w, d, verde); pastilla(t, 3, 3, w - 3, d - 3, None, 4, oro, 1); rotulo(t, w / 2, d * .37, 'SIERRA ALTA', EXTRA, 11, oro, ancho=w - 24, espacio=1); rotulo(t, w / 2, d * .71, 'Té negro · 25 saquitos', SERIFIT, 9.5, crema, ancho=w - 20)
    return f, s, t, verde

# ---- fideos moñitos con ventana (125 × 245 × 62) ----
VENT = (17.0, 107.0, 108.0, 199.0, 20.0)    # ventana en mm desde arriba a la izquierda del frente: x0, y0, x1, y1, radio
def cajas_fideos(ft, w, h, d):
    azul, azul2, crema, oro, rojo = (26, 62, 148), (13, 36, 100), (252, 240, 206), (245, 190, 60), (190, 34, 30)
    f = degrade(w, h, azul, azul2)
    poligono(f, [(0, 0), (w, 0), (w, 40)] + [(w * i / 20, 40 + 14 * sin(pi * i / 20)) for i in range(20, -1, -1)], crema); raya(f, [(w * i / 20, 44 + 14 * sin(pi * i / 20)) for i in range(21)], oro, 2.6)
    rotulo(f, w / 2, 16, 'DOÑA', NEGRA, 9, azul2, espacio=2); rotulo(f, w / 2, 34, 'AMELIA', NEGRA, 15, rojo, ancho=92)
    espiga(f, 12, 45, 37, (214, 150, 36), -1); espiga(f, w - 12, 45, 37, (214, 150, 36), 1)
    rotulo(f, w / 2, 80, 'Moñitos', SERIFIT, 27, oro, ancho=w - 9, borde=.9, cborde=(120, 70, 8), sombra=(.8, 2, (6, 16, 52)))
    rotulo(f, w / 2, 98, 'FIDEOS SECOS', EXTRA, 6.2, crema, espacio=1)
    x0, y0, x1, y1, r = VENT; pastilla(f, x0 - 4, y0 - 4, x1 + 4, y1 + 4, oro, r + 4); pastilla(f, x0 - 1.6, y0 - 1.6, x1 + 1.6, y1 + 1.6, crema, r + 1.6)
    p = Image.open(ft['mon']).convert('RGB'); W_, H_ = mm(x1 - x0), mm(y1 - y0); esc = max(W_ / p.width, H_ / p.height) * 1.02; p = p.resize((int(p.width * esc) + 1, int(p.height * esc) + 1), Image.LANCZOS); p = p.crop(((p.width - W_) // 2, (p.height - H_) // 2, (p.width - W_) // 2 + W_, (p.height - H_) // 2 + H_))
    mk = Image.new('L', (W_, H_), 0); ImageDraw.Draw(mk).rounded_rectangle((0, 0, W_ - 1, H_ - 1), mm(r), fill=255); sm = Image.new('L', (W_, H_), 0); ImageDraw.Draw(sm).rounded_rectangle((mm(3), mm(4.5), W_ - mm(3), H_ - mm(2)), mm(r), fill=255); sm = sm.filter(ImageFilter.GaussianBlur(mm(3)))
    p = Image.composite(p, Image.blend(p, Image.new('RGB', p.size, (50, 24, 0)), .55), sm)
    bri = Image.new('L', (W_, H_), 0); ImageDraw.Draw(bri).polygon([(int(W_ * .12), H_), (int(W_ * .5), 0), (int(W_ * .66), 0), (int(W_ * .28), H_)], fill=46); p = Image.composite(Image.new('RGB', p.size, (255, 255, 255)), p, bri.filter(ImageFilter.GaussianBlur(mm(1.2)))); f.paste(p, (mm(x0), mm(y0)), mk)
    rotulo(f, w / 2, 210, 'de trigo candeal', SERIFIT, 9, crema, ancho=w - 18)
    pastilla(f, 9, 219, 62, 238, crema); rotulo(f, 35.5, 228.8, '500 g', NEGRA, 10, azul2, ancho=42)
    elipse(f, 100, 228, 13, 13, rojo, crema, 1.4); rotulo(f, 100, 224.5, '9', NEGRA, 9, (255, 255, 255)); rotulo(f, 100, 235, 'min', BOLD, 5, (255, 255, 255))
    s = lienzo(d, h, azul2); pastilla(s, 0, 0, d, 40, crema, 0); rotulo(s, d / 2, 21, 'AMELIA', NEGRA, 10, rojo, ancho=d - 8); rotulo(s, d / 2, 100, 'Moñitos', SERIFIT, 17, oro, ancho=100, rot=90); tabla(s, 5, 160, d - 10, 45, azul2, crema, 'COCCIÓN', [('Agua', '1 litro'), ('Sal gruesa', '1 cdita'), ('Tiempo', '9 min')], None); barras(s, 8, h - 34, d - 16, 26, 9)
    t = lienzo(w, d, azul); rotulo(t, w / 2, d * .35, 'Moñitos', SERIFIT, 17, oro, ancho=w - 30); rotulo(t, w / 2, d * .75, 'DOÑA AMELIA · 500 g', EXTRA, 6.8, crema, ancho=w - 16)
    return f, s, t, azul

# ---- dorsos (lo que se ve desde atrás de la góndola): receta, ingredientes y código de barras ----
def dorso_cereal(ft, w, h, d):
    rojo, amar, azul, crema = (206, 38, 30), (255, 208, 40), (22, 44, 112), (255, 244, 214)
    f = degrade(w, h, (24, 48, 122), (12, 26, 84)); pastilla(f, 0, 0, w, 50, rojo, 0); raya(f, [(0, 52), (w, 52)], amar, 3)
    rotulo(f, w / 2, 25, 'Mañanitas', NEGRAIT, 20, (255, 255, 255), ancho=150, borde=1.2, cborde=azul)
    pastilla(f, 14, 66, w - 14, 128, crema, 6, amar, 1.6); texto(f, w / 2, 76, '¡UN DESAYUNO EN TRES PASOS!', NEGRA, 4.6, rojo, ancho=w - 46, ali='c'); y = 85
    for n, t in enumerate(('Serví los aritos en un tazón.', 'Agregá leche bien fría o yogur.', 'Sumá fruta y ¡a disfrutar!')): y = paso_n(f, 26, y, n + 1, t, w - 52, rojo, (255, 255, 255), azul, 3.3)
    elipse(f, w / 2, 190, 88, 54, amar); foto(f, ft['cereal'], w / 2, 190, 140, sombra=4); texto(f, w / 2, 250, 'Sugerencia de presentación', SEMIB, 2.6, (210, 222, 250), ali='c')
    texto(f, 14, 264, 'INGREDIENTES', EXTRA, 3.2, amar); parrafo(f, 14, 268, w - 28, 'Harina de maíz, azúcar, miel (8 %), aceite de girasol, sal, vitaminas (B1, B6, B12 y C) y minerales (hierro y calcio). Puede contener trazas de leche y soja.', MED, 2.6, crema)
    barras(f, w - 76, h - 46, 60, 32, 11); lineas_texto(f, 14, h - 40, 100, ['Industria Argentina', 'Contenido neto: 400 g', 'Lote L2417 · Vence: ver costado', 'Elaborado por Campo Claro S. A.'], MED, 2.6, crema)
    return f
def dorso_gall(ft, w, h, d):
    crema, azul, celeste, rojo = (250, 238, 205), (18, 52, 120), (84, 154, 208), (200, 40, 34)
    f = degrade(w, h, (255, 247, 222), crema); ola = [(w * i / 20, 34 + 8 * sin(pi * i / 10)) for i in range(21)]
    poligono(f, [(0, 0), (w, 0)] + ola[::-1], azul); raya(f, [(x, y + 4.2) for x, y in ola], celeste, 2.2); rotulo(f, w / 2, 17, 'Brisa', NEGRAIT, 17, crema, ancho=w - 40)
    texto(f, w / 2, 62, 'Crocantes y livianas,', SERIFIT, 6.2, azul, ancho=w - 20, ali='c'); texto(f, w / 2, 72, 'ideales para el mate', SERIFIT, 6.2, azul, ancho=w - 20, ali='c')
    foto(f, ft['gal'], w / 2, 100, 70, sombra=3); texto(f, w / 2, 126, 'PROBALAS CON', EXTRA, 3.6, rojo, ali='c')
    lineas_texto(f, w / 2 - 36, 134, 74, ['·  queso crema y mermelada', '·  dulce de leche', '·  tomate, albahaca y aceite de oliva'], SEMIB, 3.0, azul, 2.0)
    texto(f, 12, 160, 'INGREDIENTES', EXTRA, 3, azul); parrafo(f, 12, 164, w - 24, 'Harina de trigo enriquecida, aceite vegetal, sal, levadura y malta. Puede contener trazas de soja y leche.', MED, 2.5, azul)
    barras(f, w - 60, h - 38, 48, 26, 12); lineas_texto(f, 12, h - 31, 70, ['Industria Argentina', 'Contenido neto: 300 g', 'Lote L1108 · Vence: ver costado'], MED, 2.5, azul); pastilla(f, 0, h - 6, w, h, azul, 0)
    return f
def dorso_te(ft, w, h, d):
    verde, verde2, oro, crema = (18, 72, 48), (8, 46, 32), (224, 180, 84), (250, 240, 214)
    f = degrade(w, h, verde, verde2); foto(f, ft['te'], w - 30, 24, 40, sombra=2); pastilla(f, 3.2, 3.2, w - 3.2, h - 3.2, None, 4, oro, 1.1)
    texto(f, 11, 13, 'CÓMO PREPARARLO', EXTRA, 3.6, oro, ancho=62); raya(f, [(11, 17.5), (73, 17.5)], oro, .6); y = 22
    for n, t in enumerate(('Un saquito por taza.', 'Agua a 95 °C.', 'Dejar de 3 a 5 minutos.')): y = paso_n(f, 11, y, n + 1, t, 62, oro, verde2, crema, 2.9)
    parrafo(f, 11, 50, 62, 'Té negro 100 %. 25 saquitos de 2 g. Contenido neto: 50 g.', MED, 2.5, crema); texto(f, 11, 70, 'Industria Argentina · Lote T0932', MED, 2.3, (200, 214, 196), ancho=62)
    barras(f, w - 58, h - 36, 46, 26, 13)
    return f
def dorso_fideos(ft, w, h, d):
    azul, azul2, crema, oro, rojo = (26, 62, 148), (13, 36, 100), (252, 240, 206), (245, 190, 60), (190, 34, 30)
    f = degrade(w, h, azul, azul2); poligono(f, [(0, 0), (w, 0), (w, 24)] + [(w * i / 20, 24 + 8 * sin(pi * i / 20)) for i in range(20, -1, -1)], crema)
    raya(f, [(w * i / 20, 28 + 8 * sin(pi * i / 20)) for i in range(21)], oro, 2.2); rotulo(f, w / 2, 14, 'DOÑA AMELIA', NEGRA, 6.4, rojo, ancho=90, espacio=1)
    pastilla(f, 10, 50, w - 10, 100, crema, 5, oro, 1.2); texto(f, w / 2, 60, 'RECETA: MOÑITOS A LA CREMA', NEGRA, 3.4, rojo, ancho=w - 32, ali='c')
    parrafo(f, 16, 66, w - 32, 'Cocinar 9 minutos, escurrir y mezclar con crema, jamón picado y queso rallado. Gratinar 5 minutos.', MED, 3.0, azul2)
    p = Image.open(ft['mon']).convert('RGB'); n_ = min(p.size); p = p.crop(((p.width - n_) // 2, (p.height - n_) // 2, (p.width - n_) // 2 + n_, (p.height - n_) // 2 + n_)).resize((mm(52), mm(52)), Image.LANCZOS)
    mk = Image.new('L', p.size, 0); ImageDraw.Draw(mk).ellipse((0, 0, p.width - 1, p.height - 1), fill=255); elipse(f, w / 2, 126, 29, 29, oro); f.paste(p, (mm(w / 2) - p.width // 2, mm(126) - p.height // 2), mk)
    y = 160
    for n, t in enumerate(('Hervir 1 litro de agua con sal.', 'Agregar 100 g de moñitos por persona.', 'Cocinar 9 minutos y escurrir.')): y = paso_n(f, 10, y, n + 1, t, w - 20, oro, azul2, crema, 2.9)
    texto(f, 10, 188, 'INGREDIENTES', EXTRA, 3, oro); parrafo(f, 10, 192, w - 20, 'Sémola de trigo candeal. Puede contener trazas de huevo y soja.', MED, 2.5, crema)
    barras(f, 10, 207, 52, 28, 14); lineas_texto(f, 69, 215, 52, ['Industria Argentina', 'Contenido neto: 500 g', 'Lote M2250'], MED, 2.5, crema)
    return f
DORSOS = {cajas_cereal: dorso_cereal, cajas_gall: dorso_gall, cajas_te: dorso_te, cajas_fideos: dorso_fideos}

# ====================================================== geometría ======================================================
C = .0016                      # canto doblado del cartón
KS, KT_ = .65, .75
KD = .6                        # densidad de textura del dorso respecto del frente (solo las cajas de atrás)             # densidad de textura de costados y tapa respecto del frente

class Envase:
    """una caja: desplegado (costado izq · frente · costado der, tapa arriba del frente) + material + mallas"""
    def __init__(s, K, nom, ft, diseno, w, h, d, ventana=None):
        s.K = K; s.nom = nom; s.w, s.h, s.d = w, h, d; s.D = d - C; s.ventana = ventana
        f, lado, tapa, liso = diseno(ft, w * 1000, h * 1000, d * 1000); dors = DORSOS[diseno](ft, w * 1000, h * 1000, d * 1000)
        s.W, s.H = w + 2 * s.D, 2 * h + s.D       # desplegado: tapa y frente arriba, el dorso abajo del frente
        net = Image.new('RGB', (int(round(s.W * E)), int(round(s.H * E))), liso); ex = Image.new('RGB', net.size, (0, 128, 0))
        Dp, wp, hp = int(round(s.D * E)), int(round(w * E)), int(round(h * E))
        def pon(img, x, y, W_, H_): net.paste(img.resize((W_, H_), Image.LANCZOS), (x, y))
        pon(f, Dp, Dp, wp, hp); pon(lado, 0, Dp, Dp, hp); pon(lado, Dp + wp, Dp, net.width - Dp - wp, hp); pon(tapa, Dp, 0, wp, Dp); pon(dors, Dp, Dp + hp, wp, hp)
        # relieve: lengüeta de la tapa, cierre pegado del costado y borde de la ventana
        alto = Image.new('L', net.size, 128); da = ImageDraw.Draw(alto); g = mm(1.4)
        y = int(Dp * .2); da.line([(Dp + mm(5), Dp - g), (Dp + mm(5), y + mm(8)), (Dp + mm(14), y), (Dp + wp - mm(14), y), (Dp + wp - mm(5), y + mm(8)), (Dp + wp - mm(5), Dp - g)], fill=20, width=mm(1.9), joint='curve')
        for x in (mm(6), net.width - mm(6)): da.line([(x, Dp + mm(3)), (x, Dp + hp - mm(3))], fill=70, width=g)
        gloss = Image.new('L', net.size, 0)
        if ventana:
            x0, y0, x1, y1, r = ventana; ImageDraw.Draw(gloss).rounded_rectangle((Dp + mm(x0), Dp + mm(y0), Dp + mm(x1), Dp + mm(y1)), mm(r), fill=255)
            da.rounded_rectangle((Dp + mm(x0 - 2.6), Dp + mm(y0 - 2.6), Dp + mm(x1 + 2.6), Dp + mm(y1 + 2.6)), mm(r + 2.6), outline=205, width=mm(2.2))
        alto = alto.filter(ImageFilter.GaussianBlur(mm(.8)))
        # sombra de la lengüeta impresa apenas en la tapa
        hund = ImageChops.subtract(Image.new('L', net.size, 128), alto).point(lambda v: min(255, int(v * 1.8))); net.paste(Image.new('RGB', net.size, (30, 16, 8)), (0, 0), hund.point(lambda v: int(v * .75)))
        ex = Image.merge('RGB', (gloss, alto, Image.new('L', net.size, 0)))
        p1 = os.path.join(K.out, f'net_{nom}.png'); p2 = os.path.join(K.out, f'ex_{nom}.png'); net.save(p1); ex.save(p2)
        i1 = bpy.data.images.load(p1); i2 = bpy.data.images.load(p2); i2.colorspace_settings.name = 'Non-Color'
        def mat(N):
            col = N.imagen(i1, N.uv(), 'EXTEND')[0]; m = N.xyz(N.imagen(i2, N.uv(), 'EXTEND')[0]); gr = N.ruido(260, 2, .6); man = N.ruido(14, 3, .6)
            col = N.mezcla(N.rango(man, .42, .72, 0, .07), col, (.0, .0, .0)); col = N.mezcla(N.mat('MULTIPLY', N.borde(.0022), .3), col, lin(0xe8ddc4))
            rug = N.mat('SUBTRACT', N.rango(man, .3, .7, .36, .46), N.mat('MULTIPLY', m[0], .3))
            return dict(color=col, rug=rug, relieve=N.mat('ADD', m[1], N.mat('MULTIPLY', gr, .04)), prof=.0022)
        s.mat = K.material('caja_' + nom, mat)

    def cartel_de(s, u, v): return ((u + s.D) / s.W, (v + s.h) / s.H)     # v = 0 en la base del frente; el dorso queda en v < 0

    def _cara(s, B, q, uvm, net, ref):
        """agrega una cara (la orienta hacia ref). uvm = textura horneada (m), net = punto del desplegado impreso (m)"""
        P = [Vector(p) for p in q]; n = Vector((0, 0, 0))
        for a, b in zip(P, P[1:] + P[:1]): n += a.cross(b)
        if n.dot(Vector(ref)) < 0: q, uvm, net = q[::-1], uvm[::-1], net[::-1]
        ids = []
        for p in q:
            key = tuple(round(a, 6) for a in p)
            if key not in B[0]: B[0][key] = len(B[1]); B[1].append(key)
            ids.append(B[0][key])
        B[2].append(ids); B[3].append(uvm); B[4].append([s.cartel_de(*t) for t in net])

    def frente(s, x, yf, z):
        """caja entera (canto doblado alrededor del frente), con el frente en y = yf"""
        w, h, d = s.w, s.h, s.d; B = ({}, [], [], [], []); y0, y1, y2 = -d / 2, -d / 2 + C, d / 2; a, c = w / 2, w / 2 - C; hc = h - C
        def panel(q, pan, ref):
            uvm, net = [], []
            for X, Y, Z in q:
                u, v, b = X + a, Z, Y - y1
                if pan == 'f': n_ = (u, v); m = n_
                elif pan == 't': n_ = (u, h + b); m = (u, h + b * KT_)
                elif pan == 'd': n_ = (w + b, Z); m = (w + b * KS, Z)
                else: n_ = (-b, Z); m = (-b * KS, Z)
                uvm.append(m); net.append(n_)
            s._cara(B, q, uvm, net, ref)
        F4 = [(-c, y0, C), (c, y0, C), (c, y0, hc), (-c, y0, hc)]                 # borde plano del frente
        R6 = [(-a, y1, 0), (a, y1, 0), (a, y1, hc), (c, y1, h), (-c, y1, h), (-a, y1, hc)]   # contorno donde dobla el cartón (con el canto de arriba biselado)
        K4 = [(-a, y2, 0), (a, y2, 0), (a, y2, hc), (-a, y2, hc)]
        R4 = [R6[0], R6[1], R6[2], R6[5]]
        for i, ref in enumerate(((0, -1, -1), (1, -1, 0), None, (-1, -1, 0))):
            j = (i + 1) % 4
            if i == 2: panel([F4[2], F4[3], R6[4], R6[3]], 'f', (0, -1, 1))                  # faja de arriba
            else: panel([F4[i], F4[j], R4[j], R4[i]], 'f', ref)
        panel([F4[2], R6[3], R6[2]], 'f', (1, -1, 1)); panel([F4[3], R6[5], R6[4]], 'f', (-1, -1, 1))   # esquinas de arriba
        panel([R6[4], R6[3], (c, y2, h), (-c, y2, h)], 't', (0, 0, 1))                    # tapa
        panel([R6[3], R6[2], K4[2], (c, y2, h)], 't', (1, 0, 1)); panel([R6[5], R6[4], (-c, y2, h), K4[3]], 't', (-1, 0, 1))    # cantos biselados tapa–costado
        panel([R6[1], K4[1], K4[2], R6[2]], 'd', (1, 0, 0)); panel([R6[0], R6[5], K4[3], K4[0]], 'i', (-1, 0, 0))
        if s.ventana:
            x0, v0, x1, v1, r = (q_ / 1000 for q_ in s.ventana)
            aro = lambda g, y: [(px_ - a, y, pz_) for px_, pz_ in rrect(x1 - x0 - 2 * g, v1 - v0 - 2 * g, r - g, 3, (x0 + x1) / 2, h - (v0 + v1) / 2)]
            fuera, dentro = aro(0, y0), aro(.0038, y0 + .0042); n = len(fuera); todos = F4 + fuera; from mathutils.geometry import tessellate_polygon
            for t in tessellate_polygon([[Vector((p[0], p[2], 0)) for p in F4], [Vector((p[0], p[2], 0)) for p in fuera]]): panel([todos[i] for i in t], 'f', (0, -1, 0))
            for i in range(n): j = (i + 1) % n; panel([fuera[i], fuera[j], dentro[j], dentro[i]], 'f', (0, -1, 0))
            panel(dentro, 'f', (0, -1, 0))
        else: panel(F4, 'f', (0, -1, 0))
        return s.K.pieza(B[1], B[2], s.mat, (x, yf + d / 2, z), nombre=s.nom, suave=50, uvs=B[3], cartel=B[4])

    def atras(s, x, yf, z, det=1):
        """una caja de atrás (sin detalle: tapa, costados, frente y fondo); se repite con K.copias y comparte textura"""
        w, h, d = s.w, s.h - .0006, s.d; B = ({}, [], [], [], []); a = w / 2; y0, y2 = -d / 2, d / 2; D = s.D; c = a - C; hc = h - C
        def cara(q, uvm, net, ref): s._cara(B, q, uvm, net, ref)
        b = lambda Y: (Y - y0) / d * D
        tapa = lambda T: cara(T, [((p[0] + a) * .5, b(p[1]) * .5) for p in T], [(p[0] + a, s.h + b(p[1])) for p in T], (0, 0, 1))
        tapa([(-c, y0, h), (c, y0, h), (c, y2, h), (-c, y2, h)]); tapa([(c, y0, h), (a, y0, hc), (a, y2, hc), (c, y2, h)]); tapa([(-a, y0, hc), (-c, y0, h), (-c, y2, h), (-a, y2, hc)])
        for sx in (-1, 1):
            q = [(sx * a, y0, 0), (sx * a, y2, 0), (sx * a, y2, hc), (sx * a, y0, hc)]
            cara(q, [(1 + sx * .2 + b(p[1]) * .3, p[2] * .3) for p in q], [(w + b(p[1]) if sx > 0 else -b(p[1]), p[2]) for p in q], (sx, 0, 0))
        q = [(-a, y0, 0), (a, y0, 0), (a, y0, hc), (c, y0, h), (-c, y0, h), (-a, y0, hc)]       # frente (casi siempre tapado)
        cara(q, [(1.8 + p[0] * .1, p[2] * .1) for p in q], [(p[0] + a, p[2]) for p in q], (0, -1, 0))
        q = [(-a, y2, 0), (a, y2, 0), (a, y2, hc), (c, y2, h), (-c, y2, h), (-a, y2, hc)]       # dorso: lo que se ve desde atrás de la góndola
        cara(q, [(3 - p[0] * KD, p[2] * KD) for p in q], [(a - p[0], p[2] - s.h) for p in q], (0, 1, 0))
        return s.K.pieza(B[1], B[2], s.mat, (x, yf + d / 2, z), nombre=s.nom + '_atras', suave=50, uvs=B[3], cartel=B[4], detalle=det, uv=.42)

def donde(orig, nuevo, rz=0):
    """(desplazamiento, giro) para K.copias: lleva la caja centrada en orig a nuevo, girada rz sobre sí misma"""
    p = Matrix.Rotation(radians(rz), 3, 'Z') @ Vector((orig[0], orig[1], 0)); return ((nuevo[0] - p.x, nuevo[1] - p.y, nuevo[2] - orig[2]), rz)

def modelo(K):
    K.ao = .07; K.fuerza_ao = .62
    ft = {}
    for nom, fn in (('cereal', foto_cereal), ('gal', foto_galletita), ('te', foto_te), ('mon', foto_monitos)):
        ft[nom] = os.path.join(K.out, f'foto_{nom}_v{VERSION}.png')
        if not os.path.exists(ft[nom]): fn(ft[nom])
    YF = -.145
    cer = Envase(K, 'cereal', ft, cajas_cereal, .205, .330, .072)
    gal = Envase(K, 'gall', ft, cajas_gall, .148, .215, .070)
    te = Envase(K, 'te', ft, cajas_te, .135, .085, .070)
    fid = Envase(K, 'fideos', ft, cajas_fideos, .125, .245, .062, ventana=VENT)

    def fondo_(env, x, yf, lugares, det=1, z=0):
        """cajas de atrás: la original en (x, yf, z) —la última, con el dorso a la vista— y las copias en 'lugares' = [(x, yf, z)…]"""
        o = env.atras(x, yf, z, det); K.copias(o, [((px - x, py - yf, pz - z), 0) for px, py, pz in lugares])
    # ---- cereal: dos frentes, tres cajas detrás de cada uno (se ven también de lejos) ----
    x1, x2 = -.3875, -.1755; p = .0725
    o = cer.frente(x1, YF, 0); K.copias(o, [donde((x1, YF + .036, 0), (x2, YF + .0392, 0), -2.2)])
    fondo_(cer, x1, YF + 3 * p, [(x1 + .0015, YF + 2 * p, -.0015), (x1 - .001, YF + p, -.0005), (x2 - .001, YF + p + .0032, -.001), (x2 + .0012, YF + 2 * p + .002, -.002), (x2, YF + 3 * p, 0)], det=3)
    # ---- galletitas: una sola fila, la caja de adelante quedó torcida ----
    xg = .008
    o = gal.frente(xg, YF + .011, 0); o.matrix_world = Matrix.Translation((xg, YF + .046, 0)) @ Euler((0, 0, radians(7.5))).to_matrix().to_4x4()
    fondo_(gal, xg + .001, YF + .164, [(xg - .001, YF + .092, -.0015)])
    # ---- té: tres pisos (el del medio, corrido) ----
    xt = .1555; yt = YF + .012; dz = .0855
    o = te.frente(xt, yt, 2 * dz); c0 = (xt, yt + .035, 2 * dz)
    K.copias(o, [donde(c0, (xt, yt + .035, 0), 0), donde(c0, (xt - .001, yt + .040, dz), -6.5)])
    fondo_(te, xt - .001, yt + .152, [(xt, yt + .08, 0), (xt, yt + .08, dz), (xt, yt + .08, 2 * dz), (xt + .001, yt + .152, 0)], z=dz)
    # ---- fideos: dos columnas; en la última ya se llevaron la primera ----
    xa, xb = .2945, .4275; p = .064
    o = fid.frente(xa, YF + .004, 0); K.copias(o, [donde((xa, YF + .035, 0), (xb, YF + .101, 0), 0)])
    fondo_(fid, xb, YF + .07 + 2 * p, [(xa, YF + .004 + p, 0), (xa + .001, YF + .004 + 2 * p, -.0015), (xb - .001, YF + .07 + p, -.001)])

    K.vista('frente', (0, -1.15, .36), (0, 0, .165), 48)
    K.vista('centro', (.22, -.56, .33), (.08, -.10, .13), 34)
    K.vista('arriba', (-.05, -.55, .85), (0, -.02, .14), 56)
    K.vista('derecha', (.92, -.40, .36), (.36, -.03, .12), 34)
