# P31D — acentos proporcionales en Opciones

Base P31C exacta, reproducida desde P29A y P30B autenticadas. Constructor ejecutado localmente; SHA256 del código fuente local bac60fd96513bed370fcb3e463eca201b76b3bd712c16374646f469ebcb43496. ISO salida a3e6cf88abda92854a88a95418aec6adb035dc0fe40e13ecaa4b1835f684aa2e, 693428224 bytes. EBOOT 2e2d6498a5c289cecaed1412eae1f73bbe443c8dc85289e7153b71d6050b87eb. Stub 100 bytes, 68 bytes distintos en EBOOT; igualdad byte a byte de toda la ISO fuera de EBOOT. Se conserva P31C, sus 130 cadenas y su atlas. El nuevo stub usa 0x08bbc480–0x08bbc4e3 (128 bytes de zona anterior comprobados a cero) y modifica la rama 0x08bbc54c. La región está dentro del segmento LOAD RWE. No se ha auditado exhaustivamente su ocupación dinámica fuera de las rutas probadas.

Ruta de menú heredada: si lead >= 123 se comprueba F0 y trail 40–4D, se aplican métricas extraídas del atlas real: x=pen-margen, avance=ancho+1, se mantienen los dos bytes del glifo. Otros leads y puntuación conservan fallback P31C. Los diálogos no cambian.

## PPSSPP 1.20.4 real
Dos sesiones a 480x272, OpenGL software, audio dummy, perfiles separados. Arranque, acceso a Seguir y retorno, menú inicial, acceso a Opciones comprobados. P31D: alternancia de animación aliada/enemiga a No, sistema rápida, movimiento rápido/máximo, texto rápida/máxima. Sin audio ni campaña completa. Cero coincidencias de bad memory access en los logs hasta estas pruebas. Título P31C y P31D idéntico RGB, SHA256 captura 092d5a47a965caa066dd2ff4cfd3ae7506bbd7cd8e44e4c1a460351f271ebbf8.

### Medición
Fondo uniforme RGB (235,225,216). Se considera tinta todo píxel RGB distinto del fondo, en recortes de palabras sin borde, cursor ni barras. Este método incluye el borde tenue de s (222,212,203), omitido por umbral media <200 de P31C. Intervalos inclusivos de columnas:

| Texto | P31D intervalos | Huecos 1 px |
|---|---|---:|
| Música | 318–324,326–332,334–340,342–343,345–351,353–359 | 5/5 |
| Sí aliado | 434–440,442–444 | 1/1 |
| Sí enemigo | 446–452,454–456 | 1/1 |
| rápida sistema | 427–431,433–439,441–447,449–450,452–458,460–466 | 5/5 |
| rápido movimiento | 388–392,394–400,402–408,410–411,413–419,421–427 | 5/5 |
| rápida texto | 428–432,434–440,442–448,450–451,453–459,461–467 | 5/5 |
| máximo movimiento | 388–394,396–402,404–410,412–413,415–421,423–429 | 5/5 |
| máxima texto | 428–434,436–442,444–450,452–453,455–461,463–469 | 5/5 |

32/32 huecos comprobados. P31C Música tenía ú/s unidos (327–340) y M/ú con 2 px; ambos Sí tenían 2 px. P31D Modo, Voz, Sonido conservan sus 10/10 huecos al umbral anterior. Solo á, í, ú observadas en estas palabras, las restantes once letras se verificaron métricamente, no visualmente.

| P31C | P31D |
|---|---|
| ![Música C](evidencias/C_musica.png) | ![Música D](evidencias/D_musica.png) |

Recortes de x=[317,365), y=[56,70), 48x14 RGB sin reescalado. SHA256 C 8417b1b8aee1641bcef411f1cc1f7d1a203f9f5d9815087eadbbf678b35ade32, D 8d78e7e6d5ff0b80ff2475580961f0503068f5f7dccc7ead5e5a0ed91414bd3e. Capturas completas P31C f46240835f8a78ea688a99247e7a20d500dc3886bde7b734529fec98d5498045, P31D 2e240148f845444de309793b967c74d8feafe7a1d0a2454b482e698741a038ae, variantes f79826799197c74efb04a977e101c318670f23b85ef7fa35e8f137c099fa1202, máximas 3daa8f4cb7ee5f066a0e64be20e8237fb9cbc520c01d09c61c04712856d527e3.

Pendiente: separación entre palabras (ASCII espacio aún avanza 15 px); signos, las 109 variantes compactas, combate, tiendas, DLC, pruebas de diálogos. No se publica ISO ni EBOOT ni se fusiona main.
