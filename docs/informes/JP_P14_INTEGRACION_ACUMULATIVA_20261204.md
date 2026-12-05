# P14 — Integración textual acumulativa experimental
Base P13 59eb8cd5fb2b4e2e2dfc738864b73cbdaa69da47. No modifica main ni maestro editorial. No se certifica estabilidad.
## Compilación local realizada
- TALK: 47 158/47 583 registros del plan recuperado, de 47 872 históricos; 16 633 adicionales respecto de P13, sin pérdida de los offsets aceptados anteriormente. 425 bloqueados y 289 históricos no reconciliados. Pendientes del plan: 289 estado de fila, 83 grupo incompleto, 50 selector ancho, 3 apóstrofo sin glifo.
- Tablas: 22 306/26 665, 810 adicionales; 4 359 bloqueados (4 231 capacidad, 108 fuente DLC distinta, 15 reserva no demostrada, 5 perfil).
- SCRIPT: 498/548, 371 adicionales, 50 superan 64 bytes. Se preservó el lote fijo P13 y se reubicaron las nuevas cadenas 0x32 sin referencias interiores, con prueba de inversión exacta e índices de evento preservados.
- Total 69 962/75 085 = 93,18 % sobre estas tres categorías de inventario histórico. No incluye EBOOT ni gráficos, no representa aprobación editorial ni QA visual.
- FontB: 18 anteriores + 10 glifos candidatos derivados y 22 alias sobre ranuras sin mapa. No altera glifos existentes.
- TALK: se amplió la lógica estática de estado de página siguiendo RC041. Se preservaron códigos A1; reserva modelada de 23 glifos, límite provisional de 28 en filas con variable y hasta 32 pares en palabras indivisibles/selectores. Se añaden pausas 02 en continuaciones autorizadas por patrón. Son hipótesis no verificadas en PPSSPP.
- Constructor local ejecutado con código 0, aproximadamente 18,46 s. Relectura estructural de los contenedores, inversión exacta de TALK y SCRIPT y comprobación de SHA-256 de las seis salidas.
## SHA-256 destino
- START_JP.LZS d6398bd96355fc0682cdcfe4592451953c665f0f28810f3f23fb946d94e4dac9
- SCRIPTPACK.DAT 73ab72763ecb34d35bbc78fa8476b53fb819b1e498e6b6f0d64acceded30a68e
- DL_JP_00.EDAT c77f1187a0a87b33a9b95b51217b714dfb1381dda8eae8d50182698aa931f8c1
- DL_JP_01.EDAT bb7749c6838663dc2d0d9b0898685c6e899b5badc34994cc7b9d26f7fc56d8ba
- DL_JP_02.EDAT 2a2555e7687de4b811ffeba789fb2983e1a322697f904b51111f8a6f9c871884
- DL_JP_03.EDAT 669a9069a5b6fa0a60b7299f72d894e0a9d37608e20e50262680c112f6f022e0
Paquete local LaPucelle_P14_Integracion_Acumulativa_QA.zip SHA-256 fade52a77011d8633b4b3aa68d30e8713ea40054c71fb3f88118970873869ec8, incluye código, planes, bloqueos y QA. No se subió ZIP ni binarios del juego al repositorio.
## Límites y barrera siguiente
La ISO JP accesible sigue truncada; se trabajó con seis contenedores íntegros y autenticados. No se generó ISO P14 ni se ejecutó PPSSPP. Las incidencias de memoria P12 siguen pendientes. Para cerrar al 100 % deben resolverse la reconciliación histórica y los límites de los campos fijos mediante ingeniería del lector, no escribir sobre estadísticas ni abreviar sin autorización. También deben completarse EBOOT y las comprobaciones de visibilidad. Las decisiones de compilación provisional no cambian el estado editorial del maestro.