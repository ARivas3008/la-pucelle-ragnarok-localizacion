# P32BB — terminología canónica y margen del selector
Fecha 2026-12-29 (Lima). Candidata acumulativa de AZ, posterior a BA; no es versión definitiva.

## Terminología
Se aplica primero la tabla P32BA_TERMINOLOGIA/terms.py, cotejando la fuente japonesa y sin mezclar identidades. Entre los términos canónicos: Compañía Rosenqueen, Udon Yamasemi, Catedral de la Orden, Atrio de la catedral, Capilla de la Orden, Orden de la Doncella, Santa de la Luz, Santa de la Oscuridad, Poitreene, Eringa, Mundo Oscuro, Pot-au-Feu, Monte Tarte, Colina Chou-Fleur, Aldea Crockett, Estómago del Diablo, Cueva de entrenamiento, Caballero Negro, Prier, Señora Demonio. Iglesia de la Divina Madre es una organización diferente y no se fusiona con la Orden.
Se distinguen además objetos de IDs japoneses diferentes: Puño cerrado, Vara del viento, Vara del gran sabio, y Pasillo del Derrumbe frente a Pasillo de Tinieblas.
- 767 bloques de TALK/selector de ISO + 20 de DLC = 787. Incluyen 31 correcciones de nombre repartido entre páginas (27 ISO + 4 DLC). El paso trans-página solo permite una continuación 02 sin otra instrucción, y conserva las cabeceras, los tokens y la cantidad de filas. No mezcla personajes ni ramas.
- 12 registros fijos en ISO y otros 12 en cada DLC, cinco campos EBOOT, nombres extendidos de mapinfo incluidos. Se conservan los datos de jugabilidad.
- Reauditoría de alias definidos: 9.124 eventos ISO y 1.204 DLC = 10.328; cero coincidencias residuales de las variantes especificadas. No implica haber revisado todos los posibles sinónimos ni todos los textos literariamente.
- Se mantienen anchos y capacidades del ejecutable. 45.325 líneas físicas analizadas, cero posibles desbordamientos detectados. La cota de variables no garantiza cualquier nombre dinámico del jugador.

## Cursor
Rutina nativa 102328, sitio 102360. Retraso horizontal de cuatro píxeles de la mano nativa, solo si x≥17; si no, mantiene posición original. 66 llamadas identificadas; modelo de coordenadas 545 casos. Conserva sprite, instrucciones de economía y texturas. El ejecutable de BA y BB es idéntico; en BA se comprobaron ambos estados del selector Sí/No, menú principal y rótulo Catedral de la Orden. BB arranca en PPSSPP 1.20.4. No se certifica visualmente cada uno de los 66 sitios ni todos los carteles.
No se alteraron los gráficos Nivel+, Reacción, Cargando; pendiente donante original Cargando de Disgaea 2 verificable y cotejo de los carteles con el diseño nativo. No se han redibujado usando IA ni sustituido por un estilo ajeno.

## Guardia de economía
14 regiones originales JP idénticas. 253 registros × 5: 70 bytes de metadata intactos por registro. 10.120 ejecuciones sintéticas de precios, 10 casos de aritmética de cartera y cuatro mutaciones rechazadas. No se modificó la rutina de compra ni venta: la compra/venta real de AZ se mantiene como evidencia previa, no como prueba interactiva nueva de BB.

## Entregables privados verificados
- [P32BB_JP_ES_EXPERIMENTAL.xdelta](https://drive.google.com/file/d/1JRLcaoVrcVa2zx0uTMBKedN5U9PrF3bY/view?usp=drivesdk) — 63.470.086 bytes; SHA-256 2a5caf752de0c59e9d6f208dd01847e9e4e1cc472eeab72756939cafb041753e. Decodificación independiente 1.655 ventanas con resultado idéntico.
- [P32BB_DLC_ES.rar](https://drive.google.com/file/d/1OrlGsQGJTfxaZX1p9C8lxWesX3WChcW1/view?usp=drivesdk) — 21.583.003 bytes; SHA-256 4a2167b41c0029751d50297729a81faeb90451ded210b12c2f3615534e6d3c52. Cuatro EDAT y PARAM.PBP; extracción y comparación independiente byte a byte.
- Base ISO japonesa PSN NPJH50201, SHA-256 304b5dc4c51b06abed312c2215215a55ec20326dea4adfd960f913790fd1dfc1. Resultado BB 35db140f91cc69be0cac43f711635d9cd5393bf0bde0b1d578908f982b532041. No aplicar a la ISO inglesa o ya modificada.
- No se sube la ISO ni recursos originales a GitHub.

## Reproducir
1. Ejecutar build_bb.py con los argumentos de build_ba.py (base AZ, ISO JP, EBOOT JP descifrado, DLC JP, DLC AZ, ISO destino, scratch, RAR, JSON, packer LZS).
2. Ejecutar P32BA_TERMINOLOGIA/cursor.py con ISO destino, JSON y EBOOT JP descifrado.
3. Ejecutar verify_terms.py ISO destino, ISO JP, directorio DLC destino, directorio DLC JP; falla si quedan alias coincidentes.
4. Emitir con P32AW_INTEGRAL/emit_aw.py.

## Evidencias y diario completo
[P32BB_QA_TERMINOLOGIA_PPSSPP.zip](https://drive.google.com/file/d/1gW1lPhmNAklq9ENQfIsbc6VbGRUTeUT8/view?usp=drivesdk) — capturas de PPSSPP en color (diferenciadas BA/BB), QA detallado y scripts; SHA-256 080bd39da046ec6eaac798540055e94b4f0c82262951ca4e9b48985a8fc3522c.
