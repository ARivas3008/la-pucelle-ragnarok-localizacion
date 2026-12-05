# P17C — integración acumulativa experimental
Base P16 exacta, commit 5fbf954d9e93bbdfdec45637501c3ec058251665. Main y maestro editorial sin modificaciones.
## Ejecución
P17A: 501 descripciones magic.dat (472 activas por cabecera y 29 fuera del contador). Stride 116→256, descripción +116, conserva los 116 bytes previos. Cinco zonas MIPS: 0889b724, 0889b748, 0884f94c, 0888ec24, 0888efe8. ISO SHA256 244ca8ba5c1b0f19ca5b37f625127a15f5e10a863216899b997d7aabb57ab9f1.
P17B: 87 nombres magic (+220), 25 textos com (92→256, nombre +92, descripción +128), 130 fragmentos name (16→32; límite final 16 bytes mantenido, reserva local ampliada). 28 zonas MIPS comprobadas contra base. ISO 8865aa42d922f15c276dcafa4a01783d8e0c84d4a6fc1b48938904d55ac3046d.
P17C: 110 nombres skill (94→128, texto +94, conserva los 94 bytes anteriores). 80 palabras MIPS ancladas; cinco entradas con offset no coincidente con campo del lector excluidas. Todos los constructores ejecutados con código 0, reversión exacta del ELF, comprobación de recursos ajenos y relectura de ISO y DLC.
## Destinos P17C
ISO 626501632 bytes SHA256 90556c0c86bb56085d910e8daeb972675eed13b4da67bed5d3cc9043d6779e40
ELF 62e947a2ebaa3c3e832570612dba9762c660090c57e49c122610c6a6d8cbb4be
START_JP.LZS b945e73ddf58103f3c329e7eb05e77b9b3fed6bbe1a55eb4ba0099a3397fb921
DL_JP_00.EDAT 68d581221474eb481cd583c7b87ae934b214db5b6dfe3798fa2ea34aaeab3aac
DL_JP_01.EDAT 5900505884f4b517d1a476213e783a648a1f396565b4557f985a9e6ffffd61ff
DL_JP_02.EDAT 073c993e18dd58cab69871cfb6cce6a2c4aee1e4a2cce1fd447173921691791e
DL_JP_03.EDAT 51a6d2b8514e68d1b22d2a18e6b589c25d2cd861bedda0fc3f6565fe4150a06e
SCRIPTPACK.DAT bb5b0cbb5984b23e7c70add86a282d6b0f0f886d8cba4eb51eb8c6f9bb05c960
## Runtime
PPSSPP 1.20.4 registró Booted. Los cinco hashes RAM coinciden con las tablas base reconstruidas: attach 3200, magic 297, name 293, com 77 y skill 78 registros. Cero mensajes Bad memory access durante prueba breve. Captura negra y errores de guardado de configuración: no certifican visualización, estabilidad, diálogos ni carga de DLC. No se publica candidata jugable.
## Pendientes
74 528/75 085 inserciones físicas históricas (99,26%); TALK 47573/47872, tablas 26447/26665, SCRIPT 508/548. Restan 557: TALK 299, SCRIPT 40, magic 58, kis 55, ritem 50, name 30, mapinfo 20, skill 5. Magic: 54 fuentes enmascaradas y cuatro fuentes distintas; no sustituir por traducción ajena. Kis/ritem: búferes derivados con capacidad fija; name: límite final; skill: ancla no corresponde al campo; los diálogos y script requieren comprobar control/espacio. Además 468 cadenas DLC externas al inventario, EBOOT y gráficos no contabilizados. No se declara cierre 100%.
Paquete local LaPucelle_P17C_Integracion_Acumulativa_QA.zip SHA256 c6b9324e930810b8a92c4699a804083d927e960f500ea11fb47896deb7628c23. Incluye base P16, constructores, auditorías y logs; no incluye ISO, ELF o EDAT comerciales completos. ZIP no subido a GitHub; sin CI.