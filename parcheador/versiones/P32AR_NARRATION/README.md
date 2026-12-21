# P32AR — medición común de narración, selectores, menús y cuadros de combate

Candidata experimental acumulativa sobre P32AQ. Entrada y salida ISO
verificadas por SHA-256. No se distribuye la ISO ni recursos comerciales.

## Motor

- La narración centrada (llamada de dibujo 0x8843d30) ya no calcula
  el ancho por longitud de bytes multiplicada por 7,5. Se calcula por
  avances de la fuente nativa, símbolos, dígitos, espacios y kerning
  firmado. Se ignora el espacio final para centrar el contenido visible.
- Para marcos y menús, la misma rutina computa una cota conservadora:
  no depende de reducciones de kerning. En títulos se mantiene el origen
  horizontal común y se adapta el marco a la opción más larga.
- Se sincronizan tres avances históricos de las extensiones privadas
  F0 con sus métricas nativas existentes. No se cambia el atlas, color,
  tamaño o escala de la letra.
- Se redimensionan selectores según su fila más ancha y cuadros de
  guardado, ordenación, efectos, estado, alcance, rutas del mapa,
  avisos dinámicos de técnica/habilidad/magia y biblioteca musical.
  Los cuadros de medición automática de dos filas consideran ambas.
- Se revisan las llamadas heredadas del estimador: 45 de 47 pendientes
  de AQ se reconducen. Quedan dos que dibujan un objeto generado en
  ejecución mediante un compositor de iconos/nombres distinto.
- 608 bytes añadidos al segmento ELF (incluye alineación), tres tramos
  en huecos de código con preimagen cero; cabe en la asignación de
  sectores previa. El encabezado ELF y longitud ISO del miembro se
  actualizan sin mover ningún LBA; los otros 22 miembros son idénticos.

## QA estático y simulación MIPS

- 40.860 filas ordinarias: 40.513 medibles con las métricas de AQ,
  312 glifos/símbolos nativos resueltos, 35 con A1 (cota condicional
  a nombre de dos bytes por glifo y NUL dentro de ranura nativa de
  32 bytes). Cero desbordamientos detectados bajo dichas condiciones.
- 145 filas de 56 selectores, cero desbordamientos calculados. Marco
  máximo de 446 a 393 px. No se reduce la fuente.
- 407 cadenas SCRIPT reconocidas por el ancla 00 32, cero por encima
  de 464 px en el modelo conservador; máximo 445 px. La secuencia de
  cuatro líneas de la introducción se centra a x=46,51,30,146 (avance
  visible estimado 387,378,419,187 px). No se altera el texto.
- 297 nombres de magia/técnicas, 78 habilidades, 116 nombres de mapa
  y sus dos sufijos, 32 títulos musicales y los rótulos fijos de menús
  medidos. El aviso de técnica reserva 12 px adicionales a la izquierda.
- Auditoría japonesa: no se detectaron registros japoneses/mixtos en
  41.005 TALK (incluye 145 opciones) y 407 candidatos SCRIPT; la
  heurística de al menos tres pares CP932 en diez tablas fijas y datos
  EBOOT no arrojó otros candidatos de prosa. Se preservan deliberadamente
  54 secuencias del selector de alfabetos japonés para nombres.
- Se comprobó el código MIPS emitido con un simulador entero independiente
  y un modelo de anchos, no con el renderizador PSP completo. Todas las
  comprobaciones de ajuste son estáticas/modeladas, no prueba visual.

## Pendiente antes de publicación estable

Las dos llamadas heredadas 549036 y 629648 miden nombres de objetos
generados en ejecución y los pasan a un compositor que incluye iconos.
Requieren verificar el campo dinámico y las posiciones internas. Además
quedan otros cuadros de ancho fijo que no llaman al estimador, nombres
variables fuera de los límites descritos, texto incrustado en imágenes
y cualquier opcode SCRIPT fuera del ancla conocida. No se certifica
ausencia absoluta de japonés ni de errores visuales. No se ejecutó
PPSSPP en esta fase.

## Reproducción

```sh
python parcheador/versiones/P32AR_NARRATION/build_ar.py AQ.iso AR.iso QA_detalle.json
python parcheador/versiones/P32AR_NARRATION/emit_ar.py JP.iso P32AQ_EXPERIMENTAL_JP_ES.xdelta AQ.iso AR.iso QA_detalle.json P32AR_EXPERIMENTAL_JP_ES.xdelta comprobacion.iso
python parcheador/versiones/P32AR_NARRATION/audit_ar.py AR.iso QA_detalle.json
```

El segundo comando reconstruye un xdelta directamente aplicable a la
ISO japonesa original, reutiliza ventanas no tocadas y verifica la
decodificación independiente contra el hash de la ISO candidata.
