# RC041 REV6 BETA03 Compacta — registro vivo de QA
Fecha local: 2026-11-27 (Perú). PPSSPP 1.20.4, OpenGL por software, Xvfb 960×544, audio no certificado.
EXE SHA-256: `327d31fcf540f13eb9fd3244dc1f46abba27e8dbddfc11dedbc01ef572979717`.
ISO SHA-256: `7f10a641fe29cb40816d8aa4040d82b4adad3e74715dcbe62fae1e3a8059e691`.
Rama documental basada en BETA02 Compacta; no implica que el código fuente BETA03 esté publicado. No se modifican main, corpus, ISO ni DLC. Evidencias citadas por nombre local, no publicadas como binarios en GitHub.

## Incidencias abiertas
| ID | Prioridad | Hallazgo | Evidencia | Criterio de aceptación |
|---|---|---|---|---|
| B03-001 | Alta | En Objetos, «Pastilla para la tos» y «Recupera HP.» aparecen concatenados, con invasión del campo. Causa técnica no confirmada. | qa_beta03_menus/03_objetos.png | Auditar longitud, terminadores y límites de campos; nombre y descripción separados y legibles en todos los objetos, sin alterar índices. |
| B03-002 | Alta | «Desechar» desborda el botón de inventario. | 03_objetos.png | Rótulo completo dentro de su botón en todas las resoluciones; preservar UV y función. |
| B03-003 | Alta | «Habilidad» excede su recuadro en Estado. | 10_estado_prier.png | Ajustar ancho o abreviatura aprobada, sin recortes. |
| B03-004 | Media | Espaciado entre caracteres relativamente amplio, diálogos e interfaz; revisión de métricas FontB. | qa_beta03/dialogo_completo.png; 10_estado_prier.png | Proporciones legibles, sin solapes ni desbordes; probar acentos, ñ, signos y números. |
| B03-005 | Media | Abreviaturas estadísticas ATK, HIT, NEXT y mezcla HP/PV. No todas las siglas inglesas son necesariamente defectos; decidir glosario. | 10_estado_prier.png; 26_ordenar_real.png | Convención uniforme en todos los menús, tutoriales y combate; no cambiar HP/PV sin revisar glosario. |
| B03-006 | Alta | Título de guardado en inglés: Chapter 1 - On the Job Training, confirmado en SAVEDATA_TITLE del PARAM.SFO generado por el juego. | 31_guardar_cancelado.png; 42_lista_carga.png; 43_carga_confirmacion.png | Traducir títulos de todos los capítulos en origen; guardar en ranura nueva y comprobar SFO y carga. No editar solo el SFO existente. |
| B03-007 | Alta | SAVEDATA_DETAIL generado por el juego contiene Level, Clear Number, Play Time. | 42_lista_carga.png; lectura directa PARAM.SFO | Traducir etiquetas (Nivel, término de partidas completadas a validar, Tiempo de juego), preservar valores y formato. |
| B03-008 | Baja / configuración | Load, Back, Enter, Load completed, Save completed en interfaz del sistema PSP configurado en inglés. No atribuir al ROM sin comparación en idioma español. | 42_lista_carga.png; 43_carga_confirmacion.png | Repetir con idioma PSP español, distinguir cadenas del sistema y juego. |
| B03-009 | Media | Redacción del aviso Fin mejorable; pendiente transcripción exacta y revisión contextual. | 27_fin.png | Texto natural, sentido y confirmación inequívocos. |
| B03-010 | Baja / entorno | Renderizado lento por software; audio físico no validado. No es un fallo probado del juego. | Registros PPSSPP | Repetir en hardware acelerado / PSP real. |

