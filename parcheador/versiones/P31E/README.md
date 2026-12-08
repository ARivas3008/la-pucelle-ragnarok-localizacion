# P31E — hook ASCII selectivo de Opciones (experimental)

Base P31D 61cabffe, destinada a aplicarse exclusivamente a P31B exacta. No se modifica main ni se publican binarios comerciales.

- Hook P30E en 0x08bbc500: 248 bytes. Nuevo stub: 238 bytes (96 instrucciones/bytes de código, 84 de direcciones de retorno, 58 de métricas compactas). Se conserva la reserva existente; no se reclama espacio nuevo para textos.
- Lista exacta de 3 RA del menú principal y 18 RA del panel de Opciones. No incluye 0x08898bd8 ni otras direcciones intermedias.
- Márgenes y avances se empaquetan en un byte (nibbles). Para ASCII A-Z/a-z se calcula x=pen-margen y avance=ancho+1. Para caracteres fuera de lista, se salta al fallback histórico. No se corrige todavía la ruta de acentos, espacios ni signos.
- Ejecutado localmente: python hook.py. 80860 casos de despacho y 126 palabras ASCII modeladas (varias direcciones, comprobación de separación exacta de tinta). SHA256 del stub de prueba con métricas artificiales: 610cdf6de6a8386b2ac42366b60d02f4dc9550e9c3d3d86d37870f2c57261e19.
- El simulador comprueba destino, registro de avance y posiciones escritas, no ejecuta la rutina posterior ni demuestra equivalencia de todos los registros temporales t0-t3. Antes de aprobar hay que comprobar su vivacidad y comportamiento en la ruta anterior, en especial caracteres multibyte. No se probó este hook en PPSSPP.
- Atlas JP PSN original medido: 47 letras ASCII con tinta, 5 celdas vacías (q,x,y,Q,V); huella ASCII c8b31683a22227cd9aace70903f8ed0ecf8f4134e2d16bd5988ef39ca4a01b09, distinta de la de P30E. No sustituye métricas P31B. Un cálculo parcial de "Animación del sistema: normal" da 167 px de avance de letras disponibles, sin espacios, acentos ni signos; en el modelo supera el máximo horizontal 162 px (480-318). Se requiere validar anchuras y rediseñar origen/panel antes de restaurar la versión editorial completa.
- Constructor build_p31e.py: exige SHA exacto de P31B ISO y EBOOT, hash del stub previo, coincidencia de métricas de P30E, firmas JAL, lista de P31D, nuevo destino. Solo con --experimental produce copia candidata; no modifica otros miembros, no reubica texto ni cambia anclaje. El constructor no ha sido ejecutado contra la ISO real.

## Uso
    python hook.py
    python build_p31e.py /ruta/P31B.iso /ruta/P31E_EXPERIMENTAL.iso --experimental

## Bloqueo
No está disponible P31B ni el ZIP privado P29A necesario para reconstruirla. Existe la ISO japonesa original en el entorno, pero no tiene las correcciones acumuladas. No sustituirla por P31B. No se ha generado candidata jugable, no se ha recuperado ninguna de las 109 variantes y no se ha hecho betatesting nuevo. Prioridad: recuperar base exacta, probar hook y fallback reales, medir panel, integrar textos y comprobar combate/tiendas/DLC. No fusionar main.
