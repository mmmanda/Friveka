# Inodoro de loza con mochila de apoyar (mochila contra la pared, +Y).
# Taza y pie de una sola pieza (secciones continuas, con el relieve del sifón a los costados), asiento y tapa cerrada,
# bisagras cromadas, mochila de frente curvo con su tapa, pulsador doble, junta, flexible con llave de paso y capuchones.
from kit import *

# media silueta del borde de la taza (x, y), de la punta delantera al fondo
BORDE = [(0, -.336), (.070, -.328), (.127, -.297), (.167, -.240), (.181, -.155), (.172, -.050),
         (.153, .030), (.144, .085), (.143, .140), (.146, .200), (.150, .260), (.135, .310), (.095, .320), (0, .320)]
# media silueta de asiento y tapa
ASIENTO = [(0, -.340), (.046, -.3375), (.090, -.326), (.128, -.304), (.158, -.272), (.177, -.232), (.1845, -.185),
           (.1835, -.120), (.174, -.052), (.156, .018), (.130, .065), (.096, .089), (.050, .0955), (0, .096)]

def aro(media): return list(media) + [(-x, y) for x, y in media[-2:0:-1]]

def modelo(K):
    K.jaula = .0015; K.fuerza_ao = .6; K.ao = .12
    # recorrido del sifón (y, z): baja de la taza hacia atrás, hace el codo y sale al piso
    SIFON = [(-.110, .275), (-.045, .262), (.015, .215), (.050, .150), (.095, .105), (.150, .112), (.195, .095), (.215, .030), (.218, 0)]
    camino = suave(SIFON, 2)
    def fn_loza(N):
        """loza esmaltada (igual que el lavatorio) con el caño del sifón moldeado a los costados del pie"""
        a = lin(0xf3f2ee); o = N.xyz(N.pos()); y, z = o[1], o[2]; m = N.mat
        d = 9
        for (ay, az), (by, bz) in zip(camino, camino[1:]):
            ey, ez = by - ay, bz - az; py = m('SUBTRACT', y, ay); pz = m('SUBTRACT', z, az)
            t = m('MULTIPLY', m('ADD', m('MULTIPLY', py, ey), m('MULTIPLY', pz, ez)), 1 / (ey * ey + ez * ez), lim=True)
            qy = m('SUBTRACT', py, m('MULTIPLY', t, ey)); qz = m('SUBTRACT', pz, m('MULTIPLY', t, ez))
            d = m('MINIMUM', d, m('SQRT', m('ADD', m('MULTIPLY', qy, qy), m('MULTIPLY', qz, qz))))
        lado = m('MULTIPLY', N.rango(m('ABSOLUTE', o[0]), .055, .085), m('LESS_THAN', z, .33))
        lomo = N.rango(d, .014, .048, 1, 0)                      # perfil redondeado del caño
        lomo = m('MULTIPLY', m('SINE', m('MULTIPLY', lomo, pi / 2)), lado)
        surco = m('MULTIPLY', m('MULTIPLY', N.rango(d, .034, .046, 0, 1), N.rango(d, .048, .072, 1, 0)), lado)
        col = N.mezcla(N.rango(N.ruido(4, 3), .4, .7, 0, .05), a, mezcla(a, (0, 0, 0), .3))
        col = N.mezcla(m('MULTIPLY', surco, .22), col, lin(0x9a9da0))
        return dict(color=col, rug=.12, relieve=lomo, prof=.012)
    loza = K.material('loza_inodoro', fn_loza)
    plast = K.plastico(0xf2f1ec, brillo=.22, textura=.1)
    cromo = K.metal('cromo')
    malla = K.metal('aluminio', brillo=.3)
    junta = K.goma(0xb9bab7)

    def sin_cara(o, cond):
        bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update()
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if cond(f)], context='FACES'); bm.to_mesh(o.data); bm.free()

    # ---------- taza + pie: (z, factor de ancho, y delantera, y trasera) ----------
    SEC = [(0, .655, -.205, .262), (.040, .590, -.180, .246), (.105, .545, -.165, .235),
           (.175, .575, -.190, .232), (.235, .705, -.240, .245), (.290, .860, -.292, .275), (.335, .955, -.320, .308),
           (.386, 1.0, -.336, .320), (.397, .978, -.329, .315)]
    CY = -.10
    def bulto(y, z):
        d = min(hypot(y - a, z - b) for a, b in camino)
        return .022 * math.exp(-(d / .045) ** 2)
    aros = []
    for z, fx, yf, yb in SEC:
        A = []
        for x, y in aro(BORDE):
            yy = CY + (y - CY) * ((CY - yf) / (CY + .336) if y < CY else (yb - CY) / (.320 - CY))
            xx = x * fx
            if abs(x) > .08 and z < .33: xx += math.copysign(bulto(yy, z), x)
            A.append((xx, yy, z))
        aros.append(A)
    taza = K.loft(aros, loza, nombre='taza', suave=60, uv=1.1)
    sin_cara(taza, lambda f: f.normal.z < -.9 and f.calc_center_median().z < .001)

    # ---------- asiento y tapa ----------
    def capa(z, f, dz=None):
        cy = -.12
        return [(x * f, cy + (y - cy) * f, z + (dz(y) if dz else 0)) for x, y in aro(ASIENTO)]
    # una sola piel con la junta entre asiento y tapa como banda gris (no se desarma en los niveles lejanos)
    tm = K.plastico(0xf2f1ec, brillo=.22, textura=.1)
    AR = [capa(.3955, .984), capa(.4135, .994), capa(.4190, .988), capa(.4345, 1.0),
          capa(.4445, .962), capa(.4500, .82), capa(.4518, .40)]
    n = len(AR[0]); V = [p for a in AR for p in a]; F, U = [], []
    # desarrollo en un solo disco (sin costuras): de lejos el simplificador puede conservar el contorno
    largo = [0.] * len(AR)
    for i in range(len(AR) - 2, -1, -1): largo[i] = largo[i + 1] + sum((Vector(AR[i + 1][q]) - Vector(AR[i][q])).length for q in range(n)) / n * (2.6 if i == 1 else 1)   # la junta, más ancha en la textura
    def uvd(i, q): x, y, _ = AR[-1][q]; k = 1 + largo[i] / .062; return (x * k, (y + .12) * k)
    for i in range(len(AR) - 1):
        for q in range(n):
            t = (q + 1) % n; F.append((i * n + q, i * n + t, (i + 1) * n + t, (i + 1) * n + q)); U.append([uvd(i, q), uvd(i, t), uvd(i + 1, t), uvd(i + 1, q)])
    F.append(tuple((len(AR) - 1) * n + q for q in range(n))); U.append([uvd(len(AR) - 1, q) for q in range(n)])
    F.append(tuple(range(n))[::-1]); U.append([(AR[0][q][0] + 1, AR[0][q][1]) for q in range(n)][::-1])
    tapa = K.pieza(V, F, tm, nombre='tapa', suave=50, uv=1.0, uvs=U)
    ranura = K.liso(0xa9aaa8, rug=.4); tapa.data.materials.append(K.M[ranura]['m'])
    for f in tapa.data.polygons:
        if .4137 < f.center.z < .4188: f.material_index = 1
    # bisagras: dos tambores cromados detrás de la tapa, sobre su base
    base = K.cil(.014, .022, (.075, .116, .396), plast, seg=8, b=0, nombre='base_bisagra', detalle=0, uv=.6); K.espejo(base)
    perno = K.cil(.0125, .048, (.051, .113, .423), cromo, eje='X', seg=10, b=.003, nombre='bisagra', detalle=1, uv=.8); K.espejo(perno)
    brazo = K.caja((.034, .026, .012), (.075, .098, .428), plast, r=.003, n=1, nombre='brazo', detalle=0, uv=.5); K.espejo(brazo)

    # ---------- mochila: frente curvo, se angosta abajo ----------
    def seccion(z, a, yf, yb, r=.028, comba=.014):
        pts = []
        def esquina(cx, cy, a0, rr, n):
            return [(cx + rr * cos(a0 + pi / 2 * i / n), cy + rr * sin(a0 + pi / 2 * i / n)) for i in range(n + 1)]
        pts += esquina(a - r, yf + r + .004, -pi / 2, r, 3)
        pts += esquina(a - .012, yb - .012, 0, .012, 1)
        pts += esquina(-a + .012, yb - .012, pi / 2, .012, 1)
        pts += esquina(-a + r, yf + r + .004, pi, r, 3)
        for t in (-.5, 0, .5):  # panza del frente
            x = t * (a - r); pts.append((x, yf + .004 - comba * (1 - t * t) + .010))
        return [(x, y, z) for x, y in pts]
    cuerpo = K.loft([seccion(.4035, .160, .190, .318), seccion(.409, .174, .179, .328), seccion(.424, .180, .175, .332),
                     seccion(.762, .192, .170, .335),
                     seccion(.764, .199, .162, .339, .033), seccion(.769, .200, .161, .340, .034), seccion(.780, .200, .161, .340, .034),
                     seccion(.786, .195, .166, .336, .031), seccion(.788, .184, .176, .328, .026)], loza, nombre='mochila', suave=50, uv=.95)
    goma = K.loft([seccion(.396, .140, .196, .305), seccion(.405, .140, .196, .305)], junta, tapas=False, nombre='junta', detalle=0, uv=.3)

    # ---------- pulsador doble ----------
    YP = .250
    K.torno([(.033, .787), (.0325, .7915), (.028, .7935)], (0, YP, 0), cromo, seg=14, nombre='aro_pulsador', uv=1.0, detalle=1)
    for a0, a1, alto in ((radians(95), radians(265), .0128), (radians(-85), radians(85), .0118)):
        medio = circ(.0265, 7, 0, 0, a0, a1)
        K.extruir(medio, alto, (0, YP, .800 - .0128), cromo, r=.0016, n=1, nombre='pulsador', detalle=0, uv=1.0)

    # ---------- entrada de agua: tuerca, flexible mallado y llave de paso en la pared ----------
    XA = -.163
    K.cil(.0165, .014, (XA, .262, .391), plast, seg=8, b=0, nombre='tuerca', detalle=1, uv=.4)
    tubo = bezier([(XA, .262, .392), (XA, .262, .27), (XA - .014, .225, .17), (XA - .006, .262, .175), (XA, .292, .185)], 9)
    K.cano(tubo, .0068, malla, seg=5, tapas=False, nombre='flexible', detalle=0, uv=.6)
    K.cil(.0125, .050, (XA, .288, .185), cromo, eje='Y', seg=8, b=0, nombre='llave', detalle=0, uv=.6)
    K.cil(.024, .006, (XA, .334, .185), cromo, eje='Y', seg=10, b=0, nombre='roseta', detalle=0, uv=.6)
    K.caja((.012, .012, .036), (XA - .019, .305, .185), cromo, r=0, nombre='manija', detalle=0, uv=.5)

    # ---------- capuchones de los tornillos al piso ----------
    cap = K.esfera(.012, (.112, .085, .030), plast, seg=7, ani=3, esc=(.75, 1, 1), nombre='capuchon', detalle=0, uv=.4); K.espejo(cap)

    K.vista('perfil', (1.9, 0, .55), (0, 0, .40), 28)
    K.vista('arriba', (.35, -.75, 1.35), (0, .02, .50), 36)
    K.vista('agua', (-.85, -.05, .50), (-.10, .20, .28), 34)
    K.vista('pulsador', (.22, -.10, 1.08), (0, .24, .77), 30)
