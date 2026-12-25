# Crítica: farol

## Puntajes (antes → después)
silueta 8→9 · proporciones y medidas 8→9 · uniones 7→9 · cantos 8→8 · materiales 6→8 · textura 4→8 · sombreado 4→8 · medio y lejano 5→8 · uso 8→9 · estilo común 7→9 · optimización 6→8 · **global 5,5 → 8,5**

## Fallas del borrador
- Las piezas del nivel lejano entraban al horneado como superficies reales: brazo casi negro y manchado, fuste con rayas.
- Aletas de la luminaria horneadas: a 116 px/m se veían como rayones.
- Fuste con manchado y grano comprimidos 12 veces (rayas); jaula de 18 mm que ensuciaba pernos y cartelas.
- Junta de la tapa y prisioneros del manguito anunciados en el código y sin hacer.
- Raya de la tapa del equipo con la cara invertida.

## Mejoras aplicadas (de la más visible a la menos)
1. Piezas lejanas con `version_alta` de un triángulo escondido: ya no manchan las reales.
2. Material propio para el caño (`poste`): manchado amplio y suave, sin grano, con un salpicado leve al pie.
3. Cinco aletas reales en la luminaria (90 triángulos, solo de cerca).
4. Nivel lejano rehecho: caño hexagonal con la curva mejor seguida, sin quiebres grandes ni fuste hundido.
5. Jaula de horneado de 18 a 12 mm.
6. Junta oscura alrededor de la tapa de registro.
7. Chapita con número de columna "047" sobre la tapa.
8. Prisioneros en el manguito.
9. Menos textura para las piezas lejanas invisibles de cerca (más para el resto).
10. Raya de la luminaria con la cara hacia afuera.

## Quedó más débil
- En el nivel lejano la tapa y sus calcos salen borrosos y repetidos atrás (textura reflejada); solo se nota con zoom.
- El nivel lejano muestra el brazo en tramos rectos (148 de 150 triángulos).
- Aviso "caras hacia adentro": falso positivo (el difusor está abierto arriba, tapado por el cuerpo, y lejos del origen); las normales revisadas apuntan hacia afuera.
