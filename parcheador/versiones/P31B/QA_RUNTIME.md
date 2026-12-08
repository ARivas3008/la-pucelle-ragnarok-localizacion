# P31B — integración del lote editorial P30E

Base ISO P30E íntegra, reconstruida desde P29A y P30B; SHA256 3b369763560606cf787b7c183f3cd869b779531a49d50ae2dd583c68f106ad02. P31B es una reconstrucción nueva: no se recuperó el constructor/hash de P31A previo. No se reclama identidad P31A.

- P31B ISO: 644145be514505c888ede0311af645d794ae69e59365c4a859520070a800ade1, 693428224 bytes.
- EBOOT: 9c91a32d7aa4aff1720ec74ea47fdc08344caa4c0d61072cdedb726fb694051b.
- 130 offsets cubiertos (79 JP residual y 51 revisiones), 1977 bytes de EBOOT modificados, demás miembros ISO idénticos. Todas las cadenas caben entre su inicio y el siguiente byte no nulo, conservando terminador NUL; no se mueven punteros. Se comprobaron los símbolos de botones, marcadores y presencia de glifos FontB.
- 21 textos coinciden exactamente con el maestro, 109 difieren para adaptación compacta/terminológica. El maestro editorial completo se conserva. No se afirma fidelidad perfecta de las abreviaciones ni prueba de alcanzabilidad, concatenación o ancho visual de los 130.
- Se ha mantenido P30E (hook de menú principal y atlas de P30B); no se modificó el motor de los menús interiores. La separación de 1 px en el panel interior sigue pendiente.
- PPSSPP 1.20.4 con perfil nuevo, OpenGL software, ventana 960x544, audio dummy. Arranque, pantalla inicial, acceso y retorno de Opciones, cursor A/B, animación aliada/enemiga Sí/No, animación sistema normal/rápida, movimiento normal/rápido/máximo y texto lento/normal/rápida/máxima observados en capturas. Seguir abre diálogo PSP sin partidas, en inglés; no se atribuye a la traducción EBOOT. Audio no probado. Cero coincidencias bad memory access hasta prueba de opciones.
- Capturas completas locales SHA256: título 25750f1d4eb0a9e7f695ed06b969762b55455930311eac6e65c677304e85f480; opciones fdef0de24a0e7ec1ca1ab309914d62a6ea953a1be45dadd3105750bbfe8d5a16; variantes 54b938a800b8850b4e68ac5bcd58d922fe4c9352ea4f584881ddfa00ffc8592f; máximas ac3f5fd8808c00a48afdb21cdd16a725d5ec95440776329280180f80357c888e; lenta 14cc8ed5a330e9e207be5642277b45fcc1fc1ccae7c13c33802200df5de877d2.
- Se ejecutó el algoritmo de construcción en el entorno local, con resultado exacto anterior; el CLI publicado reproduce el algoritmo y añade verificaciones. Falta ejecutar ese CLI tal cual descargado. No se publican ISO ni EBOOT. No se fusiona main.
- Pendiente: confirmar todas las variantes fuera de opciones, combate, tiendas, entrenamiento, fin de partida, DLC, y las traducciones compactadas. No se da por finalizado el betatesting integral.
