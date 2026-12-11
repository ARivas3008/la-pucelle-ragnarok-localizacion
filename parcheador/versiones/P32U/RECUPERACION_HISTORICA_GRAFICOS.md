# Recuperación histórica de gráficos — 2026-12-11

El usuario confirma que el juego base ya fue trabajado y solo queda edición nueva de DLC. Se revisaron las conversaciones anteriores y se contrastaron los informes disponibles. No reiniciar traducción ni diseño de recursos existentes. Esta clasificación no equivale a certificar una compilación acumulativa.

| Recurso | Antecedente | Acción técnica |
|---|---|---|
| sys4 | ROM-035; P05, 8686 cambios, 7 rótulos según manifiesto | Recuperar delta P05 y cotejar variante fuente/recortes |
| 16 aperturas | ROM-035, BETA04-B, P27G, P32H | Recuperar TXP españoles históricos exactos; no reconstruir fondos ni sustituir variantes sin cotejo |
| 14 cierres | ROM-039, P32H; 22 apariciones en JP laboratorio | Recuperar closures_delta.json de P32H y verificar hashes |
| 17 localizaciones | ROM-039, RC030, P32N/O; 19 apariciones | Delta P32N publicado; comprobar base acumulativa y animaciones |
| Prólogo y Presenta | ROM-038, RC041, P10 | Recuperar edición aprobada, no sustituir por P07 sin aprobación |
| Mapa | RC032, 4316 bytes; informe RC041 REV6 | Recuperar TXP exacto, conservar «Mapa» |
| item | P32G/P32H | Arte aprobado, delta publicado |
| sys3 | P05/P32Q/P32R | P32R ampliada aprobada; resolver UV |
| sys5 | BONO+ aportado por usuario; P32S golpe | Recuperar BONO+ nativo y aplicar delta regional de golpe |
| sys6 | Abreviaturas aportadas por usuario; P32U | Conservar abreviaturas al combinar con delta JP→ES |
| Indicadores amarillos | rotulos_amarillos_6_ES.png, P32H | Hoja existente; identificar origen nativo y reinserción |
| Epílogo y cartel cueva | Usuario confirma trabajo anterior; informes localizan o mencionan recursos, sin recuperar arte final exacto | Buscar entregables anteriores antes de considerar ninguna nueva edición |

Fuentes verificadas: docs/informes/JP_GRAFICOS_P05_REUNION_20261204.md; qa/p29a-preflight/recuperacion_historica_p25_p27g_p29a.json (datos de informes, no payloads); P32H/RECUPERACION_MAPA_Y_BORDE_CAPITULOS.md; P32H/QA_REINSERCION_CIERRES_ATRIBUTOS.md; P32P/GUIA_EDICION_Y_EXTRACCION.md; conversaciones del 25–27 noviembre y 2–11 diciembre. El ROM-039 histórico se ancla a la referencia EN, no aplicar automáticamente a JP. P32H aperturas con fondo aproximado no reemplazan automáticamente ediciones anteriores. No se ha recuperado en esta auditoría el binario acumulativo P32G ni todos los deltas locales.

Prioridad: inventario diferencial de los cuatro DLC (solo textos gráficos exclusivos pendientes); recuperación y consolidación acumulativa de deltas base; QA en PPSSPP. No IA generativa de imágenes. No ISO modificada ni prueba runtime nueva en esta revisión. No merge a main.
