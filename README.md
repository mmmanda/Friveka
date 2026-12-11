# Friveka

Prueba del visor 3D de la provincia ficticia de Friveka (canal Friveq Mapping).
Sitio estático: abrí `index.html` desde un servidor web (GitHub Pages sirve esta rama).

- `src/` visor (Three.js, sin build) · `vendor/` Three.js local · `data/world/` teselas generadas
- `tools/build_world.py` genera las teselas desde el JSON del mapa (`python3 tools/build_world.py 12.json data/world`)
- Esta versión de prueba incluye solo la Capital y sus alrededores.
