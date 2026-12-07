# P30A frente a P30B — prueba real de Culotte

PPSSPP v1.20.4, dos sesiones independientes, partida nueva P30B, captura X11 960×544. ISO verificadas por SHA-256: P30A ecd0984416987c578b380d610b9c6d21cd4817854334fec015f0190232ce15ab; P30B 00b7d5f9f42facde25efb9889363a43c3d681d9cd1df9674bc0d78645d1b539f.

| Captura P30A | Captura P30B |
|---|---|
| ![m P30A](m_A.png) | ![m P30B](m_B.png) |

Recortes RGB sin reescalado del mismo rectángulo (238,428,261,453). Medición de columnas con media RGB <115, región x=[180,810), filas [426,456), [456,485), [485,515).

| Medida | A | B |
|---|---:|---:|
| m de mucho | 20 | 13 |
| m de remedio | 20 | 13 |
| línea 1 | 478 | 472 |
| línea 2 | 456 | 450 |
| línea 3 | 298 | 298 |

SHA256 capturas completas conservadas localmente: A 97b652486c61337b04bb5cadaeeca8307c40c2c505a708d78b9e9dee70363ed1; B 0e0462fb98cb8fb0d7b8e22c3061e03428c85711a02f6ea3dc67c0125f45a8a5. SHA256 recortes: A 2ce8f7efc73a2485c3b3a8a69d88fa381df6f00f7aa0e002b2a91e242788dc9a; B 783fa3fb4696cafdf9b20d0cba5a98b6b4a7eab55aa1426dbd80c02e58ee1184.

Resultado: P30B llega al patio y muestra el mismo diálogo; m efectivamente cambia en pantalla, dos líneas se compactan 6 px y tercera queda idéntica en ancho. Cero coincidencias "bad memory access" en ambos registros. No certifica otras rutas, DLC o espaciado universal. Se publican únicamente recortes de evidencia, no ISO ni recursos completos.
