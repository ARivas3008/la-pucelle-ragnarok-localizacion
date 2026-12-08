# P31D — mapa real de referencias de Opciones y plan de reubicación

Partida: P31C (517ab3ef). La ISO JP PSN original se extrajo íntegra y coincidió con SHA-256 304b5dc4c51b06abed312c2215215a55ec20326dea4adfd960f913790fd1dfc1. Arrancó en PPSSPP 1.20.4 (Xvfb 960x544, GLES software, audio dummy). Se observó la introducción japonesa y se leyó RAM por depurador WebSocket local. No se publicó la captura de RAM ni archivos comerciales.

## Evidencia
- Lectura de 896020 bytes desde 0x08804000; SHA-256 889ca2dfb77e23ecf75dabeb649d18e0a02be565c1687b322ef7f8e4285b0613.
- 329 coincidencias alineadas JAL 0x0e209806 al renderizador 0x08826018; no equivalen a 329 llamadas ejecutadas. Las tres RA conocidas de P30E aparecen.
- 97 de 130 offsets con pares LUI+ADDIU/ORI candidatos; 61 con carga candidata a t0 y JAL cercano (64 referencias).
- Los 18 textos japoneses de Opciones coinciden con sus offsets; 18 pares LUI t0 / ADDIU t0 decodificados a su dirección real. Cada uno tiene JAL a +28 bytes de LUI, x=318 y y especificado. La RA 0x08898bd8 cae dentro del rango pero no pertenece a la lista de 18; no autorizar mediante rango sin exclusión.
- Pruebas ejecutadas en Python: 18 pares reales y 5 límites de low signado. La función pair/decode_pair del plan usa esa misma lógica.
- Atlas FontB original: U+2015, CP932 815c, GID 78, tinta de 14 px; alternativa candidata a la raya U+2014. No se aplicó sustitución.

## Herramienta
MAPA_OPCIONES.json: 18 firmas y textos editoriales. plan_opciones.py genera un plan de 36 escrituras de punteros y un bloque de cadenas NUL, no aplica cambios. Exige hashes P31B, firmas exactas, texto previo, glifos, reserva explícita, mapeada y a cero. Cero no significa libre: el coordinador debe autorizar la reserva mediante análisis de uso y referencias. El resto de referencias conserva el texto previo.

El avance de un píxel debe restringirse por las 18 RA exactas, conservar las tres del menú inicial y el fallback P30E. Se mantiene pendiente implementar y comprobar el hook. El origen x=318 deja como máximo 162 px antes del borde de 480; restaurar texto sin medir puede desbordar. No confundir espacio visual con capacidad de bytes.

## Bloqueo
El ZIP privado original P29A, imprescindible según su README, no está disponible en esta sesión ni se recuperó mediante búsqueda de archivos. No se pudo reconstruir P31B, ejecutar el nuevo plan sobre ella ni hacer betatesting de Opciones traducidas, combate, tiendas o DLC. No se declara una nueva candidata jugable. El script publicado no fue ejecutado como CLI; se verificó por separado su aritmética MIPS. No fusionar main.
