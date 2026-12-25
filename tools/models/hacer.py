"""Construye un modelo: python hacer.py <id> [rapido]   -> arma, hornea, crea niveles de detalle, controla medidas y guarda en el taller."""
import sys, os, json, time, math, importlib.util, fcntl, traceback
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
TALLER = os.environ.get('TALLER', '/tmp/claude-0/s/874301402137/scratchpad/taller')
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector
import meshoptimizer as mo
import kit as KT
import ctypes
from meshoptimizer._loader import lib as _MO
_F, _U = ctypes.POINTER(ctypes.c_float), ctypes.POINTER(ctypes.c_uint)
_MO.meshopt_simplifyWithAttributes.argtypes = [_U, _U, ctypes.c_size_t, _F, ctypes.c_size_t, ctypes.c_size_t, _F, ctypes.c_size_t, _F, ctypes.c_size_t, ctypes.c_void_p, ctypes.c_size_t, ctypes.c_float, ctypes.c_uint, _F]
_MO.meshopt_simplifyWithAttributes.restype = ctypes.c_size_t
def simplificar(I, P, A, W, meta, error, op=0):
    I = np.ascontiguousarray(I, 'u4'); P = np.ascontiguousarray(P, 'f4'); A = np.ascontiguousarray(A, 'f4'); W = np.ascontiguousarray(W, 'f4'); D = np.zeros(len(I), 'u4'); e = ctypes.c_float(0); f = lambda a, t: a.ctypes.data_as(t)
    n = _MO.meshopt_simplifyWithAttributes(f(D, _U), f(I, _U), len(I), f(P, _F), len(P), 12, f(A, _F), A.shape[1] * 4, f(W, _F), len(W), None, meta, error, op, ctypes.byref(e)); return D[:n], e.value
from PIL import Image

def turno(n=3):
    """cola: como mucho n construcciones a la vez en la máquina"""
    d = os.path.join(TALLER, '.cola'); os.makedirs(d, exist_ok=True)
    while True:
        for i in range(n):
            f = open(f'{d}/{i}', 'w')
            try: fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB); return f
            except OSError: f.close()
        time.sleep(.4)

def evaluada(o):
    dg = bpy.context.evaluated_depsgraph_get(); return bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)

def con_atributos(me, mw, semilla):
    """coordenadas propias de la pieza (para vetas y ruidos) y transformación a coordenadas del modelo"""
    n = len(me.vertices); co = np.empty(n * 3, 'f4'); me.vertices.foreach_get('co', co); r = np.random.default_rng(semilla); a = me.attributes.new('kxyz', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', (co.reshape(-1, 3) + r.uniform(-50, 50, 3).astype('f4')).ravel()); me.transform(mw)
    if mw.determinant() < 0: me.flip_normals()

def activar(o):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o

def area_uv(me, nombre='UVMap'):
    l = me.uv_layers[nombre]; uv = np.empty(len(me.loops) * 2, 'f4'); l.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); t3, tu = 0., 0.
    for p in me.polygons:
        i = list(p.loop_indices); q = uv[i]; tu += abs(np.sum(q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1])) / 2; t3 += p.area
    return t3, max(tu, 1e-9)

