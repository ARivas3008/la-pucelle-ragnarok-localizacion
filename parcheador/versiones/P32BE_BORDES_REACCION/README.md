# P32BE — bordes diagonales de ¡Reacción!
2026-12-29 (Lima). Corrección exclusiva sobre P32BD.

- Defecto: el rectángulo de reemplazo de P32BD invadía las esquinas diagonales del pergamino. Se recuperan 18 píxeles de la orla original japonesa mediante límites por fila, sin redibujarla ni recuperar caracteres ingleses. Las 18 coordenadas exactas están en QA_P32BE.json.
- El plano alfa de la tira completa coincide exactamente con JP, incluidos semitransparencias y hueco transparente del atlas. Los índices de paleta, contorno, letras de P32BD y todos los píxeles fuera de la máscara quedan intactos. El máster HD se actualiza con la misma máscara a 16×. Sin IA generativa.
- ISO: solo sys7.txp dentro de START_JP.LZS; otros 35 recursos de START y los restantes 22 miembros ISO idénticos a BD. EBOOT.BIN y Nivel + idénticos a BD.
- 4 EDAT sincronizados al mismo sys7.txp; demás recursos de cada EDAT y PARAM.PBP intactos. RAR extraído y comparado byte por byte de forma independiente.
- XDelta acumulativo JP PSN NPJH50201 → BE: 1655 ventanas decodificadas independientemente, 1652 heredadas sin cambios de BD, 3 modificadas. Resultado idéntico al SHA-256 objetivo.
- Guardia de economía ejecutada nuevamente (ver QA). Comparación de texturas reales decodificadas; no es prueba in-game nueva. Candidato experimental, pendiente confirmación en PPSSPP.

## Archivos privados verificados
- [LaPucelle_P32BE_JP_ES_Experimental.xdelta](https://drive.google.com/file/d/1LYIKIkUoEfTZmlXy-YW4CoeHcLdKvS5s/view?usp=drivesdk) — 67.195.173 bytes; SHA-256 1391fc719e8e727b75b929aff12fbfeab3fdfc2cfca015bbe0f16d7a45b7255d.
- [LaPucelle_P32BE_DLC.rar](https://drive.google.com/file/d/1FV5fbNTPYtAFv6SdeVyIH5loBHMpHfT9/view?usp=drivesdk) — 21.583.396 bytes; SHA-256 485684ed29785d9ff5f475cd6828ce6d7fa2cd14f59bfa6cfa770b0845ad8aa9.
- [P32BE_QA_BORDES_REACCION.zip](https://drive.google.com/file/d/1zvpKXXZouRoNFehLPunPN7kKA61yuAjJ/view?usp=drivesdk) — máster HD, textura nativa, comparación y QA.
- [Comparacion_P32BE.png](https://drive.google.com/file/d/1hBju_G3HQLOVUByxFENM475Ai63KhOpd/view?usp=drivesdk).
- ISO JP original SHA-256 304b5dc4c51b06abed312c2215215a55ec20326dea4adfd960f913790fd1dfc1; resultado BE ab23473e2bd73a1456fbd8e2b03f23f5ad794ff2d51b6985d9af1a2f1ae3d444. Aplicar exclusivamente a JP original, no a BD.

## Reproducción
Con herramientas y fuente local del proyecto; mismas dependencias de P32BD:
```sh
python build_be.py BD.iso JP.iso EBOOT_JP_descifrado.bin DLC_BD/ULJS00244 DLC_JP/ULJS00244 Reaccion_HD_BD.png BE.iso scratch salida.rar QA_P32BE.json packer_lzs
python emit_be.py JP.iso BD.xdelta BD.iso BE.iso QA_P32BE.json salida.xdelta prueba.iso
```
