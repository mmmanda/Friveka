# Crítica: farola_plaza

| Punto | Antes | Después |
|---|---|---|
| Silueta | 8 | 8 |
| Proporciones y medidas | 9 | 9 |
| Uniones | 7 | 8 |
| Cantos | 8 | 8 |
| Materiales | 7 | 8 |
| Textura | 6 | 8 |
| Sombreado | 6 | 8 |
| Nivel medio y lejano | 7 | 8 |
| Uso (encaje en la plaza) | 8 | 8 |
| Estilo común (con `farol`) | 8 | 8 |
| Optimización | 8 | 8 |
| **Global** | **7** | **8** |

## Mejoras pedidas (de la más visible a la menos)
1. Arcos del vidrio dentados (lámina horneada de 11 mm a ~90 px/m).
2. Tableros del pedestal invisibles: negro sobre negro.
3. Parche claro en el copete: un gajo entero del techo se encendía con el sol.
4. Nivel lejano sin volutas.
5. Rayitas claras bajo el alero, donde el aro atravesaba el techo.
6. Poca densidad de textura en el pedestal.
7. Luz propia del vidrio encendida también sobre la carpintería pintada.
8. Voluta que no llega a apoyar bien en la bandeja.
9. Roseta sin lectura.

## Aplicado (las 9)
- Arcos y travesaño calculados en el material del vidrio, con borde suave; sin luz propia en las líneas.
- Molduras en gris más claro, fondo de tablero oscuro y roseta clara; pedestal uv 1,25 → 1,7.
- Techo con chapa más mate (rugosidad .52–.66, metal .08) en los tres niveles.
- Volutas lejanas: láminas quebradas de dos caras (lejano 140 → 170 triángulos, máximo 170).
- Aro y techo comparten el borde interior; voluta llega 7 mm más arriba.

Resultado: 1700/550/170 triángulos, 0,70 × 0,70 × 4,70 m, textura 256 (92 px/m, 61 %), sin errores ni avisos.

## Queda más débil
- Las volutas son caños de 4 lados: de muy cerca se ven los quiebres (no hay triángulos libres).
- Hay una marca oscura mínima en el encuentro del pedestal con el cuello.
