# P19B — cierre del inventario textual histórico, experimental
Base P18B: fdd5576d310058568a8351a10d2085b66b080cdd3fb93921c3481ab77a322b40 (ISO SHA-256). Main y maestro editorial intactos.
## Ejecución local
P19: 135 campos (kis 55, ritem 50, name 30) y 19 SCRIPT adicionales, más una fila SCRIPT vecina redistribuida. Se utilizaron variantes compactas, algunas abreviadas; requieren revisión editorial. 54 campos magic originales enmascarados se conservaron byte por byte, no contabilizados como traducciones. P19B: 468 registros TALK adicionales DLC (30/65/150/223); 358 con correspondencia completa de grupo, 110 por filas recuperadas o correcciones contextuales. 50 reinicios de página experimentales adicionales. Anclas originales y destino comprobadas, secuencia de filas anteriores intacta, reversión estructural exacta y relectura de seis contenedores. Ambos constructores ejecutados con código 0.
## Cobertura
75 031 traducciones históricas insertadas + 54 marcadores = 75 085 registros históricos contabilizados. 468 traducciones adicionales DLC: total físico 75 499. Auditoría de los 21 TALK: 75 456 filas, todas decodificables CP932, cero filas con caracteres japoneses según detector. No equivale a validación editorial ni visual.
## SHA-256
ISO P19B bba2750c5250734d8256e89f403d26f955bfc40fa5eb8612564af21d4ef2ada8 (652230656 bytes).
START_JP.LZS b84890c49b58360c4dca0d0d2a78342de3a9bb0b1d6571e907f4fe25e2f4dab7
SCRIPTPACK.DAT 15f0e78c1589ef1fe565d3c286a27d72877728a040327959d28f66f54a1cfdda
DL_JP_00.EDAT 2ca8d4d541ba587b255ce7750458a6d9449093067a20d82907014304a9301e9a
DL_JP_01.EDAT ea3997c9712a16175ff73d12f3720c6d5f8c7cd0942081dc78130cc96df6347e
DL_JP_02.EDAT 97c8a98881a7cb09dc6332ede2dacbf27822d324c448ade81c036d3f9fdd6c77
DL_JP_03.EDAT 53079b5b815dc69dee6c795680bc2234de07f7fbf6463037ba8e90a3140a94ac
## PPSSPP
1.20.4 registra Booted; dos capturas reales de introducción, cero mensajes Bad memory access durante prueba breve. Reintentos de lanzamiento por PulseAudio y sintaxis CLI resueltos mediante cargador directo y appendconfig. Introducción todavía muestra Presents. Cuatro DLC instalados, eventos DLC no ejecutados. No se certifica estabilidad ni visualización de diálogos en P19B.
## Límites
No se modificó EBOOT ni gráficos; las 259 anclas históricas EBOOT identificadas en el manifiesto son de la base inglesa, no deben transplantarse directamente al JP. El 100 % se refiere únicamente al inventario histórico contabilizado, NO a todo el juego. Paquete local LaPucelle_P19B_Integracion_Acumulativa_QA.zip SHA256 21e89c4a0c629a13a02dd1d70953df6dc8c570e46547a7974c5d27d711f27ea4; contiene código, planes, base reproducible y QA, no ISO/EBOOT/EDAT completos. ZIP no publicado en GitHub. Sin CI ni cierre de betatesting.