# Crítica: mostrador (módulo de 1 m)

| Punto | Borrador | Final |
|---|---|---|
| Silueta | 7 | 8 |
| Proporciones y medidas | 8 | 9 |
| Uniones | 5 | 8 |
| Cantos | 8 | 8 |
| Materiales | 6 | 8 |
| Textura | 6 | 8 |
| Sombreado | 5 | 8 |
| Nivel medio y lejano | 6 | 8 |
| Uso (empalme en fila) | 7 | 9 |
| Estilo común | 7 | 8 |
| Optimización | 6 | 8 |
| **General** | **6** | **8** |

## Problemas del borrador
El frente se leía como una cortina (16 pliegues finos, canaletas negras); manchas claras en la punta de las cañas; piso de los estantes negro (el forro interior asomaba 3 mm); barra gris plana bajo la tapa; costado rojo sin terminación; nivel lejano en 222 triángulos.

## Mejoras aplicadas
1. 12 cañas en vez de 16, con canaleta plana de 14 mm: se leen como listones y no como tela.
2. Canaletas y sombra propia más suaves (`fuerza_ao` .68).
3. Curva inferior más contenida (termina en y=-.375); zócalo acompañando (y=-.315).
4. Las cañas apoyan justo sobre un remate cortado con su misma inclinación; se fueron las manchas claras.
5. Moldura superior redondeada de acero cepillado con buña de sombra bajo la tapa.
6. Costados enmarcados: las dos molduras dan la vuelta.
7. Forro interior por debajo del piso del estante (ya no se ve negro); rincones de estantes oscurecidos para disimular la filtración de sol.
8. Tapa de cuarzo con nubes y grano suaves; perfil con menos triángulos.
9. Cajones con más densidad de textura y cerradura visible.
10. Panel lejano por cuartos (antes de repartirlo bien quedaba con franjas negras); cajones, estantes y forro fuera del nivel lejano: 140 triángulos.
11. En fila no asoma ninguna aleta entre módulos; solo se lee la junta de la tapa.

## Estado
1100/370/140 triángulos (máx. 1100/420/140), sin errores ni avisos.

## Lo más débil
- El nivel lejano pierde casi toda la curva inferior.
- De muy cerca la textura es blanda (256 px, unos 72 px/m).
- Queda un filete claro tenue en algunos estantes (sesgo de sombra del visor).
- El nivel cercano está en el tope de triángulos.
