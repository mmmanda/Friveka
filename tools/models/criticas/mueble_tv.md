# Crítica mueble_tv (antes → después)
Silueta 8→8 · Proporciones/medidas 9→9 · Uniones 8→8 · Cantos 8→8 · Materiales 8→8 · Textura 8→8 · Sombreado 7→8 (dorso) · Nivel medio 8→8 · Nivel lejano 5→7 (352→262 tris, meta 190) · Uso 9→9 · Estilo 8→8 · Optimización 6→7.

Mejoras aplicadas (de más a menos visible):
1. Dorso del TV: antes casi negro; ahora panel trasero gris (`tv_trasera`) y joroba más clara.
2. Hojas del potus: corona con hojas de 8 triángulos/cara (arco central) en vez de 4: menos facetadas; 13 hojas en vez de 17.
3. Lejano: puerta varillada solo hasta nivel medio (`detalle=1`); de lejos un panel liso con veta (`puerta_lisa`).
4. Lejano: marco redondeado del TV solo cerca/medio; de lejos una caja plana negra (`tv_marco_lej`).
5. `tierra` y `libros_tapa` con `detalle=1`.
6. Menos tallos (1 de cada 4 hojas) para no pasar el presupuesto cercano (1581 ≤ 1600).
Pendiente: lejano sigue en 262 > 190 (libros, consola, maceta); joroba del dorso todavía oscura por la oclusión horneada; hojas aún algo angulosas de cerca.
