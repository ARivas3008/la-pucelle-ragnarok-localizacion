# QA interactivo de Rosenqueen — P32AX (base de P32AY)
Fecha: 2026-12-29 (Lima). PPSSPP 1.20.4, ISO AX SHA-256 82b78b45933863796b10c8e1e9e8cfbff75a63997bd7bb617f93a6f759a5c474.
Partida nueva, escena inicial omitida mediante el menú, salida del atrio, calle principal, entrada a Compañía Rosenqueen y conversación con la tendera. Capturas en color tomadas del framebuffer del emulador; sin filtros ni simulación de interfaz. Las capturas de la sesión son de AX, no de una ejecución directa de AY.

| Operación | Precio visible (Pr) | Saldo anterior | Saldo posterior | Espacios libres antes → después | Resultado |
|---|---:|---:|---:|---|---|
| Comprar Muñequera | 31 | 300 | 269 | 250 → 249 | Correcto |
| Comprar Puño viril | 84 | 269 | 185 | 249 → 248 | Correcto |
| Intentar comprar Guantes de patitas sin fondos suficientes | 206 | 185 | 185 | 248 → 248 | Bloqueada correctamente |
| Vender Puño viril | 42 | 185 | 227 | 248 → 249 | Correcto |
| Vender Muñequera | 15 | 227 | 242 | 249 → 250 | Correcto |

En el listado de compra, los dos objetos desaparecieron de la existencia al comprarlos; luego ambos aparecieron en la lista de venta. Precio impar: 31/2 = 15 por truncamiento, tal como presenta el original. Al vender se recuperaron los espacios. El saldo final es 242 (300−31−84+42+15).

**Hallazgo abierto:** rótulo exterior aún muestra «Compañía Rosenquee» (falta la n final); captura roseentrance.png. Menú interior sí muestra «Compañía Rosenqueen». No dar este punto por solucionado. Se debe distinguir el límite del campo de rótulo exterior de la cadena canónica y reparar la rutina de dibujo/medición sin modificar la cadena ni otros campos binarios. También se observan números/etiquetas con pixelado compacto y texto de descripción modificado en comparaciones; no certificamos tipografía ni todo TALK.

**Transferibilidad:** P32AY conserva EBOOT exacto de AX, kis.dat exacto de AX y todos los recursos salvo talk00.dat. El guard automático confronta código y metadatos de economía con JP. Esto aporta evidencia fuerte de conservación de las operaciones, pero no reemplaza arranque y QA interactivo de AY, prueba de equipar, cancelación, venta de inventario vacío, precios extremos, DLC cargados y recorrido integral.

## Capturas
- skip3.png: SHA-256 `d9a9a24aa27cfce25b56d70588b703f93dd40ab1cc0dbf22c78f3908ff72a094`
- postskip.png: SHA-256 `b420bf9cee29aaa452340bcea6fbf76742bcb7086260b4302db2b046b355f5d5`
- roseentrance.png: SHA-256 `ed8b70012fee4f4d64e61f4134f922c52997ee6c19efe5b64df01420b7ddc910`
- shopmenu2.png: SHA-256 `763c2c3c199a593ce052232357ad52074d2594c14a98d51d825edf175e83ee04`
- buylist.png: SHA-256 `021a02548807acb6b5098f671490ba953bc29014186756a6447fa04912bf0e9c`
- buyconfirm.png: SHA-256 `d356d9d33aa1dd2eb1f88b0e19d697f4d5639b54e81a47590c9675d7337a4ee2`
- buyresult.png: SHA-256 `53cc73a399cbf5525674a7890f748c9b4d25952029d8d6beafd59d105cb65e0f`
- buyresult2.png: SHA-256 `4a8a7bc3afeb917ac6cbb675ed314aa2856ecddd45bea650aeb246ee33874f87`
- insufficient.png: SHA-256 `56325a10c356613160362f2583e9bce198c1a273ce6fb18a361c1163eedba482`
- selllist2.png: SHA-256 `8adf809986b7cc5a0c0581f80f381c55190b34536136cc9a419170e75c649cf7`
- sellconfirm.png: SHA-256 `1d16b4742c0391e0a130563060b57a2fae90c2ae09cea716a62ff2287c1f5000`
- sellresult.png: SHA-256 `2520442708f0def058fe136118eb92e033aee8ec2be74e50d458650da2d4cddc`
- sellresult2.png: SHA-256 `bad58d79977d5e037d6a39d26f663965338a340636c448d93375e73bf419e961`
