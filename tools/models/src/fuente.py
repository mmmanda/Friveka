# Fuente de plaza: pileta cuadrada de esquinas redondeadas con cornisa moldurada (un tramo repetido 4 veces),
# agua horneada con ondas, espuma y cáusticas, pedestal torneado con zócalo sobre el agua, plato de 2,8 m,
# copa superior y surtidor central; chorros y cortina como geometría translúcida (K.vidrio).
from kit import *
import bmesh

class Lejos(int):
    def __ge__(s, nivel): return nivel == 2

ZA = .47      # nivel del agua
W0, R0 = 7.9, .85   # rectángulo nominal del muro (la cornisa vuela .05)

def sin_tapa(o, z):
    """borra la tapa plana (n-gono) a la altura z: queda tapada por otra pieza o por el agua"""
    me = o.data; bm = bmesh.new(); bm.from_mesh(me)
    fs = [f for f in bm.faces if len(f.verts) > 4 and all(abs(v.co.z - z) < 1e-5 for v in f.verts)]
    bmesh.ops.delete(bm, geom=fs, context='FACES_ONLY'); bm.to_mesh(me); bm.free(); me.update()

def modelo(K):
    # ---------- materiales ----------
    def piedra_f(c, pozo):
        """hormigón claro; la franja mojada sobre el agua oscurece un poco (solo adentro de la pileta)"""
        def f(N):
            a = lin(c); m = N.ruido(3, 6, .62); f_ = N.ruido(45, 4, .7); por = N.celdas(120)
            col = N.mezcla(N.rango(m, .3, .72, 0, .42), mezcla(a, (1, 1, 1), .12), mezcla(a, (0, 0, 0), .35))
            col = N.mezcla(N.rango(por, 0, .16, .5, 0), col, mezcla(a, (0, 0, 0), .5))
            xo = N.xyz(); x, y, z = xo[0], xo[1], xo[2]
            adentro = N.rango(N.mat('MAXIMUM', N.mat('ABSOLUTE', x), N.mat('ABSOLUTE', y)), 3.50, 3.36, 0, 1) if pozo else 1
            mojado = N.mat('MULTIPLY', adentro, N.rango(z, .565, .47, 0, .55))
            sucio = N.mat('MULTIPLY', N.rango(N.ruido(14, 4, .6), .35, .65, .3, 1), mojado)
            col = N.mezcla(sucio, col, mezcla(a, (.4, .46, .45), .45))
            pie = N.rango(z, .05, 0, 0, .25) if pozo else 0
            col = N.mezcla(pie, col, mezcla(a, (0, 0, 0), .5)) if pozo else col
            return dict(color=col, rug=.88, relieve=N.mat('ADD', f_, N.rango(por, 0, .2, -.7, 0)), prof=.0014)
        return K.material('piedraf' + K._id(c, pozo), f)

    def agua_f(N):
        xo = N.xyz(); x, y = xo[0], xo[1]
        r = N.mat('SQRT', N.mat('ADD', N.mat('MULTIPLY', x, x), N.mat('MULTIPLY', y, y)))
        prof = N.rango(N.ruido(.9, 3, .5), .3, .7, 0, 1)
        col = N.mezcla(prof, lin(0x5fb3d3), lin(0x8bd2e8))
        cau = N.celdas(1.2, 'DISTANCE_TO_EDGE'); linea = N.rango(cau, 0, .24, 1, 0)
        col = N.mezcla(N.mat('MULTIPLY', linea, .28), col, lin(0xc4ecf6))
        dist = N.mat('ABSOLUTE', N.mat('SUBTRACT', r, 1.66))
        espuma = N.mat('MULTIPLY', N.rango(dist, .05, .30, 1, 0), N.rango(N.ruido(7, 4, .6), .38, .62, .25, 1))
        col = N.mezcla(N.mat('MULTIPLY', espuma, .85), col, lin(0xf2fbff))
        orilla = N.rango(N.mat('MAXIMUM', N.mat('ABSOLUTE', x), N.mat('ABSOLUTE', y)), 3.28, 3.45, 0, .35)
        col = N.mezcla(N.mat('MULTIPLY', orilla, N.rango(N.ruido(5, 3, .5), .3, .7, 0, 1)), col, lin(0x4a9cbc))
        ondas = N.onda(2.1, 'Z', .7, 2, tipo='RINGS')
        rel = N.mat('ADD', N.mat('MULTIPLY', ondas, .6), N.mat('MULTIPLY', N.ruido(8, 3, .5), .4))
        return dict(color=col, rug=.06, relieve=rel, prof=.0028)
    agua = K.material('agua_f', agua_f)
    muro = piedra_f(0xcfd2d6, True)
    col = piedra_f(0xdadcde, True)       # pedestal (zócalo mojado)
    plato_m = piedra_f(0xd4d6d9, False)
    junta = K.pintura(0x8e9195, brillo=.8, desgaste=0)
    chorro = K.vidrio(0xcfeefa, .5)
    cort = K.vidrio(0xcfeefa, .22)

    # ---------- pileta: tramo (esquina + lado) moldurado, 4 copias que comparten textura ----------
    PERF = [(0, 0), (0, .50), (.05, .55), (.05, .60), (.035, .625), (-.47, .625), (-.49, .60), (-.45, .545), (-.45, .40)]
    NE = 5
    aros = [rrect(W0 + 2 * o, W0 + 2 * o, R0 + o, NE) for o, z in PERF]
    sel = list(range(0, NE + 2))        # esquina NE + lado norte
    V, F, U = [], [], []
    for k, ((o, z), aro) in enumerate(zip(PERF, aros)): V += [(aro[i][0], aro[i][1], z) for i in sel]
    nv = len(sel)
    lp = [0]
    for a, b in zip(PERF, PERF[1:]): lp.append(lp[-1] + hypot(b[0] - a[0], b[1] - a[1]))
    for k in range(len(PERF) - 1):
        ua = [0]; ub = [0]
        for i in range(nv - 1):
            pa, pb = aros[k][sel[i]], aros[k][sel[i + 1]]; ua.append(ua[-1] + hypot(pb[0] - pa[0], pb[1] - pa[1]))
            pa, pb = aros[k + 1][sel[i]], aros[k + 1][sel[i + 1]]; ub.append(ub[-1] + hypot(pb[0] - pa[0], pb[1] - pa[1]))
        for i in range(nv - 1):
            F.append((k * nv + i, k * nv + i + 1, (k + 1) * nv + i + 1, (k + 1) * nv + i))
            U.append([(ua[i], lp[k]), (ua[i + 1], lp[k]), (ub[i + 1], lp[k + 1]), (ub[i], lp[k + 1])])
    tramo = K.pieza(V, F, muro, nombre='muro', suave=40, uv=1.2, uvs=U)
    K.copias(tramo, [((0, 0, 0), 90), ((0, 0, 0), 180), ((0, 0, 0), 270)])
    # reveses de las lajas de la cornisa y hendidura de la base (relieve horneado, 0 triángulos)
    for x in (-2.0, 0.0, 2.0): K.solo_relieve(K.caja((.012, .52, .006), (x, 3.72, .627), junta, r=0, nombre='junta'))

    # ---------- agua de la pileta (horneada, con ondas, espuma y cáusticas) ----------
    def anillo(ext, hue, z, mat, nombre, uv, detalle=3):
        n = len(ext); V = [(p[0], p[1], z) for p in ext] + [(p[0], p[1], z) for p in hue]
        F = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        U = [[(V[a][0], V[a][1]) for a in f] for f in F]
        return K.pieza(V, F, mat, nombre=nombre, suave=80, uv=uv, uvs=U, detalle=detalle)
    ext = rrect(W0 - 2 * .46, W0 - 2 * .46, R0 - .46, NE)
    hue = [(1.0 * cos(atan2(p[1], p[0])), 1.0 * sin(atan2(p[1], p[0]))) for p in ext]
    anillo(ext, hue, ZA, agua, 'agua', 2.4)

    # ---------- pedestal torneado (zócalo sobre el agua, vaso, collarín, nudo y cuello) ----------
    ped = [(1.00, .43), (1.00, .56), (.96, .60), (.78, .62), (.70, .66), (.56, .72), (.45, .81), (.40, .92),
           (.31, 1.08), (.31, 1.11), (.35, 1.13), (.35, 1.16), (.27, 1.20), (.31, 1.25), (.325, 1.31), (.30, 1.37), (.24, 1.42), (.19, 1.46), (.17, 1.52), (.21, 1.57), (.30, 1.60)]
    p = K.torno(ped, (0, 0, 0), col, seg=28, nombre='pedestal', suave=70, uv=2.6)
    sin_tapa(p, .43); sin_tapa(p, 1.60)

    # ---------- plato principal (2,8 m): borde con labio, interior que baja al agua ----------
    plato = [(.30, 1.60), (.85, 1.665), (1.22, 1.76), (1.385, 1.835), (1.425, 1.885), (1.385, 1.935), (1.31, 1.915), (1.245, 1.874)]
    q = K.torno(plato, (0, 0, 0), plato_m, seg=44, nombre='plato', suave=75, uv=2.6)
    sin_tapa(q, 1.60); sin_tapa(q, 1.874)
    c40 = circ(1.25, 44); c40i = circ(.15, 44)
    anillo(c40, c40i, 1.878, agua, 'agua_plato', 1.3)

    # ---------- tallo y copa superior ----------
    copa = [(.15, 1.86), (.14, 1.94), (.21, 1.99), (.15, 2.03), (.28, 2.07), (.41, 2.14), (.46, 2.205), (.445, 2.23), (.41, 2.22), (.30, 2.186), (.285, 2.18)]
    c = K.torno(copa, (0, 0, 0), plato_m, seg=24, nombre='copa', suave=75, uv=2.6)
    sin_tapa(c, 1.86); sin_tapa(c, 2.18)
    anillo(circ(.29, 24), circ(.07, 24), 2.19, agua, 'agua_copa', 3, detalle=1)
    K.esfera(.075, (0, 0, 2.20), plato_m, seg=12, ani=4, nombre='bola', detalle=1)

    # ---------- agua que cae ----------
    K.torno([(.032, 2.20), (.028, 2.40), (.016, 2.53), (0, 2.55)], (0, 0, 0), chorro, seg=6, nombre='surtidor')
    def arco(a, r0, z0, r1, z1, alto, n=5):
        pts = []
        for i in range(n + 1):
            t = i / n; r = r0 + (r1 - r0) * t; z = z0 + (z1 - z0) * t + alto * 4 * t * (1 - t)
            pts.append((r * cos(a), r * sin(a), z))
        return pts
    for i in range(6):
        a = 2 * pi * i / 6 + pi / 6
        K.cano(arco(a, .38, 2.21, .95, 1.885, .22, 5), .016, chorro, seg=3, r2=.011, nombre='chorro', uv=.3, detalle=0)
    for i in range(12):
        a = 2 * pi * (i + .5) / 12; r0 = 1.40; r1 = 1.62
        K.cano([(r0 * cos(a), r0 * sin(a), 1.87), ((r0 + .09) * cos(a), (r0 + .09) * sin(a), 1.35), (r1 * cos(a), r1 * sin(a), ZA + .005)], .012, chorro, seg=3, tapas=False, nombre='hilo', uv=.3, detalle=1)
    # cortina simplificada solo para el nivel lejano
    K.torno([(1.40, 1.87), (1.60, ZA + .005), (1.57, ZA + .005), (1.38, 1.87)], (0, 0, 0), cort, seg=16, nombre='cortina_lejos', detalle=Lejos(2))

    K.vista('plato', (2.8, -3.6, 2.6), (0, 0, 1.7), 38)
    K.vista('pedestal', (1.9, -2.6, 1.2), (0, 0, 1.1), 38)
    K.vista('borde', (3.3, -4.6, 1.3), (3.0, -3.0, .5), 38)
    K.vista('copa', (1.2, -1.7, 2.7), (0, 0, 2.2), 34)
