# P32BD — corrección exclusiva de Nivel + y ¡Reacción!
2026-12-29 (Lima). P32BC es la base exacta; el usuario aprobó los demás recursos y pidió rehacer solo estos dos carteles en HD y reducirlos después al tamaño nativo.

## Método
- Una misma familia vectorial DejaVu Serif Bold Italic para ambos carteles, seleccionada después de contrastar cinco variantes con los contornos del arte JP y la legibilidad a tamaño nativo. No es la fuente original exacta; es una aproximación óptica de la misma clase serif cursiva, negrita. No se usó IA generativa ni glifos bitmap de escalas distintas.
- Másteres HD a 16×: Nivel + 2512×480; ¡Reacción! 3040×512 (tira lógica continua, de 190×32 px). Cada texto se compone con una sola escala y línea base, avances de la misma familia con kerning, trazo y antialias calculados antes de la reducción. Espacio tipográfico antes del + reducido al 50% del espacio de fuente; no se alteran proporciones individuales.
- Nivel +: celda 157×30 px, contorno oscuro y transición blanco/azul de la paleta nativa. Caja de tinta [15,1,142,29], centrada en ambos ejes.
- ¡Reacción!: se mantiene el pergamino, marco y adornos. Fondo interior recuperado de píxeles japoneses de la misma paleta; solo región central de texto. El cartel resulta continuo al excluir el hueco transparente de 2 px del atlas. Desplazamiento óptico de 1,75 px a la izquierda para que la junta caiga entre las dos c, evitando cortar glifos. Acento de ó y ambos signos de exclamación visibles tras la cuantización.
- Paletas CLUT originales, 4bpp, índices, dimensiones, UVs y código ejecutable ajeno al atlas sin cambios. La imagen HD no aumenta el tamaño de las texturas de PSP.

## Integración y pruebas
- ISO: 21 miembros intactos; únicamente EBOOT.BIN (1118 bytes de píxeles, resto idéntico) y START_JP.LZS (solo sys7.txp; 35 recursos restantes byte a byte idénticos).
- DLC: las cuatro copias de sys7.txp tenían los gráficos de una versión anterior, pero la fuente japonesa es idéntica en los cinco conjuntos. Se modifica solo la región del cartel, sincronizada al mismo SHA-256 338512db77eca34e8cacb80bf146d678245abc7c0de018e9c996d29ee8257b7f; 35 recursos restantes de cada EDAT intactos. PARAM.PBP sin modificación.
- XDelta acumulativo directamente desde ISO JP PSN NPJH50201. 1655 ventanas decodificadas independientemente; 1651 ventanas de BC reutilizadas y solo 4 modificadas. Resultado byte a byte idéntico a BD.
- RAR extraído de forma independiente mediante libarchive y comparado byte a byte con los cuatro EDAT y PARAM.PBP.
- Se repitió la guardia de economía: 14 regiones JP y metadata de los cinco conjuntos conservadas, 10.120 pruebas sintéticas de precio, diez de aritmética de cartera, cuatro mutaciones rechazadas.
- Cada glifo conserva píxeles de tinta suficientes tras el muestreo, y no hay interpenetración de núcleos HD; los bordes y el hueco del atlas no se modifican. Evidencia: comparación de las texturas decodificadas a resolución nativa y sus maestros HD, no una captura de juego.
- Pendiente de validación visual in-game de los dos carteles y recorrido completo de tienda en PPSSPP; candidato experimental, no release definitivo.

## Entregables privados verificados
- [LaPucelle_P32BD_JP_ES_Experimental.xdelta](https://drive.google.com/file/d/1Egs8xIlZbSZtI70nP9EbnwFTWWrun39g/view?usp=drivesdk) 67.195.173 bytes; SHA-256 73f7c68109daaecf6eae0821174baac8595d04de8194821439da0d1d4acf94cb
- [LaPucelle_P32BD_DLC.rar](https://drive.google.com/file/d/1SzAdk9zJ0biBwdjnauOxHZ0N9auPCk2v/view?usp=drivesdk) 21.583.384 bytes; SHA-256 036fea25bce12810aae0ac108c06b70d6626972dd8bccea3a7a94a371af8942c
- [P32BD_MAESTROS_HD_Y_QA.zip](https://drive.google.com/file/d/1L8_N597foTuMaWKhoj3ly2sCUOhBADUb/view?usp=drivesdk) contiene PNG HD, PNG nativos, comparación y QA.
- [P32BD_Comparacion.png](https://drive.google.com/file/d/1REDrXHIfRNbGFLi3i8xyk89qzXT-HKXR/view?usp=drivesdk)
- SHA-256 ISO de partida JP: 304b5dc4c51b06abed312c2215215a55ec20326dea4adfd960f913790fd1dfc1. Resultado BD: 29d580cf0983cb2037f9556024e8b06f787b76c8aa9862914162282ac8e23ac4. No aplicar el XDelta a BC ni a una ISO en inglés.

## Reproducción
Requiere Python/Pillow 13.0.0, NumPy 2.3.5, SciPy 1.17.0, DejaVuSerif-BoldItalic.ttf (SHA-256 ed336a3d81f5a2d6a3d12c16dda400b28ba7304792254fc9e96c0d6835fbeab2), herramientas previas del repositorio y packer LZS. Los archivos de fuente del juego no se distribuyen en GitHub.
```sh
python render_hd.py JP.iso BC.iso EBOOT_JP_descifrado.bin scratch
python build_bd.py BC.iso JP.iso EBOOT_JP_descifrado.bin DLC_BC/ULJS00244 DLC_JP/ULJS00244 BD.iso scratch salida.rar QA_P32BD.json packer_lzs
python emit_bd.py JP.iso BC.xdelta BC.iso BD.iso QA_P32BD.json salida.xdelta prueba.iso
```