## Pruebas dinámicas acumuladas (sin extrapolar a 137 casos)
- Arranque BETA03, menú principal, atlas «Presenta»: PASS observado.
- Inicio de partida mediante estado heredado BETA02; avanzar diálogo, omitir escena, acceder iglesia; guardar y restaurar estado BETA03: PASS observado; partida desde cero independiente pendiente.
- Iglesia → Calle Mayor → NPC junto al arco → Purificación → Ataques de purificación → regreso a Iglesia: PASS en páginas examinadas; cartel «Iglesia» confirmado. Otras ramas no certificadas.
- Menú general y opciones: accesibles; cambio de cursor comprobado.
- Objetos, Equipar, Estado, Habilidades, Ordenar: accesibles; incidencias visuales abiertas; no equivale a todas las operaciones funcionales.
- Entrenar: no disponible en progreso actual.
- Fin: vuelve al título. Guardar: ranura nueva creada y SFO leído.
- Seguir → seleccionar ranura → Load completed: PASS para lectura del guardado; retorno al patio de la iglesia confirmado visualmente (45_carga_escena.png). Guardado normal funcional; no depende de save states.
- Pendientes: todas las tiendas, combate, habilidades ejecutadas, entrenamiento, capítulos y finales, DLC en ejecución, regresión tipográfica, títulos de guardado de todos los capítulos, comparación PSP español.

## Política de cierre
Cada incidencia requiere reproducción antes/después en la misma ruta, captura, hash de build, control de datos y resultado funcional. Los nombres de evidencia son referencias a archivos locales de QA, no enlaces publicados. No declarar 100 % por un arranque o por cobertura parcial.

## Sesión siguiente — mapa mundial y Rosenqueen

PPSSPP 1.20.4, misma ISO BETA03, continuación desde partida normal cargada. Capturas locales bajo `qa_beta03_combate/` (no subidas como binarios).

| Prueba | Resultado | Evidencia |
|---|---|---|
| Iglesia → Calle Mayor → Mapa del mundo | PASS; «Mapa del mundo» y «Ciudad Pot-au-Feu» legibles | 05_calle_derecha.png, 09_mapa_sel.png |
| Seleccionar Pot-au-Feu y regresar desde mapa | PASS; nuevo sector urbano accesible | 14_retorno.png |
| Conversación NPC urbano | PASS en muestra; tildes y signos de apertura visibles | 17_npc.png, 20_npc.png |
| Entrada a tienda Rosenqueen | PASS; rótulo y bienvenida en español | 27_entrada.png, 29_interior.png, 32_menu_tienda.png |
| Menú comercial | PASS accesibilidad; Comprar/Vender visibles; Encuesta deshabilitada en progreso actual | 35_tienda_menu.png |
| Catálogo y descripción de Puño viril | PASS en muestra, con siglas pendientes | 36_catalogo.png |
| Compra real de Puño viril | PASS; 300 → 218 Pr, coste 82; objeto añadido a inventario de venta; plazas 250 → 249 | 36_catalogo.png, 39_compra_resultado.png, 42_vender.png |
| Venta real de Puño viril | PASS; 218 → 259 Pr, ingreso 41; objeto eliminado; plazas 249 → 250 | 43_vender_puno.png, 45_venta_resultado.png |

### Incidencias nuevas y ampliaciones
- **B03-011 (alta, abierta)**: confirmación de compra presenta «Com» aislado; persistente en dos capturas separadas, sin texto completo. Reproducir con Puño viril y otros artículos; revisar cadena/longitud/terminador, mostrar confirmación natural completa. Evidencias 37_compra_confirmacion.png y 38_compra_texto.png.
- **B03-012 (media, abierta)**: confirmación de venta muestra «Vende :» y ambas confirmaciones muestran «Ok». Mejorar redacción y puntuación, verificar si el espacio antes de dos puntos es parte del recurso. Evidencia 44_venta_confirmacion.png.
- **B03-013 (media, abierta)**: etiquetas «Resta» y «Rango tienda» poco naturales/ambiguas. El contador Resta varía 250→249→250 al comprar/vender; parece plazas disponibles, verificar semántica original antes de traducir. Evidencias 35_tienda_menu.png, 36_catalogo.png, 39_compra_resultado.png, 45_venta_resultado.png.
- **B03-001 ampliada**: tres ejemplares de Pastilla para la tos concatenan descripción con nombre en lista de venta, superponen precio y salen del panel; también en encabezado de detalle. Reproducido fuera del inventario general. Evidencias 42_vender.png, 45_venta_resultado.png.
- **B03-005 ampliada**: panel comercial conserva Lv, HP, ATK, DEF, HIT, MV, SP, INT, SPD, RES, además de ATQ.; revisar convención global, no asumir que todas deban sustituirse. Evidencia 36_catalogo.png.

Pendiente: Encuesta, otros NPC/establecimientos, desbloqueo de destino de combate (solo Pot-au-Feu accesible en mapa observado), combate y DLC. No se guardaron sobre la partida normal las transacciones de prueba. No se alteró el ejecutable ni la ISO.

