# P13 — Integración textual acumulada parcial (NO publicar)
Base P12 213febe973ab79c88f6ca6e6cff565e43fd6d4cb. No cambia main ni maestros. Se recuperaron 404729222 de 596967424 bytes de la ISO JP truncada disponible; START y SCRIPTPACK íntegros, cuatro EDAT originales extraídos completos. No se generó ISO.
- TALK: reproduce 26101 registros ISO P12 y añade 4424 DLC mediante identidad de evento ID+cuerpo íntegro. 30525/47583 seleccionados, 17058 bloqueados; diferencia de 289 respecto de 47872 históricos no reconciliada.
- Tablas: 21496/26665 apariciones (campos compactos exactos, sin abreviar, con perfil, NUL, relleno y ancla de origen). 5169 bloqueadas, 5016 por capacidad; 108 diferencias DLC de origen. Estado editorial requiere_validacion_visibilidad, no aprobado por integración.
- SCRIPT: 127/548 rótulos de opcode 32, prefijo longitud/NUL comprobado, tamaño constante y reversión; 421 bloqueados (246 capacidad, 172 glifo, 3 codec).
- Total 52148 reinserciones físicas. Fuente P11 en los cinco START. No se modificó EBOOT, no se resolvieron errores runtime P12.
- Se ejecutó constructor reconstruir_p13.py con plan y fuentes locales, CLI exit 0, reprodujo exactamente seis SHA256 destino:
  - START_JP.LZS a52bffcc858ca7c51c1262fa54c6a3c8afbb58f6b2fdfefbc54ccdacc6fc4d01
  - SCRIPTPACK.DAT 8aa65b397b58e544c3a200bc057c27f961134cdc505a36b733950ec718624692
  - DL_JP_00.EDAT 301977b0eebc4cd25990710ab5ac535e5a90041925b7badb122169bd66e41bea
  - DL_JP_01.EDAT 756b9b59a0f142bc509fc40cf910e4cc019cab17aabd8f1ee98b25b077caf359
  - DL_JP_02.EDAT 159d501a811539971b1442b74c81cb5ed918f92ed092dce404bc1d4d2fecc9fc
  - DL_JP_03.EDAT 6a69c3b78d7b67ebe3cfd46cad3aff4ec490cedbccfa5050bf219c58a650050c
Paquete local LaPucelle_P13_Integracion_Textual_QA.zip SHA256 5fb54af88a3bd6c111df9c1b5df3cb333cd7dad8ad410117471b3f9eb0b1aafa; incluye plan, constructor, bloqueos y log. No se subieron binarios ni ZIP a GitHub. La codificación compacta de tablas/scripts es experimental sobre EBOOT JP, sin certificación visual; no se ejecutó PPSSPP para P13. No se considera completada la integración total.
