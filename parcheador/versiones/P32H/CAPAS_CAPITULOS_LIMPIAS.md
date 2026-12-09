# Capas limpias de capítulos — 9 de diciembre de 2026

Se mantiene la rectificación: no se usan las 30 candidatas rechazadas con reconstrucción del fondo JP. No se ha modificado la ISO ni generado TXP acumulativos.

## Búsqueda

ISO JP PSN autenticada SHA256 304b5dc4c51b06abed312c2215215a55ec20326dea4adfd960f913790fd1dfc1. Se amplió la búsqueda anterior en BGPACK (285 miembros, 27 TXP, 370 bloques KM2 candidatos) a los 360 miembros ANMPACK y 144 MAPPACK. Los 276 LZS se expandieron sin errores; se examinaron cabeceras TXP y 82 candidatos KM2 en ANM/MAP (60 únicos). Con el descriptor de grupos de animación se localizaron 678 candidatos (292 únicos, interpretaciones heurísticas de 4/8bpp de 256×128/256); sus vistas no mostraron el fondo completo ni una pareja de mitades de la tarjeta. No se localizó una plantilla limpia independiente dorada/carmesí. La búsqueda no prueba que no exista en un formato todavía desconocido.

## Salida

- 16 capas de texto PNG RGBA de inicio de 480×170, sobre transparencia desde cero. Encabezado y texto del manifiesto P27G sin cambiar palabras. Noto Serif Bold (familia histórica, nueva rasterización); contorno dorado de un píxel. No se han compuesto sobre tarjetas con letras.
- 14 bases de cierre de 128×64, extraídas de los 22 grupos físicos del ANMPACK original, con la banda textual transparente (índice 0) y los ornamentos originales conservados exactamente. Se entregan base, texto independiente y composición. Se preservan los textos históricos RC041 REV3 sin reconciliarlos con los títulos P27G. Se ajustan tamaños para margen real de un píxel; 14/14 sin recorte del contorno y con RGBA fuera de zona textual idéntico al original.
- El dorado RGBA es propuesta; no se ha codificado en CLUT ni validado el comportamiento de animación. Tampoco se recuperó el raster español exacto de P32G. No certificar betatesting.
- ZIP local P32H_capas_capitulos_sin_fondo.zip: 60 archivos, 442912 bytes, SHA256 638635612f86ae39c97508700a0c517a4320c1a90c1a844db1edb13c67f12286, CRC verificado. Incluye QA.json con hashes de cada capa, referencias de grupos y offsets. No se suben recursos comerciales al repositorio.

Para completar inicio: recuperar una plantilla limpia auténtica por ruta y componer las capas sin modificar ningún píxel exterior al alfa de texto. Para completar cierre: cotejar el raster español acumulativo y resolver paleta/animación antes de reinserción. Mapa: conservar «Mapa» de RC032, no reabrir edición.
