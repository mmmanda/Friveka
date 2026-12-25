# Farola ornamental de plaza, fundición pintada de negro: pedestal octogonal con tableros, columna torneada con
# tramo estriado y anillos, travesaño portaescalera, cuatro volutas, farol octogonal de vidrio opalino y techo
# de chapa en doble curva con remate. Lo octogonal es un solo gajo repetido 8 veces (comparte textura).
from kit import *

T8 = tan(pi / 8)
GIROS = [((0, 0, 0), a) for a in range(45, 360, 45)]

class Solo:
    """niveles de detalle exactos en los que se ve una pieza (el taller solo pregunta 'detalle >= nivel')"""
    def __init__(s, *n): s.n = n
    def __ge__(s, l): return l in s.n

CERCA, MEDIO, LEJOS = Solo(0), Solo(1), Solo(2)

def aro(r, z, n, r2=None, a0=-pi / 2):
    return [((r if r2 is None or i % 2 == 0 else r2) * cos(a0 + 2 * pi * i / n), (r if r2 is None or i % 2 == 0 else r2) * sin(a0 + 2 * pi * i / n), z) for i in range(n)]

def piel(K, aros, mat, comp=1., tapa1=False, **kw):
    """sólido de secciones simétricas: la textura se dobla al medio y se puede comprimir a lo largo"""
    s = len(aros[0]); m = len(aros); h = s // 2; V = [tuple(p) for a in aros for p in a]; F, U = [], []
    d = lambda a, b: (Vector(a) - Vector(b)).length
    cen = [(0, 0, a[0][2]) for a in aros]; L = [0]
    for i in range(m - 1): L.append(L[-1] + max(d(aros[i][0], aros[i + 1][0]), .002) / (comp[i] if hasattr(comp, '__len__') else comp))
    W = []
    for a in aros:
        q = [0]
        for i in range(h): q.append(q[-1] + d(a[i], a[i + 1]))
        W.append(q)
    doble = lambda q: q if q <= h else s - q
    for i in range(m - 1):
        for q in range(s):
            t = (q + 1) % s; F.append((i * s + q, i * s + t, (i + 1) * s + t, (i + 1) * s + q)); U.append([(W[i][doble(q)], L[i]), (W[i][doble(t)], L[i]), (W[i + 1][doble(t)], L[i + 1]), (W[i + 1][doble(q)], L[i + 1])])
    if tapa1:
        c = [(m - 1) * s + q for q in range(s)]; F.append(tuple(c)); U.append([(V[k][0] + 9, V[k][1] + 9) for k in c])
    return K.pieza(V, F, mat, uvs=U, **kw)

