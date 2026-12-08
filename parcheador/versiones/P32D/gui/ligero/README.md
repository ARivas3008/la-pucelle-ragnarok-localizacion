# P32D — auditoría de tamaño y parcheador ligero

Se inspeccionó el EXE de 57.135.616 bytes, sección PE .rdata y blobs embebidos identificados por coincidencia exacta de bytes. 45.077.132 bytes delta ISO, 9.056.795 DLC, 507.720 arte, 2.493.969 resto aplicación. El formato anterior copia bloques de 2048 de la fuente y guarda literales. De 90.886.144 bytes literales, 80.651.229 están fuera de las extensiones de archivos ISO9660 activos (incluyen datos históricos y relleno/metadatos, no todos son redundantes). En las zonas finales se observaron secuencias repetidas de archivos desplazados. No se eliminan ni alteran esas zonas para mantener el hash exacto del juego.

LPCOPY03 incorpora opcode 3: offset y longitud u64 LE de datos ya escritos en el destino. Solo se permiten rangos íntegramente anteriores al comienzo de la operación. Conserva LPCOPY02 para DLC. El generador verifica igualdad exacta de cada bloque candidato antes de emitir referencia. Resultado: 53.581.824 bytes reutilizados de la salida, 40.992.768 bytes literales, 598.853.632 copiados desde fuente. Delta gzip 21.135.935 bytes. EXE Windows x64 33.195.520 bytes (41,90% menos), diseño y cuatro DLC intactos. No hay modificación a la ISO objetivo.

## Reproducir
Extraer el ZIP de fuentes de la carpeta padre y preparar los payloads originales y arte según sus instrucciones, usando los archivos legítimos del usuario. Copiar make_iso_delta.py y core.patch a ese directorio. Ejecutar:
```sh
patch -p1 < core.patch
python make_iso_delta.py original.iso P32D.iso payload/ISO.gz
python - <<'PY'
import json, hashlib
from pathlib import Path
p=Path('manifest.json'); j=json.loads(p.read_text())
j[0]['patch_sha256']=hashlib.sha256(Path('payload/ISO.gz').read_bytes()).hexdigest()
j[0]['stats']={'copy_bytes':598853632,'output_copy_bytes':53581824,'literal_bytes':40992768}
p.write_text(json.dumps(j,indent=2))
PY
GOOS=windows GOARCH=amd64 CGO_ENABLED=0 go build -trimpath -ldflags="-s -w -H=windowsgui" -o LaPucelle_Parcheador_P32D_Ligero.exe .
```
Autenticar fuente y destino antes de generar con los hashes del manifiesto. El motor Go realiza nuevamente dichas verificaciones. Se compiló el ejecutable Windows y el motor equivalente Linux, y se aplicó al ISO original y los cuatro DLC. Los cinco archivos de salida y PARAM.PBP coincidieron exactamente con los hashes esperados (QA_SIZE.json). No se abrió la GUI en Windows ni se repitió la ruta ZIP con el nuevo motor, que conserva el extractor previo. El EXE se entrega por chat; no se suben deltas, archivos de juego ni ejecutable por este conector. No merge main.
