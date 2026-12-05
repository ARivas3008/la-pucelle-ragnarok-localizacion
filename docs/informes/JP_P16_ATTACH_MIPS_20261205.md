# P16 — ampliación acumulativa de attach.dat
Base P15 d5edf0b1c600f690c436b88b4923086b8151ee3e, reproducida localmente con los seis hashes y el hash ISO exactos. Main y maestro editorial intactos.
## Ingeniería inversa
Se autenticó JP PSN y se obtuvo el ejecutable ELF mediante la función de volcado de EBOOT descifrado de PPSSPP 1.20.4. SHA256 ELF fuente b9c20a10e75af33ad435b552772d0526829b5fb5f55d6d5537d91a4e2dc09066. No se incorporó EBOOT inglés. La comparación de tablas JP/EN mostró idénticas longitudes; attach usa 3200 registros de 46 bytes (3 identificadores, 43 bytes de campo incluyendo NUL), cabecera 8. Referencias directas al puntero 0x08ac3b58: 0x0882225c, 0x088515a8 y 0x088520e4; inicialización 0x0889b358. Tres zonas de código se adaptaron con ancla exacta: 0x088222a0 (incremento 46→128), 0x08851590 y 0x088520d0 (cálculo índice*128). Reversión exacta del ELF comprobada. No se certifica exhaustividad de referencias indirectas.
## Compilación
650 pendientes de attach por paquete, 3250 físicos nuevos, preservando los otros 2550 registros por paquete y los tres identificadores de los 3200. Longitud máxima del texto codificado 69 bytes; no se abrevió. Tabla de 147216→409616 bytes. Nueva capacidad 125 bytes incluyendo NUL. Relectura de contenedores y de los 23 archivos ISO (solo START y EBOOT cambiados respecto de P15).
ISO 611051520 bytes SHA256 eccd57c6dafa3224eccfbdc10c8c7a8a40597c21eb731f0c5bd98461be1a96c9.
EBOOT destino d37c013799dd75d5054ef227819f42528b65de9dfd83f5c0028e6dfa0170a03b.
START_JP.LZS 561fb83eb9f9d20449308ea7f003bc06e469dc8175863476d73c769003d5af5f
DL_JP_00.EDAT 7a02e9b18eebafd4eb5199bada07eaecee349cd6082a096541af106696417453
DL_JP_01.EDAT a07725658dff24c68ac3c5adbc6e7f7c2b442d09b7c042c0918cc9c46437260d
DL_JP_02.EDAT c5ea04710bb88f9fe41cb5d48759ba5d8ffeed38ceb83e9028192bd831cdbf8a
DL_JP_03.EDAT 9f2a64181f747eaa9623d17b6426afdafc891970d23ae9ae46f2ea98d6053452
SCRIPTPACK.DAT bb5b0cbb5984b23e7c70add86a282d6b0f0f886d8cba4eb51eb8c6f9bb05c960 (idéntico P15).
## QA en ejecución
PPSSPP arrancó la candidata en tres pruebas breves. Puntero 0x093dec38, contador 3200. SHA256 de los 409600 bytes de registros residentes en RAM 349a93749cb812df8e0cf900ac7008f3dac29a5712d10145fcd8c2c0a9842cbf, coincide exactamente con los registros del contenedor reconstruido. Cero mensajes Bad memory access en el log de la prueba breve. La captura de pantalla resultó negra; no se certifica visualización ni progreso hasta escenas attach, ni carga de DLC, ni resolución de P12.
## Cobertura y pendientes
TALK 47573/47872; tablas 25594/26665; SCRIPT 508/548. Total 73675/75085 (98,12 % del inventario histórico físico). Quedan 1410: TALK 299, SCRIPT 40, tablas 1071 (magic 646, name 160, skill 115, kis 55, ritem 50, com 25, mapinfo 20). Además 468 cadenas JP de DLC fuera de ese inventario, menús EBOOT y gráficos aparte. No se declara 100 % ni aprobación editorial general.
Paquete local LaPucelle_P16_Integracion_Acumulativa_QA.zip SHA256 4b53cab5d02d9000b92d3b1e9d2e88641a949993d2ddf79f7f0a2d6116139b20. Constructor, planes y QA; no contiene ISO, ELF ni EDAT completos. ZIP no publicado en GitHub; sin CI. No publicar candidata jugable.