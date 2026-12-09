# P32F — confirmaciones y contador de tienda

## Integración
Se reconstruyó P32D desde el delta ultraligero autenticado y se ejecutó el constructor P32E, con SHA-256 de ISO e2384e034914e619745c0f5c445c9ec3c4519b6c756d62688d38a9cc289b68c1 exacto. P32F ISO SHA-256 863321fa9ca44f0912e9fe014785403e3d9daf6a58a78e5042f447c456601969; EBOOT ce170516e816716545d0d89efb08007ffa1587ef98b98b94557e5bab31fe62b1. 188 bytes distintos del EBOOT; todos los demás bytes de la ISO idénticos, tamaño 693428224. El constructor local se ejecutó; el publicado añade una línea de ruta para importar el constructor hermano P32E desde la estructura del repositorio (no se volvió a ejecutar esa variante por separado).

Banco [785040,785084) 44/44 bytes, tres cadenas NUL sin relleno individual; cuatro referencias directas comprobadas, ningún puntero absoluto encontrado. Compra 785040, Venta 785057, Sí/No 785073. Se sustituyen los textos provisionales " - Compra", " - Venta", "○Aceptar/×Salir" por "Confirmar compra", "Confirmar venta", "○Sí/×No"; decisión de redacción por el contexto de confirmación, no tres coincidencias nuevas certificadas con el maestro de 130 variantes. Las funciones y botones de transacción no cambian. Se añaden cuatro retornos RA 0x08858c68, 0x08858c90, 0x08858f24 y 0x08858f4c al filtro del despachador de P32E. Nuevo stub 304 bytes, SHA256 69948012819f6e29486337ddd604209bd92b41cbb592fb55fd7e093ff91c53e4, cabe en región preexistente de 512 bytes. Se centran títulos x184/187 y controles x197. Unidad 個 en 785104–785107 se convierte en cadena vacía; posición x del número cambia 427→444. Se conservan el marco, el cálculo de capacidad, el formato de dígitos, los recursos y las traducciones de objetos.

## PPSSPP 1.20.4
Perfil nuevo, ISO construida, 480x272, OpenGL software, SDL audio dummy. Arranque, título, entrada de Seguir sin datos y retorno, Opciones, partida nueva, diálogo y omisión, iglesia, patio, pueblo y Rosen Queen. Opciones RGB idéntica a P32E, PNG SHA256 c592b2f0e0f03d5128dc95dbae4c72ac339fb300aa99d8d2b6d1c1adb282781c. Se probó compra y venta de muñequera: cancelar compra preserva saldo 300 y huecos 250; confirmar compra por 30 deja 270 y 249; cancelar venta preserva saldo 270 y 249 y captura RGB idéntica a la anterior; confirmar venta por 15 deja 285 y 250, el objeto desaparece de la lista. El contador no presenta 個 y se alinea con el saldo. No se modifica el inventario inicial.

Medición RGB contra fondo (235,225,216): Confirmar compra x184–295, 13 huecos internos de 1 px y 1 interpalabra de 5; Confirmar venta x187–292, 12 huecos internos de 1 px y 1 interpalabra de 5. Total 25/25 y 2/2. No se cuentan los iconos ni la barra inclinada como letras. Ambas etiquetas centradas en panel x166–314. Evidencias recortadas nativas.

Capturas completas SHA256:
- Confirmación compra baebc7ca3397397a65d0bd8c1387ec52c5b4be42b8abfe837c238993c1810ef0
- Confirmación venta 65f9c4b97268fd339de89717c983f3eb4a6a37d3dfc619f76e84c95eb65082e3
- Compra inicial e8d244aafb52a6f754c90fe16f78b1c3e999b0f075bd4d7d5df47c66ed3abf70
- Compra realizada ffa72e44fdacd62eacd6d1ac5bfb02af8f5b3697ce53dcd14bc30b4067f94e8b
- Venta realizada e457e92e4f49134037805afe8e8283b140e8742cc31ee9210c77ae00e97ef7d4
- Cancelación venta fbad72690124a8920f1c9a0eed6ebc8a8e0886420ec5ff4ca070dd4524f09b4b

Log sin coincidencias bad memory access; 424 coincidencias invalid_volume al terminar medición. Audio no certificado. Se identifican aún rótulos Lv, Hp, Atk, Def, Hit, Mv, Sp, Int, Spd, Res, encabezado Compra/Pr. y nombre de acceso Compañía Rosen Que truncado. No corregidos en esta tanda. Pendientes equipamiento, combate, restantes tiendas, 154 objetos en pantalla, DLC, guardado/carga y parcheador P32F. No se afirma validación integral, no se distribuye ISO/ELF ni se fusiona main.
