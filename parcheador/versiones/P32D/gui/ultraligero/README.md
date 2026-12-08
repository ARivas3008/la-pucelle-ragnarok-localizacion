# P32D ultraligero — 4.680.704 bytes

El tamaño inicial era 57.135.616 bytes; la primera versión ligera 33.195.520. Esta compilación Windows x64 PE32+ subsistema gráfico pesa 4.680.704 bytes (−91,81 % inicial y −85,90 % frente a ligera). SHA256 39b8ebfb424ffd594b7a0b41b78c32c24464ab827aeec2eb785d711cd18918e8.

## Técnica
Se mantiene LPCOPY03 y el mismo motor Go de la versión ligera. El nuevo generador C++ indexa muestras de 16 bytes cada 64 bytes en ISO y cada 16 en DLC. El destino se recorre byte a byte cuando no hay coincidencia y se emiten coincidencias exactas de al menos 32 bytes, ampliadas por comparación real. Usa copias desde origen (opcode 1), literales (2) y copias no solapadas de bytes ya escritos (3); si la referencia de destino no acaba antes del comienzo de la operación se rechaza. Se conserva el mismo formato de delta y comprobación SHA-256. No se borraron sectores, no se alteró el diseño, no se cambió ningún byte de la ISO P32D ni los DLC. El índice requiere memoria de compilación, no de usuario.

## Tamaños verificados
ISO gzip 1.196.913 bytes; DLC0 116.806, DLC1 119.268, DLC2 121.383, DLC3 123.683. Total deltas 1.678.053 bytes. La mejora respecto al algoritmo de bloques de 2048 bytes es particularmente grande en recursos comprimidos que se han desplazado: se reutilizan subsecuencias sin exigir alineación a sector.

## Reproducción
Recuperar fuentes de gui/fuentes.zip, aplicar gui/ligero/core.patch y generar el arte con el original. El motor Go final no cambia respecto al parcheador ligero. Usar el ISO japonés y P32D, los cuatro DLC originales y los cuatro DLC P29A ya parcheados autenticados; no se incluyen esos archivos en el repositorio.
```sh
python generate_payloads.py original.iso P32D.iso DLC_original DLC_parcheado ruta_fuentes_go
cd ruta_fuentes_go
GOOS=windows GOARCH=amd64 CGO_ENABLED=0 go build -trimpath -ldflags="-s -w -H=windowsgui" -o LaPucelle_Parcheador_P32D_Ultraligero.exe .
```
El script de automatización añadido encapsula los pasos locales ya ejecutados (compilación C++, generación, gzip nivel 9 y actualización del manifiesto); no se ejecutó ese wrapper completo por separado. Los hashes de gzip corresponden al entorno usado y se verifican antes de instalar los payloads; otra versión de zlib puede generar bytes comprimidos diferentes.

## QA
Se compiló el EXE gráfico Windows, se verificó la cabecera PE, y se compiló el mismo motor Go para Linux. Se ejecutó el motor desde ISO original y desde ZIP deflate creado a partir del original autenticado (el ZIP disponible del proyecto estaba truncado), ambos con los cuatro DLC. Se compararon de forma independiente SHA256 ISO + cuatro EDAT + PARAM.PBP: los seis coinciden en ambas pruebas. Una entrada incompatible se rechazó con código 1 y sin publicar carpeta de salida. No se ha ejecutado la interfaz en Windows/Wine; no se declara esa prueba aprobada. La traducción y el betatesting del juego no avanzan en esta tanda; se conserva P32D exacta. EXE entregado por chat, sin publicación del binario ni recursos comerciales en GitHub. No merge main.