## Fichas de corrección y evidencia visual — 2026-11-28

Los recortes PNG incluidos en `evidencias/` provienen directamente de las capturas de PPSSPP: se redujeron a escala aproximada de PSP y cuatro tonos de gris para facilitar la transferencia, sin redibujar texto. Los originales completos a color se conservan aparte en el paquete QA. Las soluciones siguientes son hipótesis de implementación, no parches aplicados.

### B03-001 — nombre y descripción concatenados
![Inventario: texto invade el panel](evidencias/B03-001-002.png)

**Reproducción:** START → Objetos, con las tres pastillas iniciales. También Calle Mayor → Rosenqueen → Vender. **Actual:** «Pastilla para la toRecupera HP.» aparece sin límite visual y se superpone al precio en venta. **Esperado:** nombre completo dentro del panel, descripción solo en su campo. **Posible solución:** inspeccionar el registro de objeto en original y traducción, medir capacidad del campo en bytes incluyendo terminador, buscar referencias desde inventario y comercio. Si el campo es fijo, restaurar el terminador y usar «Pastilla antitusiva» solo si cabe y conserva significado; si es referenciado, reubicar cadena y actualizar punteros de manera verificable. No truncar a ciegas ni usar una reducción global de fuente para ocultar concatenación. **Regresión:** listar todos los objetos en compra, venta, equipar e inventario; verificar precios, descripciones y consumibles. Originales: `qa_beta03_menus/03_objetos.png`, `qa_beta03_combate/42_vender.png`, `45_venta_resultado.png`.

### B03-002 — botón Desechar
![Botón Desechar rebasa panel](evidencias/B03-001-002.png)

**Reproducción:** START → Objetos. **Actual:** la última parte de «Desechar» rebasa el borde derecho. **Esperado:** palabra íntegra, centrada, sin colisión. **Posible solución:** medir avance real del texto, margen del icono y ancho de panel; reducir espaciado local, ampliar panel o emplear «Tirar» si el glosario lo permite. Verificar si el rótulo es texto o atlas antes de editar. **Regresión:** abrir, cancelar y confirmar descarte en una partida de prueba.

### B03-003 — Habilidad
![Rótulo fuera del recuadro](evidencias/B03-003.png)

**Reproducción:** START → Estado → Prier. **Actual:** «Habilidad» supera el marco derecho. **Esperado:** rótulo legible dentro del botón. **Posible solución:** ajuste local de avance/ancho o «Hab.» si es necesario; mantener icono y navegación. **Regresión:** todos los personajes y ventanas de habilidades. Original: `qa_beta03_menus/10_estado_prier.png`.

### B03-004 — tipografía
![ Avance de caracteres en el diálogo ](evidencias/B03-004.png)

**Reproducción:** diálogo de inicio o NPC de iglesia. **Actual:** avance entre caracteres ancho, líneas cortas incluso con espacio libre; no todos los textos se desbordan. **Posible solución:** medir FontB, ancho de glifos, tabla de avances y cálculo de salto de línea frente al original. Ajustar por clases de glifos si es viable y reprocesar saltos; preservar CP932/control, tildes, ñ y signos. **Regresión:** cajas de 1–3 líneas, texto largo, menús, números, símbolos. Evidencia completa: `qa_beta03/dialogo_completo.png`, `qa_beta03_continuacion/11_dialogo_centro_completo.png`.

### B03-005 — coherencia estadística
![ Abreviaturas inglesas de Estado ](evidencias/B03-005.png)

**Reproducción:** Estado, Ordenar y Rosenqueen. **Actual:** HP y PV coexisten; ATK, HIT, NEXT, Lv, etc., junto a traducciones como ATQ. **Posible solución:** establecer equivalencias aprobadas y compatibles con el ancho (p.ej. ATQ, DEF, NIV), auditar apariciones de cada sigla, incluida textura de estadísticas; conservar las convenciones intencionales del glosario. **Regresión:** no cambiar estadísticas, fórmulas ni identificadores internos. Originales: `qa_beta03_menus/10_estado_prier.png`, `26_ordenar_real.png`, `qa_beta03_combate/36_catalogo.png`.

### B03-006 / B03-007 — metadatos de guardado
![ Título y etiquetas de guardado en inglés ](evidencias/B03-006-007-008.png)

