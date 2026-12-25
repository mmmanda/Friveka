# Crítica: arbol_bajo (lapacho) — tercera pasada: copa replanteada

| Punto | Antes | Después |
|---|---|---|
| Silueta | 7 | 9 |
| Proporciones y medidas | 9 | 9 (3,6 × 3,6 × 4,65) |
| Uniones | 8 | 8 |
| Cantos | 8 | 8 |
| Materiales | 8 | 8 |
| Textura (nitidez) | 7 | 8 |
| Sombreado (facetas) | 7 | 8 |
| Nivel medio y lejano | 8 | 8 |
| Uso / estilo común | 8 | 8 |
| Optimización | 8 | 8 (2761 / 838 / 186; textura 46 %) |
| Copa liviana | 6 | 9 |

## Problemas hallados (todos atacados)
1. Domo borroso asomando arriba de cerca. 2. Copa maciza, sin cielo entre las flores. 3. Caras planas de núcleos desde abajo.
4. Ramas tapadas. 5. Sombra en el piso como un bloque. 6. Poca resolución para las flores (atlas gastado en racimos).
7. Flores de la panza sin mirar hacia abajo. 8. Lejano angosto, liso y con textura corrida.

## Aplicado
1. Fuera los núcleos; el domo ya no existe de cerca ni de medio.
2. 20 ramilletes como cáscaras huecas de flores sueltas (~388) + 40 hojas; se ven ramas, ramitas y cielo.
3. Flores de la panza mirando hacia abajo y algo más grandes; pétalos con ranura y largo desparejo.
4. Nivel medio propio: 100 manojos de 5 pétalos con textura de racimo.
5. Nivel lejano propio: cuerpo de contorno irregular con desplegado cilíndrico continuo y flores legibles.
6. Atlas reducido (2048×1536) y más densidad para flor y hoja.

## Nota técnica
`hacer.py` no permite piezas exclusivas de un nivel. Dentro de `src/arbol_bajo.py`, la clase `Solo(n)` se pasa como `detalle`
(el taller evalúa `detalle >= nivel`). Si cambia esa comparación en `hacer.py`, hay que revisarlo.

## Lo más débil
- De medio a lejos la copa pasa de calada a maciza (no hay presupuesto para huecos en 230 triángulos).
- Muy de cerca los pétalos tienen borde recto (un triángulo cada uno).
- Las flores son de una sola cara: desde abajo algunas se ven de canto.
