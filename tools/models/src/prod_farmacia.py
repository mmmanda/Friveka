# Farmacia y perfumería en una fila de góndola: champús con dosificador, cremas (pote y tubo), cajitas de remedios y jabones. Etiquetas inventadas.
from kit import *
from PIL import Image, ImageDraw, ImageFont
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'; FN = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
def F(s, b=True): return ImageFont.truetype(FB if b else FN, s)

def champu(c1, c2, nombre, sub):
    W, H = 200, 560; im = Image.new('RGB', (W, H), c1); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 150), fill=(232, 234, 236)); d.rectangle((0, 150, W, 172), fill=(200, 204, 208))
    d.rectangle((0, 190, W, 470), fill=(250, 250, 248)); d.text((W // 2, 235), nombre, font=F(30), fill=c1, anchor='mm')
    d.text((W // 2, 290), sub, font=F(22, False), fill=(60, 60, 60), anchor='mm'); d.ellipse((60, 330, 140, 410), fill=c2, outline=c1, width=4)
    d.text((W // 2, 445), '400 ml', font=F(26), fill=(60, 60, 60), anchor='mm'); return im

def pote():
    W, H = 400, 300; im = Image.new('RGB', (W, H), (236, 246, 252)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 90), fill=(30, 90, 180)); d.rectangle((0, 90, W, 104), fill=(230, 230, 232))
    d.text((W // 2, 160), 'SUAVITAT', font=F(48), fill=(30, 90, 180), anchor='mm'); d.text((W // 2, 215), 'crema hidratante', font=F(28, False), fill=(60, 70, 90), anchor='mm'); d.text((W // 2, 260), '200 ml', font=F(26), fill=(30, 90, 180), anchor='mm'); return im

def tubo():
    W, H = 200, 560; im = Image.new('RGB', (W, H), (246, 244, 236)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 70), fill=(60, 140, 90)); d.rectangle((0, 150, W, 410), fill=(60, 140, 90)); d.text((W // 2, 215), 'DERMALINA', font=F(28), fill=(255, 255, 255), anchor='mm')
    d.text((W // 2, 265), 'crema de manos', font=F(22, False), fill=(235, 250, 240), anchor='mm'); d.text((W // 2, 345), '75 g', font=F(26), fill=(255, 255, 255), anchor='mm')
    for y in range(470, 560, 7): d.line((0, y, W, y), fill=(190, 190, 184), width=2)
    return im

def caja(c, nombre, dosis, txt):
    W, H = 340, 440; im = Image.new('RGB', (W, H), (248, 248, 246)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 120), fill=c); d.text((W // 2, 60), nombre, font=F(48), fill=(255, 255, 255), anchor='mm')
    d.text((W // 2, 175), dosis, font=F(38), fill=c, anchor='mm'); d.text((W // 2, 235), txt, font=F(26, False), fill=(60, 60, 60), anchor='mm')
    d.rectangle((0, 330, W, 440), fill=(225, 230, 235)); d.text((W // 2, 385), 'Venta bajo receta' if False else '20 comprimidos', font=F(28), fill=(80, 90, 100), anchor='mm')
    d.rectangle((0, 0, W - 1, H - 1), outline=(190, 190, 190), width=3); return im

def jabon():
    W, H = 400, 200; im = Image.new('RGB', (W, H), (150, 90, 170)); d = ImageDraw.Draw(im)
    d.rectangle((0, 120, W, H), fill=(240, 230, 245)); d.text((W // 2, 50), 'LAVANDA', font=F(56), fill=(255, 255, 255), anchor='mm')
    d.text((W // 2, 100), 'jabon de tocador', font=F(28, False), fill=(240, 220, 250), anchor='mm'); d.text((W // 2, 160), 'x 3  90 g', font=F(34), fill=(110, 60, 130), anchor='mm'); return im

def modelo(K):
    def envase(img, w, d, h, perfil, x, y, rz=0, p=2.6, n=8, det=3, rug=.4):
        m = K.lamina(img, rug=rug); aros = []
        for fz, fw, fd in perfil:
            z = h * fz; A = []
            for k in range(n):
                a = 2 * pi * k / n + pi / n * 0; c, s = cos(a), sin(a)
                A.append((w / 2 * fw * (1 if c >= 0 else -1) * abs(c) ** (2 / p), d / 2 * fd * (1 if s >= 0 else -1) * abs(s) ** (2 / p), z))
            aros.append(A)
        V = [q for a in aros for q in a]; Fc = []; m_ = len(aros)
        for i in range(m_ - 1):
            for q in range(n): t = (q + 1) % n; Fc.append((i * n + q, i * n + t, (i + 1) * n + t, (i + 1) * n + q))
        Fc.append(tuple(range(n))[::-1]); Fc.append(tuple((m_ - 1) * n + q for q in range(n)))
        UV = [[(v[0] / w + .5, v[2] / h) for v in (V[i] for i in f)] for f in Fc]
        o = K.pieza(V, Fc, m, (x, y, 0), (0, 0, rz), nombre='envase', suave=60, uvs=UV, cartel=UV, detalle=det, uv=.85)
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
    P_ch = [(0, .88, .88), (.03, 1, 1), (.62, 1, 1), (.70, .82, .80), (.75, .40, .48), (.86, .36, .42), (.90, .62, .52), (1, .5, .45)]
    P_pote = [(0, .94, .94), (.04, 1, 1), (.66, 1, 1), (.70, 1, 1), (.98, 1.0, 1.0), (1, .95, .95)]
    P_tubo = [(0, .96, .40), (.04, .78, .95), (.3, 1, 1), (.8, 1, .9), (.96, .96, .22), (1, .96, .12)]
    P_caja = [(0, 1, 1), (1, 1, 1)]
    P_jab = [(0, 1, 1), (1, 1, 1)]
    CA = champu((28, 100, 190), (120, 190, 240), 'SEDALIA', 'champu reparador'); CB = champu((40, 140, 70), (170, 220, 120), 'HERBA', 'champu de ortiga')
    IP, IT = pote(), tubo()
    C1 = caja((200, 50, 50), 'DOLOREX', '400 mg', 'analgesico'); C2 = caja((40, 120, 170), 'GRIPALT', 'dia y noche', 'antigripal'); C3 = caja((220, 150, 30), 'VITAFLOR', 'multivitaminico', 'C + D + Zinc')
    IJ = jabon(); cy = .10; cy2 = .1225; cb = .1225
    # fila delantera
    envase(CA, .080, .045, .27, P_ch, -.45, -cy, p=2.4, n=10)
    envase(CA, .080, .045, .27, P_ch, -.365, -cy, rz=3, p=2.4, n=10)
    envase(CB, .080, .045, .27, P_ch, -.275, -cy, p=2.4, n=10)
    envase(IP, .090, .090, .075, P_pote, -.17, -cy, p=2, n=10)
    envase(IP, .090, .090, .075, P_pote, -.07, -cy, rz=20, p=2, n=10)
    envase(IT, .060, .030, .17, P_tubo, .02, -cy, p=2.4, n=8)
    envase(IT, .060, .030, .17, P_tubo, .09, -cy, rz=-4, p=2.4, n=8)
    envase(C1, .085, .030, .115, P_caja, .19, -cy, p=10)
    envase(C2, .085, .030, .115, P_caja, .285, -cy, p=10)
    envase(C3, .085, .030, .115, P_caja, .38, -cy, rz=-5, p=10)
    envase(IJ, .085, .085, .042, P_jab, .455, -cy, p=10, n=8) if False else None
    envase(IJ, .075, .045, .04, P_jab, .45, -cy + .02, p=10)
    # fila trasera
    envase(CB, .080, .045, .28, P_ch, -.44, cb, p=2.4, n=8, det=0)
    envase(CA, .080, .045, .28, P_ch, -.35, cb, p=2.4, n=8, det=0)
    envase(IT, .060, .030, .17, P_tubo, -.12, cb, p=2.4, det=0)
    envase(IT, .060, .030, .17, P_tubo, -.05, cb, p=2.4, det=0)
    envase(C2, .085, .030, .115, P_caja, .07, cb, p=10, det=0)
    envase(C1, .085, .030, .115, P_caja, .17, cb, p=10, det=0)
    envase(C3, .085, .030, .115, P_caja, .27, cb, p=10, det=0)
    envase(IJ, .075, .045, .04, P_jab, .40, cb, p=10, det=0)
    K.vista('izq', (-.7, -.6, .3), (-.3, 0, .14), 35)
    K.vista('centro', (0, -.7, .3), (0, 0, .12), 35)
    K.vista('der', (.7, -.6, .3), (.25, 0, .1), 35)
