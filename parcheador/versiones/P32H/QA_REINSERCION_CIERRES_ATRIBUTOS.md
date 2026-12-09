# P32H — reinserción binaria conjunta (laboratorio JP)
 
Se generó y ejecutó una ISO de laboratorio real a partir de JP SHA256 304b5dc4c51b06abed312c2215215a55ec20326dea4adfd960f913790fd1dfc1. Resultado SHA256 aff3d200a9f7a85ba532fdea1d46b00c7c51e65ff123aa8459b7607adc669ba3, 602023936 bytes. No es la acumulativa P32H.
 
- ANMPACK.DAT: 14 diseños de cierre, 22 apariciones en 22 miembros, 338/360 restantes idénticos; índice y tamaño del paquete intactos. SHA anterior bf407acc05a543a506c59292af7fdbbfd81caaebd81e8f1a8aaae55f38de8f57, SHA nueva 9ca58522c22d61ac76f2529e7f58eb3b55445a61f742336e3ed7e948d2ef83f4. Se cuantificó en RGBA premultiplicado a CLUT 4bpp, reservando índices 2, 13, 14 del banco 0 para negro con alfa 64/160 y gris 112 alfa 224; ninguno era usado por los ornamentos, restantes bancos conservados. Se comprobó decodificación y aislamiento de cada bloque.
- START_JP.LZS: item.txp SHA 5a3eda459d4d3e5bb8e8b960b0ef7c5a33413ed70fc1dc4cf805e4e6e18b088e, 230 bytes/333 píxeles, otros 35/36 miembros idénticos, paquete +1 byte.
- 21/23 archivos ISO restantes idénticos; EBOOT intacto.
- PPSSPP 1.20.4: log Booted, escena de introducción visible. No se alcanzó cierre ni panel de atributos; audio no verificado. No afirmar validación de escena o de acumulativa.
- Las 16 tarjetas de inicio NO se modificaron: fondos limpios no recuperados, se respeta instrucción del usuario de no reconstruirlos. BGPACK y mapa intactos. DLC no modificados.
 
Reproducción: con prepare_closures_native.py, original.iso, P32H_capas_capitulos_sin_fondo.zip y P32H_titulos_integrados_fin_borde_negro.zip se genera closures_delta.json (SHA256 a8a386e71f572277b44e3ea4c72c69882d472ecaf2e194f0695f98ad166e76d5). El archivo de arte aprobado SHA256 f3d4420775be36da2e5a66150ad991890d714235e03686b63068c392115fd5e3. El ZIP local entregado P32H_reinsercion_binaria_cierres_atributos.zip SHA256 217886c09a8c701e0b892db26e4dff0b74309247673a9cd49c202c8c27af19ad contiene los deltas y aplicador sin dependencias; no se distribuyen ISO ni recursos comerciales completos.
 
`python build_combined.py P32G.iso P32H.iso` exige P32G SHA256 928c8385e6c74268fc4752275556c1237ecba3375308f6033c5add585bdcde09 y hashes originales de todos los bloques; si no coinciden, aborta sin salida. Para repetir solo el laboratorio: `python build_combined.py original.iso P32H_laboratorio.iso --laboratorio`. Prueba negativa de modo producción con JP: rechazado. P32G exacta no recuperada, por lo que ejecución acumulativa pendiente. No merge a main.
