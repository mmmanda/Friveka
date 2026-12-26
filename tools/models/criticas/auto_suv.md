# Crítica: auto_suv

## Puntajes (antes → después)
| Punto | Antes | Después |
|---|---|---|
| Silueta | 7 | 8 |
| Proporciones y medidas | 8 | 8 (4,96 × 1,99 × 1,76 m) |
| Uniones | 5 | 8 (pasarruedas con moldura real, rayos sin dientes) |
| Cantos | 7 | 8 |
| Materiales | 7 | 8 |
| Textura (nitidez, escala, costuras) | 5 | 8 (rayos con más texeles, sin moteado; borde del arco sin escalera) |
| Sombreado | 6 | 8 |
| Medio y lejano | 5 | 8 (arcos redondeados, vidrios alineados, parrilla nítida) |
| Uso | 8 | 8 (interfaz con el sedán intacta) |
| Estilo común | 8 | 8 |
| Optimización | 7 | 8 (6965 / 2900 / 649, sin errores ni avisos) |

General: **6,5 → 8**.

## Hallazgos (de lo más visible a lo menos)
1. **Las protecciones de los pasarruedas no se veían**: la pieza `arco_del/arco_tras` tenía las caras invertidas (culling) y lo que se veía era la banda negra de la piel, con borde dentado de un texel.
2. Rayos de la llanta moteados/escalonados: la isla UV del rayo era diminuta y estirada.
3. Pasarruedas poligonal de cerca: pocas estaciones en las esquinas cuadradas de la superelipse.
4. Lejano: arcos en trapecio (4 estaciones por rueda) y vidrios escalonados (estaciones que no coincidían con los bordes de vidrio).
5. Lejano: parrilla borrosa (128×64 a 1/3 de densidad).
6. Rueda lejana con tapa interior invisible gastando triángulos.
7. Molduras de cintura/marco de ventanillas con una estación por cada corte de los arcos (triángulos de más).
8. Arcos con tres filas de materiales distintos en tiras de 2 cm (borde de color dentado).

## Aplicado
- Arcos: caras al derecho, un solo material, borde superior que sube por encima de la banda negra de la piel (borde geométrico limpio, 2,5 mm de resalto), uv 1,1.
- Estaciones del pasarruedas por coseno (1, .96, .90, .82, .70, .50, .25, 0): esquinas más redondas.
- Ruedas propias (copia del taller del sedán): rayo con uv 1,9; cubierta 28 lados; rueda lejana de 10 lados sin tapa interior.
- Lejano: 21 estaciones alineadas a los bordes de vidrio y a c = 1/.85/.70 de cada arco; parrilla 256×128 con ala cromada y listones, densidad ×3.
- Molduras de ventanillas ralas (cada 7,5 cm salvo parantes): −150 triángulos, que evitaron que el nivel cercano pasara el tope y se simplificara a la fuerza.

## Lo más débil que queda
- Lejano: los arcos siguen algo angulosos (el tope de 650 triángulos no deja más estaciones).
- Las patas de los arcos llegan al piso como un guardabarros; algo pesadas.
- Manchas grises suaves (AO) alrededor de los arcos en la chapa.
- La llanta de los niveles medio/lejano no tiene rayos modelados (solo dibujados).
