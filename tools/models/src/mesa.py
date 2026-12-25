# Mesa de patio de comidas: tapa laminada de 25 mm con canto ABS, columna de caño y base de fundición de cuatro pies.
from kit import *

def modelo(K):
    X, Y, H, E, R = .5, .4, .75, .025, .06            # media tapa, alto, espesor, radio de esquina
    def lam(N): # laminado claro: moteado fino, brillo irregular por el uso (zona de tinte)
        a = lin(0xf3f1ea); m = N.ruido(5, 4, .6); q = N.celdas(105); w = N.xyz(N.celdas(105, sal='Color'))[0]
        c = N.mezcla(N.rango(m, .35, .7, 0, .07), a, mezcla(a, (0, 0, 0), .5)); mota = N.rango(q, .30, .42, 1, 0); c = N.mezcla(N.mat('MULTIPLY', mota, N.rango(w, .62, .70, 0, .34)), c, mezcla(a, (.1, .1, .11), .7)); c = N.mezcla(N.mat('MULTIPLY', mota, N.rango(w, .34, .28, 0, .22)), c, mezcla(a, (.3, .22, .14), .6))
        return dict(color=c, rug=N.rango(m, .3, .7, .3, .44), tinte=1)
    tapa = K.material('laminado', lam)
    canto = K.plastico(0x45484d, brillo=.45, textura=.3)
    fondo = K.pintura(0x9c9384, brillo=.8, desgaste=0)
    hierro = K.pintura(0x2a2c30, brillo=.46, desgaste=.9, grano=5)
    cano = K.pintura(0x2a2c30, brillo=.34, desgaste=.4, grano=1)
    # --- tapa: un cuarto, reflejado 4 veces (cuadruplica la nitidez de la textura y no deja juntas)
    def contorno(q): # un cuarto del borde, metido q hacia adentro
        n = 6; return [(X - q, 0)] + [(X - R + (R - q) * cos(pi / 2 * i / n), Y - R + (R - q) * sin(pi / 2 * i / n)) for i in range(n + 1)] + [(0, Y - q)]
    def cuarto(o): K.espejo(o, 'X'); K.espejo(o, 'Y'); return o
    b = .003; c = contorno(b)
    cuarto(K.pieza([(0, 0, H)] + [(x, y, H) for x, y in c], [tuple(range(len(c) + 1))], tapa, nombre='laminado')); n = len(c)
    todo = c[:-1] + [(-x, y) for x, y in c[::-1]][1:-1] + [(-x, -y) for x, y in c[:-1]] + [(x, -y) for x, y in c[::-1]][1:-1]
    K.pieza([(x, y, H - E) for x, y in todo if abs(x * y) > 1e-9], [tuple(range(4 * (n - 2)))[::-1]], fondo, nombre='reverso', uv=.2)
    per = [(b, H), (b * .29, H - b * .29), (0, H - b), (0, H - E + b), (b, H - E)]; A = [contorno(q) for q, _ in per]; m = len(c)
    V = [(x, y, z) for a, (_, z) in zip(A, per) for x, y in a]; F, U = [], []; s = [0]; h = [0]
    for p, q in zip(c, c[1:]): s.append(s[-1] + hypot(q[0] - p[0], q[1] - p[1]))
    for p, q in zip(per, per[1:]): h.append(h[-1] + hypot(q[0] - p[0], q[1] - p[1]))
    for j in range(len(per) - 1):
        for i in range(m - 1): F.append((j * m + i, (j + 1) * m + i, (j + 1) * m + i + 1, j * m + i + 1)); U.append([(s[a] * .5, -h[e] * 2) for a, e in ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))])
    cuarto(K.pieza(V, F, canto, nombre='canto', uvs=U, suave=100, uv=1.2))
    # --- columna: campana de fundición, collar, caño de 76 mm y plato superior
    def abierto(o): # sin tapas: quedan ocultas
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if len(f.verts) > 4], context='FACES'); bm.to_mesh(o.data); bm.free(); return o
    abierto(K.torno([(.058, .088), (.0515, .108), (.048, .120), (.0475, .135), (.044, .1395), (.038, .140)], (0, 0, 0), hierro, 16, nombre='campana', detalle=1, uv=.8, suave=50))
    abierto(K.torno([(.038, .070), (.038, H - E)], (0, 0, 0), cano, 16, nombre='columna', uv=.6, suave=60))
    abierto(K.torno([(.038, .690), (.044, .692), (.062, .713), (.064, .716), (.064, H - E)], (0, 0, 0), hierro, 16, nombre='plato', detalle=1, uv=.6, suave=50))
    # --- cuatro pies de fundición en diagonal: nacen altos en la campana, bajan en curva y terminan en taco redondeado
    g = atan2(.8, 1.02); ex, ey = Vector((cos(g), sin(g), 0)), Vector((-sin(g), cos(g), 0))
    def aro(d, w, t, z0): # sección abierta abajo (no se ve): costados con salida de molde y lomo redondeado
        return [tuple(ex * d + ey * (w * a) + Vector((0, 0, z0 + (t - z0) * k))) for a, k in ((-1, 0), (-.94, .62), (-.55, .95), (.0, 1), (.55, .95), (.94, .62), (1, 0))]
    def soldada(o): bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.to_mesh(o.data); bm.free(); return o
    S = [(.026, .052, .116, .020), (.066, .043, .103, .020), (.115, .034, .082, .020), (.180, .029, .060, .018), (.270, .027, .043, .013), (.350, .029, .035, .010), (.382, .026, .032, .009), (.400, .015, .028, .009), (.404, 0, .024, .009)]
    cuarto(soldada(K.loft([aro(*q) for q in S][::-1], hierro, cerrado=False, nombre='pie', suave=60)))
    p = ex * .368; cuarto(abierto(K.torno([(.019, 0), (.0205, .012)], (p.x, p.y, 0), K.goma(), 8, nombre='regaton', detalle=0, uv=.6)))
    # --- cruceta atornillada bajo la tapa
    def sup(d, w, z): return [tuple(ex * d + ey * a + Vector((0, 0, q))) for a, q in ((-w, H - E), (-w * .8, z), (w * .8, z), (w, H - E))]
    cuarto(K.loft([sup(.05, .024, .708), sup(.25, .017, .717), sup(.262, .010, .721)], hierro, cerrado=False, nombre='cruceta', detalle=1, uv=.6, suave=30))
    K.vista('canto y esquina', (.85, -.75, 1.05), (.36, -.27, .72), 28)
    K.vista('base', (.75, -.95, .55), (0, 0, .09), 38)
    K.vista('por debajo', (.8, -.9, .3), (0, 0, .68), 40)
    K.vista('taco del pie', (.62, -.62, .3), (.27, -.21, .03), 26)
