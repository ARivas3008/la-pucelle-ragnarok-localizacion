# P32AZ — cierre técnico parcial y control de regresión
Fecha: 2026-12-29 (Lima). Acumulativa de P32AY, experimental. No es una certificación de ausencia de errores.

## Corrección efectivamente integrada
* Rótulo exterior de Compañía Rosenqueen: conserva el nombre completo, sin alterar el ancho (144 px) ni el dibujo de la q. Se usa su código de un byte, que apunta al mismo glifo 2457 y tiene las mismas métricas que la variante ancha. El registro ocupa ahora 21 bytes en lugar de 22; queda intacta toda la metadata del personaje. Se aplica a ISO y cuatro DLC, cotejando el registro japonés ローゼンクイーン商会.
* PPSSPP 1.20.4: título, omisión de escena, rótulo exterior con n final visible y entrada en la tienda comprobados en una partida nueva de P32AZ.
* Los otros 22 miembros de ISO conservan los bytes de P32AY. No se cambian gráficos ni EBOOT en AZ.

## Auditoría y bloqueo de regresiones
* ISO: 38.325 líneas de TALK, de ellas 312 con símbolos que ahora se miden ejecutando el código MIPS actual de cálculo de anchura, 35 con cota variable A1, 37.978 por métricas. Los 47 avisos anteriores eran cotas sobreestimadas; no eran 47 recortes demostrados.
* DLC: 7.000 líneas (1.640 + 1.714 + 1.789 + 1.857); total 45.325 líneas físicas con ISO. Cero desbordamientos detectados por el analizador. No se garantiza el comportamiento dinámico de todo nombre introducido por el jugador.
* Identidad de las cabeceras/eventos frente a su fuente japonesa; no se reubica texto entre eventos. La compilación se detiene si se detecta un desbordamiento o caso sin medición. Esto no acredita que las 45.325 líneas se hayan vuelto a traducir o leído en pantalla.
* Tienda: 253 registros × 5, 70 bytes de metadata por registro, 14 intervalos del código japonés idénticos, 10.120 escenarios sintéticos de precio, 10 casos de aritmética de cartera, cuatro mutaciones rechazadas. El código de economía y los datos de precios no se modifican.
* El XDelta se aplica a la ISO japonesa PSN original (NPJH50201), no a ISO inglesa ni a P32AY. Decodificación independiente de 1.655 ventanas y hash final idéntico. RAR de cuatro EDAT y PARAM.PBP extraído independientemente y comparado byte a byte.

## Estado de las incidencias
| Incidencia | Estado real |
|---|---|
| Sí/No superpuestos al cursor | Verificado visualmente en P32AZ |
| Rosenqueen sin n final | Corregido y verificado visualmente en P32AZ |
| Recortes de TALK / símbolos | Cero avisos del analizador; recorrida parcial |
| Mezcla de diálogos | Identidad de cabeceras frente a JP comprobada; falta recorrido de todos los eventos |
| Precios, cobros y existencias | Guard exhaustivo sobre datos/código; compra y venta reales en P32AZ (compra 30 Pr: 300→270; venta 15 Pr: 270→285; plazas 250→249→250); cancelación conservó saldo e inventario; compra y venta en P32AX documentadas previamente; no equivale a recorrer toda la tienda |
| Métricas de tildes/números | Conserva correcciones AX; no prueba visual exhaustiva de todas las combinaciones |
| Centrado vertical/horizontal, carteles, rótulos abreviados | Conserva correcciones anteriores; falta QA visual completo de todos los modos |
| Nombres estandarizados | Rosenqueen verificado; falta comprobación editorial de todas las entidades JP-ES |
| Cursor de menú de tienda/encuesta | Hallazgo visual: la mano roza el primer carácter; pendiente margen general del selector |
| Nivel +, Reacción, Cargando | No modificados en AZ. No encontrado donante Cargando de D2 en respaldo manual P14; no sustituir por dibujo inventado |
| Textos gráficos ingleses/japoneses y traducciones literales | No se da por cerrado un nuevo cotejo editorial integral |
| DLC | Estructura y datos verificados, falta ejecución interactiva individual |

## Descargas privadas (hashes comprobados)
- XDelta: [P32AZ_JP_ES_EXPERIMENTAL.xdelta](https://drive.google.com/file/d/1PH9nW9TvCBoid9FkcZiyalOZPHNRKz1j/view?usp=drivesdk), 63.470.086 bytes; SHA-256 77ca145230fa1f9c7ec0176c46fa5e0c46a77ed233f99f619ed91f64d59ae54a.
- DLC: [P32AZ_DLC_ES.rar](https://drive.google.com/file/d/1DJFfEL4sYKALwx7AIIoEMG_5mG6oS7-H/view?usp=drivesdk), 21.582.857 bytes; SHA-256 27ebab8b124ecc09c7e528c5701bd245f72c04e11237a1fbb50e3fd14b48b391.
- ISO JP original SHA-256 304b5dc4c51b06abed312c2215215a55ec20326dea4adfd960f913790fd1dfc1.
- ISO AZ SHA-256 27c12622a56e8421b065e8d7e5ef1b9f4b33fc6b3e0ed728867e5bea0e1dc5aa.
- Evidencias [P32AZ_QA_PPSSPP.zip](https://drive.google.com/file/d/1CF-toPtLLuc_b1Ua2KDdno12rBvs3Ync/view?usp=drivesdk): 16 capturas AZ, comparación exterior AX, JSON y reporte; SHA-256 b65dd59daa7c8117c617955431d3adfc592cf16977ead3c6ea421d3bb6598bf7.
- No se sube la ISO.

## Reproducir
Ejecutar build_az.py con ISO AY, ISO JP, EBOOT JP descifrado, DLC JP, DLC AY, ISO salida, scratch, RAR, JSON y packer LZS; generar delta con P32AW_INTEGRAL/emit_aw.py. Se falla cerrado ante metadata económica alterada, divergencia de identidad del evento, desbordamiento o caso no resuelto.