**Reproducción:** guardar en una ranura nueva del capítulo 1 → Fin → Seguir. **Actual:** Chapter 1 - On the Job Training, Level, Clear Number, Play Time. **Esperado:** títulos de capítulo coherentes con el juego, etiquetas en español y valores intactos. **Posible solución:** localizar las cadenas que alimentan SAVEDATA_TITLE y SAVEDATA_DETAIL, incluyendo formato y variables, en recursos o ejecutable PSP; traducir en origen y respetar tamaños máximos de SFO. No editar únicamente el guardado ya generado. **Regresión:** guardar y cargar nuevas ranuras en capítulos principales/adicionales; probar compatibilidad con guardados anteriores. Original: `qa_beta03_menus/42_lista_carga.png`.

### B03-008 — idioma de diálogos del sistema
![ Back y Enter de interfaz PSP ](evidencias/B03-006-007-008.png)

**Reproducción:** Guardar y Seguir. **Actual:** Back, Enter, Load completed, Save completed en inglés en PPSSPP configurado en inglés. **Posible solución:** repetir el escenario con SystemParam.Language = 3 (español) y, si persiste, comparar idioma solicitado por juego a las utilidades PSP. No modificar recursos del juego hasta atribuir la cadena. **Regresión:** comparar la misma pantalla con ambos idiomas y PSP real si está disponible. Original: `qa_beta03_menus/43_carga_confirmacion.png`.

### B03-009 — aviso de salida
![ Aviso de salida actual ](evidencias/B03-009.png)

**Reproducción:** START → Fin. **Actual exacto observado:** «Reiniciar provocará ¡Pérdida! ¿Seguro?». **Posible solución:** cotejar texto original y, si advierte pérdida de progreso sin guardar, usar «Perderás el progreso no guardado. ¿Continuar?» en el número de líneas permitido. **Regresión:** ambas respuestas, conservar cancelación y retorno al título. Original: `qa_beta03_menus/27_fin.png`.

### B03-010 — rendimiento de entorno
No se clasifica como fallo del ROM: OpenGL por software y audio virtual, sin GPU física. **Posible solución:** repetir en PPSSPP con aceleración y PSP real; medir velocidad de emulación y FPS. Evidencia técnica: ppsspp.log.

### B03-011 — confirmación de compra
![Confirmación muestra solo Com](evidencias/B03-011.png)

**Reproducción:** Rosenqueen → Comprar → Puño viril. **Actual:** «Com» persistente, con Ok. **Esperado:** pregunta completa inequívoca. **Posible solución:** identificar la cadena original y su longitud real; comprobar terminación, referencia o UV si es gráfico. Reparar campo, reubicar si procede, y usar «¿Comprar?» cuando el significado coincida. **Regresión:** confirmar/cancelar artículos de precios distintos, saldo insuficiente, inventario lleno. Original: `qa_beta03_combate/38_compra_texto.png`.

### B03-012 — confirmación de venta
![ Vende : y Ok ](evidencias/B03-012.png)

**Reproducción:** Rosenqueen → Vender → Puño viril. **Actual:** «Vende :» y «Ok». **Posible solución:** cotejar intención original y sustituir por «¿Vender?» y «Aceptar»/«OK» según espacio y glosario. Evitar espacio antes de dos puntos. **Regresión:** confirmar/cancelar, saldo e inventario correctos. Original: `qa_beta03_combate/44_venta_confirmacion.png`.

### B03-013 — contadores comerciales
![ Resta 250 ](evidencias/B03-013.png)

**Reproducción:** Rosenqueen, menú de compra y venta. **Actual:** «Resta» 250→249→250; «Rango tienda». **Posible solución:** verificar que el primero representa plazas libres y no existencias; si se confirma usar «Huecos libres» o «Libres». Para el segundo cotejar rango/nivel comercial y optar por «Nivel de tienda» o «Rango de tienda» según función. **Regresión:** verificar contadores tras operaciones, desbloqueo de rangos y sus límites. Originales: `qa_beta03_combate/35_tienda_menu.png`, `39_compra_resultado.png`, `45_venta_resultado.png`.

