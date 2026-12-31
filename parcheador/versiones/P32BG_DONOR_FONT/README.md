# P32BG — FontB y espaciado recuperados del XDelta A09AT de Disgaea 2

Base acumulativa P32BF, únicamente ISO japonesa ULJS00244, sin cambiar traducciones, nombres, diálogos, controles, precios, gráficos no tipográficos, vídeo ni audio. Candidata experimental, pendiente de prueba visual en Android/PSP.

## Método

- Donante: XDelta A09AT autentificado SHA-256 8328ffc85ba52788fe8d388cf1f2b42f67a6317ccb86549f746b18d2dfc1580c. Los rangos START y EBOOT están completos en instrucciones VCDIFF ADD; no se obtuvo ni recreó ISO de Disgaea 2.
- Se leen fontB.fnt, fontB.ftd y los dos atlas FontB 4bpp. 99 caracteres con tinta, 182 entradas codificadas incluyendo espacio y variantes ASCII/CP932/F0. Copia exacta de niveles de tinta de los glifos (rango 4bpp; el índice alfa intermedio 136 se representa como 135 en la CLUT receptora); no se redibujan letras. Los GID de La Pucelle, los píxeles ajenos y las paletas se preservan.
- Avances y clases del donante y las 4356 parejas de kerning de las 66 clases latinas se convierten a formato nativo LP (nibble = reducción + 3). El algoritmo de dibujo LP resta la reducción del par actual/siguiente; el de medición suma avances y resta la misma reducción. Se modifica el retorno de la rutina validada de selectores para llamar al medidor común, eliminando el antiguo +1 por carácter. Se ajustan los literales de avance conocidos de espacios, punto y dos puntos. Las rutas especiales y tamaños no nativos mantienen sus controles y fallback.
- El TALK de los 17 recursos de ISO y los cuatro DLC se conserva byte por byte: no se cambia la paginación aprobada en P32BF en este pase tipográfico. Una nueva optimización de líneas puede ser pertinente tras validar métricas visualmente.
- EBOOT: 2127 bytes modificados, con aislamiento comprobado; 21 miembros ISO no tocados. Solo START y EBOOT modificados. SCRIPTPACK idéntico. 4 EDAT validados tras extracción RAR independiente.

## QA

- 4356 parejas exactas comparadas con el XDelta y 4356 evaluadas vía simulación de la rutina MIPS de ancho. 397 opciones de TALK (145 ISO y 252 DLC) usan el medidor común, ninguna cae en fallback en esta muestra real; máximo 217 px.
- 38 100 filas ISO, 37 753 medibles; 6992 filas DLC, 6819 medibles. Cero nuevos desbordamientos medidos por el auditor de cuadros ordinarios (520 filas no medibles por contener controles/símbolos). No certifica las rutas especiales y los textos de desplazamiento.
- Comparación raster offline con los glifos/avances de cada versión; no es captura de PPSSPP. Primera frase 302 a 242 px, segunda 328 a 264 px. El modelo de vista previa aplica parejas reales, mientras el auditor de límites conserva cota conservadora.
- VCDIFF directo original -> P32BG reconstruido de forma independiente, 1655 ventanas. ISO resultante SHA-256 3e170424c9a9b9893e6152c33638646f15bf5029995dd7eba064ea2d5999a46f.
- PPSSPP 1.20.4 Linux: log Booted correcto; pendiente observar diálogos, opciones, menús, resolución no nativa y activación DLC en una partida normal. No se afirma haber probado la economía ni todas las escenas visualmente en esta versión.
- La biblioteca no admitió los archivos por cuota. Drive confirmó SHA-256 del XDelta y RAR. Enlace privado a entregas: [XDelta](https://drive.google.com/file/d/1Y1hTC8s35G15DihIMKiGdraLZfl_SIb2/view), [RAR](https://drive.google.com/file/d/1jnshZ52ADbq1Lu4mHGJid_4IyyCwu5vw/view), [comparativa](https://drive.google.com/file/d/1iz-67Mqi20tgBXJdjKTEqVuZI7wQU07Z/view). No publicar ISO ni fuentes extraídas.

## Reconstrucción

Ejecutar en workspace privado con fuentes P32BF, JP ISO, 4 DLC BF, 4 DLC JP, el xdelta A09AT privado autenticado y el compresor LZS compatible.
```
python build_bg.py bf.iso jp.iso BF_DLC JP_DLC A09AT.xdelta bg.iso out out/DLC.rar out/QA.json packer
python emit_bg.py jp.iso P32BF.xdelta bf.iso bg.iso out/QA.json out/P32BG.xdelta out/decoded.iso
python verify_bg.py bf.iso bg.iso BF_DLC out/ULJS00244 A09AT.xdelta out/QA.json
```
La prueba de arranque es independiente; el QA de esta entrega contiene el resultado observado. Aplicar el parche directo a JP original, sustituir cuatro EDAT y cargar partida normal (sin savestate).
