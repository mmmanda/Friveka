# Crítica: semáforo

| Punto | Antes | Después |
|---|---|---|
| Silueta | 6 (viseras pegadas al aro, casi invisibles) | 9 |
| Proporciones y medidas | 8 | 9 (0,35 × 0,51 × 4,3 m) |
| Uniones | 7 (bisagra flotando) | 9 |
| Cantos | 8 | 8 |
| Materiales | 7 (todo el mismo negro) | 8 |
| Textura | 8 | 8 |
| Sombreado | 6 (manchas negras en la columna lejana) | 9 |
| Nivel medio y lejano | 5 | 8 |
| Uso (disco encendido del juego) | 9 | 9 (verificado en y=-0,40: nada lo tapa) |
| Estilo común | 8 | 8 |
| Optimización | 8 | 8 (1866 / 636 / 198) |

Global: 6,5 → 8,5. Lentes, centros (z 4,05 / 3,75 / 3,45), colores y anclajes sin cambios.

## Mejoras aplicadas (de la más visible a la menos)
1. Viseras acampanadas: radio en la punta 14,25 cm (antes 12,45), más largas arriba y en los costados.
2. Textura propia de visera (sin triángulos): exterior más claro, interior mate y canto gastado claro.
3. Columna lejana sin sombras negras: tres tramos de 8 caras; el de arriba reusa la textura de un tramo limpio.
4. Viseras medias y lejanas: se hornea una y se copia a las otras dos (sin astillas claras).
5. Cuerpo un punto más claro (0x272b30) para que se lea la forma contra las viseras.
6. Contratapa con tornillos en la espalda de cada cuerpo (horneada).
7. Bisagra apoyada en la puerta.
8. Placa de base de 112 a 104 mm de fondo, para dar ese largo a las viseras.
9. Lente lejana de 9 a 10 lados; brazos lejanos sin la cara de arriba.

## Queda más débil
- Con la luz apagada, a más de 15 m las lentes se ven muy oscuras (así lo pide la ficha).
- El canto claro de las viseras es fino a la densidad de 256 px.
- `SinSombra` (en el src) depende de cómo `hacer.py` recorre las copias: si cambia, las copias lejanas vuelven a ennegrecer la pieza de cerca.
