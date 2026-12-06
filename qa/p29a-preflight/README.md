# QA P29A — preflight 2026-12-05

Esta rama de QA parte del commit P21B 4014f081d055fbffe82acbdf747d3731fd0869a2 únicamente como base documental. No representa una ISO P29A ni reemplaza la candidata privada. main no se modifica.

## Ejecución actual
- ISO japonesa PSN y cuatro EDAT: cinco tamaños y SHA-256 cotejados con QA_P29A.json, 5/5 PASS. ISO9660: 23 archivos internos, límites de directorio y extensión comprobados.
- PPSSPP 1.20.4 AppImage SHA-256 661c098e6b7f7610171a57b7c533ce8bba6f2312b71e76d61e850461973eba21. Xvfb 960x544, OpenGL software, perfil aislado, SDL audio dummy. Primer intento falló por PulseAudio; segundo llegó al prólogo original, log Booted /mnt/data/original_jp.iso, cero coincidencias Bad memory access en ese log breve. No es prueba de la localización ni del audio.
- verify_p29a.py: ejecución sobre cinco originales PASS, cinco salidas BLOCKED, exit 1 correcto. Tamaño/hash erróneos FAIL, ruta inexistente BLOCKED. No escribe archivos de juego.
- ZIP P29A localizado en biblioteca (52281967 bytes), pero materialización denegada. También denegada para ZIP P27G/P28. Sin clon directo por DNS. Conector GitHub operativo. Sin Wine. No se reconstruyó ni corrigió P29A.

## Evidencia histórica (no repetida)
QA_P29A: 22162 grupos TALK, 63112 filas, 62905 simples, 397 opciones, 10055 páginas; 16 glifos y 63 métricas modificados. Sin kerning contextual ni cambio de páginas, no corrige SCRIPT, runtime_verified false. Linux replay 5 hashes documentado, Windows no ejecutado. Arranque/prólogo/menú documentados; no patio.
QA_P28: recorte de narración blanca Culotte/iglesia; espacio desaprovechado; guardado no verificado. 97 capturas no equivalen a pruebas únicas. P28 identifica base como 05ff1303592c3e2825b51d8dfef31b62d603f0e30d6541f5a82819bc10688b2e, mientras QA_P27G da a7bb5e798f48ddf56477acd48fcbf734cd436e6f6ce31af0ff3f1fe2c1513f06. No fusionar ni declarar identidad sin aclarar el origen de esa diferencia.

## Puerta de aceptación
python verify_p29a.py --iso ORIGINAL.iso --dlc ORIGINAL_DLC --candidate-iso P29A.iso --candidate-dlc P29A_DLC

El código 0 solo acredita identidad de 10 archivos; no certifica estabilidad. No promover main. Recuperar el ZIP original P29A, reproducir las cinco salidas exactas y congelar copia antes de modificar. No publicar ISO, EBOOT ni EDAT completos. Mantener traducción JP→ES; referencias EN→ES exclusivamente técnicas.
