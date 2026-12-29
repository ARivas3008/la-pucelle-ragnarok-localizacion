# P32BC — carteles de zona y gráficos nativos
2026-12-29 (Lima). Candidata acumulativa desde P32BB, no release definitivo.

## Terminología
17 diseños / 19 apariciones físicas de carteles P32N inspeccionados, cinco diseños modificados y los doce restantes conservados byte a byte. Estómago del Diablo coincide literalmente con el rótulo, mapa mundial y los dos campos de mapinfo.
- Ciudad deshabitada → Ciudad de Utsusemi (ya en mapa mundial).
- Monte Champignon / Gran Champiñón → Grand Champignon (forma mayoritaria en TALK).
- Jardín del Castillo / Patio del castillo de Cresson → Patio de Cresson (subzona, no el castillo completo: límite fijo de 28 bytes).
- Bosque Meunière → Bosque Meuniere (forma canónica anterior; no hay è verificada en fuente de texto).
- Fortaleza Montblanc / Fortaleza subterránea de Montblanc → Fortaleza de Montblanc (campo del mundo de 30 bytes).
- Castillo Cresson → Castillo de Cresson; Biblioteca real → Biblioteca Real; Casa de Angélica / Angélica / Angelica → Casa de Angélique / Angélique, siguiendo cartel y char.dat.
- Se mantienen las denominaciones establecidas BB: Compañía Rosenqueen, Udon Yamasemi, Catedral de la Orden, etc.; segunda auditoría de aliases BB sin residuales.

277 bloques ISO y cuatro DLC modificados; doce variantes de evento 966 corregidas por equivalencia concisa cotejada con el japonés. Las cabeceras, identificadores, controles y número de filas se mantienen. 10.328 eventos ISO/DLC en cada auditoría, cero residuales para aliases definidos y cero sin anclaje en la reescritura. No equivale a una auditoría literaria exhaustiva.

## Gráficos
- Nivel +: derivación de píxeles del Level original, N de SYS3 japonés, signo + del HUD; i derivada de asta nativa; 4bpp y CLUT intactas. Centrado X; diferencia vertical de 1 px en caja de 30 px.
- ¡Reacción!: letras procedentes de Re-Action!! original; a, tilde de ó y signo inicial derivados de los propios trazos. CLUT, borde y ornamentación intactos. Se respeta la división de atlas, no se cambia la geometría MIPS.
- Cargando...: recurso auténtico de Disgaea 2 A09AR suministrado por el usuario. Dos ventanas ADD sin COPY del xdelta verificado permiten recuperar el atlas exacto. Región donante 110×24; reescalado proporcional a 73×16 por el hueco de La Pucelle, remapeado a la CLUT local. No se ha redibujado ni estirado horizontalmente.
- Carteles modificados: textura nativa del pergamino P32N, centro y baseline 30, fuente Noto Serif Bold 26px de misma familia y aproximación medida a la fuente previa (no se localizó la fuente condensada exacta). Se conserva la paleta de cada cartel, marco nativo, formato del ANM y demás bloques.
- Sin IA generativa en imágenes. Evidencias son inspección de texturas decodificadas, no captura in-game nueva.

## QA
45.325 líneas físicas analizadas, cero desbordamientos detectados bajo las cotas existentes; 14 regiones nativas JP de tienda idénticas; 253 registros × cinco conjuntos, metadata nativa intacta; 10.120 casos sintéticos de cálculo de precio; diez de aritmética de cartera; cuatro mutaciones rechazadas. No se ha repetido un recorrido completo interactivo de tienda ni betatesting en PPSSPP de BC; no declarar ausencia universal de errores. Capturas previas de AY/BB no certifican BC.
RAR extraído independientemente con libarchive y comparado byte a byte con los cuatro EDAT y PARAM.PBP. XDelta directo JP→BC decodificado por implementación independiente en 1655 ventanas. Los SHA-256 remotos coinciden con los locales.

## Entregables
- [LaPucelle_P32BC_JP_ES_Experimental.xdelta](https://drive.google.com/file/d/1_Gvn_rBfqaKQCfSItuTcaDNCIuwmPvG2/view?usp=drivesdk) 67.195.173 bytes — e784468af1b4a2c4a84aac36f0560673c18b4bdd6d2b9f15a4f0378105f13879.
- [LaPucelle_P32BC_DLC.rar](https://drive.google.com/file/d/1osFpZZA0nhtWoXbrRSKEmfegMLKE_dPf/view?usp=drivesdk) 21.582.972 bytes — a14ed1b9f633878aa079c4df85bd5d9e242abd38953ce4611c7eb6a0903b66f1.
- Fuente: ISO JP PSN NPJH50201, SHA-256 304b5dc4c51b06abed312c2215215a55ec20326dea4adfd960f913790fd1dfc1. ISO destino: a4c0af643df36f213ae7f28d1a67f0c7018c23f167942a73634a699c8b2da183. No usar BB ni la ISO inglesa como entrada del XDelta.

## Reproducir
python build_bc.py BB.iso JP.iso EBOOT_JP_descifrado.bin DLC_JP/ULJS00244 DLC_BB/ULJS00244 D2_A09AR.xdelta zones_manifest.json BC.iso scratch salida.rar QA_P32BC.json packer_lzs
python emit_bc.py JP.iso BB.xdelta BB.iso BC.iso QA_P32BC.json salida.xdelta prueba.iso

Requiere módulos de las versiones anteriores, NumPy, Pillow, SciPy y fuente NotoSerif-Bold. No se suben ISOs ni recursos del juego al repositorio: solo scripts, manifiesto de metadatos, informe y enlaces de entrega.

## Evidencias visuales privadas
[P32BC_QA_GRAFICOS_ZONAS.zip](https://drive.google.com/file/d/1un0aSK3a1YYnMj9nt_pNNi230Vl1vfY1/view?usp=drivesdk) — comparación de atlas antes/después, carteles de zona y QA. SHA-256 8c3e13bd00e83ca5ce01fabec5a89e331e4ef60695050238cdc968b86381f028; verificado en Drive.
