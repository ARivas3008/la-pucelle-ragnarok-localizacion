# P30E — separación de tinta 1 px en menú inicial

Estado: ejecutable real parcheado y verificado estáticamente, NO ISO completa, NO validación visual.

## Recuperación y alcance
ZIP privado P29A recuperado. Se descomprimió parcialmente la ISO japonesa truncada (553767234 bytes de los 596967424 esperados, fin DEFLATE ausente). Se verificó SHA del delta ISO P29A y se reconstruyeron sus intervalos disponibles. Faltan 43071166 bytes de destino, todos en BGPACK.DAT; NO se trata de una ISO íntegra. EBOOT, START y SCRIPTPACK no intersectan esos intervalos. Se reprodujeron métricas P30A y m de P30B sobre EBOOT P29A; SHA del EBOOT P30B resultante coincide exactamente con QA_MENU.md de P30C: 46feee10685331ffa8fe8a0a7f1d4b42a00bf1859f42548c6b81c9f67b0115bc. Se midieron las 52 letras ASCII nativas de FontB; sus GID no intersectan las modificaciones anchas P30A/P30B. Huella concatenada de matrices alfa: 01d2d9df181d2aed746bf7b16afeb60793d6a5d8a78a0abfe6a2d027d44fff58.

## Implementación
Base ISO exigida por constructor: P30B exacta (00b7d5f9f42facde25efb9889363a43c3d681d9cd1df9674bc0d78645d1b539f). Conserva P30D como historia, no usa su hook. Se conserva el ASCII nativo y no se modifica atlas ni texto. Para tres llamadas concretas del menú: x de dibujo = pen - margen de tinta; avance = ancho de tinta + 1. Los demás llamadores siguen hook P30B. i nativa: margen izquierdo 2, ancho 2, avance anterior fijo 7, nuevo 3. r: margen 1, ancho 5, avance 6. Letras ordinarias del menú: ancho 7, avance 8.

Anclaje c: avance original Op = 14; avance nuevo Op = 16. Se ajusta origen Opciones en -2 px; c queda exactamente en 14 px relativos al origen original, O se desplaza -2 y p -1 en el modelo. Esta es una decisión para satisfacer a la vez gap 1 y c fija; debe comprobarse visualmente. No se promete posición inalterada de O/p.

- EBOOT resultante SHA256: 8313592b53c6f49a12ff8da1bfd544de8f5ec8c136deb2721271c194edb915c7.
- 149 bytes distintos, únicamente hook, stub y anclaje; stub 248 bytes, SHA256 b4035e37ca5c953baa6e0f4a59b4ed642e906f62ba5f14f47ff60a795b3908d3.
- Pruebas ejecutadas: python test_menu.py, 3 tests OK; 1280 casos de despacho, 16 pares de letras con un píxel de separación en modelo, c anclada.
- Jugar 4/4, Seguir 5/5, Opciones 7/7 pares en el modelo estático.
- Se intentó ejecutar el probe de referencia con EBOOT P30B en PPSSPP v1.20.4; permaneció en Now Loading y registró accesos a memoria inválidos. Se detuvo. Dado que BGPACK está incompleto, no se atribuye ese fallo a P30E y no se ejecutó probe P30E. No hay captura válida de menú P30E, ni SHA de ISO P30E, ni certificación de regresiones.
- No se publican ISO, atlas ni ejecutable comercial.

## Aplicación
Desde esta carpeta, con P30B íntegra y dependencias P29A disponibles:
```sh
python test_menu.py
python build_p30e.py /ruta/P30B.iso /ruta/P30E.iso --helpers ../P29A/p27/dependencias
```
Verificar menú 480x272, gaps de tinta, anclaje c, navegación y regresión de diálogos. No fusionar main hasta validar.
