# Banquito de jardín de infantes: asiento redondo tapizado (zona de tinte) con vivo cosido, tapa inferior negra,
# plancha triangular de madera atornillada abajo y tres patas de madera torneadas abiertas con regatón de goma.
from kit import *

ZB, ZT = .2525, .302          # base del asiento / cúspide de la cúpula
R_AS = .149                   # radio máximo del asiento (Ø 0,298 m)
ZV = .2890                    # altura del vivo (costura del hombro)
SEG = 20
RIM = [(.1385, ZB), (.1485, .2605), (R_AS, .2745), (.1455, .2895)]            # canto: desde la base hasta el hombro
TOPE = [(.1455, .2895), (.1170, .2985), (.0600, .3012), (0, ZT)]               # cúpula: del hombro al centro
R1, R2, ZTOP = .078, .1285, .2455   # radio de las patas arriba (en la plancha) y en el piso
ANG = [270, 30, 150]              # una pata al frente (-Y)
RP, RFIN = .0148, .0125          # radio de la pata arriba y en el regatón
ZR = .026                         # altura donde empieza el regatón

def eje(a, z):
    """punto sobre el eje de una pata (ángulo a en radianes) a la altura z"""
    r = R1 + (R2 - R1) * (ZTOP - z) / ZTOP; return Vector((r * cos(a), r * sin(a), z))

def quitar_tapa(o, arriba=True):
    """borra la tapa de arriba (o abajo) de una pieza: queda tapada contra otra"""
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    z = [f.calc_center_median().z for f in bm.faces]; ref = max(z) if arriba else min(z)
    mal = [f for f in bm.faces if abs(f.calc_center_median().z - ref) < 1e-5 and abs(f.normal.z) > .99]
    bmesh.ops.delete(bm, geom=mal, context='FACES'); bm.to_mesh(o.data); bm.free()

def revolver(K, perfil, mat, plano, **kw):
    """pieza de revolución con UV propia: plano=True -> proyección vista desde arriba (tapas), False -> tira desarrollada (canto)"""
    V, F, U = [], [], []; ids = []; L = [0]
    for p, q in zip(perfil, perfil[1:]): L.append(L[-1] + hypot(q[0] - p[0], q[1] - p[1]))
    for rr, z in perfil:
        if rr < 1e-5: ids.append([len(V)] * (SEG + 1)); V.append((0, 0, z)); continue
        ids.append([len(V) + (i % SEG) for i in range(SEG + 1)]); V += [(rr * cos(2 * pi * i / SEG), rr * sin(2 * pi * i / SEG), z) for i in range(SEG)]
    for q in range(len(perfil) - 1):
        for i in range(SEG):
            c = [ids[q][i], ids[q][i + 1], ids[q + 1][i + 1], ids[q + 1][i]]; t = [(i, q), (i + 1, q), (i + 1, q + 1), (i, q + 1)]; cara, u = [], []
            for vv, (ii, qq) in zip(c, t):
                if vv in cara: continue
                cara.append(vv)
                if plano: u.append((V[vv][0] + .2, V[vv][1] + .2))
                else: u.append((2 * pi * ii / SEG * R_AS, L[qq]))
            if len(cara) > 2: F.append(cara); U.append(u)
    return K.pieza(V, F, mat, uvs=U, **kw)

