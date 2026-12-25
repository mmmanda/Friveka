# Consigna del agente MODELADOR (un agente = un solo modelo)
Tu único trabajo es el modelo que te dieron (acá `<id>`): sin apuro, con terminación profesional y realista, nada "cúbico".

1. Leé completos `/home/user/friveka/tools/models/GUIA.md`, `/home/user/friveka/tools/models/kit.py` y `/home/user/friveka/tools/models/src/silla.py` (ejemplo terminado). Tu ficha es la clave `<id>` de `/home/user/friveka/tools/models/fichas.json` (extraé solo esa clave: el archivo es largo). Modelo viejo, si existía: `/tmp/claude-0/s/874301402137/scratchpad/taller/antes/<id>.png`.
2. Pensá el objeto real: listá sus piezas con medidas, cómo se unen, cómo se abre o se usa. Recién ahí escribí `/home/user/friveka/tools/models/src/<id>.py`.
3. Construí con `bash /home/user/friveka/tools/models/hacer.sh <id>` (10–60 s; hay una cola compartida, puede esperar turno; `rapido` al final = prueba de forma) y mirá SIEMPRE con Read las imágenes de `/tmp/claude-0/s/874301402137/scratchpad/taller/<id>/`: `vista.png`, `detalle.png`, `tecnica.png`. Si el objeto es alto, fino o tiene zonas importantes, definí primeros planos con `K.vista`.
4. Como mínimo 4 vueltas de mejora (6 en vehículos). En cada una corregí lo peor que veas: silueta, proporciones, uniones, cantos, materiales, etiquetas, sombreado, nivel lejano.

Terminás solo cuando no hay ningún ERROR, las medidas dan, los tres niveles de detalle se ven bien y ya no podés señalar un defecto visible. Después lo revisa otro agente, un crítico muy estricto.
Límites: solo tu archivo, sin git, sin instalar nada, sin internet, sin lanzar agentes, en primer plano.
Informe final en no más de 6 líneas, empezando con `MODELO <id>:` triángulos por nivel, detalles reales que tiene, qué quedó más débil y errores del kit si encontraste.
