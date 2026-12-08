# P31G — distribución horizontal de Opciones

Base P31F b6047bd. No se modifica P31B, ni se fusiona main.

## Resultados de cálculo
Se analizaron las 18 cadenas completas de MAPA_OPCIONES.json con métricas de tinta históricas P30A, modificación m de P30B y avances propuestos para espacio (6), dos puntos (4) y punto (5). Estas métricas no prueban el comportamiento de ASCII de P31B: los atlas ancho y nativo pueden diferir; los avances de puntuación son hipótesis.
- Máximo modelado: 203 px, "Animación del sistema: normal".
- Cinco cadenas superan el espacio de 162 px desde x=318 hasta el borde.
- Propuesta preliminar: x común 267, extremo exclusivo 470; reserva de margen 10 px. Desplazamiento -51. La región x=267–318 todavía no se ha validado contra controles, iconos o fondos. No aplicar automáticamente.
- Se calculan 18 cambios de instrucción ADDIU a0,zero,x (ubicación LUI+4); no se escriben en el EBOOT. Se preservan coordenadas verticales y textos.
- Comprobaciones ejecutadas sobre fuentes reales en JavaScript: x=267; cinco desbordamientos originales; 18 extremos <=470; rechazo de borde izquierdo 268; 18 direcciones distintas; rechazo de métrica ausente. El planificador Python implementa el cálculo y validaciones, pero no se ejecutó su CLI en esta sesión.

## Herramienta
    python plan_layout.py --left 0 --right 470 --output modelo.json
    python plan_layout.py --iso /ruta/P31B.iso --fallback avances_medidos.json --left X --right Y --output plan.json

El segundo comando exige hashes exactos, mide los glifos del atlas de P31B, exige avances de fallback de espacio/punto/dos puntos suministrados por la medición de runtime y verifica 18 firmas x y JAL. El cálculo solo comprueba límites declarados, no colisiones reales. No aplica parche. MODELO_HISTORICO.json conserva datos y cálculos verificables.

## Betatesting y bloqueo
PPSSPP 1.20.4 arrancó la ISO japonesa original y llegó al menú principal. También se observó el diálogo de carga sin partidas. No se consiguió confirmar visualmente el panel de Opciones en esta sesión. P31B exacta y ZIP privado P29A no están en el entorno; no hay integración del nuevo hook, cambios de coordenadas, recuperación de cadenas ni pruebas de P31G traducida. No se publica ISO o captura comercial. Próximo paso: medir zona realmente libre en Opciones, ajustar diseño, probar hook P31F con la base acumulativa exacta, integrar cadenas y probar las variantes.
