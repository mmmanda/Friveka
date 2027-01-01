# Línea de caja de supermercado: cinta, separador, escáner, puesto de cajero con pantalla, embolsado de acero con bolsas, poste con número.
from kit import *
from PIL import Image, ImageDraw, ImageFont
FS = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

def img_pant():
    im = Image.new('RGB', (400, 260), (16, 40, 70)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 400, 36), fill=(30, 90, 150)); d.text((12, 18), 'CAJA  03', font=ImageFont.truetype(FS, 24), fill=(255, 255, 255), anchor='lm')
    f = ImageFont.truetype(FS, 22)
    for i, (t, v) in enumerate((('LECHE 1L', '1.250'), ('PAN LACTAL', '2.100'), ('YERBA 1KG', '5.890'), ('FIDEOS', '1.480'))):
        d.text((14, 62 + i * 34), t, font=f, fill=(210, 225, 240)); d.text((386, 62 + i * 34), v, font=f, fill=(210, 225, 240), anchor='ra')
    d.line((14, 205, 386, 205), fill=(120, 160, 200), width=2); d.text((14, 232), 'TOTAL', font=ImageFont.truetype(FS, 28), fill=(255, 255, 255), anchor='lm'); d.text((386, 232), '$10.720', font=ImageFont.truetype(FS, 32), fill=(120, 255, 150), anchor='rm')
    return im
def img_num():
    im = Image.new('RGB', (200, 200), (14, 16, 18)); d = ImageDraw.Draw(im); d.rounded_rectangle((8, 8, 192, 192), 18, outline=(255, 190, 60), width=6)
    d.text((100, 104), '3', font=ImageFont.truetype(FS, 150), fill=(255, 200, 70), anchor='mm'); return im

