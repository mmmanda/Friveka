# Crítica prod_latas (latas y frascos en dos niveles)
Puntaje 1–10, antes → después: silueta 7→8 · proporciones/medidas 9→9 · uniones 7→8 · cantos 6→8 (tapas de 10 → 14 lados) · materiales 8→8 · textura 6→8 (anilla legible, sin letra de 1 texel) · sombreado 8→8 · nivel medio 6→8 (665→569 vs 520) · nivel lejano 6→7 (207→196 vs 140, aviso) · uso 8→8 · estilo 8→8 · optimización 6→8.

## Mejoras (de la más visible a la menos)
1. Tapas de los envases de adelante: 10 → 14 lados (ya no son polígonos evidentes). APLICADA
2. Anilla de la lata: 34×9 mm → 42×16 mm, hundido oscuro alrededor, agujero negro y brillo en el borde, remache. Se lee a 1 m. APLICADA
3. Envases del nivel de abajo sin tapa (la bandeja de arriba los cubre): se paga el cilindro de 14 lados sin gastar triángulos de tapa. APLICADA
4. Fila trasera de arriba: 9 → 8 lados; filas del medio con su propia pieza (8 lados, detalle=1). APLICADA
5. Fila trasera de abajo (solo extremos): sin tapa, 8 lados. APLICADA
6. Texto de menos de 3 mm (ingredientes, lote, pie del código de barras) pasa a renglones nítidos en vez de letra de un texel que parpadea. APLICADA
7. Textura: lados de la etiqueta que no miran al frente a densidad .30 (antes .36) y fila trasera a .4 → más texels para el frente. APLICADA (a 384 px/m; el tope de 512 px sigue limitando el texto chico de cerca).
8. Nivel medio dentro de presupuesto: 665 → 569 (la ficha pide 520; sin avisos). APLICADA parcialmente.
9. Probado y deshecho: lámina única con tapas dibujadas para las filas del medio (huecos negros, se veía mal) y discos sin lados (el taller les agrega espesor y cuestan igual).
10. Pendiente: nivel lejano 196 vs 140; el simplificador no baja más sin deformar los frascos.
