# Poste de nombre de calle: caño galvanizado de 76 mm con tapa a presión, placa base soldada con cartelas y cuatro
# anclajes (tuerca y espárrago), y dos abrazaderas partidas (z=3,95 y z=2,95) donde el juego cuelga las chapas.
# Sin chapita de inventario: el modelo se repite en todas las esquinas y el mismo número en todas se nota.
from kit import *
import bmesh

R = .038                      # radio del caño (76 mm)
Z0, ZT, NT = .010, 4.366, 2   # caño: de la placa a la tapa, en tramos iguales que comparten textura
L = (ZT - Z0) / NT
ZA = (3.95, 2.95)             # abrazaderas (las usa el juego)

class En:
    """niveles exactos en los que aparece una pieza (se usa en detalle=)"""
    def __init__(s, *n): s.n = n
    def __ge__(s, nivel): return nivel in s.n

def quitar(o, cond):
    bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update(); bmesh.ops.delete(bm, geom=[f for f in bm.faces if cond(f)], context='FACES'); bm.to_mesh(o.data); bm.free(); return o

def sin_tapas(o, cual=(0, 1)):
    zs = [v.co.z for v in o.data.vertices]; lim = [(min(zs), max(zs))[c] for c in cual]
    return quitar(o, lambda f: len(f.verts) > 2 and any(all(abs(v.co.z - l) < 1e-5 for v in f.verts) for l in lim))

class SinSombra(list):
    """copias que salen en la malla pero no tapan nada al hornear (si no, oscurecen la pieza lejana, que va por dentro)"""
    def __iter__(s): return iter(())

def comprimir(o, k):
    """achica el desarrollo a lo largo: las tiras largas y finas no dejan empaquetar (el floreado no tiene dirección)"""
    for d in o.data.uv_layers['UVMap'].data: d.uv.y *= k
    return o

