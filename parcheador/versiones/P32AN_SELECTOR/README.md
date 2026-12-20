# P32AN — Medición nativa de selectores TALK experimental (ISO únicamente)

Base acumulativa P32AM, conserva las 14 etiquetas y los tres cambios de flujo.
**No apta para liberación sin QA visual. No es la corrección total.**

## Hallazgos en el EBOOT
- 0x08844CF4 (offset 265544) llama a 0x08822C78 para medir cada opción. Este último llama a strlen (0x0880D3F8) y devuelve floor(bytes/2) * 15. El máximo se almacena a s0+1898 (0x08844D80); la caja depende de esa medida. Hay otros 53 callsites directos de la función: no se cambian a ciegas.
- TALK ordinario copia dos bytes por carácter en s0+4008+65*fila+2*índice (0x08844A30..0x08844A98), inclusive terminador. El selector copia cadenas a s4+1908 con stride 65 (0x08844D10 y 0x08844D28). El almacenamiento de una fila es 65 bytes, así que no basta ampliar el límite de la compilación por encima de 64.
- El hook histórico 0x1B (offset 3901032) carga factor 0.5 para el texto especial. Hay 10 opciones con ese marcador en los 17 TALK; su texto se mantiene intacto.

## Cambios
- Una rutina nueva de 276 bytes en cave previamente cero 3900220..3900499. Remite únicamente el callsite de selector 0x14 al cálculo con avance real de las tablas FontB ASCII, 81, 82 y F0. Incluye espacio ASCII 4, avance nativo por defecto para códigos sin métrica (p. ej. corazón), y 1 px conservador por glifo. Si el código no se puede interpretar se conserva la función original. Conserva a0 y ra, no toca otros callsites.
- Mantiene 0x1B y su salto, cambia solo el factor 0.5 a 1.0. Es una decisión experimental para homogeneizar tamaño de las 10 opciones; fuera de TALK no se garantiza que el marcador no exista. La medida aún no es idéntica a todos los renderizadores: no reproduce todos los ajustes de pares ni iconos especiales, y el margen visual no está certificado.
- Simulación MIPS con delay slots y comparación con modelo de las 145 opciones reales: 145/145 coincidencias, cero fallback en esas muestras. Máximo nominal previo 480 px; nueva medida 430 px. Opción de tentación Mundo Oscuro (talk00 offset 20458): 465→284 px. Las 10 marcadas dan 263–430 px con la escala completa. Son medidas calculadas, no capturas de PPSSPP.
- Se preserva la ISO salvo EBOOT. 409 bytes distintos de P32AJ. Ninguna modificación de contenido TALK, SCRIPT o atlas ni DLC.

## Reproducción
```sh
python parcheador/versiones/P32AN_SELECTOR/selector.py original_jp.iso P32AN_EXPERIMENTAL_JP_ES.xdelta QA_local.json
```
ISO JP original SHA 304b5dc4c51b06abed312c2215215a55ec20326dea4adfd960f913790fd1dfc1.
Destino SHA 3ab59331346c2a479ba4f2ab32aec550119a5f26e983bdf48c28a7a178162b12.
Parche SHA a4d44ed6bf89428977b3aa57f04e955ce432507c9967128347d85a75646ec8ba, 31.728.624 bytes.
Decodificación independiente de 1.652 ventanas VCDIFF: SHA exacta. No se entrega ISO comercial.

## Pendiente
Dimensionar y verificar el cuadro de elección completo (márgenes y anclaje), las demás 53 llamadas, otras rutas de título/interfaz, ampliar con seguridad las filas de diálogo y su paginación, subtítulos SCRIPT 0x32, cobertura de kerning de números/signos, textos restantes JP (24 zonas no-debug de mapa, 36 candidatos en tablas, otros datos) y gráficos previamente pendientes. Ver QA_REMAINING de P32AM para inventario heurístico. Las modificaciones de P32AN no alteran textos. No PPSSPP ni Android ejecutados.
