# P32E — tipografía localizada en inventario y tienda

## Integración
Base P32D auténtica SHA256 9784afe4eeb34bb7057173795b4be08b0f4f7e210eb646d83ec777f4b24e36fa. Constructor CLI ejecutado localmente, fuente SHA256 af1fcf7fc99ec02ae15af07912d707431012bda409bf60c666c065e7d9a2e385.
Salida ISO e2384e034914e619745c0f5c445c9ec3c4519b6c756d62688d38a9cc289b68c1, EBOOT 98efd3dd274379b2fe2fc36354adc1add04e8cc387f68fce4015e3553a5a6f7c, 693428224 bytes. 205 bytes de EBOOT distintos, toda la ISO fuera de EBOOT idéntica byte a byte. Stub 272 bytes en 0x08bbc000, SHA256 4fb969da223e9ee19c5289eb2bbf07b3c11e96ee180a56e5d2a212c718f2540e. Región de 512 bytes comprobada cero en EBOOT y RAM de la sesión diagnóstica; no se certifica ocupación dinámica de todas las rutas.

Rastreo de 0x0885c074 en sesión diagnóstica independiente PPSSPP con CPU intérprete: anillo de 32 registros de RA, puntero, x, y, modo, escalas. El rastreador solo se inyectó en RAM de la sesión diagnóstica; no está en P32E. Inventario: RA 0x08855334 nombre lista y detalle, 0x08857300 descripción, 0x08850af0 y 0x08850b18 controles. Compra y venta: mismo RA de nombre 0x08855334, descripción 0x088573b8; 0x088583a8 rótulo de compra, 0x08859840 Libres. Menú tienda: 0x08857c50 título, 0x08857ca0 Comprar, 0x08857d04 Vender objetos, 0x08857d68 Encuesta, 0x0885785c rango. Se incluyen dos ramas alternativas de la rutina nativa de objetos (0x0885528c y 0x088552b4) halladas estáticamente, no observadas en esa prueba. 14 RA exactas, las 14 verificadas como retorno de JAL al wrapper 0x08826018. Modo 8, altura 14. Fallback preserva P32C y P32B, incluye diálogos (RA 0x08843ee4 observado excluido).

Reutilización de las rutas proporcionales P32B para ASCII, F0 40–4D y punto/dos puntos; ASCII espacio avanza 4, hueco interpalabra 5. Letras latinas de ancho completo 82 60–79 y 82 81–9A: tabla existente cotejada con los 52 glifos del atlas real (ancho tinta +1 y margen real); se elimina compensación extra de 1 solo en RA admitidas. Sin cambios en kis.dat, fuente, caracteres, traducciones ni atributos. No se modifica la ruta de glifos japoneses, iconos, dígitos y otros signos. El cambio a RAM del diagnóstico fue probado primero en compra/venta; la prueba siguiente arranca ISO recién construida, sin rastreador ni modificación de memoria.

## PPSSPP 1.20.4
Perfil separado, CPU JIT, OpenGL software, audio dummy, 480x272. Arranque, Seguir sin datos/retorno, título, Opciones, retorno, Jugar, diálogo inicial, omisión de escena, menú del patio, Objetos, selección de Cambio de rumbo y Caramelo curativo, regreso al patio, salida al pueblo, entrada a Rosen Queen, conversación con dependienta, menú tienda, compra y venta. Título RGB idéntico a histórico (PNG SHA256 092d5a47a965caa066dd2ff4cfd3ae7506bbd7cd8e44e4c1a460351f271ebbf8). Opciones RGB idéntico a P32B (PNG SHA256 c592b2f0e0f03d5128dc95dbae4c72ac339fb300aa99d8d2b6d1c1adb282781c). Diálogo visible sin nuevo fallo observado, no se afirma comparación exacta de todos los diálogos.
Compra real muñequera 30 Prica: saldo 300->270, huecos libres 250->249; objeto aparece en lista de venta por 15. Venta real: saldo 270->285, huecos libres 249->250, objeto desaparece. Prueba solo en partida temporal de QA. Log 0 coincidencias bad memory access y 314 invalid_volume; audio no probado, no se ha aislado el aviso ni comparado la misma secuencia con P32D.

## Medición nativa
Tinta = cualquier RGB diferente del fondo uniforme (235,225,216); intervalos de columnas consecutivas, hueco entre intervalos. Se excluyen cursor, iconos, borde, contador y precios. Inventario: Cambio de rumbo x38–141 (104 px), Caramelo curativo x38–155 (118 px), Recupera PV. x28–112 (85 px). P32D espacios de los ejemplos 15–16 px, P32E 5. Recuento:
| Pantalla | Texto | 1 px | 5 px |
|---|---|---:|---:|
| Inventario | Cambio de rumbo |10|2|
| Inventario | Caramelo curativo |14|1|
| Inventario | Recupera PV. |9|1|
| Compra | muñequera (incluye q 8291) |8|0|
| Compra | guantes musculosos |15|1|
| Compra | Aumenta la fuerza de ataque y el carisma. (q/y ancho completo) |26|7|
| Venta | Cambio de rumbo |10|2|
| Venta | Caramelo curativo |14|1|
| Total |8 ejemplos|106|15|

Recortes nativos sin reescalado:
| P32D | P32E |
|---|---|
| ![Cambio](evidencias/D_cambio.png) | ![Cambio](evidencias/E_cambio.png) |
| ![Guantes](evidencias/D_shop_guantes.png) | ![Guantes](evidencias/E_shop_guantes.png) |

Capturas completas (SHA256):
- E_inventory_caramelo.png: db0e449bd5f3266a2d47bbf85f2206b01ac0e93f0e0cf45c51c7e4567dde8e96
- E_shop_buy.png: e1c440e31216f7178286e68c307d30319e70352978234c5ddce10f104c764cca
- E_shop_sell.png: 6692cc9e70463e8c1f0ac4fd0a02cedfa371a027b0fee7d22dc391bb440d152d
- E_purchase_ok.png: bc1932bbdc616f21aafb9c664043ee768e1213adb53d776a374c550843c5db5a
- E_sale_ok.png: 79218a47e989f8d613aacef8f5593670118608b34193e119ec7d1776ddf60a79
- D_shop_buy.png: 4950999002b12d6417ee21c8395b0d6e657f65d10a593c2344b1b11bbd2cf4cd
- D_shop_sell.png: 5e27d521134dfa8fb7553a2ad7836707093220e33ed1eb9ca9f403eac15020c7
- E_dialog.png: e0d41ea805059dae59b63ba402aa67cfa15793c8bc8b3ef15f88456323c6aca1

## Límites
No se revisaron los 154 objetos en pantalla. Menú iglesia, equipamiento, otras tiendas, opciones de probar y equipar, etiquetas de confirmación de compra/venta (Compra/Venta y Aceptar/Salir) aún requieren revisión. Los rótulos gráficos de atributos están en inglés; la unidad 個 permanece junto a Libres: y el contador debe alinearse. Nombre de compañía truncado en el acceso del pueblo. Se preservan 43/130 cadenas EBOOT idénticas al maestro y 87 no exactas. No se certifica campaña, combate, audio, DLC ni guardado/carga con datos. P32E es candidata experimental; el parcheador ultraligero P32D no se ha reconstruido para P32E en esta tanda. No se distribuyen ROM/ELF ni se fusiona main.
