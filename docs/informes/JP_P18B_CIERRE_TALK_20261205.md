# P18B — cierre TALK e integración acumulativa experimental
Base P17C reproducida exactamente (ISO SHA256 90556c0c86bb56085d910e8daeb972675eed13b4da67bed5d3cc9043d6779e40). Main y maestro editorial intactos.
## Cambios
299 registros TALK nuevos (249 diálogos ordinarios y 50 selectores largos). Se conservan identificadores, controles y secuencia de opciones. Selectores largos compactos con marcador 1B y trampoline MIPS específico, escala 0,5; requiere comprobar renderizado y elección real en PPSSPP. Reversión estructural exacta.
20 nombres mapinfo: stride 96→128, nombre ampliado en +96, 26 palabras MIPS ancladas. Cinco skill: Bloqueo circular, 0x28 previo es metadato, no paréntesis. Cuatro ataques DLC01 traducidos directamente de su fuente japonesa Prinny, no del catálogo Flonne incompatible. 54 campos de magia con ocho interrogaciones anchas conservados como enmascarados originales.
P18B recupera 21 SCRIPT mediante redistribución en filas contiguas existentes de hasta 64 bytes, sin añadir instrucciones. Reubicación de índices y reversión exacta verificadas. Ambos constructores ejecutados con código 0.
## Destinos P18B
ISO 643237888 bytes SHA256 fdd5576d310058568a8351a10d2085b66b080cdd3fb93921c3481ab77a322b40
ELF 96001d858c18be381e3c91b60be03d7c146fe4c73fa4b63072809ed09ec0fa9c
START_JP.LZS 3cf2b04476127ab5a403f7ede023abe36ec995590b3e14a7e07e32fcbfa0650e
SCRIPTPACK.DAT 3acada07959f1fe69ac66a1fa4a990154549ae6fcdc28047866855873c2c75c6
DL_JP_00.EDAT 3aed02856e2c5846719b48912bcea8cecbdf2c3e6d55a4fdfca33e4d63095ed6
DL_JP_01.EDAT d5b1296d575b463989deefab2a26ad631d2c7d2b047c7ae85539ca793a4037c0
DL_JP_02.EDAT 24a7ff92df75dea6c4eacfa67d7c5de1f60af96536e4bd397108ef9fefdc00fa
DL_JP_03.EDAT 33fe71b7e0a4866bfb96cd025b6b1bc1a67ef74fe69877eeab5d059a8c6c3b11
## Runtime
P18 ISO dd017c7cec3016b19c993d3610e4c403f61d56d1d3069fe72ec8c2acb151a808: introducción visible, cinco tablas coinciden íntegramente en RAM (attach, magic, com, name, skill), mapinfo difiere en un byte (offset 14757, 00→01, significado no certificado); trampoline coincide en memoria. P18B registra Booted y cero mensajes Bad memory access durante prueba breve, pero también errores de atlas de PPSSPP. No se certifica visualización de los selectores compactos ni estabilidad.
## Cobertura
74877/75085 (99,72%). TALK 47872/47872; tablas 26476/26665; SCRIPT 529/548. Restan 208: kis 55, ritem 50, name 30, SCRIPT 19, magic 54 enmascarados. No se cambia el denominador histórico. Además DLC fuera del inventario, menús EBOOT y gráficos. No se declara cierre integral.
Paquete local LaPucelle_P18B_Integracion_Acumulativa_QA.zip SHA256 a3bf88ed46fb157d5266c2702941644953d8a82f3ee6c7b719528f92832bba76. Incluye constructor acumulativo, planes y QA; no incluye ISO, ELF ni EDAT completos. ZIP no publicado en GitHub. Sin CI ni validación visual integral.