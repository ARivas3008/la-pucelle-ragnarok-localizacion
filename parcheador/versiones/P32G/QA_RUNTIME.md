# P32G — controles de compra, prueba y equipamiento

## Base e integración
P32D reconstruida desde el EXE ultraligero con SHA exacto, luego P32E y P32F exactas. Base P32F 863321fa9ca44f0912e9fe014785403e3d9daf6a58a78e5042f447c456601969. EBOOT ce170516e816716545d0d89efb08007ffa1587ef98b98b94557e5bab31fe62b1. Constructor local ejecutado: SHA256 78c13fa1a8ddbdfc2e3fee7575ee3094c1228b08e9f8eb8ed14d623b869d778c. P32G final ISO 928c8385e6c74268fc4752275556c1237ecba3375308f6033c5add585bdcde09, EBOOT c618d97597f53325044af12814f5ab8eced6edfab44d2aad0163a7011841053a. Tamaño ISO 693428224; 242 bytes EBOOT distintos y todos los demás bytes de la ISO idénticos.

Banco [784936,785008) 70/72 bytes, 7 cadenas NUL con referencias directas verificadas (sin punteros absolutos encontrados). Se recuperan dos etiquetas completas: ○Comprar/△Probar y ○Equipar y comprar. Se preservan Prueba, ×Cancelar, L1, R1, Elegir, y banco adyacente Nivel/Estado. El texto de maestro de la primera contiene espacios adicionales alrededor de la barra, por lo que no se contabiliza como coincidencia exacta del maestro. No se recuenta lote 130 sin cotejo editorial actualizado. Se añaden 4 retornos RA de prueba/equipamiento al filtro P32E/F; stub 336 bytes. Encabezado de compra ancho149→166, sin mover la lista.

La primera candidata e13f2f048ad50ad1ff5d0f1a9870500d6230653adea99f4eea10d7bb7a919ab6 fue descartada al detectar que el panel de prueba ensanchado se superponía al panel de estadísticas. Final: x188 y ancho110 originales, altura94→110; «Equipar y comprar» se divide visualmente en el espacio anterior a comprar, solo para RA 0x088586d4 y puntero de lectura 0x088c39fa. Rutina 48 bytes en 0x08bbc160, 64 bytes previos cotejados a cero. Se fija x214 y suma14 a y; las demás rutas vuelven al avance de espacio de P32E. Se ajustan y de Cancelar/L1/R1/Elegir en +16. No se han alterado cadenas de diálogo ni atlas ni estadísticas.

## PPSSPP 1.20.4 real
Dos perfiles nuevos, ISO de cada candidata, 480x272, OpenGL software, SDL audio dummy. La candidata final ha arrancado, entrado y salido de Opciones, iniciado partida nueva, omitido escena inicial, recorrido patio/pueblo y accedido a Rosen Queen. Opciones final captura idéntica a P32F (SHA c592b2f0e0f03d5128dc95dbae4c72ac339fb300aa99d8d2b6d1c1adb282781c). Se observó Comprar/Probar completo, se abrió prueba de muñequera, se alternó Nivel/Estado y se confirmó Equipar y comprar. Saldo 300→269, espacio libre 250→249, muñequera seleccionada de precio31 desaparece de la primera posición; no se verificó por separado el estado persistente del equipo mediante guardado/carga. No se repitió la venta en P32G. No se registró bad memory access (0); 193 invalid_volume al finalizar, audio sin certificar.

La pantalla de prueba final no superpone paneles: izquierda x24–186, centro x188–298, derecha x304–458. Etiqueta Equipar y x214–273, comprar x214–264; Cancelar x214–270. Medición RGB nativa (fondo 235,225,216): Comprar 6/6, Probar 5/5, Equipar 6/6, comprar 6/6, Cancelar 7/7 huecos de 1px; Equipar y 1/1 hueco de 5px. Total 30/30 y 1/1, sin contar iconos, barra o salto visual. 

| Pantalla | SHA256 captura completa |
|---|---|
| Comprar | b38ecce9b895178a984b3ea8244dd1d262ebaf22d5127518fe53eeb2a935c935 |
| Prueba | d7b8ca5d43ba81bad38bda605568cd0d92af1405a0f1f38a032ed88db3fd68fc |
| Estado/bonificaciones | c7afafb8563609a42451164d4726374131b839ec6110b2264bb38c8847b652c9 |
| Después de comprar | 750fd5c12f98dc88fa6832994c6ebe7ce2ee307ad5ab48035560d48e41853aef |

![Compra](evidencias/G2_buy_crop.png) ![Prueba](evidencias/G2_trial_crop.png)

## Auditoría gráfica y nombre de acceso
`item.txp` de START (128×128, 4bpp, 16 colores, píxeles swizzled desde offset1040), SHA eacc3913b55094cc44f2b22cdbac7258185df49379d4f2ad3a96cac3aba6fef3. Ocho iconos de bonificación (celdas de32×16): fila y96: HP, SP, ATK, DEF; fila y112: INT, SPD, HIT, RES. Los ocho se observan en el modo alternativo de prueba. No confundir estos iconos dorados con los rótulos pequeños amarillos del panel de atributos. `sys6.txp` SHA 29453f944eb20163b86bbc306af4a5dd931d2549f12ab86e9cfed334385e3aa0 contiene un panel gráfico con Lv/HP/SP/Mv/Jm y otros rótulos japoneses; origen exacto de la totalidad de los indicadores pequeños todavía no demostrado. Se propone PV/PE/ATQ/DEF/INT/VEL/PRE/RES, pendiente contrastar nomenclatura y editar nativamente. La vista de prueba presenta también huecos libres como `( ada)`, dato a investigar.

`char.dat` 37008 bytes, 185 registros de200 bytes tras cabecera8. Registro 153 offset30608, nombre original ローゼンクイーン商会; traducción almacenada «Compañía Rosen Queen» con mezcla de códigos (Q 8270), se observa truncada a «Compañía Rosen Que» en el acceso del pueblo. SHA original char.dat 613444fd621f4e6af47b1844696c1c0236f0fbd1ac6259da91449a86e418910b; actual cc789a6f23e18b74890d9bd026e15b12d0594ac6602693f52db186aaf8afa02d. Falta determinar límite efectivo de la copia y resolver con formato nativo sin perder el nombre. No se modifica char.dat ni item.txp en esta tanda.

Pendientes: atlas, nombre de acceso, huecos de equipo, estadísticas, otros menús, 154 objetos, campaña/combate/DLC/guardado y audio; actualizar EXE ultraligero (sigue P32D). No merge main, no distribución ISO ni ELF.
