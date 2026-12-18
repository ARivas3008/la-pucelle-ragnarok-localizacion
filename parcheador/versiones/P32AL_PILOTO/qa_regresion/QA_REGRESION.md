# QA de regresión P32AJ / P32AL — 2026-12-17

**Estado: NO APTO PARA LIBERACIÓN.** Auditoría estática real de la imagen P32AJ reconstruida y del piloto P32AL en memoria. No se declara corregida la totalidad del juego ni se publica una nueva imagen o parche.

## Identidad de las muestras

| Muestra | Bytes | SHA-256 |
|---|---:|---|
| ISO JP aportada | 596967424 | `304b5dc4c51b06abed312c2215215a55ec20326dea4adfd960f913790fd1dfc1` |
| P32AJ reconstruida | 716703744 | `14cd96fceb36f90f3341c479d751e2caeed3c2bbecbd52e153bf9235090e2b1e` |
| EBOOT P32AJ | 3913104 | `86f0ae3713933cc64fe43564944cba5d4bbe763124c12047962c6858a6a83a0d` |

Se recuperó el payload histórico P32AI (SHA-256 `6e4ec59e9e0ebb57c4b5f53ffec40268774a84fc8f86c8d03c3ef87023219861`), se ejecutó el corrector P32AJ y se reprodujo el delta con el instalador existente. Las huellas de la ISO y del ejecutable coinciden con las publicadas. Las tres guardas DLC ES son correctas.

## Resultados reproducibles

- TALK: 17 recursos, 15 084 eventos, 53 313 registros (original: 41 527). Los 17 se parsean sin opcodes desconocidos y conservan los metadatos de eventos. 145 elecciones. 52 952 registros con caracteres latinos, 361 en la categoría otros. No se localizaron registros japoneses/mixtos ni errores de decodificación por este método. Las líneas ordinarias no superan 64 bytes. Esto no demuestra ajuste en píxeles ni equivalencia semántica.
- Tipografía: el payload histórico de P32AH está conservado byte a byte. 118 identificadores de glifos y 13 924 pares de kerning. Los diez dígitos y los ocho signos comunes comprobados, en las rutas ASCII y ancha, carecen de ID en estos mapas. De 834 353 pares adyacentes no espaciales de los registros clasificados como latinos, 74 321 (8,91 %) quedan fuera del mapa. Son ocurrencias sin cobertura, no 74 321 defectos visuales confirmados.
- FontB0000 y FontB0001: ambas huellas esperadas de las ediciones de atlas coinciden. También coinciden las cinco huellas de item, sys3, sys4, sys5, sys6. Se conservan los recursos previamente integrados; la coincidencia binaria no certifica su aspecto.
- Tutoriales y elecciones especiales: 10 registros con marcador 0x1B, todos TALK00. Requieren pruebas particulares, separadas del texto normal. Hay 5 registros con espacio inicial y 5 con espacio final; deben distinguirse del espaciado intencional.
- SCRIPT: 17 recursos, 407 registros candidatos detectados por el ancla 00 32 longitud + terminador (no es un parser integral); 406 latinos y 1 candidato japonés en script12.dat, offset 35597, que ya existe en el original y corresponde a un nombre empresarial. Se detectaron 98 acabados en espacio, eventualmente relleno. No se deben eliminar automáticamente.
- Tablas fijas: 10 recursos inspeccionados con heurística CP932 de secuencias de al menos tres pares, con kana y terminación NUL. 36 candidatos, todos con coincidencia exacta en su recurso original: com.dat (5), magic.dat (16), mapinfo.dat (1), skill.dat (14). Incluyen nombres/descripciones de habilidades y comandos, niveles del poder de purificación y una ubicación. No prueba exhaustividad.
- EBOOT: 147 candidatos japoneses en las regiones 708000–710000 y 762000–796000 (9 y 138, respectivamente). No es barrido integral del ejecutable ni prueba de visibilidad de cada cadena. Incluye el piloto.
- P32AL: prueba propia PASS (6 registros, 138 bytes, 3 preimágenes inválidas rechazadas). Se verificó además con los bytes reales del EBOOT autenticado, no solo una muestra sintética: seis preimágenes aceptadas, 99 bytes distintos, longitud estable y nada cambia fuera de esos slots. Tras la prueba virtual quedan 141 candidatos en las regiones exploradas (3 y 138). No se construyó una nueva ISO ni se ejecutó el piloto en PPSSPP.

## Matriz de compromisos

| Compromiso | Resultado | Pendiente |
|---|---|---|
| Kerning global de letras | Integración histórica verificada | Comprobar cada ruta de renderizado |
| Dígitos y signos | Atlas integrado, kerning incompleto | Cobertura de rutas ASCII/ancha, medición contextual |
| Espaciado entre palabras/líneas, ligaduras y tamaño de caja | Parcial; datos estructurales sin sobrelongitud ordinaria | Medir anchos y alturas reales, revisar saltos, cajas, menús y pantallas |
| Paginación dinámica | Conservación de estructura; no hay certificación funcional | Ver las tres rutas de texto, diálogos largos y opciones |
| Tutoriales TALK00/0x1B | 10 registros localizados | Confirmar controles, iconos, puntuación y paginación |
| Presentación de Culotte / SCRIPT01-0x32 | Ruta bajo heurística parcial | Pantalla real, orden y posición de textos |
| Omisión de escenas, título y opciones | No verificado en esta sesión | Comprobar diálogos de confirmación, título, menú de opciones |
| Menú de desplazamiento P32AL | 6 slots verificados en memoria | Construcción independiente y validación visual |
| NPC, combate, habilidades, magia, mapas, resto de menús | Se detectaron residuos en tablas y EBOOT | Identificar referencias, encaje y terminación; revisar visualmente cada destino |
| Gráficos | 7 huellas verificadas (2 FontB y 5 atlas) | Inventario original completo, comprobar mapas, epílogo (8 lugares), letrero cueva e indicadores amarillos; no recrear ni generar recursos con IA |
| Japonés residual | No está cerrado | Clasificar candidatos de tablas, EBOOT, SCRIPT y otras rutas no analizadas |
| PPSSPP Linux / Android | No certificado en esta sesión | Prueba de ejecución, capturas y recorridos con partidas guardadas; el servidor X y el audio no pudieron abrir sockets en este entorno |

Históricamente existían pruebas puntuales de arranque, primer diálogo y opciones; no sustituyen la revisión de la variante nueva. Tampoco se da por validado P32AK, no disponible en la rama revisada.

## Cómo repetir

Desde la raíz de la rama de integración, usando Python 3.11+ y las imágenes locales aportadas/reconstruidas:

```bash
python parcheador/versiones/P32AL_PILOTO/qa_regresion/audit_readonly.py \
  /ruta/local/original.iso /ruta/local/P32AJ.iso \
  --repo . --out /ruta/local/resultados.json
```

El auditor falla al detectar huellas de entrada incorrectas, opcodes TALK desconocidos, cambios en el payload de kerning o preimagen/alcance P32AL incompatibles. La salida enumera solo métricas, identificadores, offsets y huellas; no contiene los textos ni las imágenes del juego. `resultados_P32AJ.json` conserva la evidencia de esta ejecución.

## Puerta de calidad

No promover a main/release hasta demostrar, en el mismo binario final, cobertura de tipografía, corrección de residuos realmente visibles (sin confundir nombres propios ni relleno interno con defectos), integridad de las rutas de control, ajuste en todas las pantallas críticas y PPSSPP funcional, con pruebas reproducibles por zona. Los candidatos heurísticos necesitan clasificación contextual, no sustituciones masivas a ciegas.
