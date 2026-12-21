# P32AS — correctiva experimental JP→ES

Base acumulativa exacta P32AR. Solamente ISO japonesa ULJS-00244; no DLC. El xdelta directo se aplica a la ISO japonesa original sin aplicar versiones intermedias. Los SHA-256 constan en QA.json.

## Cambios y pruebas
- TALK: reflujo por ancho nativo y hasta 3 líneas; solo unir páginas consecutivas de una misma entrada con control 02 aislado y continuidad de frase. Los restantes controles conservan su secuencia exacta. Dos correcciones editoriales puntuales (Cállate y murmura entre paréntesis).
- Distinguir Santa de la Luz (título) de Santa Doncella (institución), no fusionar entidades distintas. Reformular introducción.
- FontB: 7 mayúsculas acentuadas con cuerpo de 12 píxeles y acentos encima; ajuste vertical para 14px y kerning desde cajas de tinta, tomando o+p como referencia.
- EBOOT: nombres/valores de configuración en x=258/412; 15 variantes; separador no visible y valores de recompensa alineados al borde x=350; restaurar buffer. Nada/Quitar conservan las iniciales mediante paréntesis de dos bytes. Ampliar los rótulos y cuadro de orden, Purificar, Finalizar turno.
- Atlas SYS1 embebido: rótulos de estadísticas y otros indicadores. Edición raster indexada nativa, no IA; paleta intacta. Centrar objetivos en sus regiones, ajustar otros rótulos de SYS2/SYS6 y grupo 9207 ANM.
- 23 miembros ISO reread; 3 modificados, 20 idénticos. Decodificación independiente del parche JP→AS con hash exacto.
- audit_as.py: modelo MIPS de llamadas de dibujo/medición, no emulación completa; auditoría de ancho y búsqueda específica de idiomas, no prueba de traducción exhaustiva.

## Reproducir
Usar Python 3, las dependencias de fases anteriores, y el compilador del empaquetador NIS.
```sh
python build_as.py P32AR.iso P32AS.iso /ruta/packer /ruta/scratch QA_completo.json
python audit_as.py P32AS.iso auditoria.json
python emit_as.py JP_original.iso P32AR.xdelta P32AR.iso P32AS.iso QA_completo.json P32AS.xdelta /ruta/temporal.iso
```

## Límites
Estado experimental, sin autorización para versión final. PPSSPP no llegó a arrancar en este entorno (servidor visual/audio). No hay evidencia de captura en ejecución. Las 35 filas de variables dependen de los límites de sus slots nativos. La búsqueda de inglés es una lista específica, no un clasificador exhaustivo, y 7 cadenas no se decodificaron. No se han verificado todos los caminos de render, imágenes, escenarios, ni todos los textos de todos los recursos. Las abreviaturas estadísticas se eligieron según sus slots originales. No se distribuyen ISO ni recursos extraídos del juego en GitHub.