## Continuación dinámica — 2026-11-28
Se reconstruyó nuevamente la ISO y los cuatro EDAT a partir del EXE BETA03; los cinco SHA-256 de destino coinciden. Se recuperó el estado 2 (tercera ranura visual) de la iglesia del paquete QA. Se ejecutó PPSSPP 1.20.4 con OpenGL por software, Xvfb y audio dummy. Se configuró idioma PSP español para pruebas posteriores; no se ha repetido aún la interfaz de guardado. Se accedió al interior de la iglesia (PASS), se visualizó «Enfermería» (PASS del rótulo) y se abrió un diálogo del NPC anciano (PASS en primera página examinada, texto español). Evidencias completas: `qa_beta03_continuacion/02_estado_restaurado.png`, `05_iglesia.png`, `06_acercar.png`, `11_dialogo_centro_completo.png`. No se ha certificado combate ni acceso efectivo a Enfermería. La prueba de movimiento y navegación continúa por ramas; se detectó B03-014 al avanzar la conversación, descrita a continuación.

### B03-014 — solapamiento de comillas angulares y signo de interrogación (media, abierta)

![Solapamiento observado en respuesta de Prier](evidencias/B03-014.png)

**Versión:** RC041 REV6 BETA03 Compacta. **Reproducción:** cargar estado de iglesia → entrar en el edificio → acercarse al anciano del centro → hablar hasta la respuesta de Prier: «¿A qué viene ese ‹je, je, je›? ¡Viejo verde!» (transcripción aproximada de los signos visibles). **Actual:** el cierre de comillas y el signo de interrogación se pisan visualmente en la segunda línea. **Esperado:** todos los signos diferenciados y legibles, con puntuación española correcta. **Hipótesis:** avance horizontal, ancho/bearing de glifo o interpretación de caracteres de ancho completo; no se ha determinado el recurso exacto. **Solución posible:** localizar el texto en el corpus y en la tabla física, confirmar qué códigos de comillas usa, medir el glifo y el avance del siguiente carácter; corregir la métrica local sin degradar otras letras. Si no existe soporte fiable para comillas angulares, valorar una pareja alternativa compatible con el glosario, manteniendo puntuación y sentido. No insertar espacios arbitrarios entre cierre de comillas y signo de interrogación. **Regresión:** reproducir este diálogo, buscar todas las secuencias de comillas seguidas de ?, !, punto y coma; verificar signos de apertura, tildes y ancho máximo en diálogos con retrato y sin retrato. **Captura original:** `qa_beta03_continuacion/17_respuesta_completa.png`. No corregido aún.

**Resumen visual:** 14 incidencias registradas (incluida B03-010, observación del entorno y no fallo del juego); 13 tienen recortes de evidencia visual en 10 PNG compartidos; B03-010 se sustenta en registro técnico. Los PNG del repositorio son recortes reducidos en cuatro tonos de gris; las capturas completas a color y la bitácora se entregan por separado, no se han subido en resolución completa a GitHub.

## Requisito actualizado: capturas originales a color antes de subsanar
Las evidencias definitivas deben ser PNG completos a color, sin reducción, recorte, recoloreado ni recreación. Se han vuelto a visualizar los originales de inventario y confirmación de compra (960 × 544); ambos corroboran B03-001, B03-002 y B03-011. El ZIP de evidencia se ha recuperado (14 134 747 bytes), pero el entorno de extracción/ejecución no responde en esta sesión. Los diez PNG anteriores de GitHub continúan en gris y **no se consideran evidencias definitivas**. No se declara realizada su sustitución.

Se añade [restaurar_evidencias_color.py](restaurar_evidencias_color.py), preparado para copiar los diez originales del ZIP de QA directamente sobre sus rutas actuales, preservando los bytes, comprobando que los PNG contienen color, dimensiones completas, identidad inequívoca y SHA-256. No se ha ejecutado todavía. Dependencia: Pillow. Desde la raíz del repositorio:
```bash
python docs/seguimiento/rc041/beta03/restaurar_evidencias_color.py /ruta/QA_BETA03_Incidencias_Evidencias_20261128.zip
python docs/seguimiento/rc041/beta03/restaurar_evidencias_color.py /ruta/QA_BETA03_Incidencias_Evidencias_20261128.zip --apply
git add docs/seguimiento/rc041/beta03/evidencias/
git commit -m "QA: restaurar evidencias originales a color"
```
Revisar rama y diff antes de subir. La corrección del ROM queda subordinada a recuperar y verificar esas evidencias.

