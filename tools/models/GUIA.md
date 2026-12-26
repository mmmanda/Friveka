# Taller de modelos de Friveka — guía común (obligatoria para todos)

Friveka es una ciudad argentina 3D que corre en el navegador de un celular. Se rehacen TODOS los objetos (antes eran cajas lisas).
"Modelo" = un objeto (una silla), no un lugar. El mismo modelo se usa en todos los sitios donde aparece ese objeto.

## Lo que pidió el dueño del proyecto (manda sobre todo lo demás)
1. **Menos cúbico, más realista y profesional.** Formas reales: curvas, caños doblados, cantos redondeados, tapizados, piezas que encajan. Si el objeto real tiene una curva, el modelo también.
2. **Conservar medidas y escala** de la ficha (se controlan solas: ±2 %). No agrandar, no agregar pisos ni cuerpos.
3. **Conservar la identidad**: mismo objeto, mismos colores principales que el modelo viejo (`antes/<id>.png`), solo que bien hecho.
4. **Sin geometría innecesaria**: nada que no se vea, nada que se pueda hornear. Tiene que correr en un celular de gama baja.
5. **Un solo estilo** entre todos los agentes: el de abajo.
6. **No hay apuro.** Cuidar cada detalle. Nada de "suficientemente bueno".

## Dirección artística: realismo limpio
- Objeto real y actual que se ve en Argentina, bien mantenido: uso leve en cantos y zonas de contacto, nunca mugre ni óxido (salvo que la ficha lo pida).
- Primero la **silueta** (reconocible a 15 m), después las partes grandes, después las uniones (cómo se apoya, se atornilla, se abre) y al final el detalle fino.
- **Cantos**: todos con radio. Chapa y plástico 1,5–3 mm · madera 2–6 mm · piedra 3–10 mm · tapizado 15–50 mm. Ningún filo perfecto.
- **Espesores reales**: chapa 1–2 mm (con doblez), melamina 18 mm, vidrio 6–10 mm, caño 20–40 mm de diámetro.
- **Colores comunes**: madera clara 0xc9a06a, media 0x9a6a3c, oscura 0x5d3b22 · melamina blanca 0xf1efea · negro pintado 0x2a2c30 · gris 0x8d9196 · plástico negro 0x1f2124 · hormigón 0xa9a7a1 · hoja 0x3f7a34. Usar los materiales del kit antes que inventar.
- **Contraste moderado**: la textura acompaña, no grita. Vetas, tramas y poros a tamaño real.
- **Marcas**: nada de logos ni marcas reales. Etiquetas y pantallas: textos cortos inventados en español, legibles y bien diagramados (dibujados con PIL a buena resolución).
- **Zona de tinte**: donde la ficha dice `tinte`, esa parte se pinta blanca/gris muy clara con `tinte=1` y el juego le pone el color de cada lugar.
- Los personajes son countryballs (bolas de 1,4 m de alto, ojos blancos **sin pupilas**). No poner personas, manos ni caras en ningún modelo ni etiqueta.

## Ejes y origen
Blender, metros. X = ancho (derecha), **−Y = frente**, Z = arriba. Origen en el centro de la base, apoyado en Z=0 (salvo que la ficha diga otra cosa).
`medidas` = [ancho X, fondo Y, alto Z]. Los autos apuntan a +X.

## Presupuesto
- `tris` = máximos de [cerca, medio, lejos]. Los niveles medio y lejos los genera el taller solo desde el de cerca; el de lejos es el más bajo que se ve en el juego y **tiene que verse bien** (revisarlo en `tecnica.png`).
- `detalle=0` en piezas chicas (solo de cerca), `detalle=1` (cerca y medio). El resto se ve siempre.
- Tornillos, ranuras, rejillas, costuras, juntas, relieves bajos: `K.solo_relieve(...)` → se hornean, cuestan 0 triángulos. Tienen que sobresalir ≤ 5 mm de la superficie que los recibe (`K.jaula` si hace falta más).
- Piezas repetidas o simétricas: `K.copias` / `K.espejo` comparten textura (más nitidez con el mismo espacio). Apuntar a ≥ 55 % de textura usada.
- Piezas huecas o tapadas: no modelar el interior invisible ni las caras ocultas contra el piso o la pared.

