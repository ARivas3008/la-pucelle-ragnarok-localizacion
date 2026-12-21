# P32AT experimental — restauración tipográfica y revisión de layout

Base acumulativa exacta: P32AS. El único destino es la ISO ULJS00244 japonesa; la ISO de referencia inglesa se usa para recuperar los píxeles nativos del HUD, no para traducir el guion. No se incluyen ISO, texturas originales ni corpus comercial en este directorio.

## Cambios implementados

- SYS1: restauración desde la referencia gráfica nativa, comparando píxel por píxel fuera de las regiones de P32AS. 31 rótulos reconstruidos a partir de glifos originales y derivados manuales; cinco abreviaturas originales compatibles con español conservadas. Contorno y CLUT nativos. Los caracteres que no existían en un rótulo se reconstruyeron con trazos de los glifos originales; no son copias exactas de una fuente inexistente en español.
- SYS2: rótulo SALTA con píxeles de SELECT/START. SYS6: PV con píxeles del donante nativo y recuperación del fondo transparente. ANM 9207: 14 rótulos de habilidades en FontB nativa, variantes regular y negrita, centrados según su tinta real; la negrita añade un píxel, no se aplica escalado no uniforme. No se modifican paletas.
- 118 identificadores de letras ASCII, doble byte y acentuadas. 13 924 pares comprobados por su primer/último píxel de tinta, tomando como separación de referencia o+p; 6 163 entradas de kerning corregidas. á/é/ó recuperan avance de 8 px en vez de 9, también en la tabla F0 alternativa. No se modifican signos, números, espacios entre palabras ni IDs.
- Rutina proporcional común de centrado: último píxel de tinta en vez de avance de cursor para letra latina final; selección conserva cota de ancho original. 2 124 casos ejecutados por simulación de instrucciones MIPS y delay slots. Recalculados marco de título y encabezado de opciones. Se conservan llamadas anteriores de menú de dos columnas.
- Revisión estructural de los 17 TALK, con 45 cambios, 22 paginaciones prescindibles eliminadas. 38 378 líneas medidas por cota conservadora; 347 filas de símbolos nativos y variables separadas y comprobadas por una segunda cota. Se conservaron los controles no textuales. No se unen páginas con un opcode intermedio, escena, voz, elección o pausa expresiva explícita.
- Cotejo directo japonés: tutoriales talk00 entradas 13–27 y prólogo/tutoría talk01_jp 1009/1022. Diez sustituciones integradas. Santa de la Luz y Santa Doncella no son sinónimos automáticos: 光の聖女 es el título y 聖女会 es la organización. Se conservan sus distinciones. La revisión literaria de la totalidad del corpus sigue pendiente.
- Auditoría independiente de la ISO: 39 270 textos decodificados (TALK y 407 anclas SCRIPT), ningún match de los patrones japoneses o del conjunto acotado de expresiones inglesas auditado; siete textos no decodificables. No prueba inexistencia de japonés en imágenes ni en rutas desconocidas.
- Parche VCDIFF directo sobre JP: 54 082 178 bytes, verificadas 1 653 ventanas del decodificador independiente y hash idéntico a ISO destino.

## Reproducibilidad

Dependencias Python: numpy, scipy, Pillow y módulos anteriores del repositorio. Compilar `parcheador/app/scripts/nis_lzs_pack.cpp` como packer con g++ -O3 -std=c++17.
```sh
python build_at.py P32AS.iso JP.iso EN.iso P32AT.iso /ruta/packer /ruta/scratch QA_AT.json
python emit_at.py JP.iso P32AS_EXPERIMENTAL_JP_ES.xdelta P32AS.iso P32AT.iso QA_AT.json P32AT_EXPERIMENTAL_JP_ES.xdelta test.iso
python ../P32AS_CORRECTIVE/audit_as.py P32AT.iso audit_at.json
```
Los tres hashes de entrada están fijados en el código. El QA público sintetiza el informe local de reinserción y su auditoría independiente.

## Puerta de entrega
**Experimental, no certificación final.** No hubo ejecución gráfica real PPSSPP en esta sesión por limitación del servidor gráfico. Pendientes: confirmar recortes reales de UV de todas las texturas y rutas de HUD, centrado gráfico restante (SYS4 y otras animaciones), glifos en rutas distintas de FontB 14 px, revisión completa del japonés/inglés, textos dinámicos y betatesting de todos los menús y episodios. No afirmar «cero errores en toda la ISO» a partir de la medición estática.
