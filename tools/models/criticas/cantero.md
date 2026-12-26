# Crítica cantero (cantero con plantas)
Antes → después: silueta 6→8 · proporciones 8→8 · uniones 6→8 · cantos 6→8 · materiales/textura 6→8 · sombreado 6→8 · medio 5→8 · lejano 5→7 · uso 8→8 · estilo 7→8 · optimización 5→8.
Triángulos 2510/1050/640 → 2581/861/239 (metas 2800/900/240, sin avisos ni ERROR). Altura 1,19 m. Textura 85 px/m (antes 42), 55 % usada (antes 29 %).
Aplicado (de lo más visible a lo menos):
1) Ladrillo: muro en una sola tira continua con UV propias (`cartel`), solo caras vistas y uv=20: ~4× más nítido, sin junta en la esquina (el aparejo da la vuelta).
2) Hojas plegadas por la nervadura y caídas en la punta (4 tri), más anchas y tendidas sobre la mata (antes planchas puntiagudas radiales).
3) Núcleo de cada mata: cúpula irregular con lóbulos/ruido y material de celdas (hojas) en vez de esfera lisa; más claro y con relieve.
4) Goterón: ranura real bajo el canto de la cornisa, más chaflán superior; zócalo con arista biselada.
5) Medio: laurel con hojas hasta nivel 1 y núcleos propios; lejos: solo 5 cúpulas + estructura (640→239 tri).
6) Muro, zócalo y cornisa sin caras ocultas (anillos abiertos): se liberó textura para el ladrillo.
7) Tierra: un solo plano (antes dos cajas con 12 caras ocultas).
8) Más hojas y más chicas en laurel y arbustos, hoja redonda en geranios; sesgo hacia abajo para tapar la cúpula.
9) Flores y hojas con uv menor (se ven siempre chicas); vistas de detalle nuevas: esquina baja (ladrillo+goterón).
Débil: de lejos (nivel 2) las matas siguen siendo cúpulas lisas (límite de 240 tri); las hojas aún son algo angulosas de cerca y el ladrillo, con 512 px compartidos, sigue algo suave a menos de 1,5 m.

## 2.ª pasada (lejano)
Los núcleos de mata tenían un solo material oscuro y el AO horneado (hojas encima) los volvía casi negros de lejos. Ahora cada mata tiene su material de núcleo (laurel verde medio, arbustos amarillo-verdoso claro, geranios/margaritas verde vivo, con motas de flor) y mucho más claros para compensar el AO. Resultado: de lejos se distinguen laurel central oscuro vs arbustos claros. Probado y descartado: teñir de rosa/rojo los núcleos de geranio (el AO los vuelve marrones). Lejano 7→8 por identidad de matas; tris sin cambio (2581/861/239).
