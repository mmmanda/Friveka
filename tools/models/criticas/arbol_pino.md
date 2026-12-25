# Crítica: arbol_pino

## Puntaje (antes → después)
| Punto | Antes | Después |
|---|---|---|
| Silueta | 7 (pisos claros, bordes de dientes rectos) | 8 |
| Proporciones y medidas | 9 (3,8 × 3,8 × 7,6 exactos) | 9 |
| Uniones (ramas/faldón/tronco) | 7 | 8 |
| Cantos / forma de ramas | 6 (planos en punta) | 7 (siguen siendo láminas sin transparencia) |
| Materiales | 7 | 8 |
| Textura (nitidez, escala) | 6 (agujas borrosas, 81 px/m, bajo contraste) | 7 (agujas más contrastadas; el límite es 512 px) |
| Sombreado | 6 (lado en sombra muy oscuro, envés uniforme) | 8 |
| Nivel medio y lejano | 8 | 8 (lejos 231 tri vs 230) |
| Uso (vereda, tronco a 1,7 m) | 8 | 8 |
| Estilo común | 7 | 8 |
| Optimización | 7 (copia de piñas y tronco gastaban triángulos/textura) | 8 (2765 / 850 / 231) |

## Mejoras aplicadas (de la más visible a la menos)
1. Textura de agujas con más rango tonal (puntas claras 0x8ebA5c, huecos más oscuros entre ramitas): los penachos se leen y las ramas dejan de verse como planos lisos.
2. Lado en sombra menos oscuro: tonos mínimos más altos, degradé propio hacia el tronco más suave y faldón menos negro.
3. `K.follaje` con centro bajo (0,0,−1,2) y mezcla .42: las normales del nivel cercano miran más hacia el cielo, así el lado opuesto al sol no se hunde (solo vale en el cercano; medio y lejano recalculan normales).
4. Envés distinto en A y B: panel propio `envB` en el atlas (antes un solo envés para todos los pisos), con ramitas leñosas visibles y agujas más claras.
5. Dientes en horqueta también en las ramas B (pisos medios): el borde deja de ser una recta (+124 tri, compensados abajo).
6. Puntas de los dientes más caídas (−3,6 cm relativos) para un tejado más curvo.
7. Reparto de textura: tronco, guía, faldón y envés con menos densidad; dientes igual que el haz.
8. Tronco de 12 lados (antes 9): la base ya no es un hexágono; la guía queda solo en el nivel cercano (la tapa el faldón).
9. Piñas con perfil de 4 puntos (−28 tri, no se notan).

## Qué queda más débil
- De cerca las ramas siguen siendo láminas con dientes: sin transparencia no hay más borde plumoso posible dentro de 2800 tri.
- Agujas algo suaves a menos de 2 m (78 px/m, 54 % de uso: el empaquetado de triángulos sueltos desperdicia atlas).
- Nivel lejano en 231 tri (1 sobre 230, sin aviso del taller).
