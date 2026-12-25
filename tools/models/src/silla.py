# Silla de casco plástico con patas de caño. MODELO DE REFERENCIA del taller: marca el nivel de terminación.
from kit import *

def modelo(K):
    casco = K.plastico(0xf2f2f0, brillo=.38, tinte=1, textura=.7)
    cano = K.pintura(0x2a2c30, brillo=.36, desgaste=.7)
    goma = K.goma()
    acero = K.metal('acero')
    # --- casco: una sola piel que nace en el borde delantero, forma el asiento y sube como respaldo
    linea = suave([(-.196, .418), (-.182, .446), (-.13, .456), (-.03, .444), (.06, .440), (.118, .462), (.146, .53), (.163, .64), (.180, .76), (.194, .878)], 6)
    largo = [0]
    for a, b in zip(linea, linea[1:]): largo.append(largo[-1] + hypot(b[0] - a[0], b[1] - a[1]))
    def en(v):
        s = v * largo[-1]; i = max(0, min(len(linea) - 2, next((k for k, q in enumerate(largo) if q >= s), 1) - 1)); t = (s - largo[i]) / (largo[i + 1] - largo[i]); return [linea[i][q] * (1 - t) + linea[i + 1][q] * t for q in (0, 1)]
    ancho = suave([(0, .188), (.2, .197), (.42, .190), (.56, .172), (.75, .180), (1, .178)], 8)
    def medio(v):
        w = next((a[1] + (b[1] - a[1]) * (v - a[0]) / (b[0] - a[0]) for a, b in zip(ancho, ancho[1:]) if a[0] <= v <= b[0] + 1e-9), .178)
        for d, r in ((v, .052), (1 - v, .085)): # esquinas redondeadas adelante y arriba
            if d < r: w -= .058 * (1 - sqrt(max(0, 1 - ((r - d) / r) ** 2)))
        return w
    # filas más juntas en las puntas (esquinas redondas) y en el quiebre asiento-respaldo
    FILAS = [0, .002, .007, .015, .026, .038, .052, .08, .13, .2, .28, .35, .41, .45, .49, .53, .58, .65, .73, .8, .86, .915, .935, .953, .969, .982, .992, .998, 1]
    def f(u, v):
        v = FILAS[round(v * (len(FILAS) - 1))]; y, z = en(v); q = 2 * u - 1; q = sin(q * pi / 2) * .35 + q * .65; asiento = max(0, min(1, (.60 - v) / .16)); resp = 1 - asiento
        return (q * medio(v), y - .034 * resp * q * q, z + .016 * asiento * q * q * (1 if v > .06 else v / .06))
    c = K.superficie(f, 12, len(FILAS) - 1, casco, e=.0065, nombre='casco', suave=50)
    ranura = K.extruir([(x, z) for x, z in rrect(.105, .024, .0118, 5, 0, .806)], .2, (0, .08, 0), casco, eje='Y', r=0)
    K.cortar(c, ranura); K.biselar(c, .0022, 1, 50)
    # --- estructura: dos caballetes de caño doblado unidos por travesaños
    r = .0105
    lado = K.cano(curvar([(.186, -.187, .012), (.152, -.128, .424), (.152, .098, .421), (.184, .187, .012)], .045, 5), r, cano, seg=9, nombre='caballete'); K.espejo(lado)
    for y in (-.085, .062): K.cano([(-.15, y, .4245), (.15, y, .4245)], .0085, cano, seg=8, nombre='travesano', detalle=1)
    # --- regatones de goma y tornillos de fijación
    for x, y in ((.1865, -.1875), (.1845, .1875)): p = K.torno([(0, 0), (.0118, 0), (.0135, .003), (.0135, .02), (.0112, .0235)], (x, y, 0), goma, 10, nombre='regaton', detalle=1, uv=.6); K.espejo(p)
    for y in (-.085, .062): z = min(((abs(a[0] - y), a[1]) for a in linea if a[1] < .47))[1]; t = K.torno([(.0085, 0), (.0078, .0022), (.0035, .0034), (0, .0035)], (.10, y, z + .0065), acero, 10, nombre='tornillo', detalle=0, uv=.8); K.espejo(t)
    K.vista('jugador', (.9, -1.5, 1.7), (0, 0, .45), 40)