def modelo(K):
    gris = K.pintura(0xd9dbde, brillo=.4, desgaste=.5)
    tin = K.pintura(0xf0f0f0, brillo=.35, tinte=1, desgaste=.4)
    tope = K.pintura(0x3c3f44, brillo=.3, desgaste=.5)
    negro = K.plastico(0x1f2124); goma = K.goma(0x202225)
    alu = K.metal('aluminio', eje='Y'); inox = K.metal('acero', eje='Y'); cromo = K.metal('cromo')
    vid = K.vidrio_opaco(0x0b1418)
    # gabinete bajo (puesto cinta + cajero)
    K.caja((.88, 2.0, .80), (.01, -.45, 0), gris, r=.012, base=True, nombre='gabinete', uv=.5)
    K.caja((.90, 2.00, .06), (0, -.45, .74), tope, r=.008, n=1, base=True, nombre='tapa', uv=.5)
    K.caja((.86, .02, .30), (0, -1.46, .04), gris, r=0, nombre='x', detalle=0) if False else None
    # panel lateral teñido (lado cliente -X) con zócalo
    K.caja((.012, 1.92, .58), (-.4435, -.45, .39), tin, r=.004, n=1, nombre='frente', uv=.5)
    K.caja((.01, 1.94, .08), (-.4435, -.45, .04), negro, r=0, nombre='zocalo', detalle=1)
    # cinta transportadora: bastidor, banda y rodillos
    K.caja((.58, 1.06, .05), (-.15, -.92, .80), alu, r=.004, n=1, base=True, nombre='bastidor', detalle=1, uv=.5)
    K.caja((.50, 1.00, .014), (-.15, -.92, .845), goma, r=.003, n=1, base=True, nombre='banda', uv=.6)
    for sx in (-1, 1): K.caja((.03, 1.06, .045), (-.15 + sx * .275, -.92, .85), alu, r=.006, n=1, base=True, nombre='guia', detalle=1, uv=.4)
    for y in (-1.42, -.42): K.cil(.026, .50, (-.40, y, .835), inox, eje='X', seg=10, b=0, nombre='rodillo', detalle=0, uv=.4)
    rib = [K.caja((.48, .006, .002), (-.15, -1.40 + i * .06, .859), negro, r=0, nombre='costilla') for i in range(16)]; K.solo_relieve(*rib)
    # separador de compras (barra móvil) y tope
    K.caja((.50, .035, .05), (-.15, -.38, .86), negro, r=.008, n=1, base=True, nombre='separador', detalle=1, uv=.5)
    K.caja((.04, .30, .012), (.10, -1.30, .86), negro, r=.004, n=1, nombre='placa', detalle=0)
    # escáner con vidrio
    K.caja((.36, .26, .02), (.10, -.07, .80), inox, r=.004, n=1, base=True, nombre='marcoesc', detalle=0, uv=.5)
    K.caja((.30, .20, .012), (.10, -.07, .826), vid, r=.003, n=1, base=True, nombre='vidrioesc', detalle=1, uv=.5)
    # puesto de cajero: pantalla sobre brazo, terminal, teclado
    K.caja((.20, .16, .03), (.28, .28, .80), negro, r=.008, n=1, base=True, nombre='basepant', detalle=1, uv=.5)
    K.cil(.02, .26, (.28, .28, .83), alu, seg=8, b=0, nombre='brazo', detalle=0)
    K.caja((.03, .30, .20), (.28, .28, 1.19), negro, r=.012, n=1, nombre='pantalla', uv=.5, detalle=1)
    K.cartel(img_pant(), .27, .175, (.2985, .28, 1.192), rot=(0, 0, 90), luz=.8, rug=.15, nombre='cartelpant', uv=2)
    K.caja((.20, .14, .03), (.30, -.18, .80), negro, r=.01, n=1, base=True, nombre='terminal', detalle=0, uv=.5)
    K.caja((.17, .10, .008), (.30, -.175, .832), K.vidrio_opaco(0x161a20), r=.002, n=1, base=True, nombre='tecl', detalle=0, uv=.5)
    # zona de embolsado de acero
    K.caja((.80, .86, .04), (0, 1.0, .72), inox, r=.006, n=1, base=True, nombre='mesa', uv=.5, detalle=1)
    K.caja((.80, .04, .08), (0, 1.43, .76), inox, r=.004, n=1, base=True, nombre='respaldo', detalle=1, uv=.5)
    for sx in (-1, 1):
        for sy in (-1, 1): K.cil(.018, .72, (sx * .36, 1.0 + sy * .38, 0), inox, seg=6, b=0, nombre='pata', uv=.4, detalle=1)
    K.caja((.72, .78, .02), (0, 1.0, .24), inox, r=.004, n=1, base=True, nombre='estante', uv=.5, detalle=1)
    # carrusel de bolsas (soporte) y bolsas
    K.cano(curvar([(-.25, .80, .78), (-.25, .80, .98), (.25, .80, .98), (.25, .80, .78)], .03, 3), .008, inox, seg=6, tapas=False, nombre='soporte', detalle=0)
    bolsa = K.plastico(0xf2f2ee, brillo=.5)
    def bolsa_(x, y, c, h=.30):
        mat = K.plastico(c, brillo=.5); aros = []
        for z, a, b in ((0, .085, .045), (.04 * h / .3, .105, .06), (.45 * h, .115, .07), (.85 * h, .095, .06), (h, .05, .03)):
            aros.append([(x + a * cos(2 * pi * i / 8), y + b * sin(2 * pi * i / 8), .76 + z) for i in range(8)])
        return K.loft(aros, mat, cerrado=True, tapas=True, nombre='bolsa', uv=.5, suave=60)
    bolsa_(-.18, 1.0, 0xf2f2ee); bolsa_(.16, 1.05, 0xe6d9b5, .26)
    K.cano(curvar([(-.21, 1.0, 1.03), (-.18, 1.0, 1.10), (-.15, 1.0, 1.03)], .01, 2), .004, bolsa, seg=4, tapas=False, nombre='asa', detalle=0, uv=.3)
    # poste corto con número luminoso
    K.cil(.028, 1.00, (.30, -1.30, 0), inox, seg=8, b=0, nombre='poste', uv=.4, detalle=1)
    K.caja((.06, .26, .26), (.30, -1.30, 1.14), negro, r=.012, n=1, base=True, nombre='luminoso', uv=.5, detalle=1)
    for sx, rz in ((1, 90), (-1, -90)): K.cartel(img_num(), .19, .19, (.30 + sx * .0305, -1.30, 1.27), rot=(0, 0, rz), luz=1.0, rug=.2, nombre='num', uv=1.2)
    K.vista('cinta', (-1.4, -1.6, 1.3), (-.1, -.9, .8), 40)
    K.vista('cajero', (1.2, -.3, 1.5), (.25, .2, 1.0), 38)
    K.vista('embolsado', (-1.2, 2.3, 1.3), (0, 1.0, .8), 38)
    if os.environ.get('DBG'):
        dg = bpy.context.evaluated_depsgraph_get(); T = {}
        for n, p in K.P.items():
            me = p['o'].evaluated_get(dg).to_mesh(); t = sum(len(q.vertices) - 2 for q in me.polygons) * (1 + len(p['cop'])); k = p['o'].name.split('.')[0]; T[k] = T.get(k, 0) + (0 if p['horno'] else t)
        ys = sorted((max((p['o'].matrix_world @ Vector(c))[1] for c in p['o'].bound_box), n) for n, p in K.P.items()); print('YMAX', ys[-3:], 'YMIN', sorted((min((p['o'].matrix_world @ Vector(c))[1] for c in p['o'].bound_box), n) for n, p in K.P.items())[:3])
        print('DBG', sorted(T.items(), key=lambda a: -a[1]))
