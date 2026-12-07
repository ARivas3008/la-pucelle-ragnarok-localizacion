# P30E — validación real del menú, 07/12/2026

La ISO japonesa PSN ya se encuentra completa. SHA256 original 304b5dc4c51b06abed312c2215215a55ec20326dea4adfd960f913790fd1dfc1. P29A reconstruida verificada f94fe3cda8066ef6be903bb30bb07ff6f9364f937a276ba62a4e5bf9179c5c26. P30B reconstruida idéntica al SHA histórico 00b7d5f9f42facde25efb9889363a43c3d681d9cd1df9674bc0d78645d1b539f. P30E íntegra SHA256 3b369763560606cf787b7c183f3cd869b779531a49d50ae2dd583c68f106ad02; 693428224 bytes. EBOOT P30E 8313592b53c6f49a12ff8da1bfd544de8f5ec8c136deb2721271c194edb915c7. Constructor publicado ejecutado sin modificar; restantes miembros ISO idénticos. El bloqueo de QA.md queda superado.

## Capturas reales
PPSSPP 1.20.4, OpenGL software, dos sesiones, ventana nativa 480x272. Capturas recortadas de la ventana X11 sin reescalado. Las dos imágenes aquí son recortes RGB de Opciones de x=[221,281), y=[203,218).

| P30B | P30E |
|---|---|
| ![P30B](evidencias/B_opciones.png) | ![P30E](evidencias/E_opciones.png) |

Medición de tinta: media RGB <200 en las filas y=[169,184), [186,201), [203,218); columnas x=[220,300). Intervalos inclusivos P30E:
- Jugar (cursor en Seguir): [225,231], [233,239], [241,247], [249,255], [257,261].
- Seguir: [225,231], [233,239], [241,247], [249,255], [257,258], [260,264].
- Opciones: [223,229], [231,237], [239,245], [247,248], [250,256], [258,264], [266,272], [274,279].

Los 16 huecos entre intervalos son exactamente 1 px. Comparación RGB exacta de la c: región x=[239,246), y=[203,218) idéntica en B y E. En P30B, i ocupa columnas 248–249 con umbral 200; en E 247–248. La palabra Opciones está anclada en c; O y p cambian su x como documentado. 

Navegación real: abre Opciones y Seguir (diálogo de carga sin datos); vuelve al menú. Arranque correcto, 0 coincidencias de "bad memory access" durante las comprobaciones del menú. No se ha comprobado Jugar completo ni diálogo Culotte en P30E; los menús interiores conservan sus métricas originales, no certificados aquí.

SHA256 capturas completas: B af640cc4f7a4abdda95fe1a34b53ea88e3c8ef695836116c80ac31b08db46215; E 58094ad7491a98a76559c8d6b8725057dc78a76320bbc22cd03441c631b3a4fc; E cursor Seguir 092d5a47a965caa066dd2ff4cfd3ae7506bbd7cd8e44e4c1a460351f271ebbf8; E panel Opciones 2df22ba84a380c700c6a1a44ea68844fcb4a687104e771de5ead7fce72c995ee; E carga e7dbd3bb0eae0498b6fe2d061fa498523c331ca0396a727c928d229ba0783a65. SHA256 recortes B 3441ae2ba40f10ee6c0948d515973b817ed55ca04be6438e1431b23d4140849b y E 69ca2ffe80763425bb51f5776fad3bfb540e3c95fbf87cc5a54298b8b0f849a0.

No se publican ISO ni ejecutables comerciales. Menú principal validado; candidata no definitiva.
