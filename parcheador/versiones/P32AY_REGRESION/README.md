# P32AY — regresión de economía y diálogos variables
Fecha: 2026-12-29 (Lima). Candidata experimental acumulativa de P32AX; **no final**.

## Tienda (bloqueo de compilación)
- Fuente: EBOOT japonés PSN descifrado por PPSSPP 1.20.4. El guard exige su SHA-256 exacto y compara catorce intervalos de código, incluidos constructor de objetos, cálculo de precio, lista, confirmación, cobro, venta, inventario, existencias y auxiliares aritméticos.
- Comprueba 253 registros de kis.dat por cada uno de los cinco archivos (ISO y 4 DLC), incluyendo cabeceras, cola y todos los 70 bytes de metadatos de juego por registro (1.265 registros; 88.550 bytes).
- Ejecuta 10.120 casos sintéticos en el código MIPS lineal de cálculo de precio, con contratos modelados para multiplicación y división de 64 bits y auxiliares comparados con JP. Ejecuta cinco débitos y cinco créditos en las instrucciones de saldo/total gastado, incluyendo acarreo/préstamo de 32 bits. No sustituye una prueba interactiva de tienda.
- Cuatro mutaciones deliberadas (cabecera, precio, estadística, instrucción de débito) deben ser rechazadas. El guard falla cerrado.
- Algunos objetos tienen legítimamente precio base 1 en JP; esto no significa que todo deba costar 1. Ningún precio base original es cero en estos registros. No se modifica la economía nativa.

## TALK
- 35 eventos de talk00.dat (ISO) + 35 en cada DLC: variable A1 preservada, texto repartido sin partir el nombre. Se verifica identidad de cabecera japonesa y patrón exacto del texto original y español, y no se modifica ningún opcode no textual.
- 175 instancias físicas corregidas; 35 eventos base, no 175 traducciones distintas.
- 37.978 líneas medidas por métricas y sin desbordamiento medido; 312 cotas estáticas y 35 cotas variables. 47 cotas conservadoras posibles requieren A/B visual. Las 35 variables están dentro de la cota del analizador, no es una verificación de todos los nombres posibles en vivo.
- Las demás entradas de START y los otros 22 miembros de ISO conservan exactamente sus bytes de P32AX.
- Las tipografías, gráficos y centrados anteriores se preservan: no se da por cerrado su QA visual. Falta revisar Nivel+, Reacción, Cargando, nombres largos, menú de tienda y diálogos en emulador. No se importa ningún gráfico de otra ISO en esta versión.

## Artefactos
- JP PSN ISO SHA-256: `304b5dc4c51b06abed312c2215215a55ec20326dea4adfd960f913790fd1dfc1`
- P32AY ISO SHA-256: `c09ca35729c375aa3b9d2f72c2c9921fcadb63c2ce799901e07f0c0c0620b5bd`
- XDelta SHA-256: `4427c4863bf518cd119d31e5f845a13da80999f7eefd00c7f0e0b9bd5ada5ab9` (63.470.086 bytes); decodificación VCDIFF independiente idéntica.
- RAR DLC SHA-256: `f5c01cf68e8fb60bd64b39355b548145592bc1de601a1a7b0433bee2cac610f9` (21.582.861 bytes); extracción independiente con libarchive y comparación byte a byte de los cinco ficheros correcta.
- Entrega privada en Drive; no publicar ISO ni recursos originales en GitHub. Los enlaces privados y los hashes se han verificado mediante metadata de Drive.

## QA en emulador
P32AX (base) arrancó con PPSSPP 1.20.4, llegó al título y a la primera escena. Se abrió el diálogo de omisión: Sí y No se observan separados del cursor. Posteriormente se completaron dos compras, dos ventas y una compra bloqueada por fondos insuficientes en P32AX; véase [QA_TIENDA_PPSSPP.md](QA_TIENDA_PPSSPP.md). El rótulo exterior de Rosenqueen aún recorta la n final. P32AY no tiene una certificación de arranque o recorrido integral propia. No debe prometerse ausencia de cualquier error hasta finalizar las pruebas dinámicas.

## Reproducibilidad
Ejecutar build_ay.py con la ISO P32AX, la ISO JP, EBOOT JP descifrado, directorios de DLC JP y AX, salida ISO, scratch, salida RAR, salida QA y packer LZS de la rama. Aplicar el generador P32AW_INTEGRAL/emit_aw.py con JP, delta AU, ISO AU, ISO AY, informe, salida delta y temporal. El informe JSON incluye identidad, cobertura y casos no resueltos.
