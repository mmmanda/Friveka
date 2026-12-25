# Banco de plaza clásico: listones de madera curvados en asiento y respaldo sobre tres pies de fundición negra; apoyabrazos con voluta en las puntas.
from kit import *

class Lejos(int):
    """detalle=Lejos(2): la pieza se dibuja SOLO en el nivel lejano (el taller pregunta detalle >= nivel)"""
    def __ge__(s, nivel): return nivel == 2

def modelo(K):
    maderas = [K.madera(c, eje='X', brillo=.40) for c in (0x6b4a2f, 0x74512f, 0x65452d, 0x6f4c33)]
    hierro = K.pintura(0x2f3136, brillo=.44, desgaste=.35, grano=.6)
    acero = K.pintura(0x66655f, brillo=.36, metalica=.35, desgaste=.6, grano=.2)
    def testa(m):
        """las puntas de cada listón muestran el corte de la madera (más oscuro, con anillos), no la veta del largo"""
        N = K.M[m]['N']; d = K.M[m]['d']; x = N.mat('ABSOLUTE', N.xyz(N.pos())[0]); fin = N.rango(x, 1.1575, 1.1585)
        an = N.onda(52, 'X', 4, 2, N.coord((1, 1, 1)), tipo='RINGS'); col = N.rampa(an, [(.3, lin(0x432c1b)), (.7, lin(0x6b4e34))]); d['color'] = N.mezcla(fin, d['color'], col); return m
    maderas = [testa(m) for m in maderas]
    N = K.M[hierro]['N']; d = K.M[hierro]['d']; P = N.xyz(N.pos()) # pintura gastada donde se apoyan las manos (parte alta del apoyabrazos)
    apoyo = N.mat('MULTIPLY', N.mat('MULTIPLY', N.rango(N.mat('ABSOLUTE', P[0]), 1.17, 1.174), N.rango(P[2], .655, .672)), N.mat('MULTIPLY', N.rango(P[1], -.30, -.14), N.rango(P[1], .02, .14, 1, 0)))
    d['color'] = N.mezcla(N.mat('MULTIPLY', apoyo, N.rango(N.ruido(38, 4, .65, 0, N.pos()), .38, .66, .1, .7)), d['color'], lin(0x6a6660))
    EY, EZ = 1.035, 1.018 # ajuste fino a las medidas de la ficha

    # ---------- herramientas propias (todo el perfil se dibuja en el plano YZ) ----------
    def densa(P, n=20): return suave([(a * EY, b * EZ, c, d) for a, b, c, d in P], n) # puntos (y, z, ancho, medio espesor)
    def aligerar(D, tol):
        """deja solo los puntos que hacen falta para seguir la curva con error menor a tol"""
        def r(a, b):
            if b - a < 2: return []
            A, B = Vector(D[a][:2]), Vector(D[b][:2]); u = B - A; L = u.length; m, q = 0, a
            for i in range(a + 1, b):
                w = Vector(D[i][:2]) - A; d = abs(u.x * w.y - u.y * w.x) / L if L > 1e-6 else w.length
                if d > m: m, q = d, i
            return r(a, q) + [q] + r(q, b) if m > tol else []
        return [D[0]] + [D[i] for i in r(0, len(D) - 1)] + [D[-1]]
    def tang(C): return [(Vector(C[min(i + 1, len(C) - 1)][:2]) - Vector(C[max(i - 1, 0)][:2])).normalized() for i in range(len(C))]
    def cinta(P, x, tol=.0019, lados=6, punta=(1, 1), dens=1, tapas=True, **kw):
        """barra fundida de ancho variable que sigue la curva P; punta = remate redondeado al (inicio, final)"""
        C = aligerar(densa(P), tol)
        for q, (a, b) in enumerate(((0, 1), (-1, -2))): # extremos redondeados
            if punta[q]:
                e = C[a]; d = (Vector(e[:2]) - Vector(C[b][:2])).normalized() * e[2] * .32; n = (e[0] + d.x, e[1] + d.y, e[2] * .5, e[3] * .8); C = [n] + C if q == 0 else C + [n]
        T = tang(C); V, F, U = [], [], []; s = lados; L = [0]
        for a, b in zip(C, C[1:]): L.append(L[-1] + hypot(b[0] - a[0], b[1] - a[1]))
        for (y, z, w, t), d in zip(C, T):
            w /= 2; sec = [(t, -w * .62), (0, -w), (-t, -w * .62), (-t, w * .62), (0, w), (t, w * .62)] if s == 6 else [(t * 1.1, 0), (0, -w), (-t * 1.1, 0), (0, w)]
            V += [(a, y - d.y * b, max(0, z + d.x * b)) for a, b in sec]
        per = [0]; w, t = C[len(C) // 2][2] / 2, C[len(C) // 2][3]; ref = V[len(C) // 2 * s:][:s]
        for q in range(s): per.append(per[-1] + (Vector(ref[(q + 1) % s]) - Vector(ref[q])).length)
        for i in range(len(C) - 1):
            for q in range(s): r = (q + 1) % s; F.append((i * s + q, i * s + r, (i + 1) * s + r, (i + 1) * s + q)); U.append([(per[q], L[i]), (per[q + 1], L[i]), (per[q + 1], L[i + 1]), (per[q], L[i + 1])])
        for i, cara in (((0, range(s)), (len(C) - 1, range(s))) if tapas else ()):
            cara = list(cara) if i else list(cara)[::-1]; F.append([i * s + q for q in cara]); U.append([(V[j][0] + 5 + i, (V[j][1] - C[i][0]) * T[i].y * -1 + (V[j][2] - C[i][1]) * T[i].x + 5) for j in F[-1]])
        print(kw.get('nombre'), len(C) - 1, 'tramos'); return K.pieza(V, F, hierro, (x, 0, 0), uvs=U, uv=dens, suave=100, **{'detalle': 1, **kw})
    def nervio(P, x, r=.0045, lados=(1, -1), desde=0, hasta=1):
        """cordón en relieve a lo largo de la pieza fundida (horneado)"""
        D = densa(P, 8); D = D[int(desde * len(D)):max(2, int(hasta * len(D)))]
        for q in lados: K.solo_relieve(K.cano([(x + q * (d[3] - .0015), d[0], d[1]) for d in D], r, hierro, seg=8, arriba=(1, 0, 0), nombre='nervio'))

    # ---------- pie de fundición: respaldo + asiento + pata delantera en una sola curva ----------
    XP, XB = 1.147, 1.179 # plano de los pies y de los apoyabrazos
    t = .018
    cuerpo = [(-.283, .014, .040, .023), (-.245, .034, .028, .019), (-.212, .092, .027, t), (-.207, .165, .029, t), (-.230, .24, .035, t), (-.254, .305, .042, t), (-.252, .357, .044, t), (-.215, .389, .040, t), (-.150, .394, .036, t),
              (-.055, .386, .035, t), (.040, .377, .037, t), (.100, .386, .042, t), (.139, .428, .042, t), (.160, .50, .036, t), (.182, .60, .034, t), (.205, .70, .032, t), (.232, .795, .029, t), (.268, .868, .024, t)]
    trasera = [(.128, .418, .046, .016), (.152, .345, .040, .0165), (.186, .255, .032, .0165), (.206, .165, .028, .0165), (.212, .092, .027, .017), (.245, .034, .028, .019), (.283, .014, .040, .023)]
    arco = [(-.208, .150, .022, .012), (-.180, .222, .019, .012), (-.115, .298, .018, .012), (-.015, .345, .020, .012), (.085, .306, .018, .012), (.160, .226, .019, .012), (.203, .150, .022, .012)]
    otros = [((-XP, 0, 0), 0), ((-2 * XP, 0, 0), 0)]
    K.copias(cinta(cuerpo, XP, .0022, nombre='pie'), otros); K.copias(cinta(trasera, XP, punta=(0, 1), nombre='pata'), otros); K.copias(cinta(arco, XP, .0027, 4, (0, 0), tapas=False, nombre='arco'), otros)

    nervio(cuerpo, XP, desde=.06, hasta=.97); nervio(trasera, XP, desde=.12, hasta=.88)

    # ---------- apoyabrazos: se atornilla por fuera al respaldo y a la pata ----------
    brazo = [(.196, .640, .034, .016), (.120, .654, .028, .018), (.010, .660, .027, .019), (-.110, .660, .027, .019), (-.205, .643, .028, .019), (-.264, .600, .029, .019), (-.283, .540, .029, .018), (-.268, .480, .028, .017), (-.245, .425, .028, .016), (-.240, .37, .030, .016), (-.248, .315, .034, .016)]
    voluta = [(-.262, .475, .020, .011), (-.205, .515, .018, .011), (-.150, .575, .017, .011), (-.085, .620, .018, .011), (-.020, .622, .017, .011), (.018, .592, .016, .011), (.012, .556, .015, .011), (-.020, .545, .014, .011), (-.036, .566, .014, .011), (-.022, .582, .017, .011)]
    K.espejo(cinta(brazo, XB, nombre='brazo')); K.espejo(cinta(voluta, XB, .0018, 4, (0, 1), nombre='voluta'))
    nervio(brazo, XB, desde=.1, hasta=.93)
    for y, z in ((.186, .641), (-.246, .325)): K.solo_relieve(K.torno([(.0105, -.002), (.009, .002), (.0055, .0038), (0, .0042)], (XB + .0165, y, z), acero, 10, rot=(0, 90, 0), nombre='bulon')); K.solo_relieve(K.torno([(.0105, -.002), (.009, .002), (.0055, .0038), (0, .0042)], (-XB - .0165, y, z), acero, 10, rot=(0, -90, 0), nombre='bulon_i'))
    # tensor de hierro redondo que une los tres pies bajo el asiento
    K.cano([(-XP, -.015 * EY, .345 * EZ), (XP, -.015 * EY, .345 * EZ)], .0085, hierro, seg=5, tapas=False, nombre='tensor', detalle=1, suave=100, uv=.6)

    # ---------- listones ----------
    A, E = .062, .027; LARGO = 2 * 1.161
    D = densa(cuerpo, 40); T = tang(D); con = [(d[0] - q.y * (d[2] / 2 - .0015), d[1] + q.x * (d[2] / 2 - .0015)) for d, q in zip(D, T)]; S = [0]
    for a, b in zip(con, con[1:]): S.append(S[-1] + hypot(b[0] - a[0], b[1] - a[1]))
    def en(s): i = next(k for k, q in enumerate(S) if q >= s); a, b = con[max(0, i - 8)], con[min(len(con) - 1, i + 8)]; return con[i][0], con[i][1], atan2(b[1] - a[1], b[0] - a[0])
    s0 = next(q for q, d, c in zip(S, T, con) if c[1] > .2 and degrees_(d) < 40); s1 = S[-1] - A / 2 - .002
    crease = next(q for q, d, c in zip(S, T, con) if c[0] > .05 and degrees_(d) > 40)
    NA, NR = 5, 6
    pa = (crease - .062 - s0) / (NA - 1); pr = (s1 - crease - .052) / (NR - 1); lug = [en(s0 + pa * i) for i in range(NA)] + [en(crease + .052 + pr * i) for i in range(NR)]
    print('paso asiento %.3f respaldo %.3f' % (pa, pr), [(round(a, 3), round(b, 3), round(math.degrees(c))) for a, b, c in lug])
    def liston(nombre, y, z, a, madera):
        r = .0065; h = A / 2; q = [(h, 0), (h, E - r), (h - r, E), (r - h, E), (-h, E - r), (-h, 0)]
        n = len(q); X = LARGO / 2; V = [(x, *p) for x in (-X, X) for p in q]; per = [0]
        for i in range(n): per.append(per[-1] + hypot(q[(i + 1) % n][0] - q[i][0], q[(i + 1) % n][1] - q[i][1]))
        F = [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]; k = .5 # la veta va a lo largo: ahí alcanza con la mitad de textura
        U = [[(-X * k, per[i]), (X * k, per[i]), (X * k, per[i + 1]), (-X * k, per[i + 1])] for i in range(n)]; F = [f[::-1] for f in F]; U = [u[::-1] for u in U]
        F += [tuple(range(n))[::-1], tuple(range(n, 2 * n))]; U += [[(q[i % n][0] + 6, q[i % n][1] + s_) for i in F[-2 + s_]] for s_ in (0, 1)]
        return K.pieza(V, F, madera, (0, y, z), (math.degrees(a), 0, 0), uvs=U, nombre=nombre, suave=55, detalle=1)
    def M(L): return Matrix.Translation((0, L[0], L[1])) @ Matrix.Rotation(L[2], 4, 'X')
    base = [2, 3, 6, 9]; hechos = {b: liston('liston%d' % b, *lug[b], maderas[k]) for k, b in enumerate(base)}; orden = [9, 6, 2, 3, 9, 2, 6, 3, 2, 9, 6]
    for i, L in enumerate(lug):
        if i in hechos: continue
        b = orden[i]; m = M(L) @ Matrix.Rotation(pi * (i % 2), 4, 'Z') @ M(lug[b]).inverted(); K.copias(hechos[b], [(tuple(m.to_translation()), tuple(math.degrees(q) for q in m.to_euler('XYZ')))])
    # bulones de cabeza redonda embutidos en cada listón (horneados)
    for b in base:
        for x in (-XP, 0, XP):
            m = M(lug[b]) @ Matrix.Translation((x, 0, E - .0006)); K.solo_relieve(K.torno([(.0095, 0), (.0085, .0018), (.005, .0032), (0, .0036)], tuple(m.to_translation()), acero, 12, rot=(math.degrees(lug[b][2]), 0, 0), nombre='bulon_liston'))

    # ---------- nivel lejano dibujado a mano (238 triángulos): barras de tres caras y listones simples, por dentro de las piezas de cerca ----------
    far = Lejos(2)
    def sin_hornear(o):
        """la pieza lejana no entra en la versión de origen del horneado: se pinta con lo que tiene la de cerca y no le deja manchas"""
        K.version_alta(o, K.pieza([(0, 0, -3), (.001, 0, -3), (0, .001, -3)], [(0, 1, 2)], hierro, nombre='nada')); return o
    def barra(P, x, lado=1, caras=(0, 1, 2), nombre='lejos'):
        C = [(a * EY, b * EZ, w / 2 - .002, t - .003) for a, b, w, t in P]; T = tang(C); V, F, U, L = [], [], [], [0]
        for a, b in zip(C, C[1:]): L.append(L[-1] + hypot(b[0] - a[0], b[1] - a[1]))
        for (y, z, w, t), d in zip(C, T): V += [(a, y - d.y * b * lado, max(.002, z + d.x * b * lado)) for a, b in ((-t, w), (t, w), (0, -w))]
        for i in range(len(C) - 1):
            for q in caras:
                r = (q + 1) % 3; f = (i * 3 + q, i * 3 + r, i * 3 + 3 + r, i * 3 + 3 + q); u = [(q * .035, L[i]), (q * .035 + .035, L[i]), (q * .035 + .035, L[i + 1]), (q * .035, L[i + 1])]
                if lado < 0: f, u = f[::-1], u[::-1]
                F.append(f); U.append(u)
        return sin_hornear(K.pieza(V, F, hierro, (x, 0, 0), uvs=U, uv=.5, suave=30, nombre=nombre, detalle=far))
    K.copias(barra([(-.290, .012, .030, .021), (-.212, .110, .032, .020), (-.228, .235, .036, .020), (-.254, .365, .044, .020)], XP), otros)
    K.copias(barra([(.135, .420, .046, .019), (.210, .125, .034, .019), (.290, .012, .024, .021)], XP), otros)
    K.copias(barra([(.142, .440, .040, .019), (.262, .862, .030, .019)], XP), otros)
    K.espejo(barra([(.196, .640, .034, .018), (-.215, .650, .032, .020), (-.281, .540, .032, .020), (-.244, .350, .034, .018)], XB, -1))
    def liston_lejos(y, z, a, sec):
        n = len(sec); X = LARGO / 2 - .002; V = [(x, *p) for x in (-X, X) for p in sec]; F = [((i + 1) % n, (i + 1) % n + n, i + n, i) for i in range(n)]; U = [[(-X * .5, i * .05 + .05), (X * .5, i * .05 + .05), (X * .5, i * .05), (-X * .5, i * .05)] for i in range(n)]
        F += [tuple(range(n))[::-1], tuple(range(n, 2 * n))]; U += [[(sec[i % n][0] + 6, sec[i % n][1] + s_) for i in F[-2 + s_]] for s_ in (0, 1)]
        return sin_hornear(K.pieza(V, F, maderas[0], (0, y, z), (math.degrees(a), 0, 0), uvs=U, uv=.5, suave=30, nombre='liston_lejos', detalle=far))
    h = A / 2 - .002 # un único listón lejano (prisma de 3 caras), horneado sobre uno de cerca que sí es pieza base
    o = liston_lejos(*lug[2], [(h, E - .002), (-h, E - .002), (0, .001)])
    for i, L in enumerate(lug):
        if i != 2: m = M(L) @ M(lug[2]).inverted(); K.copias(o, [(tuple(m.to_translation()), tuple(math.degrees(q) for q in m.to_euler('XYZ')))])
    K.vista('costado', (2.6, -.9, .75), (.9, 0, .45), 30)
    K.vista('asiento', (.45, -1.0, 1.15), (.95, 0, .5), 40)
    K.vista('perfil', (3.2, 0, .5), (0, 0, .45), 20)
    K.vista('atras', (1.9, 1.3, .8), (.85, .1, .45), 38)

def degrees_(d): return math.degrees(atan2(d.y, d.x))
