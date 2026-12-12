#!/usr/bin/env python3
"""Genera data/world/ (teselas) a partir de extension/json/12.json. Uso: build_world.py 12.json data/world"""
import json, sys, os, math, hashlib, collections
SRC, OUT = sys.argv[1], sys.argv[2]
T = 4000.0
d = json.load(open(SRC))
N, W = d['nodes'], d['ways']
def P(n): n = N[n]; return n['x'], n['y']
ROAD = {'motorway':14,'trunk':12,'primary':10,'secondary':9,'tertiary':8,'residential':7,'unclassified':6,
        'living_street':5,'service':4,'track':3,'footway':2,'pedestrian':5,'path':2,'runway':45,'taxiway':20}
def area_kind(t):
    lu, le, na, am, ae = t.get('landuse'), t.get('leisure'), t.get('natural'), t.get('amenity'), t.get('aeroway')
    if na == 'water' or t.get('water'): return 'water'
    if na == 'wood' or lu == 'forest': return 'wood'
    if lu == 'residential': return 'res'
    if lu == 'farmland': return 'farm'
    if lu in ('grass','meadow'): return 'grass'
    if lu == 'industrial': return 'ind'
    if lu in ('retail','commercial'): return 'com'
    if lu == 'cemetery': return 'cem'
    if le == 'park' or le == 'garden': return 'park'
    if le in ('pitch','sports_centre','stadium'): return 'pitch'
    if am == 'parking': return 'lot'
    if ae in ('apron','aerodrome'): return 'apron'
    return None
def bh(wid, t):
    if 'height' in t:
        try: return float(str(t['height']).split()[0])
        except: pass
    if 'building:levels' in t:
        try: return float(t['building:levels'])*3.2
        except: pass
    b = t.get('building','yes'); h = int(hashlib.md5(wid.encode()).hexdigest()[:6],16)/0xffffff
    base = {'retail':(5,9),'hospital':(12,22),'warehouse':(7,10),'hangar':(9,12),'train_station':(8,12),'yes':(5,14),'house':(4,7),'school':(7,10)}.get(b,(5,12))
    return round(base[0]+(base[1]-base[0])*h,1)
tiles = collections.defaultdict(lambda: {'r':[], 'b':[], 'a':[], 'p':[], 'x':[]})
def tk(x,y): return (int(math.floor(x/T)), int(math.floor(y/T)))
def local(k,x,y): return [round(x-k[0]*T,1), round(y-k[1]*T,1)]
def tiles_of_bbox(pts):
    xs=[p[0] for p in pts]; ys=[p[1] for p in pts]
    a=tk(min(xs),min(ys)); b=tk(max(xs),max(ys))
    return [(i,j) for i in range(a[0],b[0]+1) for j in range(a[1],b[1]+1)]
