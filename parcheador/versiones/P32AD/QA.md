# P32AD — adaptación experimental de RC12Y

Base P32AC exacta: 25aa4a5513813b88392559534c858a90f6457a292131ae3cf45decd0ae817f03.
Salida ISO: 620c04091669a0f4aea2a9599854e7156d6355b47334d2eb81d190af9c03e143.

## Origen y alcance
El repositorio de Disgaea 2 no devuelve una rama RC12Y en la consulta efectuada. RC12V es antecedente técnico, no sustituto de RC12Y. Se recuperan del historial los siete ajustes aprobados de RC12Y: aj=-3, pe=-1, eq=-2, po=-1, oc=-1, co=-1, op=-1. La matriz completa de 5329 pares no se recuperó.
La Pucelle ya tiene q reflejada horizontalmente de p en ambas codificaciones. No cambiar glifos. Medición de los píxeles de FontB: aj=-3 superpone 2 píxeles y eq=-2 superpone 5 píxeles, tanto ASCII como ancho completo. Se adoptan siete ajustes de -1 px sin solapamiento. La rutina solo activa parejas de la misma codificación, en rutas proporcionales FontB, tamaño 8/14. No cambia palabras, métricas globales, signos, textos, tablas, texturas ni DLC. No se afirma cobertura del renderer TALK.

## Pruebas ejecutadas
- 1385 casos de simulación del stub MIPS: 1352 pares de letras minúsculas (676 ASCII y 676 ancho completo), más 33 casos de controles, terminador, codificación mixta y tamaño de fuente. Se verificaron retorno, avance y conservación del puntero y coordenada.
- 151 bytes EBOOT modificados; dos hooks, stub de 204 bytes en región cero del segmento cargado. Los otros 22 archivos ISO son byte a byte idénticos.
- ISO directa LPCOPY03 regenerada contra JP original; cuatro payloads DLC anteriores reutilizados. Se ejecutó el instalador autónomo desde originales, verificando los cinco SHA-256 destino.
- PPSSPP 1.20.4: arranque registrado como Booted P32AD.iso, sin coincidencias de bad memory access en el registro de arranque. Perfil independiente, Xvfb, OpenGL software, audio dummy. No se comprobó visualmente el renderizado de todas las parejas ni la campaña/DLC.

## Entrega y pendientes
ZIP local P32AD_parche_acumulativo_JP_DLC.zip, 1953183 bytes, SHA-256 ff5ba66cbf1d35658182dbb89ff33c507843cc194fe075bd1de432e30a2b3534. Contiene cinco deltas directos, código y manifiesto. En GitHub se publica el nuevo delta regional EBOOT, que puede encadenarse tras los payloads P32AC ya publicados, más manifiesto de la salida directa. No se afirma publicación del nuevo gzip ISO completo si no se ha transferido. Mantener bloqueos de P32AC y completar QA óptico y recuperación exacta de RC12Y. No publicar ISO ni EDAT completos.
