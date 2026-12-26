# Crítica: contenedor

## Puntaje inicial (antes → final)
| Punto | Antes | Final | Nota final |
|---|---|---|---|
| Silueta | 8 | 9 | |
| Proporciones y medidas | 8 | 9 | 2,8 × 2,0 × 1,55 exactas |
| Uniones | 7 | 8 | ruedas tocan la cuba en los tres niveles |
| Cantos | 8 | 8 | |
| Materiales | 8 | 8 | ruedas oscuras, se leen poco |
| Textura (nitidez, escala) | 5 | 8 | 70 → 109 px/m, 60 → 72 % usada |
| Sombreado | 7 | 8 | sin rendijas de luz en la sombra |
| Nivel medio | 7 | 8 | 849 triángulos |
| Nivel lejano | 2 | 8 | 224 triángulos, con ruedas; queda un filo claro bajo la tapa |
| Uso | 8 | 8 | no tiene partes móviles |
| Estilo común | 8 | 8 | |
| Optimización | 5 | 8 | mitades repetidas; el taller ya no recorta |

## Mejoras (todas aplicadas)
1. Nivel lejano armado a mano (cuba, reborde, tapa, etiquetas, ruedas de 6 lados): antes las ruedas desaparecían y la cuba atravesaba la etiqueta (345 → 224 tris).
2. Etiquetas nítidas: menos texto, letra más grande, atrás y costados comparten textura.
3. Etiqueta frontal más grande (1,02 × 0,68 m).
4. Cuba hecha como media pieza girada 180°, tapa como media reflejada: más textura para todo.
5. Ruedas más grandes (Ø 23,6 cm), maza y horquilla más gruesas, tocan el piso de la cuba.
6. Reflectivos más grandes y también atrás.
7. Tapón de desagüe y cartelas bajo el reborde (horneadas; se notan poco).
8. Piso de la cuba con el mismo contorno que la pared (se colaba luz en la sombra).
9. Biseles quitados en platos y soportes: la malla real pasaba de 2600 y el taller la recortaba.

## Aviso para quien toque el taller
`hacer.py` poda las ruedas en el nivel lejano. `src/contenedor.py` (`nivel_lejano`) lo resuelve reemplazando
`simplificar` solo cuando lleva `SIMPLIFY_PRUNE`. Depende de ese nombre y de esa marca: si cambian, el arreglo se
apaga sin avisar y vuelven las ruedas podadas. Revisar `tecnica.png` después de tocar el simplificador.
