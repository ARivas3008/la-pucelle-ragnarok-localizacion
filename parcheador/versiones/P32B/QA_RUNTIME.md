# P32B — puntuación y recuperación de etiquetas completas

Base: P32A ISO reconstruida con SHA256 exacto c22ab1d21fff786bf201bba26cee222d5c00e4dc9421aaf166a68a3dc711f575. P29A y P30B también verificadas contra sus hashes históricos.

Resultado ISO P32B: 98d7073b5580bd41419c8790406c148bec730aa869ee98b40328cf9c7863c7c3 (693428224 bytes). EBOOT: 38ecc50cf4d6c40dc0ca63d455ba9bcbffc53f249df96efa99199fa52c0c6ffe. 469 bytes modificados; comparación byte a byte de toda la ISO fuera de EBOOT idéntica. Constructor local patch() ejecutado y comprobado contra el EBOOT resultante, fuente SHA256 ba4f7403e31bcd3af9b2774fc4bca82f669744f521d039ef9dc8d8059ef85d18. No se ejecutó el CLI final entero por separado.

## Cambios y decisiones
- 20 cadenas NUL reorganizadas en su banco [792632,793044), ahora 410/412 bytes. Se eliminó el relleno de alineación individual, se actualizaron las 20 referencias directas ADDIU. Se verificó que el lector nativo utiliza lbu y que todas las cadenas se muestran. No se presupone la seguridad de eliminar alineación en otros bancos ni se certifican referencias indirectas.
- Recuperadas exactamente las variantes del maestro Animación del sistema: normal y Animación del sistema: rápida. Total 34/130 exactas y 96 no exactas. Las tres variantes Movimiento siguen como en P32A: el maestro completo de las veinte cadenas requeriría 434 bytes incluso sin alineación, 22 más que el banco.
- Punto y dos puntos, métricas reales (izquierda, ancho) = (3,3) y (6,2), avance ancho+1. El motor convierte ASCII punto a CP932 8144 antes del hook; se añadió esa ruta tras una prueba preliminar que aún mostraba 2 px antes del punto. Stubs localizados en 0x08bbc430–0x08bbc473, región de 80 bytes comprobada a cero en P32A. Hereda filtros de llamadores de P31C/D y mantiene fallback. No cambia atlas, coordenadas, diálogos ni otras interfaces.
- Menú principal sin regresión visible, hash de captura idéntico al histórico 092d5a47a965caa066dd2ff4cfd3ae7506bbd7cd8e44e4c1a460351f271ebbf8.

## Pruebas reales PPSSPP 1.20.4
Resolución 480x272, OpenGL software, audio dummy. Introducción, título, acceso y retorno de Opciones, cursor A/B, animaciones Sí/No, sistema normal/rápida, movimiento normal/rápido/máximo y texto normal/rápida/máxima/lenta. 0 coincidencias bad memory access en el log de la candidata final. Audio, campaña, DLC y otras interfaces no comprobados.

Medición de las 19 variantes de ajustes (aparte del título Opciones), tinta RGB distinta del fondo (235,225,216), recorte nativo, excluidas barras de volumen y cursor. Se comparó la secuencia de huecos contra la cadena: un píxel entre caracteres consecutivos, cinco entre palabras o después de puntuación seguida por espacio. 269/269 huecos de 1 px y 40/40 huecos de 5 px. 19/19 variantes correctas. Etiqueta más larga termina en x466, dentro del panel. Voces terminan x396, barra comienza x412. 

| Variante | huecos 1 px | huecos 5 px | último x |
|---|---:|---:|---:|
| Modo del cursor A |10|3|392|
| Modo del cursor B |10|3|392|
| Música |5|0|319|
| Voces de escenas |11|2|396|
| Voces de combate |11|2|396|
| Efectos sonoros |12|1|390|
| Animación aliada: Sí |15|2|400|
| Animación aliada: No |15|2|404|
| Animación enemiga: Sí |16|2|412|
| Animación enemiga: No |16|2|416|
| Animación del sistema: normal |22|3|466|
| Animación del sistema: rápida |22|3|465|
| Movimiento: normal |15|1|395|
| Movimiento: rápido |15|1|394|
| Movimiento: máximo |15|1|396|
| Vel. del texto: lenta |14|3|411|
| Vel. del texto: normal |15|3|417|
| Vel. del texto: rápida |15|3|416|
| Vel. del texto: máxima |15|3|418|

Capturas completas SHA256: panel c592b2f0e0f03d5128dc95dbae4c72ac339fb300aa99d8d2b6d1c1adb282781c; variantes 4707c3f5ee86980f94ee1cc66314125d5c111ba338248f23011605dcf84a11e9; máximo 10a59f610716f801196a31f3cbb4f442fa824339fb0277a23686ab45856238dd; lento eb3dfefb418e6d8bc151174d2498b876acd914c64bc86c33af4e62c4ac4636e4; retorno 03bece32692c119a2103dc0d61b0500e16ed21e3c722368f208bc175f413745d.

Recortes nativos 195x15, x=[277,472), y=[157,172):
- [P32A](evidencias/P32A_sistema.png)
- [P32B](evidencias/P32B_sistema.png)

Pendiente: 96 variantes del maestro, renderizado de combate y demás menús, diálogos y DLC. Sin publicación de ISO, sin merge a main.
