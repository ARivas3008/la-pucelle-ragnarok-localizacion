# Auditoría JP — ISO y cuatro DLC (2026-12-04)

Ejecución local sobre los archivos aportados. No se publica guion comercial, ISO, EDAT, bytes originales ni traducciones. No se modifica main.

## ISO
El ZIP adjunto está truncado: se recuperaron 550841032 de 596967424 bytes de ISO y el flujo DEFLATE no llegó al final. No se declara autenticada la ISO completa. START_JP.LZS y SCRIPTPACK.DAT estaban íntegros en la parte recuperada; sus SHA-256 son respectivamente fdaa31cbdebf34369eed3d560e9c20a1b656a582a5b12af4f5d4289f5cce340f y 089f45b1ab521bf5d80e6b7753237f632a26799def2e23588c8a4fc09e330c65. El censo reproduce 41117 TALK, 549 candidatos script y 5336 candidatos tabla = 47002 registros, en 64263 líneas. Se comparó con el índice canónico de la rama editorial/jp-es-registros-20261202, blob 8b05277ac2e7b177892ff30858a9f1999ed0790f: ambas secuencias de 47002 claves, ordenadas por línea y serializadas como línea TAB recurso TAB offset decimal LF, dan FNV32 3030043577. BGPACK está incompleto; no se certifican gráficos ni extracción exhaustiva de EBOOT.

## DLC
Se extrajo ULJS00244 (1).7z mediante libarchive; los cuatro SHA-256 EDAT coinciden exactamente con ROM-024. Los 144 miembros DAT se inventariaron mediante descompresión LZS y cotejo de límites. El intérprete TALK reprodujo todo el censo físico conocido: 7404 cadenas, incluidas 252 opciones; cero opcodes desconocidos y todas las entradas apuntan a límites válidos. Se cotejaron 3537 anclas del manifiesto histórico por recurso/offset y CP932/NFKC, excluyendo la unidad 1630 porque corresponde a uint32 4500000, no texto. Quedan 3536 anclas válidas.

| DLC | TALK | Anclas no TALK | Candidatos script | Candidatos tabla | Total |
|---|---:|---:|---:|---:|---:|
| 00 | 1748 | 1839 | 3 | 3510 | 7100 |
| 01 | 1818 | 5 | 21 | 5310 | 7154 |
| 02 | 1886 | 19 | 21 | 5311 | 7237 |
| 03 | 1952 | 5 | 21 | 5330 | 7308 |
| Total | 7404 | 1868 | 66 | 19461 | 28799 |

Cada aparición conserva recurso, offset, SHA-256, evento/entrada y condiciones crudas cuando se dispone; no se elimina una aparición por repetir texto. Candidatos separados de anclas confirmadas. Los 80 recursos gráficos y 16 recursos sin parser textual se inventarían, no se transcriben. Ocho tablas (attach, com, kis, mapinfo, name, ritem, skill y takara) son idénticas byte a byte a START de ISO en los cuatro DLC.

## Alineación con el índice canónico ISO
Las 28799 filas DLC tienen estado individual. 18116 coinciden en recurso idéntico/offset; 3120 en mismo nombre de recurso/offset y texto exacto (sin identidad íntegra del recurso); 5062 tienen coincidencia textual única no contextual; 1516 tienen coincidencias múltiples; 985 no tienen coincidencia exacta. No se afirma que estas últimas sean todas textos nuevos, ni se aprueban equivalencias contextuales automáticas.

## Entrega privada
GAME_SCRIPT_JP_ISO_DLC.txt = 95662 líneas (64263 ISO + 31399 DLC); 75801 registros de inventario, no intervenciones únicas. Incluye DLC_TEXTOS_JP.csv, DLC_ALINEACION_ISO.csv, DLC_INDICE.csv, DLC_INVENTARIO.csv, DLC_EXCLUSIONES.csv, ISO_INDICE_REPRODUCIDO.csv y RESUMEN_QA.json. El ZIP privado fue verificado mediante testzip; SHA-256 d1401e2f246e7dd4fc85705943af2c1a82875dcdfe82e5e514c736973af5f9f7.

La ejecución efectiva se hizo con una reproducción local de los formatos y algoritmos; el CLI extraer_dlc_jp.py de esta rama no se ejecutó de extremo a extremo y su modo de alineación exige una ISO completa autenticada. No se presenta como prueba CI del CLI. Cierre: 100% del índice ISO conocido, 100% de contenedores y miembros DLC y del censo TALK DLC conocido, 100% de filas DLC extraídas con clasificación de coincidencias. No se declara 100% de todo texto del juego: pendientes candidatos estructurales, gráficos, EBOOT, recursos sin parser y comprobación contextual/visibilidad.
