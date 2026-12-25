# Semáforo vehicular: columna escalonada de caño, placa con cartelas y pernos, y cabezal de policarbonato de tres cuerpos.
from kit import *
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import bpy, bmesh, os
import numpy as np

ZS = (4.05, 3.75, 3.45)      # centros de las lentes (obligatorios, el juego prende un disco en y=-0.40)
FY, BY = -.348, -.090        # frente y espalda del cuerpo del cabezal
PASOS = ((0, 0, .3), (0, 0, -.3))
PASOS_ABAJO = ((0, 0, -.3), (0, 0, -.6))

class En:
    """niveles exactos en los que aparece una pieza (se usa en detalle=): deja dibujar a mano la versión de lejos"""
    def __init__(s, *n): s.n = n
    def __ge__(s, nivel): return nivel in s.n

def espejo_z(z0): return Matrix.Translation((0, 0, 2 * z0)) @ Matrix.Diagonal((1, 1, -1, 1))

def panal(K, nombre, vidrio, borde, luz):
    """lente apagada: vidrio teñido con prismas en nido de abeja; devuelve el material"""
    n, cel = 512, 44; im = Image.new('RGB', (n, n), borde); al = Image.new('L', (n, n), 0); d, h = ImageDraw.Draw(im), ImageDraw.Draw(al); dy = cel * .866; hexa = [pi / 6 + k * pi / 3 for k in range(6)]
    for j in range(-1, int(n / dy) + 2):
        for i in range(-1, n // cel + 2):
            x, y = (i + .5 * (j % 2)) * cel, j * dy; f = max(0, 1 - hypot(x - n / 2, y - n / 2) / (n * .52))
            for q in range(6): # cada celda: domo con luz arriba y sombra abajo
                r = cel * (.53 - .075 * q); t = q / 5; d.polygon([(x + r * cos(a), y + r * sin(a) - q * .9) for a in hexa], fill=tuple(int(v * (.62 + .30 * t + .25 * f)) for v in vidrio)); h.polygon([(x + r * cos(a), y + r * sin(a)) for a in hexa], fill=int(255 * sin(t * pi / 2)))
            d.ellipse((x - cel * .16, y - cel * .27, x + cel * .10, y - cel * .10), fill=luz)
    p1, p2 = os.path.join(K.out, nombre + '.png'), os.path.join(K.out, nombre + '_h.png'); im.filter(ImageFilter.GaussianBlur(1.5)).save(p1); al.filter(ImageFilter.GaussianBlur(3)).convert('RGB').save(p2); a, b = bpy.data.images.load(p1), bpy.data.images.load(p2); b.colorspace_settings.name = 'Non-Color'
    return K.material(nombre, lambda N: dict(color=N.imagen(a, N.uv(), 'EXTEND')[0], rug=.16, relieve=N.imagen(b, N.uv(), 'EXTEND')[0], prof=.0028))

def parejo(K, nombre, c, rug, var=.10):
    """pintura/plástico de piezas grandes: variación muy suave, sin grano (hay pocos píxeles por metro)"""
    a = lin(c); return K.material(nombre, lambda N: (lambda r: dict(color=N.mezcla(N.rango(r, .3, .7), mezcla(a, (0, 0, 0), var), mezcla(a, (1, 1, 1), var * .25)), rug=N.rango(r, .3, .7, rug - .04, rug + .05)))(N.ruido(2.2, 2, .5)))

def quitar(o, cond):
    """borra las caras que cumplen cond(cara): tapas y fondos que nunca se ven"""
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if cond(f)], context='FACES'); bm.to_mesh(o.data); bm.free(); return o
def sin_tapas(o, cual=(0, 1)):
    zs = [v.co.z for v in o.data.vertices]; lim = [(min(zs), max(zs))[c] for c in cual]; return quitar(o, lambda f: len(f.verts) > 4 and any(all(abs(v.co.z - l) < 1e-5 for v in f.verts) for l in lim))

def media(K, aros, mat, tapa=False, **kw):
    """media piel (lado +X) para espejar: los aros empiezan y terminan sobre el plano x=0"""
    s = len(aros[0]); V = [p for a in aros for p in a]; F = [(i * s + q, i * s + q + 1, (i + 1) * s + q + 1, (i + 1) * s + q) for i in range(len(aros) - 1) for q in range(s - 1)]
    if tapa: F.append(tuple((len(aros) - 1) * s + q for q in range(s)))
    return K.pieza(V, F, mat, **kw)