def modelo(K):
    K.fuerza_ao = .5   # la punta es el espejo del pie: con sombra fuerte quedan rayas oscuras bajo la tapa
    def galvanizado(nombre, c, rug):
        # cincado mate: floreado suave y poco metálico, para que la cara en sombra siga leyéndose gris
        a = lin(c)
        def f(N):
            man = N.ruido(5, 4, .6); flor = N.celdas(38, sal='Color')
            col = N.mezcla(N.rango(man, .32, .7, 0, .16), a, mezcla(a, (0, 0, 0), .4))
            col = N.mezcla(.16, col, N.rampa(flor, [(.1, mezcla(a, (0, 0, 0), .3)), (.9, mezcla(a, (1, 1, 1), .3))]))
            col = N.mezcla(N.mat('MULTIPLY', N.borde(.003), .3), col, mezcla(a, (1, 1, 1), .45))
            return dict(color=col, rug=N.rango(man, .3, .7, rug - .05, rug + .08), metal=.45, relieve=man, prof=.0003)
        return K.material(nombre, f)
    galv = galvanizado('galv_cano', 0xa9b0b5, .42)
    galv2 = galvanizado('galv_herraje', 0x90979c, .46)     # herrajes: un tono más oscuro, se leen sobre el caño
    zinc = K.liso(0xc3c7ca, .32, metal=.6)
    tapa = K.plastico(0x34373c, brillo=.4)
    junta = K.liso(0x34383c, .7, metal=.3)

    # ---------- caño de 16 lados: el tramo original es el de abajo (sin herrajes arriba); el de arriba es su espejo,
    # así la unión del medio empalma sin costura y la sombra de contacto de abajo queda arriba bajo la tapa ----------
    mitad = Z0 + L
    t = sin_tapas(K.torno([(R, 0), (R, L)], (0, 0, Z0), galv, 16, nombre='cano', detalle=0, suave=50))
    # la pieza de horneado sobra 3 cm en cada punta: sin ella la unión sale con un aro negro
    K.version_alta(t, sin_tapas(K.torno([(R, -.03), (R, L + .03)], (0, 0, Z0), galv, 16, nombre='cano_alta', suave=50)))
    comprimir(t, .2); 
    K.P[t.name]['cop'] = SinSombra([Matrix.Translation((0, 0, 2 * mitad)) @ Matrix.Diagonal((1, 1, -1, 1))])

    # tapa a presión, apenas más ancha que el caño y abombada
    sin_tapas(K.torno([(.0428, 4.350), (.0400, 4.389), (0, 4.400)], mat=tapa, seg=10, nombre='tapa', detalle=0, suave=50, uv=.8), (0,))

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
    es = sin_tapas(K.cil(.0058, .0125, (B, B, .0215), zinc, seg=4, b=0, rot=(0, 0, 45), nombre='esparrago', detalle=0, uv=1.3, suave=50), (0,)); K.copias(es, otros)   # rosca que asoma

    # ---------- abrazaderas partidas: dos medias cañas con orejas y bulones ----------
    dz = [(0, 0, ZA[1] - ZA[0])]
    aro = sin_tapas(K.torno([(R - .0004, -.026), (.0445, -.0235), (.0445, .0235), (R - .0004, .026)], (0, 0, ZA[0]), galv2, 10, nombre='abrazadera', detalle=0, suave=50, uv=1.1)); K.copias(aro, dz)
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
            K.solo_relieve(K.cil(.0118, .0022, (s * .0575, sy * .0064, z), zinc, seg=16, b=.0007, rot=(90 if sy < 0 else -90, 0, 0), nombre='arandela_ab'))
            K.solo_relieve(K.cil(.0088, .003, (s * .0575, -sy * .0078, z), zinc, seg=14, b=.001, rot=(90 if sy > 0 else -90, 0, 0), nombre='bulon_atras'))

    # ---------- versión de media distancia y de lejos (niveles 1 y 2): pocas caras, horneada desde las piezas de cerca ----------
    def lejana(nombre, anillos, seg, mat, en=(0, 0, 0), dentro=.93, mat2=None, desde=99, **kw):
        """tubo de 'seg' lados (mat2 a partir de la banda 'desde'); su pieza alta es otro apenas metido hacia adentro (así no quedan manchas)"""
        def malla(f, nom):
            V = [(r * f * cos(2 * pi * i / seg), r * f * sin(2 * pi * i / seg), z) for r, z in anillos for i in range(seg)]
            Fa = [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i) for j in range(len(anillos) - 1) for i in range(seg)]
            w = 2 * pi * R / seg
            U = [[(i * w, anillos[j][1] * .1), ((i + 1) * w, anillos[j][1] * .1), ((i + 1) * w, anillos[j + 1][1] * .1), (i * w, anillos[j + 1][1] * .1)] for j in range(len(anillos) - 1) for i in range(seg)]
            o = K.pieza(V, Fa, mat, en, nombre=nom, uvs=U, **kw)
            if mat2:
                o.data.materials.append(K.M[mat2]['m'])
                for p in o.data.polygons: p.material_index = int(p.index >= desde * seg)
            return o
        o = malla(1, nombre); K.version_alta(o, malla(dentro, 'alta')); K.P[o.name]['det'] = En(1, 2); return o
    # caño y tapa en una sola pieza: así la tapa oscura no desaparece de lejos
    lejana('cano_lejos', [(R, Z0), (R, 4.352), (.0425, 4.352), (.0410, 4.384), (.002, 4.400)], 6, galv, mat2=tapa, desde=1, uv=.7, suave=65)
    a = lejana('abraz_lejos', [(.047, -.027), (.047, .027)], 6, galv2, (0, 0, ZA[0]), dentro=.84, uv=.6, suave=65)   # la alta queda por dentro del aro de cerca
    K.copias(a, dz)
    p = K.caja((.140, .140, .010), (0, 0, .005), galv2, r=0, nombre='placa_lejos', uv=.4); quitar(p, lambda f: f.normal.z < -.9)
    a = K.caja((.137, .137, .008), (0, 0, .004), galv2, r=0, nombre='alta'); K.version_alta(p, a); K.P[p.name]['det'] = En(1, 2)

    K.vista('base', (.34, -.52, .34), (0, 0, .045), 30)
    K.vista('abrazadera', (.22, -.55, 4.08), (0, 0, 3.95), 30)
    K.vista('atras', (-.45, .75, 3.25), (0, 0, 2.95), 30)
    K.vista('punta', (.55, -1.35, 4.25), (0, 0, 4.12), 30)
