# Tanque de agua de azotea: tanque tricapa de polietileno con nervaduras sobre losa de hormigón, perfiles y dos murets,
# con subida y bajada de caño verde de termofusión y llave de paso.
from kit import *
import bmesh
from PIL import Image, ImageDraw, ImageFont

R = .655                     # radio del cuerpo
NERV = (.80, 1.14, 1.47)     # alturas de las nervaduras

SEG = 20                     # segmentos de la vuelta
GIRO = 9                     # medio segmento: deja un paño centrado al frente para la etiqueta
ZE0, ZE1 = .857, 1.083       # etiqueta entre las dos primeras nervaduras

def etiqueta():
    # diseño grande y simple: tiene que leerse a 61 px/m x uv 3,4
    W, H = 768, 284; im = Image.new('RGB', (W, H), (247, 246, 240)); d = ImageDraw.Draw(im); F = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
    d.rectangle((0, 0, W, 172), fill=(22, 78, 148))
    d.text((W / 2, 90), 'AQUASUR', font=ImageFont.truetype(F, 122), fill=(255, 255, 255), anchor='mm')
    d.rectangle((0, 172, W, 188), fill=(92, 180, 225))
    d.text((W / 2, 238), '1100 LITROS', font=ImageFont.truetype(F, 84), fill=(18, 48, 96), anchor='mm')
    return im

def quitar(o, fn):
    """borra las caras que nunca se ven (fn(centro, normal) en coordenadas de la pieza)"""
    bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update()
    sobra = [f for f in bm.faces if (len(f.verts) > 4 if fn is None else fn(f.calc_center_median(), f.normal))]
    bmesh.ops.delete(bm, geom=sobra, context='FACES'); bm.to_mesh(o.data); bm.free(); return o

