# Cotejo gráfico definitivo del usuario y auditoría de reinserción — 2026-12-16

El titular confirma que ya cotejó todas las ediciones gráficas. No reabrir aprobación editorial ni rediseñar recursos. La aprobación no implica disponibilidad física de los deltas perdidos.

P32AI reconstruida localmente desde los cinco originales mediante instalar.py. ISO SHA256 ffd6da695737b2f26d92175455d380371e4de1ec39d368828db9c3631303f2de. Los cinco destinos coinciden con el manifiesto.

## Verificación de reinserción
- P32N: 19/19 bloques físicos de 17 localizaciones coinciden con target_sha256 de sus deltas.
- P32H: 22/22 bloques físicos de 14 cierres coinciden con target_sha256 de closures_delta.json.
- 16/16 aperturas conservan los hashes de salida registrados en P32AC.
- Los cinco atlas siguientes coinciden exactamente en la ISO y cuatro DLC (25/25 comprobaciones):
  - item.txp: 5a3eda459d4d3e5bb8e8b960b0ef7c5a33413ed70fc1dc4cf805e4e6e18b088e
  - sys3.txp: f70e15a82deba34fa52e11a2d221ddcfded53ba84c944f699567159c257ef903
  - sys4.txp: 527bbe052ca292e739d79951b49cadee40476c0c412ec328b90a6bff4566cc7a
  - sys5.txp (incluye recuperación BONO+ P32X): 525aab7db73a9f82213976dcea68e27836459b276b932aa5d93ee81253781130
  - sys6.txp (incluye abreviaturas recuperadas P32X): 6ab838d2dc34eddd1cad7f6b348eb2c7fc19bc0a408bc0b92a930b074eb665ec
- Grupos de prólogo 9208 y 9462: coinciden con hashes P32AC y difieren del original JP.

## Bloqueos físicos, no editoriales
- Mapa wmap_03.txp: presente con SHA original e1bbff94bdb7cea95e401bb51671cecea25870912527be36072493e98e1ccc50. Falta recuperar bytes del resultado RC032 (3ec3374a867ef2193fe5f907f427b83d9c0361c7a299b66db3d080e09dcc4b21).
- Epílogo grupo 9464: ocho ubicaciones comprobadas conservan SHA original 1c0cb3c4130ab5f5e3657ce4e4938c83844d6a7f10db50b98172b5c4a2a32221. No se recuperó edición final.
- Cartel cueva e indicadores amarillos pequeños: falta archivo de edición exacto o delta y ancla nativa.
- Se buscaron archivos locales, Library, árboles de relevo/gfx012-wmap-piloto-20261125 y RC041 REV6 BETA02 Compacta; contienen informes pero no los payloads requeridos. Se descargó y autenticó artefacto Actions 15667041342 BETA04B, que es un actualizador condicionado a BETA03 y no contiene la base acumulativa.
- No introducir aproximaciones gráficas ni retroceder versiones. No se ha cambiado ningún byte de la candidata ni creado un nuevo parche ficticio. P32AI sigue siendo la base. El titular ya aprobó los gráficos; queda recuperar sus datos y hacer QA técnico.
