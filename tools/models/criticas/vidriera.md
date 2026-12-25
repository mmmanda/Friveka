# Crítica vidriera
Puntaje antes → después (1-10): silueta 8→8 · proporciones 9→9 · uniones 8→8 · cantos 8→8 · materiales 8→9 (granito) · textura 7→8 (zócalo pixelado → fino) · sombreado 8→8 · medio 8→8 · lejano 7→7 (festón y brazos siguen perdiéndose, tope de tris) · uso 9→9 · estilo 8→8 · optimización 7→8.

## Mejoras (de más a menos visible)
1. Zócalo de granito: grano pixelado y ruidoso → celdas finas, manchas grandes, uv 0,6→1,0. APLICADA.
2. Interior de la vidriera sin profundidad en los bordes → viñeta/sombra suave contra el marco. APLICADA.
3. Chapa del número: 60 tris → relieve horneado (0 tris), cartel a ras. APLICADA.
4. Cierrapuerta 108→~60 tris, bocallave 156→~100 (n=1, menos segmentos). APLICADA.
5. Brazos del toldo 7→6 lados (menos tris sin perder redondez). APLICADA.
6. Brazos/aplique/festón en el nivel lejano: probé brazos visibles de lejos (254 tris, pasa el tope de 200) → deshecho. NO aplicada.
7. Interiores pintados sin paralaje: imposible con vidrio opaco (la geometría detrás no se ve); se compensa con la viñeta. NO aplicable.
8. Rosetas de los soportes (2×56 tris) → relieve; dorso del toldo a menor uv. Pendiente (efecto mínimo).
Faja del nombre (tinte, x=0, z=3,12, y≈0,42) y toldo sin tapas: sin tocar, por decisión del modelador.
Estado final: 2022/800/206 tris, sin ERROR (aviso de caras hacia adentro: falso positivo de pared).
