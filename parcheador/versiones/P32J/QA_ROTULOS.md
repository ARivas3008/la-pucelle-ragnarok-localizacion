# P32J — placas de entrada de localizaciones (10-12-2026)

## Fuentes y hallazgo
Inventario histórico del usuario `02_rotulos_y_cierres_ANM.csv`, filtrado estrictamente a `rotulo_entrada`. Se extrajeron realmente las ISO de los archivos del proyecto, ambas con SHA-256 comprobado:
- JP PSN: 304b5dc4c51b06abed312c2215215a55ec20326dea4adfd960f913790fd1dfc1 (596967424 bytes).
- EN 1.1.2: 4360707b251a0f7776a222512926f1f58fb47bda0060b667168de8a1e122e9f5 (858937344 bytes).

Escaneo de miembros NISPACK de ANMPACK.DAT, cabeceras de grupos alineadas a 16 bytes, IDs 9400–9439, validación de descriptores, dimensiones, límites y CLUT. 17 grupos, 19 apariciones físicas; 19/19 bloques coinciden byte a byte en el mismo miembro/offset de JP y EN. Las imágenes decodificadas contienen japonés; ello no descarta rótulos traducidos en otros recursos de la referencia inglesa. No confundir con aperturas de capítulo de BGPACK ni con texto dinámico del mapa.

## Edición
Se reensamblaron las placas desde sus recortes ANM de 45 píxeles de alto, con 2 o 3 fragmentos. Atlas 256×128 o 256×256, 4bpp swizzled (teselas de 16 bytes × 8 filas), 16 bancos CLUT RGBA por grupo. Se conservan las cabeceras, coordenadas, todos los bancos CLUT, índices transparentes, bordes y el resto del atlas. Se reconstruye **solo la banda interior de texto** a partir de una franja auténtica sin letras del extremo derecho del rótulo 9420 (x186:195, y65:96), repetida en espejo y cuantizada a la paleta original de cada destino. No es una plantilla limpia completa recuperada; el motivo repetido y el nuevo raster tipográfico son decisiones de diseño de esta candidata. No se utiliza inpainting ni generación de imágenes. Fuente Noto Serif Bold, tamaño variable para ajustar la caja; relleno marfil y contorno oscuro, CLUT original. Se corrigió la primera prueba para ampliar la banda hasta y7:38, protegiendo remates y transparencias.

| ID | Rótulo histórico conservado | Apariciones | Ancho ensamblado | SHA256 de bloque editado |
|---|---|---:|---:|---|
|9401|Casa de Angélique|1|506|5be764d8c82dc9a7624dbc2101c0e5c01f57e3fafc30fef7413057d9f69aa511|
|9402|Ciudad deshabitada|1|409|745429481f5488e0daa3a48e4dd85dbdfcbd77b550a3194813387ef063a576fb|
|9404|Las tinieblas del corazón de Éclair|1|557|43c54e78f875d0f53d112665e2ac1eb0af4535c68b7415c0b84d36e8d5b4f81f|
|9408|Habitación de Hermes|1|460|f9337c1cdb38c6419475aefe68947da755167658ae03325ec8e2e7fb9544c8be|
|9411|Aldea Cuscús|1|358|bdf8beec731f6252ed74902e2875fa07d1da5947705f4a04c377375b25bcd899|
|9412|Monte Champignon|1|601|c8731b035814664a110bbede86c2881af0ea6696bb94c1783c55ace0ea02df11|
|9413|Castillo de Cresson|1|358|3deccb475c9a3a58684005793233e9b76966076d44cc71c0868b7263ae4c56b0|
|9415|Patio del castillo de Cresson|1|460|1b7e7c67a2f9e28e8327cba0abab0efb25a76fa231ddc1499f2ca97f31115f7f|
|9419|Colina Choux-Fleurs|1|557|514b4adf7a2446747f9c53e0898a6153464171c8cee2f1667102378af54ee5bd|
|9420|Monte Tarte|1|297|25e1b47cec078f7e3d8949aa71b3b85fb13496d710743550e0129281596e884d|
|9422|Bosque Meunière|1|460|9da08aea8960e2f232018961d8e4f2441c9de95edf00b651cff6da20ee61df55|
|9423|Panza del Diablo|1|358|21ce55b364b60f796b477302c0679bff14a6ab68568e1d330d4c73db592039c4|
|9424|Cueva de las Ruinas|1|358|895aab45680702582382e1ca7124d151a1b287e6dfb641f0b0ab565f92295acd|
|9425|Biblioteca Real|2|358|57b5c660eebbe63493bc0f13d38baf8a2ec3998950d7656cbac5768f3c599ecf|
|9426|Puerto Mayonesa|2|506|bba93f3a0d101a5802ef5255df6fe44852024d19203ac60a09a73b0d4adaf81e|
|9432|Fortaleza subterránea de Montblanc|1|557|eb64b49f8256f5243fca55a9f08fe249fd2740b44512afa0205d31ea4b4e570e|
|9433|Puerta Angelical|1|557|ec00765014d4d7fac97ccd3c2564eaca13da83136db22c88deba98573a2a2995|

