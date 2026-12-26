# Cama de hospital articulada (centro de salud). Cabecera en +Y, frente (piecera) en -Y.
# Chasis de acero con 4 ruedas de 150 mm (una con pedal de freno), dos columnas telescópicas, somier plástico gris,
# cabecera y piecera plásticas alabeadas con asa, barandas tubulares (cabeza y pie), colchón con sábana, manta, almohada y control colgante.
from kit import *
from PIL import Image, ImageDraw, ImageFont

HW = 1.095          # medio ancho de cabecera/piecera
TEAL = 0x1f8aa8
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

def tablero(K, mat, y0, signo, zb, zt, R, rb, bow, ancho=HW, nu=7, nv=2):
    """tablero plástico alabeado (curvo en planta) con esquinas redondeadas; signo=+1 cabecera (abulta hacia +Y)"""
    def ztop(x):
        d = abs(x) - (ancho - R)
        return zt - R + sqrt(max(0, R * R - d * d)) if d > 0 else zt
    def zbot(x):
        d = abs(x) - (ancho - rb)
        return zb + rb - sqrt(max(0, rb * rb - d * d)) if d > 0 else zb
    def f(u, v):
        x = -ancho * cos(pi * u); a, b = zbot(x), ztop(x)
        return (x, y0 + signo * bow * (1 - (x / ancho) ** 2), a + (b - a) * v)
    o = K.superficie(f, nu, nv, mat, e=.05, nombre='tablero', suave=60, uv=1.5)
    K.biselar(o, .011, 1)
    return o

def plas_panel(K, nombre, zc, hx, hz):
    """plástico de los tableros con panel central rehundido (surco biselado) y grano fino"""
    def f(N):
        a = lin(TEAL); o = N.xyz(N.pos()); ax = N.mat('ABSOLUTE', o[0]); az = N.mat('ABSOLUTE', N.mat('SUBTRACT', o[2], zc))
        d = N.mat('MAXIMUM', N.mat('DIVIDE', ax, hx), N.mat('DIVIDE', az, hz))
        surco = N.mat('MULTIPLY', N.rango(d, .935, .95, 0, 1), N.rango(d, .975, .99, 1, 0)); dentro = N.rango(d, .95, .965, 1, 0)
        r = N.ruido(9, 3, .55); g = N.ruido(230, 1, .5)
        col = N.mezcla(N.rango(r, .35, .7, 0, .1), a, mezcla(a, (0, 0, 0), .45))
        col = N.mezcla(N.mat('MULTIPLY', dentro, .5), col, mezcla(a, (1, 1, 1), .16))
        col = N.mezcla(N.mat('MULTIPLY', surco, .75), col, mezcla(a, (0, 0, 0), .6))
        col = N.mezcla(N.mat('MULTIPLY', N.borde(.003), .28), col, mezcla(a, (1, 1, 1), .4))
        return dict(color=col, rug=N.rango(r, .3, .7, .34, .46), relieve=N.mat('SUBTRACT', N.mat('MULTIPLY', g, .1), N.mat('MULTIPLY', surco, 1.2)), prof=.0012)
    return K.material(nombre, f)

