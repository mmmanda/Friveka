#!/usr/bin/env python3
"""Deja solo la Capital y alrededores (prueba). Uso: prune_demo.py data/world [radio_en_teselas]"""
import json, os, glob, sys
D = sys.argv[1]; R = int(sys.argv[2]) if len(sys.argv) > 2 else 3
m = json.load(open(f'{D}/manifest.json')); keep = {}
for k, v in m['tiles'].items():
    i, j = map(int, k.split('_'))
    if abs(i) <= R and abs(j) <= R: keep[k] = v
for f in glob.glob(f'{D}/tiles/*.json'):
    if os.path.basename(f)[:-5] not in keep: os.remove(f)
m['tiles'] = keep; m['min'] = [-R, -R]; m['max'] = [R, R]; m['scope'] = 'prueba: Capital y alrededores'
json.dump(m, open(f'{D}/manifest.json', 'w'), separators=(',', ':'), default=dict)
pl = [p for p in json.load(open(f'{D}/places.json')) if abs(p[1]) < R*4000 and abs(p[2]) < R*4000]
json.dump(pl, open(f'{D}/places.json', 'w'), separators=(',', ':'), ensure_ascii=False)
print(len(keep), 'teselas,', len(pl), 'lugares')
