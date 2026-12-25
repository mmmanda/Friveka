# Crítica: silla (casco plástico con patas de caño)

Puntaje global: **6 → 8,5**

| Punto | Antes | Después | Qué queda |
|---|---|---|---|
| Silueta | 8 | 9 | |
| Proporciones y medidas (0,40 × 0,403 × 0,878) | 9 | 9 | |
| Uniones | 4 | 9 | |
| Cantos | 5 | 8 | esquinas del casco se ven facetadas muy de cerca |
| Materiales | 7 | 9 | |
| Textura (nitidez, escala, costuras) | 6 | 9 | 225 → 272 px/m, uso 53 → 76 % |
| Sombreado | 5 | 9 | |
| Nivel medio y lejano | 7 | 8 | a 240 triángulos la ranura queda triangular y la parte de arriba, ochavada |
| Uso | 8 | 9 | sin partes móviles |
| Estilo común | 8 | 9 | |
| Optimización | 6 | 8 | 2200 / 700 / 240 |

## Problemas encontrados y mejoras aplicadas (de la más visible a la menos)
1. El casco flotaba sobre el caño (luz de 4 a 25 mm): los largueros ahora copian la panza del asiento y los travesaños la tocan.
2. La ranura, cortada con booleana, dejaba cortes y sombras falsas: ahora está en la propia malla, con borde redondeado.
3. Canto del casco quebrado y sin grosor: labio redondeado continuo de 9 mm en el contorno y en la ranura.
4. Superficie lisa, sin molde: nervio perimetral y aro de refuerzo de la ranura, dibujados en un mapa en coordenadas del casco (0 triángulos).
5. Tornillos de acero que parecían agujeros grises: remaches bajos del color del casco.
6. Sin uso: roce suave (más claro y satinado) en el asiento y el respaldo, solo en la cara de sentarse.
7. Contorno ondulado y arriba irregular: ancho suavizado, esquinas en arco y remate apenas curvo.
8. Regatones verticales en patas inclinadas: ahora siguen la pata y apoyan planos.
9. Sin fijación por debajo: chapitas entre travesaños y casco.
10. Textura desaprovechada: UV propias del casco (dos caras y labio) y caños largos partidos en tramos.

## Nota para otros modelos
`solo_relieve` hace hornear desde la versión alta a todo el modelo: una pieza que toca a otra (caño contra casco) queda estampada en su textura. Acá se evitó dibujando el molde en una imagen.
