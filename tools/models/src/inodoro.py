# Inodoro de loza con mochila de apoyar (mochila contra la pared, +Y).
# Taza y pie de una sola pieza (secciones continuas, con el relieve del sifón a los costados), asiento y tapa cerrada,
# bisagras cromadas, mochila de frente curvo con su tapa, pulsador doble, junta, flexible con llave de paso y capuchones.
from kit import *

# media silueta del borde de la taza (x, y), de la punta delantera al fondo
BORDE = [(0, -.336), (.070, -.328), (.127, -.297), (.167, -.240), (.181, -.155), (.172, -.050),
         (.150, .045), (.143, .130), (.150, .260), (.135, .310), (.095, .320), (0, .320)]
# media silueta de asiento y tapa
ASIENTO = [(0, -.340), (.048, -.337), (.093, -.324), (.133, -.299), (.163, -.265), (.180, -.218), (.1845, -.148),
           (.176, -.060), (.155, .022), (.120, .077), (.065, .0945), (0, .096)]

def aro(media): return list(media) + [(-x, y) for x, y in media[-2:0:-1]]

def modelo(K):
    K.jaula = .0015; K.fuerza_ao = .6; K.ao = .12
    loza = K.ceramica(0xf4f4f0)
    plast = K.plastico(0xf2f1ec, brillo=.24, textura=.12)
    cromo = K.metal('cromo')
    malla = K.metal('aluminio', brillo=.3)
    junta = K.goma(0x6d6f70)

    def sin_cara(o, cond):
        bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update()
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if cond(f)], context='FACES'); bm.to_mesh(o.data); bm.free()

    # ---------- taza + pie: (z, factor de ancho, y delantera, y trasera) ----------
    SEC = [(0, .655, -.205, .262), (.040, .590, -.180, .246), (.105, .545, -.165, .235),
           (.175, .575, -.190, .232), (.235, .705, -.240, .245), (.290, .860, -.292, .275), (.335, .955, -.320, .308),
           (.370, .998, -.334, .319), (.386, 1.0, -.336, .320), (.397, .978, -.329, .315)]
    CY = -.10
    def bulto(y, z):  # recorrido del sifón: baja desde la taza hacia atrás y vuelve al piso
        camino = suave([(-.085, .265), (.020, .235), (.075, .165), (.115, .095), (.180, .095), (.215, .030)], 6)
        d = min(hypot(y - a, z - b) for a, b in camino)
        return .034 * math.exp(-(d / .040) ** 2) if z > .002 else 0
    aros = []
    for z, fx, yf, yb in SEC:
        A = []
        for x, y in aro(BORDE):
            yy = CY + (y - CY) * ((CY - yf) / (CY + .336) if y < CY else (yb - CY) / (.320 - CY))
            xx = x * fx
            if abs(x) > .09 and z < .30: xx += math.copysign(bulto(yy, z), x)
            A.append((xx, yy, z))
        aros.append(A)
    taza = K.loft(aros, loza, nombre='taza', suave=55, uv=1.0)
    sin_cara(taza, lambda f: f.normal.z < -.9 and f.calc_center_median().z < .001)

    # ---------- asiento y tapa ----------
    def capa(z, f, dz=None):
        cy = -.12
        return [(x * f, cy + (y - cy) * f, z + (dz(y) if dz else 0)) for x, y in aro(ASIENTO)]
    # una sola piel con la ranura entre asiento y tapa: no se desarma en los niveles lejanos
    tapa = K.loft([capa(.3955, .968), capa(.4020, .990), capa(.4135, .990), capa(.4165, .950), capa(.4195, .950), capa(.4235, 1.0),
                   capa(.436, 1.0), capa(.4445, .955), capa(.450, .76), capa(.4515, .30)], plast, nombre='tapa', suave=50, uv=.9)
    # fondo de la ranura en gris suave (sombra entre asiento y tapa)
    K.liso(0xa4a5a3, rug=.4); ranura = K.liso(0xa4a5a3, rug=.4); tapa.data.materials.append(K.M[ranura]['m'])
    for f in tapa.data.polygons:
        if .4150 < f.center.z < .4210 and abs(f.normal.z) < .6: f.material_index = 1
    # bisagras: base plástica, perno cromado y brazo que entra en la tapa
    base = K.cil(.016, .016, (.075, .120, .396), plast, seg=8, b=0, nombre='base_bisagra', detalle=1, uv=.6); K.espejo(base)
    perno = K.cil(.0115, .050, (.050, .118, .4225), cromo, eje='X', seg=8, b=0, nombre='bisagra', detalle=1, uv=.8); K.espejo(perno)
    brazo = K.caja((.030, .034, .011), (.075, .100, .430), plast, r=0, nombre='brazo', detalle=0, uv=.5); K.espejo(brazo)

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
                     seccion(.56, .186, .172, .334), seccion(.762, .192, .170, .335),
                     seccion(.764, .199, .162, .339, .033), seccion(.769, .200, .161, .340, .034), seccion(.780, .200, .161, .340, .034),
                     seccion(.786, .195, .166, .336, .031), seccion(.788, .184, .176, .328, .026)], loza, nombre='mochila', suave=50, uv=.95)
    goma = K.loft([seccion(.396, .140, .196, .305), seccion(.405, .140, .196, .305)], junta, tapas=False, nombre='junta', detalle=1, uv=.3)

    # ---------- pulsador doble ----------
    YP = .250
    K.torno([(.033, .787), (.0325, .7915), (.028, .7935)], (0, YP, 0), cromo, seg=14, nombre='aro_pulsador', uv=1.0, detalle=2)
    for a0, a1, alto in ((radians(95), radians(265), .0128), (radians(-85), radians(85), .0118)):
        medio = circ(.0265, 7, 0, 0, a0, a1)
        K.extruir(medio, alto, (0, YP, .800 - .0128), cromo, r=.0016, n=1, nombre='pulsador', detalle=1, uv=1.0)

    # ---------- entrada de agua: tuerca, flexible mallado y llave de paso en la pared ----------
    XA = -.163
    K.cil(.0165, .014, (XA, .262, .391), plast, seg=8, b=0, nombre='tuerca', detalle=1, uv=.4)
    tubo = bezier([(XA, .262, .392), (XA, .262, .27), (XA - .014, .225, .17), (XA - .006, .262, .175), (XA, .292, .185)], 9)
    K.cano(tubo, .0068, malla, seg=5, tapas=False, nombre='flexible', detalle=1, uv=.6)
    K.cil(.0125, .050, (XA, .288, .185), cromo, eje='Y', seg=8, b=0, nombre='llave', detalle=1, uv=.6)
    K.cil(.024, .006, (XA, .334, .185), cromo, eje='Y', seg=10, b=0, nombre='roseta', detalle=1, uv=.6)
    K.caja((.012, .012, .036), (XA - .019, .305, .185), cromo, r=0, nombre='manija', detalle=0, uv=.5)

    # ---------- capuchones de los tornillos al piso ----------
    cap = K.esfera(.012, (.112, .085, .030), plast, seg=7, ani=3, esc=(.75, 1, 1), nombre='capuchon', detalle=0, uv=.4); K.espejo(cap)

    K.vista('perfil', (1.9, 0, .55), (0, 0, .40), 28)
    K.vista('arriba', (.35, -.75, 1.35), (0, .02, .50), 36)
    K.vista('agua', (-.85, -.05, .50), (-.10, .20, .28), 34)
    K.vista('pulsador', (.22, -.10, 1.08), (0, .24, .77), 30)
