# v1.66 — estado del trabajo (pausado a pedido del dueño por consumo)
**Alcance: solo la ciudad Capital** (x −1609..3511, z −1862..2978). Los demás departamentos quedan como están y más adelante se hacen de cero con esta misma técnica.
Nada de esto está conectado al juego todavía: el juego publicado funciona igual que la v1.65.

## Modelos: 120 únicos en `fichas.json` (se genera con `python fichas.py`)
| Estado | Modelos |
|---|---|
| Terminado, falta crítico | silla (referencia) |
| Borrador que construye sin errores, faltan vueltas de mejora y crítico | arbol_frondoso, ascensor_puerta, cama, escritorio, estante_libros (niveles medio y lejano pasados de triángulos), farol, gondola, mesa, mesada_cocina, mostrador, puerta, puerta_vidrio, sofa |
| Borrador con errores del control automático | banco_plaza, prod_botellas, puerta_edificio, semaforo |
| Cortado a mitad de una edición | heladera_exhibidora (error de sintaxis, línea 15), prod_cajas (sin construir) |
| Sin empezar | los otros 100, incluidos los autos |

Ningún borrador pasó todavía por el agente crítico.

## Cómo seguir
- Un agente modelador y otro crítico por modelo. Consigna corta: «Leé y seguí `tools/models/MODELADOR.md` (o `CRITICO.md`) con `<id>` = mesa».
- 20 agentes a la vez saturan los 4 núcleos: más no acelera. Menos agentes gastan menos por minuto.
- Imágenes de los modelos viejos: `antes/<id>.jpg`. El taller (construcciones e imágenes) vive fuera del repositorio y se regenera con `hacer.sh <id>`.
- Si el contenedor es nuevo: `python3 -m venv V && V/bin/pip install bpy==5.3.1 numpy pillow meshoptimizer==0.2.30a0`, y usar `BLENDER_PY=V/bin/python TALLER=<carpeta>`.
- Reglas del dueño: ver `GUIA.md`. Tres niveles de detalle (≈2200/700/240); el de 36 triángulos quedó descartado.

## Motor (escrito, SIN probar)
- `empaquetar.py`: junta los modelos en atlas por conjunto → `assets/models/`. No se ejecutó nunca.
- `src/models.js`: `iniciarModelos`, `pedir(conjunto)`, `Grupo.add(id,x,y,z,giro,color)`, `objeto(id,color)` para autos propios, `actualizarModelos(camera)` por cuadro.
- `src/propmat.js`: material común + `luzInterior` (sin sol adentro) + `ambienteInterior`.
- Falta: usarlo en `props.js` (árboles, faroles, semáforos, autos; solo Capital), en `ix/*` (muebles de locales) y en `econ.js` (puestos de trabajo).

## Interiores reales (diseño decidido, sin escribir)
- En Capital hay 418 locales con interior propio y **28 edificios genéricos** (frentes de 20 a 270 m, 2 a 11 pisos, casi todos con vidrieras en planta baja). El departamento del jugador está en uno de esos 28.
- Módulo de fachada = 4 m (`round(L/4)` por lado). Un portal cada ~28 m sobre los lados que dan a la calle; el resto de la planta baja son locales.
- Detrás del portal: hall de 4 m de ancho y 8,5 de fondo → palier con ascensor y escalera en U (tramos de 3 m, ancho 2,55 m). Pisos altos: departamentos al frente (fondo 8,5 m), pasillo de 1,8 m y núcleo detrás.
- Departamentos de 1, 2 o 3 módulos (34, 68 o 102 m²) con paredes solo en los límites de módulo para no cortar ventanas; reparto, muebles y colores distintos por semilla.
- Cantidad y altura de pisos: las de `city.js` (planta baja 4,2 m + `round((alto-4,2)/3,4)`). Ventanas interiores donde la fachada las dibuja.
- Puertas que giran, ascensor que se mueve, vecinos que abren; colisiones con altura y `floorAt`; radio del jugador adentro ~0,25 m. Sin teletransporte.
- Después, una revisión aparte: puertas, escaleras conectadas, recorrido, nada atravesando paredes.

## Errores conocidos para corregir en la v1.66
1. Reiniciar progreso borra `friveka.home.v1` en vez de `v2` (y no `friveka.home.in`): siempre queda el mismo departamento.
2. Las luces del departamento quedan encendidas en toda la ciudad.
3. Quedan textos y emojis en la pantalla principal (velocímetro, aviso de acción, trabajo, cartel del depto).
4. El botón dice "Subir" cuando la acción es entrar.
5. El informe de choque habla de una deuda que no se guarda, y tiene un "Cancelar" inútil.
6. Nubes con cortes rectos en celulares.
7. Sillas y mesas hundidas 25 cm en el piso de los locales.
