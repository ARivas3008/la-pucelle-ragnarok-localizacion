# P32AI — Incidencia de arranque con DLC originales

Fecha: 2026-12-17. Reporte real del usuario: PPSSPP 2.0 Android ARM64, NPJH50201, CRC BA39A074, PC 08820E20, lectura de 0000000C, hilo user_main, sin savestate.

## Diagnóstico reproducido
Se reconstruyó la ISO desde el XDelta entregado y el original JP autenticado. SHA256 destino ffd6da695737b2f26d92175455d380371e4de1ec39d368828db9c3631303f2de, tamaño 716703744, CRC32 BA39A074: coincide con el reporte. El ID NPJH50201 de PARAM.SFO es el original PSN; los DLC se leen de PSP/GAME/ULJS00244.

EBOOT en 08820E18 llama a 0889B6FC (búsqueda de ID en registros de 256 bytes). En 08820E20 ejecuta lh a0, 0xc(v0); cuando no encuentra la entrada retorna v0=0. El acceso observado es 0000000C. magic.dat JP tiene estructura nativa de 116 bytes por registro; P32AI utiliza registros de 256 bytes. No mezclar DLC originales con esta versión. La tabla de 35 IDs consultada existe en los registros españoles de ISO y cuatro DLC parcheados.

## Prueba diferencial
PPSSPP 1.20.4 Linux x64, perfil limpio, OpenGL software, audio deshabilitado mediante interposición de SDL solo en el emulador de laboratorio (no se modificó la ISO para la prueba):
- Sin DLC: arranque e inicio de introducción; 0 mensajes Bad memory access.
- Con cuatro EDAT JP originales: 99 mensajes Bad memory access (direcciones 0000000C, 00000069, 00000067).
- Con cuatro EDAT P32AI reconstruidos por VCDIFF: arranque, 0 mensajes Bad memory access durante la observación. 
El caso con DLC originales reproduce el patrón del fallo comunicado; no se ha inspeccionado la instalación Android del usuario. PPSSPP 2.0 Android todavía no probado directamente.

## Mitigación
Cerrar PPSSPP; mover PSP/GAME/ULJS00244 fuera de GAME temporalmente sin eliminar SAVEDATA; probar la ISO sin DLC. Si se desean los DLC, aplicar a cada EDAT original el delta correspondiente P32AI y copiar los cuatro resultados (más PARAM.PBP original intacto) a PSP/GAME/ULJS00244. No instalar una mezcla de versiones. Pendiente de diseñar detección/omisión segura de DLC incompatibles y de validar la versión Android. No introducir un bypass de puntero nulo que silencie una tabla corrupta.

No se modificaron los cinco destinos acumulativos.