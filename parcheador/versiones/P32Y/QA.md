# P32Y — parche unificado, 2026-12-14

Un manifiesto reúne los cuatro atlas P32X, 17 diseños/19 bloques P32N y el delta aprobado P32R ampliado (bloqueado, no aplicado). Sin arte nuevo. Se admite modo acumulativo con ISO P32G exacta y cuatro DLC P32D/P29A exactos, autenticados según QA P32G y P32D/gui/ultraligero/manifest.json. No se sobrescriben originales. Se conservan recursos no intervenidos; cualquier conflicto detiene la publicación de la salida. El modo de laboratorio requiere opción explícita. No es parche completo desde JP.

## Pruebas
Paquete autónomo local ejecutado por CLI sobre originales JP y cuatro EDAT: exit 0, reproduce exactamente los cinco SHA256 P32X:
- ISO 44e869a8cfe24adb4542e3512bdba9e3b7152bd9eb1069527a1d7cadaba18cd4
- DLC00 641f8e560872cabf1a274a86e79b47268cb663740e13a6eec2bb93d4e578d4a5
- DLC01 72adf7235fac9e259ca161437ce98861a404c248e0f7719ff5aa503dede40863
- DLC02 bb0a5b3a120d680cbb5c21ca56b0c39a13f5263f83a20789067503e63364f0d2
- DLC03 242da31da2f4fa2b751b91304a6f0b1e58b4472eaa702911f5a711d868f076d2

20 atlas, 128 miembros EDAT ajenos conservados, PARAM.PBP intacto. Tres pruebas negativas adicionales: ausencia de base acumulativa, JP como falsa P32G y base acumulativa mezclada con modo laboratorio rechazadas sin carpeta de salida. No se ejecutó una prueba runtime nueva; el hash coincide con P32X ya arrancada, no con una nueva traducción acumulativa.

ZIP local P32Y_parche_unificado.zip 568845 bytes SHA256 09ff13a13ea9fc3d55e7000719160ecbea553a518a7064fa09d35b8072f4e6e8. JSON local 1919867 bytes SHA256 31bfbbd674b0559b611c0e554649fe3ce81ebbe1551ff322662386840737f467. JSON GitHub conserva metadatos sources adicionales de P32V; los cambios y objetivos son equivalentes. Wrapper GitHub importa helpers de carpetas históricas; se probó la edición autónoma local, no un checkout GitHub separado.

## Uso
python build_p32y.py original_jp.iso DLC_originales salida --base P32G.iso --dlc-base DLC_traducidos_P32D

Modo alternativo únicamente laboratorio:
python build_p32y.py original_jp.iso DLC_originales salida_lab --laboratorio

## Bloqueos
No recuperadas ISO P32G, EXE P32D ni payloads exactos de esa base. No disponibles closures_delta.json ni deltas exactos de aperturas/mapa/prólogo/epílogo/cueva/indicadores pequeños. P32R ampliada requiere recortes UV/quad; no instalar hasta comprobarlos. No se afirma corrección de defectos restantes ni ejecución acumulativa. No se publica ISO ni EDAT. No merge main.
