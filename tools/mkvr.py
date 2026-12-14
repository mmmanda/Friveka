#!/usr/bin/env python3
# Regenera VR/q3/index.html a partir de index.html (agrega <base>, flag VR y botón de VR).
import re
s = open('index.html', encoding='utf8').read().split('\n')
vr = list(s)
i = next(k for k, l in enumerate(vr) if l.strip() == '<head>')
vr.insert(i + 1, '<base href="../../"><script>window.FRIVEKA_VR="q3"</script>')
j = next(k for k, l in enumerate(vr) if 'id="modeBtn"' in l)
old = open('VR/q3/index.html', encoding='utf8').read().split('\n')
btn = next(l for l in old if 'id="vrBtn"' in l)
vr.insert(j, btn)
open('VR/q3/index.html', 'w', encoding='utf8').write('\n'.join(vr))