## El kit (`kit.py`, leerlo entero: son funciones cortas)
```python
from kit import *
def modelo(K):
    m = K.madera(0x9a6a3c, eje='X')                 # veta a lo largo de X de la pieza
    K.caja((1,.6,.04), (0,0,.70), m, r=.004, base=True)   # tamaño, posición; r = canto redondeado
```
Materiales: `madera(c,eje,veta,brillo,tinte,listones)` `melamina` `pintura(c,brillo,tinte,desgaste)` `plastico(c,brillo,tinte)` `metal('acero|cromo|aluminio|hierro|dorado|cobre|galvanizado',eje=)` `tela(c,trama,tinte,arrugas)` `cuero` `goma` `ceramica` `piedra('hormigon|granito|marmol|terrazo|revoque')` `hoja` `tierra` `corteza` `vidrio(c,opacidad)` (transparente) `vidrio_opaco` (oscuro, barato) `luz(c,fuerza)` `liso` `lamina(img)` y `material(nombre, fn)` a medida.
Piezas: `caja` `cil` `torno(perfil[(r,z)])` `esfera` `cano(puntos, r)` + `curvar(puntos, radio)` para codos · `extruir(poli2D, h, eje, huecos)` + `rrect` `circ` · `loft(aros)` · `superficie(f(u,v), nu, nv, e=espesor)` · `almohadon` · `pieza(verts,caras)` · `cartel(img,ancho,alto)` · `texto`.
Operaciones: `biselar` `suavizar` (subdivisión) `espesor` `cortar(o, cortantes…)` `copias(o,[((x,y,z),rotz)…])` (desplazamientos respecto de la pieza original) `espejo(o,'X')` `solo_relieve(o…)` `version_alta(baja, alta)` `follaje(o, centro)` `parte('hoja')` (partes móviles) `vista(nombre, ojo, mira, fov)` (hasta 4 primeros planos propios en `detalle.png`).
También vale usar `bpy`/`bmesh` directo sobre el objeto que devuelve cada función. Curvas: `suave(puntos,n)`, `bezier(puntos,n)`.
Fuentes para carteles: `ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', n)` o las que haya en `fc-list`.
Ejemplo de referencia terminado: `src/silla.py`.

## Cómo trabajar
1. Leer esta guía, `kit.py`, `src/silla.py`, la ficha en `fichas.json` y mirar `antes/<id>.png` si existe (`$TALLER/antes/`).
2. Pensar el objeto real: listar sus piezas con medidas y cómo se unen. Recién ahí escribir `src/<id>.py`.
3. `bash /home/user/friveka/tools/models/hacer.sh <id>` → control automático + 3 imágenes en `/tmp/claude-0/s/874301402137/scratchpad/taller/<id>/`: `vista.png`, `detalle.png`, `tecnica.png`. **Mirarlas con Read siempre**: son la luz y el material reales del juego. Tarda ~10–20 s (hay cola compartida: puede esperar turno).
4. Corregir y repetir hasta que no haya ERROR y no se te ocurra una mejora visible más.
5. Trabajar en primer plano, sin procesos de fondo ni esperas largas.

## Límites
- Escribir SOLO `src/<id>.py` (y `criticas/<id>.md` si sos crítico). No tocar `kit.py`, `hacer.py`, `fichas.json`, el juego ni los modelos de otros. Si el kit tiene un error, resolverlo dentro de tu archivo y avisarlo en el informe.
- No usar git, no instalar nada, no usar internet, no lanzar otros agentes, no salir de `/home/user/friveka` y la carpeta del taller.
- Si algo de la ficha es imposible, cumplir lo demás y decirlo claro.

## Avisos de otros agentes
- `hacer.py` hornea todos los niveles juntos: una pieza solo-lejana superpuesta a la de cerca deja las dos negras (hornearla apartada).
- Con horneado alta→baja, una lámina a menos de `K.jaula` de otra pieza le deja un halo.
- El vidrio no entra en la simplificación: sus triángulos se suman aparte.
- Si el nivel cercano pasa el máximo de triángulos, `hacer.py` lo simplifica sin avisar y puede romper formas: quedarse por debajo.
- Con `version_alta`, donde el rayo no toca nada quedan manchas de otras piezas.
- Con `solo_relieve`, las piezas que se tocan se estampan una en la textura de otra (alternativa: dibujarlo en una imagen).
- Con `tinte`, el borde entre zona teñida y oscura deja un filete claro: dar tinte también a las oscuras vecinas.
- El nivel lejano mezcla texels entre piezas vecinas: si se nota, unirlas en una pieza multimaterial.
- `hacer.py` recorta solo, sin avisar, si las piezas pasan el máximo de triángulos.
- En el nivel lejano `hacer.py` elimina piezas chicas sueltas (PRUNE) aunque tengan detalle=3.
- El aviso "caras hacia adentro" es falso positivo en piezas de pared.
- `hacer.py` recalcula normales en niveles 1 y 2: `K.follaje` solo vale en el cercano.
- `follaje()` junto con `copias()` no traslada el centro a cada copia: las normales quedan torcidas.
- `kxyz` es relativo a cada pieza, no al modelo.
- `antes/banquito.png` es en realidad la imagen vieja de la mesita de jardín.
- `curvar` falla con una lista de radios: usar un radio único.
- `K.torno` agrega tapas en los extremos del perfil: borrarlas si no se quieren.
- Una lámina a menos de `K.jaula` de otra se estampa en la de abajo (bajar la jaula).
- De lejos el simplificador borra láminas de ~4 cm de alto.
- `N.xyz()` lleva un desplazamiento aleatorio por pieza: para pintar por posición usar `N.pos()`.
- En el nivel lejano, PRUNE borra piezas chicas aunque sean detalle=3 (p. ej. ruedas): revisar que nada quede flotando.
- `pack_islands(rotate=True, CONVEX)` de hacer.py puede estirar islas UV ~4,5:1 de forma caótica; en frentes usar `uvf` para compensar.
- `rrect(..., n=0)` da ZeroDivisionError: usar n=1.
