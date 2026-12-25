# Auto hatch de 5 puertas, dos volúmenes (apunta a +X). Comparte el taller de auto_sedan.py (misma piel por secciones,
# ruedas, materiales y niveles): acá se definen su silueta, vidrios, juntas, portón, luces, alerón y nivel lejano.
import os, sys; sys.path.insert(0, os.path.dirname(__file__))
from kit import *
from PIL import Image, ImageDraw, ImageFilter
import bpy
from mathutils import Matrix, Vector
import auto_sedan as A
from auto_sedan import _interp, _sm, _cano, _malla, Lugares, desplazado, APARTE2, LEJANO

L2 = 2.22
A.XR = XR = 1.26
TECHO = _interp([(-L2,.905),(-2.195,1.000),(-2.14,1.065),(-2.02,1.180),(-1.88,1.310),(-1.74,1.425),(-1.58,1.482),(-1.30,1.522),(-.90,1.550),(-.40,1.548),(0,1.528),(.24,1.488),(.47,1.392),(.76,1.228),(1.08,1.042),(1.50,.975),(1.90,.888),(2.09,.822),(2.17,.772),(L2,.708)])
CINTURA = _interp([(-L2,.878),(-2.16,.990),(-1.92,1.090),(-1.50,1.135),(-1.00,1.062),(0,1.010),(1.08,.975),(1.50,.915),(1.90,.832),(2.09,.770),(2.17,.724),(L2,.668)])
PISO = _interp([(-L2,.47),(-2.19,.37),(-2.10,.31),(-1.80,.25),(0,.215),(1.80,.215),(2.05,.23),(2.16,.27),(L2,.36)])
ANCHO = _interp([(-L2,.64),(-2.205,.765),(-2.16,.853),(-2.04,.908),(-1.60,.938),(-.70,.944),(.70,.938),(1.40,.944),(1.80,.912),(2.00,.865),(2.12,.800),(2.185,.710),(L2,.56)], 14)
A.TECHO, A.CINTURA, A.PISO, A.ANCHO = TECHO, CINTURA, PISO, ANCHO

def curva_punta(x, y):
    k = .17 if x > 0 else -.11
    return -k * min(abs(y)/.95, 1.1)**2 * _sm((abs(x) - 1.52) / .70)
A.curva_punta = curva_punta

def punta(s, ang, z, frente=True, sale=0):
    """igual que Piel.punta del sedán, con el centro de barrido de este auto (más corto)"""
    sg = 1 if frente else -1; a = radians(abs(ang)); d = Vector((sg*cos(a), sin(a), 0)); c = Vector((1.5*sg, 2e-4, z))
    p, n = s._rayo(c + d*3, -d)
    if p is None: p, n = c + d*.7, d
    q = p + n*sale
    return (q.x, -q.y if ang < 0 else (0 if ang == 0 else q.y), q.z)
A.Piel.punta = punta

def _estaciones():
    X = [-L2,-2.212,-2.195,-2.14,-2.08,-2.00,-1.90,-1.74,-1.58,-1.42,-1.24,-1.06,-.97,-.72,-.40,-.08,.02,.24,.47,.76,.95,1.08,1.84,2.00,2.09,2.16,2.205,L2]
    for c in (XR, -XR):
        for a in (0,14,30,46,62,76,86): X += [c + A.RARCO*cos(radians(a)), c - A.RARCO*cos(radians(a))]
        X += [c + A.RARCO + .045, c - A.RARCO - .045]
    fijas = (-2.14,-1.74,-1.42,-1.06,-.97,-.08,.02,.24,.95,1.08)   # bordes de vidrios: no se descartan
    out = []
    for x in sorted(X):
        if not out or x - out[-1] > .012: out.append(x)
        elif x in fijas: out[-1] = x
    out[-1] = L2
    return out
A._estaciones = _estaciones

