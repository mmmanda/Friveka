# Crítica: arbol_frondoso

## Puntaje (antes → después)
| Punto | Antes | Después |
|---|---|---|
| Silueta | 6 (bola densa con esquirlas) | 8 |
| Proporciones y medidas | 8 | 9 (4,6 × 4,0 × 6,4 exactos) |
| Uniones (ramas, copa) | 6 (ramas cortadas, casi ocultas) | 8 |
| Cantos / forma de hojas | 5 (planos triangulares grandes) | 8 |
| Materiales | 7 | 8 |
| Textura | 5 (manchones borrosos) | 8 (justo) |
| Sombreado | 6 | 8 |
| Nivel medio y lejano | 5 (cambiaban de color) | 8 (justo) |
| Uso | 8 | 8 |
| Estilo común | 7 | 8 |
| Optimización | 5 (tronco ocupaba media textura, 40 % usada) | 8 |

## Mejoras aplicadas (de la más visible a la menos)
1. Copa rearmada: 14 lóbulos redondeados de distinto tamaño, con entrantes; ya no es una bola.
2. Folíolos sueltos con forma de hoja (6 puntas), apoyados sobre la superficie real de cada lóbulo; reemplazan las estrellas angulosas.
3. Sin manchones: la sombra propia horneada se quitó (se copiaba en todas las repeticiones) y se pinta a mano.
4. Hojas horneadas más grandes y recortadas contra un fondo más oscuro.
5. Cuatro ramas más la guía central, visibles desde abajo; tronco un poco más grueso dentro de la copa.
6. Niveles medio y lejano del mismo color que el cercano; los 5 lóbulos chicos y las ramas no se dibujan de lejos (288 tri).
7. Normales de horneado redondeadas: el relieve disimula las facetas de los lóbulos.
8. Se corrigió la deformación de las copias (el ajuste de medidas sesgaba los objetos; ahora se aplica a la malla).
9. Corteza con surcos más marcados y más resolución; raíces más abiertas; cicatriz de poda discreta.

## Qué queda más débil
- A menos de 2 m de la copa las hojas horneadas se ven algo suaves y el borde de algunos lóbulos sigue poligonal (límite de 2800 tri y 512 px).
- El nivel lejano tiene la base de la copa bastante recta y el tronco fino; 288 tri contra una meta de 230 (tolerado, sin aviso).

## Nota sobre el taller (no se tocó)
- `hacer.py` usa normales ponderadas con peso 60: en mallas con bultos se desvían unos 30°. Los niveles medio y lejano además descartan las normales de `K.follaje`.
