# Crítica: cama_hospital (cama articulada, tableros plásticos 0x1f8aa8)

Puntaje global: **6,5 → 8** (nivel lejano 6 → 7: queda sobre la meta de 260 triángulos)

| Punto | Antes | Después | Qué queda |
|---|---|---|---|
| Silueta | 8 | 8 | |
| Proporciones y medidas (2,191 × 3,022 × 1,5 vs ficha 2,2 × 3,0 × 1,5; dentro de ±2 %) | 9 | 9 | sin geometría ajena |
| Uniones | 7 | 8 | |
| Cantos | 7 | 8 | |
| Materiales | 8 | 8 | |
| Textura (nitidez) | 6 | 8 | tarjeta y control uv 3 → 9; chasis y soportes uv 0,3–0,35. Densidad 60 → 62 px/m, uso 59 → 63 % |
| Sombreado | 8 | 8 | |
| Nivel medio y lejano | 6 | 7 | nivel 2: 442 → 403 (meta 260); sin manchas grises; la tarjeta no se ve de lejos |
| Uso | 8 | 8 | ruedas, barandas y columnas empalman |
| Estilo común | 8 | 8 | |
| Optimización | 6 | 8 | 2508/994/442 → 2417/947/403 |

## Mejoras aplicadas (de la más visible a la menos)
1. Manta: la caja se cambió por una superficie con caída. Tiene ondas a lo largo, festón en el borde que cuelga, cierre en el pie y espesor de 14 mm. Los pliegues ya son geometría.
2. Tarjeta "CAMA 12" y control: uv 3 → 9, ya se lee el texto y se ven las flechas.
3. Textura reasignada: el chasis, las columnas, los soportes, el somier y la sábana pasaron a uv bajo. Los tableros subieron a uv 1,5.
4. Ruedas: de 12 a 16 lados, con canto mayor (b .012).
5. Presupuesto: columnas con perfil más simple, almohada y larguero con menos subdivisión, agarre y cable más baratos, tableros nu 9 → 7 y recortes de asa más simples. Con eso el nivel cercano queda por debajo de 2700, sin recorte automático.
6. Doblez de la sábana: más grueso (35 mm) y con n=1, visible solo de cerca.
7. Barandas: sección de 5 lados (antes 6).
8. Nivel lejano: se probó manta abierta (e=0) y tableros con nu=5. La manta se rompía en gris y los tableros quedaban ochavados. Se deshicieron.

## Pendiente
- Nivel 2 en 403 contra 260. Lo que lo sostiene son los tableros con asa recortada (~80 triángulos cada uno) y las barandas (~36 cada una), por las costuras de UV.
- Las ruedas se ven poligonales de muy cerca.
