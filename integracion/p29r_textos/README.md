# P29R — reinserción experimental sobre TALK japonés
Se reutiliza la revisión literaria JP→ES del commit fijado y el diario P29A recuperado. El piloto local usa el original talk00.dat autenticado y no altera los maestros. El modelo suma izquierda+derecha+1 como hipótesis conservadora, no como avance MIPS confirmado. Se compara contra 15 px fijos con los mismos límites. Se conservan selectores y controles; no se infiere paginación antes de un selector ni se dividen grupos parciales. Ver resultado_piloto.json. El CLI publicado reutiliza parsers y reflujo existentes; se ha probado una implementación local equivalente, no el CLI descargado ni una ISO.

Ejemplo desde raíz:
```bash
python integracion/p29r_textos/compilar.py /ruta/talk00.dat editorial/jp_es_registros/guion_iso_jp/revision_literaria/LIT-B01-001_tutorial_00007_00461.csv --resource ISO_START/talk00.dat --source-sha256 e534325f014534ce55a0baf2e905986df5dc7bf30debbc2d5621b6650317a0dc --first 7 --last 57 --experimental --output /ruta/p29r_piloto
```
Los archivos de juego y deltas con bytes originales se quedan locales. No publicar ISO, EBOOT, EDAT ni TALK completos. El resultado requiere FontB extendida y métricas nativas, reintegración de contenedores y pruebas de PPSSPP antes de jugar. No promover main ni sustituir P29A.