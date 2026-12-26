# Crítica fuente (fuente de plaza 8×8×2,55 m)
Antes (3262/1268/972 tris, textura 25 %) → después (3170/1100/396, 60 %, 45 px/m).
| punto | antes | después |
|---|---|---|
| silueta | 6 | 9 |
| proporciones/medidas | 8 | 9 |
| uniones | 5 (base del pedestal "nevada", plato sin hueco) | 8 |
| cantos | 5 (cornisa recta, sin moldura) | 8 |
| materiales | 5 | 8 |
| textura | 4 (25 %, agua vidrio plano) | 8 |
| sombreado | 5 (facetas 18/32 lados) | 8 |
| medio/lejano | 4 (1268/972) | 8 / 7 |
| uso | 7 | 9 |
| estilo común | 6 | 8 |
| optimización | 4 | 8 (lejano 396 > meta 300: el simplificador no baja más) |

## Mejoras (de la más visible a la menos) — todas aplicadas
1. Agua de la pileta horneada: ondas, cáusticas, espuma donde cae la cortina y orilla más oscura (antes vidrio plano sin textura).
2. Pileta como un tramo moldurado (cornisa con vuelo, filete, gola interior) repetido 4 veces con `copias` (textura compartida); antes cajas rectas.
3. Pedestal con zócalo redondo sobre el agua, vaso, collarín y nudo suave; 28 lados, normales suaves (antes 18, base sumergida).
4. Plato de 44 lados con labio y borde interior que baja al agua; copa de 24 lados (antes 32/16).
5. Piedra con franja mojada sobre el agua y apoyo más oscuro en el pie del muro.
6. Tapas ocultas borradas (pedestal, plato, copa, muro sin fondo ni cara superior tapada): −400 tris sin cambio visible.
7. Aguas de plato y copa como anillos horneados (sin vidrio) que abrazan el tallo.
8. Chorros/cortina: 12 hilos de 12 tris, arcos de 5 tramos, bola de la copa y agua de la copa solo cerca/medio.
9. Textura: uv ajustado (agua 2,4, muro 1,2, torneados 2,6): 25 % → 60 %, 17 → 45 px/m.
10. Juntas de lajas en cornisa como relieve (0 tris), idénticas en los 4 lados por las copias.

## Débil
Nivel lejano 396 tris (meta 300): el simplificador no baja más; la silueta aún se lee (cantos del muro algo chaflanados, plato levemente torcido). Ondas concéntricas apenas visibles. Solo 12 hilos en la cortina.
