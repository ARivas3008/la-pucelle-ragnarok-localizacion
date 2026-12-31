# P32BL — Paginación global y columna numérica a la derecha

Versión experimental acumulativa de P32BK. Aplicar únicamente sobre la ISO japonesa PSN NPJH50201 original. No se redistribuye ISO ni recursos extraídos.

- ISO JP SHA-256: `304b5dc4c51b06abed312c2215215a55ec20326dea4adfd960f913790fd1dfc1`
- P32BK SHA-256: `4d516cd722c8b7ca5d602fdef25578e7f37dc13933b472101f1f0a37af872536`
- P32BL SHA-256: `0ae4f3646364a9ba9f9dec9ff948049964ee39bda08b4b10c4065441b32a53b4`
- ISO destino SHA-256: `8d291bf01b5fbe2aceb8ad417c8ea7f0058ffdbe036224700601749151859523`

## LOC-PAGE-02: paginación global

La captura del reclutador del Mundo Oscuro corresponde a talk00.dat, evento 70, tramo 6. El algoritmo anterior preservaba cortes tras puntuación o líneas de continuación, dejando «la» sola al final de una página y «Síntesis mágica» en la siguiente. Se ha eliminado esta barrera sintáctica dentro de cada tramo continuo. El algoritmo recorre los 17 TALK y agrupa páginas contiguas de prosa del mismo retrato, delimitadas únicamente por el opcode 02. No atraviesa cambios de voz, comandos, opciones ni eventos. Las páginas de listas, símbolos, reacciones no verbales y variables no medibles conservan su distribución. Cuando el primer cursor está heredado o no está demostrado, se emplea exactamente la cantidad de filas emitida originalmente; después de un 02 se permiten las tres. Si no sigue un reset, se conserva el índice final de fila. No se aumenta la cantidad de páginas; se evita un artículo/conjunción colgante en un giro de página cuando no cuesta ninguna fila adicional.

Capacidad binaria: 2048 bits de carga por fila, 6144 por página de tres filas, tres terminadores independientes (3 x 257 bytes de reserva). La expansión máxima conservadora de una variable A0..A9 se computa antes de aprobar una fila; las anchuras reales FontB y la reserva del icono de avance son controles independientes, no cuotas de caracteres. Cada texto continuo se conserva byte por byte al ignorar los saltos. No se cambian diálogos, signos ni glifos aprobados de P32BK.

| Métrica | P32BK | P32BL |
|---|---:|---:|
| Páginas | 23071 | 21626 |
| Filas | 33457 | 31841 |
| Evento del reclutador: páginas | 11 | 7 |
| Evento del reclutador: filas | 25 | 19 |

1445 páginas y 1616 filas eliminadas, 2648 tramos modificados. Repetición del algoritmo al destino: cero cambios adicionales elegibles. 31494 filas medibles, cero desbordamientos; 347 no medibles conservadas. Máxima carga observada: 1216 bits por fila, 3344 bits por página, no confundir con la capacidad de los búferes.

## UI-COL-02: columna de unidades alineada por la derecha

Las 11 llamadas de valor en las dos páginas comparten ancla panel+330, con margen de 8 px hasta el borde del cuadro de 338 px. Cada cadena se formatea antes de medirla mediante la rutina MIPS FontB original; la posición inicial se calcula restando su avance al ancla. Se mantiene la dirección de retorno al llamador original y los argumentos del renderer. El último píxel de tinta es panel+328 para cada dígito, incluidos 0 y 1 de anchuras distintas. Los valores crecen hacia la izquierda. El porcentaje se indica solamente en «Objetos obtenidos (%)», sin carácter después de la última cifra. Se preserva el prefijo «Piso» a la izquierda y el formato de tiempo con minutos/segundos en dos dígitos.

1512 valores sintéticos, incluidas todas las unidades, 0..999, 4..10 dígitos, límites enteros de 32 bits, tiempo y piso. Distancia mínima conservadora entre etiqueta y valor: 17 px. Se valida el avance con las instrucciones reales de dibujo/kerning y el último píxel mediante las métricas del atlas FontB; no es una captura PPSSPP.

## Reproducción y validación

```sh
g++ -O2 -std=c++17 ../P32BJ/nis_lzs_pack.cpp -o nis_lzs_pack
python3 build_bl.py JP.iso P32BK.xdelta ./nis_lzs_pack out
python3 verify_bl.py JP.iso P32BK.xdelta out/LaPucelle_P32BL_JP_ES_Experimental.xdelta out/QA_P32BL.json
```

Los 15 084 eventos, 145 opciones y recursos no TALK se conservan. El contenedor START tiene 8 bytes adicionales de relleno final para la alineación de 16 bytes; ningún opcode real se altera fuera de los saltos de página. Se comparan los 731 088 896 bytes de destino fuera de los intervalos autorizados, y se verifica SHA-256 del destino completo. 25 ventanas VCDIFF modificadas. El informe incluye las pruebas MIPS y estadísticas por recurso; la auditoría CSV registra el evento, tramo, páginas/filas y hash de su material textual. El parche fue guardado en archivos privados del proyecto.

**Pendiente:** validación visual en PPSSPP Android con partida normal; no se afirma que se hayan probado todos los casos de juego real. P32BL no aborda las abreviaturas pendientes de P32BK.
