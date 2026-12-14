# P32AH — Normalización vertical y kerning bidireccional

Base acumulativa P32AG, ISO SHA-256 76c04eca7956b0b4a99e728aabcc6c78618021f2d75fc40c8e2ec288699648bb. Se preservan las traducciones, fuentes sincronizadas y gráficos previos.

- 12 celdas ajustadas: w, M, W, x, y, Á, É, Í, Ó, Ú, Ñ, Ü; 308 bytes TXP cambiados. Anchura horizontal conservada; 2.580 celdas ajenas idénticas. y recupera descendente; se mantienen los demás descendentes. Mayúsculas acentuadas: se retienen los acentos y se compacta el cuerpo.
- Recalculadas 13.924 parejas de códigos: reducción 3 px: 244; 2 px: 392; 1 px: 5.679; sin ajuste: 5.622; separación adicional 1 px: 1.860; 2 px: 127. Cero casos sin solución en la heurística de contornos; no equivale a aprobación visual.
- Simulación MIPS: 13.924 casos de parejas y 1.062 de controles. Tabla de 4 bits por pareja: nibble menos 3 = reducción con signo. Se conservan los tres hooks y la selección previa de rutas proporcionales FontB.
- ISO: 21 miembros ajenos intactos. START_JP: 35 miembros ajenos intactos en cada uno de los cinco contenedores. PARAM.PBP preservado. Cuatro DLC reconstruidos.
- Los cinco deltas directos se probaron con el motor Go en Linux desde los originales. Windows x64 compilado, GUI no ejecutada. PPSSPP 1.20.4: arranque e introducción comprobados; diálogo TALK P32AH no certificado, QA integral pendiente. Números y signos no rediseñados ni añadidos a la tabla de parejas.
- ISO destino ff3399f169ae4cd0fd34c31acaeccaeb617c3c32316c50d927c35ac2f6ffeec1. EBOOT destino 82ceffa2cbb4077c6b1e1117915f3b0b0ddb83ae1d6cc5c7dbec53ad6c2cc8aa.
- EXE 4.196.352 bytes, SHA256 cb0068ad66cadca5debf55ff028127f3cb8d2eef849768f1a22296ebabe56006. ZIP fuentes y cinco deltas directos 3.924.206 bytes, SHA256 3f7d8fcf9c224b243e4a6cd77e3fbc54e5773b84b2b633952418d5cb13bb00d7. EXE/ZIP entregados en chat, no publicados como archivos binarios del repositorio en este avance.
- Delta regional publicado: blob e82802621a7a267c8ae81690313f534c706c35e6. Decodificar con Python: gzip.decompress(base64.b64decode(Path("delta_tipografia.json.gz.b64").read_text())). SHA-256 JSON e9336704603337c89f18785085dd7d44bac837842e1bdd6f53bb365277c4cff7. Contiene offsets de fuente, bytes MIPS y tabla, hashes de destinos y manifiesto. No incluye ISO ni EDAT completos.

No fusionar a main hasta QA visual.
