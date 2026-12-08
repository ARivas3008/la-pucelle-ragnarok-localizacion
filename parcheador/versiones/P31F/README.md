# P31F — prototipo de hook mixto ASCII + español

Continuidad: P31E d2aa62b. No sustituye la ISO ni se fusiona main.

## Implementación
- 52 letras ASCII y 14 letras españolas F040–F04D, según la tabla histórica FontB; registro s1=primer byte y s0=segundo byte, hipótesis basada en P30C, pendiente de comprobar en P31B real.
- Mantiene la lista exacta de 21 direcciones de retorno. Las 21 direcciones se almacenan en 42 bytes; se comprueban los 17 bits superiores antes de comparar la mitad inferior. Las dos clases autorizadas son 0x1108 y 0x1113, con bit 15 disjunto.
- Márgenes y avances se calculan a partir de una tabla de métricas del atlas; modelo de dibujo = pen - margen, avance = ancho de tinta + 1. Los símbolos, signos de puntuación y espacios conservan fallback.
- Primer prototipo: 262 bytes (rechazado). Código optimizado: 140 bytes de instrucciones + 42 de claves + 72 de métricas = 254 bytes. Cabe en la reserva teórica de 256, pero excede el stub previo comprobado de 248 en 6 bytes; verificar esos 6 bytes libres y el intervalo completo antes de aplicar.
- El código emplea BEQL y una rama cuyo destino coincide estáticamente con el delay slot de otra rama; se modela su semántica dinámica, pero se requiere prueba específica en el intérprete y JIT de PPSSPP. No aplicar automáticamente ni distribuir como parche estable. Los registros temporales t0–t3 deben verificarse también en la ruta de retorno.

## Validación reproducible
    python hook_mixto.py

Ejecución local desde estructura P31E/P31F: 160576 casos de despacho, incluidos alias de direcciones y valores de ambos bytes; 1071 pares de letras con separación de 1 px. Métricas artificiales deliberadas. SHA256 del stub de prueba bb2614ea14f02bc3dad187726dfe04b5b393bdc8652a44e3a8fc7a3c45779ab0. Git blob local de hook_mixto.py 7fa1e7b0bfc72fafe3eec6a567559ed46c7752ef. Estas cifras no son pruebas de juego.

## Siguiente fase
Recuperar P31B exacta o su base privada P29A. La ISO japonesa original está íntegra (SHA 304b5dc4c51b06abed312c2215215a55ec20326dea4adfd960f913790fd1dfc1), pero no contiene las correcciones acumuladas. Se repitió búsqueda P29A/P31B en archivos y no devolvió resultados. No se ha generado ISO traducida, ni se han reintegrado variantes. Medir métricas reales de los 66 glifos, confirmar semántica de registros y zona libre; validar el hook con PPSSPP, después calcular límites de cada fila del panel y reubicar cadenas completas. El ajuste de ancho y las 109 variantes siguen pendientes.
