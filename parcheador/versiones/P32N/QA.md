# P32N — ampliación tipográfica uniforme (10-12-2026)

Tamaño de 23 a 26 px (+13,04%), Noto Serif Bold, escala 4x y reducción Lanczos; línea base y=30 común. Placas de ancho igual al ancho rasterizado del nombre + 77 px (remates 36/35, márgenes 3/3). Altura 45 px. No escalado horizontal. La anchura máxima de 555 px es inferior a la capacidad ensamblada original de 557 px. El tamaño 27 con esos remates no cabe en 9432. Los 17 rótulos se generan desde piezas sin letras del original 9420, no desde P32M. No se encontró plantilla vacía completa. Se conservan los 16 bancos de paleta, cabeceras y UV originales. Algunos bancos originales tienen índice 0 opaco: la transparencia de los márgenes durante la animación debe probarse en PPSSPP. Los cortes de animación no se han validado en ejecución.

Se mantienen los tres cambios ya establecidos: Estómago del Diablo, Colina Chou-Fleur, Halo Angelical. Siete nombres respaldados por registros del guion JP→ES; diez provisionales. No se modifica el maestro.

## Resultados del laboratorio
- 17 diseños / 19 apariciones físicas, 287229 texels modificados contando duplicados.
- Roundtrip 4bpp, límites de texto, cabeceras y píxeles fuera de los recortes verificados.
- Índice y longitud de ANMPACK intactos. Comparación exacta de todos los bytes fuera de los bloques seleccionados y fuera de ANMPACK; relectura de la ISO destino correcta.
- JP fuente: 304b5dc4c51b06abed312c2215215a55ec20326dea4adfd960f913790fd1dfc1
- ANMPACK fuente: bf407acc05a543a506c59292af7fdbbfd81caaebd81e8f1a8aaae55f38de8f57
- ANMPACK destino: f57006a6d76a92fb042b5cef85d46ff6a5335e74cde66d5c8d9d88fc23f2b3f6
- ISO laboratorio: 74db622a4d07efbdf0ff8523e6acb0e4b1bc7e2aeef25de5bb4e0bc7c40e74ff (596967424 bytes).
- Delta local P32N_rotulos_delta.json: 1494035 bytes; SHA256 85e4a701442249d0c1739653dcd83a316f033990915b190dc79352262ee21144. El generador CLI emite metadatos abreviados, el hash del JSON puede diferir; el hash del ANMPACK generado está fijado.
- Vista previa PNG es reconstrucción de los índices nativos, no captura de PPSSPP.
- Código de rasterización y reinserción ejecutado en laboratorio; wrappers CLI publicados no probados por separado. No distribuir ISO ni arte comercial.

## Reproducción
```sh
python parcheador/versiones/P32N/prepare_large_locations.py original_jp.iso ruta/NotoSerif-Bold.ttf delta.json
python parcheador/versiones/P32N/apply_large_locations.py original_jp.iso P32N_lab.iso delta.json --laboratorio
```
P32N sustituye los deltas de placas P32J–M, no se aplica encima de ellos. Rama creada desde P32K (P32L/M no tenían rama publicada). Base acumulativa P32G/P32H pendiente de recuperar y verificar. No merge a main. Betatesting pendiente.
