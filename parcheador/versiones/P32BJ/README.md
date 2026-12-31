# P32BJ – capacidad binaria de TALK y correcciones de estadísticas (experimental)

Base binaria acumulativa: P32BI, SHA-256 `4420144103186cd64662c5e1a3a76f6e5d5b5ecfa7068e6a829c29f59a10ad5e`.
ISO japonesa PSN NPJH50201 (596967424 B), SHA-256 `304b5dc4c51b06abed312c2215215a55ec20326dea4adfd960f913790fd1dfc1`. No UMD ni ISO inglesa. No se redistribuye la ISO ni recursos extraídos.

## Tipificación y solución

- **BIN-LINE-01 (capacidad binaria):** la fila TALK tenía 128 bytes de texto (1024 bits) y 1 byte NUL. Se duplicó a 256 bytes de texto (2048 bits) y NUL, stride de 257. Las cinco rutas de cálculo de dirección, la ruta de dibujo y las dos limpiezas de filas usan el mismo stride. Se conserva el límite visual por fila y el estado de retrato, que son independientes de la capacidad binaria. Las opciones tienen su propio búfer de 65 bytes y no se modifican.
- **LOC-PUNC-01 (ortotipografía):** 14 ocurrencias de OK! sin signos de apertura corregidas en los recursos TALK de la ISO. Los ID, opciones y comandos no cambian.
- **UI-COL-01 (alineación):** las dos páginas de estadísticas comparten 11 anclas de rótulo (panel+8) y 11 de valor (panel+220). Se retira el relleno variable de formatos printf, manteniendo cada conversión y cero de relleno de minutos y segundos. Valores alineados al inicio de la segunda columna, como lista de ajustes.
- **FONT-DECODE-01 (pérdida de carácter):** la cadena de bajas aliadas contiene la v. La ruta MIPS de puntuación ASCII inferior a 0x2E consumía dos bytes por carácter cuando el segundo byte era del siguiente carácter. La nueva guarda conserva controles, las rutas de símbolos y el render original, y retrocede el puntero una posición para puntuación imprimible. No se sustituye ni se redibuja la v.
- **UI-OVERLAP-01 (solapamiento):** pie de estadísticas 92→108 px, origen 369→353; icono y etiqueta desplazados a la izquierda, indicador de página conserva su posición y el borde derecho sigue en 461.
- **UI-NV-01 (separación y escala):** nueve llamadas verificadas por la misma UV nativa; se conservan cuatro ajustes BI y se completan otras cinco rutas. La más estrecha pasa de 12 a 16 px de destino. No se altera la textura.

## Reproducción

```sh
g++ -O2 -std=c++17 nis_lzs_pack.cpp -o nis_lzs_pack
python3 build_bj.py JP_NPJH50201.iso P32BI.xdelta ./nis_lzs_pack out
python3 verify_bj.py JP_NPJH50201.iso P32BI.xdelta out/LaPucelle_P32BJ_JP_ES_Experimental.xdelta out/QA_P32BJ.json
```

Se autenticó la ISO japonesa recuperada, se reconstruyeron los dos destinos completos y se compararon todos los bytes fuera de las zonas de cambios. Se verifican además 65 536 trayectorias sintéticas del bloque MIPS de puntuación, las tres filas con 2048 bits de carga, las posiciones de las anclas y todos los ID y opciones de TALK. Se procesaron 17 recursos y 15 084 eventos, con 1097 tramos redistribuidos, 1399 filas que ya usan más de 1024 bits y carga máxima observada de 1216 bits. El nuevo límite no significa 2048 bits siempre visibles: el control métrico sigue siendo independiente.

ISO exclusivamente; DLC de BI se conservan sin cambios. No se ejecutó PPSSPP ni se validó visualmente el pie de estadísticas o las cinco rutas NV: se necesita betatesting con partida normal y valores de varias cifras. El ajuste de 2048 bits es una decisión experimental de implementación, no una medida del límite absoluto de la estructura. No se debe instalar sobre una ISO ya parcheada.
