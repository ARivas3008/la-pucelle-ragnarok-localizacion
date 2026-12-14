# P32AF — parcheador autónomo Windows x64

El ejecutable entregado por chat contiene los cinco deltas LPCOPY03 directos, sin dependencia de Python, Go ni versiones intermedias. Selecciona la ISO JP original extraída del ZIP, el directorio ULJS00244 con cuatro EDAT y PARAM.PBP originales, y la carpeta de salida. No modifica entradas. La salida se publica únicamente después de verificar todos los SHA-256. No se incluye ISO/EDAT completo en el repositorio.

## Reproducción desde GitHub

Los cuatro deltas DLC de P32AC son idénticos byte por byte a los de P32AF. El delta ISO directo se puede regenerar a partir del delta P32AC y los deltas regionales P32AD/P32AF ya publicados. No es necesario subir otra copia de los cuatro DLC. El ZIP entregado incluye los cinco gzip directos. En un host Linux con Python 3.11+, g++ y Go:

```sh
cd parcheador/versiones/P32AF/gui
python reconstruir_payloads.py /ruta/original_jp.iso
gofmt -w *.go
GOOS=windows GOARCH=amd64 CGO_ENABLED=0 go build -trimpath -ldflags="-s -w -H=windowsgui" -o LaPucelle_Parcheador_P32AF.exe .
```

El constructor exige los hashes de los cinco gzip; la reproducción binaria puede depender de la versión de zlib y el compilador. Se probaron por separado los deltas regionales y el motor directo, pero no se ejecutó este wrapper desde un checkout de GitHub. El motor Go compilado para Linux reprodujo los cinco destinos y PARAM.PBP; se rechazaron una ISO incompatible y una salida existente. El EXE se compiló como PE32+ AMD64 GUI, pero no se ejecutó en Windows/Wine en este entorno. No se declara que los selectores hayan sido probados en Windows.

## Validación TALK

En el primer diálogo de partida nueva, el experimento A/B anuló y restauró la tabla de kerning únicamente en memoria de PPSSPP 1.20.4. Cambiaron 6670 píxeles del recorte textual al desactivar y 0 entre las imágenes activada/restaurada. La escena usa la tabla P32AF; no se introduce otro hook para no duplicar ajustes. La ISO y los cuatro DLC permanecen idénticos a la candidata P32AF. Ver QA_TALK_parcheador.json. Otras escenas, combates, DLC y gráficos históricos aún requieren QA.

Entregas:
- EXE 4.192.256 bytes, SHA-256 c41b17dba92b49ed68a957ceadb67d23bd4ab4e17d069b8a3613157c133309e7.
- Fuentes y deltas ZIP 1.962.435 bytes, SHA-256 40ea75a27c94a9995709306e877f3e6c7d27c6ec3059870b5a6f4a5f2a83041a.

No se modifica main. Candidata experimental, no versión definitiva.