def partir_islas(me, minimo=.46):
    """parte las islas de textura huecas (aros, L) en tramos para aprovechar mejor el espacio"""
    d = me.uv_layers['UVMap'].data; uv = np.empty(len(me.loops) * 2, 'f4'); d.foreach_get('uv', uv); uv = uv.reshape(-1, 2); vi = np.empty(len(me.loops), 'i4'); me.loops.foreach_get('vertex_index', vi); C = [list(p.loop_indices) for p in me.polygons]; pa = list(range(len(C)))
    def r(a):
        while pa[a] != a: pa[a] = pa[pa[a]]; a = pa[a]
        return a
    vis = {}; esc = max(1e-9, np.ptp(uv, axis=0).max()); q = np.round(uv / esc * 2e4).astype('i8')
    for f, ls in enumerate(C):
        for l in ls:
            key = (vi[l], q[l, 0], q[l, 1])
            if key in vis: pa[r(f)] = r(vis[key])
            else: vis[key] = f
    ar = np.array([abs(np.sum(uv[l][:, 0] * np.roll(uv[l][:, 1], -1) - np.roll(uv[l][:, 0], -1) * uv[l][:, 1])) / 2 for l in C]); tot = ar.sum(); g = {}
    for f in range(len(C)): g.setdefault(r(f), []).append(f)
    cola = [(v, 0) for v in g.values()]; k = 1
    while cola:
        fs, prof = cola.pop(); a = ar[fs].sum()
        if prof > 4 or len(fs) < 4 or a < tot * .004: continue
        P = np.concatenate([uv[C[f]] for f in fs]); mejor = None
        for g_ in range(0, 90, 9):
            t = math.radians(g_); R = np.array([[math.cos(t), -math.sin(t)], [math.sin(t), math.cos(t)]]); e = np.ptp(P @ R, axis=0)
            if mejor is None or e[0] * e[1] < mejor[0]: mejor = (e[0] * e[1], R, e)
        if a / max(mejor[0], 1e-12) >= minimo: continue
        eje = 0 if mejor[2][0] >= mejor[2][1] else 1; c = np.array([(uv[C[f]] @ mejor[1])[:, eje].mean() for f in fs]); med = (c.min() + c.max()) / 2; A = [f for f, x in zip(fs, c) if x <= med]; B = [f for f, x in zip(fs, c) if x > med]
        if not A or not B: continue
        for f in B: uv[C[f]] += (0, esc * 3 * k)
        k += 1; cola += [(A, prof + 1), (B, prof + 1)]
    d.foreach_set('uv', uv.ravel())

