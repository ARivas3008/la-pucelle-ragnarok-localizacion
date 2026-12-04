# Auditoría exhaustiva de texto JP — 2026-12-04

Estado: certificación parcial; NO certificación de todo el juego.

## Ejecución local real
- Se revalidaron 28.799 filas DLC contra sus bytes de origen y 8 hashes de archivos del paquete precedente.
- Se interpretaron estructuralmente 17 TALK ISO y 4 TALK DLC: 41.527 y 7.404 cadenas físicas, respectivamente (48.931), sin opcodes desconocidos.
- Frente al índice anterior de 41.117 TALK ISO: 410 cadenas adicionales confirmadas por el intérprete; de 416 coincidencias regex sin japonés de ancho completo, 6 son falsos positivos.
- Se conservan offsets, eventos, condiciones y opciones. El índice canónico previo no se renumera.
- 45 recursos con perfiles de tabla: 26.816 campos examinados, 25.145 campos de estructura textual, 24.964 registros previos coincidentes, 1.682 excepciones previas, 181 candidatos adicionales. No es aprobación lingüística ni de visibilidad.
- 21 SCRIPT: 634 registros anteriores con framing de opcode 0x32 coherente, 38 candidatos adicionales. No se certifica un intérprete SCRIPT completo.

## Inventario y límites
Inventario de hojas en la profundidad examinada: 875 ISO y 144 DLC (1.019); 824 completas, 194 ausentes y 1 truncada. Los archivos internos aún comprimidos requieren inventario adicional. Las 195 entradas incompletas corresponden a BGPACK. La ISO parcial recuperada tiene 550.841.032 de 596.967.424 bytes declarados; faltan 46.126.392 bytes. EBOOT japonés comienza por ~PSP, SHA256 2b3b3aeebbe5609b0dae7cec0da74642939e37721b218deaf346dfacf5b026e0; no se ha descifrado.

Cierre bloqueado por ISO incompleta, EBOOT, excepciones de tablas, interpretación SCRIPT, gráficos/audiovisuales y validación de visibilidad. No se ha ejecutado PPSSPP en esta auditoría.

## Evidencia
Paquete privado entregado en el chat: LaPucelle_Auditoria_Exhaustiva_Parcial_20261204.zip, SHA256 15b90b002ea381dfab7016c70520252b23bd26f1b09b486981d0b42ae0e2d8f4. Incluye inventario, censo TALK, delta, excepciones, candidatos y resumen JSON. No se publica el guion comercial ni los bytes originales. La ISO y los DLC no se modificaron.
