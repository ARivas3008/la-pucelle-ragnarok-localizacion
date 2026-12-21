# P32AQ — capacidad real del diálogo ordinario (experimental)

Base P32AP, ISO Japón ULJS00244. No es una versión estable ni certificación
visual. El ancho físico del marco ordinario era suficiente, pero cada fila
de TALK solo tenía 65 bytes (32 parejas + NUL). Con la fuente proporcional,
las líneas medibles llegaban como máximo a 288 px.

## Integración

- Ocho instrucciones MIPS con preimagen exacta: stride de escritura, dibujo,
  terminadores, copia de variables y limpieza de las filas 2 y 3.
- Nuevo stride 129 (64 parejas + NUL); 16 filas caben en la región de 2080
  bytes, sin invadir el estado vecino. El recorrido estático de los 17 TALK
  contiene como máximo tres filas por página.
- Ancho de pantalla PSP 480, marco abierto de x=18 a x=462. Texto desde x=90
  con retrato o x=26 sin retrato; margen interior de 8 px y reserva del
  indicador de avance. Presupuestos conservadores 364/364/326 px (retrato) y
  428/428/390 px (sin retrato). Estado desconocido usa el presupuesto inferior
  con retrato. No se modifican las matrices de narración ni selección.
- Se recompone prosa de filas contiguas dentro del mismo evento, sin atravesar
  controles ni añadir páginas. El texto unido, controles, selectores y
  metadatos conservan bytes. Los casos especiales se mantienen sin cambios.
- 17 recursos TALK reinsertados y releídos desde la ISO final. 20 miembros
  ISO restantes idénticos; LBA conservadas. Packer LZS verificado por vuelta.

## Resultado de auditoría estática

| Magnitud | AP | AQ |
|---|---:|---:|
| Filas ordinarias | 53 168 | 40 860 |
| Filas medidas | 52 821 | 40 513 |
| Máximo medido (px) | 288 | 428 |
| Máximo de bytes por fila | 64 | 120 |
| Aprovechamiento agregado en filas no finales medidas | 58,67% | 90,33% |
| Desbordamientos detectados en filas medibles | 0 | 0 |

16 856 grupos redistribuidos, 12 308 filas eliminadas por redistribución,
20 179 filas nuevas superan el antiguo límite de 64 bytes. El porcentaje
compara la suma de anchos sobre la suma de presupuestos de las filas no
finales, no la media de ocupación de absolutamente todos los cuadros.

**Pendiente:** 347 filas con glifos/variables fuera del modelo métrico,
de las cuales 40 tienen una cota estimada por encima del presupuesto.
Los 145 registros de selector conservan sus bytes, no se certifican aquí.
La narración centrada, menús, tablas, gráficos y otros renderizadores
necesitan su propia auditoría. No hay ejecución real en PPSSPP de AQ;
no aprobar distribución estable ni asumir cero japonés.

## Reproducir

Usar Python 3 y el compresor LZS histórico ya utilizado por el proyecto.
Construir desde la ISO P32AP exacta (SHA en QA.json), con archivos propios:

```sh
python parcheador/versiones/P32AQ_FULLWIDTH/build.py AP.iso AQ.iso /ruta/packer scratch QA_detalle.json
python parcheador/versiones/P32AQ_FULLWIDTH/emit_direct.py JP.iso P32AP_EXPERIMENTAL_JP_ES.xdelta AP.iso AQ.iso QA_detalle.json P32AQ_EXPERIMENTAL_JP_ES.xdelta comprobacion.iso
```

El emisor preserva ventanas VCDIFF idénticas y reemplaza las que cambian;
el decodificador independiente aplica directamente sobre la ISO japonesa
original y comprueba el SHA-256 íntegro de AQ. No se distribuyen ISO ni
recursos extraídos en GitHub. QA.json contiene resumen y offsets de cada
fila no medida; el constructor genera el registro detallado de cambios.