def perfil(t):
    """visera a un ángulo t desde arriba: (avance 0..1, radio de la punta, y de la punta)"""
    k = max(0, min(1, (cos(t) + .66) / 1.42)); k = k * k * (3 - 2 * k); return k, .1262 + .0163 * k, -.397 - .059 * k

def pintura_visera(K, ANG):
    """mitad de arriba de la imagen: cara de afuera; mitad de abajo: interior mate. u = ángulo, v = fondo (1 = borde)"""
    W, H = 128, 128; im = np.zeros((H, W, 3))
    for x in range(W):
        t = ANG * min(1, max(0, (x / (W - 1) - .01) / .98)); largo = -.3715 - perfil(t)[2]; borde = 1 - .0105 / largo
        for y in range(H):
            v = 1 - (y + .5) / H; fuera = v >= .5; d = min(1, max(0, (v - (.52 if fuera else .02)) / .46))
            if d > borde: c = (112, 119, 128) if fuera else (104, 111, 120)
            elif fuera: c = np.array((40, 44, 50)) + np.array((9, 10, 11)) * d
            else: c = np.array((8, 9, 10)) + np.array((10, 11, 12)) * d
            im[y, x] = c
    return K.lamina(Image.fromarray(im.astype('u1')), rug=.5)

def visera(ANG, n, z, R=.1245, inset=None, V=None, F=None, U=None):
    """inset=None: media visera cerrada (se espeja). Si no, dos láminas completas (afuera/adentro) metidas inset=(a,b) m: fuente del horneado"""
    V, F, U = ([], [], []) if V is None else (V, F, U)
    b0 = len(V); media_ = inset is None; capas = ((0, 1), (1, 2)) if media_ else ((0, 1), (2, 3))
    m = 3 if media_ else 4
    for i in range(n + 1):
        t = ANG * i / n if media_ else ANG * (2 * i / n - 1); k, rf, yf = perfil(t); e = R - .1245
        if media_: P = ((R, -.3715), (rf + e, yf), (R - .0036, -.3715))
        else: P = ((R - inset[0], -.3715), (rf - .0004, yf + .001), (rf - .0006, yf + .001), (R - inset[1], -.3715)) # las láminas quedan DENTRO de la visera de cerca (si asoman, la manchan)
        for r, y in P: V.append((r * sin(t), y, z + r * cos(t)))
    for i in range(n):
        ua, ub = [.01 + .98 * (i + s) / n if media_ else .01 + .98 * abs(2 * (i + s) / n - 1) for s in (0, 1)]
        for c, (q, r) in enumerate(capas):
            F.append((b0 + m * i + q, b0 + m * i + r, b0 + m * i + m + r, b0 + m * i + m + q))
            d0, d1 = (0, 1) if c == 0 else (1, 0); base = .52 if c == 0 else .02
            U.append([(ua, base + .46 * d0), (ua, base + .46 * d1), (ub, base + .46 * d1), (ub, base + .46 * d0)])
    if media_: F.append((b0 + 3 * n + 2, b0 + 3 * n + 1, b0 + 3 * n)); U.append([(.99, .02), (.99, .03), (.98, .02)])
    return V, F, U

class SinSombra(list):
    """copias de una pieza lejana que salen en la malla pero no tapan nada al hornear: hacer.py recorre la lista para
    crear las copias que hacen sombra (la ve vacía) y la concatena para exportar (la ve entera). Sin esto, la copia
    lejana envuelve a la pieza de cerca y la deja negra"""
    def __iter__(s): return iter(())

