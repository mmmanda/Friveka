# Crítica: prod_cajas (fila de cajas: cereal, galletitas, té, fideos)

Puntaje global: **8 → 8,3**

| Punto | Antes | Después | Qué queda |
|---|---|---|---|
| Silueta | 8 | 8 | |
| Proporciones y medidas (0,981 × 0,29 × 0,332) | 9 | 9 | |
| Uniones | 8 | 8 | |
| Cantos | 7 | 8 | biselado de 1,6 mm solo en el frente (los costados traseros siguen vivos) |
| Materiales | 8 | 8 | |
| Textura (nitidez, escala, costuras) | 7 | 8 | costados de las cajas de atrás borrosos en 1–2 islas |
| Sombreado | 8 | 8 | |
| Nivel medio y lejano | 7 | 8 | el lejano (156) sigue sin las cajas de atrás de galletitas, té y fideos |
| Uso | 8 | 8 | |
| Estilo común | 8 | 8 | |
| Optimización | 8 | 8 | 442/442/172 → 494/494/156; se sacó la cara trasera oculta de las cajas de frente |

## Problemas y mejoras (de la más visible a la menos)
1. Dorsos de color liso (se veían desde atrás): ahora cada producto tiene dorso impreso (pasos, receta, ingredientes, código de barras). Aplicado.
2. Tablas nutricionales como rayas: ahora texto real (rótulos y valores), filetes y porción; "COCCIÓN" en fideos. Aplicado.
3. Costados de cereal reordenados (tabla, recuadro "con leche o yogur", leyenda). Aplicado.
4. Cara trasera de las cajas de frente (oculta): eliminada. Aplicado.
5. Costados con más textura (KS .55 → .65). Aplicado.
6. Canto de arriba de las cajas de frente biselado: probado, se descartó: la empaquetadora de UV de `hacer.py` deformaba islas (4,5:1) y estropeaba el frente de galletitas. Se volvió al canto anterior.
7. Cajas traseras de otros productos en el nivel lejano (det=2): probado, el lejano sube a 266 (meta 140). Descartado.
8. Ajuste `uvf=1.12` en el frente de galletitas: evita que la empaquetadora lo deforme.
9. Pendiente: bordes de dorso en las cajas de atrás y costados traseros más nítidos.

## Aviso para el taller
`pack_islands(rotate=True, shape CONVEX)` de `hacer.py` estira ciertas islas ~4,5:1 (area conservada) de forma caótica; con `rotate=False` o `AABB` no pasa. Se evitó solo en los frentes cambiando densidades.
