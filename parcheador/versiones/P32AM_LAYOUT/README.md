# P32AM — Layout experimental ISO JP→ES (20-12-2026)

**NO es la corrección completa ni una release. runtime_verified=false; release_allowed=false.**

Base P32AJ reconstruida desde el ISO JP original y el delta P32AI, con SHA-256 exacto.
En la referencia Disgaea 2 se revisaron RC12U/RC12V y V92-P04: espacio específico, avance de tinta, kerning óptico, paginación por píxeles. No se trasladaron offsets o dimensiones de Disgaea.

## Implementado en el candidato

- Tres cambios de flujo MIPS en las rutas fallback de FontB. Las rutas de tamaño nativo (s7=8, fp=14) que no coinciden con las listas de direcciones pasan a las rutinas históricas de métricas ASCII (3900084), espacio de 4 píxeles (3900212) y kerning (3903376, tras los filtros de código y control existentes). Se conservan las demás escalas, el tratamiento de iconos y saltos especiales, las rutas históricas y las guardas DLC ES. Esto es análisis estático de instrucciones, no prueba de funcionamiento.
- 6 destinos del piloto P32AL realmente insertados, 7 entradas de mapa cotejadas con coincidencia exacta JP en mapinfo.dat original y propuestas del CSV canónico (IDs en MAP_SLOTS), y 1 confirmación Sí junto a No. Las etiquetas siguen provisionales hasta verificación visual.
- Se ejecutó el auditor/reflujo conservador en 17 TALK, 27.348 grupos y 145 elecciones. 4.197 grupos con delimitación de reset fueron candidatos. No se aplicaron redistribuciones: ninguna modificación satisfizo el criterio en los casos evaluados. La geometría de 280 px es solo una hipótesis de diagnóstico; el límite de 64 bytes sigue intacto. No afirmar aumento de ancho ni eliminación de paginaciones.
- ISO: únicamente EBOOT.BIN cambió, 226 bytes distintos respecto a P32AJ; 22 miembros ajenos exactos. Todos los START, SCRIPT, fuentes y atlas se conservaron. Ningún DLC modificado, ningún gráfico generado.

## Construcción

Desde raíz, Python 3.11+, ISO japonesa original local:
```sh
python parcheador/versiones/P32AM_LAYOUT/direct.py original_jp.iso P32AM_EXPERIMENTAL_JP_ES.xdelta QA_local.json
```
El constructor autentica P32AJ, modifica en copia, verifica las preimágenes y genera VCDIFF directo sobre el original. Un decodificador independiente del subconjunto VCDIFF emitido verificó 1.652 ventanas y SHA final exacto. No se usó xdelta3 (no instalado). El parche completo se entrega por separado, no se sube la ISO.

- SHA-256 original: 304b5dc4c51b06abed312c2215215a55ec20326dea4adfd960f913790fd1dfc1
- Destino: f5951451a5f09a098e8bf1aed7f5d4fc007216f603c20a9b60b8dcfcd78cfb2b
- VCDIFF: 23d3ab0a405935d38854912561f9deda13a4919483699ca9d45ad664015dda69 (31.727.891 bytes).

## Bloqueantes

El límite de búfer TALK debe trazarse antes de subir de 64 bytes, la medición y renderizado deben compartir lógica, y falta determinar el tamaño/centrado de las cajas, fuentes en escala reducida (0x1B), subtítulos SCRIPT 0x32, título, signos/dígitos sin cobertura de pares, residuos JP visibles restantes, teclado de nombres (no sustituir alfabetos internos a ciegas) y recursos gráficos pendientes. No se garantiza que el cambio de fallback no afecte alguna pantalla no recorrida. No PPSSPP ni Android en esta candidata; no merge a main.
