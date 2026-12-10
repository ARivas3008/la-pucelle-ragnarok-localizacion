# P32K — placas nativas vacías y corrección terminológica

## Procedencia
ISO JP PSN original autenticada: 304b5dc4c51b06abed312c2215215a55ec20326dea4adfd960f913790fd1dfc1.
Se recorrieron 2.793 bloques ANM, incluyendo START/anm0000.dat. Los 17 grupos conocidos son los únicos candidatos con los recortes de 45 px y formato 4bpp/16 bancos examinados. No se localizó una placa completa vacía del mismo diseño. Se inspeccionaron también atlas directos START/BGPACK; no se afirma una búsqueda exhaustiva de todos los formatos anidados del juego.

Se localizaron tres piezas auténticas sin texto en el grupo 9420 (Monte Tarte), anm3204.dat, SHA-256 e4deb725820182b6bfd47265ad530fbdac53788f4cb96cdfffebeced319067b5: izquierda XYXY [0,0,42,45], centro [184,58,195,103], derecha [183,58,231,103]. Se ensambló un soporte independiente completo por cada anchura nativa: extremos + repetición simétrica de la pieza central. Se cuantizó a la paleta de cada grupo, preservando la máscara de transparencia, cabeceras, coordenadas de recorte y los 16 bancos originales. No se usan las letras japonesas ni la edición P32J como fondo. Los extremos y motivo de centro son piezas nativas reutilizadas, no una placa completa originalmente vacía recuperada; el patrón repetido y la nueva tipografía Noto Serif Bold son decisiones de diseño.

## Nomenclatura
Fuente: editorial/jp_es_registros/guion_iso_jp/avance_61505_64263_es_canonico.csv.

| Grupo | Nombre P32K | Evidencia |
|---|---|---|
|9423|Estómago del Diablo|63382, corregido|
|9419|Colina Chou-Fleur|63434–63435, corregido|
|9433|Halo Angelical|63440, corregido|
|9426|Puerto Mayonesa|63405, 63438|
|9411|Aldea Cuscús|63432–63433|
|9424|Cueva de las Ruinas|63426|
|9420|Monte Tarte|63393, 63396–63398 (nombre contenido en topónimos de subzonas)|

Siete nombres respaldados por las filas canónicas citadas, tres cambios. Las filas tienen estado requiere_validacion_visibilidad. Los otros diez conservan la denominación P32J provisional, sin declarar que estén consolidados ni introducir cambios no acreditados.

## QA ejecutada
- 17/17 soportes independientes y 17/17 composiciones españolas.
- Roundtrip de 17/17 atlas nativos; 19/19 apariciones físicas sustituidas desde el JP original (no P32J).
- 217.302 texels modificados contando apariciones.
- Igualdad binaria de todas las regiones fuera de los 19 bloques, índice NISPACK idéntico.
- Relectura de ISO de laboratorio: ANMPACK exacto, directorio ISO idéntico, todos los bytes externos al paquete intactos.
- ANMPACK original: bf407acc05a543a506c59292af7fdbbfd81caaebd81e8f1a8aaae55f38de8f57.
- ANMPACK P32K: 982f9e7ed4aa2c0b998c692032c428bba93dbc092ead680ed3d84ecae10265f6.
- ISO laboratorio P32K: d19d19db08323e102c5881b8f8328ab2ba021eafc9ba8e05b780243b199ca69e (tamaño original).
- Delta local P32K_rotulos_delta.json: 1266797 bytes; SHA-256 a1ddde0c7e68860172da97760555576cfad45afc81caa406e996d6294e841f3a. Incluye campos adicionales de QA de ISO que no genera el constructor; verificar los hashes de bloques y ANMPACK al reproducir.

## Reproducción
```sh
python parcheador/versiones/P32K/prepare_locations.py original_jp.iso ruta/NotoSerif-Bold.ttf P32K.json --preview P32K.png
python parcheador/versiones/P32K/apply_locations.py original_jp.iso P32K_lab.iso P32K.json --laboratorio
python parcheador/versiones/P32K/apply_locations.py P32G.iso P32G_P32K.iso P32K.json
```
El algoritmo se ejecutó en el laboratorio; las adaptaciones CLI publicadas no se ejecutaron por separado. El aplicador reutiliza las verificaciones P32J, cambiando los hashes de destino y comprobando la versión del manifiesto. No fuerza la sobreescritura de bloques ya modificados. Usar solo base acumulativa autenticada con bloques fuente intactos. No se suben ROM ni atlas comerciales completos.

## Pendientes
No se ha recuperado la ISO acumulativa P32G ni el delta de cierres P32H. No se ha ejecutado PPSSPP en esta tanda. Se requiere cotejar los otros diez términos, verificar visualmente animaciones y entradas reales, y consolidar P32K en la base acumulativa. No merge main ni sustitución de la candidata acumulativa por el laboratorio.
