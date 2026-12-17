# P32AL piloto — relevo técnico del 17-12-2026

**No es una candidata jugable ni sustituye P32AJ. release_allowed=false.**

## Base y recuperación

- P32AJ: commit 5f765e70d3c193c5e5980acf835654ab9b3b94d8. Se leyó README, AGENTS, instrucciones, desarrollo y glosario.
- ISO JP local: 596967424 bytes; SHA-256 304b5dc4c51b06abed312c2215215a55ec20326dea4adfd960f913790fd1dfc1 (medido).
- ISO P32AJ destino histórico: 14cd96fceb36f90f3341c479d751e2caeed3c2bbecbd52e153bf9235090e2b1e; EBOOT histórico 86f0ae3713933cc64fe43564944cba5d4bbe763124c12047962c6858a6a83a0d. No se reconstruyeron localmente en este turno.
- P32AK: búsqueda específica de ramas y commits sin resultados; no se recuperó su fuente ni su delta. No se afirma que no exista fuera de GitHub.
- Se obtuvo el blob P32AI/payload/ISO.gz 892af28ede8b9ed483c8935a8e2716cd4442798b mediante la conexión GitHub. Se descomprimió y analizó en el entorno del conector: LPCOPY03, 3319835 bytes descomprimidos, 32426 operaciones, 716703744 bytes de destino. Las seis preimágenes completas se resolvieron desde datos literales/copia de destino (sin datos desconocidos de origen). P32AJ/fix.py modifica seis bytes a partir del offset EBOOT 762392, sin afectar esta tabla.
- La red del contenedor local no resuelve github.com; no se transfirió el payload completo al contenedor. xdelta3 tampoco está instalado. La reconstrucción/decodificación del piloto queda bloqueada.

## Lote binario verificado estáticamente

EBOOT LBA histórico 345527, offset relativo 709232, seis ranuras contiguas de 23 bytes (138 bytes). Se conservaron posición, longitud y terminación NUL; no se modifican instrucciones ni identificadores. El cambio real de los 138 bytes se probó contra las preimágenes recuperadas: 99 bytes distintos. Tres preimágenes inválidas se rechazaron en la prueba unitaria.

| Offset EBOOT | JP | Etiqueta piloto | Bytes ASCII |
|---:|---|---|---:|
|709232|大通りへ|Calle principal|15|
|709255|孤児院へ|Orfanato|8|
|709278|聖女会大聖堂前へ|Frente a la catedral|19|
|709301|うどん屋やませみへ|Udon Yamasemi|13|
|709324|ローゼンクイーン商会へ|Comercio Rosenqueen|19|
|709347|ワールドマップへ|Mapa del mundo|14|

Se cotejó el corpus local y el guion canónico (62227 Mapa del mundo, 62234 Orfanato, 63439 Catedral de la Santa Doncella). Las variantes compactas son decisiones de presentación provisionales; no se modifica el maestro ni se certifica su anchura real. La preposición japonesa indica destino; las etiquetas se presentan como nombres bajo una pregunta de destino. La pregunta y las dimensiones quedan pendientes.

## Referencias Disgaea 2

- V92-P03 c5f185dc47f4dce18d26b4264f605fd03ef45c76: medida FontB y paginación experimental.
- V92-P04: rom_hacking/v92_p04/apply_layout.py recuperado desde V92-P06; no copiar el límite provisional 272 px, ni las direcciones.
- V92-P06 19f024ce7315d986312fb258aa509352dcffb504: 117 textos únicos, 1514 registros reinsertados; QA estática, no certificación runtime.
- RC12Q 2c51ab11ae18cd5ac67adb3d3e6900f0d20c01c2: prueba visual parcial de título y opciones.
- RC12R 6ecb0ff9529dd108e4c5df8de1032559d34be2c0: tablas de NPC, fuente candidata; faltaba prueba runtime.
- RC12U 776d86e45dbe1e20c106114d474ade6e680a3837: avance ancho de tinta + 1, tratamiento especial del espacio; QA parcial.
- RC12V cf10108ee2ed0a60a08f4e0219f43de46c5995bb: perfil por filas, distancia entre contornos; solo ruta genérica FontB persistente.

En La Pucelle P32AH se documentan 13924 parejas de códigos y tres hooks proporcionales; P32AI conserva el trabajo tipográfico anterior. No se alteran estos datos en el piloto. El motor histórico talk_p15.py usa límites por cantidad de caracteres (25/28/32) y mantiene los controles de flujo. El cambio de medición debe sustituir el límite de caracteres por el avance real y respetar los límites de búfer y el estado nativo de cada página; no retirar resets o escalas sin medir. El tamaño de los cuadros debe medirse por contexto de renderizado y no extrapolarse desde Disgaea 2.

## Reproducción

Desde la rama, Python 3.11+ y xdelta3 en PATH:
```sh
python parcheador/versiones/P32AL_PILOTO/build.py --selftest
python parcheador/versiones/P32AL_PILOTO/build.py original_jp.iso LaPucelle_P32AL_PILOTO_JP_ES.xdelta > QA_local.json
```
El constructor exige SHA original, reconstruye P32AJ desde su delta, comprueba SHA ISO/EBOOT y las tres rutas DL_ES_, verifica preimagen exacta, escribe únicamente los seis registros, crea XDelta desde el original y exige decodificación y SHA idéntico antes de copiarlo a la salida. No requiere DLC, no publica ISO, no cambia ID de guardado. Esta ruta completa no se ha ejecutado aquí; no distribuir sin QA.

Código build.py: blob 8793b9c48b297c0da7a2145914a190614cdc832c; SHA-256 aa453d6529f98caeaac667fb1502a8bb27bfad41d973e5ba7315b5bdc6de0048, cotejado con archivo local. Prueba unitaria: PASS: 6 records, 138 bytes, 3 rejected invalid preimages.

## PPSSPP y alcance pendiente

AppImage local PPSSPP 1.20.4: SHA-256 661c098e6b7f7610171a57b7c533ce8bba6f2312b71e76d61e850461973eba21. Extracción y --help correctos. Intento de arranque de ISO JP de control con Xvfb/OpenGL software/SDL dummy: fallo de inicialización SDL "x11 not available"; sin captura ni arranque certificado. Android no ejecutado. No se afirma una prueba visual del piloto.

Pendientes: recuperar P32AK exacta; reconstrucción y hash de destino, XDelta real y arranque; pregunta y cuadro de desplazamiento; trazado MIPS de rutas tipográficas y medición/renderizado compartidos; tutoriales talk00/0x1B, diálogos, presentaciones script01/0x32, omitir escena, título/opciones, NPC, combate y menús; residuos JP completos; gráficos históricos exactos y QA campaña. No se modificaron gráficos ni se usó IA generativa. Sin merge a main y sin etiquetar release.
