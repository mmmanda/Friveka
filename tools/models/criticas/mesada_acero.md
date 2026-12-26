# Crítica: mesada_acero

## Puntaje (antes → después)
| punto | antes | después |
|---|---|---|
| silueta | 8 | 8 |
| proporciones y medidas | 9 | 9 |
| uniones (placa-pata, regatón) | 7 | 8 |
| cantos (placas, estante, rieles) | 5 | 8 |
| materiales (acero azulado) | 5 | 8 |
| textura (tornillos, 256 px) | 5 | 8 |
| sombreado (facetas en patas) | 6 | 8 |
| nivel medio y lejano (452 → 350 tri) | 5 | 8 |
| uso | 8 | 8 |
| estilo común | 7 | 8 |
| optimización (904/350/120, 53 % textura) | 6 | 8 |

## Mejoras aplicadas
1. Acero con color cálido (0xd6d3cc), metal 0,82 y rugosidad mayor: ya no refleja azul.
2. Bastidor interior real: ángulos en L (2 largos + 2 laterales espejados) visibles bajo la tapa.
3. Patas de 10 lados (antes facetadas con 8 al subir calidad).
4. Placas de pata con bisel; regatón con vástago de 6 lados y pie sin tapa inferior.
5. Salpicadero separado de la tapa con más densidad de textura (uv .45); textura 32 % → 53 %.
6. Tornillos más grandes y con relieve (cuatro en lugar de cinco).
7. Nivel 1: piezas chicas (placa, pie) solo de cerca → 350 tri (meta 350).
8. Travesaños y tuerca bajados a 6 lados; tapa sin esquina de salpicadero (menos puntos).

## 2.ª vuelta (segundo crítico)
9. Tornillos: relieve horneado era una mancha → ahora 4 cabezas hexagonales reales (6 lados, 16 mm, detalle=1), legibles de cerca, media y lejos (verificado en tecnica.png).
10. Cantos a mano en los perfiles: tapa (4 esquinas, r 3 mm), salpicadero (borde superior), labio del estante (esquinas inferiores). Salpicadero uv 1.0.
11. Placas de pata sin bisel (ocultas) para pagar los tornillos: 900/352/120, sin ERROR.

## Pendiente
Placas de pata y rieles con cantos vivos (ocultos bajo la tapa); presupuesto de cerca al límite (900).