def renormalizar(P, T, I, ang=48):
    """normales nuevas para los niveles simplificados"""
    a, b, c = P[I[::3]], P[I[1::3]], P[I[2::3]]; fn = np.cross(b - a, c - a); L = np.linalg.norm(fn, axis=1, keepdims=True); fu = fn / np.maximum(L, 1e-12); _, w = np.unique(np.round(P * 2e4).astype('i8'), axis=0, return_inverse=True); w = w.ravel()[I]; por = {}; ca = math.cos(math.radians(ang))
    for k, v in enumerate(w): por.setdefault(int(v), []).append(k // 3)
    N = np.empty((len(I), 3), 'f4')
    for k, v in enumerate(w): f = k // 3; G = np.array(por[int(v)]); m = fn[G][fu[G] @ fu[f] > ca].sum(0); n_ = np.linalg.norm(m); N[k] = m / n_ if n_ > 1e-12 else fu[f]
    return P[I], N, T[I]

def main():
    id = sys.argv[1]; rapido = 'rapido' in sys.argv[2:]; F = json.load(open(f'{AQUI}/fichas.json')); ficha = F[id]; out = f'{TALLER}/{id}'; os.makedirs(out, exist_ok=True); cola = turno(); t0 = time.time()
    K = KT.Kit(id, ficha, out, rapido); sp = importlib.util.spec_from_file_location('m_' + id, f'{AQUI}/src/{id}.py'); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); m.modelo(K)
    S = ficha.get('tex', 256); sc = K.sc; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.use_denoising = False
    aviso, error = [], []
    # ---- 1. evaluar piezas ----
    BAJA, VID, ALTA, OCL = [], [], [], []; nh = 0
    for i, (nom, p) in enumerate(list(K.P.items())):
        o = p['o']; vid = 'vidrio' in K.M[p['mat']]; me = evaluada(o); mw = o.matrix_world.copy(); con_atributos(me, mw, abs(hash(nom)) % 99991 if False else i * 7919 + 13); o.hide_render = True; o.hide_viewport = True
        if not len(me.polygons): aviso.append(f'pieza vacía: {nom}'); continue
        reg = dict(p, me=me, nom=nom, i=i)
        if vid: VID.append(reg); continue
        if p['horno']:
            for M in [Matrix.Identity(4)] + p['cop'][:0]: h = bpy.data.objects.new('H' + nom, me); K.col.objects.link(h); ALTA.append(h); nh += 1
            continue
        BAJA.append(reg)
        if p['alta']: a = evaluada(p['alta']); con_atributos(a, p['alta'].matrix_world.copy(), i * 7919 + 13); reg['mea'] = a; p['alta'].hide_render = True; p['alta'].hide_viewport = True
    if not BAJA: raise SystemExit('ERROR: el modelo no tiene piezas opacas')
    # ---- 2. suavizado, UV por pieza ----
    for q in BAJA + VID:
        me = q['me']; o = bpy.data.objects.new('B' + q['nom'], me); K.col.objects.link(o); q['ob'] = o; activar(o)
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); bm = bmesh.new(); bm.from_mesh(me); lim = math.radians(q['suave'])
        for e in bm.edges: e.smooth = not (len(e.link_faces) != 2 or e.calc_face_angle(0) > lim)
        bm.to_mesh(me); bm.free(); w = o.modifiers.new('wn', 'WEIGHTED_NORMAL'); w.keep_sharp = True; w.weight = 60; w.mode = 'FACE_AREA_WITH_ANGLE'
        if q in VID: continue
        if not q['uvok'] or 'UVMap' not in me.uv_layers:
            if 'UVMap' not in me.uv_layers: me.uv_layers.new(name='UVMap')
            me.uv_layers.active = me.uv_layers['UVMap']; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(58), island_margin=.0, area_weight=.3, correct_aspect=False, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT'); me = o.data
        partir_islas(me); a3, au = area_uv(me); s = q['uv'] * math.sqrt(a3 / au); l = me.uv_layers['UVMap']; uv = np.empty(len(me.loops) * 2, 'f4'); l.data.foreach_get('uv', uv); l.data.foreach_set('uv', uv * s); q['a3'] = a3
        if 'cartel' not in me.uv_layers: me.uv_layers.new(name='cartel')
    # ---- 3. unir, empaquetar UV ----
    activar(BAJA[0]['ob'])
    marca = {}
    for j, q in enumerate(BAJA): # recordar a qué pieza pertenece cada cara
        a = q['ob'].data.attributes.new('pz', 'INT', 'FACE'); a.data.foreach_set('value', [j] * len(q['ob'].data.polygons)); bpy.context.view_layer.objects.active = q['ob']; activar(q['ob']); bpy.ops.object.modifier_apply(modifier='wn')
    U = []
    for q in BAJA: c = q['ob'].copy(); c.data = q['ob'].data.copy(); K.col.objects.link(c); U.append(c)
    bpy.ops.object.select_all(action='DESELECT'); [c.select_set(True) for c in U]; bpy.context.view_layer.objects.active = U[0]
    if len(U) > 1: bpy.ops.object.join()
    LO = bpy.context.view_layer.objects.active; LO.name = 'LO'; me = LO.data; me.uv_layers.active = me.uv_layers['UVMap']; me.uv_layers['UVMap'].active_render = True
    mg = max(2, S // 128); l_ = me.uv_layers['UVMap']; u_ = np.empty(len(me.loops) * 2, 'f4'); l_.data.foreach_get('uv', u_); l_.data.foreach_set('uv', u_ * math.sqrt(.62 / area_uv(me)[1])) # escala parecida a la final: el margen queda en píxeles reales
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.pack_islands(rotate=True, scale=True, merge_overlap=False, margin_method='ADD', margin=mg / S, shape_method='CONVEX' if len(me.polygons) < 5000 else 'AABB', rotate_method='CARDINAL'); bpy.ops.object.mode_set(mode='OBJECT'); me = LO.data
    a3, au = area_uv(me); dens = S * math.sqrt(au / a3)
    # ---- 4. conjunto para hornear ----
    for q in BAJA + VID: q['ob'].hide_render = True; q['ob'].hide_viewport = True
    for q in BAJA: # copias: solo hacen sombra propia
        for M in q['cop']: c = bpy.data.objects.new('C', q['ob'].data); c.matrix_world = M; K.col.objects.link(c); OCL.append(c)
    s2a = bool(ALTA) or any('mea' in q for q in BAJA)
    if s2a:
        for q in BAJA: h = bpy.data.objects.new('A' + q['nom'], q.get('mea') or q['ob'].data); K.col.objects.link(h); ALTA.append(h); [setattr(p_, 'use_smooth', True) for p_ in ([] if 'mea' not in q else q['mea'].polygons)]
        # una sola malla alta: Blender hornea una vez por objeto
        for h in ALTA: h.data = h.data.copy(); h.data.materials[0] = h.data.materials[0]
        bpy.ops.object.select_all(action='DESELECT'); [h.select_set(True) for h in ALTA]; bpy.context.view_layer.objects.active = ALTA[0]
        if len(ALTA) > 1: bpy.ops.object.join()
        ALTA = [bpy.context.view_layer.objects.active]
    bb = [Vector(c) for c in LO.bound_box]; alto = max(c.z for c in bb) - min(c.z for c in bb); mayor = max((max(c[i] for c in bb) - min(c[i] for c in bb)) for i in range(3)); zmin = min(c.z for c in bb)
    if K.piso == 'piso': bpy.ops.mesh.primitive_plane_add(size=mayor * 8, location=(0, 0, min(0, zmin) - .0005)); piso = bpy.context.active_object
    elif K.piso == 'pared': bpy.ops.mesh.primitive_plane_add(size=mayor * 8, location=(0, max(c.y for c in bb) + .0005, 0), rotation=(math.pi / 2, 0, 0)); piso = bpy.context.active_object
    sc.world.light_settings.distance = K.ao or min(1.2, max(.12, mayor * .3)); B = S if (S >= 1024 or rapido) else S * 2
    mats = [s_.material for s_ in LO.material_slots]; usados = {n_: v for n_, v in K.M.items() if 'N' in v}; destinos = set(id_ for id_ in range(0))
    def imagen(nm, B): im = bpy.data.images.new(nm, B, B, alpha=False, float_buffer=True, is_data=True); im.pixels.foreach_set(np.full(B * B * 4, -9, 'f4')); return im
    nodos = {}
    for n_, v in usados.items():
        N = v['N']; e = N.n('Emission'); o_ = N.n('OutputMaterial'); N.nt.links.new(e.outputs[0], o_.inputs[0]); d = v['d']; bs = N.n('BsdfPrincipled'); bs.inputs['Roughness'].default_value = .5
        if d['relieve'] is not None: b_ = N.n('Bump'); b_.inputs['Strength'].default_value = 1; b_.inputs['Distance'].default_value = d['prof']; N.put(b_.inputs['Height'], d['relieve']); N.nt.links.new(b_.outputs[0], bs.inputs['Normal'])
        cmb = N.n('CombineColor'); N.put(cmb.inputs[0], d['luz']); N.put(cmb.inputs[1], d['rug']); N.put(cmb.inputs[2], d['metal']); tin = N.n('CombineColor'); [N.put(tin.inputs[i_], d['tinte']) for i_ in range(3)]; colr = N.n('Mix', data_type='RGBA'); I = [i_ for i_ in colr.inputs if i_.enabled]; I[0].default_value = 0; N.put(I[1], d['color']); it = N.n('TexImage'); nodos[n_] = dict(N=N, e=e, o=o_, bs=bs, src={'col': [q_ for q_ in colr.outputs if q_.enabled][0], 'orm': cmb.outputs[0], 'tin': tin.outputs[0]}, it=it)
    def hornear(que, tipo, muestras, B=B):
        im = imagen(que, B)
        for v in nodos.values():
            v['it'].image = im; v['N'].nt.nodes.active = v['it']; v['it'].select = True; lk = v['N'].nt.links
            for l_ in list(v['o'].inputs[0].links): lk.remove(l_)
            if tipo == 'EMIT': [lk.remove(l_) for l_ in list(v['e'].inputs[0].links)]; lk.new(v['src'][que], v['e'].inputs[0]); lk.new(v['e'].outputs[0], v['o'].inputs[0])
            else: lk.new(v['bs'].outputs[0], v['o'].inputs[0])
        sc.cycles.samples = muestras; bk = sc.render.bake; bk.use_clear = False; bk.margin = max(4, B // 48); bk.margin_type = 'EXTEND'; bk.use_selected_to_active = s2a; bk.cage_extrusion = K.jaula; bk.max_ray_distance = K.jaula * 2.4; bpy.ops.object.select_all(action='DESELECT')
        if s2a: [h.select_set(True) for h in ALTA]
        LO.hide_render = s2a; LO.hide_viewport = False; LO.select_set(True); bpy.context.view_layer.objects.active = LO
        if s2a: LO.hide_render = False
        for h in ALTA: h.hide_render = not s2a
        LO.visible_diffuse = LO.visible_glossy = LO.visible_shadow = not s2a # al hornear desde la versión alta, la baja no se tapa a sí misma
        bpy.ops.object.bake(type=tipo, use_selected_to_active=s2a); a = np.empty(B * B * 4, 'f4'); im.pixels.foreach_get(a); return a.reshape(B, B, 4)[::-1, :, :3]
    fx = 1 if rapido else 2
    col = hornear('col', 'EMIT', 4 * fx); orm = hornear('orm', 'EMIT', 2 * fx); tin = hornear('tin', 'EMIT', 1); hay_rel = s2a or any(v['d']['relieve'] is not None for v in usados.values()); nor = hornear('nor', 'NORMAL', 2 * fx) if hay_rel else None; ao = hornear('ao', 'AO', 16 if rapido else 40, S)
    def bajar(a):
        B = len(a); m = (a[..., :1] > -5).astype('f4'); a = a * m
        if B != S: a = a.reshape(S, B // S, S, B // S, 3).sum((1, 3)); m = m.reshape(S, B // S, S, B // S, 1).sum((1, 3))
        return rellenar(a, m)
    def rellenar(a, m):
        a = np.where(m > 0, a / np.maximum(m, 1e-6), 0); m = (m > 0).astype('f4')
        if len(a) <= 2 or m.min() > 0: return a if m.min() > 0 else np.where(m > 0, a, (a * m).sum((0, 1)) / max(m.sum(), 1))
        n_ = len(a) // 2; c_ = rellenar((a * m).reshape(n_, 2, n_, 2, 3).sum((1, 3)), m.reshape(n_, 2, n_, 2, 1).sum((1, 3))); return np.where(m > 0, a, c_.repeat(2, 0).repeat(2, 1))
    col, orm, tin, ao = map(bajar, (col, orm, tin, ao)); g = np.clip(ao, 0, 1); col = np.clip(col, 0, 1) * (1 - K.fuerza_ao * (1 - g)); srgb = np.where(col <= .0031308, col * 12.92, 1.055 * np.power(np.maximum(col, 1e-9), 1 / 2.4) - .055); alfa = 1 - np.clip(tin[..., :1], 0, 1) * .5
    if nor is None: nor = np.zeros((S, S, 3), 'f4') + (.5, .5, 1)
    else: nor = bajar(nor); v = nor * 2 - 1; nor = v / np.maximum(np.linalg.norm(v, axis=2, keepdims=True), 1e-6) * .5 + .5
    CO = np.concatenate([srgb, alfa], 2); OR = np.clip(orm, 0, 1)
    # ---- 5. exportar geometría ----
    def extraer(me, uvn='UVMap'):
        me.calc_loop_triangles(); nt = len(me.loop_triangles); li = np.empty(nt * 3, 'i4'); me.loop_triangles.foreach_get('loops', li); vi = np.empty(len(me.loops), 'i4'); me.loops.foreach_get('vertex_index', vi); co = np.empty(len(me.vertices) * 3, 'f4'); me.vertices.foreach_get('co', co); no = np.empty(len(me.loops) * 3, 'f4'); me.corner_normals.foreach_get('vector', no); uv = np.zeros(len(me.loops) * 2, 'f4')
        if uvn in me.uv_layers: me.uv_layers[uvn].data.foreach_get('uv', uv)
        pf = np.empty(nt, 'i4'); me.loop_triangles.foreach_get('polygon_index', pf); return co.reshape(-1, 3)[vi[li]], no.reshape(-1, 3)[li], uv.reshape(-1, 2)[li], pf
    P_, N_, T_, pf = extraer(me); pz = np.empty(len(me.polygons), 'i4'); me.attributes['pz'].data.foreach_get('value', pz); pzt = pz[pf]
    def m4(M): return np.array(M, 'f8')
    subs = {}
    def sumar(sub, det, P, N, T, C=None): subs.setdefault(sub, []).append((det, P, N, T, C))
    for j, q in enumerate(BAJA):
        s_ = np.repeat(pzt == j, 3); P, N, T = P_[s_], N_[s_], T_[s_]
        for M in [Matrix.Identity(4)] + q['cop']:
            A = m4(M); R = A[:3, :3]; p2 = P @ R.T + A[:3, 3]; n2 = N @ np.linalg.inv(R); n2 /= np.maximum(np.linalg.norm(n2, axis=1, keepdims=True), 1e-9); t2 = T
            if np.linalg.det(R) < 0: r = np.arange(len(p2)).reshape(-1, 3)[:, ::-1].ravel(); p2, n2, t2 = p2[r], n2[r], T[r]
            if q.get('esf'): c_, mz = q['esf']; r_ = p2 - np.array(c_); r_ /= np.maximum(np.linalg.norm(r_, axis=1, keepdims=True), 1e-9); n2 = n2 * (1 - mz) + r_ * mz; n2 /= np.maximum(np.linalg.norm(n2, axis=1, keepdims=True), 1e-9)
            sumar(q['sub'], q['det'], p2, n2, t2)
    vids = {}
    for q in VID:
        P, N, T, _ = extraer(q['ob'].evaluated_get(bpy.context.evaluated_depsgraph_get()).data); c, op = K.M[q['mat']]['vidrio']; cc = np.array([*KT.lin(c), op], 'f4')
        for M in [Matrix.Identity(4)] + q['cop']:
            A = m4(M); R = A[:3, :3]; p2 = P @ R.T + A[:3, 3]; n2 = N @ np.linalg.inv(R); n2 /= np.maximum(np.linalg.norm(n2, axis=1, keepdims=True), 1e-9)
            if np.linalg.det(R) < 0: r = np.arange(len(p2)).reshape(-1, 3)[:, ::-1].ravel(); p2, n2 = p2[r], n2[r]
            vids.setdefault(q['sub'], []).append((q['det'], p2, n2, np.tile(cc, (len(p2), 1))))
    def ejes(v): return np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1) # Blender -> three.js
    def soldar(P, N, T):
        k_ = np.concatenate([np.round(P * 1e5), np.round(N * 200), np.round(T * 16384)], 1).astype('i8'); _, i0, inv = np.unique(k_, axis=0, return_index=True, return_inverse=True); return P[i0].astype('f4'), N[i0].astype('f4'), T[i0].astype('f4'), inv.ravel().astype('u4')
    objetivo = ficha.get('tris', [2500, 900, 250]); datos = {}; info = {}; total = [0, 0, 0]; llenos = {s_: sum(len(x[1]) // 3 for x in v) for s_, v in subs.items()}; tt = sum(llenos.values())
    for sub, L in subs.items():
        prev = None
        for lod in range(3):
            Q = [x for x in L if x[0] >= lod] or L[:1]; P = ejes(np.concatenate([x[1] for x in Q])); N = ejes(np.concatenate([x[2] for x in Q])); T = np.concatenate([x[3] for x in Q]); P, N, T, I = soldar(P, N, T)
            a, b, c = P[I[::3]], P[I[1::3]], P[I[2::3]]; ok = np.linalg.norm(np.cross(b - a, c - a), axis=1) > 1e-10; I = I.reshape(-1, 3)[ok].ravel()
            meta = max(12, int(objetivo[lod] * llenos[sub] / tt)) * 3; ext = float(np.ptp(P, axis=0).max()); at = np.concatenate([N, T], 1); ABS = mo.SIMPLIFY_ERROR_ABSOLUTE; um = S / dens # metros que ocupa la textura entera
            def bajar_a(I, meta, errores, kn, ku, op=0):
                J = I
                for e_ in errores:
                    J, _ = simplificar(I, P, at, np.array([e_ * kn] * 3 + [um * ku] * 2, 'f4'), meta, e_, ABS | op)
                    if len(J) <= meta: break
                return J
            if lod == 0: I = bajar_a(I, 24, [.00035 * max(ext, .5)], 9, 1) if len(I) <= meta else bajar_a(I, meta, [.0004 * max(ext, .5), .0009 * max(ext, .5)], 8, 1) # limpieza: saca triángulos que no cambian la forma
            elif len(I) > meta:
                J = bajar_a(I, meta, [q * ext for q in ((.002, .004, .008, .014) if lod == 1 else (.006, .012, .025, .05))], 4 if lod == 1 else 1.5, 1 if lod == 1 else .6, mo.SIMPLIFY_PRUNE if lod > 1 else 0)
                I = J
            if lod: P, N, T = renormalizar(P, T, I); P, N, T, I = soldar(P, N, T)
            u, inv = np.unique(I, return_inverse=True); P, N, T, I = P[u], N[u], T[u], inv.astype('u4'); D = np.zeros_like(I); mo.optimize_vertex_cache(D, I, len(I), len(P)); I = D; prev = I; total[lod] += len(I) // 3
            datos[f'{sub}.{lod}.p'], datos[f'{sub}.{lod}.n'], datos[f'{sub}.{lod}.t'], datos[f'{sub}.{lod}.i'] = P, N, T, I
        v = [x for x in vids.get(sub, [])]
        if v:
            for lod in range(3):
                Q = [x for x in v if x[0] >= lod]
                if not Q: continue
                P = ejes(np.concatenate([x[1] for x in Q])); N = ejes(np.concatenate([x[2] for x in Q])); C = np.concatenate([x[3] for x in Q]); k_ = np.concatenate([np.round(P * 1e5), np.round(N * 100), np.round(C * 255)], 1).astype('i8'); _, i0, inv = np.unique(k_, axis=0, return_index=True, return_inverse=True); datos[f'{sub}.v{lod}.p'], datos[f'{sub}.v{lod}.n'], datos[f'{sub}.v{lod}.c'], datos[f'{sub}.v{lod}.i'] = P[i0].astype('f4'), N[i0].astype('f4'), C[i0].astype('f4'), inv.ravel().astype('u4')
                if lod == 0: total[0] += len(inv.ravel()) // 3
        for s_ in set(vids) - set(subs): error.append(f'la parte {s_} es solo vidrio: necesita al menos una pieza opaca')
    Image.fromarray((np.clip(CO, 0, 1) * 255 + .5).astype('u1'), 'RGBA').save(f'{out}/color.png'); Image.fromarray((OR * 255 + .5).astype('u1'), 'RGB').save(f'{out}/orm.png'); Image.fromarray((np.clip(nor, 0, 1) * 255 + .5).astype('u1'), 'RGB').save(f'{out}/normal.png')
    np.savez(f'{out}/malla.npz', **datos); cab, bl, of = {}, [], 0
    for k_, v in datos.items(): b_ = v.tobytes(); cab[k_] = [of, len(v) if v.ndim == 1 else v.size, 'u' if v.dtype.kind == 'u' else 'f']; bl.append(b_); of += len(b_)
    json.dump(cab, open(f'{out}/malla.json', 'w')); open(f'{out}/malla.bin', 'wb').write(b''.join(bl))
    # ---- 6. control ----
    todo = np.concatenate([datos[f'{s_}.0.p'] for s_ in subs] + [datos[f'{s_}.v0.p'] for s_ in subs if f'{s_}.v0.p' in datos]); mn, mx = todo.min(0), todo.max(0); med = mx - mn; W, D_, H = ficha['medidas']; tol = ficha.get('tolerancia', .02)
    for nom, a, b in (('ancho', med[0], W), ('fondo', med[2], D_), ('alto', med[1], H)):
        if abs(a - b) > max(tol * b, .012): error.append(f'{nom} {a:.3f} m, debe ser {b} m (diferencia {a - b:+.3f})')
    base = ficha.get('base', 0)
    if abs(mn[1] - base) > .008: error.append(f'la base está en y={mn[1]:.3f}, debe estar en {base}')
    if ficha.get('centrado', True):
        for nom, i in (('X', 0), ('fondo', 2)):
            if abs((mn[i] + mx[i]) / 2) > .02: error.append(f'no está centrado en {nom}: {(mn[i] + mx[i]) / 2:+.3f} m')
    if total[0] > objetivo[0] * 1.02: error.append(f'{total[0]} triángulos de cerca, máximo {objetivo[0]}')
    for l_ in (1, 2):
        if total[l_] > objetivo[l_] * 1.35: aviso.append(f'nivel {l_}: {total[l_]} triángulos (meta {objetivo[l_]}); usá detalle={l_ - 1} en piezas chicas')
    for r_ in ficha.get('partes', []):
        if r_ not in subs: error.append(f'falta la parte móvil "{r_}"')
    if ficha.get('tinte') and alfa.min() > .6: error.append('falta la zona de tinte (tinte=1) en el color que cambia según el lugar')
    vol = 0.; P, I = datos['base.0.p'] if 'base.0.p' in datos else todo, datos.get('base.0.i')
    if I is not None: a, b, c = P[I[::3]], P[I[1::3]], P[I[2::3]]; vol = float(np.einsum('ij,ij->i', a, np.cross(b, c)).sum() / 6)
    if vol < 0: aviso.append('las caras parecen mirar hacia adentro')
    uso = au * 100
    if uso < 45: aviso.append(f'la textura se aprovecha solo {uso:.0f}%: compartí piezas con copias()/espejo() o ajustá uv=')
    if nh and not s2a: aviso.append('relieve no horneado')
    res = dict(id=id, rapido=rapido, tris=total, medidas=[round(float(v), 3) for v in (med[0], med[2], med[1])], tex=S, densidad=round(dens), uso_uv=round(uso), piezas=len(BAJA), horneadas=nh, partes=sorted(subs), errores=error, avisos=aviso, seg=round(time.time() - t0, 1), vistas=K.vistas); json.dump(res, open(f'{out}/info.json', 'w'), ensure_ascii=False, indent=1); cola.close()
    print(f'{id}: {total[0]}/{total[1]}/{total[2]} triángulos · {res["medidas"]} m (ancho, fondo, alto) · textura {S}px, {dens:.0f} px/m, {uso:.0f}% usada · {len(BAJA)} piezas · {res["seg"]} s')
    for e in error: print('  ERROR:', e)
    for a in aviso: print('  aviso:', a)
if __name__ == '__main__':
    try: main()
    except SystemExit: raise
    except Exception: traceback.print_exc(); sys.exit(1)