def _zona(x0, x1, r):
    xm = (x0 + x1) / 2
    if r <= 2: return 'bajo'
    if r == 3: return 'zocalo' if A.en_arco(xm) > A.RARCO + .02 else 'pintura'
    if r in (10, 11):
        if -.08 < xm < .02 or -1.06 < xm < -.97: return 'negro'       # parantes B y de la puerta trasera
        if -1.42 < xm < .95: return 'vidrio'                          # puertas y ventanilla fija
    if r >= 13:
        if .24 < xm < 1.08: return 'vidrio'                           # parabrisas
        if -2.14 < xm < -1.74: return 'vidrio'                        # luneta del portón
    return 'pintura'
A._zona = _zona

def _imgs_juntas(K):
    """juntas y nervios de la chapa: de costado (x,z) y de arriba (x,|y|), con la misma codificación que el sedán"""
    E = 500; SS = 2
    def lienzo(w, h): return Image.new('L', (w*SS, h*SS), 128)
    def linea(d, alto, pts, ancho, v, dz=0):
        d.line([((x + 2.5)*E*SS, (alto - z - dz)*E*SS) for x, z in pts], fill=v, width=max(1, int(ancho*E*SS)), joint='curve')
    lat = lienzo(2500, 800); d = ImageDraw.Draw(lat)
    nervio = [(x, CINTURA(x) - .218) for x in [-1.98 + i*.1 for i in range(37)]]
    bajo = suave([(-.82, .50), (-.45, .455), (.3, .435), (.84, .448)], 8)
    for pts in (nervio, bajo):
        linea(d, 1.6, pts, .024, 255, .012); linea(d, 1.6, pts, .028, 42, -.015)
    lat = lat.filter(ImageFilter.GaussianBlur(5*SS)); d = ImageDraw.Draw(lat)
    def junta(pts, w=.011):
        linea(d, 1.6, pts, .006, 225, -.009); linea(d, 1.6, pts, w, 0)
    for t in ([(1.02, 1.02), (1.005, .80), (.94, .58), (.85, .42), (.80, .305)], [(-.03, 1.06), (-.02, .70), (-.015, .295)], [(-1.02, 1.10), (-1.075, .93), (-1.035, .73), (-.91, .55), (-.82, .42), (-.79, .305)]): junta(suave(t, 8))
    junta([(.80, .305), (-.79, .305)])
    junta(suave([(1.64, .545), (1.95, .575), (2.30, .595)], 8), .008); junta(suave([(-1.64, .60), (-1.95, .655), (-2.30, .685)], 8), .008)   # paragolpes
    junta(suave([(-1.72, 1.41), (-1.88, 1.28), (-2.04, 1.12), (-2.15, .975), (-2.19, .80), (-2.21, .66)], 8), .009)                    # borde del portón
    for x in (.14, -.78):   # cazoletas de las manijas
        c = lambda dx, dz: (((x + dx + 2.5)*E*SS), (1.6 - .885 - dz)*E*SS)
        d.ellipse((*c(-.115, .036), *c(.115, -.036)), fill=82, outline=30, width=4*SS)
        d.arc((*c(-.11, .032), *c(.11, -.032)), 20, 160, fill=232, width=4*SS)
    sup = lienzo(2500, 600); d2 = ImageDraw.Draw(sup)
    def T(pts, w=.011):
        linea(d2, 1.2, pts, .006, 222, .010); linea(d2, 1.2, pts, w, 0)
    T(suave([(1.125, .80), (1.45, .775), (1.75, .715), (1.95, .625), (2.035, .50), (2.07, .30), (2.085, -.05)], 8))   # capó
    T([(1.135, .80), (1.125, -.05)], .008)
    T([(-1.69, -.05), (-1.69, .62)], .009)                                          # bisagra del portón, bajo el alerón
    T(suave([(-1.69, .62), (-1.95, .70), (-2.12, .74), (-2.30, .73)], 8), .009)
    out = []
    for nom, im in (('j_lat', lat), ('j_sup', sup)):
        im = im.resize((im.width // SS, im.height // SS), Image.LANCZOS)
        p = os.path.join(K.out, nom + '.png'); im.convert('RGB').save(p); bi = bpy.data.images.load(p); bi.colorspace_settings.name = 'Non-Color'; out.append(bi)
    return out
A._imgs_juntas = _imgs_juntas

def vidriado(K, piel, M):
    idx = lambda a, b: [i for i, x in enumerate(piel.X) if a - .011 <= x <= b + .011]
    ii = idx(-1.42, .95)
    _cano(K, [piel.v(i, 10, .003) for i in ii], .011, M['cromo'], 'moldura_cintura', detalle=0)
    _cano(K, [piel.v(ii[0], 10, .002)] + [piel.v(i, 12, .002) for i in ii] + [piel.v(ii[-1], 10, .002)], .011, M['negro'], 'marco_vent', detalle=0)
    for x0, x1 in ((.24, 1.08), (-2.14, -1.74)):
        jj = idx(x0, x1)
        borde = [piel.v(jj[0], r) for r in (15, 14, 13)] + [piel.v(i, 13) for i in jj[1:-1]] + [piel.v(jj[-1], r) for r in (13, 14, 15)]
        _cano(K, borde, .010, M['negro'], 'burlete', seg=3, detalle=0)
    for y0, y1 in ((.50, .04), (-.06, -.52)):
        ym = (y0 + y1)/2
        K.cano([piel.arriba(1.035, y0, .024), piel.arriba(.98, ym, .026), piel.arriba(.945, y1, .022)], .008, M['negro'], seg=4, nombre='escobilla', tapas=False, detalle=0, uv=.5)
        K.cano([piel.arriba(1.09, y0 + .04, .004), piel.arriba(.98, ym, .034)], .006, M['negro'], seg=4, nombre='brazo_limpia', tapas=False, detalle=0, uv=.5)
    # limpialuneta
    K.cano([piel.arriba(-2.155, .0, .006), piel.arriba(-2.085, -.05, .026)], .009, M['negro'], seg=4, nombre='brazo_luneta', tapas=False, detalle=0, uv=.5)
    K.cano([piel.arriba(-2.095, y, .022) for y in (.16, -.05, -.34)], .009, M['negro'], seg=4, nombre='escobilla_luneta', tapas=False, detalle=0, uv=.5)
    aleron(K, piel, M)
A.vidriado = vidriado

def aleron(K, piel, M):
    """alerón de techo sobre la luneta, con la tercera luz de freno en el borde"""
    ys = [0, .18, .36, .50, .58, .63]; aros = []
    for y in [-v for v in ys[::-1]] + ys[1:]:
        t = abs(y)/.63; largo = 1 - .5*t**4
        zr = lambda x: piel.arriba(x, y)[2]
        xa, xp = -1.48, -1.62 - .34*largo
        aros.append([(xa, y, zr(xa) - .006), (-1.66, y, zr(-1.66) + .030 - .008*t), (xp + .07, y, 1.474 - .022*t**2), (xp, y, 1.446 - .022*t**2),
                     (xp + .016, y, 1.420 - .022*t**2), (-1.74, y, zr(-1.74) - .008), (xa - .05, y, zr(xa - .05) - .022)])
    n = len(aros[0]); m = len(aros); V = [p for a in aros for p in a]; F, U = [], []
    for i in range(m - 1):
        for j in range(n - 1):
            F.append((i*n + j, (i+1)*n + j, (i+1)*n + j + 1, i*n + j + 1))
            U.append([(V[k][1], (j + (1 if k % n != j else 0))*.07) for k in F[-1]])
    for k, i in enumerate((0, m - 1)):
        f = tuple(i*n + j for j in range(n)); F.append(f if i == 0 else f[::-1]); U.append([(V[t][0] + 3 + k, V[t][2]) for t in F[-1]])
    p0, p1, p2 = (Vector(V[i]) for i in F[n*0 + 1][:3])
    if (p1 - p0).cross(p2 - p0).z < 0: F = [f[::-1] for f in F]; U = [u[::-1] for u in U]
    K.pieza(V, F, M['pintura'], nombre='aleron', uvs=U, suave=50, uv=.8, detalle=1)
    K.cano([(-1.958, y, 1.434) for y in (-.14, 0, .14)], .012, K.luz(0xb01018, .3), seg=5, nombre='luz_freno', detalle=0, uv=.6)

def laterales(K, piel, M):
    """manijas, espejos y antena"""
    for x in (.14, -.78):
        z = .888
        h = K.cano([piel.lado(x - .086, z, .002), piel.lado(x - .060, z, .022), piel.lado(x + .060, z, .022), piel.lado(x + .086, z, .002)], .015, M['pintura'], seg=6, nombre='manija', tapas=False, detalle=0, uv=.7)
        K.espejo(h, 'Y')
    dx = .05
    pie = K.cano([(.885 + dx, .842, .99), (.886 + dx, .862, 1.04), (.884 + dx, .884, 1.066)], .030, M['negro'], seg=6, nombre='pie_espejo', tapas=False, uv=.5, detalle=1, perfil=[(.060, 0), (.025, .017), (-.045, .015), (-.058, 0), (-.045, -.015), (.025, -.017)]); K.espejo(pie, 'Y')
    aros = []
    for y, xb, xf, z0, z1 in ((.856, .856, .900, 1.060, 1.104), (.878, .836, .926, 1.046, 1.124), (.930, .826, .948, 1.040, 1.140), (.970, .832, .938, 1.046, 1.142), (.989, .844, .912, 1.058, 1.134), (.995, .858, .884, 1.078, 1.118)):
        cx, rx, cz, rz = (xb + xf)/2 + dx, (xf - xb)/2, (z0 + z1)/2, (z1 - z0)/2; aro = []
        for i in range(12):
            a = 2*pi*i/12; ex, ez = cos(a), sin(a)
            ex = abs(ex)**.6 * (1 if ex > 0 else -1); ez = abs(ez)**.6 * (1 if ez > 0 else -1)
            aro.append((cx + rx*(ex if ex > 0 else max(ex*1.6, -1)), y, cz + rz*ez))
        aros.append(aro[::-1])
    m_, n_ = len(aros), len(aros[0])
    F = [(i*n_ + j, i*n_ + (j+1) % n_, (i+1)*n_ + (j+1) % n_, (i+1)*n_ + j) for i in range(m_ - 1) for j in range(n_)]
    U = [[(j*.026, i*.03), ((j+1)*.026, i*.03), ((j+1)*.026, (i+1)*.03), (j*.026, (i+1)*.03)] for i in range(m_ - 1) for j in range(n_)]
    F += [tuple(range(n_))[::-1], tuple((m_-1)*n_ + j for j in range(n_))]
    V = [p for a in aros for p in a]; U += [[(V[i][0], V[i][2] + .2*k) for i in f] for k, f in enumerate(F[-2:])]
    esp = K.pieza(V, F, M['pintura'], nombre='espejo_carc', uvs=U, suave=55, uv=1.0, detalle=1); K.espejo(esp, 'Y')
    plata = K.material('luna', lambda N: dict(color=N.rampa(N.rango(N.xyz(N.pos())[2], 1.05, 1.14), [(0, lin(0x3b4652)), (1, lin(0xc2d2e2))]), rug=.05, metal=.8))
    q = rrect(.104, .076, .028, 3, .928, 1.093)
    luna = K.pieza([(.8245 + dx, y, z) for y, z in q], [tuple(range(len(q)))[::-1]], plata, nombre='luna', uvs=[[tuple(c) for c in q[::-1]]], detalle=1, uv=.8); K.espejo(luna, 'Y')
    giro = K.cano([(.929 + dx, .892, 1.092), (.9455 + dx, .933, 1.092), (.933 + dx, .974, 1.096)], .0055, K.luz(0xe08a20, .25), seg=4, nombre='giro_espejo', tapas=False, detalle=0, uv=.6); K.espejo(giro, 'Y')
    # antena aleta de tiburón (marca la altura total)
    T = TECHO
    q = [(-.94, T(-.94) - .022), (-1.03, T(-1.03) + .006), (-1.14, 1.563), (-1.24, 1.579), (-1.295, 1.580), (-1.315, 1.565), (-1.28, T(-1.28) - .03)]
    w = [.014, .016, .012, .010, .009, .012, .022]; n_ = len(q)
    V = [(x, -a, z) for (x, z), a in zip(q, w)] + [(x, a, z) for (x, z), a in zip(q, w)]
    F = [tuple(range(n_)), tuple(range(n_, 2*n_))[::-1]] + [(i + n_, i + 1 + n_, i + 1, i) for i in range(n_ - 1)]
    U = [[(V[i][0], V[i][2]) for i in F[0]], [(V[i][0], V[i][2] + .2) for i in F[1]]] + [[(i*.08, .03), ((i+1)*.08, .03), ((i+1)*.08, 0), (i*.08, 0)] for i in range(n_ - 1)]
    K.pieza(V, F, M['pintura'], nombre='aleta', uvs=U, suave=50, detalle=1, uv=.8)
A.laterales = laterales

def tapa_combustible(K, piel, M, color, tinte):
    junta = K.material('junta_tapa', lambda N: dict(color=mezcla(lin(color), (0, 0, 0), .75), rug=.6, tinte=tinte))
    n, cx, cz = 16, -1.62, .915; V = []
    for rr, sale in ((.079, .0015), (.066, .0035), (.060, .0065)):
        for i in range(n):
            a = 2*pi*i/n; p = piel.lado(cx + rr*cos(a), cz + rr*sin(a), sale); V.append((p[0], -p[1], p[2]))
    p = piel.lado(cx, cz, .009); V.append((p[0], -p[1], p[2])); F, Z = [], []
    for j, z in ((0, 'junta'), (1, 'pintura')):
        for i in range(n): k = (i + 1) % n; F.append((j*n + i, j*n + k, (j+1)*n + k, (j+1)*n + i)); Z.append(z)
    for i in range(n): F.append((2*n + i, 2*n + (i + 1) % n, 3*n)); Z.append('pintura')
    p0, p1, p2 = (Vector(V[i]) for i in F[0][:3])
    if (p1 - p0).cross(p2 - p0).y > 0: F = [f[::-1] for f in F]
    _malla(K, 'tapa_nafta', dict(pintura=M['pintura'], junta=junta), V, F, Z, 10**9, uvs=[[(V[i][0], V[i][2]) for i in f] for f in F], suave=50, uv=1.0, detalle=1)
A.tapa_combustible = tapa_combustible

def img_piloto():
    """piloto alto del hatch, envolvente: izquierda de la imagen = hacia el costado. Cristal rojo con guía LED en L,
    módulo de giro ámbar y retroceso claro abajo"""
    W, H = 384, 384; im = Image.new('RGB', (W, H), (44, 3, 7)); d = ImageDraw.Draw(im)
    for y in range(10, H - 10):
        t = y / H; d.line((10, y, W - 11, y), fill=(int(178 - 96 * t), int(13 - 8 * t), int(20 - 11 * t)))
    d.rounded_rectangle((96, 122, 340, 232), 46, fill=(70, 4, 10), outline=(226, 60, 50), width=9)
    L = [(344, 58), (130, 58), (66, 92), (58, 190), (66, 318)]
    d.line(L, fill=(255, 56, 42), width=30, joint='curve'); d.line(L, fill=(255, 180, 150), width=9, joint='curve')
    d.rounded_rectangle((140, 152, 306, 202), 24, fill=(206, 110, 24)); d.line((160, 164, 286, 164), fill=(252, 196, 96), width=9)
    d.rounded_rectangle((110, 262, 336, 326), 30, fill=(204, 208, 216), outline=(96, 8, 12), width=7); d.line((134, 280, 312, 280), fill=(250, 252, 255), width=11)
    d.line((34, 24, W - 36, 22), fill=(240, 110, 100), width=6)
    d.rounded_rectangle((4, 4, W - 5, H - 5), 62, outline=(20, 2, 4), width=12)
    return im.resize((256, 256), Image.LANCZOS)

FARO = A.FARO
PILOTO = (41, 75, lambda t: .765 + .035*max(0, t - .6)/.4, lambda t: 1.045 + .030*t - .03*max(0, t - .75)*4)
PARRILLA = A.PARRILLA

def lente_alta(K, piel, img, a0, a1, zinf, zsup, nu=6, nv=5, alto=.021, rug=.07, luz=.18, nombre='piloto', uv=1.3):
    """como A.lente pero con más filas: el parante trasero es muy curvo y la chapa asomaba a través de la óptica"""
    TU = [0, .05] + [i/nu for i in range(1, nu)] + [.95, 1]; TV = [0, .07] + [i/nv for i in range(1, nv)] + [.93, 1]
    V, F, C = [], [], []; m = len(TU)
    for j, tv in enumerate(TV):
        for i, tu in enumerate(TU):
            borde = i in (0, m - 1) or j in (0, len(TV) - 1)
            z = zinf(tu) + (zsup(tu) - zinf(tu))*tv
            V.append(piel.punta(a0 + (a1 - a0)*tu, z, False, -.006 if borde else alto))
    for j in range(len(TV) - 1):
        for i in range(m - 1):
            q = [(i, j), (i+1, j), (i+1, j+1), (i, j+1)][::-1]
            F.append([b*m + a for a, b in q]); C.append([(1 - TU[a], TV[b]) for a, b in q])
    L = abs(radians(a1 - a0))*.75; H = abs(zsup(.5) - zinf(.5))
    return K.pieza(V, F, K.lamina(img, rug=rug, luz=luz), nombre=nombre, cartel=C, uvs=[[(u*L, v*H) for u, v in c] for c in C], detalle=1, uv=uv, suave=60)

def puntas(K, piel, M, patente):
    cromo = M['cromo']
    ref = K.luz(0xa00c14, .08)
    o = K.cano([piel.punta(a, .565, False, .002) for a in (47, 52, 57, 62)], .013, ref, seg=4, nombre='reflector', detalle=0, uv=.5); K.espejo(o, 'Y')
    f = A.lente(K, piel, A.img_faro(), *FARO, nu=8, alto=.016, rug=.05, luz=.12, nombre='faro', uv=1.45); K.espejo(f, 'Y')
    A.lente(K, piel, A.img_parrilla(), *PARRILLA, nu=8, alto=.009, rug=.25, metal=.35, nombre='parrilla', uv=1.2)
    K.cano(A._borde_lente(piel, *PARRILLA, True, .008, 6), .0095, cromo, seg=4, cerrado=True, nombre='marco_parr', detalle=0, uv=.3)
    n = 14; q = [(cos(2*pi*i/n), sin(2*pi*i/n)) for i in range(n)]
    def emblema(x, z, s, r, nombre):
        V = [(x, s*r*c, z + r*v) for c, v in q]; C = [[(.5 + .5*c, .5 + .5*v) for c, v in q]]
        K.pieza(V, [tuple(range(n))], K.lamina(A.img_emblema(), rug=.18, metal=.6), nombre=nombre, cartel=C, uvs=[[(u*.11, v*.11) for u, v in C[0]]], uv=1.6, detalle=1)
        V2 = [(x - s*.016, s*(r + .006)*c, z + (r + .006)*v) for c, v in q] + V
        K.pieza(V2, [(i, (i+1) % n, (i+1) % n + n, i + n) for i in range(n)], cromo, nombre=nombre + '_borde', uvs=[[(i*.027, 0), ((i+1)*.027, 0), ((i+1)*.027, .018), (i*.027, .018)] for i in range(n)], detalle=0, uv=.5)
    emblema(piel.punta(0, .606)[0] + .022, .606, 1, .058, 'emblema')
    emblema(piel.punta(0, .872, False)[0] - .016, .872, -1, .046, 'emblema_cola')
    A.lente(K, piel, A.img_toma(), -36, 36, lambda t: .268 + .020*max(0, abs(2*t - 1) - .7)/.3, lambda t: .392 - .030*max(0, abs(2*t - 1) - .6)/.4, nu=10, alto=.008, rug=.5, nombre='toma', uv=.55)
    a = A.lente(K, piel, A.img_antiniebla(), 40, 55, .335, .408, nu=3, alto=.011, rug=.08, nombre='antiniebla', uv=1.3); K.espejo(a, 'Y')
    pil = lente_alta(K, piel, img_piloto(), *PILOTO); K.espejo(pil, 'Y')
    _cano(K, [piel.punta(a, .955, False, .006) for a in (-37, -25, -12, 0, 12, 25, 37)], .010, cromo, 'moldura_cola', detalle=0, espejo=False)
    A.lente(K, piel, A.img_toma(), -40, 40, .372, .500, frente=False, nu=10, alto=.008, rug=.5, nombre='difusor', uv=.45)
    _cano(K, [piel.punta(a, .535, False, .003) for a in (-40, -27, -13, 0, 13, 27, 40)], .007, cromo, 'moldura_parag', detalle=0, espejo=False)
    for frente, z in ((True, .462), (False, .752)):
        s = 1 if frente else -1; x = piel.punta(0, z, frente)[0]
        xc = x + .0135*s; C = [[(0, 0), (1, 0), (1, 1), (0, 1)]]
        K.pieza([(xc, -.212*s, z - .072), (xc, .212*s, z - .072), (xc, .212*s, z + .072), (xc, -.212*s, z + .072)], [(0, 1, 2, 3)], K.lamina(A.img_patente(patente), rug=.4), nombre='patente', cartel=C, uvs=[[(u*.42, v*.14) for u, v in C[0]]], uv=2.0, detalle=1)
    _cano(K, [piel.punta(a, .405, False, .012) for a in (-5, 0, 5)], .014, K.luz(0x8c0a10, .1), 'niebla_tras', detalle=0, espejo=False, uv=.6)
    p = piel.punta(-27, .40, False)
    o = K.torno([(.040, -.05), (.048, .028), (.040, .032), (.034, .004), (0, .004)], (p[0] + .002, p[1], .418), cromo, 12, rot=(0, -90, 0), nombre='escape', detalle=1, uv=.6)
    o.data.transform(Matrix.Diagonal((.72, 1.3, 1, 1)))
A.puntas = puntas

def lejano(K, piel, M, patente):
    """nivel lejano dibujado a mano: la misma piel con pocas secciones, y luces y patentes en láminas. Se hornea apartado"""
    D = APARTE2; T = Matrix.Translation(-D); Sy = Matrix.Diagonal((1, -1, 1, 1)); R = A.RARCO
    X = [-L2, -2.14, -1.74, -XR - R*.72, -XR, -XR + R*.72, -XR + R, -.50, -.08, .02, .24, .62, XR - R, XR - R*.72, XR, XR + R*.72, XR + R, 2.10, L2]
    X.insert(3, -XR - R); X.remove(.62)
    IDS = [2, 4, 7, 9, 12, 15]; REP = [3, 4, 7, 10, 13]
    S = [A.seccion(x) for x in X]; N = len(IDS); n = len(X)
    V = [tuple(Vector(A.P(x, *s[i])) + D) for x, s in zip(X, S) for i in IDS]
    caras, zonas = [], []
    for i in range(n - 1):
        for r in range(N - 1):
            a = i*N + r; caras.append((a, a+1, a+N+1, a+N)); zonas.append('zocalo' if r == 0 else _zona(X[i], X[i+1], REP[r]))
    primera_tapa = len(V)
    for i, x, inv in ((n-1, X[-1], False), (0, X[0], True)):
        base = len(V); V += [tuple(Vector(A.P(x, S[i][k][0]*(1 - j), S[i][k][1])) + D) for k in IDS for j in (0, 1)]
        for r in range(N - 1):
            a = base + r*2; q = (a, a+2, a+3, a+1)
            caras.append(q[::-1] if inv else q); zonas.append('zocalo' if r == 0 else 'pintura')
    b = len(V); V += [tuple(Vector(q) + D) for q in ((-2.19, 0, .42), (-2.19, .76, .42), (-2.05, .84, .235), (-2.05, 0, .235))]; caras.append((b, b+1, b+2, b+3)); zonas.append('bajo')   # cierra bajo la cola
    for c in (XR, -XR):
        b = len(V); V += [tuple(Vector(q) + D) for q in ((c - .40, .62, .23), (c - .40, .62, .68), (c + .40, .62, .68), (c + .40, .62, .23))]; caras.append((b, b+1, b+2, b+3)); zonas.append('bajo')
    b = len(V); V += [tuple(Vector(q) + D) for q in ((-2.05, 0, .235), (-2.05, .84, .235), (2.05, .84, .235), (2.05, 0, .235))]; caras.append((b, b+1, b+2, b+3)); zonas.append('bajo')
    mats = {k: desplazado(K, M[k], D) for k in ('pintura', 'vidrio', 'negro', 'zocalo', 'bajo')}
    K.M[mats['vidrio']]['d']['tinte'] = K.M[M['pintura']]['d']['tinte']
    o = _malla(K, 'lejos', mats, V, caras, zonas, primera_tapa, suave=50, uv=.28, detalle=LEJANO)
    K.P[o.name]['cop'] = Lugares([T, Sy @ T])
    def lamina(img, a0, a1, zi, zs, frente, nombre, sale=.02, doble=True, **kw):
        angs = [a0 + (a1 - a0)*t for t in (0, .5, 1)]
        V = [tuple(Vector(piel.punta(a, z(t), frente, sale)) + D) for z in (zi, zs) for a, t in zip(angs, (0, .5, 1))]
        F = [(0, 1, 4, 3), (1, 2, 5, 4)]; uv = [(t, v) for v in (0, 1) for t in (0, .5, 1)]
        if not frente: F = [f[::-1] for f in F]; uv = [(1 - t, v) for t, v in uv]
        C = [[uv[i] for i in f] for f in F]
        o = K.pieza(V, F, K.lamina(img, **kw), nombre=nombre, cartel=C, uvs=[[(u*.5, v*.14) for u, v in c] for c in C], uv=.34, detalle=LEJANO, suave=60)
        K.P[o.name]['cop'] = Lugares([T, Sy @ T] if doble else [T])
    lamina(A.img_faro(), *FARO, True, 'faro_l', rug=.05, luz=.12)
    lamina(img_piloto(), *PILOTO, False, 'piloto_l', sale=.05, rug=.07, luz=.18)
    lamina(A.img_parrilla(), *PARRILLA, True, 'parrilla_l', doble=False, rug=.25, metal=.35)
    for frente, z in ((True, .462), (False, .752)):
        s = 1 if frente else -1; xc = piel.punta(0, z, frente)[0] + .03*s; C = [[(0, 0), (1, 0), (1, 1), (0, 1)]]
        o = K.pieza([tuple(Vector(q) + D) for q in ((xc, -.21*s, z - .07), (xc, .21*s, z - .07), (xc, .21*s, z + .07), (xc, -.21*s, z + .07))], [(0, 1, 2, 3)], K.lamina(A.img_patente(patente), rug=.4), nombre='patente_l', cartel=C, uvs=[[(u*.4, v*.13) for u, v in C[0]]], uv=.45, detalle=LEJANO)
        K.P[o.name]['cop'] = Lugares([T])
A.lejano = lejano

def modelo(K):
    A.auto(K, patente='AE 731 RM')
    K.vista('frente34', (5.3, -3.8, 1.9), (.25, 0, .68), 34)
    K.vista('cola34', (-5.3, -3.5, 2.0), (-.3, 0, .75), 34)
    K.vista('perfil', (0, -10.2, 1.0), (0, 0, .78), 27)
    K.vista('cola', (-6.6, -1.1, 1.5), (-1.9, 0, .9), 24)
