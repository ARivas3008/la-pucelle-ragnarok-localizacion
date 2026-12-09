# Paquete de edición gráfica 1:1 — 2026-12-09

Entrega local: `LaPucelle_recursos_edicion_grafica_1a1.rar`, RAR4 sin compresión, 11 128 270 bytes, SHA256 `7705ddf87a6571655ec75dd25317d97e684ecb4a010b54ad1fd2a0e3c7eab27f`. Se releyeron los 341 archivos con libarchive y se comparó SHA256 de cada uno. No se publican recursos comerciales ni la ISO en GitHub.

## Extracción
ISO JP PSN autenticada `304b5dc4c51b06abed312c2215215a55ec20326dea4adfd960f913790fd1dfc1`; ISO EN aportada autenticada `4360707b251a0f7776a222512926f1f58fb47bda0060b667168de8a1e122e9f5`. 42 TXP directos por ISO en START+BGPACK, dos de fuente; se entregan 40 pares de TXP no tipográficos y sus PNG 1:1, muestras rasterizadas de glifos, bancos CLUT adicionales, copia EDITAR_ES.png donde corresponde, inventario CSV, guía global y guía individual. Se preserva el PNG aprobado de item.txp sin rediseño. Referencias no equivalen a pendientes confirmados. JP capítulos 480×170 4bpp lineal; EN 8bpp swizzled, última franja parcial decodificada de forma compacta, pendiente de cotejo específico. No sustituir formatos EN sobre JP.

## Guía de edición
- sys2: preservar botones físicos, investigar rótulos restantes.
- sys3: PLAYER TURN, ENEMY TURN, GAME OVER, STAGE START/CLEAR, WIN, DRAW, LOSE, FIGHT!, turn. Conservar números.
- sys4: encabezado y cuatro objetivos. Topónimo de criatura por cotejar con maestro JP→ES.
- sys5: BONUS+, hit!; conservar cifras.
- sys6: Lv/HP/SP/Mv/Jm, efecto elemental, dirección, Flow Range/Tiles/Portal/turn(s) till spawn/Flow y cuatro estados de conversión. Hoja 128×96 adicional; seis rótulos aún sin localización binaria exacta.
- sys7: Re-Action!! partido en dos franjas; conservar cortes.
- item: ocho iconos aprobados, no redibujar; integración acumulativa pendiente.
- at01–12 y at15–18: 16 encabezados y títulos del maestro P27G, con las ocho alternativas del usuario registradas en `integracion/p29r_textos/referencia_titulos_usuario_20261206.json`. No resolver divergencias silenciosamente.
- wmap_03: World Map → Mapa del mundo. title_mj: preservar logotipo oficial y verificar subtítulo. title2: conservar copyright. Otros fondos y marcos no deben editarse sin texto demostrado.

## Límites
Los 15 TXP directos de START de cada uno de los cuatro EDAT aportados coinciden con los originales JP del juego base; se incluyen cuatro informes de hashes, no se duplican imágenes. MAPPACK (144 LZS) y ANMPACK (360 miembros) coinciden JP/EN; no se ha inspeccionado exhaustivamente el contenido anidado. Cartel japonés de la cueva y demás posibles inscripciones permanecen en investigación. La comparación es entre originales aportados, no con P32G/P32H acumulativa. Sin modificaciones de ISO ni nuevas pruebas PPSSPP; antes de reinsertar cotejar correcciones existentes. No merge main.
