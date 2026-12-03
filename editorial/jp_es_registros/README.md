# JP→ES contextual y registros — lote 001 (2026-12-02)

Objetivo: traducción directa de japonés autenticado en corpus, con edición literaria incisiva y natural, fidelidad semántica, voz y continuidad. No se modifica main, corpus previos, BETA04-C, ISO ni DLC. La fuente histórica v1.1.2 contiene japonés e inglés; el nombre talk*_jp.dat no demuestra que el contenido sea japonés. No reconstruir japonés por retrotraducción del inglés. Falta cotejar una ISO japonesa íntegra y extraer el game script completo en orden narrativo (incluidas ramas, escenas opcionales y cuatro DLC). Este lote está ordenado por recurso y offset; no equivale al orden narrativo confirmado.

## Lecturas y criterio
- Emilio Crespo Güemes, Ilíada, Gredos: análisis histórico de la traducción en https://phte.upf.edu/dhte/griego-clasico/homero/ . Preservar fórmulas y forma cuando sean pertinentes.
- Horacio, Sátiras, epístolas, arte poética, traducción de José Luis Moralejo, Gredos: reseña crítica https://bmcr.brynmawr.edu/2010/2010.10.26/ . Separar notas críticas de texto de lectura y justificar interpretaciones.
- Amparo Hurtado Albir, Traducción y traductología: https://www.catedra.com/libro/linguistica/traduccion-y-traductologia-amparo-hurtado-albir-9788437627588/ . Perspectiva comunicativa y textual (ficha consultada).
- Laura Gómez Pérez, En busca de la voz del personaje (2025): https://dialnet.unirioja.es/servlet/articulo?codigo=9955040 . Yakuwarigo como caracterización convencional y cultural, no habla real universal.
- Keigo: https://portalrecerca.uab.cat/es/studentTheses/el-keigo-y-la-formalidad-japonesa-en-la-traducci%C3%B3n-al-castellano/ (ficha consultada).
- Onomatopeyas y mímesis: https://produccioncientifica.ugr.es/documentos/5ebf1e4b2999524bdf79acd7 (resumen consultado).
No se afirma lectura íntegra de todos los libros. Los criterios son una síntesis editorial propia.

## Protocolo de registros
1. Identificar situación, interlocutores, acto comunicativo, jerarquía y emoción. Si no hay evidencia de hablante, no asignar nombre.
2. Distinguir japonés moderno ordinario, formalidad (desu/masu), honoríficos, habla coloquial, yakuwarigo arcaizante y auténtico lenguaje clásico; no confundir edad con solemnidad. No introducir voseo o vosotros por defecto.
3. Preservar diferencias: Prier desafiante, invocaciones religiosas sentenciosas, anciano con ja/nou y humor pícaro, Prinny con ssu (muletilla «tío» ya establecida en revisión anterior), respeto a Etna. Las atribuciones se restringen a escenas comprobadas.
4. Analizar elipsis, énfasis, partículas, honoríficos, repeticiones, metáforas y chistes; conservar lo implícito si no es seguro. Usar tres puntos suspensivos tipográficos en edición literaria; la adaptación técnica deberá convertirlos según codec sin cambiar sentido. No añadir adornos ni vulgaridad.
5. Conservar glosario histórico y nombres. Las decisiones regionales se someten a revisión global. Marcar términos o atribuciones inciertas.
6. Separar traducción literaria de resegmentación binaria. Preservar identificadores, offsets, hashes y controles; comprobar luego CP932 extendido, límites de cuadros, eventos y PPSSPP. No insertar este lote automáticamente.

## Resultado lote 001
86 grupos distintos, todos etiquetados japonés en entrada.csv y sección 06_dialogos: ISO 25, DLC_00 25, DLC_01 12, DLC_02 12, DLC_03 12. Se incluye japonés, revisión previa, nueva propuesta, registro, nota y referencias de unidades. Comparación simple de controles por patrón pasó para las 86 filas; no sustituye QA físico ni evaluación bilingüe independiente. No se reclama traducción integral ni porcentaje del game script japonés auténtico. Estado propuesta_editorial_no_insertar. Se mantiene la numeración del catálogo histórico; no es una nueva extracción del juego.

## Lote 002
99 grupos nuevos cotejados contra entrada y revisión histórica de corpus 03/04: ISO 34; DLC_00 21; DLC_01 15; DLC_02 15; DLC_03 14. Acumulado 185 grupos distintos (ISO 59; DLC_00 46; DLC_01 27; DLC_02 27; DLC_03 26). Se conservan tartamudeos expresivos, muletillas, contraste entre habla coloquial y respetuosa, arcaísmo de rol soberano, onomatopeyas, nombres, cifras y marcas detectadas. Se efectuó una segunda lectura y se corrigieron inferencias no justificadas. El grupo 2976, de idioma mixto/no etiquetado japonés en la entrada, queda fuera de esta selección; revisar su fuente posteriormente para no dejar un hueco en la escena. Aún no se ha cotejado el orden narrativo real ni se han ejecutado las pruebas de reinserción; no se ha modificado el parcheador. Próximos rangos: DLC_00 desde 2189, DLC_01 desde 2833, DLC_02 desde 2916, DLC_03 desde 2986 e ISO desde 3959, seleccionando grupos japoneses y revisando el contexto de los intercalados.
