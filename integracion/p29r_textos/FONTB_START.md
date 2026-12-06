# P29R — FontB + START, fase experimental

Se recuperaron los START japonés e inglés por descompresión parcial de los archivos disponibles. Solo se usan glifos latinos del inglés; el TALK proviene del maestro JP→ES del piloto anterior. Entradas y salidas se autentican con SHA-256. No ejecutar Python con -O: las aserciones son barreras del constructor.

```sh
python integracion/p29r_textos/reconstruir_fontb.py JP_START.LZS EN_START.LZS talk_p29r.dat /ruta/nueva
g++ -O2 parcheador/app/scripts/nis_lzs_pack.cpp -o nis_lzs_pack
./nis_lzs_pack /ruta/nueva/START_P29R.raw /ruta/nueva/START_P29R.LZS dat 213
```

Requiere NumPy. El TALK es el del piloto de commit da58eec; comprobar el hash antes de invocar. La salida comprimida se releyó exactamente en local con constructor C++ equivalente. No publicar START, atlas, ROM ni EDAT comerciales. El diario de QA especifica límites: 94 celdas, 95 entradas, 41/41 pares con glifo, no equivalencia visual ni de ejecución P29A. FTD describe recorte de celda; no sustituye las 63 métricas de avance nativo pendientes.