def modelo(K):
    gris = parejo(K, 'gris_columna', 0x757c84, .44, .12)
    grisf = K.pintura(0x757c84, brillo=.42, desgaste=.5, grano=.3)
    negro = parejo(K, 'negro_cuerpo', 0x272b30, .46, .15)
    mate = parejo(K, 'negro_mate', 0x181a1c, .72, .1)
    goma = K.goma(0x141416)
    zinc = K.metal('galvanizado')
    tornillo = K.metal('acero', 0x55595f, brillo=.45)

    # ---------------- columna: caño de 100 mm, reducción soldada y caño de 82 mm ----------------
    sin_tapas(K.torno([(.0555, .0155), (.050, .023), (.050, 2.703)], mat=gris, seg=14, nombre='cano_inf', uv=.55, detalle=1))
    sin_tapas(K.torno([(.0505, 2.700), (.041, 2.785), (.041, 4.268)], mat=gris, seg=14, nombre='cano_sup', uv=.5, detalle=1))
    K.solo_relieve(K.torno([(.049, 2.694), (.0530, 2.697), (.0530, 2.705), (.049, 2.708)], mat=gris, seg=32, nombre='cordon'))
    sin_tapas(K.torno([(.0455, 4.262), (.0455, 4.278), (.033, 4.294), (0, 4.300)], mat=mate, seg=10, nombre='tapa_cano', suave=50, uv=.5, detalle=1), (0,))
    # placa de anclaje, cartelas y cuatro pernos con tuerca
    def aro(ins, z): return [(x, y, z) for x, y in rrect(.300 - 2 * ins, .104 - 2 * ins, .024 - ins, 3)]
    quitar(K.loft([aro(0, 0), aro(0, .0125), aro(.0035, .016)], grisf, nombre='placa', uv=.8, detalle=1), lambda f: all(v.co.z < 1e-5 for v in f.verts))
    c = K.extruir([(.046, .015), (.140, .015), (.140, .030), (.062, .150), (.046, .150)], .008, (0, -.004, 0), grisf, eje='Y', r=0, nombre='cartela', uv=.8, detalle=1); quitar(c, lambda f: all(v.co.z < .0151 for v in f.verts) or all(v.co.x < .0461 for v in f.verts)); K.espejo(c)
    for x in (-.112, .112):
        for y in (-.032, .032): K.solo_relieve(K.cil(.0175, .003, (x, y, .0155), zinc, seg=20, b=.001, nombre='arandela'))
    t = sin_tapas(K.cil(.0148, .013, (.112, .032, .016), zinc, seg=6, b=0, nombre='tuerca', detalle=0, uv=1.1, suave=20), (0,)); K.espejo(t, 'X'); K.espejo(t, 'Y')
    v = sin_tapas(K.cil(.0082, .014, (.112, .032, .0285), zinc, seg=6, b=0, nombre='perno', detalle=0, uv=.9), (0,)); K.espejo(v, 'X'); K.espejo(v, 'Y')
    # tapa de registro curva con dos tornillos
    US, VS = (-1, -.93, 0, .93, 1), (0, .02, .98, 1)
    def reg(u, v):
        i, j = round(u * 4), round(v * 3); q = US[i] * radians(43); r = .0495 if i in (0, 4) or j in (0, 3) else .0564; return (r * sin(q), -r * cos(q), .47 + .26 * VS[j])
    K.superficie(reg, 4, 3, grisf, nombre='registro', detalle=1, uv=.9, suave=50)
    def junta_reg(u, v): q = radians(49) * (2 * u - 1); return (.0506 * sin(q), -.0506 * cos(q), .462 + .276 * v)
    K.solo_relieve(K.superficie(junta_reg, 8, 1, mate, nombre='registro_junta'))
    for z in (.497, .703): K.solo_relieve(K.cil(.0075, .003, (0, -.0555, z), zinc, seg=16, b=.001, rot=(90, 0, 0), nombre='tornillo'))
    # chapita con el número de cruce
    im = Image.new('RGB', (420, 280), (244, 244, 240)); d = ImageDraw.Draw(im); F = lambda n: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', n)
    d.rectangle((0, 0, 420, 100), fill=(28, 74, 128)); d.text((210, 51), 'SEMÁFORO', font=F(62), fill=(255, 255, 255), anchor='mm'); d.text((210, 190), 'N° 27', font=F(118), fill=(24, 28, 34), anchor='mm')
    K.cartel(im, .099, .066, (0, -.0536, 1.62), rug=.4, nombre='chapa', detalle=1, uv=2.8)
    ch = K.caja((.099, .0036, .066), (0, -.0517, 1.62), zinc, r=0, nombre='chapa_canto', detalle=0, uv=.5); quitar(ch, lambda f: f.normal.y < -.9)

    for z in (1.597, 1.643): K.solo_relieve(K.torno([(.0516, z - .006), (.0516, z + .006)], mat=zinc, seg=28, nombre='fleje')) # flejes que sujetan la chapa

    # ---------------- cabezal: tres cuerpos iguales + tapas ----------------
    def contorno(ins, z): # medio contorno en planta, del centro del frente al centro de la espalda
        w, rf, rb = .170 - ins, .014, .040; y0, y1 = FY + ins, BY - ins
        return [(0, y0, z), (w - rf, y0, z), (w, y0 + rf, z)] + [(w - rb + rb * cos(t), y1 - rb + rb * sin(t), z) for t in (0, pi / 4, pi / 2)] + [(0, y1, z)]
    b = media(K, [contorno(.006, -.150), contorno(0, -.1445), contorno(0, .1445), contorno(.006, .150)], negro, en=(0, 0, ZS[1]), nombre='cuerpo', uv=.62, suave=50, detalle=0); K.copias(b, PASOS); K.espejo(b)
    b = media(K, [contorno(0, 4.1945), contorno(0, 4.232), contorno(.020, 4.250)], negro, tapa=True, nombre='tapa', uv=.55, suave=50, detalle=0); K.P[b.name]['cop'].append(espejo_z(ZS[1])); K.espejo(b)
    K.solo_relieve(K.extruir(rrect(.150, .215, .022, 5, -.222, ZS[1]), .0035, (.1690, 0, 0), negro, eje='X', r=.002, n=2, nombre='panel_lateral'))

    K.solo_relieve(K.extruir(rrect(.236, .226, .026, 5, 0, ZS[1]), .0035, (0, BY - .001, 0), negro, eje='Y', r=.002, n=2, nombre='contratapa'))
    for x in (-.098, .098):
        for z in (-.092, .092): K.solo_relieve(K.cil(.008, .004, (x, BY, ZS[1] + z), tornillo, seg=10, b=.001, rot=(-90, 0, 0), nombre='tornillo_contratapa'))

    # puerta de cada cuerpo con su aro portalente (media puerta, espejada)
    def cuad(ins, y, w=.161, h=.143, r=.026):
        w, h, r = w - ins, h - ins, r - ins; return [(0, y, -h)] + [(w - r + r * sin(t), y, -h + r - r * cos(t)) for t in (0, pi / 4, pi / 2)] + [(w - r + r * cos(t), y, h - r + r * sin(t)) for t in (0, pi / 4, pi / 2)] + [(0, y, h)]
    NC = 11
    def red(r, y): return [(r * sin(pi * i / NC), y, -r * cos(pi * i / NC)) for i in range(NC + 1)]
    A, B = [cuad(0, FY + .002), cuad(0, -.3665), cuad(.0045, -.372)], [red(.1215, -.372), red(.1195, -.390), red(.1022, -.3855)]; V = [q for a in A + B for q in a]; nA = len(A[0]); o = 2 * nA; oB = 3 * nA; nB = NC + 1
    F = [(i * nA + q, i * nA + q + 1, (i + 1) * nA + q + 1, (i + 1) * nA + q) for i in range(2) for q in range(nA - 1)] + [(oB + i * nB + q, oB + i * nB + q + 1, oB + (i + 1) * nB + q + 1, oB + (i + 1) * nB + q) for i in range(2) for q in range(NC)]
    F.append(tuple(o + q for q in range(nA)) + tuple(oB + q for q in range(NC, -1, -1)))
    p = K.pieza(V, F, negro, en=(0, 0, ZS[1]), nombre='puerta', uv=1.0, suave=35, detalle=0); K.copias(p, PASOS); K.espejo(p)
    for x in (-.146, .146): # tornillos de las esquinas
        for z in (-.128, .128): K.solo_relieve(K.cil(.0065, .003, (x, -.3712, ZS[1] + z), tornillo, seg=14, b=.001, rot=(90, 0, 0), nombre='tornillo_puerta'))
    # visera cortada y acampanada: larga y abierta arriba, se recoge hacia abajo; borde gastado más claro (pintado, sin triángulos)
    ANG = 8 * pi / NC # 131°: cada paso de la visera coincide con uno del aro
    vmat = pintura_visera(K, ANG)
    V, F, U = visera(ANG, 8, 0)
    vi = K.pieza(V, F, vmat, en=(0, 0, ZS[1]), nombre='visera', uv=2.0, suave=40, detalle=0, cartel=U); K.copias(vi, PASOS); K.espejo(vi)
    # lentes apagadas: domo suave, siempre detrás del disco del juego
    for z, nom, vid, bor, br in zip(ZS, ('rojo', 'amarillo', 'verde'), ((150, 26, 20), (160, 108, 16), (14, 118, 66)), ((44, 8, 7), (52, 33, 6), (4, 34, 20)), ((206, 92, 82), (214, 172, 84), (84, 190, 138))):
        s = 22; R = .1035; Vv = [(R * sin(2 * pi * i / s), -.3845, -R * cos(2 * pi * i / s)) for i in range(s)] + [(0, -.3962, 0)]; Ff = [(i, (i + 1) % s, s) for i in range(s)]
        q = [[(Vv[a][0] / (2 * R) + .5, Vv[a][2] / (2 * R) + .5) for a in f] for f in Ff]
        K.pieza(Vv, Ff, panal(K, 'lente_' + nom, vid, bor, br), en=(0, 0, z), nombre='lente_' + nom, uvs=[[(a * 2 * R, b * 2 * R) for a, b in f] for f in q], cartel=q, uv=1.9, suave=80, detalle=1)
    # bisagra larga y cierre de cada puerta
    bi = K.cil(.0065, .15, (-.1668, -.356, ZS[1] - .075), mate, seg=6, b=0, nombre='bisagra', detalle=0, uv=.5); sin_tapas(bi); K.copias(bi, PASOS)
    ci = K.pieza([(.160, -.3725, -.017), (.160, -.3725, .017), (.1765, -.367, -.011), (.1765, -.367, .011), (.1765, -.350, -.011), (.1765, -.350, .011), (.165, -.347, -.017), (.165, -.347, .017)], [(0, 2, 3, 1), (2, 4, 5, 3), (4, 6, 7, 5), (1, 3, 5, 7), (0, 6, 4, 2)], K.metal('acero', 0x7d8186, brillo=.5), en=(0, 0, ZS[1]), nombre='cierre', detalle=0, uv=.7); K.copias(ci, PASOS)

    # ---------------- soportes: abrazadera partida + brazo con brida ----------------
    z0 = 4.115; dz = (0, 0, 2 * (ZS[1] - z0))
    ab = K.torno([(.0405, -.026), (.0475, -.024), (.0475, .024), (.0405, .026)], (0, 0, z0), grisf, 8, nombre='abrazadera', uv=.6, suave=50, detalle=0); sin_tapas(ab); K.copias(ab, [dz])
    def bz(w, h, y): return [(x, y, z) for x, z in ((-w, -h), (w, -h), (w, h), (-w, h))]
    br = K.loft([bz(.024, .018, -.036), bz(.024, .018, -.070), bz(.052, .036, -.080), bz(.052, .036, -.092)], grisf, tapas=False, en=(0, 0, z0), nombre='brazo', uv=.8, suave=30, detalle=1); K.copias(br, [dz])
    o = K.caja((.030, .026, .034), (.0585, 0, z0), grisf, r=0, nombre='oreja', detalle=0, uv=.7); quitar(o, lambda f: f.normal.x < -.9); K.copias(o, [dz]); K.espejo(o)
    K.solo_relieve(K.cil(.0085, .004, (.0600, .0125, z0), zinc, seg=6, b=.001, rot=(-90, 0, 0), nombre='bulon'))
    # acometida: cable con malla de goma que sale de la columna y entra por abajo
    K.cano(curvar([(0, -.036, 3.09), (0, -.150, 3.06), (0, -.175, 3.262)], .055, 3), .0115, goma, seg=6, tapas=False, nombre='acometida', detalle=1, uv=.6, suave=70)
    sin_tapas(K.cil(.021, .018, (0, -.1735, 3.234), mate, seg=8, b=0, nombre='prensacable', detalle=0, uv=.6), (1,))

    # ---------------- versión simple para medio (1) y lejos (2): se hornea desde las piezas de cerca ----------------
    def simple(o, dentro, *niv, copia=None):
        """su pieza alta es una copia apenas metida hacia adentro: los rayos encuentran primero las piezas de cerca y,
        donde no hay ninguna (esquinas, huecos), la copia; así no quedan manchas"""
        V, F = copia or ([], [])
        for p in () if copia else o.data.polygons: i = len(V); V += [dentro(*o.data.vertices[v].co) for v in p.vertices]; F.append(tuple(range(i, len(V))))
        a = K.pieza(V, F, K.P[o.name]['mat'], nombre='alta'); a.matrix_world = o.matrix_world.copy(); K.version_alta(o, a); K.P[o.name]['det'] = En(*niv); return o
    def planta(ins, z):
        w, y0, y1 = .170 - ins, -.3722 + ins, BY - ins; a, c = .012, .030; return [(-w + a, y0, z), (w - a, y0, z), (w, y0 + a, z), (w, y1 - c, z), (w - c, y1, z), (-w + c, y1, z), (-w, y1 - c, z), (-w, y0 + a, z)]
    simple(K.loft([planta(.004, 3.250), planta(0, 4.232), planta(.018, 4.250)], negro, nombre='cuerpo_simple', uv=.45, suave=50),
           lambda x, y, z: (x * .992, min(max(y, -.3708), BY - .0015), min(max(z, 3.2515), 4.2485)), 1, 2)
    for z in (3.6, 3.9): K.solo_relieve(K.caja((.31, .002, .008), (0, -.3715, z), K.liso(0x0a0b0c, .9), r=0, nombre='junta'))
    for n, R, niv in ((8, .1255, 1), (5, .130, 2)):
        V, F = [], []; v_, f_, _ = visera(ANG, n, ZS[0], R, inset=(0, .0036)) # baja: afuera y adentro unidas en el borde
        for i in range(n + 1): V += [v_[4 * i], v_[4 * i + 1], v_[4 * i + 3]]
        for i in range(n):
            for q in range(2): F.append((3 * i + q, 3 * i + q + 1, 3 * i + q + 4, 3 * i + q + 3))
        Va, Fa, Ua = visera(ANG, 16, ZS[0], inset=(.0008, .0028))
        o = K.pieza(V, F, vmat, nombre='visera_simple', uv=1.5 if niv == 1 else 1.2, suave=60)
        a = K.pieza(Va, Fa, vmat, nombre='alta', cartel=Ua); K.version_alta(o, a); K.P[o.name]['det'] = En(niv)
        K.P[o.name]['cop'] = SinSombra(Matrix.Translation(q) for q in PASOS_ABAJO)
    s = 10; V = [(.104 * sin(2 * pi * i / s), -.391, z - .104 * cos(2 * pi * i / s)) for z in ZS for i in range(s)]
    simple(K.pieza(V, [tuple(j * s + i for i in range(s)) for j in range(3)], negro, nombre='lente_simple', uv=.8), lambda x, y, z: (x, -.3838, z), 2)
    # columna lejana: tres tramos de ocho caras. El de arriba REUSA la textura de un tramo limpio del caño (copia afinada):
    # horneado en su lugar quedaban manchas negras donde van las abrazaderas
    def tramo(z_a, z_b, r, nombre, **kw):
        V = [(r * cos(pi / 4 * i), r * sin(pi / 4 * i), z) for z in (z_a, z_b) for i in range(8)]
        return K.pieza(V, [(i, (i + 1) % 8, 8 + (i + 1) % 8, 8 + i) for i in range(8)], gris, nombre=nombre, suave=65, **kw)
    Z1, Z2 = 1.672, 2.69
    for z_a, z_b in ((0, Z1), (Z1, Z2)):
        co = tramo(z_a, z_b, .054, 'columna_simple', uv=.5)
        K.version_alta(co, tramo(z_a, z_b, .0475, 'alta')); K.P[co.name]['det'] = En(2)
    s_ = (4.295 - Z2) / (Z2 - Z1) # del tramo limpio al caño de arriba
    K.P[co.name]['cop'] = SinSombra([Matrix.Translation((0, 0, Z2 - Z1 * s_)) @ Matrix.Diagonal((.78, .78, s_, 1))])
    simple(quitar(K.caja((.296, .102, .016), (0, 0, .008), grisf, r=0, nombre='placa_simple', uv=.4), lambda f: f.normal.z < -.9), lambda x, y, z: (x * .97, y * .97, min(z, .0068)), 2)
    cs = sin_tapas(K.torno([(.0488, -.024), (.0488, .024)], (0, 0, z0), grisf, 8, nombre='collar_simple', uv=.35, suave=60)); K.copias(cs, [dz]); simple(cs, lambda x, y, z: (x * .94, y * .94, z * .94), 1)
    V, F = [], []
    for z in (z0, z0 + dz[2]):
        i = len(V); V += [(sx * .026, y, z + sz * .019) for y in (-.037, -.091) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; F += [(i + q, i + (q + 1) % 4, i + 4 + (q + 1) % 4, i + 4 + q) for q in (0, 1, 3)]
    bs = K.pieza(V, F, grisf, nombre='brazo_simple', uv=.35); bm = bmesh.new(); bm.from_mesh(bs.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(bs.data); bm.free()
    simple(bs, lambda x, y, z: (x * .9, y, z - .002 * (1 if (z - z0 if z > 3.9 else z - z0 - dz[2]) > 0 else -1)), 2)

    K.vista('cabezal', (.95, -1.75, 3.35), (0, -.2, 3.76), 34)
    K.vista('lente', (.22, -.95, 3.70), (0, -.38, 3.76), 34)
    K.vista('base', (.50, -1.25, 1.35), (0, 0, .42), 44)
    K.vista('espalda', (1.0, 1.15, 3.55), (0, -.12, 3.74), 40)
