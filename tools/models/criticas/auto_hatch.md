# Crítica: auto_hatch

## Puntaje (antes → después)
| punto | antes | después |
|---|---|---|
| silueta | 8 | 8 |
| proporciones y medidas | 9 | 9 (4,484 × 1,99 × 1,58) |
| uniones | 5 | 8 |
| cantos | 7 | 8 |
| materiales | 7 | 8 |
| textura | 7 | 8 |
| sombreado | 6 | 8 |
| nivel medio y lejano | 4 | 8 |
| uso (autos estacionados) | 8 | 8 |
| estilo común | 8 | 8 |
| optimización | 5 | 8 |

Global: **5,5 → 8**.

## Defectos encontrados y aplicados (de más a menos visible)
1. Lejano: chapón negro flotando bajo la cola → se quitó; el piso y la pared interior salen de las mismas secciones que la piel.
2. Pasarruedas: pestaña quebrada, en zigzag, cruzada con la chapa → revestimiento de plástico negro mate, apoyado en los vértices de la piel, que baja recto al zócalo.
3. Chapa con bultos junto al arco (labio de `seccion`) → labio quitado.
4. Lejano: arcos negros que sobresalían y luz sobre la rueda → arco cerrado por la propia piel.
5. Trompa casi igual a la del sedán → faros propios (cortos, proyectores rectangulares, firma en gancho), ranura fina y boca baja trapezoidal de panal.
6. Esquina baja del paragolpes con escalón (cambio de color del zócalo en una estación) → zócalo negro continuo.
7. Lejano: piloto atravesado por la chapa → lámina con una fila y una columna más, más separada.
8. Lejano: bordes de vidrios escalonados → más densidad de textura (mejora parcial).
9. Cola: dos varillas cromadas largas que parecían sueltas → manija corta de portón, emblema más arriba, moldura del paragolpes negra.
10. Cercano 9644 triángulos, recortado a 9500 sin aviso → 9420 de entrada (7401 tras la limpieza automática); molduras de ventanas más livianas.

## Queda más débil
- De muy cerca, los costados de los pasarruedas muestran un leve quiebre de sombra (estaciones de la piel).
- Lejano: arcos poligonales y leve escalonado en el borde inferior de los vidrios (presupuesto de 650).
- Medio: entra con 5926 y el taller lo simplifica a 2900; en las imágenes no se ve daño.
- Rayos de las llantas con un moteado fino de cerca (pieza de `auto_sedan.py`, no se tocó).

`auto_sedan.py` no se modificó: `seccion` y `arcos` se reemplazan en memoria desde `auto_hatch.py`.
