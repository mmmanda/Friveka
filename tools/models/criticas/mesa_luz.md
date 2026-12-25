# Crítica mesa_luz (mesa de luz con velador)

| Punto | Antes | Después |
|---|---|---|
| Silueta | 8 | 9 |
| Proporciones y medidas | 9 | 9 |
| Uniones | 7 | 8 |
| Cantos | 8 | 8 |
| Materiales | 6 | 8 |
| Textura (nitidez, escala, costuras) | 5 | 8 |
| Sombreado | 6 | 8 |
| Nivel medio y lejano | 4 | 8 |
| Uso | 8 | 8 |
| Estilo común | 7 | 8 |
| Optimización | 6 | 8 |
| **Global** | **6** | **8** |

## Mejoras (de la más visible a la menos) — todas aplicadas
1. Pantalla plana: ahora tiene degradado cálido alrededor del foco, ribetes y costura (antes el degradado usaba la z de la pieza, desplazada al azar, y salía liso).
2. Nivel lejano: el libro se ve en los tres niveles (se fue la mancha oscura de la tapa).
3. Nivel lejano: velador unido (cuello de loza hasta dentro de la pantalla y varilla que ya no se descarta).
4. Veta borrosa: material propio con anillos definidos.
5. Cajón: frente biselado embutido con luz pareja; cuerpo rehecho sin booleana ni tapa oculta.
6. Tirador de aluminio azulado y flaco: barra de latón más gruesa, a juego con el velador.
7. Loza lisa: esmalte con variación y motas, pie sin esmaltar.
8. Etiqueta del libro: gastaba textura de más (uv 8 → 4,5) y es algo más grande.
9. Tapa y estante de 20 triángulos, patas de 6 lados, pantalla sin labio inferior, hojas de 3 caras.

Triángulos 1078/517/278 → 924/480/240. Sin errores.

## Queda débil
- Lejano en 240 (meta 160, aviso): bajar más exige sacar el libro (vuelve la mancha) o romper el velador.
- Lejano: la pantalla se ve de 4 lados.
- La sombra real de la pantalla corta la base de loza en dos tonos (es luz del juego, no textura).
