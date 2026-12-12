# Índice de lugares con nombre (coordenadas globales) para «Friveka Maps»
import json, glob, os, re
T = 4000; out = []
for f in sorted(glob.glob('data/world/tiles/*.json')):
    i, j = map(int, re.match(r'(-?\d+)_(-?\d+)\.json', os.path.basename(f)).groups())
    d = json.load(open(f))
    for p in d['p']:
        if p[4] and p[3]:
            out.append([p[4], p[3], round(p[1] + i * T, 1), round(p[2] + j * T, 1)])
        elif p[4] and not p[3]:
            out.append([p[4], 'lugar', round(p[1] + i * T, 1), round(p[2] + j * T, 1)])
json.dump(out, open('data/world/pois.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(out), os.path.getsize('data/world/pois.json'))
