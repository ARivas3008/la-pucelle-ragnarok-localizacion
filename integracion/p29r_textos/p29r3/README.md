# P29R3: integración masiva del guion JP→ES

El usuario solicitó que el guion esté efectivamente en la ISO. P29R3 es una actualización acumulativa de P29R2: modifica exclusivamente SCRIPTPACK.DAT y su entrada ISO9660. 37.856 de 39.380 registros anclados de 16 TALK, 1.524 bloqueados, 15.067 insertados con revisión literaria; 68/68 registros del evento inicial 101 insertados. Se preservan los otros 22 miembros de la ISO y los SCRIPT del contenedor. Los 16 TALK se releyeron, verificaron metadatos y controles no textuales, y revirtieron exactamente. No se modifica maestro editorial ni main. El compilador no usa EN para el texto.

**Snapshot:** artefacto Actions `jp-es-editorial-migracion`, ID 15892486258, run 47428837823, head SHA 5599f063034daed1d6cacb572876c9280693ee61; SHA-256 37663495c02808c6247d1199bf8e66ac7b20fae8aa5eabc915bd4760c81dacc4. El ZIP exacto se incluye en la entrega privada del actualizador (no se subió el archivo ZIP a GitHub). Los hashes de los 141 CSV consumidos están en snapshot_editorial_hashes.json para reconstrucción documental. El artefacto caduca; preservar la entrega privada. No sustituir datos por versiones posteriores sin recalcular y cotejar hashes.

```sh
python aplicar_p29r3.py P29R2.iso P29R3.iso --editorial jp-es-editorial-migracion.zip
```

La reproducción completa se ejecutó dos veces, mismo SHA256 f4c9e5507083f51517913ecf162698568c17cf846922d175c4e0c601c99e5cda. Base P29R2 exacta obligatoria. El actualizador no distribuye ROM ni contenedores comerciales completos. PPSSPP 1.20.4: intro, menú, partida nueva y primeras intervenciones del patio en español; continuación de página visible; 0 mensajes Bad memory access en el ensayo. Espaciado muy excesivo, no aprobado. Límite conservador 20 pares por fila, no perfil proporcional. Quedan START completo, DLC, tablas, narraciones SCRIPT, menús adicionales, títulos y QA integral. No equivale a P29A.
