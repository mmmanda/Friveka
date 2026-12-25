"""Taller de modelos de Friveka.
Cada modelo es un archivo src/<id>.py con una función modelo(K). El kit arma las piezas, las desenvuelve,
hornea las texturas (color+sombra propia, relieve, rugosidad/metal/brillo) y genera los niveles de detalle.
Ejes en Blender: X = ancho (derecha), -Y = frente, Z = arriba. Unidades: metros. Origen: centro de la base, en el piso."""
import bpy, bmesh, math, os, json, random, hashlib
import numpy as np
from mathutils import Vector, Matrix, Euler
from math import pi, sin, cos, tan, sqrt, radians, atan2, hypot

# ---------- utilidades ----------
def lin(c):
    """hex sRGB o tupla sRGB 0..1 -> lineal"""
    if isinstance(c, int): c = ((c >> 16 & 255) / 255, (c >> 8 & 255) / 255, (c & 255) / 255)
    return tuple((v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4) for v in c[:3])
def mezcla(a, b, t): return tuple(a[i] * (1 - t) + b[i] * t for i in range(len(a)))
def rrect(w, d, r, n=6, cx=0, cy=0):
    """rectángulo redondeado 2D (antihorario). r puede ser un número o 4 radios (sup-der, sup-izq, inf-izq, inf-der)"""
    R = (r,) * 4 if not hasattr(r, '__len__') else tuple(r); out = []
    for k, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        q = min(R[k], w / 2 - 1e-5, d / 2 - 1e-5); ox, oy = sx * (w / 2 - q), sy * (d / 2 - q)
        if q < 1e-4: out.append((cx + sx * w / 2, cy + sy * d / 2)); continue
        for i in range(n + 1): a = pi / 2 * (k + i / n); out.append((cx + ox + q * cos(a), cy + oy + q * sin(a)))
    return out
def circ(r, n=24, cx=0, cy=0, a0=0, a1=2 * pi):
    f = abs(a1 - a0 - 2 * pi) < 1e-6; return [(cx + r * cos(a0 + (a1 - a0) * i / (n if f else n - 1)), cy + r * sin(a0 + (a1 - a0) * i / (n if f else n - 1))) for i in range(n)]
def bezier(p, n=16):
    """curva de Bézier de cualquier grado por puntos de control"""
    P = [Vector(q) for q in p]; out = []
    for i in range(n + 1):
        t = i / n; Q = P[:]
        while len(Q) > 1: Q = [Q[k].lerp(Q[k + 1], t) for k in range(len(Q) - 1)]
        out.append(tuple(Q[0]))
    return out
