# P32AI — Números y signos

Base P32AH autenticada, sin cambios de EBOOT ni de traducción. Se alinearon 15 glifos FontB (10 dígitos de ancho completo y 5 signos), 399 bytes en dos páginas, sin variar la anchura. Otras 2577 celdas conservadas. 13924 entradas de kerning con signo verificadas por lectura del ejecutable; no se amplía la tabla a signos/números. Los cinco contenedores tienen las mismas fuentes. 22 miembros ISO ajenos y 34 miembros START_JP ajenos por contenedor idénticos. PARAM.PBP intacto.

Delta regional exacto: `delta_tipografia.json.gz.b64`, decodificar base64 y gzip. SHA256 del JSON: `e70e83f415d10a14588d55d5181ab27cf9931566dbfeb23f18a18e770c24f80e`. Contiene offsets, bytes antes/después, hashes y manifiesto de los cinco deltas directos.

ISO destino SHA256 `ffd6da695737b2f26d92175455d380371e4de1ec39d368828db9c3631303f2de`. EXE Windows x64: 4201472 bytes, SHA256 `711986b87a42ba5bd6f98d6be037b1af063469b2713094c0429d35dba5593f08`. ZIP local de fuentes y deltas: 3931605 bytes, SHA256 `f7a9c8bf95a4f38ca4459a75a766e8efdb9b15bcdd6b1dcda4aa8c7829888b88`. Los cinco deltas directos se reconstruyeron y verificaron mediante el motor Go Linux desde los originales; EXE compilado, GUI Windows no ejecutada. Los cinco payloads directos y fuentes se entregan en el ZIP local, no se afirman subidos como blobs separados.

PPSSPP 1.20.4 no pudo inicializar SDL/PulseAudio en esta sesión; no hay nueva certificación visual de TALK ni del combate. Pendientes: QA integral de campaña/DLC, kerning de signos y números y reinserciones gráficas históricas ya identificadas. Candidata experimental; no merge a main.
