# P32O — integración y arranque PPSSPP (2026-12-10)

Se reutiliza el delta P32N autenticado, sin modificar su tipografía (26 px), los nombres ni el ancho variable.

## Pruebas ejecutadas
- SHA256 delta: 85e4a701442249d0c1739653dcd83a316f033990915b190dc79352262ee21144 (1494035 bytes).
- ISO original JP PSN SHA256 304b5dc4c51b06abed312c2215215a55ec20326dea4adfd960f913790fd1dfc1.
- Reaplicación: 17 grupos / 19 bloques, verificación SHA256 de origen y destino de cada bloque, offsets y límites de píxeles, índice NISPACK intacto, comparación del resto de ANMPACK, relectura de ISO.
- ISO de laboratorio 596967424 bytes, SHA256 74db622a4d07efbdf0ff8523e6acb0e4b1bc7e2aeef25de5bb4e0bc7c40e74ff, coincide con P32N.
- Instalador autónomo local con biblioteca estándar Python: segunda generación por CLI, exit code 0; mismo SHA256, comparación byte por byte fuera de ANMPACK.
- PPSSPP SDL 1.20.4, Xvfb 960×544, OpenGL software. Primer arranque falló al inicializar PulseAudio por entorno. Tras cambiar el .env de una copia extraída del AppImage a SDL_AUDIODRIVER=dummy, arranque real correcto. El log registra “PPSSPP v1.20.4” y “Booted .../P32N_lab.iso”. Ventana identificada como NPJH50201. Captura real de la introducción “NIPPON ICHI SOFTWARE Presents” entregada localmente.

## Límites
No se alcanzó ninguna entrada de localización ni se comprobó la animación de placas, transparencia de índices en todos los bancos, o recortes parciales en pantalla. No se certifica estabilidad integral. Diez nombres siguen provisionales. La ISO de laboratorio parte de JP original y no contiene la traducción acumulativa P32G/P32H. Se buscaron artefactos de esas bases sin recuperarlos; no se declara una integración acumulativa ni se rebajan hashes. El aplicador P32N permite P32G autenticada (SHA256 928c8385e6c74268fc4752275556c1237ecba3375308f6033c5add585bdcde09) y comprueba cada bloque antes de escribir; pendiente ejecutar sobre esa base. No se publica ISO comercial. No merge a main.
