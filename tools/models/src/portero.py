# Portero eléctrico de entrada de edificio: caja de aplicar de chapa pintada antracita con visera para la lluvia,
# frente de acero inoxidable cepillado con cuatro tornillos antivandálicos, cámara con aro cromado y lente abombada,
# parlante perforado, cinco pulsadores metálicos con su tarjetero retroiluminado y lector de llave de proximidad.
# Cuelga de la pared (+Y). La gráfica del frente va en un mapa propio (color + máscaras metal/luz/relieve).
from kit import *
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np

W, H = .160, .300
YP, YF, YC = .025, -.0035, -.0078            # pared, frente de la caja, cara del acero
PW, PZ0, PZ1 = .146, .007, .293             # placa de acero
FILAS = [('1°A', 'GÓMEZ', .160), ('1°B', 'PAZ', .132), ('2°A', 'SOSA', .104), ('2°B', 'RÍOS', .076), ('', 'PORTERÍA', .048)]
XB, ZCAM = .047, .251                       # columna de pulsadores, altura de la cámara
PPM = 5000

def fuente(n): return ImageFont.truetype('/usr/share/fonts/truetype/crosextra/Carlito-Bold.ttf', n)   # angosta: letra más alta en el mismo tarjetero

def graficas(K):
    """color del frente + máscara (R = metal, G = luz, B = altura)"""
    an, al = int(PW * PPM), int((PZ1 - PZ0) * PPM)
    col = Image.new('RGB', (an, al), (216, 214, 209))
    metal = Image.new('L', (an, al), 255); luz = Image.new('L', (an, al), 0); alt = Image.new('L', (an, al), 128)
    C, M, L, A = (ImageDraw.Draw(i) for i in (col, metal, luz, alt))
    def P(x, z): return ((x + PW / 2) * PPM, (PZ1 - z) * PPM)
    def caja(x0, z0, x1, z1): a, b = P(x0, z1), P(x1, z0); return (a[0], a[1], b[0], b[1])
    def disco(x, z, r): return caja(x - r, z - r, x + r, z + r)
    def pintar(forma, box, color=None, m=None, l=None, a=None, **kw):
        for d, v in ((C, color), (M, m), (L, l), (A, a)):
            if v is not None: getattr(d, forma)(box, fill=v, **kw)
    # tornillos antivandálicos en las esquinas
    for x in (-.0635, .0635):
        for z in (.0165, .2835):
            pintar('ellipse', disco(x, z, .0050), (112, 116, 122), a=60)
            pintar('ellipse', disco(x, z, .0036), (214, 217, 220), a=170)
            pintar('ellipse', disco(x, z, .0015), (40, 42, 46), m=0, a=90)
    # asiento de la cámara y dos leds infrarrojos
    pintar('ellipse', disco(0, ZCAM, .0232), (78, 82, 88), a=100)
    pintar('ellipse', disco(0, ZCAM, .0200), (206, 210, 214), a=150)
    pintar('ellipse', disco(0, ZCAM, .0128), (12, 17, 24), m=0, a=170)
    pintar('ellipse', disco(-.0045, ZCAM + .0045, .0028), (110, 135, 165), m=0)
    for x in (-.040, .040):
        pintar('ellipse', disco(x, ZCAM, .0062), (118, 122, 128), a=100)
        pintar('ellipse', disco(x, ZCAM, .0042), (62, 22, 30), m=0, a=140)
    # parlante: perforaciones al tresbolillo dentro de un óvalo, con bajorrelieve
    pintar('rounded_rectangle', caja(-.0570, .1762, .0570, .2278), (222, 225, 229), a=165, radius=.024 * PPM)   # reborde estampado
    pintar('rounded_rectangle', caja(-.055, .178, .055, .226), (150, 155, 162), a=105, radius=.022 * PPM)
    paso = .0088
    for j in range(-2, 3):
        z = .202 + j * paso * .9
        for i in range(-6, 7):
            x = i * paso + (paso / 2 if j % 2 else 0)
            if (max(0, abs(x) - .029) ** 2 + (z - .202) ** 2) > .021 ** 2: continue
            pintar('ellipse', disco(x, z, .00315), (14, 15, 18), m=0, a=20)
    for x, z in ((.0425, .0180), (.0465, .0205), (.0425, .0230)):                           # micrófono
        pintar('ellipse', disco(x, z, .0017), (16, 18, 22), m=0, a=40)
    # tarjeteros retroiluminados y asiento de cada pulsador
    for dep, nom, z in FILAS:
        pintar('rounded_rectangle', caja(-.0645, z - .0122, .0285, z + .0122), (70, 74, 80), m=0, a=170, radius=.0042 * PPM)
        pintar('rounded_rectangle', caja(-.0618, z - .0100, .0258, z + .0100), (255, 243, 210), m=0, l=105, a=105, radius=.0025 * PPM)
        def texto(t, x0, x1, alto, color):
            n = int(alto * PPM * 1.55); f = fuente(n)
            while f.getlength(t) > (x1 - x0) * PPM: n -= 2; f = fuente(n)
            p = P((x0 + x1) / 2, z)
            C.text(p, t, font=f, fill=color, anchor='mm', stroke_width=2, stroke_fill=color)
            L.text(p, t, font=f, fill=0, anchor='mm', stroke_width=2, stroke_fill=0)
        if dep:
            pintar('rectangle', caja(-.0618, z - .0100, -.0340, z + .0100), (24, 56, 108), l=0)      # solapa azul con el piso
            texto(dep, -.0605, -.0350, .0165, (250, 248, 238))
            texto(nom, -.0315, .0245, .0162, (20, 20, 24))
        else: texto(nom, -.057, .021, .0162, (20, 20, 24))
        pintar('ellipse', disco(XB, z, .0124), (62, 66, 72), a=95)
        pintar('ellipse', disco(XB + .0010, z - .0012, .0112), (48, 52, 58))                  # sombra hacia abajo
        pintar('ellipse', disco(XB, z, .0102), (232, 235, 238), a=165)                         # aro pulido
        pintar('ellipse', disco(XB + .0004, z - .0005, .0083), (112, 117, 124), a=130)         # ranura
        pintar('ellipse', disco(XB, z, .0070), (196, 200, 205), a=160)                         # centro satinado
        pintar('ellipse', disco(XB - .0020, z + .0022, .0030), (238, 240, 242))                # reflejo
    # lector de llave de proximidad y led de puerta
    pintar('ellipse', disco(0, .0205, .0118), (120, 124, 130), a=165)
    pintar('ellipse', disco(0, .0205, .0100), (22, 25, 30), m=0, a=175)
    cx, cy = P(-.0035, .0205)
    for r in (.0030, .0056, .0084):
        rr = r * PPM; C.arc((cx - rr, cy - rr, cx + rr, cy + rr), -48, 48, fill=(205, 220, 232), width=7)
    pintar('ellipse', disco(.028, .0205, .0045), (112, 116, 122), a=165)
    pintar('ellipse', disco(.028, .0205, .0030), (60, 235, 110), m=0, l=200)
    # ícono de llave grabado
    pintar('ellipse', disco(-.033, .0205, .0050), (50, 54, 60), m=0, a=100)
    pintar('ellipse', disco(-.033, .0205, .0022), (196, 199, 202), m=255)
    pintar('rectangle', caja(-.0285, .0190, -.0170, .0220), (50, 54, 60), m=0, a=100)
    pintar('rectangle', caja(-.0210, .0150, -.0180, .0195), (50, 54, 60), m=0, a=100)

    deg = np.clip((np.linspace(PZ1, PZ0, al) - (PZ1 - .032)) / .032, 0, 1) ** 1.6 * .40   # sombra de la visera
    col = Image.fromarray((np.asarray(col, 'f4') * (1 - deg[:, None, None])).astype('u1'), 'RGB')
    alt = alt.filter(ImageFilter.GaussianBlur(.0005 * PPM))
    rc = os.path.join(K.out, 'frente_color.png'); col.save(rc)
    rm = os.path.join(K.out, 'frente_masc.png'); Image.merge('RGB', (metal, luz, alt)).save(rm)
    ic = bpy.data.images.load(rc); im = bpy.data.images.load(rm); im.colorspace_settings.name = 'Non-Color'
    return ic, im

