# Tercera pasada transversal: criterios 2–10 — 2026-12-04

## Alcance y resultado
Se leyeron y cruzaron las entradas y revisiones vigentes de los 15 corpus (15.016 grupos, incluido 1630, exclusión técnica) y 509 centrales. Se conservan los cambios de la segunda pasada. Esta es una pasada dirigida por riesgos, no una lectura literaria individual completa de las 15.524 traducciones ni una comparación binaria JP/ES de cada registro.

46 grupos diferentes modificados: 22 de skill.dat, 8 variantes de la denominación de la iglesia, 13 correcciones de diálogo/signos en corpus, 3 centrales. 55 parejas de habilidades acumuladas entre las 33 de magic.dat de la pasada anterior y las 22 nuevas de skill.dat. No se modificaron entradas, maestros, glosario, estados, ISO, EBOOT ni DLC.

| Criterio | Evidencia de esta pasada |
|---|---|
| 2. Sentido | 2559 restituye incertidumbre japonesa; 14588 distingue evitar estados alterados de recuperarse de ellos; 2053 elimina alternancia impuesta que no figura en el original de esa línea. |
| 3. Omisiones y añadidos | 2356 recupera 少なくとも, 8355 もれなく, 8396 おじさん, 11751 at all, 2044 一度; skill.dat recupera momentos de activación y condiciones. |
| 4. Negaciones y contradicciones | Cribado de 191 candidatos de corpus y 14 centrales: 205 coincidencias de patrones JP/EN sin negación literal ES (regex nueva; no comparable directamente con 76 de pasada anterior). Muchas son preguntas retóricas, obligaciones o perífrasis válidas y falsos positivos por coincidencias léxicas. Se revisaron los resultados, se corrigieron 2559, 6465 y 2016; 3522–3523 preserva negación distribuida. No se descartan errores en textos fuera de los patrones. |
| 5. Género y concordancia | Se recorrieron los 15 corpus con filtro de discordancia artículo/adjetivo de lista cerrada y de tratamientos 姉/兄 frente a hermano/hermana; cero alertas bajo esos patrones. Revisión contextual de 8396 (autodenominación masculina). No es un análisis de todos los hablantes. |
| 6. Voz | 8396 conserva voz del hombre mayor; 2016 conserva risa y registro; 11751 y 12166 conservan intensidad e insistencia. Se conservan titubeos 5028, 7149 y 7640, muletilla eri en 4238. |
| 7. Naturalidad | 4238, 6465, 8355, 12166 y 2053 reformulados con contexto; se mantienen equivalencias afirmativas idiomáticas que preservan negaciones japonesas. |
| 8. Continuidad | Cotejo contextual de 2434–2435, 3522–3523, 8354–8356, 8383/8396–8398, 8679–8680, 8774–8775, 10973–10976, 11777–11781, 12164–12168 y otros. Se preserva incertidumbre de segmentación 11779–11780 y no se inventa su cierre. |
| 9. Habilidades y objetos | Cribado de 2556 registros magic/skill/kis/ritem/item/com en corpus 01,02,13,14,15; 833 conjuntos con diferencias por offset antes de los cambios (no errores demostrados). Se cotejó secuencia skill.dat 24–5027, 22 parejas de DLC_00 e ISO_START; coinciden offset, familias y función. Se adopta la nomenclatura japonesa revisada, sin otras apariciones de los siete nombres alternativos en los 15 corpus. Restan registros de kis, ritem, com, magic y skill fuera de este tramo y la comprobación de referencias y capacidad. |
| 10. Ortografía y puntuación | Cribado de 36 alertas por signos desparejados en corpus y 2 centrales. Correcciones 5028, 7149, 7640, 8679 (cierra 8680), 9372 y 12166. Se dejan fragmentos o signos aislados legítimos y dudas de segmentación sin modificación automática. |

## IDs modificados
- 03: 2356, 2559, 3796, 3801.
- 04: 3887, 4044, 4050, 4052, 4084, 4187, 4238.
- 05: 5028.
- 06: 6465.
- 07: 7149, 7640.
- 08: 8355, 8396, 8679.
- 09: 9372.
- 11: 11751.
- 12: 12166.
- 14: 14535, 14541, 14544, 14550, 14553, 14556, 14563, 14570, 14572, 14578, 14579, 14581, 14586, 14588, 14590, 14592, 14594, 14596, 14598, 14600, 14602, 14604.
- Central: 2016, 2044, 2053.

## Decisiones terminológicas y QA
Se unificaron ocho variantes Iglesia de la Divina Madre en Iglesia de la Madre Divina, forma mayoritaria con 38 apariciones previas, tras cotejar 聖母神教会/Church of the Divine Mother. No se unificó ciegamente Príncipe de las Tinieblas y Príncipe Oscuro: son variantes a contrastar por título de capítulo, interfaz y narración. Se aplicó glosario a しつけ y ご機嫌度. Se conservó el prefijo '(' en 14579, que procede del registro original.

En cada edición se comprobó número de filas, IDs, orden, campos y patrón explícito de marcadores de scripts/util.py contra entrada y traducción anterior. Las filas no editadas se conservaron byte por byte en el texto del CSV. Recuento remoto previo a las ocho últimas unificaciones: 15.525 IDs únicos, 15.524 revisados, 1 requiere investigación (1630, exclusión técnica); las ocho ediciones adicionales preservan estados y estructura. No se ejecutó el validador Python global en esta pasada ni PPSSPP; no se certifica inserción, anchura ni ejecución. Los cambios están en la rama del PR 64, no se fusionan con main.

## Siguiente pasada
Continuar secuencia de skill.dat después de offset 5027, después kis.dat, ritem.dat y com.dat por identificación de registro; contrastar equivalentes japoneses en el guion y escenas completas. Revisar términos de tratamiento y género por hablante, negaciones fuera de los patrones, fragmentos de extracción y signos partidos. Mantener separada la cobertura del catálogo maestro de la calidad semántica exhaustiva y de la cobertura técnica.
