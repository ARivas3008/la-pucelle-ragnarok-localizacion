# P30C — Espaciado del menú inicial

Base P30B SHA256 00b7d5f9f42facde25efb9889363a43c3d681d9cd1df9674bc0d78645d1b539f.
ISO P30C SHA256 70c96d07a30bd2c7a7e4da8ab9a2c18b46e2d1c10ff4d2b8297c8b307d618e13.

EBOOT contiene Jugar, Seguir y Opciones en ASCII; el renderizador establece avance fijo 7 px para ASCII. El hook de P30B solo aplica avance proporcional en otro contexto. P30C intercepta 0x0885c3dc y discrimina el retorno guardado: 0x08846dec, 0x08846e14 y 0x08846e3c. Convierte letras ASCII de esas tres llamadas a códigos CP932 anchos y reutiliza la ruta de métricas P30B. Otros llamadores siguen por el hook original. El stub ocupa 136 bytes de una región que estaba a cero; 77 bytes del EBOOT cambian. Todos los demás miembros ISO cotejados idénticos. No se modifica texto ni atlas. EBOOT anterior 46feee10685331ffa8fe8a0a7f1d4b42a00bf1859f42548c6b81c9f67b0115bc, posterior fa1f8e908e0e5fcf208beee243abf20d7998bbf10fa3bc48e9312f63cf1cb396.

## PPSSPP 1.20.4, OpenGL software, 960x544

| P30B | P30C |
|---|---|
| ![P30B](evidencias/B_ci.png) | ![P30C](evidencias/C_ci.png) |

Recorte de x=[473,529), y=[407,434) de capturas reales; convertido a gris y cuantizado a 8 tonos solo para publicación. Sin reescalado ni retoque de posiciones. Las capturas completas permanecen locales.

Medición en Opciones, columnas de tinta gris <65 a 2x: c→i pasa de 8 a 5 columnas libres, i→o de 7 a 3. Algunos otros espacios aumentan; no se certifica todavía 1 px exacto para todas las parejas. La palabra entra en el cuadro, sin corte.

- Arranque y menú principal: OK.
- Seguir: abre diálogo de carga sin datos; retorno al menú OK.
- Opciones: abre configuración; retorno OK. El panel interior conserva sus propios problemas tipográficos, no se ha corregido.
- Jugar: selección y transición observadas; falta certificar partida y Culotte en P30C.
- Registro: 0 coincidencias de bad memory access hasta esta comprobación.

SHA256 capturas completas: B 2a03793bc38a8f2e7387eb94d051b60462b3847f926c79b57bbb92ea271abde7; C 1348cca01c248aecf1821eea4c6c4e1f9a845da685b6dacca68a0eec49a09dfa; panel opciones f8aa0930c67ffc0fe7ec6b7ef477950abda2996fd55d884c466b9e37f5acf7e8.
No publicar ISO. No promover a main hasta completar regresiones.
