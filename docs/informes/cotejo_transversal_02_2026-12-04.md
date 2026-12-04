# Segunda pasada transversal: criterios 2–10

## Alcance y resultados
Se consultaron las fuentes y revisiones de los 15 corpus de la rama de cierre. Esta pasada no sustituye cotejo japonés íntegro, ni valida reinserción o PPSSPP. Se conservaron ID, orden, cabecera, número de filas, estados y todas las filas no editadas. Se comprobó el patrón de marcadores de util.py en cada nueva traducción y se conservaron los prefijos numéricos 1/3 de magic.dat.

| Criterio | Trabajo efectuado y límites |
|---|---|
| 2. Sentido | Correcciones contextualizadas de 12666 (disfrute explícito), 12085 (implicación) y descripciones de magia cotejadas con japonés. |
| 3. Omisiones y añadidos | Cotejo de fragmentos: 3522–3523 conserva negación adelantada; 9567–9568 recuperaciones anteriores se mantienen. Se restauran detalles de las descripciones japonesas en el bloque de habilidades. |
| 4. Negaciones | Cribado de 15015 grupos de corpus (5005+5006+5004): 76 coincidencias de negación inglesa sin marcador negativo español literal (12+50+14). Son candidatos, no errores. Se revisaron ejemplos y contexto; 5307 y 9570 se reformulan con negación explícita. 14099 es adaptación desde japonés documentada, 3523 depende de 3522. Quedan candidatos sin examen individual y negaciones japonesas pendientes de cribado específico. |
| 5. Género y concordancia | Patrones dirigidos de artículos y predicativos, sin alertas en corpus 01–10; corrección neutral de 9570–9571 sin asumir género de interlocutor. No certifica todo el catálogo. |
| 6. Personalidad y voz | 5307 (respuesta seca), 12166 (insistencia), 12666 (disfrute), 12085 (rechazo y plural) preservan intención y tratamiento. Cotejo parcial de escenas. |
| 7. Naturalidad | 318, 330, 1489, 9570–9571 y 8775: revisión contextual de calcos y expresiones. |
| 8. Continuidad | 8774–8775, 9565–9575, 11777–11781, 12083–12087, 12164–12168, 12340–12344, 12664–12668 y 3520–3526 consultados. 11779 conserva interrogación suspendida: no cerrar ni duplicar el referente sin verificar la división de intervención 11780. 9076 conserva nota de dos hablantes y resegmentación. |
| 9. Habilidades y objetos | En una búsqueda de 2865 registros de magic/skill/kis/ritem/item/char/com de corpus 01,02,13,14,15 no se encontraron duplicados de texto fuente idéntico por nombre de archivo. Un cotejo más útil por offset (añade mapinfo) detectó 1397 conjuntos candidatos base/DLC_00, de los que 860 presentan alguna diferencia de español incluyendo otros DLC del mismo offset. No son 860 errores: char.dat presenta desplazamientos y los DLC independientes pueden tener otro contenido. Se confirmaron 33 parejas en la secuencia magic.dat 977–4109 con textos y descripciones coincidentes en función; 38 filas cambiadas. Se adopta la nomenclatura japonesa previamente revisada, acortando tres títulos de bastón y conservando Señor del Bosque en lugar de Nushi; Iyashi/Cure/Blessing pasan a Milagro sanador/Milagro del amor/Gracia divina para coherencia con el original. No se validaron aún referencias a nombres en el resto de diálogos ni capacidad. |
| 10. Ortografía y puntuación | 319 Hipernudilleras sin tilde; 12342 signos dobles; 11779 permanece pendiente de decisión de segmentación. Cribado de signos sin pareja en 11–15 produjo dos casos (11779 y 12342). No es una revisión ortográfica exhaustiva. |

## Cambios (50 grupos en esta pasada)
- Corpus 05: 5307.
- Corpus 08: 8775.
- Corpus 09: 9570, 9571.
- Corpus 11: 12085.
- Corpus 12: 12166, 12342, 12666.
- Corpus 14 (correcciones independientes): 318, 319, 330.
- Corpus 15: 1489.
- Corpus 13 (6): 599, 614, 616, 618, 620, 621.
- Corpus 14 (32): 13398, 13400, 13402, 13404, 13406, 13408, 13410, 13417, 13418, 13419, 13421, 13422, 13423, 13424, 13425, 13426, 13427, 13428, 13430, 13431, 13433, 13435, 13436, 13437, 13438, 13439, 13443, 13444, 13445, 13446, 13447, 13448.

## Próxima prioridad
Completar parejas de magic.dat y contrastar menciones de habilidades en diálogo y tutorial; luego kis.dat, ritem.dat, skill.dat, com.dat y char.dat mediante identificación de registro y descripciones (no offset ciego). Continuar cribado de negación japonesa, referencias y concordancia por hablante. Validar capacidad y ejecución en la fase técnica. El cierre editorial de estados de catálogo no es una certificación semántica absoluta.