def modelo(K):
    K.fuerza_ao = .45; K.ao = .25   # sombra propia suave: bajo las nervaduras queda la raya que se ve de lejos
    # ---------- materiales ----------
    rotulo = K.lamina(etiqueta(), rug=.42)
    def poli(N):
        a = lin(0xcdb98e); p = N.xyz(N.pos()); x, y, z = p[0], p[1], p[2]
        r = N.ruido(5, 4, .6, 0, N.pos()); col = N.mezcla(N.rango(r, .35, .68, 0, .12), a, mezcla(a, (0, 0, 0), .35))
        # chorreado muy leve de lluvia (vertical) y sol en el hombro
        ch = N.ruido(1, 3, .6, 0, N.vec(N.mat('MULTIPLY', x, 14), N.mat('MULTIPLY', y, 14), N.mat('MULTIPLY', z, 1.1)))
        col = N.mezcla(N.rango(ch, .5, .72, 0, .2), col, mezcla(a, (0, 0, 0), .4))
        col = N.mezcla(N.rango(z, 1.55, 1.9, 0, .28), col, mezcla(a, (1, 1, 1), .4))
        for h in NERV:  # lomo de la nervadura claro y sombra debajo
            dz = N.mat('SUBTRACT', z, h)
            col = N.mezcla(N.rango(N.mat('ABSOLUTE', dz), .015, .045, .3, 0), col, mezcla(a, (1, 1, 1), .5))
            col = N.mezcla(N.rango(N.mat('ABSOLUTE', N.mat('ADD', dz, .052)), .008, .03, .2, 0), col, mezcla(a, (0, 0, 0), .45))
        return dict(color=col, rug=N.rango(r, .3, .7, .44, .56), relieve=N.ruido(70, 2, .5, 0, N.pos()), prof=.0006)
    tanque = K.material('tanque', poli)
    def tapa_f(N):
        p = N.xyz(N.pos()); ang = N.mat('ARCTAN2', p[0], p[1]); e = N.mat('SINE', N.mat('MULTIPLY', ang, 20))
        lado = N.mat('LESS_THAN', p[2], 1.955); est = N.mat('MULTIPLY', N.rango(e, -.4, .4), lado); rr = N.mat('SQRT', N.mat('ADD', N.mat('MULTIPLY', p[0], p[0]), N.mat('MULTIPLY', p[1], p[1])))
        aro = N.rango(N.mat('ABSOLUTE', N.mat('SUBTRACT', rr, .2)), .012, .02, 1, 0)
        col = N.mezcla(est, lin(0x24262a), lin(0x45484e)); col = N.mezcla(aro, col, lin(0x4a4d53))
        col = N.mezcla(N.mat('LESS_THAN', p[2], 1.902), col, lin(0xc9b48a))   # cuello: mismo polietileno que el tanque
        return dict(color=col, rug=.45, relieve=N.mat('ADD', est, aro), prof=.006)
    tapa = K.material('tapa', tapa_f)
    horm = K.piedra('hormigon', 0x9c9992)
    hierro = K.pintura(0x3a3d42, brillo=.45, desgaste=.8)
    verde = K.plastico(0x2f8a4e, brillo=.38)
    rojo = K.plastico(0xb8302a, brillo=.35)

    # ---------- apoyo: dos muretes de hormigón, dos perfiles y la losa ----------
    cx = .03  # la losa va corrida para que los caños queden dentro de 1,5 x 1,5
    mur = K.extruir([(-.13, 0), (.13, 0), (.13, .235), (.115, .26), (-.115, .26), (-.13, .235)], 1.30, (.50 + cx, -.62, 0), horm, eje='Y', r=0, nombre='murete', uv=.7)
    quitar(mur, lambda c, n: c.z < .001)   # la cara apoyada en la azotea
    K.copias(mur, [(-1.0, 0, 0)])
    def perfil_u(y, s):  # perfil U: alma hacia afuera
        P = [(0, 0), (.07 * s, 0), (.07 * s, .014), (.014 * s, .014), (.014 * s, .086), (.07 * s, .086), (.07 * s, .10), (0, .10)]
        return [(y + a, .26 + b) for a, b in (P if s > 0 else P[::-1])]
    for y, s in ((-.56, 1), (.56, -1)):
        pu = K.extruir(perfil_u(y, s), 1.40, (cx - .70, 0, 0), hierro, eje='X', r=0, nombre='perfil', uv=.7, detalle=1)
        quitar(pu, lambda c, n: c.z > .359)   # el ala de arriba queda tapada por la losa
    # losa: perfil con los cantos largos biselados (20 triángulos en vez de 44)
    K.extruir([(-.69, .36), (.75, .36), (.75, .428), (.738, .44), (-.678, .44), (-.69, .428)], 1.44, (cx - .72, 0, 0), horm, eje='X', r=0, nombre='losa', uv=.7)

    # ---------- tanque: cuerpo entero (sin costura de medias vueltas, normales continuas) ----------
    paso = 2 * pi / SEG
    def punto(i, r, z): a = i * paso; return (r * cos(a), r * sin(a), z)
    def revol(pf, mat, nombre, **kw):   # sin las tapas planas que el torno agrega adentro del tanque
        return quitar(K.torno(pf, (0, 0, 0), mat, seg=SEG, nombre=nombre, rot=(0, 0, GIRO), **kw), None)

    # cuerpo: el paño del frente y el del dorso (3 segmentos) son la etiqueta, con su propia textura nítida
    pf = [(.615, .44), (R, .49), (R, 1.56), (.62, 1.69), (.52, 1.785), (.285, 1.915)]
    huecos = (13, 3)       # primer segmento de cada paño (frente y dorso)
    V, F, U, idx = [], [], [], {}
    def v(i, r, z):
        key = (i % SEG if r else 0, round(r, 4), round(z, 4))
        if key not in idx: idx[key] = len(V); V.append(punto(i % SEG, r, z))
        return idx[key]
    largo = [0]
    for (r0, z0), (r1, z1) in zip(pf, pf[1:]): largo.append(largo[-1] + hypot(r1 - r0, z1 - z0))
    for q in range(len(pf) - 1):
        (r0, z0), (r1, z1) = pf[q], pf[q + 1]
        for i in range(SEG):
            u0, u1 = i * paso * R, (i + 1) * paso * R; l0, l1 = largo[q], largo[q + 1]
            vz = lambda z: l0 + (z - z0)
            if q == 1 and any(j <= i < j + 3 for j in huecos):
                for za, zb in ((z0, ZE0), (ZE1, z1)):
                    F.append((v(i, R, za), v(i + 1, R, za), v(i + 1, R, zb), v(i, R, zb))); U.append([(u0, vz(za)), (u1, vz(za)), (u1, vz(zb)), (u0, vz(zb))])
                continue
            if not r1:                          # fondo del cuello, debajo de la tapa (no deja huecos de lejos)
                F.append((v(i, r0, z0), v(i + 1, r0, z0), v(0, 0, z1))); U.append([(u0, l0), (u1, l0), ((u0 + u1) / 2, l0 + .05)])
                continue
            cara = [v(i, r0, z0), v(i + 1, r0, z0)]; uu = [(u0, l0), (u1, l0)]
            if q == 1 and i + 1 in huecos:       # vecinos del hueco: comparten sus vértices (sin fisuras)
                cara += [v(i + 1, R, ZE0), v(i + 1, R, ZE1)]; uu += [(u1, vz(ZE0)), (u1, vz(ZE1))]
            cara += [v(i + 1, r1, z1), v(i, r1, z1)]; uu += [(u1, l1), (u0, l1)]
            if q == 1 and i - 3 in huecos:
                cara += [v(i, R, ZE1), v(i, R, ZE0)]; uu += [(u0, vz(ZE1)), (u0, vz(ZE0))]
            F.append(tuple(cara)); U.append(uu)
    K.pieza(V, F, tanque, rot=(0, 0, GIRO), uvs=U, nombre='cuerpo', suave=50, uv=1.0)
    V, F, U, C = [], [], [], []
    for z in (ZE0, ZE1): V += [punto(i, R, z) for i in range(13, 17)]
    for i in range(3):
        F.append((i, i + 1, i + 5, i + 4)); c = [(i / 3, 0), ((i + 1) / 3, 0), ((i + 1) / 3, 1), (i / 3, 1)]; C.append(c)
        U.append([(x * 3 * paso * R, y * (ZE1 - ZE0)) for x, y in c])
    et = K.pieza(V, F, rotulo, rot=(0, 0, GIRO), uvs=U, cartel=C, nombre='etiqueta', suave=50, uv=3.4); K.copias(et, [((0, 0, 0), 180)])

    for h in NERV:  # nervaduras: aros aparte, solo de cerca (de lejos quedan dibujadas en la textura)
        revol([(R - .002, h - .045), (R + .025, h), (R - .002, h + .045)], tanque, 'nervadura', suave=75, uv=.6, detalle=0)
    revol([(.305, 1.825), (.31, 1.97), (.27, 2.0), (0, 2.0)], tapa, 'tapa', suave=45, uv=.9)

    # ---------- cañerías de termofusión ----------
    rc = .021
    # bajada: sale por el frente, baja por delante de la losa y entra a la azotea
    baj = [(.30, -.55, .545), (.30, -.729, .545), (.30, -.729, 0)]
    K.cano(curvar(baj, .06, 2), rc, verde, seg=6, nombre='bajada', uv=.6, detalle=1)
    # subida: trepa por el costado izquierdo y entra por el hombro
    sub = [(-.729, -.12, 0), (-.729, -.12, 1.73), (-.50, -.08, 1.73)]
    K.cano(curvar(sub, .09, 2), rc, verde, seg=6, nombre='subida', uv=.6, detalle=1)
    # uniones (cuplas) y bridas de entrada (sin la tapa que queda dentro del tanque)
    br = K.cil(.038, .035, (.30, -.648, .545), verde, eje='Y', seg=6, b=0, nombre='brida', detalle=0); quitar(br, lambda c, n: c.z > .034)
    K.cil(.029, .06, (.30, -.729, .30), verde, seg=6, b=0, nombre='cupla', detalle=0)
    # llave de paso con manija roja
    K.cil(.034, .075, (.30, -.729, .17), hierro, seg=6, b=0, nombre='llave', detalle=0)
    K.caja((.12, .016, .022), (.345, -.738, .208), rojo, r=0, nombre='manija', detalle=0)
    br = K.cil(.036, .04, (-.60, -.08, 1.73), verde, eje='X', seg=6, b=0, nombre='brida2', detalle=0); quitar(br, lambda c, n: c.z > .039)
    # grampa que sujeta la subida a la losa
    K.caja((.07, .06, .025), (-.705, -.12, .40), hierro, r=0, nombre='grampa', detalle=0)

    K.vista('desde_la_calle', (3.2, -5.5, -1.6), (0, 0, 1.0), 26)
    K.vista('tapa', (1.1, -1.6, 2.9), (0, 0, 1.75), 32)
    K.vista('base', (1.1, -2.2, .75), (0, -.2, .35), 34)
    K.vista('dorso', (2.4, 3.0, 2.2), (0, 0, 1.0), 32)