def densify(pts, step=600):
    out=[pts[0]]
    for a,b in zip(pts,pts[1:]):
        L=math.hypot(b[0]-a[0],b[1]-a[1]); n=max(1,int(L//step))
        for i in range(1,n+1): out.append((a[0]+(b[0]-a[0])*i/n, a[1]+(b[1]-a[1])*i/n))
    return out
cnt = collections.Counter()
# rejilla de calles (para separar los edificios de las calzadas)
G = 120.0; rgrid = collections.defaultdict(list)
for wid, w in W.items():
    t = w.get('tags', {}); hw = t.get('highway')
    if hw in ROAD and hw not in ('footway', 'path', 'track') and len(w['nodes']) >= 2 and all(i in N for i in w['nodes']):
        pp = [P(i) for i in w['nodes']]
        for a, b in zip(pp, pp[1:]):
            seg = (a[0], a[1], b[0], b[1], ROAD[hw] / 2 + 3.6)
            for gx in range(int(min(a[0], b[0]) // G), int(max(a[0], b[0]) // G) + 1):
                for gy in range(int(min(a[1], b[1]) // G), int(max(a[1], b[1]) // G) + 1): rgrid[(gx, gy)].append(seg)
def clear_ok(x, y):
    for seg in rgrid.get((int(x // G), int(y // G)), ()):
        ax, ay, bx, by, r = seg; dx, dy = bx - ax, by - ay; L = dx*dx + dy*dy
        u = 0 if L == 0 else max(0, min(1, ((x-ax)*dx + (y-ay)*dy) / L))
        if math.hypot(x - (ax + u*dx), y - (ay + u*dy)) < r: return False
    return True
def setback(pp):
    cx = sum(p[0] for p in pp)/len(pp); cy = sum(p[1] for p in pp)/len(pp); out = []
    for (x, y) in pp:
        best = (x + (cx-x)*0.8, y + (cy-y)*0.8)
        for k in range(0, 41):
            u = k/50; q = (x + (cx-x)*u, y + (cy-y)*u)
            if clear_ok(*q): best = q; break
        out.append(best)
    return out
def poly_area(pp): return abs(sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(pp, pp[1:]+pp[:1])))/2
for wid, w in W.items():
    t = w.get('tags', {}); ids = w['nodes']
    if len(ids) < 2 or any(i not in N for i in ids): continue
    pts = [P(i) for i in ids]
    if 'building' in t and len(pts) >= 3:
        cx = sum(p[0] for p in pts)/len(pts); cy = sum(p[1] for p in pts)/len(pts)
        k = tk(cx,cy); pp = pts[:-1] if pts[0]==pts[-1] else pts
        pp = setback(pp)
        if poly_area(pp) < 12: cnt['b_descartado'] += 1; continue
        tiles[k]['b'].append([wid, bh(wid,t), t.get('building','yes'), [c for p in pp for c in local(k,*p)]])
        cnt['b'] += 1
        if t.get('amenity') or t.get('shop'): tiles[k]['p'].append([wid, *local(k,cx,cy), t.get('amenity') or t.get('shop'), t.get('name',''), t.get('brand','')])
        continue
    hw = t.get('highway') or t.get('aeroway')
    if hw in ROAD and not (w.get('area') and hw in ('runway','taxiway') and False):
        if t.get('area') == 'yes': pass
        OW = {'yes': 1, '-1': -1}.get(t.get('oneway'), 0)
        dp = densify(pts); cur=None; curk=None
        for p in dp:
            k = tk(*p)
            if curk is None or k != curk:
                if cur and len(cur)>=2: tiles[curk]['r'].append([hw, ROAD[hw], t.get('name',''), [c for q in cur for c in local(curk,*q)], OW])
                prev = cur[-1] if cur else None
                cur = ([prev] if prev else []) + [p]; curk = k
            else: cur.append(p)
        if cur and len(cur)>=2: tiles[curk]['r'].append([hw, ROAD[hw], t.get('name',''), [c for q in cur for c in local(curk,*q)], OW])
        cnt['r'] += 1
        continue
    ww = t.get('waterway')
    if ww in ('river','stream','canal') :
        dp = densify(pts); cur=None; curk=None
        for p in dp:
            k=tk(*p)
            if curk is None or k!=curk:
                if cur and len(cur)>=2: tiles[curk]['r'].append(['river',40 if ww=='river' else 10,t.get('name',''),[c for q in cur for c in local(curk,*q)]])
                prev=cur[-1] if cur else None; cur=([prev] if prev else [])+[p]; curk=k
            else: cur.append(p)
        if cur and len(cur)>=2: tiles[curk]['r'].append(['river',40 if ww=='river' else 10,t.get('name',''),[c for q in cur for c in local(curk,*q)]])
        cnt['r'] += 1
        continue
    kind = area_kind(t)
    if kind and len(pts) >= 3:
        pp = pts[:-1] if pts[0]==pts[-1] else pts
        for k in tiles_of_bbox(pp):
            tiles[k]['a'].append([wid, kind, [c for p in pp for c in local(k,*p)]])
        cnt['a'] += 1
# POIs de nodos
for nid, n in N.items():
    t = n.get('tags')
    if t and (t.get('amenity') or t.get('shop') or t.get('name')):
        k = tk(n['x'],n['y'])
        tiles[k]['p'].append([nid, *local(k,n['x'],n['y']), t.get('amenity') or t.get('shop') or '', t.get('name',''), t.get('brand','')])
        cnt['p'] += 1
# ---- intersecciones con nombres (carteles, semáforos y sendas) ----
XCLS = {'residential','tertiary','secondary','primary','living_street','unclassified','trunk'}
nodeways = collections.defaultdict(list)
for wid, w in W.items():
    t = w.get('tags', {}); hw = t.get('highway'); nm = t.get('name')
    if hw not in XCLS or not nm or len(w['nodes']) < 2 or any(i not in N for i in w['nodes']): continue
    ids = w['nodes']; ow = {'yes': 1, '-1': -1}.get(t.get('oneway'), 0)
    for idx, nid in enumerate(ids):
        a = P(ids[idx]); b = P(ids[idx+1]) if idx < len(ids)-1 else None
        if b is None: p0 = P(ids[idx-1]); dx, dy = a[0]-p0[0], a[1]-p0[1]
        else: dx, dy = b[0]-a[0], b[1]-a[1]
        L = math.hypot(dx, dy)
        if L < 0.01: continue
        nodeways[nid].append((nm, dx/L, dy/L, ow, ROAD[hw], hw))
seen = {}; nx = 0
for nid, lst in nodeways.items():
    names = {}
    for e in lst: names.setdefault(e[0], e)
    if len(names) < 2: continue
    top = sorted(names.values(), key=lambda e: -e[4])[:2]
    # las dos calles no deben ser (casi) paralelas
    if abs(top[0][1]*top[1][1] + top[0][2]*top[1][2]) > 0.94: continue
    x, y = P(nid); key = (int(x // 30), int(y // 30))
    if any((key[0]+i, key[1]+j) in seen for i in (-1,0,1) for j in (-1,0,1)): continue
    seen[key] = 1; k = tk(x, y)
    tiles[k]['x'].append([round(x-k[0]*T,1), round(y-k[1]*T,1), [[e[0], round(e[1],3), round(e[2],3), e[3], e[4], e[5]] for e in top]]); nx += 1
print('intersecciones', nx)

os.makedirs(os.path.join(OUT,'tiles'), exist_ok=True)
for f in os.listdir(os.path.join(OUT,'tiles')): os.remove(os.path.join(OUT,'tiles',f))
idx = {}; tot = 0; big = 0
for (i,j), v in tiles.items():
    s = json.dumps(v, separators=(',',':'), ensure_ascii=False)
    open(os.path.join(OUT,'tiles',f'{i}_{j}.json'),'w').write(s)
    idx[f'{i}_{j}'] = [len(v['r']),len(v['b']),len(v['a'])]; tot += len(s); big = max(big,len(s))
xs=[k[0] for k in tiles]; ys=[k[1] for k in tiles]
json.dump({'tile':T,'version':1,'min':[min(xs),min(ys)],'max':[max(xs),max(ys)],'tiles':idx,'counts':cnt}, open(os.path.join(OUT,'manifest.json'),'w'), separators=(',',':'))
print('tiles',len(tiles),'bytes',tot,'max',big,dict(cnt))

# lugares con nombre (ciudades, pueblos, departamentos) para el selector y el mapa
pl = []
for nid, n in N.items():
    t = n.get('tags') or {}
    if t.get('place') in ('city','town','village','county','state'):
        pl.append([nid, round(n['x']), round(n['y']), t['place'], t.get('name','')])
json.dump(pl, open(os.path.join(OUT,'places.json'),'w'), separators=(',',':'), ensure_ascii=False)
print('places', len(pl))

