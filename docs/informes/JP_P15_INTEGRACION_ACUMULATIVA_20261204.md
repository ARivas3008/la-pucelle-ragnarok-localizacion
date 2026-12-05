# P15 — Integración textual acumulativa experimental
Base P14 27d2fc228ac36583e443cdfd8c8c90ad84f9d749. Main y maestro editorial intactos.
## Ejecución comprobada
Se recuperó la ISO japonesa PSN completa de la prueba P12, 596967424 bytes, SHA-256 304b5dc4c51b06abed312c2215215a55ec20326dea4adfd960f913790fd1dfc1.
- TALK: 47573/47872; 289 registros históricos reconciliados desde corpus revisados con anclas originales, 4 de estos segmentados manualmente en límites existentes. Sin pérdidas respecto de los offsets aceptados P14. Fallback de filas conserva número y controles, hasta 32 pares por fila (no se ha medido geometría). Apóstrofo nuevo candidato. 299 pendientes: 208 estado de fila, 50 ancho de selector y 41 grupo incompleto.
- Tablas: 22344/26665; 38 campos adicionales DLC cotejados por texto y posición contra fuentes y revisiones históricas; capacidad, NUL y reserva comprobados. Quedan 4321.
- SCRIPT: 508/548; 10 rótulos adicionales se distribuyen en filas vacías contiguas de opcode 32 ya existentes. No se añade ninguna instrucción; se preservan índices, reversión y texto. 40 pendientes.
- Total histórico 70425/75085 (93.79 %), 463 adicionales respecto de P14. Quedan 4660 del inventario y se detectan 468 cadenas japonesas de DLC sin seleccionar que no se contabilizan como traducidas. EBOOT y gráficos fuera de este denominador.
## Construcción local
Constructor reconstruir_p15.py ejecutado con código 0; seis contenedores reconstruidos, relectura exacta y 23 archivos ISO comprobados (21 intactos).
ISO experimental: SHA-256 6ba4e0370071edb4fb2bc213179c84cd8eed445be588b99e35a3fb50cd235468, 605915136 bytes.
START_JP.LZS 456d778094e0a157aa3527817f845c6c7e2e0fc88aeab0555244999ba6735278
SCRIPTPACK.DAT bb5b0cbb5984b23e7c70add86a282d6b0f0f886d8cba4eb51eb8c6f9bb05c960
DL_JP_00.EDAT cb94d0fec5ef63e96725fe3fd0bcb4c21dbeb4d8976ac1895239c187e4d24929
DL_JP_01.EDAT 1da2307ff25627bea43ff7bff997e3a738e534cd61ef7b7e3d664e99610f5ab7
DL_JP_02.EDAT e98fc86640a876f9dbd69cbebb546e10ab2a4c0603edb147a15e2e49f9ace42c
DL_JP_03.EDAT 5a36d0a337948dccfe8f6891805761283941086e3818967797c91f197eac2b43
PPSSPP 1.20.4 arrancó P15 y se observó la introducción. Cero mensajes Bad memory access en esta prueba limitada, no se llegó al diálogo ni se instalaron/probaron los DLC. No se certifica estabilidad ni resolución de los errores P12.
Paquete local LaPucelle_P15_Integracion_Acumulativa_QA.zip SHA-256 56131494cd50d4fbffc60ef021649438ca00faa18a73d1dc2c1f662370d2a998 contiene constructor, planes, inventarios, logs y captura. No se publica ISO ni recursos comerciales. El ZIP no se ha subido al repositorio.
## Barrera del 100 %
No declarar cierre. Debe ampliarse el lector de campos fijos (principalmente attach.dat), adaptar búferes y selectores, reconciliar el DLC fuera del inventario y completar EBOOT. No truncar ni sobrescribir metadatos. No se ejecutó CI. La prueba de arranque no acredita la totalidad del contenido en pantalla.