# P32P — inventario visual y guía de edición (10-12-2026)

Extracción real de ambas ISO aportadas por el usuario. JP PSN SHA256 304b5dc4c51b06abed312c2215215a55ec20326dea4adfd960f913790fd1dfc1 (596967424 bytes); EN 1.1.2 SHA256 4360707b251a0f7776a222512926f1f58fb47bda0060b667168de8a1e122e9f5 (858937344 bytes).
ISO9660, NISPACK, START LZS y tablas ANM interpretados localmente. TXP decodificado con paleta 0, disposición lineal o swizzled de 16 bytes × 8 filas, incluidas filas finales parciales. ANM: descriptores de 12 bytes, primer banco CLUT, índices deswizzled. No se reescalaron los PNG. 63 pares/126 PNG: 10 atlas, 16 aperturas, 17 localizaciones, 14 cierres, 6 prólogo/epílogo por versión. 45 pares con SHA de bloque original idéntico, contando las cuatro texturas del grupo 9208 por separado. EN conserva japonés en localizaciones, cierres y prólogo extraídos. No implica que no haya otras superposiciones EN en ejecución.

Entrega local: P32P_Recursos_visuales_JP_EN.zip, 3305861 bytes, SHA256 0438c8dfd4bd892a9debceb8af6de8ae1b5ceccfde7216bd9cb01618f800d70f. ZIP releído sin error, 126 PNG. Incluye guía Markdown, manifiesto JSON y CSV de hashes, dimensiones y ubicaciones. Guía Word separada. No se publican PNG comerciales ni ISO.

## Estado editorial actualizado — confirmación del usuario, 2026-12-11

El usuario confirma que la edición gráfica del juego base ya fue trabajada en su totalidad (incluidos sys4, títulos de inicio y cierre, epílogo, indicadores amarillos y cartel de cueva). La única deuda de edición nueva señalada por el usuario corresponde a los gráficos exclusivos de los DLC. No volver a contabilizar recursos ya editados como tareas de rediseño. Esta confirmación editorial no certifica recuperación de todos los archivos/deltas, equivalencia terminológica, reinserción acumulativa ni pruebas visuales. Los límites e inventarios históricos de abajo se conservan como trazabilidad técnica, no como lista vigente de edición pendiente. Para sys5 se dispone del delta P32S; para sys6 del P32U JP→ES, que sustituye P32T y no incluye las abreviaturas previamente editadas por el usuario en el PNG. Próxima prioridad: inventario diferencial de recursos DLC frente al juego base, edición solo de textos gráficos exclusivos, sin IA generativa de imágenes.

## Atlas (01_atlas, nombres sin extensión)

Decisión del usuario (2026-12-10): `item.txp` y `sys2.txp` quedan excluidos de la edición gráfica pendiente. El primero ya está hecho: edición gráfica completada y aprobada en P32H. No queda ninguna tarea de traducción ni edición para este recurso. El estado técnico de integración acumulativa se registra por separado en las auditorías de compilación. El segundo conserva íntegramente las etiquetas físicas de PSP y sus iconos. Las imágenes del paquete P32P se mantienen únicamente como referencia.
| ID | Texto de destino y acción |
|---|---|
|item| **Ya hecho. Edición gráfica completada.** HP→PV, SP→PE, ATK→ATQ, DEF→DEF, INT→INT, SPD→VEL, HIT→PRE, RES→RES. Acción de traducción/edición: ninguna. Evidencia: `../P32H/delta_atributos_aprobado.json`. Imagen definitiva aportada y confirmada por el usuario: `P32G_atributos_1a1(2).png`, RGBA 128×64, SHA-256 `abb92c87b02af1a20d3507a95abf37b67261f79b59a10f4df635121c2e03db19`, coincidencia exacta con `approved_png_sha256` del delta P32H. Ocho atributos finalizados; no contabilizar como deuda gráfica. No confundir con indicadores amarillos pequeños. |
|sys2| **Sin traducción necesaria.** Conservar íntegro el recurso: SELECT, START, L/R, símbolos y botones físicos. No generar delta ni redibujar. |
|sys3| **Edición gráfica aprobada por el usuario (P32R ampliada, 2026-12-10).** TU TURNO; TURNO RIVAL; FIN DE LA PARTIDA; INICIO DE FASE; FASE SUPERADA; VICTORIA; EMPATE; DERROTA; ¡COMBATE!; turno. Diez rótulos terminados visualmente; conservar dm y dígitos originales. Delta: `../P32R/P32R_sys3_ampliado_candidato.json`. La aprobación se registra sobre la propuesta ampliada recomendada en el turno anterior; integración técnica pendiente de adaptar recortes UV y comprobar PPSSPP, no instalar todavía. No contabilizar como edición gráfica pendiente. |
|sys4| Condiciones de victoria; ¡Derrota a todos los enemigos!; ¡Atrae al monstruo gigante al monte Tarte!; ¡Derrota al jefe!; ¡Ignora a los enemigos y avanza al siguiente mapa! Propuestas JP; EN omite el último matiz. |
|sys5| BONUS+→BONO+; hit!→¡GOLPE!; propuestas. |
|sys6| Lv→Nv; HP→PV; SP→PE; Mv→MOV; Jm→SAL; Efecto de atributo; Cambiar dirección; Longitud de corriente:; casillas; Portal oscuro; Enemigo en [n] turnos; Corriente de energía oscura; Muestra algo de interés; Duda si unirse; Parece querer unirse; Parece que se unirá de todos modos; HP inferior→PV. Mantener número dinámico. Propuestas salvo términos de glosario. |
|sys7| Re-Action! se mantiene según glosario; ¡Reacción! alternativa no aprobada. |
|wmap_03| Mapa (decisión usuario), recuperar RC032 exacto. |
|title2| Conservar copyright. |
|title_mj| Conservar logotipo y subtítulo. |

