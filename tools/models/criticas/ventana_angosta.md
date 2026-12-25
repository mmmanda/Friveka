# Crítica: ventana_angosta (dos hojas de abrir con banderola)

## Puntaje (antes → después)
| punto | antes | después |
|---|---|---|
| silueta | 8 | 8 |
| proporciones y medidas | 9 | 9 |
| uniones (marco, hoja y herrajes se confunden) | 7 | 8 |
| cantos (testas de molduras sin filo) | 7 | 8 |
| materiales | 8 | 8 |
| textura (herrajes blandos; 16 % del atlas en el plano lejano) | 7 | 8 |
| sombreado | 8 | 8 |
| nivel medio y lejano | 7 | 8 |
| uso (apoya en la pared, va de a pares) | 8 | 8 |
| estilo común con ventana.py | 8 | 9 |
| optimización | 7 | 8 |
| **general** | **7** | **8** |

## Mejoras aplicadas (de la más visible a la menos)
1. Bisagras de las hojas: de plaquitas planas a cilindros de dos nudillos con ranura oscura.
2. Bisagras de la banderola: cilindros horizontales con nudillos.
3. Manija: barra hexagonal redondeada sobre roseta gris (se ve también en el nivel medio).
4. Sombra de contacto pintada bajo bisagras y pestillo: los herrajes se despegan del blanco.
5. Encuentro hoja-marco: línea de sombra en el canto de las hojas y en el borde de la luz del marco.
6. Tapajunta con las dos juntas dibujadas.
7. Filo claro en las testas del alféizar y del guardapolvo.
8. Tapitas de desagüe con ranura.
9. Herrajes con el doble de densidad de textura.
10. Lejano: juntas más marcadas (travesaño, hojas, umbral, dintel), marcas de manija y pestillo.
11. Optimización: plano lejano y mochetas con menos textura; fuera la testa del travesaño, que quedaba dentro de la jamba.

Triángulos 682 / 320 / 90 (máximos 800 / 320 / 90), sin errores ni avisos. ventana.py sin cambios.

## Queda más débil
- 85 px/m: ingletes y juntas se ven blandos en primer plano.
- El nivel medio está justo en el máximo (lo ajusta el simplificador: la nariz del alféizar se suaviza y las bisagras quedan solo como marca oscura).
