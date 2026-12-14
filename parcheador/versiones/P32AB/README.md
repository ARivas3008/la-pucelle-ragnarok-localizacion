# P32AB — candidata acumulativa directa JP→ES

El EXE P32D ultraligero aportado por el usuario tiene 4.680.704 bytes y SHA256 39b8ebfb424ffd594b7a0b41b78c32c24464ab827aeec2eb785d711cd18918e8. Se extrajeron sin ejecutarlo los cinco deltas LPCOPY03 históricos, se verificaron sus SHA y se reprodujeron los cinco destinos P32D originales. ISO P32E/F/G reconstruidas y verificadas por SHA exactos. Después se aplicó P32AA sobre esa base acumulativa, no sobre una ISO japonesa de laboratorio. 14 cierres (22 apariciones), 17 localizaciones (19 apariciones) y 4 atlas × 5 contenedores. Se conservan los demás miembros del juego y DLC de esa base.

Se generaron cinco nuevos deltas LPCOPY03 directamente desde JP PSN y cuatro EDAT originales. Se verificó individualmente su reconstrucción y también el instalador de extremo a extremo (5/5 hashes). No se distribuyen ISO/EDAT completos ni EXE original. ZIP local P32AB_parche_acumulativo_JP_DLC.zip: 1.963.073 bytes; SHA256 97bfd5227a11bc71f9abdbb6d003593595d52c740372d3c39d640bd3fb73f40b.

## Instalación
Python 3.11+. Desde esta carpeta del repositorio:
```sh
python preparar_deltas.py
python instalar.py original.iso ULJS00244 salida_ES --experimental
```
El ZIP autónomo ya incluye los cinco .gz y no necesita el primer comando. No requiere P32D/P32G ni ninguna otra ISO intermedia. No sobrescribe entradas. Verifica todos los hashes y conserva PARAM.PBP.

## QA y límites
ISO acumulativa: fa057d2180a3431b52e497e843724b4ca455b36041adccc8bb9a9b86a73684e3 (698.578.944 bytes). Los cuatro hashes de salida y todos los hashes de deltas constan en manifest.json. PPSSPP SDL 1.20.4: registro Booted y ventana NPJH50201, audio dummy; captura falló por falta del soporte X11 de ImageMagick. No se certifica visualización en campaña ni DLC. Las 16 texturas de apertura de BGPACK difieren del original JP; se conservan desde P32D/G, no se certifica aún su revisión visual. sys3 y wmap_03 permanecen idénticos a JP. P32R ampliada sigue bloqueada por recortes UV. Queda cotejar mapa, prólogo, epílogo, cartel de cueva e indicadores pequeños y resolver QA integral. No se afirma edición 100% funcional ni release definitiva. No merge main.
