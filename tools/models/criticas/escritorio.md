# Crítica: escritorio de oficina pública (doble, faldón y cajonera)

Puntaje global: **6 → 8,5**

| Punto | Antes | Después | Qué queda |
|---|---|---|---|
| Silueta | 8 | 9 | |
| Proporciones y medidas (3,4 × 1,2 × 0,783) | 8 | 9 | |
| Uniones | 5 | 8 | la ménsula y la viga bajo la tapa son simples |
| Cantos | 6 | 8 | |
| Materiales | 6 | 8 | |
| Textura (nitidez, escala, costuras) | 5 | 8 | 152 px/m: a menos de 1 m los tornillos se ven pixelados |
| Sombreado | 5 | 8 | el costado de chapa de la cajonera queda muy oscuro y liso |
| Nivel medio y lejano | 8 | 9 | |
| Uso | 6 | 9 | sin partes móviles; queda libre arriba y para las rodillas |
| Estilo común | 6 | 8 | |
| Optimización | 5 | 9 | 1480 / 600 / 190, sin recorte forzado |

## Problemas encontrados y mejoras aplicadas (de la más visible a la menos)
1. Faldón y cajones verde oliva, sucios y con manchones: tono algo más cálido en los verticales, veta más pareja y sombra de contacto local (`K.ao = .32`).
2. Veta rústica y muy contrastada en la tapa: menos contraste, como melamina símil madera.
3. Huecos en las esquinas bajo la tapa (se veía el fondo) y tras el faldón: cara de abajo y dorso usan el mismo contorno que la pieza.
4. Canto de tapa y faldón borroso y manchado: 2,2 veces más textura en el canto, color de ABS más parejo y roce solo en la cara de arriba.
5. Pasacables por delante del faldón (el cable habría quedado colgando a la vista del público): pasaron detrás.
6. Tapa de 36 mm, tosca: ahora 30 mm, con esquinas de 5 tramos.
7. Faldón contra la ménsula: llega justo hasta ella; tornillos horneados con arandela (antes 304 triángulos).
8. Columna que nacía del pie sin unión: cordón de soldadura y canales de la tapa pasacables (horneados).
9. Junta entre tableros que parecía una rajadura: más fina y suave.
10. Sin señal de uso: roce satinado leve en el borde del empleado.
11. 1962 triángulos se recortaban solos a 1700: niveladores, manijas, viga y ménsula aliviados.

## Nota para otros modelos
`hacer.py` simplifica sin avisar si las piezas suman más que el máximo: el número de `info.json` no lo delata (marcaba 1699 con 1962 reales).
