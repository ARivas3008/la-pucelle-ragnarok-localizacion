# Cierre editorial de name.dat — 2026-12-04

## Alcance
58 grupos del corpus 02: 27 del DLC japonés y 31 de la ISO de trabajo en inglés. Los 58 se cotejaron con el contenido original por offset; 57 corresponden a índices dentro del contador utilizado por la rutina analizada y uno (14308, offset 4796, índice 299) queda fuera. Se revisa el texto almacenado de este último sin activar registros ni modificar el contador.

## Evidencia reproducible
- ISO de trabajo: START_JP.LZS, DAT descomprimido, miembro name.dat de 4928 bytes, intervalo [0x9E33D0, 0x9E4710); SHA-256 6af6d7de4b001fc7bafce586f88ba0c971b9d0c39388e4ff6b10b227b1e8b27c.
- ISO japonesa PSN: mismo miembro, intervalo [0x87E7D0, 0x87FB10); SHA-256 6eefbcbfa30ca1042244f94cdff7bb570e870e14f18be84cfce47d2030b07b5a.
- Los cuatro DLC aportados (DL_JP_00.EDAT a DL_JP_03.EDAT) se extrajeron de NISPACK y se descomprimieron. Sus cuatro name.dat son byte a byte idénticos al de la ISO japonesa.
- Ambos name.dat tienen cabecera (293,293); registros de 16 bytes, texto a offset 12+16*i, reserva de 12 bytes incluyendo terminador NUL, indicador de posición a offset de texto menos uno.
- EBOOT.BIN de la ISO de trabajo, ELF MIPS, SHA-256 2b9a1a9864f3b236e83a2848f839023e92dcb7a5272bcb430cef527eafb563f6. La cadena name.dat se referencia en 0x088AAEC0; puntero global inicializado en 0x088AAECC, contador y puntero de registros en 0x0889B160–0x0889B180. La rutina 0x0882EB90–0x0882ED88 obtiene el índice aleatorio, multiplica por 16, lee el byte de posición en 0x0882ECE0 y, para valor 3, elige entre 1 y 2. Valor 1: strcpy(nombre base), strcat(fragmento), 0x0882ED14–0x0882ED28; valor 2: orden inverso, 0x0882ED34–0x0882ED44. La función strlen está en 0x0880D3D8 y el límite estricto <17 bytes en 0x0882ED54. No añade espacios. La rutina también evita índices usados.
- Se verificó el texto original de cada uno de los 58 registros (normalización NFKC únicamente para comparar caracteres de ancho completo del corpus), el indicador y el offset. Se priorizó el japonés original frente a las adaptaciones inglesas divergentes, conservando el tono nominal humorístico y usando expresiones compactas pospuestas o antepuestas. La transliteración Sukopiru conserva una voz japonesa opaca, sin atribuirle un significado inventado.

## Verificaciones realizadas
1. 58/58 propuestas no vacías y dentro de 11 bytes útiles según las reglas vigentes de encode_script_text (incluye signos y glifos españoles de dos bytes).
2. Simulación independiente de la concatenación y del límite de longitud: 16 nombres base no vacíos extraídos de la tabla EBOOT en 0x088BF3B0; ambas orientaciones para el registro con indicador 3. 906/944 combinaciones modeladas cumplen el límite de 16 bytes, incluyendo el caso almacenado inactivo; 38 se descartan según la regla de longitud original. Para los 57 activos: 890/928 aceptadas. Cada fragmento tiene al menos una combinación válida. No es una prueba de ejecución del juego ni un recorrido exhaustivo del RNG.
3. CSV de revisión: 1058 filas, los 58 IDs pendientes coinciden con el alcance; todos se pasan a revisado, preservando cabeceras, orden, controles explícitos y las 1000 revisiones anteriores. Los espacios iniciales/finales son parte del texto y deben mantenerse (no aplicar strip a la cadena destinada a name.dat).
4. Se mantuvieron las fuentes maestras, metadatos de registros y conteo. Las propuestas pueden requerir comprobación posterior de glifos, anchura visual, coherencia con nombres base de otras traducciones y del flujo de inserción del parcheador. No se han alterado ISO, DLC o EBOOT originales, ni se ha realizado una prueba en PPSSPP.

## Resultado
Cierre de los 58 pendientes editoriales del inventario maestro; la exclusión técnica del grupo 1630 continúa documentada por separado. El alcance de traducción de este cierre es el catálogo inventariado, no una certificación de que no haya textos adicionales fuera de él. Las decisiones y referencias por grupo quedan en corpus/02/revision.csv. Se mantienen los estados de QA técnico y beta separados.
