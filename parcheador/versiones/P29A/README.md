# P29A auténtica — base acumulativa experimental

Recuperación de la entrega original aportada por el usuario. ZIP: `LaPucelle_P29A_Parcheador_Windows_x64_EXPERIMENTAL.zip` (52.281.967 bytes). SHA-256 `e76fd963cf89c85c935c6c0bba17b0a18c693485a73435945cadf536c3cda7d8`.

**Estado:** base de trabajo P29A, no release estable. La reproducción Linux verificó los cinco destinos; no se ha ejecutado el EXE Windows en esta publicación ni una nueva sesión de PPSSPP.

## Reconstruir P29A sin repetir el romhacking

Con el ZIP privado original y la ISO japonesa PSN propia (y opcionalmente los cuatro DLC originales):
```sh
python extraer_y_reproducir.py LaPucelle_P29A_Parcheador_Windows_x64_EXPERIMENTAL.zip --original original.iso --dlc /ruta/ULJS00244 --output P29A
```
O extraer localmente los cinco deltas verificados para compilar el parcheador Go histórico:
```sh
python extraer_y_reproducir.py LaPucelle_P29A_Parcheador_Windows_x64_EXPERIMENTAL.zip --payload-dir patcher/payload
cd patcher
go build .
```

No subir `payload/`, EXE original, ISO ni EDAT comerciales completos al repositorio público. Los deltas DLC1 y DLC3 contienen la totalidad de los respectivos destinos como literales; este repositorio preserva código y manifiestos, no esos payloads. El ZIP privado sigue siendo imprescindible para la reproducción exacta; conservar una copia privada independiente.

Los constructores históricos se conservan sin editar, incluidos sus requisitos de P22, P27G y rutas históricas. El nuevo extractor evita depender de reconstruir esas bases y comprueba el ZIP, EXE, cinco deltas y cinco destinos. Véase `QA_reproduccion_publicacion.txt` y `patcher/manifest.json`. No confundir el histórico `build_p29.py` con el nuevo extractor autónomo. P29R5C permanece como referencia secundaria; `main` no se modifica.
