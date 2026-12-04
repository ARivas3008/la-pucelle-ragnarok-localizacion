# Migración masiva JP→ES — 4 de diciembre de 2026

Candidata experimental local sobre ISO japonesa PSN autenticada (SHA256 304b5dc4c51b06abed312c2215215a55ec20326dea4adfd960f913790fd1dfc1). Fuente editorial 1fc1da2f8c544e7f8393eb8ae8a50411e9915ccd y catálogo histórico 5484151846f426c12e1369f93a8ae93412bfb210, seleccionando fuente japonesa. El inglés solo se usa como referencia técnica en esta fase. Se conservan los SCRIPT, gráficos y EBOOT anteriores, sin certificar su cotejo lingüístico completo.

## Recuentos comprobados
- ISO: 41.117 TALK catalogados, cero bloqueos. DLC00/01/02/03: 1664/1704/1694/1693 registros reinsertados. Total 47.872 físicos; 1.664/1.664 offsets históricos japoneses de DLC cubiertos.
- Tablas principales: 10.371 campos físicos (char 869, magic 2932, mapinfo 530, name 1435, kis 1540, ritem 1515, skill 780, com 770).
- Attach: 12.745 campos insertados, 3.250 pendientes (650 por paquete). Total general: 70.988 reinserciones físicas de origen, no traducciones únicas.
- Auditoría independiente: 21 TALK, 17.454 entradas de evento, 397 opciones, 23.116 campos de tabla, 130 miembros ajenos de START/DLC, 16 SCRIPT de SCRIPTPACK, 21 archivos ISO ajenos y PARAM.PBP preservados. Control de metadatos, marcadores y opcodes ajenos a paginación 02 por evento.
- 53 campos magic/name ISO y 28 históricos DLC fuera del recuento activo conservados. No se prueba inaccesibilidad.
- 410 cadenas TALK no seleccionadas en ISO sin caracteres japoneses detectados; 649 en DLC, incluidas 464 japonesas no catalogadas. Pendiente revisión de contenido/visibilidad. No sumar como traducidas.

## SHA-256 salidas locales
ISO d95bf372abb94e89c5e70309bc15d197c249d111b55e6b628cf75314793e9bff
DLC00 047b88f2f0dd9f93f74b032192ad39bdb3c3a1204872651f95845fb87e1c541d
DLC01 6b08b6226a55b6acff9ba57f97f5906aeb296891413588ed04f9350ff3255711
DLC02 84160a6e208679f157d5299e78a3ae4fb2d550c0420f65e62da57cadfa36b6c6
DLC03 b85bcbf77864ba1dd78527bed4e9b853f1eec8dcd1065458401e8ee8589843a7
PARAM.PBP 25f4966d083bd683cc92f845863ff5f77a1c744349709579db82b2f73dc2a9e1

PPSSPP 1.20.4 registró Booted en ejecución directa SDL offscreen tras fallo PulseAudio de AppRun. Sin validación visual ni carga certificada de DLC. START y SCRIPTPACK reubicados en nuevos sectores; se requiere prueba funcional. 17.594/46.999 propuestas editoriales cotejadas literariamente según snapshot, 29.405 pendientes de ese cotejo; no se modifica su estado. Pendientes los 42 candidatos SCRIPT, gráficos residuales, validación y parcheador final. El código y QA detallados se entregan en ZIP local separado; este commit solo documenta los resultados, no publica binarios comerciales ni modifica main.
