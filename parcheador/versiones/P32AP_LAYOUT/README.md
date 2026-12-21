# P32AP — alineación de inicio y seis rutas nativas (experimental)

Candidata cumulativa encima de P32AO, aplicable **directamente a ISO JP original** vía VCDIFF. No DLC ni reemplazos externos de textura.

## Cambios verificables
- La pantalla de inicio tenía tres líneas dibujadas a x=s0+8, +8 y +6; ahora las tres comienzan a x=s0+8.
- El centrado medía «Jugar» (30 px por conteo antiguo) en vez de medir la más larga. Ahora se mide «Opciones» (67 px por modelo conservador P32AN), con caja de 83 px (67+16), antes caja fija de 88 px. Anchuras modeladas: Jugar 43, Seguir 47, Opciones 67. La tinta nativa inicial de las tres letras comienza en x=0 según atlas.
- Seis llamadas verificadas en MIPS con dirección de literal y consumidor de dimensión: omitir escena (135→142), título (30→67), guardar (150→161), alcance (75→86), elegir historia (225→222), completar mapa (120→141). Se reutiliza la subrutina P32AN y se simulan las seis cadenas sin fallback. No es una medición visual. Los valores no son certificación de hueco exacto interglifo; incluyen margen conservador en modelo.
- Tres interrogaciones ASCII convertidas a glifo nativo medido, preservando dirección y NUL.
- Trece rótulos cortos que la búsqueda anterior no cubría: dos rangos (ES=especial, SU=super), diez números de capítulo y Aceptar. Dos mensajes internos de diagnóstico también traducidos.
- Consulta del código de Disgaea 2, ramas rc12u-espaciado-nativo y rc12v-kerning-optico: criterio de tinta, conservación de la altura y cálculo del avance. No se trasladan offsets ni binarios entre juegos, solo metodología.

## Reproducción
```sh
python parcheador/versiones/P32AP_LAYOUT/build.py ao.iso ap.iso QA_AP.json
python parcheador/versiones/P32AO_JP/direct.py original.iso aj.iso ap.iso aj.gz P32AP_EXPERIMENTAL_JP_ES.xdelta QA_AP.json
python parcheador/versiones/P32AO_JP/audit.py ap.iso an.iso QA_AP.json
```

Requiere AO exacta, sus dependencias publicadas, y originales locales. Reconstrucción independiente VCDIFF SHA destino coincidente; 17 TALK (53.313), 17 SCRIPT (407 anclajes documentados), 10 tablas sin coincidencias japonesas según alcance auditado. 54 bloques de caracteres seleccionables preservados. No se redistribuye ISO ni se crean imágenes.

## Pendientes
47 llamadas de medición originales no clasificadas, otras rutas de tamaño y escalado, narración centrada, aprovechamiento de diálogos (stride de 65 bytes), estructuras gráficas y scripts desconocidos, pruebas reales PSP/PPSSPP. No certificar cobertura visual total. Las abreviaturas y títulos de música de P32AO requieren cotejo editorial/visual; no se acortan los textos largos canónicos de tablas. 
