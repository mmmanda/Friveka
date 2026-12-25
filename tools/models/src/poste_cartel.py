# Poste de nombre de calle: caño galvanizado de 76 mm con tapa a presión, placa base soldada con cartelas y cuatro
# anclajes, y dos abrazaderas partidas (z=3,95 y z=2,95) donde el juego cuelga las chapas. Chapita municipal de inventario.
from kit import *
from PIL import Image, ImageDraw, ImageFont
import bmesh

R = .038                      # radio del caño
Z0, ZT, NT = .010, 4.366, 5   # caño: de la placa a la tapa, en tramos iguales que comparten textura
L = (ZT - Z0) / NT
ZA = (3.95, 2.95)             # abrazaderas (las usa el juego)

class En:
    """niveles exactos en los que aparece una pieza (se usa en detalle=)"""
    def __init__(s, *n): s.n = n
    def __ge__(s, nivel): return nivel in s.n

class SinSombra(list):
    """copias que salen en la malla pero no tapan nada al hornear (hacer.py la ve vacía al crear las sombras)"""
    def __iter__(s): return iter(())

def quitar(o, cond):
    bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update(); bmesh.ops.delete(bm, geom=[f for f in bm.faces if cond(f)], context='FACES'); bm.to_mesh(o.data); bm.free(); return o

def sin_tapas(o, cual=(0, 1)):
    zs = [v.co.z for v in o.data.vertices]; lim = [(min(zs), max(zs))[c] for c in cual]
    return quitar(o, lambda f: len(f.verts) > 2 and any(all(abs(v.co.z - l) < 1e-5 for v in f.verts) for l in lim))

