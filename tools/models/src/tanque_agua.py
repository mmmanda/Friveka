# Tanque de agua de azotea: tanque tricapa de polietileno con nervaduras sobre losa de hormigón, perfiles y dos murets,
# con subida y bajada de caño verde de termofusión y llave de paso.
from kit import *
from math import degrees
from PIL import Image, ImageDraw, ImageFont

R = .655                     # radio del cuerpo
NERV = (.80, 1.14, 1.47)     # alturas de las nervaduras

def etiqueta():
    im = Image.new('RGB', (512, 256), (246, 244, 236)); d = ImageDraw.Draw(im); F = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
    d.rectangle((0, 0, 511, 150), fill=(24, 82, 150))
    d.text((256, 78), 'AQUASUR', font=ImageFont.truetype(F, 88), fill=(255, 255, 255), anchor='mm')
    d.text((256, 203), '1100 LITROS', font=ImageFont.truetype(F, 68), fill=(24, 60, 110), anchor='mm')
    return im

def modelo(K):
    K.fuerza_ao = .45; K.ao = .25   # sombra propia suave: bajo las nervaduras queda la raya que se ve de lejos
    # ---------- materiales ----------
    ruta = os.path.join(K.out, 'etiqueta.png'); etiqueta().save(ruta); img = bpy.data.images.load(ruta)
    def poli(N):
        a = lin(0xcdb98e); p = N.xyz(N.pos()); x, y, z = p[0], p[1], p[2]
        r = N.ruido(5, 4, .6, 0, N.pos()); col = N.mezcla(N.rango(r, .35, .68, 0, .12), a, mezcla(a, (0, 0, 0), .35))
        # chorreado muy leve de lluvia (vertical) y sol en el hombro
        ch = N.ruido(1, 3, .6, 0, N.vec(N.mat('MULTIPLY', x, 14), N.mat('MULTIPLY', y, 14), N.mat('MULTIPLY', z, 1.1)))
        col = N.mezcla(N.rango(ch, .5, .72, 0, .2), col, mezcla(a, (0, 0, 0), .4))
        col = N.mezcla(N.rango(z, 1.55, 1.9, 0, .28), col, mezcla(a, (1, 1, 1), .4))
        for h in NERV:  # lomo de la nervadura claro y sombra debajo
            dz = N.mat('SUBTRACT', z, h)
            col = N.mezcla(N.rango(N.mat('ABSOLUTE', dz), .012, .035, .25, 0), col, mezcla(a, (1, 1, 1), .5))
            col = N.mezcla(N.rango(N.mat('ABSOLUTE', N.mat('ADD', dz, .052)), .008, .03, .2, 0), col, mezcla(a, (0, 0, 0), .45))
        # etiqueta adherida, proyectada sobre el cilindro (frente y dorso comparten textura)
        AW, AH, Z0 = .60, .25, .845
        u = N.mat('ADD', N.mat('DIVIDE', N.mat('MULTIPLY', N.mat('ARCTAN2', x, N.mat('MULTIPLY', y, -1)), R), AW), .5)
        v = N.mat('DIVIDE', N.mat('SUBTRACT', z, Z0), AH)
        dentro = 1
        for q in (u, v): dentro = N.mat('MULTIPLY', dentro, N.mat('MULTIPLY', N.mat('GREATER_THAN', q, 0), N.mat('LESS_THAN', q, 1)))
        frente = N.mat('LESS_THAN', y, 0); dentro = N.mat('MULTIPLY', dentro, frente)
        col = N.mezcla(dentro, col, N.imagen(img, N.vec(u, v, 0), 'EXTEND')[0])
        return dict(color=col, rug=N.rango(r, .3, .7, .44, .56), relieve=N.ruido(70, 2, .5, 0, N.pos()), prof=.0006)
    tanque = K.material('tanque', poli)
    def tapa_f(N):
        p = N.xyz(N.pos()); ang = N.mat('ARCTAN2', p[0], p[1]); e = N.mat('SINE', N.mat('MULTIPLY', ang, 24))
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
    K.copias(mur, [(-1.0, 0, 0)])
    def perfil_u(y, s):  # perfil U: alma hacia afuera
        P = [(0, 0), (.07 * s, 0), (.07 * s, .014), (.014 * s, .014), (.014 * s, .086), (.07 * s, .086), (.07 * s, .10), (0, .10)]
        return [(y + a, .26 + b) for a, b in (P if s > 0 else P[::-1])]
    for y, s in ((-.56, 1), (.56, -1)):
        K.extruir(perfil_u(y, s), 1.40, (cx - .70, 0, 0), hierro, eje='X', r=0, nombre='perfil', uv=.7, detalle=1)
    K.caja((1.44, 1.44, .08), (cx, .03, .36), horm, r=.012, n=1, base=True, nombre='losa', uv=.7)

    # ---------- tanque: media vuelta + copia girada (misma textura, el doble de nitidez) ----------
    def media(pf, mat, seg, nombre, **kw):
        o = K.torno(pf, (0, 0, 0), mat, seg=seg, ang=180, nombre=nombre, rot=(0, 0, 180), **kw); K.copias(o, [((0, 0, 0), 180)]); return o
    cuerpo = [(.615, .44), (R, .49), (R, 1.56), (.625, 1.68), (.52, 1.775), (.36, 1.845), (.285, 1.915)]
    media(cuerpo, tanque, 9, 'cuerpo', suave=50, uv=1.6)
    for h in NERV:  # nervaduras: aros aparte, solo de cerca (de lejos quedan dibujadas en la textura)
        media([(R - .002, h - .045), (R + .025, h), (R - .002, h + .045)], tanque, 9, 'nervadura', suave=75, uv=1.0, detalle=0)
    media([(.305, 1.825), (.31, 1.958), (.28, 1.98), (0, 2.0)], tapa, 9, 'tapa', suave=45, uv=1.2)

    # ---------- cañerías de termofusión ----------
    rc = .021
    # bajada: sale por el frente, baja por delante de la losa y entra a la azotea
    baj = [(.30, -.55, .545), (.30, -.729, .545), (.30, -.729, 0)]
    K.cano(curvar(baj, .06, 2), rc, verde, seg=5, nombre='bajada', uv=.6, detalle=1)
    # subida: trepa por el costado izquierdo y entra por el hombro
    sub = [(-.729, -.12, 0), (-.729, -.12, 1.73), (-.50, -.08, 1.73)]
    K.cano(curvar(sub, .09, 2), rc, verde, seg=5, nombre='subida', uv=.6, detalle=1)
    # uniones (cuplas) y bridas de entrada
    # las bridas tienen su par del otro lado (boca de reserva y rebalse), como en los tanques reales
    br = K.cil(.038, .035, (.30, -.648, .545), verde, eje='Y', seg=6, b=0, nombre='brida', detalle=0); K.copias(br, [((0, 0, 0), 180)])
    K.cil(.029, .06, (.30, -.729, .30), verde, seg=6, b=0, nombre='cupla', detalle=0)
    # llave de paso con manija roja
    K.cil(.034, .075, (.30, -.729, .17), hierro, seg=6, b=0, nombre='llave', detalle=0)
    K.caja((.12, .016, .022), (.345, -.738, .208), rojo, r=0, nombre='manija', detalle=0)
    br = K.cil(.036, .04, (-.60, -.08, 1.73), verde, eje='X', seg=6, b=0, nombre='brida2', detalle=0); K.copias(br, [((0, 0, 0), 180)])
    # grampa que sujeta la subida a la losa
    K.caja((.07, .06, .025), (-.705, -.12, .40), hierro, r=0, nombre='grampa', detalle=0)

    K.vista('desde_la_calle', (3.2, -5.5, -1.6), (0, 0, 1.0), 26)
    K.vista('tapa', (1.1, -1.6, 2.9), (0, 0, 1.75), 32)
    K.vista('base', (1.1, -2.2, .75), (0, -.2, .35), 34)
    K.vista('dorso', (2.4, 3.0, 2.2), (0, 0, 1.0), 32)
