# Cuarta pasada transversal: tablas japonesas y diálogos — 2026-12-04

## Resultado
143 grupos modificados y verificados en remoto: 123 registros ISO_START armonizados con sus equivalentes japoneses DLC_00, una descripción japonesa reformulada en ambos lados (314/13118, ya incluido el lado ISO en las 123 parejas), 19 grupos de diálogo. Se conservan los cambios previos. Acumulado de parejas armonizadas en las pasadas 02–04: 178 (33+22+123).

## Tablas
| Recurso | Parejas de offset común detectadas | Diferencias antes | Armonizadas | Diferencias después |
|---|---:|---:|---:|---:|
| skill.dat | 80 | 7 | 6 | 1 |
| kis.dat | 257 | 180 | 35 | 145 |
| ritem.dat | 208 | 147 | 30 | 117 |
| com.dat | 146 | 130 | 31 | 99 |
| magic.dat | 458 | 330 | 21 | 309 |
| Total | 1149 | 794 | 123 | 671 |

Las diferencias son candidatos, no errores demostrados. Se cruzaron por recurso y offset las entradas de corpus 01,02,13,14,15; en los tramos editados se examinó además la secuencia de nombres/descripciones y el significado. No se presupone equivalencia para desplazamientos o contenido propio de DLC. El conteo no incluye parejas que no comparten offset, registros sin pareja ni los restantes DLC independientes.

- skill.dat: 14641–14646, salto +2,+5,+8,+11,+15,+20; conserva 常時 (siempre activo). Se mantiene la cifra de 14622 porque la familia inglesa indica +1 y el japonés paralelo 1834 describe el aumento genérico de eficacia sin cifra. Verificar dato mecánico antes de unificar.
- kis.dat: 35 registros ISO de 13112–13152, más 314 japonés. 肉球 son almohadillas de patas, no músculos; ピコピコハンマー es un martillo de juguete y 安眠効果 se conserva como efecto somnífero sin inventar destinatario. Se recuperan humor, ataque, magia y referencias a objetos.
- ritem.dat: 30 registros ISO en 14316–14351. 14337: ギリギリ使えない significa que por poco no sirve, no que apenas se pueda utilizar. Se preservan las descripciones negativas y gradaciones de calidad.
- com.dat: 31 registros ISO en 12958–12994. Se recuperan golosinas, ánimo, elogios insinceros, desahogo y regazo; se adopta forma de infinitivo para acciones y segunda persona para descripciones de acuerdo al tramo japonés revisado.
- magic.dat: 21 registros ISO en 13449–13474. Se recuperan los grandes daños, reducción de atributos, ataques de punto vital y milagro básico de Alouette. Se preservan prefijos 1/2/3, nombres de personajes y controles.

## Nueve criterios de diálogo
| Criterio | Evidencia |
|---|---|
| 2. Sentido | 4563: concesión, no misión cualquiera; 10964: apariencia de demonio, no transformación afirmada. |
| 3. Omisiones y añadidos | 8492 recupera かならず一度; 4776 urgencia de 急ごう; 2539 elimina exageración de extensión. |
| 4. Negaciones y contradicciones | 2520 preserva negación desafiante; 8493 advertencia; 14337 corrige contradicción inglés/japonés. |
| 5. Género y concordancia | 8496 recupera artículo femenino de Panza del Diablo. El género del fantasma (10944 frente a オバケの子供) requiere cotejo binario; no se cambia automáticamente. |
| 6. Personalidad | 2520 conserva desafío; 4776 titubeo; 10943/11569 voz juvenil y 10964 vínculo familiar. |
| 7. Naturalidad | 2520,2529,2539,4563,8493,10943. |
| 8. Continuidad | 8492–8495, 10942–10965 y paralelo 11568–11571, 4552/4608/4618/4771/4776/4785. Se conserva el predicado recuperado físicamente de 10956 de la pasada anterior. |
| 9. Habilidades/objetos | Tabla superior; 123 parejas y una descripción JP. |
| 10. Ortografía/puntuación | 10944 normaliza elipsis; 8496 corrige artículo; se conservan signos y marcadores técnicos. |

IDs de diálogo: 03: 2520,2529,2539; 04: 4552,4563,4608,4618,4771,4776,4785; 05: 5583; 06: 6165; 08: 8492,8493,8496; 10: 10943,10944,10964; 11: 11569.
Decisiones: monte Tarte se adopta según nombres de mapas 1088/1091/1092; Club de Detectives Camembert según 4042/4057 y paralelo カマンベール少年探偵団 de 11569. Se elimina Common Veil como variante inglesa en 10943. Tras la edición, no queda ninguna coincidencia de las variantes exactas monte Tart, Common Veil, Agencia de Detectives Camembert o Jóvenes Detectives Camembert en los 16 CSV de revisión.

## QA y límites
En cada edición se verificaron IDs, número y orden de filas, campos y marcadores explícitos de scripts/util.py contra fuente y traducción previa; en magic.dat se comprobaron los prefijos numéricos y en 8492 el botón △. Las filas no editadas se copiaron sin reserializarlas. Relectura remota de los 16 CSV: 15.525 IDs únicos, cero duplicados, 15.524 revisados sin traducción vacía, un caso requiere investigación (1630, exclusión técnica); 143 grupos contienen nota de pasada 04. No se ejecutó el validador Python ni PPSSPP; no se validó capacidad física, efecto mecánico o visualización. No se modifican entradas, glosario, binarios ni main; cambios acumulados en PR 64.

## Continuación
Priorizar 309 candidatos de magic.dat y los tramos restantes de kis.dat, ritem.dat, com.dat. Cotejar 14622 con el dato mecánico; revisar pares sin offset común y otros DLC. Confirmar género y secuencias de escenas contra japonés físico; continuar revisión de los nueve criterios. Las cifras reflejan el catálogo, no una certificación semántica exhaustiva.
