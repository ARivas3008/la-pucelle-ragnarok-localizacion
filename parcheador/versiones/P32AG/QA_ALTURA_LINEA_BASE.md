# P32AG — revisión de altura y línea base

El usuario aclara que el defecto principal es vertical: altura y colocación de las letras (m y otras), no su ancho. No aplicar nuevas reducciones horizontales para corregir esto.

Se inspeccionaron los glifos FontB de P32AF/P32AG en celdas nativas 14x14, usando los píxeles de alfa no nulo y el umbral de alfa 136. En el atlas antiguo de DLC, m de ancho completo ocupaba filas 3–12; el glifo corregido de la ISO, recuperado en P32AG, ocupa 3–11 (núcleo 4–10), exactamente el intervalo de n, a, e, o, u. La sincronización de los cuatro DLC se verificó byte por byte. No se volvió a estrechar ni redibujar la m en esta revisión.

## Prueba real
PPSSPP 1.20.4, nueva partida, primer diálogo del patio. Se comparó P32AF con DLC antiguos frente a la misma ISO con DLC P32AG sincronizados. En el recorte de diálogo (180,419,905,470) cambiaron 1271 píxeles; las capturas muestran que desaparece el solapamiento visible de m/i y se recupera la colocación de m. No se atribuye todo cambio exclusivamente a la altura porque la sincronización también restaura la anchura y las posiciones horizontales antiguamente corregidas.

## Hallazgos aún pendientes
- w en ambas variantes: filas 3–12, núcleo 4–11, un píxel inferior adicional frente a la referencia x-height.
- M y W de ancho completo: filas 1–12, núcleo 1–11, frente a mayúsculas normales 0–11, núcleo 1–10.
- Mayúsculas acentuadas ocupan 0–13 y requieren cotejo de la altura del cuerpo, no cortar acentos ni equiparar a ciegas.
- Mantener descendentes naturales de g, j, p, q y cola de Q; no forzar iguales cajas de tinta para todas las letras.
- Ajustar espaciado óptico positivo y negativo después de cerrar geometría vertical. No se ha modificado la ISO ni los deltas P32AG en esta revisión, ni certificado todas las escenas.
