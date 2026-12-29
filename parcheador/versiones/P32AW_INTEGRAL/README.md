# P32AW — candidata acumulativa experimental (2026-12-28)

**Solo base JP PSN ULJS00244.** P32AU reconstruida desde su XDelta exacto; DLC P32AI recuperados desde los deltas y comprobados contra sus cuatro SHA originales y destino. No distribuye ISO, EDAT, datos de audio ni texturas comerciales dentro de este directorio.

## Incidencias de las capturas

| Incidencia | Intervención | Alcance de verificación |
|---|---|---|
| Espaciado de mayúsculas, tildes, acentos; É pequeña | Métricas y glifos heredados de AS/AT; ancho de tinta y pares, rutas ancho/centrado, sin regresión en AW | Modelos de píxeles/MIPS previos, no captura de todas las rutas |
| Cuadros de diálogo con medio ancho vacío, páginas partidas | Reflow acumulativo AQ/AS/AT; en DLC 252 grupos redistribuidos y 200 filas evitadas | 38.378 filas ordinarias ISO, 347 especiales/variables con límites; DLC 6.908 ordinarias, sin desbordamientos medidos |
| Opciones desordenadas y tamaños inconsistentes | 2 columnas de AS; 10 selectores a fuente normal AU | 15 estados en modelo CPU, no recorrido completo interactivo |
| Nombres sin primera letra y recortados | Rutas de caracteres y campos arreglados en AS/AT; "(Nada)", "(Quitar)", nombres de equipo, opciones | Conservados acumulativamente; no se ha visto cada opción en PPSSPP |
| Estadísticas en inglés, demasiado comprimidas | Diseño nativo AT + 31 rutas HUD UV/destino AU; SYS6 PV inferior reparado en AW | Atlas, proporciones y recortes de fuente inspeccionados, no prueba de todas las pantallas |
| SYS6 manual, japonés residual | 12 rótulos del PNG del usuario trasladados a sus celdas de la TXP indexada; PV separado restaurado | CLUT nativa íntegra, regiones no editadas iguales a AU. Texto y ornamentos inspeccionados |
| Carteles de combate verticalmente descentrados | 9 celdas SYS3 centradas verticalmente; se conservaron los píxeles originales y se desplazó el signo invertido por separado | Centro de caja de tinta a <= 0,5 px del centro de celda. No demuestra el centrado de la composición final ni de todos los demás carteles |
| Objetivos y recompensas descentrados | Ajustes X SYS4 de AS y números de recompensa anclados | 16 estados de recompensa en modelo CPU; falta comprobar marco/UV de objetivo mediante juego |
| Re-Action!! en inglés | SYS7 traducido Reacción!! usando donantes de serif nativa y CLUT/ornamentos | Vista de atlas, no captura runtime; glifos serif adaptados, no una copia idéntica de una fuente inexistente en el original |
| Shut up / murmura | AS: ¡¡¡CÁLLATE!!! y acotación entre paréntesis | Conservado; búsqueda de frases inglesas específicas |
| Entidades inconsistentes | Éclair, Homard, Prier, Alouette, Culotte; Pot-au-Feu corregido en evento 489 de talk15_jp desde ポトフ | Búsqueda de nombres seleccionados en TALK; Santa de la Luz = 光の聖女; Santa Doncella = 聖女会 (institución), no sustitución ciega |
| Japonés e inglés residual, traducciones poco naturales | Escaneo de los 17 TALK y anclas SCRIPT reconocidas; terminología AU/AT y gráfico AW | 39.277 cadenas decodificadas y 7.333 cadenas DLC, cero coincidencias del filtro (no garantiza todo el texto/arte ni revisión literaria completa) |
| Tipografía original de cargar, avisos y gráficos | AT recuperó glifos de los recursos de origen; AW sólo toca SYS3/6/7 y una cadena de TALK | El resto de la ISO AU no cambia |

## DLC
Se sincronizan las 30 entradas START que son byte a byte idénticas en sus originales JP. De ANM se transfiere únicamente el grupo idéntico de origen; de magic.dat, registros idénticos en origen, preservando el stride 256 de AI. De TALK se compara encabezado y cuerpo completo del evento japonés: 2.178 coincidencias y 1.031 eventos comunes actualizados. Se mantiene la cantidad y los encabezados de eventos, y se conservan los miembros distintos char.dat, face.dat, script00.dat. El reflow usa la lógica AQ y valida los tokens no textuales, márgenes y máximo 3 líneas. Las variantes DLC originales diferentes no se reemplazan con las de ISO. PARAM.PBP intacto. RAR4 verificado mediante libarchive, archivos y SHA comprobados.

## Reconstrucción
Ejecutar en raíz del repositorio:
```sh
g++ -O3 -std=c++17 parcheador/app/scripts/nis_lzs_pack.cpp -o packer
python parcheador/versiones/P32AW_INTEGRAL/build_aw.py AU.iso JP.iso DLC_JP/ULJS00244 DLC_AI/ULJS00244 sys6_ES_solo_JP.png AW.iso AW_DLC.rar QA.json scratch ./packer
python parcheador/versiones/P32AW_INTEGRAL/emit_aw.py JP.iso P32AU_EXPERIMENTAL_JP_ES.xdelta AU.iso AW.iso QA.json AW.xdelta scratch/verify.iso
python parcheador/versiones/P32AW_INTEGRAL/verify_rar.py AW_DLC.rar scratch/extract
python parcheador/versiones/P32AS_CORRECTIVE/audit_as.py AW.iso audit.json
```
El PNG de entrada se obtiene con el traductor SYS6 de P32AV y el recurso manual del usuario. Se requiere NumPy, Pillow, SciPy, libarchive; incluye la validación de SHA exactos. XDelta comprobado por decodificador VCDIFF independiente (1655 ventanas).

**Estado:** candidata experimental, no release final. La auditoría estática no sustituye prueba interactiva de combate, transición, guardado, rutas DLC, presentación dinámica de todos los carteles ni cotejo semántico japonés-español del corpus completo. Los recursos DLC diferenciados preservados requieren pruebas adicionales. 