def modelo(K):
    ic, im = graficas(K)
    K.ao = .004      # solo sombra de contacto: con más alcance los pulsadores dejan discos negros en los niveles lejanos
    def sin_tapas(o):
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if len(f.verts) > 4], context='FACES_ONLY'); bm.to_mesh(o.data); bm.free(); return o
    def frente(N):
        uv = N.uv(); c = N.imagen(ic, uv, 'EXTEND')[0]; m = N.xyz(N.imagen(im, uv, 'EXTEND')[0])
        cep = N.ruido(1, 3, .6, 0, N.coord((3, 160, 160))); man = N.ruido(14, 3, .6)
        col = N.mezcla(N.mat('MULTIPLY', m[0], N.rango(cep, .3, .7, 0, .22)), c, lin(0x6f747a))
        col = N.mezcla(N.mat('MULTIPLY', m[0], N.rango(man, .35, .72, 0, .12)), col, lin(0x5a5f66))
        return dict(color=col, metal=m[0], luz=m[1], rug=N.mat('ADD', N.rango(man, .3, .7, .30, .40), N.rango(cep, .3, .7, 0, .08)), relieve=m[2], prof=.0022)
    acero = K.material('frente', frente)
    caja = K.pintura(0x3b3f45, brillo=.38, desgaste=.8, grano=.7)
    cromo = K.metal('acero', c=0xd6d9dd, brillo=.24)
    lente = K.vidrio_opaco(0x0b1118)

    def aro(w, z0, z1, r, y, n=3): return [(x, y, z) for x, z in rrect(w, z1 - z0, r, n, 0, (z0 + z1) / 2)]
    def piel(aros, y_uv=False):
        """bandas entre aros cerrados, con UV en metros (una isla por tramo recto/esquina agrupados en cuatro)"""
        V = [p for a in aros for p in a]; s = len(aros[0]); F, U = [], []
        ac = [0]
        for i in range(s): ac.append(ac[-1] + (Vector(aros[0][(i + 1) % s]) - Vector(aros[0][i])).length)
        v = [0]
        for a, b in zip(aros, aros[1:]): v.append(v[-1] + (Vector(b[0]) - Vector(a[0])).length)
        for j in range(len(aros) - 1):
            for i in range(s):
                t = (i + 1) % s; F.append((j * s + i, j * s + t, (j + 1) * s + t, (j + 1) * s + i))
                g = ((i + s // 8) % s) // (s // 4); off = g * .06
                U.append([(v[j] + off, ac[i]), (v[j] + off, ac[i + 1]), (v[j + 1] + off, ac[i + 1]), (v[j + 1] + off, ac[i])])
        return V, F, U

    # pulsador de acero torneado: aro pulido, ranura y centro satinado levemente hundido (todo horneado)
    def boton(N):
        o = N.xyz(N.pos()); dx = N.mat('SUBTRACT', o[0], XB); dz = N.mat('SUBTRACT', o[2], FILAS[0][2])
        d = N.mat('SQRT', N.mat('ADD', N.mat('MULTIPLY', dx, dx), N.mat('MULTIPLY', dz, dz)))
        t = N.rango(d, 0, .0101)                                    # 0 = centro, 1 = borde
        col = N.rampa(t, [(0, lin(0xc3c7cc)), (.56, lin(0xd9dce0)), (.63, lin(0x3a3e44)), (.71, lin(0x50545a)), (.77, lin(0xeef0f2)), (1, lin(0xb4b8bd))])
        alt = N.rampa(t, [(0, .35), (.56, .55), (.66, .0), (.76, .85), (1, .6)])
        rug = N.rampa(t, [(0, .36), (.6, .36), (.76, .18), (1, .2)])
        return dict(color=col, metal=1, rug=rug, relieve=alt, prof=.0016)
    pulsa = K.material('pulsador', boton)

    # ---------- caja de aplicar: costados, canto redondeado y marco delantero (sin fondo ni centro tapados) ----------
    V, F, U = piel([aro(W, 0, H, .016, YP), aro(W, 0, H, .016, YF + .0035), aro(W - .0056, .0028, H - .0028, .0135, YF), aro(PW, PZ0, PZ1, .011, YF)])      # el último aro es el borde de la placa: se sueldan
    # el fondo (contra la pared, no se ve) va en la misma pieza: así ningún nivel queda abierto y la sombra es maciza
    fondo = tuple(range(16))[::-1]; F.append(fondo); U.append([(V[i][0] * .15 + 1, V[i][2] * .15) for i in fondo])
    K.pieza(V, F, caja, uvs=U, nombre='caja', suave=50, uv=.34)

    # ---------- placa de acero: cara con la gráfica + chaflán ----------
    a0 = aro(PW, PZ0, PZ1, .011, YF); a2 = aro(PW - .003, PZ0 + .0015, PZ1 - .0015, .0095, YC)
    V, F, U = piel([a0, a2]); n = len(a0)
    def uvc(p): return ((p[0] + PW / 2) / PW, (p[2] - PZ0) / (PZ1 - PZ0))
    C = [[uvc(V[i]) for i in f] for f in F]
    cara = tuple(range(n, 2 * n)); F.append(cara); C.append([uvc(V[i]) for i in cara])
    U.append([(V[i][0] * 1.7 + .5, V[i][2]) for i in cara])   # más resolución horizontal para los nombres
    U[:-1] = [[(u * .25 + 1, w * .25) for u, w in q] for q in U[:-1]]
    K.pieza(V, F, acero, uvs=U, cartel=C, nombre='placa', suave=50)

    # ---------- visera: ala curva que sigue el borde superior y se afina hacia los costados ----------
    cont = [(x, z) for x, z in rrect(W, H, .016, 3, 0, H / 2) if z > H / 2]     # sup-der y sup-izq
    cont = [(W / 2, .228), (W / 2, .244), (W / 2, .258)] + cont + [(-W / 2, .258), (-W / 2, .244), (-W / 2, .228)]
    sal = {.228: .0005, .244: .0085, .258: .013}
    aros = []
    for x, z in cont:
        d = sal.get(round(z, 3)) or (.0165 + .005 * min(1, max(0, (z - (H - .016)) / .016)))
        cz = min(z, H - .016); cx = max(-(W / 2 - .016), min(W / 2 - .016, x))
        v = Vector((x - cx, 0, z - cz)); v = v.normalized() if v.length > 1e-6 else Vector((1 if x > 0 else -1, 0, 0))
        o = Vector((x, 0, z)); i = o - v * .0042; yf = YF - d
        aros.append([(o.x, YF + .0035, o.z), ((o - v * .0004).x, yf, (o - v * .0004).z), (i.x, yf + .0004, i.z), (i.x, YF, i.z)])
    K.loft(aros, caja, cerrado=False, tapas=False, nombre='visera', suave=50, uv=.4)

    # ---------- cámara: aro cromado y lente abombada ----------
    sin_tapas(K.torno([(.0204, 0), (.0172, .0056), (.0122, .0030)], (0, YC, ZCAM), cromo, seg=12, rot=(90, 0, 0), nombre='aro', detalle=1, uv=.8))
    sin_tapas(K.torno([(.0122, .0030), (.0082, .0074), (0, .0090)], (0, YC, ZCAM), lente, seg=12, rot=(90, 0, 0), nombre='lente', detalle=1, uv=.5))

    # ---------- pulsadores (comparten textura; de lejos quedan dibujados en la placa) ----------
    b = sin_tapas(K.torno([(.0101, 0), (.0089, .0050), (0, .0066)], (XB, YC, FILAS[0][2]), pulsa, seg=14, rot=(90, 0, 0), nombre='pulsador', detalle=0, uv=.7, suave=55))
    K.copias(b, [(0, 0, z - FILAS[0][2]) for _, _, z in FILAS[1:]])

    K.vista('frente', (0, -.62, .15), (0, 0, .15), 32)
    K.vista('visera', (.24, -.13, .31), (0, 0, .255), 34)
    K.vista('botones', (.14, -.30, .14), (0, 0, .10), 34)
    K.vista('arriba', (-.22, -.30, .40), (0, 0, .245), 34)
