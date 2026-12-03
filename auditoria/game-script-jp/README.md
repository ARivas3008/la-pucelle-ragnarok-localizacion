# Auditoría del Game Script japonés — ULJS00244

Extracción de la ISO japonesa PSN (SHA-256: 304b5dc4c51b06abed312c2215215a55ec20326dea4adfd960f913790fd1dfc1). No se modifica la ISO ni la traducción.

## Resultados de la ejecución local
- 858 recursos inventariados; 32 entradas de SCRIPTPACK.DAT y 36 de START_JP.LZS.
- START_JP.LZS: 11 644 352 bytes descomprimidos; todos los límites del contenedor validados.
- 41 117 candidatos de diálogo con caracteres japoneses (opcode 01, 17 recursos talk).
- 549 candidatos narrativos (opcode 32, 17 recursos script).
- 5 336 candidatos de tablas CP932.
- 416 candidatos de opcode 01 sin caracteres japoneses de ancho completo, separados para revisión.
- Total: 47 418 registros técnicos, no necesariamente frases distintas ni todos visibles en juego.
- QA local: IDs únicos, SHA-256 de bytes de cada fila y decodificación CP932 reproducida.
- Cotejo inicial contra el manifiesto del ZIP de referencia de 26 258 unidades: 1 432 coincidencias únicas por recurso y texto exactos, 45 986 sin alineación. No constituye revisión de traducción semántica ni comparación contra la última compilación.

## Cómo reproducir
El extractor lee una copia de la ISO original del usuario. Ejecutar Python 3 con el archivo ISO y una carpeta de salida local. Los textos deben permanecer fuera del repositorio público.

Los registros conservan offset del recurso, evento/registro de la tabla talk cuando procede, texto original, bytes y hash. Los recursos se ordenan por número de archivo y evento; no se presupone cronología narrativa ni identidad del hablante.

## Alcance y pendientes
Los gráficos, EBOOT cifrado, recursos no analizados, DLC y validación en PPSSPP quedan pendientes. Los candidatos de tablas y opcodes requieren comprobación de límites y visibilidad. No declarar extracción al 100%. La coincidencia textual exacta es orientativa, no certifica equivalencia contextual.

## Privacidad
El repositorio se encuentra público; el guion japonés íntegro y los CSV que contienen textos comerciales no se suben aquí. Las instrucciones del proyecto exigen mantenerlos privados. Esta rama sólo incluye documentación y herramientas sin texto extraído. No modificar corpus ni main.
