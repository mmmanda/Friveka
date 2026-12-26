# Banco de sala de espera: tándem de 4 asientos de chapa perforada (casco asiento+respaldo de una pieza) sobre viga cromada
# con tres patas en T, y apoyabrazos de plástico negro en las puntas.
from kit import *
from PIL import Image, ImageDraw, ImageFilter

PERFIL = [(-.258, .492), (-.251, .466), (-.205, .449), (-.12, .440), (-.04, .436), (.04, .438), (.10, .447), (.14, .468), (.168, .52),
          (.188, .60), (.200, .70), (.206, .80), (.203, .90), (.190, .968), (.170, .998)]
W = .56; ESP = .0032; RF, RT = .05, .06

def modelo(K):
    cromo = K.metal('cromo', eje='X'); cromoY = K.metal('cromo', eje='Y'); cromoZ = K.metal('cromo', eje='Z')
    negro = K.plastico(0x1f2124, brillo=.38); goma = K.goma()

    # ---------- longitud de arco de la línea media ----------
    largo = [0]
    for a, b in zip(PERFIL, PERFIL[1:]): largo.append(largo[-1] + hypot(b[0] - a[0], b[1] - a[1]))
    L = largo[-1]
    def hw(s):  # semiancho con esquinas redondeadas adelante y arriba
        w = W / 2
        for d, r in ((s, RF), (L - s, RT)):
            if d < r: w -= r - sqrt(max(0, r * r - (r - d) ** 2))
        return w

    # ---------- mapa de perforado (R = agujero, G = desgaste de borde) ----------
    PX = 1000; AN, AL = int(W * PX), int(L * PX)
    img = Image.new('RGB', (AN, AL), 0); d = ImageDraw.Draw(img); paso = .0165; rr = .0045 * PX
    fila = 0; s = .045
    while s < L - .04:
        x0 = -W / 2 + (paso / 2 if fila % 2 else 0)
        x = x0
        while x < W / 2:
            if abs(x) < hw(s) - .042 and not (.20 < s < .235):
                cx, cy = (x + W / 2) * PX, AL - s * PX; d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=(255, 0, 0))
            x += paso
        s += paso * .866; fila += 1
    img = img.filter(ImageFilter.GaussianBlur(.0006 * PX))
    gas = Image.new('L', (AN, AL), 0); dg_ = ImageDraw.Draw(gas)
    for cx_, cs_, rx_, rs_, v_ in ((0, .21, .15, .11, 255), (0, .012, .22, .02, 200), (0, L - .012, .20, .02, 150), (0, .62, .12, .10, 90)):
        a_, b_ = (cx_ + W / 2) * PX, AL - cs_ * PX; dg_.ellipse((a_ - rx_ * PX, b_ - rs_ * PX, a_ + rx_ * PX, b_ + rs_ * PX), fill=v_)
    gas = gas.filter(ImageFilter.GaussianBlur(.035 * PX)); r_, g_, b_ = img.split(); img = Image.merge('RGB', (r_, gas, b_))
    ruta = os.path.join(K.out, 'perfora.png'); img.save(ruta)
    mapa = bpy.data.images.load(ruta); mapa.colorspace_settings.name = 'Non-Color'
    def chapa(N):
        a = lin(0xeeeeeb); r = N.ruido(8, 3, .5); g = N.ruido(120, 1, .5)
        m = N.xyz(N.imagen(mapa, N.uv(), 'EXTEND')[0])
        col = N.mezcla(N.rango(r, .35, .7, 0, .05), a, mezcla(a, (0, 0, 0), .35))
        gast = N.mat('MULTIPLY', N.mat('MULTIPLY', m[1], 1.0), N.rango(N.ruido(60, 4, .65), .52, .68, 0, .55))
        col = N.mezcla(gast, col, lin(0xaeb2b6))
        col = N.mezcla(N.mat('MULTIPLY', m[0], .93), col, lin(0x14171b))
        rug = N.mat('SUBTRACT', N.rango(r, .3, .7, .38, .48), N.mat('MULTIPLY', gast, -.12))
        return dict(color=col, rug=rug, tinte=1, relieve=N.mat('SUBTRACT', 1, N.mat('MULTIPLY', m[0], .9)), prof=.0016)
    mat = K.material('chapaperf', chapa)

    # ---------- casco: superficie paramétrica con espesor ----------
    pts = [(p[0], p[1]) for p in PERFIL]
    def en_perfil(s):
        for i in range(len(largo) - 1):
            if s <= largo[i + 1] + 1e-9:
                t = (s - largo[i]) / (largo[i + 1] - largo[i]); a, b = PERFIL[i], PERFIL[i + 1]; return a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        return PERFIL[-1]
    NU = 4
    vs = [0, .02, .055, .12, .24, .34, .40, .44, .48, .56, .68, .80, .88, .94, .98, 1.0]
    def f(u, v):
        s = v * L; q = (2 * u - 1); x = q * hw(s); y, z = en_perfil(s); t = q * q * (hw(s) / (W / 2))
        asiento = max(0, min(1, (.46 - v) / .1)); resp = 1 - asiento
        z += .010 * t * asiento; y += .030 * t * resp - (.010 * t * 0)
        return (x, y, z)
    V, F, U, C = [], [], [], []
    for j, v in enumerate(vs):
        for i in range(NU + 1): V.append(f(i / NU, v))
    for j in range(len(vs) - 1):
        for i in range(NU):
            F.append((j * (NU + 1) + i, j * (NU + 1) + i + 1, (j + 1) * (NU + 1) + i + 1, (j + 1) * (NU + 1) + i))
            q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            C.append([((V[j_ * (NU + 1) + i_][0]) / W + .5, vs[j_]) for i_, j_ in q]); U.append([(c[0] * W, c[1] * L) for c in C[-1]])
    sh = K.pieza(V, F, mat, nombre='casco', suave=60, uvs=U, cartel=C, uv=1.7)
    K.espesor(sh, ESP, 0)
    K.copias(sh, [((-1.8 + .6 * k, 0, 0), 0) for k in range(4) if k != 0] if False else [((.6, 0, 0), 0), ((1.2, 0, 0), 0), ((1.8, 0, 0), 0)])
    sh.location = (-.9, 0, 0)

    # ---------- viga y herrajes ----------
    BY, BZ = -.04, .36
    K.cano([(-1.28, BY, BZ), (1.28, BY, BZ)], 0, cromo, perfil=rrect(.08, .06, .02, 1), nombre='viga')
    for c in (-.9, -.3, .3, .9): K.caja((.34, .07, .044), (c, BY, .384), cromo, r=.004, n=1, base=True, nombre='soporte', detalle=0)

    # ---------- pata en T (x = 0, copias en ±1,25) ----------
    def tres(o): K.copias(o, [((1.25, 0, 0), 0), ((-1.25, 0, 0), 0)]); return o
    tres(K.caja((.09, .12, .012), (0, BY, .318), cromo, r=.003, n=1, base=False, nombre='placa', detalle=0))
    tres(K.cano([(0, BY, .04), (0, BY, .318)], .022, cromoZ, seg=4, tapas=False, nombre='pie'))
    tres(K.cano([(0, -.42, .024), (0, .42, .024)], .022, cromoY, seg=4, tapas=False, nombre='patin'))
    for y0 in (-.45, .42): tres(K.cil(.0245, .03, (0, y0, .024), goma, eje='Y', seg=6, b=0, nombre='regaton', detalle=1))
    # ---------- apoyabrazos ----------
    ap = K.cano([(1.25, -.17, .645), (1.25, .23, .645)], 0, negro, perfil=rrect(.09, .036, .014, 1), nombre='apoyabrazos')
    po = K.cano([(1.25, BY, .39), (1.25, BY, .65)], 0, cromo, tapas=False, perfil=rrect(.04, .05, 0, 1), nombre='poste', detalle=1)
    pl = K.caja((.05, .16, .008), (1.25, .02, .622), cromo, r=.003, n=1, nombre='herraje', detalle=0)
    K.espejo(ap); K.espejo(po); K.espejo(pl)

    K.vista('frente', (0, -2.6, 1.4), (0, 0, .5), 38)
    K.vista('lateral', (3.2, -.4, .8), (1.25, 0, .5), 28)
    K.vista('asiento', (.5, -1.2, 1.2), (.3, 0, .55), 30)
    K.vista('pata', (1.9, -.9, .35), (1.25, 0, .2), 30)
