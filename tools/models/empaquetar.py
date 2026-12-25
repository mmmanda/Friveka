#!/usr/bin/env python
"""Une los modelos terminados en paquetes para el juego: un atlas por conjunto + geometría compacta.
python empaquetar.py [conjunto...]   -> assets/models/{conj}{n}_{c,c2,n,o}.* , {conj}.bin, modelos.json
Texturas: _c color (alfa = zona de tinte), _c2 color a la mitad (gama baja/media), _n relieve y _o emisión/rugosidad/metal a la mitad."""
import json, os, sys, numpy as np
from PIL import Image
AQ = os.path.dirname(os.path.abspath(__file__)); TALLER = os.environ.get('TALLER', '/tmp/claude-0/s/874301402137/scratchpad/taller'); SAL = os.path.join(AQ, '../../assets/models'); os.makedirs(SAL, exist_ok=True)
F = json.load(open(os.path.join(AQ, 'fichas.json'))); PAG = 2048
COCINA = 'plancha freidora dispenser_bebidas cafetera estacion_aderezos panera heladera_cocina mesada_acero campana vitrina_panaderia vitrina_helados estacion_envases maquina_helado pochoclera'.split()
BASE = 'silla mesa mesa_larga mostrador caja_registradora tacho puerta_vidrio escritorio computadora maceta maceta_flores banco_espera heladera_exhibidora gondola prod_cajas prod_botellas prod_latas prod_bolsas prod_farmacia'.split()
def conjunto(i): return 'cocina' if i in COCINA else 'base' if i in BASE else 'local' if F[i]['conjunto'] == 'comun' else F[i]['conjunto']
def carga(i):
    d = f'{TALLER}/{i}'
    try: info = json.load(open(d + '/info.json')); cab = json.load(open(d + '/malla.json')); b = open(d + '/malla.bin', 'rb').read()
    except FileNotFoundError: return None
    if info.get('rapido'): return None
    arr = {k: np.frombuffer(b, dtype=np.uint32 if t == 'u' else np.float32, count=n, offset=o) for k, (o, n, t) in cab.items()}
    return info, arr, {k: Image.open(f'{d}/{k}.png') for k in ('color', 'normal', 'orm')}