## Aperturas y cierres (02_aperturas, 04_cierres)
Títulos provisionales P27G unificados P32H, no sobrescribir maestro. Las ocho variantes de referencia del usuario pendientes de reconciliación. Cierres: mismo encabezado, título y Fin; preservar ornamento. JP 4bpp lineal / EN 8bpp swizzled en aperturas; no copiar TXP entre versiones. No reconstruir fondos sin base limpia auténtica.
| Apertura | Cierre | Encabezado | Título |
|---|---|---|---|
|at01|9441|Capítulo 1|El oficio de exorcista|
|at02|9442|Capítulo 2|La promesa de antaño|
|at03|9443|Capítulo 3|Prier y Alouette|
|at04|9444|Capítulo 4|Aparece un monstruo gigante|
|at05|9445|Capítulo 5|¡Oh, cabello!|
|at06|9446|Capítulo 6|La partida|
|at07|9447|Capítulo 7|Danza en el cielo|
|at08|9448|Capítulo 8|Rumbo a la tierra legendaria|
|at09|9449|Capítulo 9|Los recuerdos de Fátima|
|at10|9450|Capítulo 10|El Príncipe de las Tinieblas|
|at11|9451|Capítulo 11|La Santa de la Luz|
|at12|No localizado|Capítulo final|Y así, hacia la leyenda|
|at15|9455|Capítulo 1|El nacimiento del Rey Demonio|
|at16|9456|Capítulo 2|Fragmentos del corazón|
|at17|9457|Capítulo 3|Lo que surge de la desesperación|
|at18|No localizado|Capítulo 4|La Santa Madre de las Tinieblas|

## Localizaciones (03_localizaciones)
Mantener diseños P32N/P32O, fuente 26 px uniforme, placa proporcional; 19 apariciones. Siete nombres respaldados por mapinfo.dat; diez provisionales.
| ID | Texto | Línea canónica |
|---|---|---|
|9401|Casa de Angélique|Pendiente|
|9402|Ciudad deshabitada|Pendiente|
|9404|Las tinieblas del corazón de Éclair|Pendiente|
|9408|Habitación de Hermes|Pendiente|
|9411|Aldea Cuscús|63432–63433|
|9412|Monte Champignon|Pendiente|
|9413|Castillo de Cresson|Pendiente|
|9415|Patio del castillo de Cresson|Pendiente|
|9419|Colina Chou-Fleur|63434–63435|
|9420|Monte Tarte|63393, 63396–63398|
|9422|Bosque Meunière|Pendiente|
|9423|Estómago del Diablo|63382|
|9424|Cueva de las Ruinas|63426|
|9425|Biblioteca Real|Pendiente|
|9426|Puerto Mayonesa|63405, 63438|
|9432|Fortaleza subterránea de Montblanc|Pendiente|
|9433|Halo Angelical|63440|

## Prólogo y epílogo (05_prologo_y_epilogo)
9208_01 y 9208_02: recuperar texto y mapeo main/shadow exactos de ../../recuperacion_apertura_p06/canon.json (ROM-038 aprobado). Variante P07 no aprobada, no sustituir silenciosamente. 9208_03 y 9208_04: sombras/desenfoques de las mismas líneas; conservar banda inferior de 04. 9462_01: NIPPON ICHI SOFTWARE / Presenta. 9464_01: propuesta JP «Esta es la historia de una joven a quien, con el tiempo, llamarían “Santa Madre”. La historia se transmitirá de generación en generación y se convertirá en leyenda. Fin.» Cotejar maestro. Grupo 9464 repetido 9 veces.

## Límites
Los seis indicadores amarillos ATK/DEF/HIT/INT/SPD/RES del panel aún no están localizados nativamente; sus equivalentes propuestos ATQ/DEF/PRE/INT/VEL/RES no son los iconos dorados de item.txp. Cartel de cueva no localizado. Créditos largos, variantes DLC y otros carteles fuera del paquete. No se modificó ISO ni se ejecutó PPSSPP en esta tanda. No se certifica integración acumulativa ni cobertura exhaustiva. Fuentes: P32H/PENDIENTES_EDICION_GRAFICA.md, TITULOS_UNIFICADOS_BORDE_FINO.md, delta_atributos_aprobado.json, RECUPERACION_MAPA_Y_BORDE_CAPITULOS.md; P32N/QA.md; P32O/QA_RUNTIME.md; recuperación de apertura P06/P07; glosario/terminos_investigados.csv.
