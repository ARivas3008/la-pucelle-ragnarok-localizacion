# P32BM — Normalización del nombre Rosen Queen

Regla terminológica del proyecto: **Rosen Queen**, con espacio y dos iniciales
mayúsculas, en el texto español. También se aplica a las denominaciones completas
de la compañía y de la tierra. Las variantes antiguas no deben reintroducirse
al consolidar el máster textual o reconstruir los recursos.

Base acumulativa: P32BL. Destino exclusivo: ISO japonesa ULJS00244, SHA-256
`304b5dc4c51b06abed312c2215215a55ec20326dea4adfd960f913790fd1dfc1`.
Aplicar directamente el xdelta P32BM a esa ISO original, no sobre P32BL.
No modificar DLC. El parche está en la biblioteca del proyecto.

## Cambios y verificación

- 192 menciones TALK en 16 recursos; 17 recursos inspeccionados.
- 3 campos de EBOOT y 1 campo de char.dat, sin desplazar registros vecinos.
- 8 diálogos pasan de dos a tres filas, respaldados por sus eventos JP originales.
- 21 626 páginas antes y después; 15 084 eventos y 145 opciones conservados.
- 2 048 bits de carga por línea, 6 144 por página; máximo observado 1 216 y 3 344.
- No residuos de la grafía anterior en los recursos textuales activos inspeccionados.
- 347 filas especiales sin medición de ancho, idénticas a P32BL.
- No cambios en los hooks de columnas ni en los restantes recursos.
- Sin prueba visual en PPSSPP en esta revisión. No se redibujaron gráficos.

`build_bm.py` acepta ISO JP, delta P32BL, packer LZS y directorio de salida.
`verify_bm.py` acepta ISO JP, delta P32BL, delta P32BM y reporte QA.
Ambos reutilizan las herramientas versionadas de P32BL, P32BK y P32BJ.
`audit_P32BM.jsonl` registra referencias mediante IDs y métricas, sin copiar el
guion. Los hashes y comprobaciones completas están en `QA_P32BM.json`.