def acomodar(lista):  # lista de (id, lado): cuadrados potencia de dos en páginas de 2048 de ancho
    pag, res = [], {}
    for i, s in sorted(lista, key=lambda q: -q[1]):
        ok = False
        for p, oc in enumerate(pag):
            n = PAG // 128; k = s // 128
            for y in range(0, n - k + 1, k):
                for x in range(0, n - k + 1, k):
                    if not oc[y:y + k, x:x + k].any(): oc[y:y + k, x:x + k] = True; res[i] = (p, x * 128, y * 128, s); ok = True; break
                if ok: break
            if ok: break
        if not ok: oc = np.zeros((PAG // 128,) * 2, bool); k = s // 128; oc[:k, :k] = True; pag.append(oc); res[i] = (len(pag) - 1, 0, 0, s)
    alt = [int(max(np.nonzero(o.any(1))[0]) + 1) * 128 for o in pag]; alt = [max(256, (a + 255) // 256 * 256) for a in alt]
    return res, alt
def empaca(conj, ids):
    M = {i: q for i in ids if (q := carga(i))}
    if not M: return {}, None
    lug, alt = acomodar([(i, max(128, M[i][2]['color'].width)) for i in M]); meta = {}; blob = bytearray(); npag = len(alt)
    hojas = [dict(color=Image.new('RGBA', (PAG, a), (128, 128, 128, 255)), normal=Image.new('RGB', (PAG, a), (128, 128, 255)), orm=Image.new('RGB', (PAG, a), (0, 200, 0))) for a in alt]
    for i, (info, arr, im) in M.items():
        p, x, y, s = lug[i]
        for k in im: q = im[k].convert('RGBA' if k == 'color' else 'RGB'); hojas[p][k].paste(q if q.width == s else q.resize((s, s), Image.NEAREST), (x, y))
        P = np.concatenate([arr[k].reshape(-1, 3) for k in arr if k.endswith('.p')]); lo, hi = P.min(0), P.max(0); c = (lo + hi) / 2; e = float((hi - lo).max() / 2) or 1.
        piezas = {}
        for k in arr:
            if not k.endswith('.p'): continue
            parte, lod, _ = k.rsplit('.', 2); v = lod.startswith('v'); b = f'{parte}.{lod}.'; pos = arr[k].reshape(-1, 3); n = len(pos)
            if n == 0: continue
            q = np.zeros((n, 4), np.int16); q[:, :3] = np.clip(np.round((pos - c) / e * 32767), -32767, 32767); nr = np.zeros((n, 4), np.int8); nr[:, :3] = np.clip(np.round(arr[b + 'n'].reshape(-1, 3) * 127), -127, 127)
            while len(blob) % 4: blob.append(0)
            r = dict(o=len(blob), n=n); blob += q.tobytes() + nr.tobytes()
            if v: blob += (np.clip(arr[b + 'c'].reshape(-1, 4), 0, 1) * 255).round().astype(np.uint8).tobytes()
            else:
                t = arr[b + 't'].reshape(-1, 2).copy(); t[:, 0] = (x + t[:, 0] * s) / PAG; t[:, 1] = 1 - (y + (1 - t[:, 1]) * s) / alt[p]; blob += np.clip(np.round(t * 65535), 0, 65535).astype(np.uint16).tobytes()
            ix = arr[b + 'i']; assert n < 65536; r['i'] = len(blob); r['m'] = len(ix); blob += ix.astype(np.uint16).tobytes(); piezas.setdefault(parte, {})[lod] = r
        meta[i] = dict(s=conj, p=p, c=[round(float(q), 5) for q in c], e=round(e, 6), d=F[i]['medidas'], r=round(float(np.linalg.norm(np.maximum(np.abs(lo), np.abs(hi)))), 3), t=info['tris'], z=piezas)
        if F[i].get('doble'): meta[i]['doble'] = 1
        if info.get('ejes'): meta[i]['ejes'] = info['ejes']
    open(f'{SAL}/{conj}.bin', 'wb').write(bytes(blob)); tam = len(blob)
    for p, h in enumerate(hojas):
        W, H = h['color'].size; m = (W // 2, H // 2); n = f'{SAL}/{conj}{p}'
        h['color'].save(n + '_c.webp', quality=88, alpha_quality=95, method=6); h['color'].resize(m, Image.BOX).save(n + '_c2.webp', quality=88, alpha_quality=95, method=6)
        q = np.asarray(h['normal'].resize(m, Image.BOX)).astype(np.float32) / 127.5 - 1; q /= np.maximum(1e-6, np.linalg.norm(q, axis=2, keepdims=True)); Image.fromarray(np.clip((q + 1) * 127.5 + .5, 0, 255).astype(np.uint8)).save(n + '_n.jpg', quality=93, subsampling=0, optimize=True)
        h['orm'].resize(m, Image.BOX).save(n + '_o.webp', quality=84, method=6); tam += sum(os.path.getsize(n + k) for k in ('_c.webp', '_n.jpg', '_o.webp'))
    return meta, dict(pag=npag, kb=tam // 1024)
if __name__ == '__main__':
    ruta = f'{SAL}/modelos.json'; T = json.load(open(ruta)) if os.path.exists(ruta) and len(sys.argv) > 1 else dict(sets={}, m={}); G = {}
    for i in F: G.setdefault(conjunto(i), []).append(i)
    for conj, ids in G.items():
        if len(sys.argv) > 1 and conj not in sys.argv[1:]: continue
        me, st = empaca(conj, ids)
        for i in [k for k, v in T['m'].items() if v['s'] == conj]: del T['m'][i]
        if st: T['m'].update(me); T['sets'][conj] = st; print(f"{conj}: {len(me)}/{len(ids)} modelos · {st['pag']} pág. · {st['kb']} KB")
    json.dump(T, open(ruta, 'w'), separators=(',', ':')); print('modelos.json', os.path.getsize(ruta) // 1024, 'KB')
