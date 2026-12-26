# Butaca de cine/teatro bordó: laterales tapizados sobre pie de fundición, apoyabrazos acolchados con posavasos,
# asiento rebatible y respaldo inclinado acolchado con costuras de canal (modeladas en la malla), chapita numerada detrás.
# Ancho exacto 1,0 para ponerse en fila. Frente a -Y.
from kit import *
from PIL import Image, ImageDraw, ImageFont

def acolchado(K, mat, w, t, L, canales, bulto, R, rc=.03, nombre='acol', coron=.25, angs=(0, 25, 50, 72, 90), ca=3, **kw):
    """almohadilla alargada en Z local, cara acolchada hacia -Y (canales = paños con costura, bulto = cuánto se infla cada uno).
    Sección rectangular de esquinas redondas (ca puntos por esquina); los extremos se redondean con radio R."""
    nf = 4 * canales + 1; zs = [R * (1 - cos(radians(a))) for a in angs] + [L / 2] + [L - R * (1 - cos(radians(a))) for a in angs[::-1]]
    ins = [R * (1 - sin(radians(a))) for a in angs] + [0] + [R * (1 - sin(radians(a))) for a in angs[::-1]]
    aros = []
    for z, e in zip(zs, ins):
        we, te = w / 2 - e, t / 2 - e * .8; u = z / L; cor = 1 - coron * ((u - .5) * 2) ** 2; rr = min(rc, we * .9, te * .9); ring = []
        for i in range(nf):
            f = i / (nf - 1); x = -(we - rr) + 2 * (we - rr) * f; q = (f * canales) % 1 if i < nf - 1 else 1
            ring.append((x, -te - bulto * sin(pi * q) ** .5 * cor * (1 - e / R * .6)))
        for cx, cy, a0 in ((we - rr, -te + rr, -pi / 2), (we - rr, te - rr, 0), (-we + rr, te - rr, pi / 2), (-we + rr, -te + rr, pi)):
            for k in range(ca):
                if (a0 == -pi / 2 and k == 0) or (a0 == pi and k == ca - 1): continue
                a = a0 + pi / 2 * k / (ca - 1); ring.append((cx + rr * cos(a), cy + rr * sin(a)))
        aros.append([(x, y, z) for x, y in ring])
    return K.loft(aros, mat, nombre=nombre, suave=80, **kw)

def modelo(K):
    tela = K.tela(0xb2232a, trama=420, arrugas=.3)
    negro = K.pintura(0x1f2124, brillo=.35, desgaste=.5)
    plast = K.plastico(0x1f2124, brillo=.4)

    # ---------- laterales (perfil Y-Z), x = ±(0.46..0.50), con alerón trasero ----------
    perfil = suave([(-.22, .06), (.37, .06), (.405, .50), (.41, .80), (.35, .82), (.30, .62), (-.43, .62), (-.455, .52), (-.40, .32)], 2, cerrada=True)
    lat = K.extruir(perfil, .04, (.46, 0, 0), tela, eje='X', r=.006, nombre='lateral', uv=1.0); K.espejo(lat)
    pie = K.caja((.10, .62, .05), (.44, .075, 0), negro, r=.006, n=1, base=True, nombre='pie'); K.espejo(pie)
    cuel = K.caja((.07, .30, .06), (.44, .06, .05), negro, r=.005, n=1, base=True, nombre='cuello', detalle=1); K.espejo(cuel)
    for y in (-.15, .27):
        t = K.cil(.011, .004, (.44, y, .05), negro, seg=8, nombre='tornillo', detalle=0); K.solo_relieve(t); K.espejo(t)

    # ---------- apoyabrazos acolchados (largo en Y) ----------
    br = acolchado(K, tela, .10, .065, .70, 1, .010, .022, rc=.026, nombre='apoyabrazos', coron=.0, angs=(0, 45, 90), ca=3, en=(.45, -.475, .622), rot=(-90, 0, 0), uv=1.0); K.espejo(br)
    zt = .622 + .0325 + .010
    pv = K.cil(.040, .005, (.45, -.20, zt - .0025), plast, seg=20, nombre='posavasos'); K.solo_relieve(pv)
    pv2 = K.cil(.031, .004, (.45, -.20, zt - .0015), negro, seg=20, nombre='posavasos2'); K.solo_relieve(pv2)

    # ---------- estructura bajo el asiento y trasera ----------
    K.caja((.84, .40, .14), (0, -.02, .35), negro, r=.008, n=1, nombre='bastidor', detalle=1)
    K.caja((.90, .03, .46), (0, .42, .30), tela, r=.008, n=1, nombre='faldon', detalle=1)
    for s in (-1, 1):
        K.cil(.016, .05, (s * .425, -.02, .44), negro, eje='X', seg=10, nombre='bisagra', detalle=1)

    # ---------- asiento rebatible (largo en Y, canal central suave) ----------
    acolchado(K, tela, .86, .10, .58, 1, .020, .04, rc=.04, nombre='asiento', coron=.35, angs=(0, 40, 75, 90), ca=3, en=(0, -.40, .484), rot=(-90 + 2.5, 0, 0), uv=1.2)

    # ---------- respaldo inclinado con tres paños ----------
    acolchado(K, tela, .86, .13, .625, 3, .030, .045, rc=.04, nombre='respaldo', coron=.15, ca=3, angs=(0, 30, 60, 90), en=(0, .30, .578), rot=(-9, 0, 0), uv=1.3)
    for x in (-.1433, .1433):   # costuras hundidas entre paños, sobre el valle del respaldo
        c = K.caja((.008, .007, .46), (x, .2833, .8944), negro, r=0, rot=(-9, 0, 0), nombre='costura', detalle=0); K.solo_relieve(c)
    im = Image.new('RGB', (256, 128), (205, 165, 80)); d = ImageDraw.Draw(im); f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 78)
    d.rectangle((6, 6, 249, 121), outline=(110, 80, 30), width=6); d.text((128, 64), 'F 12', fill=(60, 40, 15), font=f, anchor='mm')
    K.cartel(im, .08, .04, (0, .442, 1.02), rot=(-9, 0, 180), nombre='chapita', detalle=0)

    K.vista('frente', (.9, -1.2, 1.1), (0, 0, .62), 38)
    K.vista('brazo', (-.2, -.7, .95), (-.45, -.1, .62), 32)
    K.vista('atras', (-.9, 1.3, 1.2), (0, .3, .75), 40)
    K.vista('perfil', (2.0, 0, .8), (0, 0, .6), 30)