def modelo(K):
    madera = K.madera(0xc9a06a, eje='Z', veta=1, brillo=.5)
    madera_pl = K.madera(0xb98d56, eje='X', veta=.8, brillo=.5)
    goma = K.goma(0x2a2b2e)
    metal = K.metal('galvanizado')

    # ---------- tapizado: trama, vivo con dos pespuntes, botón central hundido y tapa inferior negra ----------
    def tapiz(N):
        a = lin(0xededeb); v = N.coord(); o = N.xyz(); x, y, z = o[0], o[1], o[2]
        r = N.mat('SQRT', N.mat('ADD', N.mat('MULTIPLY', x, x), N.mat('MULTIPLY', y, y)))
        w1 = N.onda(22, 'X', .6, 1, v); w2 = N.onda(22, 'Z', .6, 1, v); w3 = N.onda(22, 'Y', .6, 1, v); w = N.mat('MULTIPLY', N.mat('ADD', N.mat('ADD', w1, w2), w3), .333)
        m = N.ruido(5, 4, .6); ar = N.ruido(9, 3, .5, 1.2)
        col = N.mezcla(N.rango(w, .25, .75, .30, 0), a, mezcla(a, (0, 0, 0), .55)); col = N.mezcla(N.rango(m, .35, .7, 0, .16), col, mezcla(a, (1, 1, 1), .25))
        sd = N.mat('ABSOLUTE', N.mat('SUBTRACT', z, ZV))
        cord = N.rango(sd, 0, .0034, 1, 0)
        ang = N.mat('ARCTAN2', y, x); dash = N.mat('GREATER_THAN', N.mat('SINE', N.mat('MULTIPLY', ang, 78)), -.15)
        linea = N.mat('MULTIPLY', N.rango(N.mat('ABSOLUTE', N.mat('SUBTRACT', sd, .0048)), .00025, .0009, 1, 0), dash)
        linea = N.mat('MULTIPLY', linea, N.rango(r, .1, .13, 0, 1))  # solo en el hombro, no arriba
        col = N.mezcla(N.mat('MULTIPLY', linea, .5), col, mezcla(a, (0, 0, 0), .55))
        col = N.mezcla(N.mat('MULTIPLY', cord, .18), col, mezcla(a, (0, 0, 0), .55))
        btn = N.mat('MULTIPLY', N.rango(r, .0035, .009, 1, 0), N.mat('GREATER_THAN', z, .296))
        col = N.mezcla(N.mat('MULTIPLY', btn, .6), col, mezcla(a, (0, 0, 0), .5))
        tapa = N.rango(z, ZB + .0006, ZB + .0016, 1, 0)
        col = N.mezcla(tapa, col, lin(0x232528))
        h = N.mat('ADD', N.mat('MULTIPLY', w, .25), N.mat('MULTIPLY', ar, .55))
        h = N.mat('ADD', h, N.mat('MULTIPLY', cord, 1.1)); h = N.mat('SUBTRACT', h, N.mat('MULTIPLY', linea, .9)); h = N.mat('SUBTRACT', h, N.mat('MULTIPLY', btn, 1.6))
        return dict(color=col, rug=N.rango(tapa, 0, 1, .9, .55), tinte=1, relieve=h, prof=.0022)
    tela = K.material('tapiz_banquito', tapiz)
    revolver(K, RIM, tela, False, nombre='canto', suave=80, uv=1.0)
    revolver(K, TOPE, tela, True, nombre='cupula', suave=80, uv=1.0)
    revolver(K, [(0, ZB), (.1385, ZB)], tela, True, nombre='tapa', suave=80, uv=.5)

    # ---------- plancha triangular de madera bajo el asiento (hull de tres círculos) ----------
    RC = .031; pts = []
    for ang in ANG:
        a = radians(ang)
        for t in (-1, 0, 1):
            b = a + t * radians(60); pts.append((R1 * cos(a) + RC * cos(b), R1 * sin(a) + RC * sin(b)))
    # orden antihorario: ANG 270,30,150 -> ordenar por ángulo
    cx = sum(p[0] for p in pts) / len(pts); cy = sum(p[1] for p in pts) / len(pts); pts.sort(key=lambda p: atan2(p[1] - cy, p[0] - cx))
    PLZ0, PLZ1 = ZB - .013, ZB
    pl = K.extruir(pts, PLZ1 - PLZ0, (0, 0, PLZ0), madera_pl, r=0, nombre='plancha', uv=.9, detalle=1)
    quitar_tapa(pl, arriba=True)
    # tornillos: relieve horneado (0 triángulos) bajo la plancha
    tor = []
    for ang in ANG:
        b = radians(ang + 60); tor.append(K.cil(.0058, .002, (.047 * cos(b), .047 * sin(b), PLZ0 - .0018), metal, b=.0006, seg=10, nombre='tornillo', detalle=0, uv=.4))
    K.solo_relieve(*tor)

    # ---------- patas: caño de madera cónico, abiertas, con regatón de goma de base plana ----------
    ang = ANG[0]; a = radians(ang)
    top = eje(a, ZTOP); mid = eje(a, ZR)
    pata = K.cano([tuple(top), tuple(mid)], RP, madera, seg=8, r2=RFIN, tapas=False, nombre='pata', uv=.6)
    ex = Vector((-sin(a), cos(a), 0)); d = (mid - top).normalized(); ey = d.cross(ex).normalized(); ex = ey.cross(d).normalized()
    aros = []
    for z, rr, plano in ((0, .0112, True), (.0045, .0128, False), (ZR, .0127, False)):
        cen = eje(a, z)
        aros.append([cen + (Vector((cos(t), sin(t), 0)) if plano else ex * cos(t) + ey * sin(t)) * rr for t in (2 * pi * i / 8 for i in range(8))])
    rg = K.loft(aros, goma, nombre='regaton', uv=.45, suave=50, detalle=1)
    quitar_tapa(rg, arriba=True)
    K.copias(pata, [((0, 0, 0), 120), ((0, 0, 0), 240)]); K.copias(rg, [((0, 0, 0), 120), ((0, 0, 0), 240)])

    K.vista('perfil', (.75, -.35, .16), (0, 0, .15), 34)
    K.vista('costura', (.0, -.42, .42), (0, -.05, .28), 32)
    K.vista('abajo', (.38, -.5, -.05), (0, 0, .22), 42)
    K.vista('encima', (.1, -.4, .75), (0, 0, .25), 30)
