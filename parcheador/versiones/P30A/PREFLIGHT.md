# P30A — preflight 2026-12-06 (Lima)

Base Git comprobada: e48c033488f64319cc88191bd23ef2b51206d68b (P29A). No se modifica main ni se sustituye el parche acumulativo.

SHA-256 esperado de P30A (comunicado en el relevo; no verificado en esta sesión): ecd0984416987c578b380d610b9c6d21cd4817854334fec015f0190232ce15ab.

## Pruebas realmente ejecutadas
- Extracción de PPSSPP AppImage v1.20.4: código 0.
- AppRun --help y --version mediante Xvfb: versión v1.20.4, código 0.
- validar_p30a.py con ISO ausente: código 2, identity_verified=false, ready=false.
- validar_p30a.py con archivo de prueba incorrecto: código 2, identity_verified=false, ready=false. No se inició una ISO alternativa.
- Caso positivo y lanzamiento de P30A: no ejecutados; falta el binario.

La ISO P30A y QA_P30A.json del relevo no están montados. La búsqueda de ramas P30A no devolvió resultados. El README P29A indica que la reproducción exacta necesita el ZIP privado original, cuyos payloads no están publicados. No publicar materiales comerciales. El clon directo también falla por DNS; el conector GitHub sí permite leer y escribir.

## Criterios heredados (reportados, no verificados en ejecución)
Error 03 excluido por decisión del usuario. Gap o-p 1 px; advance=ancho útil+1 para letras de palabra; i left=0 advance=3, l left=0 advance=4; m ink=10 advance=11; límite reflow 352 px. START 708 grupos, 13 cambios, 4 filas ahorradas; SCRIPTPACK 18329 grupos, 1 cambio. No considerar estas cifras pruebas visuales.

## Reanudar
Recuperar la ISO exacta y QA_P30A.json, o el ZIP P29A privado más los cambios P30A reproducibles. Ejecutar:
```sh
python validar_p30a.py /ruta/P30A.iso --ppsspp /ruta/AppRun --launch
```
Usar perfil limpio de PPSSPP, sin estados incompatibles. Capturar patio inicial y Culotte, pares o-p e i/l, m, espacios entre palabras, signos y acentos, última línea y paginación. Medir gap y límites en captura nativa 480x272, registrar contexto, hash y resultado por caso. Verificar regresiones de otras letras y rutas de renderizado. Comparar con atlas inglés auténtico cuando esté disponible. No cerrar casos hasta observarlos.

Estado: BLOQUEADO POR ARTEFACTO AUSENTE; cero escenarios visuales P30A ejecutados. No se ha generado una P31A.
