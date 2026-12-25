# Fila de productos en caja de cartón: fideos con ventana, cereal, té en saquitos y galletitas de agua.
# Cada producto tiene UNA sola tapa, UN frente y UN costado (textura compartida) y todas las cajas de la fila son copias.
# Las fotos de los envases (tazón, taza, galletitas, moñitos) se modelan y se renderizan acá mismo; el diseño gráfico se dibuja con PIL.
from kit import *
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

# ====================================================== fotos de producto ======================================================
VERSION = 1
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
    def sacar(s, ruta, ojo, mira, fov, tam, mundo=.55, muestras=96):
        sc = s.sc; w = bpy.data.worlds.new('foto'); w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (1, .98, .95, 1); bg.inputs[1].default_value = mundo; sc.world = w
        c = bpy.data.cameras.new('foto'); c.angle = radians(fov); o = bpy.data.objects.new('foto', c); s.col.objects.link(o); s.obs.append(o); o.location = ojo; o.rotation_euler = (Vector(mira) - Vector(ojo)).to_track_quat('-Z', 'Y').to_euler(); sc.camera = o
        r = sc.render; r.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = muestras; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 6; r.film_transparent = True; r.resolution_x, r.resolution_y = tam; r.resolution_percentage = 100; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.filepath = ruta; sc.view_settings.view_transform = 'Standard'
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
    F.luz((-2.6, -2.4, 3.6), (0, 0, 0), 1.6, 330, (1, .96, .9)); F.luz((3, -1, 1.6), (0, 0, .1), 2, 90, (1, .95, .88)); F.luz((.5, 3, 2.5), (0, 0, .2), 1.5, 160); F.sacar(ruta, (0, -4.3, 2.7), (0, 0, .13), 29, (900, 820))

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
    F.luz((-2.8, -3, 3.4), (0, 0, .6), 1.2, 330, (1, .96, .9)); F.luz((3, -2, 1), (0, 0, .6), 2, 60); F.luz((0, 2.5, 3), (0, 0, .8), 1.5, 150, (1, .92, .8)); F.sacar(ruta, (0, -7, 1.7), (.02, 0, .70), 27, (900, 640))

def foto_te(ruta):
    F = Foto('te'); loza = F.mat(0xfdfbf5, .1, .7); oro = F.mat(0xc99a3c, .25); te = F.mat(0x8f2f06, .04, 1); hoja = F.mat(lambda N: N.mezcla(N.rango(N.n('Attribute', attribute_name='col').outputs[0], 0, 1), lin(0x2f6b22), lin(0x8dbb3a)), .4, .3)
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
    F.luz((-2.6, -2.4, 3.4), (0, 0, 0), 1.4, 260, (1, .97, .92)); F.luz((3, -1, 1.4), (0, 0, 0), 2, 60); F.luz((0, 3, 2.6), (0, 0, .2), 1.4, 170); F.sacar(ruta, (0, -5, 2.55), (-.13, 0, -.08), 32, (900, 660))

def foto_monitos(ruta):
    F = Foto('mon'); m = F.mat(lambda N: N.n('Attribute', attribute_name='col').outputs[0], .38, .25, 0, .25); rnd = random.Random(11)
    def mon(M, sem):
        nu, nv = 44, 26; V, C = [], []; f = random.Random(sem).uniform(0, 6)
        for i in range(nu + 1):
            u = 2 * i / nu - 1; a = abs(u); w = .15 + .47 * a ** .75
            for j in range(nv + 1):
                v = 2 * j / nv - 1; pl = (1 - a) ** 1.6; z = .17 * cos(v * pi * 1.5) * pl + .07 * a * a * sin(v * 2.4 + f * .4 + (0 if u > 0 else 1.5)) + .03 * sin(3 * u + f); x = u * (1 + .0 * v) + (.035 if u > 0 else -.035) * (2 * abs(((v * 5.5) % 1) - .5) if a > .97 else 0); V.append((x, w * v, z))
                t = max(0, min(1, .55 + .45 * a - .8 * pl * (cos(v * pi * 1.5) < 0) - .25 * pl)); C.append([lin(0xd98d17)[q] * (1 - t) + lin(0xf9cf57)[q] * t for q in range(3)])
        o = F.malla(V, [(i * (nv + 1) + j, (i + 1) * (nv + 1) + j, (i + 1) * (nv + 1) + j + 1, i * (nv + 1) + j + 1) for i in range(nu) for j in range(nv)], m, M, np.array(C)); s = o.modifiers.new('e', 'SOLIDIFY'); s.thickness = .05
    k = 0; P = []
    for capa in range(4):
        P = []
        for _ in range(900):
            x, y = rnd.uniform(-3.4, 3.4), rnd.uniform(-3.9, 3.9)
            if all((x - a) ** 2 + (y - b) ** 2 > 1.28 ** 2 for a, b in P): P.append((x, y)); k += 1; mon(TR(x, y, capa * .42, rnd.uniform(-24, 24), rnd.uniform(-22, 22), rnd.uniform(0, 180)), k)
    fondo = F.mat(0xb06a10, .9); F.malla([(-9, -9, -.5), (9, -9, -.5), (9, 9, -.5), (-9, 9, -.5)], [(0, 1, 2, 3)], fondo)
    F.luz((-4.5, 5, 7), (0, 0, 0), 1.6, 1500, (1, .97, .9)); F.luz((5, -4, 5), (0, 0, 0), 4, 260, (1, .93, .82)); F.sacar(ruta, (0, 0, 14), (0, .001, 0), 25, (760, 900), .5)
