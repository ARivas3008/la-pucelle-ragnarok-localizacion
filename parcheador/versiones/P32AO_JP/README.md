# P32AO — eliminación de restos japoneses (candidata experimental, ISO)
Base acumulativa P32AN exacta: `3ab59331346c2a479ba4f2ab32aec550119a5f26e983bdf48c28a7a178162b12`.

El parche se aplica **directamente a la ISO japonesa original**, nunca sobre una ISO ya parcheada. No modifica DLC ni requiere texturas externas. El binario comercial no se incluye en GitHub.

## Cambios
- 27 rótulos del mapamundi (24 zonas y 3 pruebas, 34/34 campos del catálogo ahora latinos).
- 32 entradas del catálogo musical (22 coincidencias del antiguo detector y títulos mixtos/latinos adicionales; nombres musicales sujetos a cotejo editorial).
- 54 encabezados del editor de nombres; se conservan los 54 bloques de caracteres japoneses elegibles, que son datos de entrada, no prose.
- 2 etiquetas de estado, 26 plantillas de guardado/Memory Stick, conservando los códigos especiales y punteros. Los textos de modo Etna se conservan semánticamente por ser plantillas heredadas, sin afirmar que sean accesibles.
- 151 campos de tablas: com 5, magic 119, skill 23, mapinfo 4. Los nombres y descripciones largos en español ya integrados se conservan sin modificaciones; se adaptan 144 campos cortos a sus capacidades originales, respetando marcadores de categoría del campo de magia.
- Último anclaje japonés 0x32 en script12: rótulo de empresa abreviado por su longitud fija (18 bytes), sin mover el script ni cambiar el código de operación.
- P32AN: rutina de ancho de selectores y escalado preservados byte por byte. No se ha extendido a todas las rutas del motor.

## Verificación
- 17 TALK, 53.313 registros, cero candidatos JP/mixtos según el parser; 17 SCRIPT, 407 anclajes 0x32, cero candidatos JP/mixtos según el detector, no certifica otros opcodes.
- Diez tablas de START, cero coincidencias del detector histórico CP932 (mínimo tres pares/kana); cero campos JP en los campos estructurados de las cuatro tablas retocadas. No equivale a una auditoría de cada textura o formato desconocido.
- .data: cero coincidencias fuera del diccionario opcional de entrada de nombres; sus 54 bloques se conservaron.
- START se recomprime con el packer histórico sin solapamientos. Crece 59.138 bytes (57.344 bytes de ISO por el relleno previo); se amplía únicamente la última extensión, actualizando tamaño en el directorio y ambos endianness del descriptor de volumen. 32 miembros START y 20 archivos ISO no afectados se verificaron idénticos.
- Reconstrucción independiente RFC3284: 1.650 ventanas, SHA destino idéntico a la ISO candidata. No hay prueba de ejecución ni certificación de renderizado.

## Reproducir
Desde la raíz del repositorio, reconstruir P32AJ y P32AN según sus versiones; conservar el LPCOPY03 de P32AJ. Con originales legítimos locales:
```sh
g++ -O2 -std=c++17 parcheador/app/scripts/nis_lzs_pack.cpp -o nis_lzs_pack
python parcheador/versiones/P32AO_JP/build.py an.iso ao.iso nis_lzs_pack . QA.json
python parcheador/versiones/P32AO_JP/direct.py original.iso aj.iso ao.iso aj.gz P32AO_EXPERIMENTAL_JP_ES.xdelta QA.json
python parcheador/versiones/P32AO_JP/audit.py ao.iso an.iso QA.json
```

**No declarar el 100% completo**: falta confirmar las rutas de ancho restantes, la pantalla de inicio, el texto gráfico, los opcodes no interpretados, los rótulos cortos fuera de detección y la ejecución de las pantallas. La preservación de la funcionalidad y los glifos no se prueba por hash exclusivamente. El usuario no debe interpretar la candidata como una release final.
