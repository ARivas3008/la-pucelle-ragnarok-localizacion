# P31C — espaciado proporcional ASCII en Opciones

## Base y resultado
- P31B reconstruida: ISO SHA256 644145be514505c888ede0311af645d794ae69e59365c4a859520070a800ade1; EBOOT 9c91a32d7aa4aff1720ec74ea47fdc08344caa4c0d61072cdedb726fb694051b.
- P31C ISO SHA256 5ab93d1f5feaa70e2a8666586d08719339d0f14d41153bf8dbe101e92c7ded5e; EBOOT 5c4528c0f208b53068209f643358d2ea512ee460d2f4eeb4f26e52d26aadf435.
- 146 bytes de EBOOT modificados dentro del bloque 0x08bbc500–0x08bbc5ff. Stub SHA256 d4ce1ec060f08b137e92562d65350f083e5dbdff7a63b0d87ad1b3f35d553a00. Se preservan todos los textos de P31B y otros miembros de ISO al sustituir solo EBOOT. Sin nueva traducción ni reubicación de punteros.
- Se reemplaza la comprobación de tres retornos por dos intervalos (0x08846dec–0x08846e3c y 0x08898b3c–0x0889902c). Inspección estática: tres llamadas directas al wrapper 0x08826018 en el primer intervalo y veinte en el segundo. Otros retornos usan la ruta original P30B. No se afirma prueba exhaustiva de todos los llamadores indirectos.
- Se reconstruyó y ejecutó el algoritmo localmente, con los hashes anteriores. El CLI publicado reproduce ese algoritmo y agrega verificaciones; aún no se ha ejecutado tal cual descargado.

## PPSSPP 1.20.4
Dos sesiones independientes, OpenGL software, 480x272, perfiles limpios, audio dummy. Arranque, prólogo, menú principal y acceso a Opciones comprobados en B y C. No se probaron cambios de estados en C, retorno de Opciones, combate, DLC ni audio. Cero coincidencias de "bad memory access" durante las pruebas en ambas versiones.

| P31B | P31C |
|---|---|
| ![Modo anterior](evidencias/B_modo.png) | ![Modo proporcional](evidencias/C_modo.png) |

Recortes RGB originales de capturas nativas, x=[317,352), y=[39,53), sin reescalado. Umbral: media RGB <200; agrupación de columnas de tinta consecutivas, intervalos inclusivos. P31C:
- Modo: [318,324], [326,332], [334,340], [342,348] (3/3 huecos de 1 px); B: [318,345] unido.
- Voz: [318,324], [326,332], [334,340] (2/2); B: [318,338] unido.
- Sonido: [318,324], [326,332], [334,340], [342,343], [345,351], [353,359] (5/5); B: [318,338], [341,342], [346,359].
- Música: sigue irregular, ú y s unidos según este umbral. La ruta antigua añade +1 a x de dibujo para glifos de dos bytes; ASCII proporcional no añade ese desplazamiento. Los avances acentuados á, é, ó además conservan la excepción histórica. Resolver de forma localizada y medir; no declarar 100% tipográfico. Espacio entre palabras no modificado.
- Captura del menú inicial con cursor Seguir idéntica RGB completa entre B y C, SHA256 092d5a47a965caa066dd2ff4cfd3ae7506bbd7cd8e44e4c1a460351f271ebbf8.
- Capturas completas del panel: B 46672743a5aed4fdc374b53266c7f0e2e47d36ef6638685745e01fc7733798a3; C f46240835f8a78ea688a99247e7a20d500dc3886bde7b734529fec98d5498045.
- SHA256 recortes B 4f9b86828f54b005482486cb8a7ba0126a96c4f7e0f5bda121d692ce28dc0041; C 0ab8d3eda371ba0a1d45e60b765e6205c9515b269ed9d2c983b661baa7f58a8e.

Pendiente: compensación acentuada, espacios de palabras, traducciones compactadas (109), reubicación segura y pruebas de todas las interfaces. No se distribuyen ISO ni EBOOT comerciales; main intacta.
