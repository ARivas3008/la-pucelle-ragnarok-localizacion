# Consolidación terminológica y cotejos rápidos — 2026-12-04

## 1. Norma de términos
El glosario oficial `glosario/terminos_investigados.csv` conserva su autoridad y no se modifica. Se mantienen sus grados de confianza. Esta pasada ratifica la forma editorial y sus excepciones, no certifica la longitud de interfaz.

| Área | Forma establecida | Criterio |
|---|---|---|
| Personajes | Prier, Alouette, Culotte, Croix, Éclair, Homard, Noir, Papillon, Yattanya, Padre Salade | Mantener nombres, incluyendo tilde de Éclair; Papillon es la localización establecida de マムロン. |
| Colectivo | Banda Chocolat | Mayúscula como nombre propio; minúscula de banda cuando funciona descriptivamente. Mini-Chocolat en magia 787 es una variante intencional. |
| Especie | Eringa, eri, Kinoko Jiru | eri es muletilla; no traducirla como palabra española. Kinoko Jiru conserva el nombre del objeto. |
| Topónimo | Pot-au-Feu | Con guiones. |
| Región | Mundo Oscuro | 魔界; no equivale a la puerta ni al portal purificable. |
| Acceso | Puerta al Mundo Oscuro | 魔界ゲート; se admite referencia anafórica «su puerta» en diálogo. |
| Mecánica | Portal oscuro | 不浄点 / ダークポータル; plural portales oscuros. |
| Mecánica | Corriente de energía oscura; Corriente celeste (curación) | Diferenciar corriente, portal y elemento hielo. |
| Mecánica | Purificación; Gran Milagro; Re-Action; Re-Action de purificación | Flexión verbal de purificar y plurales válidos; Re-Action se conserva de acuerdo al glosario. |
| Indicador | Índice de energía oscura; Ánimo | No sustituir por índice de demonización. |
| Desarrollo | Entrenamiento de monstruos; Retiro en la montaña; Aumento de atributo; Crecimiento de atributo; Cambio de rumbo | Distinguir aumento de crecimiento; las tres últimas denominaciones siguen sujetas a validación visual/contextual según glosario. |
| Título | Prier, Señora Demonio | 魔王プリエ; mantener rango, no convertirlo en adjetivo. |
| Objeto | Libro erótico | Hな本; no revista. |
| Lengua ficticia | Bubukkasehorizueri | Saludo eringués: «¡Hola!» según glosario; no tratar como extracción corrupta. |
| Dato no textual | ェD, grupo 1630 | Exclusión técnica probada. No traducir. |

## 2. Alcance y método
Se descargaron y cruzaron por ID las entradas y revisiones de los 15 corpus en la rama de cierre y las 509 revisiones centrales. Los tres lotes de corpus cubren 5005 + 5006 + 5004 = 15015 grupos revisados; el total con central es 15524. Se excluye 1630 del análisis de español. Se efectuaron búsquedas por variantes en 12 familias en los corpus, un cribado de 13 correspondencias fuente→destino seleccionadas, variantes seleccionadas en central, y filtros de marcadores, cadenas idénticas extensas, caracteres japoneses, repeticiones consecutivas y proporción de longitud. Se compararon números escritos con dígitos en recursos magic, skill, kis, ritem, com, tutorial, help y mapinfo. Son cribados de riesgo, no revisión semántica exhaustiva ni validación de todos los equivalentes posibles.

## 3. Resultados por punto
| Punto | Resultado |
|---|---|
| Terminología y nombres | Sin variantes conflictivas en las 12 familias examinadas en los 15 corpus. Una grafía Eclair en central (15144), corregida. |
| Sentido y referentes | 14745: japonés paralelo 1922–1924 (unidades 2011–2017) dice orientación y posición sin nombrar las unidades. Se elimina ese referente no justificado. 15144: inside my heart pasa a «en mi corazón». |
| Omisiones de términos | 2690 recupera Mundo Oscuro; 14734 recupera portales oscuros. En 3724 y 3772 Prier está en la línea precedente; en 11648 el sujeto se entiende por 11647. No duplicar nombres al resegmentar. 13999 (Dis-Baal) es excepción documentada frente a Dark World del mapa inglés. 2650 usa referencia anafórica a la puerta. |
| Cifras y porcentajes | Cinco alertas en los recursos filtrados: 743/745 (prefijo 1 y 50 años, preservados), 375/376 (10億 = mil millones), 1733 (20% frente a 20 %). Ninguna diferencia numérica demostrada. |
| Gramática, repeticiones y posibles recortes | Una repetición literal, 9993 Kitty Kitty, es nombre de habilidad; no eliminar. Ninguna alerta por longitud <25 % en originales de >100 caracteres. Esto no descarta omisiones parciales, errores de concordancia o traducciones literales. |
| Japonés y cadenas no traducidas | Cuatro kanji intencionales (261–264: 肉 y 中 escritos en la frente). Una coincidencia extensa inglés/español: copyright de 3298. La central 7853 conserva el separador ・. No son traducciones pendientes por sí mismas. |
| Controles | Los 15015 grupos de corpus pasan comparación literal del patrón de marcadores de util.py. Una divergencia en central 4268: ¥ en catálogo vs ￥ de fuente física, con evidencia previa de bytes 81 8F y glifo corazón. Se conserva ￥, pendiente de comprobación visual; no normalizar automáticamente. |
| Integridad de cambios | Se comprobó número de filas, IDs, orden, columnas y preservación de todas las filas no editadas en los tres CSV modificados. |

## 4. Correcciones aplicadas
| ID | Archivo | Cambio |
|---|---|---|
| 2690 | corpus/03/revision.csv | Restituye el origen de los demonios: Mundo Oscuro. |
| 14734 | corpus/12/revision.csv | «portales oscuros», no portales genéricos. |
| 14745 | corpus/12/revision.csv | Orientación y posición sin atribución no demostrada a unidades; conserva mecánica y tono tutorial. |
| 15144 | data/preexistentes/509_revision_central.csv | Éclair y «en mi corazón». |

No se cambia el estado editorial de otros grupos, los maestros, las entradas ni el glosario. No se han modificado binarios ni se han probado las correcciones dentro del juego. Los cambios se acumulan en el PR 64. Para la siguiente pasada se recomienda cotejo de sentido por escenas, negaciones, tratamientos, voces de personajes, nombres de habilidades/objetos e inventario japonés íntegro, con evidencias por grupo. No declarar calidad semántica al 100 % a partir de filtros automáticos.
