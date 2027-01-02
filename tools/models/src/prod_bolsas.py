# Paquetes blandos en una fila de góndola: papas fritas, yerba, azúcar y pan lactal. Envases inflados con sellos y etiquetas inventadas.
from kit import *
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'; FN = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'

def sellos(d, W, H, y0, y1, col):
    for y in list(range(0, y0, 5)) + list(range(y1, H, 5)): d.line((0, y, W, y), fill=col, width=2)

def papas():
    W, H = 340, 540; im = Image.new('RGB', (W, H), (238, 188, 40)); d = ImageDraw.Draw(im)
    d.polygon([(0, 150), (W, 90), (W, 330), (0, 390)], fill=(200, 44, 36)); d.ellipse((60, 160, 290, 330), fill=(250, 226, 120), outline=(120, 60, 10), width=6)
    d.text((W // 2, 120), 'CRUJIT', font=ImageFont.truetype(FB, 58), fill=(255, 255, 255), anchor='mm')
    d.text((W // 2, 245), 'papas\nfritas', font=ImageFont.truetype(FB, 40), fill=(150, 40, 20), anchor='mm', align='center')
    d.text((W // 2, 420), 'CLASICAS', font=ImageFont.truetype(FB, 40), fill=(150, 40, 20), anchor='mm'); d.text((W // 2, 470), 'Peso neto 150 g', font=ImageFont.truetype(FN, 24), fill=(90, 50, 10), anchor='mm')
    sellos(d, W, H, 36, 500, (170, 120, 20)); return im

def yerba():
    W, H = 280, 440; im = Image.new('RGB', (W, H), (46, 120, 58)); d = ImageDraw.Draw(im)
    d.rectangle((0, 120, W, 330), fill=(238, 232, 210)); d.text((W // 2, 160), 'MONTE SUR', font=ImageFont.truetype(FB, 40), fill=(30, 90, 40), anchor='mm')
    d.text((W // 2, 215), 'Yerba mate', font=ImageFont.truetype(FB, 36), fill=(30, 30, 30), anchor='mm'); d.text((W // 2, 260), 'CON PALO', font=ImageFont.truetype(FB, 30), fill=(170, 50, 30), anchor='mm')
    d.text((W // 2, 300), 'Suave y tradicional', font=ImageFont.truetype(FN, 22), fill=(60, 60, 60), anchor='mm')
    d.ellipse((100, 345, 180, 425), fill=(230, 200, 60)); d.text((W // 2, 385), '1 kg', font=ImageFont.truetype(FB, 26), fill=(40, 40, 40), anchor='mm')
    d.polygon([(90, 40), (140, 70), (190, 40), (140, 100)], fill=(160, 210, 120)); sellos(d, W, H, 26, 425, (30, 80, 40)); return im

def azucar():
    W, H = 220, 380; im = Image.new('RGB', (W, H), (246, 246, 244)); d = ImageDraw.Draw(im)
    d.rectangle((0, 80, W, 300), fill=(40, 110, 190)); d.text((W // 2, 130), 'DULCEVA', font=ImageFont.truetype(FB, 40), fill=(255, 255, 255), anchor='mm')
    d.text((W // 2, 195), 'AZUCAR', font=ImageFont.truetype(FB, 44), fill=(255, 255, 255), anchor='mm'); d.text((W // 2, 250), 'comun tipo A', font=ImageFont.truetype(FN, 24), fill=(220, 235, 255), anchor='mm')
    d.text((W // 2, 338), '1 kg', font=ImageFont.truetype(FB, 36), fill=(30, 80, 150), anchor='mm'); sellos(d, W, H, 22, 358, (180, 190, 200)); return im

def pan():
    W, H = 360, 540; im = Image.new('RGB', (W, H), (242, 226, 190)); d = ImageDraw.Draw(im)
    d.rectangle((0, 150, W, 400), fill=(214, 120, 40)); d.text((W // 2, 195), 'PAN DEL', font=ImageFont.truetype(FB, 40), fill=(255, 255, 255), anchor='mm'); d.text((W // 2, 250), 'PUEBLO', font=ImageFont.truetype(FB, 62), fill=(255, 255, 255), anchor='mm')
    d.text((W // 2, 315), 'Pan lactal', font=ImageFont.truetype(FB, 40), fill=(255, 236, 200), anchor='mm'); d.text((W // 2, 360), 'blanco  500 g', font=ImageFont.truetype(FN, 26), fill=(255, 236, 200), anchor='mm')
    for i in range(3): d.ellipse((60 + i * 90, 430, 140 + i * 90, 500), fill=(235, 205, 150), outline=(160, 110, 60), width=3)
    d.ellipse((150, 20, 210, 70), fill=(210, 40, 40)); d.rectangle((160, 6, 200, 16), fill=(210, 40, 40)); return im

def modelo(K):
    def bolsa(img, w, d, h, perfil, x, y, rz=0, p=2.4, n=10, det=3):
        m = K.lamina(img, rug=.55); aros = []
        for fz, fw, fd in perfil:
            z = h * fz; A = []
            for k in range(n):
                a = 2 * pi * k / n; c, s = cos(a), sin(a)
                A.append((w / 2 * fw * (1 if c >= 0 else -1) * abs(c) ** (2 / p), d / 2 * fd * (1 if s >= 0 else -1) * abs(s) ** (2 / p), z))
            aros.append(A)
        V = [q for a in aros for q in a]; F = []; m_ = len(aros)
        for i in range(m_ - 1):
            for q in range(n): t = (q + 1) % n; F.append((i * n + q, i * n + t, (i + 1) * n + t, (i + 1) * n + q))
        F.append(tuple(range(n))[::-1]); F.append(tuple((m_ - 1) * n + q for q in range(n)))
        UV = [[(v[0] / w + .5, v[2] / h) for v in (V[i] for i in f)] for f in F]
        o = K.pieza(V, F, m, (x, y, 0), (0, 0, rz), nombre='bolsa', suave=60, uvs=UV, cartel=UV, detalle=det, uv=1.0)
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
    # perfiles (z, ancho, espesor) relativos
    P_papas = [(0, .97, .05), (.03, .99, .45), (.2, 1, .95), (.5, 1, 1), (.8, 1, .95), (.97, .99, .45), (1, .97, .05)]
    P_yerba = [(0, .98, .30), (.04, 1, .92), (.5, 1, 1), (.94, 1, .92), (1, .96, .30)]
    P_azuc = [(0, .98, .30), (.04, 1, .93), (.5, 1, 1), (.94, 1, .93), (1, .96, .30)]
    P_pan = [(0, .96, .95), (.08, 1, 1), (.6, 1, 1), (.8, .92, .8), (.91, .30, .32), (.95, .24, .30), (1, .20, .12)]
    Ip, Iy, Ia, In = papas(), yerba(), azucar(), pan()
    cy = .10
    # fila delantera (algún hueco y alguno corrido)
    bolsa(Iy, .14, .085, .22, P_yerba, -.42, -cy)
    bolsa(Iy, .14, .085, .22, P_yerba, -.265, -cy, rz=-3)
    bolsa(Ia, .10, .075, .19, P_azuc, -.105, -cy)
    bolsa(Ip, .17, .075, .27, P_papas, .05, -cy, rz=4)
    bolsa(Ip, .17, .075, .27, P_papas, .225, -cy)
    bolsa(In, .17, .085, .32, P_pan, .405, -cy)
    # fila trasera
    bolsa(Ia, .10, .075, .19, P_azuc, -.44, cy, det=0)
    bolsa(Iy, .14, .085, .22, P_yerba, -.30, cy, det=0)
    bolsa(Iy, .14, .085, .22, P_yerba, -.145, cy, rz=2, det=0)
    bolsa(Ip, .17, .075, .27, P_papas, .02, cy, det=0)
    bolsa(In, .17, .085, .32, P_pan, .32, cy, det=0)
    K.vista('frente', (0, -.9, .35), (0, 0, .16), 35)
    K.vista('izq', (-.7, -.6, .3), (-.3, 0, .14), 35)
    K.vista('der', (.7, -.6, .3), (.25, 0, .15), 35)