def gajo(K, perfil, mat, comp=1., **kw):
    """un octavo de cuerpo octogonal: perfil [(apotema, z)] de abajo hacia arriba; cara al frente. Se repite 8 veces."""
    V, F, U = [], [], []; L = [0]
    for (a, z), (b, w) in zip(perfil, perfil[1:]): L.append(L[-1] + hypot(b - a, w - z) / comp)
    for a, z in perfil: V += [(-a * T8, -a, z), (a * T8, -a, z)]
    for i in range(len(perfil) - 1):
        F.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2)); U.append([(V[k][0], L[k // 2]) for k in F[-1]])
    o = K.pieza(V, F, mat, uvs=U, **kw); K.copias(o, GIROS); return o

def modelo(K):
    K.jaula = .009
    def hierro(N, base=0x2e3135, r0=.30, r1=.44, met=.25):
        a = lin(base); o = N.xyz(N.pos()); m = N.ruido(5, 3, .6, 0, N.pos())
        col = N.mezcla(N.rango(m, .35, .7, 0, .35), a, mezcla(a, (0, 0, 0), .35))
        col = N.mezcla(N.mat('MULTIPLY', N.borde(.006), .6), col, lin(0x858b93))
        polvo = N.mat('MULTIPLY', N.rango(o[2], .20, .01, 0, 1), N.rango(N.ruido(28, 4, .65, 0, N.pos()), .42, .66, .05, .35))
        col = N.mezcla(polvo, col, lin(0x85817a))
        return dict(color=col, rug=N.mat('ADD', N.rango(m, .35, .7, r0, r1), N.mat('MULTIPLY', polvo, .45)), metal=met)
    fe = K.material('fundicion', hierro)
    filo = K.material('filo_moldura', lambda N: hierro(N, 0x555a61, .34, .46, .2))
    fondo = K.material('fondo_tablero', lambda N: hierro(N, 0x1a1c1f, .40, .52, .15))
    chapa = K.material('chapa_techo', lambda N: hierro(N, 0x2b2e32, .52, .66, .08))
    def opal(N):
        o = N.xyz(N.pos()); z = o[2]; m = N.ruido(14, 3, .6, 0, N.pos())
        # más encendido a la altura de la lámpara, más apagado contra el marco de abajo
        col = N.rampa(N.rango(z, 3.99, 4.37), [(0, lin(0xd9c8a0)), (.22, lin(0xf3e2b8)), (.52, lin(0xfffbee)), (.78, lin(0xf8e9c4)), (1, lin(0xe2d2ac))])
        col = N.mezcla(N.rango(m, .35, .7, 0, .08), col, lin(0xcdbb92))
        luz = N.rango(N.mat('ABSOLUTE', N.mat('SUBTRACT', z, 4.18)), 0, .2, .85, .45)
        # carpintería de cada paño: arco rebajado y travesaño bajo, calculados (no geometría: no se dentan)
        M = lambda op, a, b=None: N.mat(op, a, b) if b is not None else N.mat(op, a)
        za, b_ = 4.285, .058; a_ = (.150 + .100 * (za - 3.995) / .375) * T8 - .013
        u, v = M('DIVIDE', o[0], a_), M('DIVIDE', M('SUBTRACT', z, za), b_)
        f = M('SQRT', M('ADD', M('MULTIPLY', u, u), M('MULTIPLY', v, v)))
        gu, gv = M('DIVIDE', u, a_), M('DIVIDE', v, b_)
        g = M('SQRT', M('ADD', M('MULTIPLY', gu, gu), M('MULTIPLY', gv, gv)))
        d_arco = M('DIVIDE', M('ABSOLUTE', M('MULTIPLY', M('SUBTRACT', f, 1.), f)), M('MAXIMUM', g, .001))
        arco = M('MULTIPLY', N.rango(d_arco, .0050, .0085, 1, 0), N.rango(z, za - .012, za - .004, 0, 1))
        trav = N.rango(M('ABSOLUTE', M('SUBTRACT', z, 4.052)), .0052, .0088, 1, 0)
        linea = M('MAXIMUM', arco, trav)
        col = N.mezcla(linea, col, lin(0x23262a))
        return dict(color=col, rug=M('ADD', .18, M('MULTIPLY', linea, .22)), luz=M('MULTIPLY', luz, M('SUBTRACT', 1., linea)))
    vid = K.material('opalino', opal)
    ranura = K.liso(0x0b0c0e, .6); zinc = K.metal('hierro', 0x6b6f75)

    def luego(o):
        """las piezas de niveles medio y lejano toman color y sombra de las de cerca"""
        K.version_alta(o, K.pieza([(0, 0, .3), (.001, 0, .3), (0, .001, .3)], [(0, 1, 2)], ranura, nombre='nada'))
        return o

    # ============ pedestal octogonal (apotema) ============
    PED = [(.200, 0), (.200, .052), (.181, .064), (.186, .085), (.176, .106), (.158, .112),
           (.154, .130), (.154, .570), (.175, .594), (.172, .620), (.150, .630), 
           (.130, .665), (.082, .722), (.070, .760)]
    gajo(K, PED, fe, nombre='pedestal', detalle=CERCA, uv=1.7, suave=50)
    # tablero moldurado en cada cara (horneado)
    a = .154
    def marco(w, z0, z1, g, sal, r, nombre, mat=filo):
        cz = (z0 + z1) / 2
        K.solo_relieve(K.extruir(rrect(w, z1 - z0, r, 5, 0, cz), sal, (0, -a - sal, 0), mat, eje='Y', r=.0012, n=1, huecos=[rrect(w - 2 * g, z1 - z0 - 2 * g, max(r - g, .002), 5, 0, cz)], nombre=nombre))
    K.solo_relieve(K.extruir(rrect(.080, .328, .021, 5, 0, .350), .001, (0, -a - .001, 0), fondo, eje='Y', r=0, nombre='fondo'))
    marco(.100, .175, .525, .011, .0045, .030, 'tablero')
    marco(.060, .200, .500, .005, .0025, .016, 'filete')
    K.solo_relieve(K.cil(.019, .004, (0, -a + .0005, .350), filo, eje='Y', seg=16, b=.0015, nombre='roseta', rot=(90, 0, 0)))
    K.solo_relieve(K.cil(.008, .0052, (0, -a + .0005, .350), zinc, eje='Y', seg=10, b=.0015, nombre='boton', rot=(90, 0, 0)))

    # ============ columna torneada ============
    N = 12
    def col(perfil, nombre, n=N, det=CERCA, comp=1., uv=.8, suave_=50, tapa=False):
        return piel(K, [aro(r, z, n) for r, z in perfil], fe, comp=comp, tapa1=tapa, nombre=nombre, detalle=det, uv=uv, suave=suave_)
    # cuello entre pedestal y fuste estriado
    col([(.081, .752), (.094, .778), (.072, .824), (.068, .985), (.084, 1.008), (.070, 1.050)], 'cuello')
    piel(K, [aro(r, z, 20, r2) for r, r2, z in ((.068, .068, 1.045), (.073, .061, 1.085), (.065, .054, 1.780), (.060, .060, 1.820))], fe, comp=(1, 5, 1), nombre='estriado', detalle=CERCA, uv=.8, suave=28)
    col([(.060, 1.815), (.079, 1.840), (.060, 1.885), (.068, 1.902), (.055, 1.925), (.046, 3.440),
         (.062, 3.466), (.060, 3.492), (.047, 3.575), (.071, 3.648),
         (.042, 3.740), (.037, 3.905), (.115, 3.958), (.125, 3.975)], 'fuste',
        comp=[1] * 5 + [9] + [1] * 8)

    # ============ travesaño portaescalera ============
    zt = 3.710
    def esferita(x, r, seg, nombre, det):
        o = K.esfera(r, (0, 0, 0), fe, seg=seg, ani=4 if seg > 5 else 2, nombre=nombre, detalle=det, uv=.7, suave=60)
        o.matrix_world = Matrix.Translation((x, 0, zt)); K.copias(o, [((0, 0, 0), 180)]); return o
    o = K.cano([(.040, 0, zt), (.300, 0, zt)], .0135, fe, seg=6, tapas=False, nombre='travesano', detalle=CERCA, uv=.7); K.copias(o, [((0, 0, 0), 180)])
    esferita(.312, .025, 6, 'bocha', CERCA)
    o = K.cano([(.085, 0, zt), (.105, 0, zt)], .020, fe, seg=6, tapas=False, nombre='collarin', detalle=CERCA, uv=.6); K.copias(o, [((0, 0, 0), 180)])

    # ============ volutas que sostienen el farol (4, en diagonal) ============
    d = Vector((cos(pi / 4), sin(pi / 4), 0))
    ejeV = [(.040, 3.500), (.084, 3.538), (.100, 3.610), (.088, 3.700), (.083, 3.785), (.101, 3.863), (.136, 3.915), (.164, 3.948), (.170, 3.982)]
    # rizo en espiral que nace tangente al brazo y se enrosca hacia afuera y abajo
    rizo = [(.142, 3.922), (.170, 3.928), (.194, 3.915), (.204, 3.890), (.197, 3.866), (.178, 3.857), (.163, 3.871), (.170, 3.891)]
    cuatro = [((0, 0, 0), a) for a in (90, 180, 270)]
    pts = lambda L: [tuple(d * x + Vector((0, 0, z))) for x, z in L]
    for nom, linea, r, r2 in (('voluta', ejeV, .012, .0105), ('rizo', rizo, .009, .0055)):
        K.copias(K.cano(pts(linea), r, fe, seg=4, r2=r2, tapas=nom == 'rizo', nombre=nom, detalle=CERCA, uv=.7, suave=100), cuatro)

    # ============ farol octogonal ============
    A0, A1, Z0, Z1 = .150, .250, 3.995, 4.370
    gajo(K, [(.120, 3.972), (.172, 3.984), (A0 + .004, 4.012), (A0 - .006, 4.012)], fe, nombre='bandeja', detalle=CERCA, uv=1.1)
    def vidrioA(z): return A0 + (A1 - A0) * (z - Z0) / (Z1 - Z0)
    gajo(K, [(vidrioA(4.008), 4.008), (vidrioA(Z1), Z1)], vid, nombre='vidrio', detalle=CERCA, uv=2.3)
    # montantes en las ocho aristas
    c = 1 / cos(pi / 8); ang = -pi / 2 + pi / 8
    def arista(ap, z): return (ap * c * cos(ang), ap * c * sin(ang), z)
    o = K.cano([arista(vidrioA(4.005), 4.005), arista(vidrioA(Z1 + .004), Z1 + .004)], .0105, fe, seg=3, tapas=False, nombre='montante', detalle=CERCA, uv=.9, suave=30); K.copias(o, GIROS)
    # aro superior y techo en doble curva
    gajo(K, [(A1 - .012, Z1 - .006), (A1 + .010, Z1 - .004), (A1 + .014, Z1 + .022), (A1 - .004, Z1 + .026)], fe, nombre='aro', detalle=CERCA, uv=1.1)
    TECHO = [(.245, 4.396), (.347, 4.400), (.347, 4.418), (.322, 4.429), (.240, 4.452), (.165, 4.495),
             (.112, 4.545), (.085, 4.566), (.072, 4.568), (.062, 4.598), (.096, 4.602), (.052, 4.632), (.018, 4.640)]
    gajo(K, TECHO, chapa, nombre='techo', detalle=CERCA, uv=1.1, suave=40)
    o = K.cano([arista(a_, z + .0015) for a_, z in (TECHO[2], TECHO[4], TECHO[5], TECHO[7])], .0075, fe, seg=3, tapas=False, nombre='limatesa', detalle=CERCA, uv=.6, suave=60); K.copias(o, GIROS)
    piel(K, [aro(r, z, 6) for r, z in ((.020, 4.636), (.030, 4.664), (.008, 4.680), (.0015, 4.700))], fe, tapa1=True, nombre='remate', detalle=CERCA, uv=1.0, suave=60)

    # ============ nivel medio (dibujado a mano) ============
    gajo(K, [(.200, 0), (.198, .058), (.182, .092), (.155, .125), (.154, .570), (.173, .604), (.132, .665), (.070, .760)], fe, nombre='pedestal_m', detalle=MEDIO, uv=.35, suave=50)
    col([(.081, .752), (.090, .788), (.064, .880), (.068, .985), (.083, 1.018), (.069, 1.060), (.061, 1.800), (.078, 1.850), (.055, 1.925),
         (.046, 3.440), (.061, 3.478), (.047, 3.520), (.071, 3.650), (.050, 3.690), (.037, 3.905), (.122, 3.972)], 'col_m', n=8, det=MEDIO, comp=3, uv=.35)
    gajo(K, [(.120, 3.972), (.171, 3.985), (A0 + .002, 4.010)], fe, nombre='bandeja_m', detalle=MEDIO, uv=.3)
    gajo(K, [(vidrioA(4.008), 4.008), (vidrioA(Z1), Z1)], vid, nombre='vidrio_m', detalle=MEDIO, uv=.5)
    o = K.cano([arista(vidrioA(4.005), 4.005), arista(vidrioA(Z1 + .004), Z1 + .004)], .0095, fe, seg=3, tapas=False, nombre='montante_m', detalle=MEDIO, uv=.3); K.copias(o, GIROS)
    gajo(K, [(A1 - .012, Z1 - .006), (A1 + .013, Z1 + .010), (.350, 4.402), (.350, 4.416), (.230, 4.458), (.110, 4.548), (.064, 4.575), (.090, 4.606), (.012, 4.645)], chapa, nombre='techo_m', detalle=MEDIO, uv=.4, suave=40)
    piel(K, [aro(r, z, 4) for r, z in ((.012, 4.642), (.027, 4.667), (.0015, 4.700))], fe, nombre='remate_m', detalle=MEDIO, uv=.4)
    o = K.cano([(.040, 0, zt), (.300, 0, zt)], .0145, fe, seg=4, tapas=False, nombre='travesano_m', detalle=MEDIO, uv=.3); K.copias(o, [((0, 0, 0), 180)])
    esferita(.313, .025, 5, 'bocha_m', MEDIO)
    K.copias(K.cano(pts([(.038, 3.500), (.100, 3.615), (.086, 3.760), (.140, 3.910), (.170, 3.975)]), .0115, fe, seg=3, tapas=False, nombre='voluta_m', detalle=MEDIO, uv=.3), cuatro)

    # ============ nivel lejano ============
    gajo(K, [(.200, 0), (.170, .110), (.156, .590), (.066, .760)], fe, nombre='pedestal_l', detalle=LEJOS, uv=.3, suave=40)
    piel(K, [aro(r, z, 4) for r, z in ((.092, .755), (.074, 1.900), (.058, 3.680), (.047, 3.975))], fe, comp=5, nombre='col_l', detalle=LEJOS, uv=.3, suave=30)
    gajo(K, [(vidrioA(3.975), 3.975), (vidrioA(Z1), Z1)], vid, nombre='vidrio_l', detalle=LEJOS, uv=.4)
    gajo(K, [(A1, Z1), (.350, 4.405), (.100, 4.560), (.012, 4.700)], chapa, nombre='techo_l', detalle=LEJOS, uv=.35, suave=30)
    for y in (0,):
        K.pieza([(-.33, 0, zt - .02), (.33, 0, zt - .02), (.33, 0, zt + .02), (-.33, 0, zt + .02)], [(0, 1, 2, 3)], fe, nombre='trav_l', detalle=LEJOS, uv=.3)
        K.pieza([(.33, .0005, zt - .02), (-.33, .0005, zt - .02), (-.33, .0005, zt + .02), (.33, .0005, zt + .02)], [(0, 1, 2, 3)], fe, nombre='trav_l2', detalle=LEJOS, uv=.3)
    # volutas lejanas: una lámina quebrada de dos caras por brazo (silueta en S bajo el farol)
    lad = Vector((-d.y, d.x, 0)) * .0006
    perfil_l = [(.045, 3.515), (.108, 3.625), (.100, 3.840), (.204, 3.905), (.168, 3.975), (.074, 3.800), (.076, 3.640)]
    for k, sg in enumerate((1, -1)):
        V = [tuple(Vector(q) + lad * sg) for q in pts(perfil_l)]
        caras = [(0, 1, 6), (6, 1, 2, 5), (5, 2, 3, 4)]
        K.copias(K.pieza(V, [c if sg > 0 else c[::-1] for c in caras], fe, nombre=f'voluta_l{k}', detalle=LEJOS, uv=.3), cuatro)
    for n_ in [n_ for n_, p_ in K.P.items() if p_['det'] is MEDIO or p_['det'] is LEJOS]:
        luego(K.P[n_]['o'])

    K.vista('farol', (.95, -1.55, 3.75), (0, 0, 4.12), 36)
    K.vista('columna', (.9, -1.7, 1.75), (0, 0, 1.3), 40)
    K.vista('pedestal', (.6, -.95, .85), (0, 0, .45), 46)
    K.vista('techo', (.55, -1.0, 5.05), (0, 0, 4.48), 36)
