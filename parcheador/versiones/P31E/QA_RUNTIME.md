# P31E — espacios entre palabras de Opciones

## Integración
Base P31D exacta a3e6cf88abda92854a88a95418aec6adb035dc0fe40e13ecaa4b1835f684aa2e. ISO P31E 693428224 bytes, SHA256 13f016416b03db88338d0b5fdef5ec8376bc831301333a8ab10b5f3f1ec50172. EBOOT 4f3dde7a14504c57ded76363016d5d361476cb30708d56faff9d23ded07b140d. 41 bytes EBOOT distintos, 44 bytes stub en 0x08bbc400–0x08bbc42b; zona de 128 bytes comprobada cero. Hook 0x0885c124, rango RA de Opciones 0x08898b3c–0x0889902c. Se reproduce mtc1 en delay slot y cvt.s.w en el fallback, regresando a 0x0885c12c para otros llamadores. En el panel se suma 4 px al pen para cada ASCII 0x20, frente a 15 px anteriores. Decisión tipográfica: hueco entre palabras 5 px, distinto de 1 px intrapalabra. No cambia los textos, atlas ni otros bytes de ISO. Se ejecutó constructor, se ajustó importación para estructura GitHub y se volvió a ejecutar; SHA ISO reproducido. SHA256 fuente final 8c1d18243b10a3eeaac00f27bed951904d136f39b398229221777cebbe0f39ca.

## Pruebas PPSSPP reales
PPSSPP 1.20.4, 480x272, OpenGL software, perfil separado, audio dummy. Se comprobó prólogo, título, panel, cursor A/B, animaciones Sí/No, sistema rápida, movimiento y texto rápida/máxima, retorno a título. Se observó Jugar seleccionado y transición iniciada, no se certifica partida ni diálogos. Cero coincidencias bad memory access durante las pruebas. Título con cursor Seguir RGB idéntico P31C/P31D/P31E; SHA256 092d5a47a965caa066dd2ff4cfd3ae7506bbd7cd8e44e4c1a460351f271ebbf8.

### Medición
Fondo RGB (235,225,216), tinta = cualquier píxel diferente del fondo. Intervalos inclusivos de columnas. En las tres etiquetas medidas hay 26 huecos intrapalabra (10+8+8) y 5 huecos interpalabra (3+1+1). P31E conserva los 26/26 huecos internos de 1 px y reduce los 5/5 espacios interpalabra de 16 a 5 px. Música: otros 5/5 huecos internos de 1 px conservados, 31/31 en total para las cuatro etiquetas medidas.

| Texto | P31D huecos entre palabras | P31E |
|---|---|---|
| Modo del cursor A | 16,16,16 | 5,5,5 |
| Voz escenas | 16 | 5 |
| Voz combate | 16 | 5 |

P31E Modo del cursor A intervalos: 318–324,326–332,334–340,342–348,354–360,362–368,370–372,378–384,386–392,394–398,400–406,408–414,416–420,426–432. Longitud de tinta de inicio a fin 148 px en D frente a 115 en E. P31E Voz escenas y Voz combate: 318–324,326–332,334–340,346–352,354–360,362–368,370–376,378–384,386–392,394–400.

| P31D | P31E |
|---|---|
| ![D](evidencias/D_wordgap.png) | ![E](evidencias/E_wordgap.png) |

Recortes originales x=[317,385), y=[39,53), 68x14 RGB, sin reescalar. SHA D 890d5fb07f0382c4b55ecab547ca409bcb773b0855542488c96848630751f9f2; E 82d20c589c7982da07f7102dc61d477a16448c81688358f0ae6178bdda1b49f4. Capturas completas locales E_options.png SHA256 473420cc9b66020b0cc0350f100a9fe031e2961fac1f24959589ff335c593519; E_variant.png 801690c952d0a23365865893855c71a4224a9b63144812a738868057e559d3cf; E_maximum.png 9e51d1d2fe0a52299ffdfef650341a3e354840d7f5cc95accec4ddc748941c2f; E_exit.png 03bece32692c119a2103dc0d61b0500e16ed21e3c722368f208bc175f413745d.

## Pendientes y límites
No se han auditado todos los llamadores no incluidos ni ocupación dinámica de zona nueva. Falta probar diálogos para verificar fallback del hook global. Las 109 variantes adaptadas permanecen, no se reubican punteros ni se amplían slots. Puntuación, otras interfaces y DLC pendientes. No se certifica espaciado exhaustivo de cada glifo ni separación después de signos. Sin publicación de ROM/ELF ni merge a main.
