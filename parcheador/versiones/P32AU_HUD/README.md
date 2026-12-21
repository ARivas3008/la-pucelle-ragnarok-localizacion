# P32AU experimental — corrección de geometría nativa de estadísticas

Base acumulativa P32AT, ISO japonesa original ULJS00244 fijada por SHA-256 en los scripts. No requiere aplicar parches previos. No se distribuye ninguna ISO ni textura original por el repositorio.

## Causa y cambios

El atlas SYS1 de P32AT ya contiene rótulos nativos españoles, pero las llamadas MIPS que dibujan sus rectángulos seguían leyendo franjas demasiado anchas y comprimiéndolas en destino. La ruta común 102420 -> 433620 recibe UV X/Y/ancho/alto en t3 y la pila, tamaño de destino en t1/t2. Se corrigieron 31 rutas estáticas con preimagen exacta: bloque principal 44->34 UV (27 destino); bloque derecho 36->30 UV (20->23 destino); Mv 36->27 UV (20->21 destino); Sal 23 UV con origen 47->48 y 17->18 destino. Se ajustaron tres coordenadas X para mantener separación de los anclajes numéricos. El atlas y la paleta no se cambian. Se conservan fuentes gráficas, incluyendo Cargando.

Diez opciones del tutorial/tienda con marcador de tamaño reducido 0x1B pasan al modo normal (texto cotejado con sus eventos JP). Se actualizan abreviaturas confirmadas en registros fuente, nombre Muñequera y tres ítems de kis.dat; se corrige la descripción de Muñequera (aspecto visual y no estadística de carisma). Los controles de cada TALK sobreviven exactamente al reemplazo. El concepto de Re-Action se traduce en los segmentos TALK cotejados; el rótulo gráfico SYS7 aún requiere tratamiento nativo independiente.

## Ejecutar

```
python build_au.py AT.iso JP.iso AU.iso /ruta/packer /ruta/scratch QA.json
python ../P32AS_CORRECTIVE/audit_as.py AU.iso AUDIT.json
python emit_au.py JP.iso P32AT_EXPERIMENTAL_JP_ES.xdelta AT.iso AU.iso QA.json P32AU_EXPERIMENTAL_JP_ES.xdelta AU-verificacion.iso
python preview_hud.py AT.iso QA.json diagnostico.png
```

Packer LZS y dependencias heredados de P32AT/P32AM. La vista diagnóstica es solamente una simulación de recortes UV y escala nearest en el atlas real, no una captura de PPSSPP.

## QA

- 137 palabras de instrucción modificadas en 31 rutas de dibujo y tres ajustes X.
- 17 recursos TALK; 35 reinserciones, 10 selectores normalizados. 38.378 líneas medibles sin desbordamiento en el modelo; 347 líneas con controles o variables, no equivalente a verificación de juego completo.
- 52 cambios en tablas de texto; 20 miembros de ISO intactos. Descompresión y reconstrucción verificadas; diff directo reconstruido con decodificador VCDIFF independiente.
- Auditoría estática: 39.277 cadenas decodificadas, 407 anclajes SCRIPT reconocidos, 15 casos opciones y 16 recompensas en modelo MIPS. Sin coincidencias en las expresiones de búsqueda del auditor; no equivale a revisión lingüística completa ni ausencia absoluta de inglés/japonés en gráficos.
- Sigue pendiente PPSSPP real, revisión de rutas de dibujo dinámicas, rótulo gráfico SYS7 Re-Action y comprobación de valles/menus/diálogos de toda la campaña. No declarar versión definitiva. 
