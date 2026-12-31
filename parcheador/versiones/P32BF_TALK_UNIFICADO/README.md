# P32BF — unificación de distribución y paginación TALK
2026-12-30 (Lima). Base acumulativa P32BE, inspirado en A09AT de Disgaea 2, sin trasladar offsets ni límites de otro motor. Candidato experimental.

## Criterio
- Se conserva la capacidad implementada en P32AQ, confirmada mediante las ocho preimágenes MIPS de P32BE: 128 bytes de texto por fila, más NUL (129 bytes), hasta tres filas visibles. Sin modificación del EBOOT.
- Presupuesto nativo de cuadro ordinario: 364/364/326 px con retrato, 428/428/390 sin él; margen de indicador de avance en tercera fila; estado no demostrado usa 326 o 390 px por fila. Anchos conservadores de métricas FontB y compensaciones actuales.
- Contraste JP exacto por tabla, identidad de 28 bytes de cada registro, orden y secuencia de comandos (incluidos operandos y delimitadores de selector). Unir solo 02 intercalado entre filas de la misma intervención cuando la intervención JP es de una página y el final de bloque es un reset 02/03 demostrado. Una página inicial de estado no demostrado solo puede usar la cantidad de filas demostrada por su página ES existente o su equivalente JP con mismos controles.
- Llenado por palabras, máximo aprovechamiento de las primeras filas, búsqueda con retroceso para la tercera fila de menor ancho. No añadir páginas, no cruzar el 03, expresiones, cambios de retrato, opciones, saltos, variables, campos no medibles o pausas originales. En intervenciones con varias páginas JP o correspondencia ambigua, mantener los límites existentes y optimizar dentro de cada página elegible. No alterar filas no medibles.
- Codificación y texto exactos: comparar secuencia de bytes unida con espacio nativo, todos los identificadores y comandos, cada opción y cada bloque protegido. Cada fila vuelve a llevar 01 y NUL propio, no referencias a vecinos. P32BE completo, incluidos tienda, tipografía, audio, texturas, Nivel + y ¡Reacción!, se conserva fuera de TALK.

## Auditoría
| Métrica | ISO | DLC (4 variantes TALK únicas) |
|---|---:|---:|
| Tablas | 17 | 4 |
| Registros físicos | 15084 | 2370 |
| Bloques analizados (incl. protegidos) | 19037 | 3125 |
| Bloques modificados | 512 | 55 |
| Registros modificados | 456 | 51 |
| Filas antes / después | 38325 / 38100 | 7000 / 6992 |
| Páginas antes / después | 23643 / 23405 | 4042 / 4015 |
| Filas netas eliminadas | 225 | 8 |
| Páginas internas artificiales eliminadas | 238 | 27 |
| Opciones conservadas | 145 | 252 |
| Desbordamientos medidos antes / después | 0 / 0 | 0 / 0 |
| Filas no medibles, conservadas | 347 | 173 |
| Registros protegidos por diferencias con JP | 90 | 12 |
| Máximo de bytes de texto por fila | 120 | 120 |
| Máximo de filas por página estática | 3 | 3 |

512 y 55 son bloques cambiados realmente, no toda la traducción. Aprovechamiento agregado de filas no finales medibles ISO 91,67% → 91,89%; DLC 87,71% → 87,81%. La base ya incorporaba el reflujo P32AQ. Los porcentajes no representan la ocupación media de todas las cajas.
- 534 y 121 intervenciones con páginas extra frente a JP de una sola página, de las cuales 347 y 47 recibieron reflujo multipágina (también puede mejorar la distribución sin reducir páginas). 2553 y 204 intervenciones multipágina JP o ambiguas: no cruzar pausas. Las que no caben o contienen marcadores deben mantener páginas.
- Lectura y reinserción verificada de 21 tablas mediante dos analizadores históricos independientes; comparación contenida en QA_P32BF.json; journal de hashes por bloque en ZIP privado. Sin modificaciones en otros 21 miembros ISO ni miembros no TALK en START/SCRIPTPACK/DLC. Todos los EDAT y PARAM.PBP verificados mediante extracción independiente del RAR.
- XDelta directo JP→BF comprobado mediante decodificador VCDIFF independiente de 1655 ventanas (1636 reutilizadas, 19 modificadas). PPSSPP 1.20.4 Linux confirmó dos veces el arranque mediante registro de emulador con SDL offscreen; **no se obtuvo captura visual de título o diálogo**. No es certificación de partida Android, interacción con diálogos, DLC ni prueba de todas las líneas no medibles. Pendiente de QA visual; no release estable.

## Entregables privados (hashes verificados en Drive)
- [LaPucelle_P32BF_JP_ES_Experimental.xdelta](https://drive.google.com/file/d/1VkzMTjaDFJbNKxpRFxhBGUVGSprtYUKn/view?usp=drivesdk), 67.195.173 bytes, SHA-256 88e77d1710a95f4680a584247dd2e4fd48892b78b528dec20178010a8df29c6e.
- [LaPucelle_P32BF_DLC.rar](https://drive.google.com/file/d/1H6UUI_pNCSEFri5XEdEv0F7bgEv-R6aT/view?usp=drivesdk), 21.583.371 bytes, SHA-256 e99a633ad7237ed6313cbfda0206056ab35412fe9ad5c6b1a31ff35c70f2be3f.
- [P32BF_QA_TALK.zip](https://drive.google.com/file/d/1PnbOwJdQ3PHNhEAZq7gEkTa4yc7FOrIL/view?usp=drivesdk), QA y detalle sin diálogo publicado; SHA-256 09543ba4955044923634f48305ab4bed2a020725d2afe1b647f533eafa2ee052.
- Fuente JP PSN original NPJH50201 SHA-256 304b5dc4c51b06abed312c2215215a55ec20326dea4adfd960f913790fd1dfc1. Resultado BF 41db6131852868eaac63f3f7784870c70348f079fe4593d9f93e40531c62741d.
- Biblioteca ChatGPT sin espacio disponible. No compartir binarios de origen ni ISO completa en GitHub.

## Reconstrucción
En clon del repositorio, Python y packer C++ histórico `parcheador/app/scripts/nis_lzs_pack.cpp` compilado de forma local. Se requieren originales autorizados y P32BE exacto:
```sh
python build_bf.py BE.iso JP.iso DLC_BE/ULJS00244 DLC_JP/ULJS00244 BF.iso scratch P32BF_DLC.rar QA_P32BF.json packer
python emit_bf.py JP.iso BE.xdelta BE.iso BF.iso QA_P32BF.json BF.xdelta prueba.iso
python verify_bf.py BE.iso JP.iso BF.iso DLC_BE/ULJS00244 DLC_JP/ULJS00244 scratch/ULJS00244 QA_P32BF.json
```
Aplicar BF.xdelta directamente sobre JP original, no sobre P32BE. Reemplazar los cuatro EDAT juntos y cargar partida normal, no savestate.
