# Parcheador gráfico P32D — Windows x64
Parcheador autónomo de La Pucelle: Ragnarok en español, basado en la candidata P32D (no es una versión final del juego).

## Uso
1. Colocar el ejecutable junto al ISO japonés PSN original o un ZIP que contenga ese ISO.
2. Ejecutar. El programa intenta detectar el juego y la carpeta DLC, y propone automáticamente una carpeta de salida nueva.
3. Pulsar Aplicar parche. Si no encuentra el juego, usar Examinar. DLC opcional: carpeta con DL_JP_00.EDAT a DL_JP_03.EDAT y PARAM.PBP; no admite 7z directamente.
4. No se sobrescribe el original ni una salida existente. Los archivos de salida se validan por SHA-256 y se publica la carpeta solo tras completar todas las comprobaciones.

Windows x64, interfaz Win32 nativa, Go con CGO_ENABLED=0. No requiere instalar Python, Java, .NET, WinRAR, 7-Zip ni herramientas de parcheo. Utiliza la ilustración PIC1.PNG y el logo PIC0.PNG del ISO aportado por el usuario como arte de interfaz. El diseño sigue la referencia de Disgaea 2, con imagen izquierda, logo y tres rutas a la derecha. El EXE se entrega en el chat; no se ha subido como release o asset de GitHub porque el conector no ofrece esa operación.

## Autenticación
- Original ISO japonés PSN: 304b5dc4c51b06abed312c2215215a55ec20326dea4adfd960f913790fd1dfc1.
- Resultado P32D: 9784afe4eeb34bb7057173795b4be08b0f4f7e210eb646d83ec777f4b24e36fa, 693428224 bytes.
- EXE: LaPucelle_Parcheador_P32D.exe, 57135616 bytes, SHA256 e36496b3bbb821720ad76744e443e9c9e419261e642188e156145bb2d0976a0c.
- Archivo de fuentes ZIP: SHA256 33da2880014346744f807da10850fbddfe87d9ba10fdcfd151860f1dfdd49610.
- DLC: cuatro deltas heredados de P29A, no nueva revisión de DLC. Los cuatro hashes de salida y PARAM.PBP se cotejan con los originales y manifiesto.

## Reproducción local
Descomprimir fuentes.zip. Usar original ISO y P32D ISO autenticados y ZIP privado del parcheador P29A (no se distribuyen los juegos ni el ZIP privado en este repositorio). Desde el directorio de fuentes:
```sh
python make_payload.py original.iso P32D.iso P29A_patcher.zip
python make_art.py original.iso --helpers ruta/P29A/p27/dependencias
GOOS=windows GOARCH=amd64 CGO_ENABLED=0 go build -trimpath -ldflags="-s -w -H=windowsgui" -o LaPucelle_Parcheador_P32D.exe .
```
Python y Pillow son solo requisitos de compilación, no de usuario final. Go embebe manifiesto, cinco deltas gzip y fondo PNG. El generador de deltas reutiliza bloques alineados de la ISO original, incluso cuando se han desplazado. El ZIP de fuentes no contiene ROM, DLC completos ni binarios comerciales.

## QA
El EXE fue compilado correctamente y se comprobó cabecera PE AMD64, subsistema GUI. Se compiló y ejecutó el mismo motor Go en Linux con ISO original autenticada + cuatro DLC: salida ISO y cuatro EDAT con hashes exactos; PARAM.PBP copiado tras verificar su SHA256. También se probó la ruta ZIP recreando un ZIP válido a partir de la ISO original autenticada, dado que la copia ZIP recibida en el entorno estaba truncada. Resultado ISO idéntico en ambas rutas. No se ha ejecutado la GUI en Windows o Wine: falta prueba real de selectores y aspecto en Windows. No se afirma 100% de betatesting del juego. Sin merge a main.