def suave(p, n=6, cerrada=False):
    """curva suave (Catmull-Rom) que pasa por todos los puntos"""
    P = [Vector(q) for q in p]; m = len(P); out = []
    for i in range(m if cerrada else m - 1):
        a = P[(i - 1) % m] if cerrada or i > 0 else P[0] * 2 - P[1]; b = P[i]; c = P[(i + 1) % m]; d = P[(i + 2) % m] if cerrada or i + 2 < m else P[-1] * 2 - P[-2]
        for k in range(n):
            t = k / n; out.append(tuple(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    if not cerrada: out.append(tuple(P[-1]))
    return out
def curvar(p, r, n=5, cerrada=False):
    """polilínea 3D con codos redondeados de radio r (para caños doblados)"""
    P = [Vector(q) for q in p]; m = len(P); out = []
    for i in range(m):
        if not cerrada and i in (0, m - 1): out.append(tuple(P[i])); continue
        a, b, c = P[i - 1], P[i], P[(i + 1) % m]; u, v = (a - b), (c - b); lu, lv = u.length, v.length; u.normalize(); v.normalize(); ang = u.angle(v)
        if ang > pi - .02 or r <= 0: out.append(tuple(b)); continue
        rr = r[i] if hasattr(r, '__len__') else r; t = min(rr / tan(ang / 2), lu * .49, lv * .49); rr = t * tan(ang / 2); bis = (u + v).normalized(); ctr = b + bis * (rr / sin(ang / 2)); s, e = b + u * t - ctr, b + v * t - ctr
        th = s.angle(e); ax = s.cross(e).normalized()
        for k in range(n + 1): out.append(tuple(ctr + Matrix.Rotation(th * k / n, 3, ax) @ s))
    return out

# ---------- materiales ----------
class Nodos:
    """atajos para armar materiales por nodos. Las entradas aceptan números, tuplas o salidas de otros nodos."""
    def __init__(s, mat): s.m = mat; s.nt = mat.node_tree; s.nt.nodes.clear(); s._c = None
    def n(s, t, **kw):
        q = s.nt.nodes.new('ShaderNode' + t)
        for k, v in kw.items(): setattr(q, k, v)
        return q
    def put(s, sock, v):
        if v is None: return
        if isinstance(v, bpy.types.NodeSocket): s.nt.links.new(v, sock)
        elif hasattr(v, '__len__'):
            v = tuple(v)
            if sock.type == 'RGBA' and len(v) == 3: v = v + (1,)
            sock.default_value = v if sock.type in ('RGBA', 'VECTOR', 'ROTATION') else v[0]
        else: sock.default_value = (v,) * 3 if sock.type == 'VECTOR' else (v, v, v, 1) if sock.type == 'RGBA' else v
    def coord(s, esc=(1, 1, 1), rot=(0, 0, 0), off=(0, 0, 0)):
        """coordenadas propias de cada pieza, en metros (siguen a la pieza aunque esté rotada)"""
        if s._c is None: s._c = s.n('Attribute', attribute_name='kxyz').outputs['Vector']
        if esc == (1, 1, 1) and rot == (0, 0, 0) and off == (0, 0, 0): return s._c
        q = s.n('Mapping'); s.put(q.inputs['Vector'], s._c); q.inputs['Scale'].default_value = esc if hasattr(esc, '__len__') else (esc,) * 3; q.inputs['Rotation'].default_value = rot; q.inputs['Location'].default_value = off; return q.outputs[0]
    def pos(s): return s.n('NewGeometry').outputs['Position']
    def ruido(s, esc, det=3, rug=.5, dist=0, vec=None):
        q = s.n('TexNoise'); s.put(q.inputs['Vector'], vec or s.coord()); q.inputs['Scale'].default_value = esc; q.inputs['Detail'].default_value = det; q.inputs['Roughness'].default_value = rug; q.inputs['Distortion'].default_value = dist; return q.outputs[0]
    def celdas(s, esc, rasgo='F1', vec=None, azar=1, sal='Distance'):
        q = s.n('TexVoronoi', feature=rasgo); s.put(q.inputs['Vector'], vec or s.coord()); q.inputs['Scale'].default_value = esc; q.inputs['Randomness'].default_value = azar; return q.outputs[sal]
    def onda(s, esc, eje='X', dist=0, det=2, vec=None, tipo='BANDS', perfil='SIN', desc=1):
        q = s.n('TexWave', wave_type=tipo, wave_profile=perfil)
        if tipo == 'BANDS': q.bands_direction = eje
        else: q.rings_direction = eje
        s.put(q.inputs['Vector'], vec or s.coord()); q.inputs['Scale'].default_value = esc; q.inputs['Distortion'].default_value = dist; q.inputs['Detail'].default_value = det; q.inputs['Detail Scale'].default_value = desc; return q.outputs['Factor' if 'Factor' in q.outputs else 'Fac']
    def ladrillo(s, esc, a, b, junta, fug=.02, bw=.5, rh=.25, vec=None, desfase=.5):
        q = s.n('TexBrick'); q.offset = desfase; s.put(q.inputs['Vector'], vec or s.coord()); s.put(q.inputs['Color1'], a); s.put(q.inputs['Color2'], b); s.put(q.inputs['Mortar'], junta); q.inputs['Scale'].default_value = esc; q.inputs['Mortar Size'].default_value = fug; q.inputs['Brick Width'].default_value = bw; q.inputs['Row Height'].default_value = rh; return q.outputs[0], q.outputs[1]
    def rampa(s, f, puntos, tipo='LINEAR'):
        """puntos: [(pos, color|número), …]"""
        q = s.n('ValToRGB'); q.color_ramp.interpolation = tipo; s.put(q.inputs[0], f); e = q.color_ramp.elements
        while len(e) < len(puntos): e.new(.5)
        for k, (p, c) in enumerate(puntos): e[k].position = p; e[k].color = (tuple(c) + (1,))[:4] if hasattr(c, '__len__') else (c, c, c, 1)
        return q.outputs[0]
    def mat(s, op, a, b=None, c=None, lim=False):
        q = s.n('Math', operation=op, use_clamp=lim); s.put(q.inputs[0], a); s.put(q.inputs[1], b); s.put(q.inputs[2], c); return q.outputs[0]
    def rango(s, v, a, b, c=0, d=1): q = s.n('MapRange'); s.put(q.inputs[0], v); [s.put(q.inputs[1 + i], x) for i, x in enumerate((a, b, c, d))]; return q.outputs[0]
    def mezcla(s, f, a, b, modo='MIX'):
        q = s.n('Mix', data_type='RGBA', blend_type=modo); q.clamp_factor = True; I = [i for i in q.inputs if i.enabled]; s.put(I[0], f); s.put(I[1], a); s.put(I[2], b); return [o for o in q.outputs if o.enabled][0]
    def xyz(s, v=None): q = s.n('SeparateXYZ'); s.put(q.inputs[0], v or s.coord()); return q.outputs
    def vec(s, x, y, z): q = s.n('CombineXYZ'); [s.put(q.inputs[i], a) for i, a in enumerate((x, y, z))]; return q.outputs[0]
    def borde(s, r=.004):
        """máscara 0..1 de cantos vivos (desgaste)"""
        b = s.n('Bevel'); b.samples = 6; b.inputs['Radius'].default_value = r; g = s.n('NewGeometry'); d = s.n('VectorMath', operation='DOT_PRODUCT'); s.nt.links.new(b.outputs[0], d.inputs[0]); s.nt.links.new(g.outputs['True Normal'], d.inputs[1]); return s.rango(d.outputs['Value'], .995, .86)
    def imagen(s, img, vec, ext='CLIP'): q = s.n('TexImage'); q.image = img; q.extension = ext; q.interpolation = 'Cubic'; s.put(q.inputs[0], vec); return q.outputs
    def uv(s): q = s.n('UVMap'); q.uv_map = 'cartel'; return q.outputs[0]

class Kit:
    def __init__(k, id, ficha, out, rapido=False):
        k.id = id; k.ficha = ficha; k.out = out; k.rapido = rapido; k.P = {}; k.M = {}; k.sub = 'base'; k.vistas = []; k.piso = ficha.get('apoyo', 'piso'); k.rng = random.Random(id); k.lods = None; k.ao = None; k.fuerza_ao = .8; k.jaula = .006
        bpy.ops.wm.read_factory_settings(use_empty=True); k.sc = bpy.context.scene; k.sc.world = bpy.data.worlds.new('w'); k.col = k.sc.collection

    # ---- materiales: cada uno define color, rug (rugosidad), metal, luz (brillo propio), tinte (0..1: zona que toma el color del lugar), relieve ----
    def material(k, nombre, fn):
        """material a medida: fn(N) devuelve dict(color=, rug=, metal=, luz=, tinte=, relieve=, prof=)"""
        if nombre in k.M: return nombre
        m = bpy.data.materials.new(nombre); m.use_nodes = True; N = Nodos(m); d = dict(color=(.5, .5, .5), rug=.6, metal=0, luz=0, tinte=0, relieve=None, prof=.001); d.update(fn(N)); k.M[nombre] = dict(m=m, N=N, d=d); return nombre
    def _id(k, *a): return hashlib.md5(repr(a).encode()).hexdigest()[:8]
    def madera(k, c=0x9a6a3c, eje='X', veta=1, brillo=.45, tinte=0, listones=0):
        """madera con veta a lo largo del eje de la pieza. listones: ancho de tabla en m (0 = pieza entera)"""
        def f(N):
            a = lin(c); E = {'X': (1.3, 16, 16), 'Y': (16, 1.3, 16), 'Z': (16, 16, 1.3)}[eje]; v = N.coord(E); tono = 0
            if listones:
                o = N.xyz(); t = N.mat('FLOOR', N.mat('DIVIDE', o[1 if eje == 'X' else 0], listones)); w = N.n('TexWhiteNoise', noise_dimensions='1D'); N.put(w.inputs[1], t); tono = w.outputs[0]; v = N.coord(E); q = N.n('VectorMath', operation='ADD'); N.put(q.inputs[0], v); N.put(q.inputs[1], N.vec(N.mat('MULTIPLY', tono, 37), N.mat('MULTIPLY', tono, 91), N.mat('MULTIPLY', tono, 17))); v = q.outputs[0]
            g = N.ruido(1.1, 5, .62, 1.6, v); fina = N.ruido(5.5, 4, .7, .4, v); poro = N.ruido(14, 2, .6, 0, v)
            col = N.rampa(g, [(.28, mezcla(a, (0, 0, 0), .42)), (.44, mezcla(a, (0, 0, 0), .16)), (.56, a), (.72, mezcla(a, (1, .86, .62), .22))]); col = N.mezcla(.5 * veta, col, N.rampa(fina, [(.35, mezcla(a, (0, 0, 0), .35)), (.6, mezcla(a, (1, .9, .7), .1))])); col = N.mezcla(N.rango(poro, .62, .74, 0, .45 * veta), col, mezcla(a, (0, 0, 0), .6))
            if listones: col = N.mezcla(.5, col, N.mezcla(tono, mezcla(a, (0, 0, 0), .28), mezcla(a, (1, .9, .7), .18)))
            col = N.mezcla(N.mat('MULTIPLY', N.borde(.003), .35), col, mezcla(a, (1, .9, .72), .45)); return dict(color=col, rug=N.rango(fina, .3, .7, brillo - .07, brillo + .13), tinte=tinte, relieve=N.mat('MULTIPLY', N.mat('ADD', fina, poro), .5), prof=.0006 * veta)
        return k.material('madera' + k._id(c, eje, veta, brillo, tinte, listones), f)
    def melamina(k, c=0xf1efea, brillo=.35, tinte=0): return k.pintura(c, brillo, tinte, desgaste=.25, grano=.2)
    def pintura(k, c=0x2b2d31, brillo=.4, tinte=0, desgaste=.5, grano=.5, metalica=0, suciedad=.25):
        """superficie pintada o laqueada (metal pintado, MDF laqueado, carrocería)"""
        def f(N):
            a = lin(c); r = N.ruido(7, 4, .6); r2 = N.ruido(60, 2, .5); col = N.mezcla(N.rango(r, .35, .7, 0, .16), a, mezcla(a, (0, 0, 0), .5)); L = max(a)
            col = N.mezcla(N.mat('MULTIPLY', N.borde(.003), .5 * desgaste), col, mezcla(a, (1, 1, 1), .35 if L > .05 else .22)); return dict(color=col, rug=N.rango(r, .3, .7, brillo - .05, brillo + .12), metal=metalica, tinte=tinte, relieve=r2, prof=.00025 * grano)
        return k.material('pintura' + k._id(c, brillo, tinte, desgaste, grano, metalica, suciedad), f)
    def plastico(k, c=0xe9e9e6, brillo=.42, tinte=0, textura=.5):
        """plástico inyectado con textura fina"""
        def f(N):
            a = lin(c); r = N.ruido(9, 3, .55); g = N.ruido(230, 1, .5); col = N.mezcla(N.rango(r, .35, .7, 0, .1), a, mezcla(a, (0, 0, 0), .45)); col = N.mezcla(N.mat('MULTIPLY', N.borde(.003), .28), col, mezcla(a, (1, 1, 1), .4)); return dict(color=col, rug=N.rango(r, .3, .7, brillo - .04, brillo + .12), tinte=tinte, relieve=g, prof=.0003 * textura)
        return k.material('plastico' + k._id(c, brillo, tinte, textura), f)
    def metal(k, tipo='acero', c=None, eje='X', brillo=None):
        """acero (cepillado) | cromo | aluminio | hierro (fundido oscuro) | dorado | cobre | galvanizado"""
        base = dict(acero=(0xc4c7ca, .34), cromo=(0xdfe2e6, .1), aluminio=(0xcfd2d5, .42), hierro=(0x53565a, .55), dorado=(0xd9ae55, .25), cobre=(0xc27b52, .3), galvanizado=(0xaab0b4, .5))[tipo]
        def f(N):
            a = lin(c if c is not None else base[0]); rg = brillo if brillo is not None else base[1]; E = {'X': (2, 160, 160), 'Y': (160, 2, 160), 'Z': (160, 160, 2)}[eje]; cep = N.ruido(1, 3, .6, 0, N.coord(E)); man = N.ruido(6, 4, .6)
            am = dict(acero=.12, cromo=.02, aluminio=.08, hierro=.15, dorado=.05, cobre=.1, galvanizado=.12)[tipo]; col = N.mezcla(N.rango(man, .3, .75, 0, .22), a, mezcla(a, (0, 0, 0), .45)); col = N.mezcla(N.rango(cep, .3, .7, 0, am * 2), col, mezcla(a, (0, 0, 0), .4))
            if tipo == 'galvanizado': col = N.mezcla(.35, col, N.rampa(N.celdas(28, sal='Color'), [(0, mezcla(a, (0, 0, 0), .35)), (1, mezcla(a, (1, 1, 1), .3))]))
            return dict(color=col, rug=N.mat('ADD', N.rango(man, .3, .7, rg - .04, rg + .1), N.rango(cep, .3, .7, 0, am), lim=True), metal=1, relieve=cep if tipo in ('acero', 'aluminio') else man, prof=.00015 if tipo != 'hierro' else .0008)
        return k.material('metal' + k._id(tipo, c, eje, brillo), f)
    def tela(k, c=0x3b6ea5, trama=520, tinte=0, arrugas=.5):
        """tapizado: trama visible, pelusa y arrugas suaves"""
        def f(N):
            a = lin(c); v = N.coord(); w1 = N.onda(trama / 20, 'X', .6, 1, v); w2 = N.onda(trama / 20, 'Z', .6, 1, v); w3 = N.onda(trama / 20, 'Y', .6, 1, v); w = N.mat('MULTIPLY', N.mat('ADD', N.mat('ADD', w1, w2), w3), .333); m = N.ruido(5, 4, .6); ar = N.ruido(9, 3, .5, 1.2)
            col = N.mezcla(N.rango(w, .25, .75, .32, 0), a, mezcla(a, (0, 0, 0), .55)); col = N.mezcla(N.rango(m, .35, .7, 0, .2), col, mezcla(a, (1, 1, 1), .25)); h = N.mat('ADD', N.mat('MULTIPLY', w, .25), N.mat('MULTIPLY', ar, 2.2 * arrugas)); return dict(color=col, rug=.92, tinte=tinte, relieve=h, prof=.0022)
        return k.material('tela' + k._id(c, trama, tinte, arrugas), f)
    def cuero(k, c=0x5b3a26, tinte=0, brillo=.42):
        def f(N):
            a = lin(c); cel = N.celdas(210, 'DISTANCE_TO_EDGE'); m = N.ruido(8, 4, .6); ar = N.ruido(11, 3, .55, 1.4); col = N.mezcla(N.rango(cel, 0, .12, .45, 0), a, mezcla(a, (0, 0, 0), .5)); col = N.mezcla(N.rango(m, .35, .7, 0, .2), col, mezcla(a, (1, .9, .8), .22)); col = N.mezcla(N.mat('MULTIPLY', N.borde(.005), .3), col, mezcla(a, (1, .9, .8), .35)); return dict(color=col, rug=N.rango(m, .3, .7, brillo - .05, brillo + .15), tinte=tinte, relieve=N.mat('ADD', N.mat('MULTIPLY', N.rango(cel, 0, .1), .22), N.mat('MULTIPLY', ar, 1.6)), prof=.0016)
        return k.material('cuero' + k._id(c, tinte, brillo), f)
    def goma(k, c=0x1c1c1e): return k.material('goma' + k._id(c), lambda N: dict(color=N.mezcla(N.rango(N.ruido(12, 4), .35, .7, 0, .35), lin(c), mezcla(lin(c), (1, 1, 1), .12)), rug=.88, relieve=N.ruido(90, 2), prof=.0004))
    def ceramica(k, c=0xf6f6f3, tinte=0): return k.material('ceramica' + k._id(c, tinte), lambda N: dict(color=N.mezcla(N.rango(N.ruido(4, 3), .4, .7, 0, .06), lin(c), mezcla(lin(c), (0, 0, 0), .3)), rug=.12, tinte=tinte))
    def piedra(k, tipo='hormigon', c=None, tinte=0):
        """hormigon | granito | marmol | terrazo | revoque"""
        base = dict(hormigon=0xa9a7a1, granito=0x6d6a68, marmol=0xe9e6e0, terrazo=0xd9d4ca, revoque=0xd8d0c2)[tipo]
        def f(N):
            a = lin(c if c is not None else base); m = N.ruido(3, 6, .62); f_ = N.ruido(45, 4, .7); por = N.celdas(120)
            if tipo == 'hormigon': col = N.mezcla(N.rango(m, .3, .72, 0, .42), mezcla(a, (1, 1, 1), .12), mezcla(a, (0, 0, 0), .35)); col = N.mezcla(N.rango(por, 0, .16, .5, 0), col, mezcla(a, (0, 0, 0), .5)); return dict(color=col, rug=.88, tinte=tinte, relieve=N.mat('ADD', f_, N.rango(por, 0, .2, -.7, 0)), prof=.0014)
            if tipo == 'granito': q = N.celdas(95, sal='Color'); col = N.rampa(q, [(.18, mezcla(a, (0, 0, 0), .72)), (.4, a), (.62, mezcla(a, (1, 1, 1), .3)), (.86, mezcla(a, (1, .9, .85), .62))], 'CONSTANT'); return dict(color=N.mezcla(.35, col, a), rug=N.rango(m, .3, .7, .16, .3), tinte=tinte)
            if tipo == 'marmol': v = N.ruido(2.2, 8, .7, 2.6); col = N.rampa(v, [(.42, a), (.49, mezcla(a, (.25, .27, .3), .5)), (.53, a), (.7, mezcla(a, (.6, .55, .5), .2))]); return dict(color=col, rug=.16, tinte=tinte)
            if tipo == 'terrazo': d = N.celdas(34); q = N.celdas(34, sal='Color'); chip = N.rampa(q, [(.15, lin(0x6f5a4a)), (.4, lin(0xa8a196)), (.6, lin(0xf0ece4)), (.8, lin(0x4f5355))], 'CONSTANT'); col = N.mezcla(N.rango(d, .28, .34, 1, 0), a, chip); return dict(color=col, rug=.3, tinte=tinte)
            col = N.mezcla(N.rango(m, .3, .72, 0, .25), a, mezcla(a, (0, 0, 0), .3)); return dict(color=col, rug=.95, tinte=tinte, relieve=N.mat('ADD', N.mat('MULTIPLY', f_, 1.4), m), prof=.003)
        return k.material('piedra' + k._id(tipo, c, tinte), f)
    def hoja(k, c=0x3f7a34, c2=None, tinte=0, veta=1):
        """hoja/follaje: variación por hoja y nervadura suave"""
        def f(N):
            a = lin(c); b = lin(c2) if c2 is not None else mezcla(a, (.75, .85, .1), .28); m = N.ruido(3.5, 3, .6); f_ = N.ruido(26, 3, .6); col = N.mezcla(N.rango(m, .32, .7), a, b); col = N.mezcla(N.rango(f_, .4, .72, 0, .4 * veta), col, mezcla(a, (0, 0, 0), .5)); return dict(color=col, rug=.7, tinte=tinte, relieve=f_, prof=.002 * veta)
        return k.material('hoja' + k._id(c, c2, tinte, veta), f)
    def tierra(k, c=0x4a3526): return k.material('tierra' + k._id(c), lambda N: dict(color=N.mezcla(N.rango(N.ruido(40, 5, .7), .35, .7), mezcla(lin(c), (0, 0, 0), .5), mezcla(lin(c), (1, .8, .6), .22)), rug=1, relieve=N.ruido(38, 5, .7), prof=.008))
    def corteza(k, c=0x6a4a32): return k.material('corteza' + k._id(c), lambda N: (lambda g: dict(color=N.rampa(g, [(.3, mezcla(lin(c), (0, 0, 0), .62)), (.5, lin(c)), (.72, mezcla(lin(c), (1, .9, .75), .3))]), rug=.95, relieve=g, prof=.02))(N.ruido(9, 6, .68, .5, N.coord((1.6, 1.6, .32)))))
    def vidrio_opaco(k, c=0x10161c): return k.material('vidriop' + k._id(c), lambda N: dict(color=lin(c), rug=.04))
    def luz(k, c=0xfff1cf, fuerza=1, tinte=0): return k.material('luz' + k._id(c, fuerza, tinte), lambda N: dict(color=lin(c), rug=.4, luz=fuerza, tinte=tinte))
    def liso(k, c, rug=.6, metal=0, luz=0, tinte=0): return k.material('liso' + k._id(c, rug, metal, luz, tinte), lambda N: dict(color=lin(c), rug=rug, metal=metal, luz=luz, tinte=tinte))
    def vidrio(k, c=0xbfe0ee, opacidad=.25):
        """vidrio transparente real (va en malla aparte, sin textura)"""
        n = 'VIDRIO' + k._id(c, opacidad)
        if n not in k.M: m = bpy.data.materials.new(n); k.M[n] = dict(m=m, vidrio=(c, opacidad))
        return n
    def lamina(k, img, rug=.5, metal=0, luz=0, tinte=0, relieve=0):
        """material con una imagen PIL (etiquetas, pantallas, carteles). Usar en K.cartel o piezas con UV 'cartel' 0..1"""
        import PIL.Image; h = hashlib.md5(img.convert('RGB').resize((32, 32)).tobytes() + str((img.size, rug, luz)).encode()).hexdigest()[:8]; n = 'lamina' + h
        if n in k.M: return n
        p = os.path.join(k.out, n + '.png'); img.convert('RGB').save(p); bi = bpy.data.images.load(p); return k.material(n, lambda N: dict(color=N.imagen(bi, N.uv(), 'EXTEND')[0], rug=rug, metal=metal, luz=luz, tinte=tinte))

    # ---- piezas ----
    def pieza(k, verts, caras, mat, en=(0, 0, 0), rot=(0, 0, 0), nombre='p', suave=40, detalle=3, uv=1.0, uvs=None, cartel=None):
        """malla libre. rot en grados. detalle: último nivel en el que se ve (0 = solo de cerca … 3 = siempre). uv: densidad de textura relativa"""
        me = bpy.data.meshes.new(nombre); me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in caras]); me.validate(); return k._reg(me, mat, en, rot, nombre, suave, detalle, uv, uvs, cartel)
    def _reg(k, me, mat, en, rot, nombre, suave, detalle, uv, uvs=None, cartel=None):
        o = bpy.data.objects.new(nombre, me); k.col.objects.link(o); o.matrix_world = Matrix.Translation(en) @ Euler([radians(a) for a in rot]).to_matrix().to_4x4(); me.materials.append(k.M[mat]['m'])
        for q, d in (('UVMap', uvs), ('cartel', cartel)):
            if d is not None:
                l = me.uv_layers.new(name=q); buf = np.zeros(len(me.loops) * 2, 'f4'); i = 0
                for p in me.polygons:
                    for li, t in zip(p.loop_indices, d[p.index]): buf[2 * li:2 * li + 2] = t
                l.data.foreach_set('uv', buf)
        k.P[o.name] = dict(o=o, mat=mat, suave=suave, det=detalle, uv=uv, uvok=uvs is not None, sub=k.sub, cop=[], horno=False, alta=None); return o
    def caja(k, tam, en=(0, 0, 0), mat=None, r=.006, n=2, rot=(0, 0, 0), base=False, **kw):
        """caja con TODOS los cantos redondeados (r = radio, n = segmentos). en = centro (o centro de la base si base=True)"""
        x, y, z = (t / 2 for t in tam); zz = z if base else 0; v = [(sx * x, sy * y, sz * z + zz) for sz in (-1, 1) for sy in (-1, 1) for sx in (-1, 1)]
        o = k.pieza(v, [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)], mat, en, rot, **{'nombre': 'caja', **kw})
        if r > 0: k.biselar(o, min(r, min(tam) * .49), n)
        return o
    def biselar(k, o, r=.004, n=2, ang=30, pesos=False):
        b = o.modifiers.new('bisel', 'BEVEL'); b.width = r; b.segments = n; b.limit_method = 'ANGLE'; b.angle_limit = radians(ang); b.use_clamp_overlap = True; b.harden_normals = False; b.miter_outer = 'MITER_ARC' if n > 1 else 'MITER_SHARP'; return o
    def suavizar(k, o, nivel=2): s = o.modifiers.new('sub', 'SUBSURF'); s.levels = s.render_levels = nivel; return o
    def espesor(k, o, e, centro=0): s = o.modifiers.new('esp', 'SOLIDIFY'); s.thickness = e; s.offset = centro; s.use_even_offset = True; s.use_quality_normals = True; return o
    def cortar(k, o, *cort, modo='DIFFERENCE'):
        """resta (o UNION/INTERSECT) otras piezas; los cortantes se descartan"""
        for c in cort:
            for m in list(c.modifiers): k._aplicar(c); break
            b = o.modifiers.new('bool', 'BOOLEAN'); b.object = c; b.operation = modo; b.solver = 'EXACT'
        k._aplicar(o)
        for c in cort: k.P.pop(c.name); bpy.data.objects.remove(c)
        k.P[o.name]['uvok'] = False; return o
    def _aplicar(k, o):
        dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); o.modifiers.clear(); o.data = me; return o
    def extruir(k, poli, h, en=(0, 0, 0), mat=None, eje='Z', r=.004, n=2, huecos=(), **kw):
        """polígono 2D extruido h a lo largo de eje. Z: poli=(x,y) sube desde en. Y: poli=(x,z), va hacia +Y. X: poli=(y,z), va hacia +X. huecos: polígonos a restar. r: canto redondeado"""
        bm = bmesh.new(); T = {'Z': lambda a, b, c: (a, b, c), 'Y': lambda a, b, c: (a, c, b), 'X': lambda a, b, c: (c, a, b)}[eje]
        def aro(P, z): return [bm.verts.new(T(p[0], p[1], z)) for p in P]
        import mathutils.geometry as mg
        loops = [list(poli)] + [list(q) for q in huecos]; tri = mg.tessellate_polygon([[Vector((p[0], p[1], 0)) for p in L] for L in loops]); A = [v for L in loops for v in aro(L, 0)]; Bv = [v for L in loops for v in aro(L, h)]
        area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poli, poli[1:] + poli[:1]))
        if len(loops) == 1: bm.faces.new(A[::-1]); bm.faces.new(Bv)
        else:
            for t in tri: bm.faces.new([A[i] for i in t]); bm.faces.new([Bv[i] for i in t])
        i0 = 0
        for L in loops:
            m = len(L)
            for i in range(m): j = (i + 1) % m; bm.faces.new((A[i0 + i], A[i0 + j], Bv[i0 + j], Bv[i0 + i]))
            i0 += m
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        if len(loops) > 1: bmesh.ops.dissolve_limit(bm, angle_limit=.01, verts=bm.verts, edges=[e for e in bm.edges if len(e.link_faces) == 2 and abs(e.calc_face_angle(0)) < .01], delimit={'NORMAL'})
        me = bpy.data.meshes.new('ext'); bm.to_mesh(me); bm.free(); o = k._reg(me, mat, en, kw.pop('rot', (0, 0, 0)), kw.pop('nombre', 'ext'), kw.pop('suave', 40), kw.pop('detalle', 3), kw.pop('uv', 1.0))
        if r > 0: k.biselar(o, r, n, 50)
        return o
    def torno(k, perfil, en=(0, 0, 0), mat=None, seg=24, ang=360, r=0, n=2, **kw):
        """pieza torneada: perfil [(radio, z), …] de abajo hacia arriba, girado sobre Z"""
        f = ang >= 359.9; m = seg if f else seg + 1; V, F, U = [], [], []; pf = [tuple(p) for p in perfil]; L = [0]
        for a, b in zip(pf, pf[1:]): L.append(L[-1] + hypot(b[0] - a[0], b[1] - a[1]))
        ids = []
        for q, (rr, z) in enumerate(pf):
            if rr < 1e-5: ids.append([len(V)] * (m + 1)); V.append((0, 0, z)); continue
            ids.append([len(V) + (i % m) for i in range(m + 1)]); V += [(rr * cos(radians(ang) * i / seg), rr * sin(radians(ang) * i / seg), z) for i in range(m)]
        for q in range(len(pf) - 1):
            R = max(pf[q][0], pf[q + 1][0]) if max(pf[q][0], pf[q + 1][0]) > 0 else 1e-3
            for i in range(seg):
                a, b, c, d = ids[q][i], ids[q][i + 1], ids[q + 1][i + 1], ids[q + 1][i]; al = radians(ang) / seg * R; us = [(i * al, L[q]), ((i + 1) * al, L[q]), ((i + 1) * al, L[q + 1]), (i * al, L[q + 1])]; cara, u = [], []
                for vv, uu in zip((a, b, c, d), us):
                    if vv not in cara: cara.append(vv); u.append(uu)
                if len(cara) > 2: F.append(cara); U.append(u)
        for q, inv in ((0, 1), (len(pf) - 1, 0)):
            if f and pf[q][0] > 1e-4: ci = ids[q][:m]; F.append(ci[::-1] if inv else ci); U.append([(V[t][0] + 9, V[t][1] + 9 * (q + 1)) for t in F[-1]])
        o = k.pieza(V, F, mat, en, kw.pop('rot', (0, 0, 0)), uvs=U, **{'nombre': 'torno', **kw})
        if r > 0: k.biselar(o, r, n, 35)
        return o
    def cil(k, r, h, en=(0, 0, 0), mat=None, eje='Z', seg=20, r2=None, b=.002, n=1, **kw):
        """cilindro/cono: crece desde en a lo largo de eje. b = canto redondeado"""
        r2 = r if r2 is None else r2; b = min(b, h * .45, r * .45, r2 * .9 if r2 > 0 else 0); rot = kw.pop('rot', {'Z': (0, 0, 0), 'X': (0, 90, 0), 'Y': (-90, 0, 0)}[eje]); pf = [(r, 0), (r2, h)] if b <= 0 else [(r - b, 0)] + [(r - b + b * sin(pi / 2 * i / n), b - b * cos(pi / 2 * i / n)) for i in range(1, n + 1)] + [(r2 - b + b * cos(pi / 2 * i / n), h - b + b * sin(pi / 2 * i / n)) for i in range(n)] + [(r2 - b, h)]
        return k.torno(pf, en, mat, seg, rot=rot, **{'nombre': 'cil', **kw})
    def esfera(k, r, en=(0, 0, 0), mat=None, seg=20, ani=12, esc=(1, 1, 1), z0=-1, z1=1, **kw):
        """esfera o casquete (z0..z1 en -1..1), deformable con esc"""
        a0, a1 = math.asin(max(-1, z0)), math.asin(min(1, z1)); o = k.torno([(r * cos(a0 + (a1 - a0) * i / ani) if 0 < i < ani or abs((a0, a1)[i > 0]) < pi / 2 - 1e-3 else 0, r * sin(a0 + (a1 - a0) * i / ani)) for i in range(ani + 1)], en, mat, seg, **{'nombre': 'esf', **kw})
        if tuple(esc) != (1, 1, 1): o.data.transform(Matrix.Diagonal((*esc, 1)))
        return o
    def cano(k, puntos, r, mat=None, seg=10, cerrado=False, tapas=True, perfil=None, r2=None, arriba=None, en=(0, 0, 0), rot=(0, 0, 0), **kw):
        """caño o moldura que sigue una lista de puntos 3D. r = radio; perfil = [(x,y)…] para sección propia; r2 = radio final (afinado). Para codos redondeados usar curvar(puntos, radio)"""
        P = [Vector(p) for p in puntos]; P = [p for i, p in enumerate(P) if i == 0 or (p - P[i - 1]).length > 1e-6]; m = len(P); pf = perfil or [(r * cos(2 * pi * i / seg), r * sin(2 * pi * i / seg)) for i in range(seg)]; s = len(pf); V, F, U = [], [], []
        T = [((P[(i + 1) % m] - P[i - 1]) if cerrado or 0 < i < m - 1 else (P[1] - P[0]) if i == 0 else (P[-1] - P[-2])).normalized() for i in range(m)]; up = Vector(arriba) if arriba else (Vector((0, 0, 1)) if abs(T[0].z) < .9 else Vector((0, 1, 0))); X = up.cross(T[0]).normalized(); fr = []
        for i in range(m):
            if i: q = T[i - 1].rotation_difference(T[i]); X = q @ X; X = (X - T[i] * X.dot(T[i])).normalized()
            fr.append(X.copy())
        if cerrado: # reparte la torsión acumulada
            q = T[-1].rotation_difference(T[0]) @ fr[-1]; tw = atan2(q.cross(fr[0]).dot(T[0]), q.dot(fr[0])); fr = [Matrix.Rotation(tw * i / m, 3, T[i]) @ fr[i] for i in range(m)]
        Lp = [0]
        for i in range(1, m + 1): Lp.append(Lp[-1] + (P[i % m] - P[i - 1]).length)
        Ls = [0]
        for i in range(s): Ls.append(Ls[-1] + hypot(pf[(i + 1) % s][0] - pf[i][0], pf[(i + 1) % s][1] - pf[i][1]))
        for i in range(m):
            e = 1 if r2 is None or not r else (1 + (r2 / r - 1) * (Lp[i] / max(Lp[m - 1], 1e-6))); Y = T[i].cross(fr[i])
            # en los codos se corrige el ancho para que el caño no se afine
            k_ = 1
            V += [tuple(P[i] + fr[i] * (a * e) + Y * (b * e)) for a, b in pf]
        for i in range(m if cerrado else m - 1):
            j = (i + 1) % m
            for q in range(s): t = (q + 1) % s; F.append((i * s + q, i * s + t, j * s + t, j * s + q)); U.append([(Ls[q], Lp[i]), (Ls[q + 1], Lp[i]), (Ls[q + 1], Lp[i + 1]), (Ls[q], Lp[i + 1])])
        if tapas and not cerrado:
            F.append(tuple(range(s))[::-1]); U.append([(pf[q][0] + 9, pf[q][1] + 9) for q in F[-1]]); F.append(tuple((m - 1) * s + q for q in range(s))); U.append([(pf[q][0] + 12, pf[q][1] + 9) for q in range(s)])
        return k.pieza(V, F, mat, en, rot, uvs=U, **{'nombre': 'cano', **kw})
    def loft(k, aros, mat=None, cerrado=True, tapas=True, en=(0, 0, 0), rot=(0, 0, 0), **kw):
        """piel que une secciones: aros = lista de listas de puntos 3D (misma cantidad). Ideal para carrocerías, cascos, cuencos"""
        s = len(aros[0]); m = len(aros); V = [tuple(p) for a in aros for p in a]; F = []; q1 = s if cerrado else s - 1
        for i in range(m - 1):
            for q in range(q1): t = (q + 1) % s; F.append((i * s + q, i * s + t, (i + 1) * s + t, (i + 1) * s + q))
        if tapas and cerrado: F.append(tuple(range(s))[::-1]); F.append(tuple((m - 1) * s + q for q in range(s)))
        return k.pieza(V, F, mat, en, rot, **{'nombre': 'loft', **kw})
    def superficie(k, f, nu, nv, mat=None, e=0, en=(0, 0, 0), rot=(0, 0, 0), **kw):
        """superficie paramétrica f(u,v)->(x,y,z), u,v en 0..1; e = espesor en m (0 = sin espesor)"""
        V = [tuple(f(i / nu, j / nv)) for j in range(nv + 1) for i in range(nu + 1)]; F = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]
        o = k.pieza(V, F, mat, en, rot, **{'nombre': 'sup', **kw})
        if e: k.espesor(o, e, 0)
        return o
    def almohadon(k, tam, en=(0, 0, 0), mat=None, r=.04, inflado=.25, n=3, rot=(0, 0, 0), base=False, **kw):
        """almohadón/colchón/asiento tapizado: caja de cantos muy redondos con las caras infladas"""
        o = k.caja(tam, en, mat, r=min(r, min(tam) * .48), n=n, rot=rot, base=base, **{'nombre': 'almohadon', 'suave': 80, **kw}); me = o.data; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=4, use_grid_fill=True); X, Y, Z = (t / 2 for t in tam); cz = Z if base else 0
        for v in bm.verts:
            a, b, c = v.co.x / X, v.co.y / Y, (v.co.z - cz) / Z; q = inflado * min(tam) * .5; ix, iy, iz = (max(0, 1 - q_ * q_) for q_ in (a, b, c))
            v.co.z += (1 if c > .99 else -1 if c < -.99 else 0) * q * (ix * iy) ** .5 - (0 if abs(c) < .99 else (1 if c > 0 else -1) * q); v.co.x += ((1 if a > .99 else -1 if a < -.99 else 0) * q * (iy * iz) ** .5 - (0 if abs(a) < .99 else (1 if a > 0 else -1) * q)) * .5; v.co.y += ((1 if b > .99 else -1 if b < -.99 else 0) * q * (ix * iz) ** .5 - (0 if abs(b) < .99 else (1 if b > 0 else -1) * q)) * .5
        bm.to_mesh(me); bm.free(); return o
    def cartel(k, img, ancho, alto, en=(0, 0, 0), rot=(0, 0, 0), curva=None, **kw):
        """lámina plana con una imagen PIL, mirando al frente (-Y). en = centro. kw de lamina: rug, luz, tinte"""
        a = {q: kw.pop(q) for q in ('rug', 'metal', 'luz', 'tinte') if q in kw}; m = k.lamina(img, **a); x, z = ancho / 2, alto / 2; q = [[(0, 0), (1, 0), (1, 1), (0, 1)]]
        return k.pieza([(-x, 0, -z), (x, 0, -z), (x, 0, z), (-x, 0, z)], [(0, 1, 2, 3)], m, en, rot, uvs=[[(u * ancho, v * alto) for u, v in q[0]]], cartel=q, **{'nombre': 'cartel', **kw})
    def texto(k, t, alto, en=(0, 0, 0), mat=None, prof=.002, rot=(90, 0, 0), fuente=None, centro=True, **kw):
        """texto en relieve mirando al frente (-Y)"""
        c = bpy.data.curves.new('txt', 'FONT'); c.body = t; c.size = alto * 1.4; c.extrude = prof / 2; c.resolution_u = 3; c.align_x = 'CENTER' if centro else 'LEFT'; c.align_y = 'CENTER'
        if fuente: c.font = bpy.data.fonts.load(fuente)
        o = bpy.data.objects.new('t', c); k.col.objects.link(o); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg); bpy.data.objects.remove(o); me.materials.clear(); return k._reg(me, mat, en, rot, 'texto', 30, kw.pop('detalle', 1), kw.pop('uv', .6))

    # ---- repetir / reflejar / detalle horneado ----
    def copias(k, o, lugares, escala=None):
        """repite la pieza COMPARTIENDO textura (ahorra espacio). lugares: [(en, rot_z)|(en, (rx,ry,rz))…] en coordenadas del modelo, respecto de la pieza original"""
        for L in lugares:
            en, r = (L[0], L[1]) if hasattr(L[0], '__len__') else (L, 0); r = (0, 0, r) if not hasattr(r, '__len__') else r; k.P[o.name]['cop'].append(Matrix.Translation(en) @ Euler([radians(a) for a in r]).to_matrix().to_4x4())
        return o
    def espejo(k, o, eje='X', tambien_copias=True):
        """duplica la pieza reflejada respecto del plano central del modelo, compartiendo textura"""
        S = Matrix.Diagonal((-1 if 'X' in eje else 1, -1 if 'Y' in eje else 1, 1, 1)); c = k.P[o.name]['cop']; c += [S] + ([S @ m for m in list(c)] if tambien_copias else []); return o
    def solo_relieve(k, *objs):
        """estas piezas NO suman triángulos: se hornean como relieve/color sobre lo que tengan justo debajo (tornillos, ranuras, costuras, rejillas, logos)"""
        for o in objs: k.P[o.name]['horno'] = True
        return objs[0]
    def version_alta(k, baja, alta):
        """alta: versión muy detallada de la pieza baja; solo se usa para hornear el relieve"""
        k.P[baja.name]['alta'] = alta; k.P.pop(alta.name); return baja
    def follaje(k, o, centro, mezcla=.8):
        """sombreado suave de copa: las normales de la pieza apuntan hacia afuera desde 'centro' (hojas sueltas que se leen como un solo volumen)"""
        k.P[o.name]['esf'] = (tuple(centro), mezcla); return o
    def parte(k, nombre):
        """lo que se cree desde ahora pertenece a la parte móvil/separada <nombre> (p. ej. 'hoja' de una puerta). 'base' = cuerpo principal"""
        k.sub = nombre
    def vista(k, nombre, ojo, mira, fov=35): k.vistas.append(dict(n=nombre, ojo=[float(a) for a in ojo], mira=[float(a) for a in mira], fov=fov))
