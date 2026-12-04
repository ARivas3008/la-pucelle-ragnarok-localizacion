# Décima pasada — coincidencia literal del catálogo de cinco tablas

Base: 6ac699a7c013513c506cfd4bd3a7d7b1a268b73f. Recuento remoto de las entradas y revisiones de corpus 01, 02, 13, 14, 15 y 509 de control central, por recurso y offset ISO_START/DLC_00. La métrica anterior omitía 30 parejas con un registro central. El conjunto ampliado consta de 1179 parejas.

| Recurso | Antes (incluido central) | Objetivo posterior |
|---|---:|---:|
| skill.dat | 80/80 | 80/80 |
| kis.dat | 257/273 | 273/273 |
| ritem.dat | 208/208 | 208/208 |
| com.dat | 146/148 | 148/148 |
| magic.dat | 457/470 | 470/470 |
| Total | 1148/1179 | 1179/1179 |

Se corrigen 31 diferencias en 48 filas. En 671 el texto editorial queda idéntico a 13482; la restauración del icono ① desde la fuente CP932 se comparte entre la CLI y la integración total. La evidencia de los bytes originales procede de la pasada 09; no se vuelve a declarar ejecutada la ISO. No se añade un icono a la versión occidental. La igualdad se mide sobre es_revisado sin normalizar ni excluir caracteres, no sobre bytes insertados. Se incluyen regresiones automáticas de igualdad literal y preservación de iconos.

Los 16 nombres de objetos distinguen ソダーツ (crecimiento) y アガール (aumento), conservando las siglas de sus descripciones. Los siete nombres de técnicas de color se expresan como Potenciar, distinto de Añadir. Otras descripciones recuperan el sentido japonés; se conserva el coste de PE y el área de efecto. Se prefieren formas compactas, sin certificar capacidad de todos los campos ni glifos. Entradas y maestros intactos.

Límites: la revisión central no está incorporada automáticamente en read_reviews de la CLI actual; este cambio no pretende incorporarla. No hay nuevas pruebas en PPSSPP, ni reinserción de los cinco recursos, ni cierre de registros sin pareja o de recursos fuera de estas tablas. No se cambia main. QA pendiente de resultado de CI en el momento de crear este commit.