## Pruebas reales estáticas
- 17/17 diseños codificados y decodificados; roundtrip del formato original y de los nuevos índices.
- 19/19 ocurrencias sustituidas físicamente en una ISO JP de laboratorio, releídas y cotejadas.
- 106902 bytes / 191786 texels cambiados contando apariciones.
- ANMPACK original bf407acc05a543a506c59292af7fdbbfd81caaebd81e8f1a8aaae55f38de8f57; nuevo a9d0126298613080a000e63dcd5e4764db16ee94c456a1e4bfd3be40af933cbb. Índice y tamaño idénticos; comparación byte a byte fuera de las 19 regiones superada.
- ISO laboratorio a76706aeac98af382b2f9397596b90c3b78d28b998bd284ad8a08e1b4c67a259; tamaño idéntico al original. Todos los bytes fuera de ANMPACK idénticos.
- `P32J_rotulos_delta.json` 1089419 bytes, SHA256 36e5900c6c7c46a14b7bdec4e67f9dc958dfbd1aaae9fa167930af01fd52e029, entregado localmente junto a la comparación a resolución nativa. El JSON incorpora adicionalmente los campos de auditoría de la ISO de laboratorio. No se publica una ISO ni el arte comercial original.
- Pillow 12.3.0, NumPy 2.3.5; NotoSerif-Bold.ttf SHA256 0af0ff2be8f84910fb21ec5fe1b6b7395e3073250502a334baf6ca2f860c88fe.

## Reproducción
```sh
python parcheador/versiones/P32J/prepare_locations.py original_jp.iso ruta/NotoSerif-Bold.ttf delta.json --preview placas.png
python parcheador/versiones/P32J/apply_locations.py original_jp.iso P32J_laboratorio.iso delta.json --laboratorio
python parcheador/versiones/P32J/apply_locations.py P32G.iso P32G_rotulos_P32J.iso delta.json
```
Los algoritmos de escaneo, rasterización, empaquetado y reinserción se ejecutaron en el laboratorio; los wrappers publicados son una adaptación a CLI y no se han ejecutado por separado. El generador omite dos campos de auditoría del delta entregado, por lo que el hash JSON completo puede diferir; cotejar hashes de cada bloque y ANMPACK. Para una base P32H acumulativa futura, fijar su hash autenticado con --expected-sha256. El aplicador valida los hashes de origen de cada bloque y aborta ante conflicto; no fuerza sobrescritura. No usar la candidata de laboratorio como reemplazo de P32G/P32H. No merge a main.

## Pendientes y alcance
No se ejecutó PPSSPP en esta tanda; no se certifica que la animación, recortes parciales o desplazamientos funcionen visualmente en todas las escenas. Pendiente recuperar P32G acumulativa y delta de cierres P32H, probar P32J sobre base acumulativa y comprobar entradas reales, incluyendo Panza del Diablo, Biblioteca Real y Puerto Mayonesa. Las 17 placas no demuestran la totalidad de rótulos de todo el juego. No se alteraron mapas, finales, aperturas, menús ni diálogos.