def modelo(K):
    _c = K.caja; K.caja = lambda *a, **k: _c(*a, **{'n': 1, **k})
    plas = K.plastico(TEAL, brillo=.38)
    gris = K.plastico(0xb9bec2, brillo=.45, textura=.6)
    gris_o = K.plastico(0x3a3f44, brillo=.5)
    acero = K.pintura(0x7d8388, brillo=.38, desgaste=.6)
    crom = K.metal('aluminio')
    vinilo = K.plastico(0x587f90, brillo=.35)
    sabana = K.tela(0xf3f2ed, trama=420, arrugas=.5)
    manta = K.tela(0x7ba399, trama=260, arrugas=1.6)
    funda = K.tela(0xc9dbe5, trama=420, arrugas=.8)
    goma = K.goma(0x1d1e20)

    # ---------- cabecera y piecera ----------
    p_cab = plas_panel(K, 'panel_cab', .86, .90, .36); p_pie = plas_panel(K, 'panel_pie', .78, .90, .20)
    cab = tablero(K, p_cab, 1.46, +1, .40, 1.50, .13, .035, .026)
    asa = K.extruir(rrect(.62, .075, .036, 2), .3, (0, 1.30, 1.31), plas, eje='Y', r=0, nombre='corte')
    K.cortar(cab, asa)
    pie = tablero(K, p_pie, -1.46, -1, .46, 1.14, .10, .035, .026)
    asa2 = K.extruir(rrect(.55, .07, .034, 2), .3, (0, -1.65, 1.02), plas, eje='Y', r=0, nombre='corte')
    K.cortar(pie, asa2)
    # soportes que unen cada tablero al somier
    for y, s in ((1.425, 1), (-1.425, -1)):
        for x in (-.55, .55):
            K.caja((.14, .09, .13), (x, y - s * .012, .64), acero, r=0, nombre='soporte', detalle=0, uv=.3)

    # ---------- chasis ----------
    for x in (-.6, .6): K.caja((.07, 2.3, .075), (x, 0, .235), acero, r=.01, n=1, nombre='larguero', detalle=1, uv=.35)
    for y in (-1.15, 1.15): K.caja((1.62, .07, .075), (0, y, .235), acero, r=.01, n=1, nombre='travesano', detalle=1, uv=.35)
    # columnas telescópicas (fuelle plástico)
    perfil = [(.062, .27), (.066, .275)]
    for i in range(1):
        z = .31 + i * .18; perfil += [(.066, z), (.074, z + .09), (.062, z + .23)]
    perfil += [(.066, .62), (.062, .665), (.0, .665)]
    perfil = [(r, z) for r, z in perfil if z <= .67]
    col = K.torno(perfil, (0, .75, 0), gris_o, seg=6, nombre='columna', suave=40, detalle=1, uv=.3)
    K.copias(col, [((0, -1.5, 0), 0)])
    K.caja((.14, 1.9, .07), (0, 0, .665), acero, r=0, nombre='viga', detalle=1, uv=.3)
    K.caja((.9, .18, .05), (0, .75, .275), acero, r=0, nombre='base_col', detalle=0, uv=.3)
    K.caja((.9, .18, .05), (0, -.75, .275), acero, r=0, nombre='base_col2', detalle=0, uv=.3)

    # ---------- ruedas ----------
    K.parte('base')
    rueda = K.cil(.075, .036, (-.72, -1.15 + 0, .075 - 0), goma, eje='X', seg=16, b=.012, n=1, nombre='rueda', uv=.6, detalle=1)
    rueda.location.x = -.72 - .018
    placa = K.caja((.008, .06, .13), (-.72 + .026, -1.15, .135), acero, r=0, nombre='horquilla', detalle=0, uv=.5)
    pedal = K.caja((.05, .018, .012), (-.72 + .045, -1.15 + .045, .185), plas, r=0, nombre='freno', detalle=0, uv=.4)
    for o in (rueda, placa):
        K.copias(o, [((1.44, 0, 0), 0), ((0, 2.3, 0), 0), ((1.44, 2.3, 0), 0)])
    K.copias(pedal, [((1.44, 0, 0), 0)])

    # ---------- somier ----------
    K.caja((1.86, 2.8, .06), (0, 0, .73), gris, r=.012, nombre='somier', uv=.7)
    # líneas de articulación (relieve)
    for y in (.45, -.35, -.95):
        K.solo_relieve(K.caja((1.8, .012, .004), (0, y, .762), gris_o, r=0, nombre='junta', detalle=0))

    # ---------- colchón, sábana ----------
    K.caja((1.84, 2.64, .12), (0, 0, .84), sabana, r=.03, n=1, nombre='sabana', uv=.8)
    # manta con caída: pliegues reales (ondas a lo largo y festón en el borde que cuelga)
    def perfil_manta():
        P = [(.985, .800), (.985, .84)]
        P += [(.92 + .065 * cos(a), .865 + .065 * sin(a)) for a in (0, pi / 8, pi / 4, 3 * pi / 8)]
        P += [(.04, .931)]
        return P + [(-x, z) for x, z in P[::-1]]
    PM = perfil_manta(); LM = [0]
    for i in range(1, len(PM)): LM.append(LM[-1] + hypot(PM[i][0] - PM[i - 1][0], PM[i][1] - PM[i - 1][1]))
    def fmanta(u, v):
        t = (1 - u) * LM[-1]; i = max(1, next(j for j in range(1, len(LM)) if LM[j] >= t - 1e-9)); a = (t - LM[i - 1]) / max(1e-9, LM[i] - LM[i - 1])
        x = PM[i - 1][0] + (PM[i][0] - PM[i - 1][0]) * a; z = PM[i - 1][1] + (PM[i][1] - PM[i - 1][1]) * a
        if v == 0: return (0, -1.353, .866)
        y = -1.35 + 1.65 * (v * 6 - 1) / 5; baja = max(0, .86 - z) / .06
        z += .012 * sin(2 * pi * (y + .25) / .8) * (1 - baja) - baja * .016 * (1 + sin(2 * pi * y / .6 + 1.3 * (1 if x > 0 else -1)))
        x += (1 if x > 0 else -1) * baja * .012 * sin(2 * pi * y / .6 + 1.3)
        return (x, y, z)
    K.superficie(fmanta, 8, 6, manta, e=.014, nombre='manta', suave=60, uv=1.0)
    # sábana doblada sobre la manta
    K.caja((1.88, .10, .035), (0, .30, .945), sabana, r=.015, n=1, nombre='doblez', detalle=1, uv=.8)
    # almohada
    K.caja((.64, .46, .09), (0, 1.0, .945), funda, r=.045, n=2, nombre='almohada', rot=(0, 0, 0))

    # ---------- barandas ----------
    def baranda(y0):
        r = .016
        puntos = curvar([(1.0, y0, .74), (1.0, y0, 1.24), (1.0, y0 + 1.0, 1.24), (1.0, y0 + 1.0, .74)], .09, 2)
        K.cano(puntos, r, crom, seg=5, nombre='baranda')
        K.cano([(1.0, y0, 1.08), (1.0, y0 + 1.0, 1.08)], r, crom, seg=6, nombre='barra_med', detalle=1)
        K.cano([(1.0, y0 + .5, 1.24), (1.0, y0 + .5, .93)], r * .9, crom, seg=6, nombre='montante', detalle=0)
        K.caja((.08, .10, .05), (.975, y0, .715), acero, r=0, nombre='bisagra', detalle=0)
        K.cil(.02, .12, (1.0, y0 + .5, 1.17), plas, eje='Y', nombre='agarre', detalle=0, seg=5, b=0)
    # se arma una sola vez por cada baranda de un lado y se refleja
    n0 = len(K.P)
    baranda(.05); baranda(-1.05)
    for nom in list(K.P)[n0:]: K.espejo(K.P[nom]['o'], 'X', tambien_copias=False)

    # ---------- control colgante ----------
    img = Image.new('RGB', (128, 256), (226, 228, 230)); d = ImageDraw.Draw(img)
    for k_, (yy, txt) in enumerate(((50, 'CAB'), (118, 'PIE'), (186, 'ALT'))):
        d.rounded_rectangle((14, yy - 26, 114, yy + 26), 12, fill=(31, 138, 168) if k_ < 2 else (60, 80, 90))
        d.polygon([(64, yy - 14), (44, yy + 8), (84, yy + 8)] if k_ != 1 else [(64, yy + 14), (44, yy - 8), (84, yy - 8)], fill=(255, 255, 255))
    d.text((64, 244), 'LLAMADA', fill=(40, 45, 50), anchor='mm', font=ImageFont.truetype(FB, 14))
    K.caja((.056, .03, .14), (1.045, .48, 1.045), plas, r=0, nombre='control', detalle=0)
    K.cartel(img, .048, .12, (1.045, .48 - .0155, 1.045), nombre='ctrl_frente', detalle=0, rug=.4, uv=9)
    K.cano(curvar([(1.0, .5, 1.24), (1.03, .49, 1.19), (1.045, .48, 1.12)], .03, 2), .004, goma, seg=3, nombre='cable', detalle=0, tapas=False)

    # ---------- cartel de identificación en la piecera ----------
    tj = Image.new('RGB', (256, 100), (246, 246, 242)); d = ImageDraw.Draw(tj)
    d.rectangle((0, 0, 255, 99), outline=(31, 138, 168), width=8)
    d.text((128, 50), 'CAMA 12', fill=(20, 90, 120), anchor='mm', font=ImageFont.truetype(FB, 42))
    K.cartel(tj, .36, .14, (0, -1.46 - .026 - .025 - .001, .80), nombre='tarjeta', detalle=1, rug=.5, uv=9)

    K.vista('cabecera', (1.8, 2.3, 1.7), (0, 1.0, .85), 38)
    K.vista('pie', (-1.5, -2.6, 1.5), (0, -1.1, .8), 38)
    K.vista('ruedas', (1.4, -1.9, .5), (.4, -1.1, .12), 36)
    K.vista('control', (1.9, -.3, 1.4), (1.04, .48, 1.05), 28)
