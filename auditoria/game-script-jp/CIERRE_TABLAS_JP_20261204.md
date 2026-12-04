# Cierre de extracción física de tablas JP — 2026-12-04

Alcance: diez tablas identificadas en START_JP de la ISO japonesa y sus cuatro DLC. Auditoría local de originales, sin modificar archivos comerciales ni main. No equivale a certificación integral del juego ni a visibilidad en PPSSPP.

## Resultado
50 recursos (45 textuales y 5 copias numéricas de takara.dat); 24.310 registros físicos; 28.060/28.060 campos identificados cotejados byte a byte, 27.810 no vacíos y 250 vacíos. 15 campos de anchura completa sin NUL dentro de la reserva. 1.244 campos fuera del contador de cabecera. 26.631 campos del índice inicial válidos, 15 falsos positivos excluidos y 1.179 campos adicionales, de los cuales 176 ya figuraban como candidatos del suplemento anterior: 1.003 adicionales netos. 26.638 coincidencias del escaneo CP932 reconciliadas con perfiles o exclusiones.

| Tabla | Campos no vacíos (5 copias) | Nuevos frente al índice inicial |
|---|---:|---:|
| attach.dat | 16000 | 5 |
| char.dat | 920 | 43 |
| com.dat | 770 | 0 |
| kis.dat | 2530 | 990 |
| magic.dat | 3170 | 57 |
| mapinfo.dat | 580 | 50 |
| name.dat | 1535 | 24 |
| ritem.dat | 1525 | 10 |
| skill.dat | 780 | 0 |
| takara.dat | 0 | 0 |
| Total | 27810 | 1179 |

Cada origen (ISO y DLC00–03) tiene 5.612 campos, 5.562 no vacíos y 50 vacíos.

## Método
Cabecera 8 bytes; stride y campos (offset, capacidad) de campos_fijos.py, más attach.dat stride 46 campo (3,43). Contar registros físicos completos, no exclusivamente el contador declarado: kis 253 frente a 154; magic 317 frente a 297 (305 DLC00); name 307 frente a 293. Alineación final cero. takara: 152 registros declarados de 8 bytes y 8 bytes finales cero; cuatro uint16 por registro, sin candidatos CP932. En skill registro 39 el campo nominal empieza un byte antes del perfil (15), con prefijo de puntuación confirmado en las cinco copias. Leer hasta NUL o hasta el límite fijo; comprobar relleno cero y decodificación CP932. Los espacios ideográficos no son controles. Tres patrones falsos en zonas ajenas a campos textuales, repetidos en cinco copias: kis offset 14297, magic 24022, ritem 8105. Excluir solo esos candidatos, no modificar datos originales.

## Excepciones previas
1.682/1.682 reconciliadas: 1.406 campos, 241 registros fuera del contador, 15 campos a ancho completo, 15 falsos positivos, 5 prefijos. Cero pendientes de esta lista.

## Evidencia
Paquete privado LaPucelle_Tablas_JP_Extraccion_20261204.zip, SHA-256 0875af8990583460c1b2216b9b414aa4a3fa7184bcc4eb92646fb4ba5df30605. Contiene CSV completo, nuevos campos, resolución de excepciones, exclusiones, inventario de 50 tablas, suplemento de guion y QA JSON. No se publica texto japonés original ni bytes de recursos comerciales.

## Límites
100% de extracción física de los campos identificados en estas tablas; no demuestra uso de todos los slots en ejecución, ni cobertura de formatos fuera de START, EBOOT, gráficos o recursos ausentes de la ISO truncada. El índice anterior se conserva; integrar mediante recurso y offset en una revisión posterior, sin reenumerar a ciegas.