### Preanálisis técnico (sin cambios en ROM)
- B03-001: la captura original muestra tres veces «Pastilla para la toRecupera HP.»; el límite entre nombre y descripción parece coincidir con el inicio de la descripción. `historico/LaPucelle_RC041_REV4_Codigo_y_QA/scan.py` define `kis.dat` con cabecera de 8 bytes, registro de 148, nombre de 21 bytes y descripción de 59 inmediatamente después. La función histórica `parse` no comprueba explícitamente la presencia de un NUL si el campo está completamente ocupado: `split(b'\\0')[0]` devuelve el campo entero y el resto vacío pasa `any()`. Es una brecha del auditor, no prueba de que esta sea la causa física en BETA03. Debe verificarse el registro real en ISO_START y cada DLC, su codificación y terminador, compararlo con la versión base y localizar cualquier referencia a los campos. El nombre propuesto se medirá en bytes y en píxeles; no modificar el campo vecino ni sus índices.
- B03-011: la captura original 960×544 muestra «Com» aislado en el cuadro, con espacio visual suficiente; por ello primero investigar truncamiento/terminación o longitud de script, sin atribuir automáticamente a FontB. Comparar las cadenas y referencias de compra/venta con las originales. Si el recurso permite la pregunta completa, probar «¿Comprar?» preservando los códigos de control. No reemplazar globalmente la secuencia corta «Com».
- B03-002/003/004/014: separar los problemas de longitud de cadena de los de anchura visual. Medir avances de FontB y límites reales de ventanas antes de decidir abreviaciones o cambiar métricas.
- B03-006/007: investigar el productor de SAVEDATA_TITLE y SAVEDATA_DETAIL en EBOOT y scripts; las intervenciones de `historico_beta02/bootmenus.py` prueban que ya existían cadenas de guardado en EBOOT, pero no ubican los cuatro metadatos pendientes.

Estado: diagnóstico preliminar y herramienta de restauración documental, sin pruebas nuevas de emulación ni modificación de los binarios. No cerrar incidencias por este avance.

## Subsanación técnica — 2026-11-29

**Nueva etapa:** [RC041 BETA04-A candidata](../../../../parcheador/rc041_beta04_candidata/README.md). La BETA03 sigue siendo la referencia. No se ha alterado ninguna ISO/DLC/EXE ni main.

- B03-011: causa localizada en el catálogo de EBOOT: offset 784224, Buy → Com, cambio histórico de tres bytes. El código candidato sustituye por Compra si ambas versiones acreditan siete bytes con terminador y relleno cero.
- B03-012: offset 784256, Sell： → Vende:. Propuesta Venta:, misma reserva verificada.
- B03-013: offsets 784280 (Left： → Resta:) y 783680 (Store Rank %s → Rango tienda %s). Propuesta Libres: y Rango: %s, conservando formato.
- B03-001: el perfil kis.dat confirma un nombre de 21 bytes. El texto de 20 bytes, más eventual icono y NUL, puede agotar la reserva. Se añadió reparación condicionada a una fila única y a ausencia de NUL realmente demostrada. No se ha probado esa hipótesis sobre BETA03.
- B03-014: fuentes_es.py registra FTD 0x0101 para «» y fontb_manual.py conserva las métricas. Se añadió lectura comparativa de FNT/FTD; no se cambia el valor sin comprobar su significado y efecto.
- B03-006/007: auditoría de ubicaciones ASCII/UTF-16LE; generación de SFO aún no intervenida.
- B03-002/003: las anclas EBOOT históricas Drop→Tira y Skills→Hab. difieren del texto observado. Localizar el atlas o dibujador efectivo.
- Evidencias: aún no se han reemplazado los PNG grises por originales a color. Conservarlos como referencias provisionales, no como evidencia final.

Se publicó un módulo de construcción local, diez pruebas unitarias sintéticas y un workflow limitado a la rama QA. La comprobación de longitudes de las cuatro propuestas EBOOT y del nombre compacto se ejecutó de forma independiente; los tests Python y PPSSPP no se han ejecutado en esta sesión debido al fallo del entorno. El conector no ha devuelto resultados CI confirmados. Todas las incidencias permanecen abiertas. No atribuir resultado PASS a una candidata no ejecutada.
