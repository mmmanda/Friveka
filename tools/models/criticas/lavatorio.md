# Crítica: lavatorio

| Punto | Antes | Después |
|---|---|---|
| Silueta | 7 | 8 |
| Proporciones y medidas | 9 | 9 |
| Uniones | 7 | 8 |
| Cantos | 6 | 8 |
| Materiales | 8 | 8 |
| Textura (nitidez, costuras) | 6 | 9 |
| Sombreado | 6 | 8 |
| Nivel medio y lejano | 6 | 8 (justo) |
| Uso | 9 | 9 |
| Estilo común | 8 | 8 |
| Optimización | 7 | 9 |

## Problemas hallados y aplicado
1. Borde facetado: 38 secciones repartidas por largo y curvatura; esquinas traseras menos vivas.
2. Rebosadero borroso (pintado en 7 px): ojal cromado con hueco, en geometría propia.
3. Frío/calor invisible y borroso: dos medias lunas azul y roja.
4. Halo dentado en las bases: AO de la loza más suave (0,55 → 0,35).
5. Sopapa: aro, ranura oscura y tapón separados; sin tapa oculta.
6. Columna: 16 lados (antes 12), pie con transición más limpia, un solo sector de textura.
7. Unión pileta-columna: la columna entra 3 mm en la pileta, sin rendijas.
8. Palanca recta, sin el quiebre ondulado.
9. Triángulos: se sacaron aros interiores que no aportaban; el total queda bajo 1500, sin recorte automático.
10. De lejos no se ven pico, rebosadero, sopapa ni jabón.

## Queda débil
- La sombra irregular bajo la pileta es la sombra en tiempo real del visor, no la textura: no se corrige desde el modelo.
- Con 180 triángulos la columna lejana sigue algo angulosa.
