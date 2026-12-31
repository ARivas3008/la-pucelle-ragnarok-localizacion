# P32BH — Tildes y metadatos en español

Base acumulativa: P32BG. Donante: XDelta A09AT de Disgaea 2, facilitado por el usuario; no se publican recursos extraídos. Objetivo: exclusivamente tipografía acentuada y metadatos de ISO/guardado.

## Cambios
* Ruta de dibujo FontB de 14 px: la rama F0 de los 14 caracteres áéíóúÁÉÍÓÚñÑüÜ consulta la tabla de métricas común; Í adopta avance de 4 px en lugar de 5. Se elimina el desplazamiento adicional de un píxel de la rama proporcional de doble byte. Se conservan guardas de tamaño, glifos, matriz de pares, textos TALK, nombres, lógica de tiendas y demás recursos de P32BG. Los glifos F0 conservan los patrones por rango de alfa del donante y las métricas FTD.
* PARAM.SFO original NPJH50201 aportado por el usuario: sólo cambia TITLE a `La Pucelle: Ragnarok (Español)`; se conservan los otros 12 campos, incluidos identificador, versión y región.
* Guardados: título UTF-8, indicador de ausencia de datos, 16 títulos de capítulo conforme a la nomenclatura P32H y `Partida completada`. Tablas de punteros preservan orden, centinela y alias final; se mantienen los formatos de nivel, progreso y tiempo y los identificadores. Los guardados previos no se modifican retroactivamente: volver a guardar desde el menú normal para regenerar metadatos.
* DLC: sólo título de PARAM.PBP localizado; las cuatro EDAT de P32BG se conservan íntegras, sin tocar identificador ULJS00244.

## Reproducción
Con archivos locales autorizados y Python 3:
```sh
python build_bh.py P32BG.xdelta A09AT.xdelta PARAM.SFO P32BG_DLC.rar out
python verify_bh.py P32BG.xdelta A09AT.xdelta out/LaPucelle_P32BH_JP_ES_Experimental.xdelta out/QA_P32BH.json
```
Hashes requeridos en `build_bh.py` y salida en `QA_P32BH.json`. El XDelta es acumulativo y debe aplicarse a la ISO japonesa PSN NPJH50201 original, no a P32BG. No es para la versión UMD ni para otra ISO. Dos ventanas VCDIFF reescritas con comparación simbólica de cada byte literal y referencia COPY ajena a los dos miembros. 41 772 casos de dibujo MIPS, 4 356 pares de medida de doble byte, 14 máscaras acentuadas comparadas con el donante por rango de alfa y FTD. No se contiene la ISO completa ni se ha ejecutado PPSSPP en esta revisión (original japonés completo no disponible). No se valida el SHA de la ISO destino ni se afirma betatesting real; candidata experimental pendiente de comprobar en partidas normales, menú de guardado, carga y arranque.