def modelo(K):
    galv = K.metal('galvanizado', 0xa3aaaf, brillo=.46)
    galv2 = K.metal('galvanizado', 0x8b9297, brillo=.52)    # herrajes: un tono más oscuro, se leen sobre el caño
    zinc = K.metal('acero', 0xb9bdc0, brillo=.34)
    tapa = K.plastico(0x34373c, brillo=.4)
    junta = K.liso(0x34383c, .7, metal=.3)

    # ---------- caño: el tramo original es el del medio (sin sombra de piso ni de herrajes), los demás lo copian ----------
    base = Z0 + 2 * L
    t = sin_tapas(K.torno([(R, 0), (R, L)], (0, 0, base), galv, 10, nombre='cano', detalle=0, suave=50))
    K.copias(t, [(0, 0, (i - 2) * L) for i in range(NT) if i != 2])

    # tapa a presión, apenas más ancha que el caño y abombada
    sin_tapas(K.torno([(.0428, 4.350), (.0395, 4.389), (0, 4.400)], mat=tapa, seg=8, nombre='tapa', detalle=0, suave=50, uv=.8), (0,))

    # ---------- placa base 140 x 140 x 10 con cordón de soldadura, cartelas y anclajes ----------
    pl = K.extruir(rrect(.140, .140, .016, 1), .010, (0, 0, 0), galv2, r=0, nombre='placa', detalle=0, uv=.9); quitar(pl, lambda f: f.normal.z < -.9)
    K.solo_relieve(K.torno([(.0368, .0095), (.0420, .0103), (.0385, .0150), (.0370, .0155)], mat=galv2, seg=24, nombre='cordon'))
    for ang in (0, 90, 180, 270):
        ca, sa = round(cos(radians(ang))), round(sin(radians(ang)))
        P = [(R - .001, .0095), (.066, .0095), (.066, .020), (R - .001, .085)]
        V = [(x * ca - y * sa, x * sa + y * ca, z) for y in (-.0028, .0028) for x, z in P]
        if ang == 0:
            g = K.pieza(V, [(0, 1, 2, 3), (7, 6, 5, 4), (2, 6, 7, 3)], galv2, nombre='cartela', detalle=1, uv=.9, suave=25)
            K.copias(g, [((0, 0, 0), a) for a in (90, 180, 270)])
            break
    B = .050
    otros = [((q, w, 0), 0) for q, w in ((-2 * B, 0), (0, -2 * B), (-2 * B, -2 * B))]
    K.solo_relieve(*[K.cil(.0130, .0025, (x, y, .0100), zinc, seg=16, b=.0008, nombre='arandela') for x in (-B, B) for y in (-B, B)])
    tu = sin_tapas(K.cil(.0112, .0105, (B, B, .0115), zinc, seg=6, b=0, nombre='tuerca', detalle=0, uv=1.3, suave=20), (0,)); K.copias(tu, otros)
    K.solo_relieve(*[K.cil(.0058, .0045, (x, y, .0215), K.liso(0xd6d9db, .35, metal=.6), seg=12, b=.0012, nombre='punta_perno') for x in (-B, B) for y in (-B, B)])   # perno que asoma

    # ---------- abrazaderas partidas: dos medias cañas con orejas y bulones ----------
    dz = [(0, 0, ZA[1] - ZA[0])]
    aro = sin_tapas(K.torno([(R - .0004, -.026), (.0445, -.0235), (.0445, .0235), (R - .0004, .026)], (0, 0, ZA[0]), galv2, 10, nombre='abrazadera', detalle=0, suave=35, uv=1.1)); K.copias(aro, dz)
    perfil = [(.042, -.023), (.064, -.023), (.070, -.016), (.070, .016), (.064, .023), (.042, .023)]
    o = K.extruir(perfil, .015, (0, -.0075, ZA[0]), galv2, eje='Y', r=0, nombre='oreja', detalle=1, uv=1.1, suave=30)
    quitar(o, lambda f: f.normal.x < -.9); K.copias(o, dz); K.espejo(o)
    # la ranura entre las dos medias abrazaderas (en el canto y las caras de las orejas)
    for z in ZA:
        for s in (-1, 1):
            K.solo_relieve(K.caja((.0022, .0022, .040), (s * .0699, 0, z), junta, r=0, nombre='ranura'))
    for s, sy in ((1, -1), (-1, -1)):   # las dos cabezas al frente: las orejas comparten textura
        c = sin_tapas(K.cil(.0095, .0062, (s * .0575, sy * .0073, ZA[0]), zinc, seg=6, b=0, rot=(90 if sy < 0 else -90, 0, 0), nombre='bulon', detalle=0, uv=1.2, suave=20), (0,)); K.copias(c, dz)
        for z in ZA:
            K.solo_relieve(K.cil(.0088, .003, (s * .0575, -sy * .0078, z), zinc, seg=14, b=.001, rot=(90 if sy > 0 else -90, 0, 0), nombre='bulon_atras'))

    # ---------- chapita de inventario remachada, curvada sobre el caño ----------
    W, H = 220, 300
    im = Image.new('RGB', (W, H), (238, 238, 232)); d = ImageDraw.Draw(im)
    F = lambda n: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', n)
    d.rectangle((0, 0, W, 86), fill=(30, 76, 130)); d.text((W / 2, 45), 'MUNI', font=F(58), fill=(255, 255, 255), anchor='mm')
    d.text((W / 2, 145), 'POSTE', font=F(46), fill=(30, 34, 40), anchor='mm'); d.text((W / 2, 225), '0427', font=F(76), fill=(30, 34, 40), anchor='mm')
    for y in (8, H - 14): d.ellipse((W / 2 - 6, y, W / 2 + 6, y + 12), fill=(150, 154, 158))
    lam = K.lamina(im, rug=.42)
    zc, hh, N = 1.55, .100, 3
    def sobre(a):  # punto apenas afuera de las 10 caras del caño, a 'a' grados del frente
        r_ = R * cos(radians(18)) / cos(radians(a - 36 * round(a / 36))) + .0024
        return r_ * sin(radians(a)), -r_ * cos(radians(a))
    angs = (-42, -18, 18, 42); ancho = .056
    V = [(*sobre(a), zc + s * hh / 2) for s in (-1, 1) for a in angs]
    Fc = [(i, i + 1, i + N + 2, i + N + 1) for i in range(N)]
    us = [0, .25, .75, 1]; q = [[(us[i], 0), (us[i + 1], 0), (us[i + 1], 1), (us[i], 1)] for i in range(N)]
    K.pieza(V, Fc, lam, nombre='chapita', detalle=1, uv=3.0, suave=50, uvs=[[(u * ancho, v * hh) for u, v in f] for f in q], cartel=q)

    # ---------- versión de media distancia y de lejos (niveles 1 y 2): pocas caras, horneada desde las piezas de cerca ----------
    def lejana(nombre, anillos, seg, mat, en=(0, 0, 0), tope=False, dentro=.93, **kw):
        """tubo de 'seg' lados; su pieza alta es otro apenas metido hacia adentro (así no quedan manchas)"""
        def malla(f, nom):
            V = [(r * f * cos(2 * pi * i / seg), r * f * sin(2 * pi * i / seg), z) for r, z in anillos for i in range(seg)]
            Fa = [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i) for j in range(len(anillos) - 1) for i in range(seg)]
            if tope: Fa.append(tuple((len(anillos) - 1) * seg + i for i in range(seg)))
            return K.pieza(V, Fa, mat, en, nombre=nom, **kw)
        o = malla(1, nombre); K.version_alta(o, malla(dentro, 'alta')); K.P[o.name]['det'] = En(1, 2); return o
    c = lejana('cano_lejos', [(R, 0), (R, L)], 6, galv, (0, 0, base), uv=.6, suave=65)
    def estira(z_a, z_b): return Matrix.Translation((0, 0, z_a - base * (z_b - z_a) / L)) @ Matrix.Diagonal((1, 1, (z_b - z_a) / L, 1))
    K.P[c.name]['cop'] = SinSombra([estira(Z0, base), estira(base + L, ZT)])
    lejana('tapa_lejos', [(.042, 4.352), (.042, 4.380), (.022, 4.400)], 6, tapa, tope=True, uv=.5, suave=50)
    a = lejana('abraz_lejos', [(.047, -.027), (.047, .027)], 6, galv2, (0, 0, ZA[0]), dentro=.84, uv=.6, suave=65)   # la alta queda por dentro del aro de cerca
    K.P[a.name]['cop'] = SinSombra([Matrix.Translation(dz[0])])
    p = K.caja((.140, .140, .010), (0, 0, .005), galv2, r=0, nombre='placa_lejos', uv=.4); quitar(p, lambda f: f.normal.z < -.9)
    a = K.caja((.137, .137, .008), (0, 0, .004), galv2, r=0, nombre='alta'); K.version_alta(p, a); K.P[p.name]['det'] = En(1, 2)

    K.vista('base', (.34, -.52, .34), (0, 0, .045), 30)
    K.vista('abrazadera', (.22, -.55, 4.08), (0, 0, 3.95), 30)
    K.vista('chapita', (.10, -.62, 1.62), (0, 0, 1.55), 30)
    K.vista('punta', (.55, -1.35, 4.25), (0, 0, 4.12), 30)
