# P32BK — tipografía y abreviaturas (experimental, ISO JP)

Reconstrucción de P32BK desde la versión acumulativa P32BJ tras caducidad de los archivos temporales. No se distribuyen la ISO ni recursos extraídos. La versión se genera únicamente sobre la ISO japonesa PSN NPJH50201.

- SHA-256 ISO JP: `304b5dc4c51b06abed312c2215215a55ec20326dea4adfd960f913790fd1dfc1`
- SHA-256 delta P32BJ: `39a1915adf39ccc62c43f0bd9094b20f96a99808394b4f67b690beae934f6a1d`
- SHA-256 delta P32BK reconstruido: `4d516cd722c8b7ca5d602fdef25578e7f37dc13933b472101f1f0a37af872536`
- SHA-256 destino: `3847bbc9ed8883a8de4437089f615ddad442e350350dd6e9a18c453cfdba5eb0`

## Correcciones tipificadas

* **LOC-PUNC-01**: detectar signos de cierre sin apertura, distinguiendo continuaciones del diálogo entre comandos/eventos, exclamaciones no verbales y frases extranjeras. Se corrigen 22 grupos en 20 tramos, sobre las 14 correcciones OK previas de P32BJ. Se preservan identificadores y todas las opciones.
* **FONT-DECODE-01 / FONT-ADV-01**: P32BJ resolvió el consumo indebido de la primera letra tras la puntuación. P32BK hace que 15 símbolos ASCII utilicen los correspondientes glifos nativos CP932 en la ruta FontB 14 px y que la medición use la misma equivalencia. El avance de «(vuelta)» baja de 69 a 49 px. No se modifica el texto de bajas aliadas ni se redibujan texturas.
* **FONT-Y-01**: Á, É, Í, Ó, Ú se desplazan +1 px en Y respecto de P32BJ en la salida de dibujo FontB de 14 px. Se mantiene la corrección anterior para Ñ y Ü; las minúsculas, otros tamaños, anchura y kerning no cambian.
* **LOC-ABBR-01**: se inventariaron 73 registros (51 etiquetas estáticas, 18 nombres de habilidad y 4 códigos de estadísticas). Se amplían 13 mediante reubicación de cadenas en 4096 nuevos bytes cargados del ELF, con comprobación de cada referencia y avance del motor más un píxel de margen. Se conservan o bloquean 28 (un cuadro estrecho, cuatro cadenas contiguas, una clave lógica, 18 habilidades de campo 20 bytes, cuatro códigos legítimos); 32 pendientes de verificar geometría/contexto o formato numérico. La auditoría CSV da la razón de cada decisión.
* **BIN-LINE-01 / UI-COL-01 / UI-OVERLAP-01 / UI-NV-01**: se conservan la capacidad de 2048 bits por fila, el pie alineado, las dos columnas de estadísticas y los nueve ajustes NV de P32BJ.

## Validación

Se reconstruyeron ambos destinos completos y compararon sus 731 088 896 bytes fuera de las regiones autorizadas. Se modifican 17 ventanas VCDIFF. El verificador lee el delta generado y ejecuta las instrucciones MIPS relevantes: 88 320 rutas de decodificación, 90 comparaciones de anchura y 2592 casos verticales. Los 15 084 eventos, 145 opciones, 33 110 líneas medibles y 347 no medibles conservan su integridad; no hay desbordamientos en las filas medibles y los recursos no TALK son idénticos. Estas son verificaciones binarias y sintéticas, **no betatesting real en PPSSPP**.

## Reproducción

Desde este directorio con la ISO JP propia y el delta P32BJ guardado:

```sh
g++ -O2 -std=c++17 ../P32BJ/nis_lzs_pack.cpp -o nis_lzs_pack
python3 build_bk.py JP.iso P32BJ.xdelta ./nis_lzs_pack out
python3 verify_bk.py JP.iso P32BJ.xdelta out/LaPucelle_P32BK_JP_ES_Experimental.xdelta out/QA_P32BK.json
python3 audit_bk.py JP.iso P32BJ.xdelta out/LaPucelle_P32BK_JP_ES_Experimental.xdelta out/QA_P32BK.json out/auditoria_abreviaturas_P32BK.csv
```

El parche resultante se aplica directamente a la ISO original JP, no a una ISO ya parcheada. Los scripts, informe y CSV se conservan en GitHub; el delta se entrega en los archivos privados del proyecto.
