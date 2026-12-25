# Mesa de patio de comidas: tapa laminada de 25 mm con canto ABS, columna de caño y base de fundición de cuatro pies.
from kit import *

def modelo(K):
    X, Y, H, E, R = .5, .4, .75, .025, .06            # media tapa, alto, espesor, radio de esquina
    def lam(N): # laminado claro: grano fino parejo y brillo irregular por el uso (zona de tinte)
        a = lin(0xf3f1ea); m = N.ruido(5, 4, .6); g = N.ruido(95, 2, .6)
        c = N.mezcla(N.rango(m, .35, .7, 0, .05), a, mezcla(a, (0, 0, 0), .5)); c = N.mezcla(N.rango(g, .52, .70, 0, .11), c, mezcla(a, (.16, .14, .12), .6)); c = N.mezcla(N.rango(g, .46, .30, 0, .5), c, (1, 1, .98))
        return dict(color=c, rug=N.rango(m, .3, .7, .28, .42), tinte=1)
    tapa = K.material('laminado', lam)
    canto = K.plastico(0x45484d, brillo=.36, textura=.3)
    fondo = K.material('contrachapa', lambda N: dict(color=N.mezcla(N.rango(N.ruido(30, 2, .5), .35, .7, 0, .08), lin(0xc2b8a8), lin(0xa89e8e)), rug=.75))
    hierro = K.pintura(0x2a2c30, brillo=.36, desgaste=.55, grano=.8)
    cano = K.pintura(0x2a2c30, brillo=.38, desgaste=.4, grano=.6)
    # --- tapa: un cuarto, reflejado 4 veces (cuadruplica la nitidez de la textura y no deja juntas)
    def contorno(q): # un cuarto del borde, metido q hacia adentro
        n = 6; return [(X - q, 0)] + [(X - R + (R - q) * cos(pi / 2 * i / n), Y - R + (R - q) * sin(pi / 2 * i / n)) for i in range(n + 1)] + [(0, Y - q)]
    def cuarto(o): K.espejo(o, 'X'); K.espejo(o, 'Y'); return o
    b = .003; c = contorno(b)
    cuarto(K.pieza([(0, 0, H)] + [(x, y, H) for x, y in c], [tuple(range(len(c) + 1))], tapa, nombre='laminado')); n = len(c)
    todo = c[:-1] + [(-x, y) for x, y in c[::-1]][1:-1] + [(-x, -y) for x, y in c[:-1]] + [(x, -y) for x, y in c[::-1]][1:-1]
    K.pieza([(x, y, H - E) for x, y in todo if abs(x * y) > 1e-9], [tuple(range(4 * (n - 2)))[::-1]], fondo, nombre='reverso', uv=.2)
    per = [(b, H), (0, H - b), (0, H - E + b), (b, H - E)]; A = [contorno(q) for q, _ in per]; m = len(c)
    V = [(x, y, z) for a, (_, z) in zip(A, per) for x, y in a]; F, U = [], []; s = [0]; h = [0]
    for p, q in zip(c, c[1:]): s.append(s[-1] + hypot(q[0] - p[0], q[1] - p[1]))
    for p, q in zip(per, per[1:]): h.append(h[-1] + hypot(q[0] - p[0], q[1] - p[1]))
    for j in range(len(per) - 1):
        for i in range(m - 1): F.append((j * m + i, (j + 1) * m + i, (j + 1) * m + i + 1, j * m + i + 1)); U.append([(s[a] * .5, -h[e] * 2) for a, e in ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))])
    cuarto(K.pieza(V, F, canto, nombre='canto', uvs=U, suave=100, uv=1.2))
    # --- columna: cubo central de fundición (domo y boca donde entra el caño), caño de 76 mm y plato superior
    def abierto(o): # sin tapas: quedan ocultas
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if len(f.verts) > 4], context='FACES'); bm.to_mesh(o.data); bm.free(); return o
    abierto(K.torno([(.062, .016), (.062, .088), (.058, .105), (.050, .116), (.0445, .121), (.0435, .143), (.038, .146)], (0, 0, 0), hierro, 16, nombre='cubo', detalle=1, uv=.8, suave=50))
    abierto(K.torno([(.038, .040), (.038, H - E)], (0, 0, 0), cano, 16, nombre='columna', uv=.6, suave=60))
    abierto(K.torno([(.038, .700), (.064, .716), (.064, H - E)], (0, 0, 0), hierro, 12, nombre='plato', detalle=1, uv=.6, suave=40))
    # --- cuatro pies de fundición en diagonal: nacen altos en el cubo, bajan en curva y terminan en una punta redonda con regatón regulable
    g = atan2(.8, 1.02); ex, ey = Vector((cos(g), sin(g), 0)), Vector((-sin(g), cos(g), 0)); Z0 = .016
    def aro(d, w, t): # sección abierta abajo (no se ve): costados con salida de molde y lomo redondeado
        return [tuple(ex * d + ey * (w * a) + Vector((0, 0, Z0 + (t - Z0) * q))) for a, q in ((-1, 0), (-.93, .60), (-.62, .91), (0, 1), (.62, .91), (.93, .60), (1, 0))]
    S = [(.012, .040, .108), (.080, .034, .093), (.125, .029, .072), (.185, .0255, .054), (.265, .0235, .042), (.345, .0235, .036), (.383, .0258, .035), (.399, .0235, .033), (.409, .0165, .030), (.4135, .007, .026)]
    V = [p for q in S for p in aro(*q)]; n = 7; F = [(i * n + q, (i + 1) * n + q, (i + 1) * n + q + 1, i * n + q + 1) for i in range(len(S) - 1) for q in range(n - 1)]; F.append(tuple(range((len(S) - 1) * n, len(S) * n))[::-1])
    cuarto(K.pieza(V, F, hierro, nombre='pie', suave=65, uv=1.1))
    p = ex * .381; cuarto(abierto(K.torno([(.017, 0), (.0195, .005), (.012, Z0 + .001)], (p.x, p.y, 0), K.goma(), 8, nombre='regaton', detalle=0, uv=.7, suave=50)))
    # --- cruceta atornillada bajo la tapa
    def sup(d, w, z): return [tuple(ex * d + ey * a + Vector((0, 0, q))) for a, q in ((-w, H - E), (-w * .8, z), (w * .8, z), (w, H - E))]
    cuarto(K.loft([sup(.05, .024, .708), sup(.25, .017, .717), sup(.262, .010, .721)], hierro, cerrado=False, nombre='cruceta', detalle=1, uv=.6, suave=30))
    K.vista('canto y esquina', (.85, -.75, 1.05), (.36, -.27, .72), 28)
    K.vista('base', (.75, -.95, .55), (0, 0, .09), 38)
    K.vista('por debajo', (.8, -.9, .3), (0, 0, .68), 40)
    K.vista('punta del pie', (.66, -.60, .28), (.28, -.22, .03), 24)
